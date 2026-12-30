"""onewriter2: the walker's population, its facts, its texts, its programs, and every answer.   pop.py TRIAL_PCREC OUTDIR [--check] [--tune=-2]   (OUTDIR fresh)
Arms: Zt today, Zu today again, Zs the new text, Zn the new text with the search body kept out of line (OW_FORM=N). --check: no layouts, answers only.
A layout is one program: the arms' order and their distances in memory, from the seed 'onewriter2 <run> <pattern> <layout>'."""
import sys, os, re, json, math, random, struct, subprocess, collections
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(H + '/../../../..'); sys.path[:0] = [H + '/../caprepb_evidence']
import sweep
ARMS = (('Zt', ''), ('Zu', ''), ('Zs', 'S'), ('Zn', 'N')); LAY = 10; RUN = os.environ.get('OW_RUN', 'A'); EXE = OUT = None; EXTRA = (); CHECK = False
FREQ = collections.Counter()
for f in ('README.md', 'docs/testing.md', 'src/core/compile.c', 'docs/dev/lanes/jitsteps_evidence/run_13h01.txt'): FREQ.update(open(W + '/' + f, 'rb').read())
TOT = sum(FREQ.values()); WT = [FREQ[b] / TOT + (2e-4 if 32 <= b < 127 else 2e-5) for b in range(256)]
PROSE = [l for l in open(W + '/docs/testing.md', 'rb').read().split(b'\n') if len(l) > 10]
def emit(exe, k, pre, form, extra=(), drop=''):
    a = [exe, '-p', pre, '--features', 'all', *extra, '-o', '-'] + (['-e', 'utf8'] if 'u' in k[0] else []) + (['-i'] if 'i' in k[0] else []) + (['--ucp'] if 'p' in k[0] else []) + ['--pattern', k[1]]
    e = {q: v for q, v in os.environ.items() if not q.startswith('OW_')}
    if form: e['OW_FORM'] = form
    if drop: e['OW_DROP'] = drop
    r = subprocess.run(a, capture_output=True, timeout=120, env=e); return r.stdout.decode('latin-1') if r.returncode == 0 else None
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
        stay = max(stay, n[i]); ways = max(ways, len(n)); z = sum(g.values()); sur.append(-sum(v / z * math.log2(v / z) for v in g.values()))
    bound = re.search(r'const size_t start_max = (\w+)', t)[1]
    return dict(states=len(seen), stay=stay, ways=ways, classes=max(cls) + 1, start={'0': 'zero', 'search_from': 'from', 'subject_length': 'any'}[bound], bynext=int('is_accepting_by_class' in re.sub(r'/\*.*?\*/', '', t, flags=re.S)), surprise=round(sum(sur) / max(1, len(sur)), 3))
def texts(m, R):
    cls, tr, s0 = m; out = []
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
def must(*a, t=600):
    r = subprocess.run(a, capture_output=True, timeout=t)
    if r.returncode: raise RuntimeError('%s: %s' % (a[:3], (r.stdout + r.stderr).decode('latin-1')[-400:]))
    return r.stdout.decode('latin-1')
def build(d, T, run, lay, tag='x'):
    """the objects of the texts T and `lay` programs of them"""
    g = 1 + max(int(z) for t in T.values() for z in re.findall(r'#define Z\w_NCAPS (\d+)', t)); names = list(T)
    for p, t in T.items(): open('%s/%s.c' % (d, p), 'w', encoding='latin-1').write(t); must('timeout', '300', 'gcc', '-O2', '-w', '-c', '%s/%s.c' % (d, p), '-o', '%s/%s.o' % (d, p))
    for j in range(lay):          # each arm is the program's first one in turn (onewriter_report.md)
        r = j % len(names); open(d + '/arms.h', 'w').write(''.join('X(%s)\n' % p for p in names[r:] + names[:r] if 1) if j else ''.join('X(%s)\n' % p for p in names))
        must('gcc', '-O2', '-w', '-DGROUPS=%d' % min(g, 300), '-I' + d, '-c', H + '/drv.c', '-o', d + '/drv.o')
        q = random.Random('onewriter2 %s %s %d' % (run, d.rsplit('/', 1)[1], j)); o = names[:]; q.shuffle(o); fs = []
        for p in o: open('%s/p%s.s' % (d, p), 'w').write('.text\n.p2align 6\n.skip %d, 0x90\n' % (16 * q.randrange(4) + 64 * q.randrange(256))); fs += ['%s/p%s.s' % (d, p), '%s/%s.o' % (d, p)]
        must('gcc', d + '/drv.o', *fs, '-o', '%s/%s%d' % (d, tag, j), '-z', 'noexecstack', '-lpcre2-8')
