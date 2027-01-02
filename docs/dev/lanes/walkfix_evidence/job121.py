"""walkfix, job 121: lists of 2 to 12 words, timed as job 115 was (../placed_evidence/placed.py; texts by ../freshtext_evidence/fresh.py), 32,768 fresh texts a cell.
   job121.py build MAIN UNITC FINAL F2 OUT     the four hold pcrec; OUT fresh; WORKERS (2) processes     job121.py show OUT      patterns and cells by class, which arms each has
   job121.py verdict OUT [CELLS.tsv]           LISTS_RULE.md's reading      job121.py selftest OUT SCRATCH      made-up cycles through the same reader; SCRATCH fresh
Arms: Zt Zu main, Zb Zc unit C, Zm Zn 5f2d750ff where its text is another, Zf Zg that with f2.diff where its text is neither. Where an arm has no text of its own the numbers of the same text stand for it
(`same` in pop.json)."""
import sys, os, re, json, random, collections, importlib.util, statistics as st
from concurrent.futures import ProcessPoolExecutor
sys.dont_write_bytecode = True; os.environ['FRESH_N'] = '32768'
H = os.path.dirname(os.path.abspath(__file__)); L = H + '/..'; sys.path[:0] = [L + '/freshtext_evidence', L + '/placed_evidence']
import fresh, placed
K = fresh.K; A_ = fresh.A
WORDS = {'many': 'error warning panic timeout refused denied killed busy invalid missing overflow closed'.split(),                # every word another first letter
         'three': 'error fatal warning failed errno warned fault except worker forbidden expired failure'.split(),               # e f w
         'four': 'error fatal warning timeout failed errno warned token fault except trap worker'.split()}                       # e f w t
SIZES = {'many': (2, 3, 4, 5, 6, 8, 12), 'three': (4, 5, 6, 8, 12), 'four': (5, 6, 8, 12)}
FORMS = {'^.*(..)': '^.*(?:%s)', '(?m)^.*(..)': '(?m)^.*(?:%s)', '^[a-z]*(..)$': '^[a-z]*(?:%s)$', '(?i)^.*(..)': '(?i)^.*(?:%s)', '(?m)^[^,]*(..)$': '(?m)^[^,]*(?:%s)$'}
MORE = {'^[^,]*(..)$': '^[^,]*(?:%s)$', '(?s)^.*(..)$': '(?s)^.*(?:%s)$', '(?m)^[^,]*(..)': '(?m)^[^,]*(?:%s)'}                   # F3's class, and the same without the `$`
NL = ('(?m)^[^,]*(..)$', '^[^,]*(..)$', '(?s)^.*(..)$')
def rows():
    """(set, size, form, pattern)"""
    for s, ns in SIZES.items():
        for n in ns:
            for f, p in FORMS.items(): yield s, n, f, p % '|'.join(WORDS[s][:n])
    for s, n in (('many', 3), ('many', 8), ('three', 8)):
        for f, p in MORE.items(): yield s, n, f, p % '|'.join(WORDS[s][:n])
ROWS = list(rows()); AT = {p.encode(): (f, (s, n)) for s, n, f, p in ROWS}
class Lists:                # what fresh.py asks of family.py
    @staticmethod
    def words(k): return WORDS[k[0]][:k[1]]
