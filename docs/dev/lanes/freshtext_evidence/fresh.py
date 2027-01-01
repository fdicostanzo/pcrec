"""freshtext: unit C, main and the mend on texts the processor has not learnt.   Every program is built before the timed part; the timed part only measures.
   fresh.py build BASE UNITC MEND OUT [SELECT]   (OUT fresh; the three hold pcrec)   the programs and the texts, every timed text asked of every arm; 8 cores
   fresh.py time  OUT CORE [FIRST LAST]          placements FIRST to LAST - 1 (0 10)      fresh.py dry OUT CORE    one placement, one round; prints no cycle, only how long a whole run takes
   fresh.py learn OUT CORE N ..                  how cycles and wrong guesses a call rise with the number of different texts (the brief's point 1)
Arms: Zt main, Zu main again, Zb unit C, Zc unit C again; where the mend moves the text, Zm the mend, Zn the mend again.
Texts, kind by kind, each call another one, in an order drawn once and the same for every arm: M, L, E from the pattern's own walk (a match; no match, three bytes or more walked; no match, two
or fewer), PM, PF pieces of this tree's prose (a match; none), T find-all over 200 of them joined, where the scan may start anywhere; W, word lists only: pieces of 2,600 bytes of prose, a word of the list at the end of each."""
import sys, os, re, json, glob, random, bisect, subprocess, collections, time
from concurrent.futures import ProcessPoolExecutor
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); L_ = H + '/..'; sys.path[:0] = [H, L_ + '/walkerc_evidence', L_ + '/walkerfix_evidence', L_ + '/wordcause_evidence']
import arms as A, kinds as K, family as F
N = int(os.environ.get('FRESH_N', 8192)); FEW = 8; LAY = 10; ROUNDS, LEAST = 12, 8192
def prose():
    """this tree's prose, one line a paragraph line, as it stands"""
    fs = sorted(glob.glob(L_ + '/../../spec/*.md')) + sorted(glob.glob(L_ + '/../../design/**/*.md', recursive=True)); return [l for f in fs for l in open(f, encoding='utf-8').read().split('\n') if len(l) > 10]
_P = None
def piece(R):
    """6 to 60 characters of one line, from its start (one time in four) or from a word's"""
    global _P
    if _P is None: _P = prose()
    l = R.choice(_P)
    if R.random() > .25: l = l[R.choice([0] + [m.end() for m in re.finditer(' ', l)]):]
    return l[:R.randint(6, 60)].encode()
class Walk:
    """random walks of main's machine, its live bytes drawn by their rates"""
    def __init__(w, m, R):
        w.cls, w.tr, w.s0 = m; w.R = R; w.live = {}; w.suf = collections.defaultdict(list); w.most = 5
    def row(w, s):
        if s not in w.live:
            b = [b for b in range(256) if w.tr[s][w.cls[b]] >= 0]; c = []; t = 0
            for x in b: t += A.WT[x]; c.append(t)
            w.live[s] = b, c
        return w.live[s]
    def go(w, n):
        s, o = w.s0, bytearray()
        for _ in range(n):
            b, c = w.row(s)
            if not b: break
            x = b[bisect.bisect(c, w.R.random() * c[-1])]; o.append(x); s = w.tr[s][w.cls[x]]
        return bytes(o), s
    def learn(w, t):
        """a text that matches: what can follow in each state it passes"""
        s = w.s0
        for j, x in enumerate(t):
            if s < 0: return
            if len(w.suf[s]) < 300: w.suf[s].append(t[j:])
            s = w.tr[s][w.cls[x]]
    def text(w, i):
        o, s = w.go(w.R.choice((3, 6, 12, 24, 48)[:w.most])); z = i % 6
        if i % 2 and w.suf.get(s): o += w.R.choice(w.suf[s])
        if z == 1: o += b'\n'
        if z == 2: o += piece(w.R)[:w.R.randrange(1, 30)]
        if z == 3 and o: j = w.R.randrange(len(o)); o = o[:j] + bytes([w.R.choices(range(256), A.WT)[0]]) + o[j + 1:]
        if z == 4 and o: o = o[:-1] + bytes([w.R.choices(range(256), A.WT)[0]])
        return o
    def depth(w, t):
        s = w.s0; n = 0
        for x in t:
            if s < 0: break
            s = w.tr[s][w.cls[x]]; n += s >= 0
        return n
