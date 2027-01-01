"""onewriter step 1: the population, its facts, its texts, its programs.   pop.py PCREC_TRIAL OUTDIR   (OUTDIR fresh; writes OUTDIR/pop.json, OUTDIR/<n>/x0..x4 and the texts)
PCREC_TRIAL is the compiler of trial.diff: OW_FORM unset is today's text (compared here with build/pcrec's), L, S, C the other forms."""
import sys, os, re, json, random, struct, subprocess, collections
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(H + '/../../../..'); sys.path[:0] = [H + '/../caprepb_evidence']
import sweep
ARMS = (('Zt', ''), ('Zu', ''), ('Zl', 'L'), ('Zs', 'S'), ('Zc', 'C')); LAY = 5
FREQ = collections.Counter()
for f in ('README.md', 'docs/testing.md', 'src/core/compile.c', 'docs/dev/lanes/jitsteps_evidence/run_13h01.txt'): FREQ.update(open(W + '/' + f, 'rb').read())
TOT = sum(FREQ.values()); WT = [FREQ[b] / TOT + (2e-4 if 32 <= b < 127 else 2e-5) for b in range(256)]
PROSE = [l for l in open(W + '/docs/testing.md', 'rb').read().split(b'\n') if len(l) > 10]
def emit(exe, k, pre, form, extra=()):
    a = [exe, '-p', pre, '--features', 'all', *extra, '-o', '-'] + (['-e', 'utf8'] if 'u' in k[0] else []) + (['-i'] if 'i' in k[0] else []) + (['--ucp'] if 'p' in k[0] else []) + ['--pattern', k[1]]
    r = subprocess.run(a, capture_output=True, timeout=120, env=dict(os.environ, **({'OW_FORM': form} if form else {}))); return r.stdout.decode('latin-1') if r.returncode == 0 else None
def machine(t):
    p = 'Zt'; cls = [int(z) for z in re.findall(r'\d+', re.search(p + r'_byte_class\[256\] = \{(.*?)\}', t, re.S)[1])]
    lab = lambda x: -1 if x.endswith('_dead') else int(x.rsplit('_s', 1)[1])
    tr = {int(i): [lab(x) for x in re.findall(r'&&(\w+)', row)] for i, row in re.findall(p + r'_targets_(\d+)\[\d+\] = \{(.*?)\};', t, re.S)}
    s0 = re.search(r'goto \*(?:\(\(start == 0\) \? )?&&(\w+)', t); return cls, tr, lab(s0[1])
def facts(m, t):
    cls, tr, s0 = m; stay = ways = 0; sur = []; reach = [s0] if s0 >= 0 else []
    seen = set(reach) | {x for i in tr for x in tr[i] if x >= 0}
    for i in seen:
        g = collections.Counter(); n = collections.Counter()
        for b in range(256): g[tr[i][cls[b]]] += WT[b]; n[tr[i][cls[b]]] += 1
        stay = max(stay, n[i]); ways = max(ways, len(n)); z = sum(g.values())
        import math
        sur.append(-sum(v / z * math.log2(v / z) for v in g.values()))
    return dict(states=len(seen), stay=stay, ways=ways, classes=max(cls) + 1, multi=int('start_max = 0;' not in t), surprise=round(sum(sur) / max(1, len(sur)), 3))
def texts(m, R):
    cls, tr, s0 = m; out = []; alive = lambda s: any(x >= 0 for x in tr[s])
    def walk():
        s, o = s0, b''
        for _ in range(R.choice((6, 12, 24, 48))):
            if s < 0: break
            bs = [b for b in range(256) if tr[s][cls[b]] >= 0]
            if not bs: break
            b = R.choices(bs, [WT[b] for b in bs])[0]; o += bytes([b]); s = tr[s][cls[b]]
        return o
    for i in range(900):
        o = walk(); z = i % 6
        if z == 1: o += b'\n'
        if z == 2: o += R.choice(PROSE)[:R.randrange(1, 30)]
        if z == 3 and o: j = R.randrange(len(o)); o = o[:j] + bytes([R.choices(range(256), WT)[0]]) + o[j + 1:]
        if z == 4 and o: o = o[:-1] + bytes([R.choices(range(256), WT)[0]])
        if z == 5: o = R.choice(PROSE)[:60]
        out.append(o)
    return out
def depth(m, s):
    cls, tr, q = m; n = 0
    for b in s:
        if q < 0: break
        q = tr[q][cls[b]]; n += q >= 0
    return n