fresh.F = Lists; fresh.form_of = lambda k: AT.get(k[1])
def one(a):
    n, dirs, O = a; s, size, form, p = ROWS[n]; k = ('', p.encode()); S = O + '/src'
    x = fresh.one((n, (k, ('lists', b'-')), dirs[:3], S))
    if x is None: return dict(n=n, k=['', p], bad='main has no walker')
    if 'bad' in x: return x
    try:
        x.update(set=s, size=size, form=form, firsts=len({w[0] for w in WORDS[s][:size]})); d = '%s/%d' % (S, n); T = {z: open('%s/%s.c' % (d, z), encoding='latin-1').read() for z in x['bytes']}
        t = K.emit(dirs[3] + '/pcrec', k, 'Zf'); as_ = lambda z: T[z].replace(z, 'Zf').replace(z.upper(), 'ZF') if z in T else None
        x['same'] = {'m': 'm' if 'Zm' in T else 'b', 'f': next((z[1] for z in ('Zm', 'Zb') if as_(z) == t), 'f')}
        if x['same']['f'] == 'f':
            for z in ('Zf', 'Zg'): open('%s/%s.c' % (d, z), 'w', encoding='latin-1').write(K.emit(dirs[3] + '/pcrec', k, z)); A_.must('timeout', '300', 'gcc', '-O2', '-w', '-c', '%s/%s.c' % (d, z), '-o', '%s/%s.o' % (d, z)); x['bytes'][z] = len(t); x['obj'][z] = sum(int(q) for q in A_.must('size', '%s/%s.o' % (d, z)).split('\n')[1].split()[:2])
        return placed.one((x, S, O + '/prog'))
    except Exception as e: return dict(n=n, k=['', p], bad='%s %s' % (type(e).__name__, str(e)[:400]))
def build(*a):
    *dirs, O = a; os.makedirs(O + '/src'); os.makedirs(O + '/prog')
    with ProcessPoolExecutor(int(os.environ.get('WORKERS', 2))) as P: X = list(P.map(one, [(n, dirs, O) for n in range(len(ROWS))], chunksize=1))
    json.dump(X, open(O + '/prog/pop.json', 'w')); bad = [x for x in X if 'bad' in x]; ok = [x for x in X if 'bad' not in x]
    print('patterns %d, bad %d; cells %d; calls an arm compared with main %d, matches %d, again in the placed programs %d' % (len(X), len(bad), sum(len(x['len']) for x in ok), *[sum(x['asked'][i] for x in ok) for i in (0, 1)], sum(x['again'][0] for x in ok)))
    for x in bad: print('BAD', x['n'], x['k'], x['bad'])
    show(O + '/prog'); return bool(bad)
def show(O):
    X = placed.good(json.load(open(O + '/pop.json'))); C = collections.defaultdict(list)
    for x in X: C[x['set'], x['firsts'], x['size']].append(x)
    print('set, first letters, words: patterns; the text of 5f2d750ff is another than unit C\'s; F2 moves it; F2\'s text is unit C\'s, one of its own; object bytes main / unit C / 5f2d750ff / F2, summed')
    o = lambda x, a: x['obj'][dict(t='Zt', b='Zb', m='Zm', f='Zf')[x['same'].get(a, a)]]
    for k, v in C.items(): print('  %-6s %2d %2d: %2d; %2d; %2d; %2d, %2d; %s' % (*k, len(v), sum(x['same']['m'] == 'm' for x in v), sum(x['same']['f'] != x['same']['m'] for x in v), sum(x['same']['f'] == 'b' for x in v), sum(x['same']['f'] == 'f' for x in v), ' / '.join(str(sum(o(x, a) for x in v)) for a in 'tbmf')))
    print('cells by kind of text', dict(collections.Counter(z for x in X for z in x['len'])), 'with fewer different texts than 32,768:', dict(collections.Counter(z for x in X for z, v in x['different'].items() if v < 32768)))
# ---- the reading ----
ARMS = ('tu', 'bc', 'mn', 'fg')
def load(O):
    s = importlib.util.spec_from_file_location('placed_ana', L + '/placed_evidence/ana.py'); A = importlib.util.module_from_spec(s); s.loader.exec_module(A)
    A.load(O)                   # refuses a run that is not whole or not evenly placed
    X = {x['n']: x for x in placed.good(json.load(open(O + '/pop.json')))}; raw = collections.defaultdict(list); C = []
    for l in open(O + '/raw.0.tsv'): n, z, a, *v, j = l.rstrip('\n').split('\t'); raw[int(n), z, a[1:]].append([float(q) for q in v[:3]])
    for n, x in X.items():
        for z in x['len']:
            r = dict(n=n, z=z, set=x['set'], firsts=x['firsts'], size=x['size'], form=x['form'], p=x['k'][1], moved=x['same']['f'] != x['same']['m'], listed=x['same']['m'] == 'm', learnt=z in ('M', 'L', 'E', 'PM', 'PF') and x['different'][z] < 1024)
            for a, b in ARMS:
                s = x['same'].get(a, a); q = [[st.median(t[i] for t in raw[n, z, w]) for i in range(3)] for w in {'t': 'tu', 'b': 'bc', 'm': 'mn', 'f': 'fg'}[s]]; r[a] = [(q[0][i] + q[1][i]) / 2 for i in range(3)]; r[a + '~'] = abs(q[0][0] - q[1][0])
            C.append(r)
    return C