def form_of(k):
    """(form, number of words) of a word list of family.py, or None"""
    return next(((f, n) for f in F.FORMS for n in F.SIZES if k[1] == F.pat(f, n).encode()), None)
def texts(d, k, m, R):
    """the pools, by kind: different texts, N or as many as were found"""
    pool = {z: {} for z in ('M', 'L', 'E', 'PM', 'PF')}; fam = form_of(k); w = Walk(m, R) if m[2] >= 0 else None; seeds = F.words(fam[1]) if fam else []
    if w:
        # a pattern whose VM tries for milliseconds on a text of 40 bytes (`^(?=([ab]+)+#)..`): walks of 12 bytes at most
        A.wr(d + '/ask', [w.text(i) for i in range(600)])
        try: subprocess.run([d + '/x0', 'res', d + '/ask'], capture_output=True, timeout=2)
        except subprocess.TimeoutExpired: w.most = 3
        for s in seeds: w.suf[w.s0].append(s.encode())
    def res(L): A.wr(d + '/ask', L); return [int(z) for z in A.must(d + '/x0', 'res', d + '/ask').split()]
    for turn in range(14 * max(1, N // 8192) if w else 0):
        if all(len(pool[z]) >= N for z in 'MLE'): break
        if turn == 7 and not any(len(pool[z]) >= FEW for z in 'ML'): break
        L = list(dict.fromkeys(w.text(i) for i in range(6000)))
        for t, e in zip(L, res(L)):
            if e >= 0:
                if turn < 3: w.learn(t[:e])
                pool['M'][t] = 1
            else: pool['L' if w.depth(t) >= 3 else 'E'][t] = 1
    if fam:
        import wc
        L = [p.encode() for p in wc.pieces(fam[0][1] == '[', 3 * N, 31, 7)]
    else: L = list(dict.fromkeys(piece(R) for _ in range(3 * N)))
    for t, e in zip(L, res(L)): pool['PM' if e >= 0 else 'PF'][t] = 1
    out = {}; few = {}
    for z, p in pool.items():
        p = list(p)
        if len(p) < FEW: few[z] = len(p); continue
        R.shuffle(p); out[z] = p[:N] + [R.choice(p) for _ in range(N - len(p))]
    return out, few, fam
def emit(exe, k, pre): return K.emit(exe + '/pcrec', k, pre)
def same(a, pa, b, pb): return a.replace(pa, pb) == b
def one(a):
    n, (k, (kind, judge)), dirs, O = a; d = '%s/%d' % (O, n); R = random.Random('freshtext %d %r' % (n, k))
    try:
        t = emit(dirs[0], k, 'Zt')
        if t is None or 'Zt_targets_' not in t: return None
        T = {'Zt': t, 'Zu': emit(dirs[0], k, 'Zu'), 'Zb': emit(dirs[1], k, 'Zb'), 'Zc': emit(dirs[1], k, 'Zc')}; z = emit(dirs[2], k, 'Zb'); moved = z != T['Zb']
        if moved: T['Zm'] = emit(dirs[2], k, 'Zm'); T['Zn'] = emit(dirs[2], k, 'Zn')
        os.makedirs(d); m = A.machine(t); f = A.facts(m, t); f.update(kind=kind, engine=A.st(t, 'Zt', 'ENGINE'), moved=moved)
        same_stamps = all(A.st(q, p, s) == A.st(t, 'Zt', s) for p, q in T.items() for s in ('ENGINE', 'DFA_SCAN')); assert same_stamps, 'engine or scan moved'
        f['table'] = [T.get('Zm', '').count('static const void *const to['), T.get('Zm', '').count('goto *(at == ')]
        for p, q in T.items(): open('%s/%s.c' % (d, p), 'w', encoding='latin-1').write(q); A.must('timeout', '300', 'gcc', '-O2', '-w', '-c', '%s/%s.c' % (d, p), '-o', '%s/%s.o' % (d, p))
        names = list(T)
        for j in range(LAY):       # arms.py's layouts: each arm first in turn, the order and the distances in memory drawn
            r = j % len(names); open(d + '/arms.h', 'w').write(''.join('X(%s)\n' % p for p in names[r:] + names[:r])); A.must('gcc', '-O2', '-w', '-I' + d, '-c', H + '/fresh.c', '-o', d + '/drv.o')
            q = random.Random('freshtext layout %d %d' % (n, j)); o = names[:]; q.shuffle(o); fs = []
            for p in o: open('%s/p%s.s' % (d, p), 'w').write('.text\n.p2align 6\n.skip %d, 0x90\n' % (16 * q.randrange(4) + 64 * q.randrange(256))); fs += ['%s/p%s.s' % (d, p), '%s/%s.o' % (d, p)]
            A.must('gcc', d + '/drv.o', *fs, '-o', '%s/x%d' % (d, j), '-z', 'noexecstack')
        C, few, fam = texts(d, k, m, R); f['few'] = few; f['len'] = {}; f['different'] = {}; f['walks'] = {}; f['texts'] = {}; f['asked'] = [0, 0]
        w = Walk(m, R)
        for z, L in C.items(): f['different'][z] = len(set(L)); f['walks'][z] = len({t[:w.depth(t) + 1] for t in L}) if m[2] >= 0 else 1
        if f['start'] == 'any': al = [t for L in C.values() for t in L]; C['T'] = [b'\n'.join(R.choice(al) for _ in range(200)) for _ in range(40)]
        if fam:
            import wc
            C['W'] = [(s[:-5] + R.choice(F.words(fam[1]))[:9]).encode() for s in wc.pieces(fam[0][1] == '[', 256, 2600, 2)]
        for z in C:           # a cell of dear calls (the VM's tries, not the walk) takes fewer texts: a pass is to take 20 ms at most
            if z in 'TW': continue
            A.wr(d + '/ask', C[z][:1024]); t0 = time.time(); A.must(d + '/x0', 'res', d + '/ask'); C[z] = C[z][:max(64, min(N, int(.02 / max(1e-9, (time.time() - t0 - .003) / 1024))))]; f['texts'][z] = len(C[z])
        for z, L in C.items():
            A.wr('%s/%s' % (d, z), L); f['len'][z] = round(sum(map(len, L)) / len(L), 1); r = [int(q) for q in A.must(d + '/x0', 'check', '%s/%s' % (d, z), '40' if z == 'T' else '3').split()]; f['asked'] = [f['asked'][0] + r[0], f['asked'][1] + r[1]]
        sz = {p: [int(z) for z in A.must('size', '%s/%s.o' % (d, p)).split('\n')[1].split()[:2]] for p in T}; f['obj'] = {p: sum(z) for p, z in sz.items()}; body = lambda t: len(re.sub(r'/\*.*?\*/', '', t, flags=re.S)); f['bytes'] = {p: body(t) for p, t in T.items()}
        return dict(n=n, k=[k[0], k[1].decode('latin-1')], **f)
    except Exception as e: return dict(n=n, k=[k[0], k[1].decode('latin-1')], bad='%s %s' % (type(e).__name__, str(e)[:400]))
def build(base, unitc, mend, O, select='.'):
    os.makedirs(O); P = [(n, x, (base, unitc, mend), O) for n, x in enumerate(K.population().items()) if re.search(select, '%d %s %s' % (n, x[1][0], x[0][1].decode('latin-1')))]
    with ProcessPoolExecutor(8) as X: R = [x for x in X.map(one, P, chunksize=1) if x]
    json.dump(R, open(O + '/pop.json', 'w')); bad = [x for x in R if 'bad' in x]; ok = [x for x in R if 'bad' not in x]
    print('patterns with the walker %d, bad %d; moved by the mend %d; calls an arm compared with main %d, matches %d' % (len(R), len(bad), sum(x['moved'] for x in ok), sum(x['asked'][0] for x in ok), sum(x['asked'][1] for x in ok)))
    print('cells by kind', dict(collections.Counter(z for x in ok for z in x['len']))); print('of these with fewer than %d different texts' % N, dict(collections.Counter(z for x in ok for z, v in x['different'].items() if v < N)), 'fewer than 1,024 different walks', dict(collections.Counter(z for x in ok for z, v in x['walks'].items() if v < 1024)))
    print('cells with fewer texts, for the cost of a call:', [(x['n'], z, v) for x in ok for z, v in x['texts'].items() if v < N])
    for x in bad: print('BAD', x['n'], x['k'], x['bad'])
    return bool(bad)
def timed(O, core, lay, rounds, fn):
    X = {x['n']: x for x in json.load(open(O + '/pop.json')) if 'bad' not in x}; t0 = time.time(); print('load before', os.getloadavg(), 'patterns', len(X), 'cells', sum(len(x['len']) for x in X.values()), flush=True); used = 0
    with open(O + '/' + fn, 'w') as w:
        for j in lay:
            for n, x in X.items():
                r = subprocess.run(['setarch', '-R', 'taskset', '-c', core, '%s/%d/x%d' % (O, n, j), 'time', str(j), str(rounds), str(LEAST), *[q for z in x['len'] for q in (z, '%s/%d/%s' % (O, n, z))]], capture_output=True, text=True, timeout=600); assert r.returncode == 0, (n, r.stderr)
                for l in r.stdout.splitlines(): w.write('%d\t%s\t%d\n' % (n, l, j)); z, _, *v = l.split('\t'); used += float(v[3]) * x['texts'].get(z, 40 if z == 'T' else 256)
            print('placement', j, 'load', os.getloadavg(), '%.0f s' % (time.time() - t0), flush=True)
    return time.time() - t0, used / 1e9 / len(lay)
def learn(O, core, sizes):
    """cells M, L, PF of each pattern, by the number of different texts; `copies`: 64 texts, as often in memory as the largest number: the memory's own share"""
    sizes = [int(z) for z in sizes]; top = max(sizes)
    for x in json.load(open(O + '/pop.json')):
        d = '%s/%d' % (O, x['n']); print('\n%s\n%-4s %-8s' % (x['k'][1][:70], 'kind', 'texts') + ''.join('%26s' % a for a in ('main', 'unit C', 'the mend')[:3 if x['moved'] else 2]) + '   (cycles, wrong guesses a call)')
        for z in ('M', 'L', 'E', 'PF'):
            if x['different'].get(z, 0) < top: print('%-4s only %d different texts' % (z, x['different'].get(z, 0))); continue
            D = open('%s/%s' % (d, z), 'rb').read(); L = []; i = 0
            while i < len(D): q = int.from_bytes(D[i:i + 4], 'little'); L.append(D[i + 4:i + 4 + q]); i += 4 + q
            for name, T in [(str(s), L[:s]) for s in sizes] + [('copies', (L[:64] * (top // 64)))]:
                A.wr(d + '/ask', T); raw = collections.defaultdict(list)
                for j in range(6):
                    for l in A.must('setarch', '-R', 'taskset', '-c', core, '%s/x%d' % (d, j), 'time', str(j), '12', str(top), z, d + '/ask').splitlines(): _, a, *v = l.split('\t'); raw[a].append([float(q) for q in v])
                med = lambda a, i: sorted(r[i] for r in raw[a])[len(raw[a]) // 2]
                print('%-4s %-8s' % (z, name) + ''.join('%17.1f %8.2f' % (med(a, 0), med(a, 2)) for a in ('Zt', 'Zb', 'Zm') if a in raw), flush=True)
if __name__ == '__main__':
    c, *a = sys.argv[1:]
    if c == 'build': sys.exit(build(*a))
    elif c == 'learn': learn(a[0], a[1], a[2:])
    elif c == 'dry':
        w, u = timed(a[0], a[1], range(1), 1, 'dry.tsv'); print('a whole run: about %.0f min' % (LAY * (w + u * (ROUNDS - 1)) / 60))
    else: timed(a[0], a[1], range(*[int(z) for z in a[2:4]]) if a[2:] else range(LAY), ROUNDS, 'raw.%s.tsv' % (a[2] if a[2:] else '0'))
