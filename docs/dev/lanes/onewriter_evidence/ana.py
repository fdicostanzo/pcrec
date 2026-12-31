"""onewriter step 1: the verdict by VERDICT_RULE.md.   ana.py OUTDIR [-v]"""
import sys, json, glob, collections, statistics as st
O = sys.argv[1]; X = {x['n']: x for x in json.load(open(O + '/pop.json'))}; V = collections.defaultdict(dict)
raw = collections.defaultdict(list)
for f in sorted(glob.glob(O + '/time.*.tsv')):
    one = {}
    for l in open(f): n, k, a, *v = l.split('\t'); v = [float(z) for z in v]; key = (int(n), k, a[1:]); one[key] = min(one.get(key, v), v)
    for k, v in one.items(): raw[k].append(v)
C = collections.defaultdict(dict); MISS = collections.defaultdict(dict)
for (n, k, a), v in raw.items(): C[n, k][a] = st.median(z[0] for z in v); MISS[n, k][a] = st.median(z[2] for z in v)
p95 = sorted(abs(c['u'] - c['t']) / c['t'] for c in C.values())[int(.95 * len(C))]
band = {q: max(3, abs(c['u'] - c['t']), p95 * c['t']) for q, c in C.items()}
def tally(cells, a, b='t'):
    w = l = 0; s = 0
    for q in cells:
        d = C[q][a] - C[q][b]; w += d < -band[q]; l += d > band[q]; s += max(-200, min(200, d))
    return w, l, s
def show(name, cells, b='t', arms='lsc'):
    if not cells: return
    r = []
    for a in arms:
        w, l, s = tally(cells, a, b); r.append('%s: better %4d worse %4d of %4d, %+7.2f cyc a unit' % (a, w, l, len(cells), s / len(cells)))
    print('%-34s %s' % (name, ' | '.join(r)))
print('patterns', len({q[0] for q in C}), 'cells', len(C), 'the noise |u-t|: median %.2f cycles, p95 %.1f %% of t' % (st.median(abs(c['u'] - c['t']) for c in C.values()), 100 * p95), 'median t %.1f' % st.median(c['t'] for c in C.values()))
A = list(C)
for b, arms in (('t', 'ulsc'), ('l', 'sc')):
    print('--- against', b); show('all', A, b, arms)
    for k in ('M1', 'M', 'L', 'E', 'T'): show('  ' + k, [q for q in A if q[1] == k], b, arms)
    f = lambda t: [q for q in A if t(X[q[0]])]
    show('  a state stays, 10 bytes or more', f(lambda x: x['stay'] >= 10), b, arms); show('  2 to 9', f(lambda x: 2 <= x['stay'] <= 9), b, arms); show('  1', f(lambda x: x['stay'] == 1), b, arms); show('  none stays', f(lambda x: x['stay'] == 0), b, arms)
    for lo, hi in ((0, 2), (3, 3), (4, 5), (6, 999)): show('  ways on %d..%d' % (lo, hi), f(lambda x: lo <= x['ways'] <= hi), b, arms)
    for e in ('dfa', 'vm'): show('  engine ' + e, f(lambda x: x['engine'] == e), b, arms)
print('--- one fact, chosen on the even ranks, judged on the odd')
R = sorted({q[0] for q in C}, key=lambda n: (X[n]['states'], n)); even = set(R[::2])
for a in 'lsc':
    best = None
    for fact in ('states', 'stay', 'ways', 'classes', 'multi', 'surprise'):
        for v in sorted({X[n][fact] for n in even}):
            for s in (1, -1):
                sel = [q for q in A if q[0] in even and s * X[q[0]][fact] <= s * v]; w, l, c = tally(sel, a)
                if best is None or w - l > best[0]: best = (w - l, fact, '<=' if s == 1 else '>=', v)
    _, fact, op, v = best; J = [q for q in A if q[0] not in even and (X[q[0]][fact] <= v if op == '<=' else X[q[0]][fact] >= v)]; w, l, c = tally(J, a); rest = [q for q in A if q[0] not in even and q not in set(J)]; w2, l2, _ = tally(rest, a) if rest else (0, 0, 0)
    print('%s: %s %s %s; judged: better %d worse %d of %d (%.1f %% worse), %+.2f cycles a unit; left out: better %d worse %d of %d -> %s' % (a, fact, op, v, w, l, len(J), 100 * l / max(1, len(J)), c / max(1, len(J)), w2, l2, len(rest), 'tells' if l <= .05 * len(J) and w >= 2 * l and w else 'does NOT tell'))
sz = lambda k, a: [X[n][k]['Z' + a] - X[n][k]['Zt'] for n in R]
for k in ('bytes', 'text'): print(k, 'against t, median (least..most):', '; '.join('%s %+d (%+d..%+d)' % (a, st.median(sz(k, a)), min(sz(k, a)), max(sz(k, a))) for a in 'lsc'), '; t median', st.median(X[n][k]['Zt'] for n in R))
if '-v' in sys.argv:
    for a in 'lsc':
        print('--- worst for', a)
        for q in sorted(A, key=lambda q: C[q]['t'] - C[q][a])[:14]:
            x = X[q[0]]; print('%-3s %-46.46r %-3s t %7.1f u %7.1f l %7.1f s %7.1f c %7.1f  wrong %.2f %.2f %.2f %.2f | states %d stay %d ways %d %s' % (q[1], x['k'][1], x['engine'], *[C[q][z] for z in 'tulsc'], *[MISS[q][z] for z in 'tlsc'], x['states'], x['stay'], x['ways'], 'multi' if x['multi'] else ''))
