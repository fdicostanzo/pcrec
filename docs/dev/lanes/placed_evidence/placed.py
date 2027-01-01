"""placed: job 112's programs (../freshtext_evidence/fresh.py) with the code put at every offset of a 64-byte line.
   placed.py build FROM OUT      FROM: 112's folder (sources, objects and texts are taken from there, byte for byte); OUT fresh; 8 cores
   placed.py list OUT            the proof, from nm on every linked program; writes OUT/offsets.tsv; exit 1 unless every placed function takes every offset equally often, and the one drawn
   placed.py plant OUT           the same question to programs placed the way 112 did it (the padding in an object of its own, before the arm's): it has to be refused
   placed.py dry OUT CORE        one placement with all rounds; prints seconds, no cycle      placed.py time OUT CORE     the timed part, and nothing else
What is placed: every function that a call of ZX_search can run, found in gcc's assembly: from ZX_search along each name in a function's text (calls, jumps, addresses). So the walk is among them
wherever gcc put it (ZX__search, ZX_search, ZX_prefilter ..), and so are the VM's match functions. All of an arm's get the same offset in a placement. Not placed: what gcc put in .text.unlikely.
The padding stands right before the function's own `.type`, after gcc's alignment of the function: .p2align 6, .skip K."""
import sys, os, re, json, random, collections, subprocess, itertools
from concurrent.futures import ProcessPoolExecutor
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); F = H + '/../freshtext_evidence'; LAY = 12; OFF = (0, 16, 32, 48)
def must(*a):
    r = subprocess.run(a, capture_output=True, text=True, timeout=600)
    if r.returncode: raise RuntimeError('%s: %s' % (a[:3], (r.stdout + r.stderr)[-400:]))
    return r.stdout
def functions(s, p):
    """(the functions to place, those a call can run that lie in .text.unlikely, {function: alignments to 32 and to 64 inside it})"""
    sec = '.text'; cur = {}; where = {}; tables = set(); refs = collections.defaultdict(set); al = collections.defaultdict(lambda: [0, 0]); name = re.compile(r'(?<![\w.])%s_[\w.]+' % p); table = None
    for l in s.split('\n'):
        m = re.match(r'\t\.(text|section\t([^,\s]+)|data|bss|previous|pushsection|popsection)', l)
        if m: assert m[1] not in ('previous', 'pushsection', 'popsection'); sec = '.text' if m[1] == 'text' else m[2] or m[1]; continue
        if not sec.startswith('.text'):
            m = re.match(r'([\w.]+):', l)      # a table is a step of the way too: who names it reaches the functions it names
            if m: table = m[1]; tables.add(table)
            elif re.match(r'\t\.(quad|long)\t', l) and name.search(l): refs[table] |= set(name.findall(l))
            continue
        m = re.match(r'(%s_[\w.]+):' % p, l)
        if m: cur[sec] = m[1]; where[m[1]] = sec; continue
        f = cur.get(sec)
        if not f: continue
        if l.startswith('\t.'):
            m = re.match(r'\t\.p2align ([56])\b', l)
            if m and sec == '.text': al[f][int(m[1]) - 5] += 1      # one behind a function's end cannot be: gcc aligns a function to 16
            continue
        refs[f] |= set(name.findall(l))
    odd = [t for t in tables if t[:3] != p + '_' and refs[t] & set(where)]; assert not odd, 'functions in a table without a name: %s' % odd
    seen = set(); todo = [p + '_search']
    while todo:
        f = todo.pop()
        if f in seen or f not in where and f not in tables: continue
        seen.add(f); todo += [*refs[f], f + '.cold']      # the cold part is reached by a label without a name
    seen -= tables; return sorted(f for f in seen if where[f] == '.text'), sorted(f for f in seen if where[f] != '.text'), {f: al[f] for f in seen if where[f] == '.text'}
def pad(s, fs, k):
    for f in fs:
        g = '\t.type\t%s, @function\n' % f; assert s.count(g) == 1, f; s = s.replace(g, '\t.p2align 6\n\t.skip %d,0x90\n' % k + g)
    return s