med = lambda v, f: st.median(f(r) for r in v)
def ask(v, a, b):
    """text a against text b over the cells v: (word, cycles, part, noise in cycles, noise in parts)"""
    d = med(v, lambda r: r[a][0] - r[b][0]); q = med(v, lambda r: r[a][0] / r[b][0] - 1); nd = max(med(v, lambda r: r[s + '~']) for s in (a, b)); nq = max(med(v, lambda r: r[s + '~'] / r[s][0]) for s in (a, b))
    return 'DEARER' if q > max(.02, nq) and d > max(.5, nd) else 'CHEAPER' if -q > max(.02, nq) and -d > max(.5, nd) else 'even', d, q, nd, nq
def line(k, v, a, b): w, d, q, nd, nq = ask(v, a, b); return '  %-38s %3d cells  %8.1f to %8.1f  %+7.1f cycles %+6.1f %%  noise %5.1f, %4.1f %%  wrong %6.2f to %6.2f  instr %6.0f to %6.0f  %s' % (k, len(v), med(v, lambda r: r[b][0]), med(v, lambda r: r[a][0]), d, 100 * q, nd, 100 * nq, med(v, lambda r: r[b][2]), med(v, lambda r: r[a][2]), med(v, lambda r: r[b][1]), med(v, lambda r: r[a][1]), w)
def by(v, *f):
    G = collections.defaultdict(list)
    for r in v: G[tuple(r[x] for x in f)].append(r)
    return dict(sorted(G.items(), key=str))
def read(O, fn=None, say=print):
    """(the word for F2, {first letters: word}, the word for F3)"""
    everything = load(O); C = [r for r in everything if not r['learnt']]; V = [r for r in C if r['moved']]; deciding = {}
    say('\ncells with fewer than 1,024 different texts, which the processor learns: %d of %d; by themselves, in nothing below' % (len(everything) - len(C), len(everything)))
    for k, v in by([r for r in everything if r['learnt'] and r['moved']], 'firsts', 'z').items(): say(line('learnt: ' + ' '.join(map(str, k)), v, 'm', 'f'))
    say('\nF2: the text of 5f2d750ff against the text with the fix, on the %d cells of %d patterns that the fix moves. DEARER speaks for the fix.' % (len(V), len({r['n'] for r in V})))
    for name, f in (('first letters', ('firsts',)), ('first letters, text', ('firsts', 'z')), ('first letters, words', ('firsts', 'size')), ('form', ('form',)), ('first letters, form', ('firsts', 'form')), ('text', ('z',))):
        say(' by %s' % name)
        for k, v in by(V, *f).items():
            say(line(' '.join(map(str, k)), v, 'm', 'f'))
            if name in ('first letters', 'first letters, text'): deciding.setdefault(k[0], []).append(ask(v, 'm', 'f')[0])
    per = {k: 'for' if 'DEARER' in w and 'CHEAPER' not in w else 'against' if 'CHEAPER' in w and 'DEARER' not in w else 'even' if set(w) == {'even'} else 'mixed' for k, w in deciding.items()}; s = set(per.values())
    f2 = 'NOTHING MOVED' if not V else 'F2 STANDS' if s <= {'for', 'even'} and 'for' in s else 'F2 FALLS' if s <= {'against', 'even'} and 'against' in s else 'OPEN' if s == {'even'} else 'NARROWER'
    say(' by first letters: %s' % per)
    for a, b, t in (('m', 't', '5f2d750ff against main'), ('f', 't', 'with the fix against main'), ('m', 'b', '5f2d750ff against unit C')):
        say('\n%s, all lists, by first letters and by form' % t)
        for k, v in [*by(C, 'firsts').items(), *by(C, 'form').items(), *by(C, 'z').items()]: say(line(' '.join(map(str, k)), v, a, b))
    N = [r for r in C if r['form'] in NL and r['listed'] and r['firsts'] >= 5]; say('\nF3: a free run that holds the newline, and `$`; lists that stay lists with the fix: %d cells' % len(N)); f3 = []
    for a, b, t in (('m', 't', 'against main'), ('m', 'b', 'against unit C')):
        for k, v in [(('all',), N), *by(N, 'z').items(), *by(N, 'form').items()]:
            if v: say(line(t + ' ' + ' '.join(k), v, a, b)); f3 += [ask(v, a, b)[0]] * (a + b == 'mt' and k[0] in ('all', *'MLET', 'PM', 'PF', 'W'))
    w3 = 'NO CELL' if not N else 'F3 IS A LOSS' if 'DEARER' in f3 else 'F3 IS NONE'
    if fn: open(fn, 'w').write('n\tset\tfirsts\tsize\tform\ttext\tmoved\t' + '\t'.join('%s_%s' % (q, a) for q in ('cyc', 'ins', 'wrong') for a in 'tbmf') + '\tpattern\n' + ''.join('%d\t%s\t%d\t%d\t%s\t%s\t%d\t%s\t%s\n' % (r['n'], r['set'], r['firsts'], r['size'], r['form'], r['z'], r['moved'], '\t'.join('%.2f' % r[a][i] for i in range(3) for a in 'tbmf'), r['p']) for r in everything))
    say('\nVERDICT: %s %s; %s' % (f2, per, w3)); return f2, per, w3