def ask(d, fn, most, k):
    r = subprocess.run([d + '/x0', 'check', fn, str(most), k[0] or 'b', k[1]], capture_output=True, timeout=900)
    if r.returncode: raise RuntimeError('check: ' + (r.stdout + r.stderr).decode('latin-1')[-300:])
    return [int(z) for z in r.stdout.split()], r.stderr.decode('latin-1').strip()
def one(a):
    n, k = a; R = random.Random('onewriter2 texts %s %d' % (RUN, n)); d = '%s/%d' % (OUT, n)
    try:
        T = {p: emit(EXE, k, p, f, EXTRA) for p, f in ARMS if not CHECK or p != 'Zu'}
        if T['Zt'] is None or 'Zt_targets_' not in T['Zt']: return None
        assert T['Zt'] == emit(W + '/build/pcrec', k, 'Zt', '', EXTRA), 'the trial moves today'
        os.makedirs(d); m = machine(T['Zt']); f = facts(m, T['Zt']); f['engine'] = sweep.st(T['Zt'].replace('ZT_', 'RX_'), 'ENGINE')
        f['same_engine'] = all(sweep.st(t.replace(p.upper() + '_', 'RX_'), s) == sweep.st(T['Zt'].replace('ZT_', 'RX_'), s) for p, t in T.items() for s in ('ENGINE', 'DFA_SCAN'))
        body = lambda t: len(re.sub(r'/\*.*?\*/', '', t, flags=re.S)); f['bytes'] = {p: body(t) for p, t in T.items()}
        build(d, T, RUN, 1 if CHECK else LAY)
        sz = {p: [int(z) for z in must('size', '%s/%s.o' % (d, p)).split('\n')[1].split()[:2]] for p in T}; f['text'] = {p: z[0] for p, z in sz.items()}; f['obj'] = {p: sum(z) for p, z in sz.items()}
        f['copy'] = int(T['Zs'].replace('Zs', 'Z').replace('ZS', 'Z') != T['Zn'].replace('Zn', 'Z').replace('ZN', 'Z'))
        c = texts(m, R) if m[2] >= 0 else [R.choice(PROSE)[:60] for _ in range(200)]
        wr(d + '/all', c); wr(d + '/T', [b'\n'.join(c[:200])]); res = [int(z) for z in must(d + '/x0', 'res', d + '/all').split()]
        x, e = ask(d, d + '/all', 300, k); y, e2 = ask(d, d + '/T', 4000, k); f['checked'] = x; f['checked_long'] = y; f['odd'] = [z for z in (e, e2) if z]
        M = [s for s, r in zip(c, res) if r >= 0][:64]; N = [s for s, r in zip(c, res) if r < 0]; dep = [depth(m, s) for s in N] if m[2] >= 0 else [0] * len(N)
        K = {'M': M, 'L': [s for s, z in zip(N, dep) if z >= 3][:64], 'E': [s for s, z in zip(N, dep) if z <= 2][:64]}
        if M: K['M1'] = [sorted(M, key=len)[len(M) // 2]]
        f['len'] = {}
        for z, L in K.items():
            if len(L) >= (1 if z == 'M1' else 8): wr('%s/%s' % (d, z), L); f['len'][z] = round(sum(map(len, L)) / len(L), 1)
        if f['start'] == 'any': f['len']['T'] = len(b'\n'.join(c[:200]))
        return dict(n=n, k=[k[0], k[1].decode('latin-1')], **f)
    except Exception as e: return dict(n=n, k=[k[0], k[1].decode('latin-1')], bad='%s %s' % (type(e).__name__, str(e)[:300]))
def main():
    global EXE, OUT, EXTRA, CHECK
    EXE, OUT = sys.argv[1:3]; CHECK = '--check' in sys.argv; EXTRA = tuple(a for a in sys.argv[3:] if a.startswith('--tune')); os.makedirs(OUT)
    with ThreadPoolExecutor(6) as P: X = [x for x in P.map(one, list(enumerate(sweep.population()))) if x]
    json.dump(X, open(OUT + '/pop.json', 'w')); bad = [x for x in X if 'bad' in x]; ok = [x for x in X if 'bad' not in x]; s = lambda k, i: sum(x[k][i] for x in ok)
    print('%s: walker artifacts %d, bad %d; short texts: %d calls an arm, %d matches, libpcre2 asked %d, today differs from it %d; long texts: %d calls, %d matches, asked %d, differs %d; engine or scan moved %d' % (
        ' '.join(EXTRA) or 'default', len(X), len(bad), *[s('checked', i) for i in range(4)], *[s('checked_long', i) for i in range(4)], sum(not x['same_engine'] for x in ok)))
    for x in bad[:20]: print('BAD', x['k'], x['bad'])
    for x in ok:
        if x['odd']: print('today differs from libpcre2:', x['k'], x['checked'][3], x['checked_long'][3], x['odd'][0][:140])
if __name__ == '__main__': main()
