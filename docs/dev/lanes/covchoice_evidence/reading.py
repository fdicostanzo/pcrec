"""covchoice2: a READING of the VOID run (rulings R-1), each unit with its own noise.  python3 -I reading.py SCRATCH gcc|clang
Natural mean = the mean of the four natural texts. For arms A, B of a unit: diff = natural mean of A - B, in cycles a byte;
noise = the largest of |UNA2 - UNA| (natural mean, the unit's own null), the half range over the four code placements of the
per-placement diff, and 0.05. SLOWER/FASTER = |diff| over noise. Judges nothing (covchoice_rule.md's verdict is VOID)."""
import collections, os, statistics as st, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ana
D, CC = sys.argv[1:3]; R, V, _, _ = ana.load(D, f'{D}/times.{CC}.out'); P, F = ana.figures(V, 0); NAT, LAY = ana.NAT, ana.LAY
has = lambda i, a: (i, 'prose', a) in F
def nm(i, a): return st.mean(F[i, t, a] for t in NAT)
def pl(i, a): return [st.mean(P[i, t, a][z] for t in NAT) for z in LAY]
def cmp(i, a, b, ts=NAT):
    ts = [t for t in ts if (i, t, a) in F and (i, t, b) in F]
    if not ts: return None
    d = st.mean(F[i, t, a] - F[i, t, b] for t in ts); q = [st.mean(P[i, t, a][z] - P[i, t, b][z] for t in ts) for z in LAY]
    n = max(abs(st.mean(F[i, t, 'UNA2'] - F[i, t, 'UNA'] for t in ts)), (max(q) - min(q)) / 2, .05); return d, n
def tally(I, a, b, ts=NAT):
    X = [(i, *cmp(i, a, b, ts)) for i in I if has(i, a) and cmp(i, a, b, ts)]; s = sorted((d for _, d, n in X if d > n), reverse=True); f = sorted(d for _, d, n in X if d < -n)
    w = sum(int(R[i]['weight']) for i, d, n in X if d > n)
    m = lambda v: '%6.2f %6.2f %6.2f' % (sum(v), st.median(v), max(v, key=abs)) if v else '     -      -      -'
    return '%3d | slower %3d (%3d patterns) sum median worst %s | faster %3d %s | mean %+.2f' % (len(X), len(s), w, m(s), len(f), m(f), st.mean(d for _, d, n in X) if X else 0)
pop = [i for i in R if R[i]['group'] == 'pop']; form = lambda *f: [i for i in pop if R[i]['form'] in f]
stop = lambda i: float(R[i]['m_stop']); BINS = ((0, .02), (.02, .1), (.1, .35), (.35, .7), (.7, 1.01))
import re
def ncmp(i):  # compares written in the walk's loop
    t = open(f'{D}/s/{i}.COV.c', encoding='latin-1').read(); q = re.search(r'#define RX_MF\d+_WV\((\w+), \w+, (\w+)\) (while .*)', t)
    return 99 if not q or 'st[' in q[3] else len(re.findall(re.escape(q[1]) + r'\[', q[3]))
if __name__ == '__main__':
    print('== 1. today (COV) against the old scan (UNA), natural mean'); 
    for f in ana.FORMS: print('%-15s %s' % (f, tally(form(f), 'COV', 'UNA')))
    for x in ('none', 'dense', 'near', 'short'):
        print('-- made text', x, '(cycles a call)' if x == 'short' else '')
        for f in ana.FORMS: print('%-15s %s' % (f, tally(form(f), 'COV', 'UNA', (x,))))
    for f in (('walk',), ('walk-table',), ('hop',)):
        print('-- by share of the searched set,', *f)
        for a, b in BINS: print('  %.2f-%.2f %s' % (a, b, tally([i for i in form(*f) if a <= stop(i) < b], 'COV', 'UNA')))
    print('== 2. cures against today, natural mean; then no match; then dense; then near')
    for a, f in (('C67', 'walk'), ('ASM', 'walk'), ('TAB', 'walk'), ('TA', 'walk'), ('ASM', 'walk-table'), ('C68', 'hop'), ('NOH', 'hop'), ('HBR', 'hop')):
        for t in (NAT, ('none',), ('dense',), ('near',)): 
            if any(has(i, a) for i in form(f)): print('%-4s %-11s %-6s %s' % (a, f, 'nat' if t is NAT else t[0], tally(form(f), a, 'COV', t)))
        if any(has(i, a) for i in form(f)): print('%-4s %-11s vs old scan nat %s' % (a, f, tally(form(f), a, 'UNA')))
    for a in ('TA', 'TAB', 'ASM', 'C67'):
        if not any(has(i, a) for i in form('walk')): continue
        print('-- walk,', a, 'against today by share of the searched set')
        for x, y in BINS: print('  %.2f-%.2f %s' % (x, y, tally([i for i in form('walk') if x <= stop(i) < y], a, 'COV')))
        print('-- walk,', a, 'against today by compares')
        for c in sorted({ncmp(i) for i in form('walk')}): print('  %2d %s' % (c, tally([i for i in form('walk') if ncmp(i) == c], a, 'COV')))
    print('== 3. one cut on the share: TA under it, today over it (walk)')
    W = form('walk')
    for c in (0, .02, .05, .1, .15, .2, .25, .3, .35, .4, .5, .6, .7, .8, 1.01):
        L = [(d, i) for i in W if stop(i) < c for d, n in [cmp(i, 'TA', 'COV')] if d > n]; tot = st.mean(nm(i, 'TA' if stop(i) < c else 'COV') for i in W)
        N = [i for i in W if stop(i) < c for q in [cmp(i, 'TA', 'COV', ('none',))] if q and q[0] > q[1]]
        U = [(d, i) for i in W for d, n in [cmp(i, 'TA' if stop(i) < c else 'COV', 'UNA')] if d > n]
        print('  cut %.2f: %3d take TA; mean %.3f; slower than today %2d worst %+.2f; no match slower than today %2d; slower than the old scan %2d worst %+.2f' % (c, sum(stop(i) < c for i in W), tot, len(L), max(L)[0] if L else 0, len(N), len(U), max(U)[0] if U else 0))
    print('== units (walk): id share compares patterns | COV UNA TA TAB ASM C67 nat | TA-COV noise | none COV TA | pattern')
    for i in sorted(W, key=stop):
        d, n = cmp(i, 'TA', 'COV'); g = lambda a: '%6.2f' % nm(i, a) if has(i, a) else '     -'
        print('  %s %.3f %2d %3s | %s | %+6.2f %.2f %s | %s | %s' % (i, stop(i), ncmp(i), R[i]['weight'], ' '.join(map(g, ('COV', 'UNA', 'TA', 'TAB', 'ASM', 'C67'))), d, n, 'SLOWER' if d > n else 'faster' if d < -n else 'even', ' '.join('%5.2f' % F[i, 'none', a] if (i, 'none', a) in F else '    -' for a in ('COV', 'TA')), R[i]['pattern_esc'][:50]))