def selftest(O, D):
    P = {x['n']: x for x in placed.good(json.load(open(O + '/pop.json')))}; R = random.Random(4); bad = 0; base = {(n, z): R.uniform(60, 400) for n, x in P.items() for z in x['len']}
    few = lambda x: x['firsts'] < 5; lst = {'Zm', 'Zn'}; nl = lambda x: x['form'] in NL and x['firsts'] >= 5
    for name, cost, want in (('the lists cost 8 percent more where F2 moves them', lambda x, p: 1.08 if few(x) and p in lst else 1, ('F2 STANDS', 'F3 IS NONE')), ('the lists gain 8 percent there', lambda x, p: .92 if few(x) and p in lst else 1, ('F2 FALLS', 'F3 IS NONE')),
                             ('dearer at three first letters, cheaper at four', lambda x, p: 1 if p not in lst or not few(x) else 1.08 if x['firsts'] < 4 else .92, ('NARROWER', 'F3 IS NONE')), ('one text four times', lambda x, p: 1, ('OPEN', 'F3 IS NONE')),
                             ('only the newline class loses', lambda x, p: 1.1 if nl(x) and p in lst else 1, ('OPEN', 'F3 IS A LOSS'))):
        d = D + '/' + name.replace(' ', '_').replace(',', ''); os.makedirs(d); json.dump(list(P.values()), open(d + '/pop.json', 'w')); open(d + '/offsets.tsv', 'w').write(open(O + '/offsets.tsv').read())
        with open(d + '/raw.0.tsv', 'w') as w:
            for (n, z), t in base.items():
                for p in P[n]['bytes']:
                    for j in range(placed.LAY): w.write('%d\t%s\t%s\t%.2f\t%.2f\t1.000\t1.00\t%d\n' % (n, z, p, t * cost(P[n], p) * (1 + R.gauss(0, .004)), t, j))
        g = read(d, None, lambda s: None); ok = (g[0], g[2]) == want; bad += not ok; print('PLANT %s: %s%s' % (name, g, '' if ok else '   WANTED %s' % (want,)))
    print('selftest', 'FAILS' if bad else 'holds'); return bool(bad)
if __name__ == '__main__':
    c, *a = sys.argv[1:]; sys.exit(build(*a) if c == 'build' else selftest(*a) if c == 'selftest' else show(*a) if c == 'show' else bool(read(*a) and 0))