def wr(fn, L): open(fn, 'wb').write(b''.join(struct.pack('<I', len(s)) + s for s in L))
def must(*a):
    r = subprocess.run(a, capture_output=True, timeout=600)
    if r.returncode: raise RuntimeError('%s: %s' % (a[:3], (r.stdout + r.stderr).decode('latin-1')[-400:]))
    return r.stdout.decode('latin-1')
def one(a):
    n, k, extra = a; R = random.Random(n); d = '%s/%d' % (OUT, n)
    try:
        T = {p: emit(EXE, k, p, f, extra) for p, f in ARMS}
        if T['Zt'] is None or 'Zt_targets_' not in T['Zt']: return None
        assert T['Zt'] == emit(W + '/build/pcrec', k, 'Zt', '', extra), 'the trial moves today'
        os.makedirs(d); m = machine(T['Zt']); f = facts(m, T['Zt']); f['engine'] = sweep.st(T['Zt'].replace('ZT_', 'RX_'), 'ENGINE')
        body = lambda t: len(re.sub(r'/\*.*?\*/', '', t, flags=re.S))
        f['bytes'] = {p: body(t) for p, t in T.items()}; f['text'] = {}
        for p, t in T.items():
            open('%s/%s.c' % (d, p), 'w', encoding='latin-1').write(t); must('gcc', '-O2', '-w', '-c', '%s/%s.c' % (d, p), '-o', '%s/%s.o' % (d, p)); f['text'][p] = sum(int(z) for z in must('size', '%s/%s.o' % (d, p)).split('\n')[1].split()[:1])
        for j in range(LAY):          # the program's first arm runs up to 3 cycles a call faster than the same code further on (run r1: t 6, u 9): each arm is first once
            open(d + '/arms.h', 'w').write(''.join('X(%s)\n' % p for p, _ in (ARMS[j:] + ARMS[:j] if j else ARMS))); must('gcc', '-O2', '-w', '-I' + d, '-c', H + '/drv.c', '-o', d + '/drv.o')
            q = random.Random('%d %d' % (n, j)); o = [p for p, _ in ARMS]; q.shuffle(o); fs = []
            for p in o: open('%s/p%s.s' % (d, p), 'w').write('.text\n.p2align 6\n.skip %d, 0x90\n' % (16 * q.randrange(4) + 64 * q.randrange(256))); fs += ['%s/p%s.s' % (d, p), '%s/%s.o' % (d, p)]
            must('gcc', d + '/drv.o', *fs, '-o', '%s/x%d' % (d, j), '-z', 'noexecstack')
        c = texts(m, R) if m[2] >= 0 else [R.choice(PROSE)[:60] for _ in range(200)]
        wr(d + '/all', c); res = [int(z) for z in must(d + '/x0', 'res', d + '/all').split()]; f['checked'] = int(must(d + '/x0', 'check', d + '/all'))
        M = [s for s, r in zip(c, res) if r >= 0][:64]; N = [s for s, r in zip(c, res) if r < 0]; dep = [depth(m, s) for s in N] if m[2] >= 0 else [0] * len(N)
        K = {'M': M, 'L': [s for s, z in zip(N, dep) if z >= 3][:64], 'E': [s for s, z in zip(N, dep) if z <= 2][:64]}
        if M: K['M1'] = [sorted(M, key=len)[len(M) // 2]]
        if f['multi']: K['T'] = [b'\n'.join(c[:200])]
        f['len'] = {}
        for z, L in K.items():
            if len(L) >= (1 if z in ('M1', 'T') else 8): wr('%s/%s' % (d, z), L); f['len'][z] = round(sum(map(len, L)) / len(L), 1)
        return dict(n=n, k=[k[0], k[1].decode('latin-1')], **f)
    except Exception as e: return dict(n=n, k=[k[0], k[1].decode('latin-1')], bad='%s %s' % (type(e).__name__, str(e)[:300]))
def main():
    global EXE, OUT
    EXE, OUT = sys.argv[1:3]; os.makedirs(OUT)
    pop = [(n, k, ()) for n, k in enumerate(sweep.population())]
    with ThreadPoolExecutor(8) as P: X = [x for x in P.map(one, pop) if x]
    json.dump(X, open(OUT + '/pop.json', 'w')); bad = [x for x in X if 'bad' in x]
    print('walker artifacts', len(X), 'bad', len(bad), 'checked calls', sum(x.get('checked', 0) for x in X))
    for x in bad[:12]: print(x['k'], x['bad'])
if __name__ == '__main__': main()