def draw(n, names):
    """{arm: its offset in each placement}: every offset LAY / 4 times, and no two arms at the same one in more than 4 or fewer than 2 of the 12"""
    R = random.Random('placed offsets %d' % n)
    while True:
        o = {p: R.sample(OFF * (LAY // 4), LAY) for p in names}
        if all(2 <= sum(map(int.__eq__, o[a], o[b])) <= 4 for a, b in itertools.combinations(names, 2)): return o
def order(n, j, names):
    """112's draw of a program: the arms' order and their far distance; its near distance is drawn too, to keep the sequence, and not used"""
    q = random.Random('freshtext layout %d %d' % (n, j)); o = names[:]; q.shuffle(o); return [(p, (q.randrange(4), q.randrange(256))[1]) for p in o]
def one(a):
    x, S, O = a; n = x['n']; s = '%s/%d' % (S, n); d = '%s/%d' % (O, n); names = list(x['bytes'])
    try:
        os.makedirs(d); x['off'] = draw(n, names); x['placed'] = {}; x['unlikely'] = {}; x['align'] = {}
        for z in x['len']: os.link('%s/%s' % (s, z), '%s/%s' % (d, z))
        for p in names:
            must('gcc', '-O2', '-w', '-S', '%s/%s.c' % (s, p), '-o', '%s/%s.s' % (d, p)); must('as', '%s/%s.s' % (d, p), '-o', '%s/%s.o' % (d, p))
            assert open('%s/%s.o' % (d, p), 'rb').read() == open('%s/%s.o' % (s, p), 'rb').read(), 'not the object of 112: ' + p
            t = open('%s/%s.s' % (d, p), encoding='latin-1').read(); fs, un, al = functions(t, p); x['placed'][p] = fs; x['unlikely'][p] = un; x['align'][p] = [sum(v[i] for v in al.values()) for i in (0, 1)]
            for k in OFF: open('%s/%s.%d.s' % (d, p, k), 'w', encoding='latin-1').write(pad(t, fs, k)); must('as', '%s/%s.%d.s' % (d, p, k), '-o', '%s/%s.%d.o' % (d, p, k))
        for j in range(LAY):
            r = j % len(names); open(d + '/arms.h', 'w').write(''.join('X(%s)\n' % p for p in names[r:] + names[:r])); must('gcc', '-O2', '-w', '-I' + d, '-c', F + '/fresh.c', '-o', d + '/drv.o'); fs = []
            for p, far in order(n, j, names): open('%s/p%s.s' % (d, p), 'w').write('.text\n.p2align 6\n.skip %d, 0x90\n' % (64 * far)); fs += ['%s/p%s.s' % (d, p), '%s/%s.%d.o' % (d, p, x['off'][p][j])]
            must('gcc', d + '/drv.o', *fs, '-o', '%s/x%d' % (d, j), '-z', 'noexecstack')
        x['again'] = [sum(int(must('%s/x%d' % (d, j), 'check', '%s/%s' % (d, z), '1').split()[i]) for j in (0, LAY - 1) for z in x['len']) for i in (0, 1)]
        return x
    except Exception as e: return dict(n=n, k=x['k'], bad='%s %s' % (type(e).__name__, str(e)[:400]))
def build(S, O):
    os.makedirs(O); X = json.load(open(S + '/pop.json'))
    with ProcessPoolExecutor(8) as P: X = list(P.map(one, [(x, S, O) for x in X if 'bad' not in x], chunksize=1))
    json.dump(X, open(O + '/pop.json', 'w')); ok = [x for x in X if 'bad' not in x]; print('patterns %d, bad %d; cells %d; calls an arm compared with main again %d, matches %d' % (len(X), len(X) - len(ok), sum(len(x['len']) for x in ok), sum(x['again'][0] for x in ok), sum(x['again'][1] for x in ok)))
    for x in X:
        if 'bad' in x: print('BAD', x['n'], x['k'], x['bad'])
    return len(ok) != len(X)
def good(X): return [x for x in X if 'bad' not in x]
def offsets(exe):
    """{function: address mod 64}"""
    return {l.split()[2]: int(l.split()[0], 16) % 64 for l in must('nm', exe).splitlines() if len(l.split()) == 3 and l.split()[1] in 'tT'}
def ask(a):
    """(n, {arm: [offsets of its placed functions in each placement]}) of the programs as built, or placed as 112 did"""
    x, O, old = a; d = '%s/%d' % (O, x['n']); T = []
    for j in range(LAY):
        e = '%s/x%d' % (d, j)
        if old:
            e = d + '/plant'; fs = []
            for p, far in order(x['n'], j, list(x['off'])): open('%s/q%s.s' % (d, p), 'w').write('.text\n.p2align 6\n.skip %d, 0x90\n' % (x['off'][p][j] + 64 * far)); fs += ['%s/q%s.s' % (d, p), '%s/%s.o' % (d, p)]
            must('gcc', d + '/drv.o', *fs, '-o', e, '-z', 'noexecstack')
        T.append(offsets(e))
    return x['n'], {p: [[t[f] for f in x['placed'][p]] for t in T] for p in x['off']}
def listing(O, old=False):
    X = json.load(open(O + '/pop.json')); bad = [(x['n'], '-', 'not built', x['bad'][:80]) for x in X if 'bad' in x] or [] if X else [(0, '-', 'no pattern', '')]; X = good(X); ways = collections.defaultdict(collections.Counter)
    with ProcessPoolExecutor(8) as P: L = dict(P.map(ask, [(x, O, old) for x in X], chunksize=4))
    for x in X:
        for p, t in L[x['n']].items():
            fs = x['placed'][p]; cols = list(zip(*t)); even = p + '_search' in fs and all(collections.Counter(c) == {k: LAY // 4 for k in OFF} for c in cols); drawn = old or all(list(c) == x['off'][p] for c in cols)
            ways[p][min(len(set(c)) for c in cols)] += 1
            if not even or not drawn: bad.append((x['n'], p, 'not even' if not even else 'not as drawn', [sorted(collections.Counter(c).items()) for c in cols][:2]))
    if not old:
        with open(O + '/offsets.tsv', 'w') as w: w.write(''.join('%d\t%s\t%d\t%d\n' % (x['n'], p, j, t[j][0]) for x in X for p, t in L[x['n']].items() for j in range(LAY)))
    print('%s: patterns %d, programs %d, arms of a pattern %d, placed functions %d' % ('PLANT, placed as 112 did' if old else 'LISTING', len(X), len(X) * LAY, sum(map(len, L.values())), sum(len(f) for x in X for f in x['placed'].values())))
    for p in ways: print('  %s: patterns whose functions take 1, 2, 3, 4 offsets: %s' % (p, ', '.join(str(ways[p][i]) for i in (1, 2, 3, 4))))
    print('  %s: %d arms of a pattern are not at 0, 16, 32, 48 equally often%s' % ('REFUSED' if bad else 'EVEN', len(bad), ''.join('\n    e.g. %d %s %s %s' % b for b in bad[:3]))); return bool(bad)
def aligned(O):
    """the loops that gcc keeps on their line: nothing is done about them"""
    X = good(json.load(open(O + '/pop.json'))); print('alignments gcc wrote inside placed functions; to 64: the code from there on keeps its place whatever the padding; to 32: it has two places')
    for e in ('dfa', 'vm'):
        for p in ('Zt', 'Zu', 'Zb', 'Zc', 'Zm', 'Zn'):
            v = [x for x in X if x['engine'] == e and p in x['align']]; print('  %-3s %s: %3d patterns; to 64: %3d; to 32 but not 64: %3d; none: %3d; with a runnable function in .text.unlikely: %3d' % (e, p, len(v), sum(x['align'][p][1] > 0 for x in v), sum(x['align'][p][1] == 0 < x['align'][p][0] for x in v), sum(x['align'][p] == [0, 0] for x in v), sum(bool(x['unlikely'][p]) for x in v)))
def timed(O, core, lay, fn):
    sys.path[:0] = [F]; import fresh; assert (fresh.ROUNDS, fresh.LEAST) == (12, 8192); return fresh.timed(O, core, lay, fresh.ROUNDS, fn)
if __name__ == '__main__':
    c, *a = sys.argv[1:]
    if c == 'build': sys.exit(build(*a))
    if c == 'list': r = listing(a[0]); aligned(a[0]); sys.exit(r)
    if c == 'plant': r = listing(a[0], True); print('plant', 'caught' if r else 'NOT CAUGHT'); sys.exit(not r)
    if c == 'dry': print('a whole run: about %.0f s' % (LAY * timed(a[0], a[1], range(1), 'dry.tsv')[0]))
    elif c == 'time': timed(a[0], a[1], range(LAY), 'raw.0.tsv')
