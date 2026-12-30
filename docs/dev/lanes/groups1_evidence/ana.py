# A FIRST LOOK, not a verdict: no switch hangs on it. Fixed before any data: a cell is SLOWER / FASTER when dfa/today is beyond 1.044 (or 1/1.044) AND beyond
# the text kind's noise floor (1 + the 95th percentile of |again/today - 1|, the same program compiled twice).
import sys, math, collections
from statistics import median
v = collections.defaultdict(list); m = {}; order = []
for l in open(sys.argv[1]):
    q, i, t, k, a, ns = l.split('\t'); v[i, t, int(a)].append(float(ns)); m[i, t] = int(k)
    if i not in order: order.append(i)
kind = {'A': 'the record alone', 'F': 'its own text, 4 KB', 'S': 'one match behind 4 KB prose', 'N': 'prose, no match', 'D': 'spoiled own text, no match'}
rows = {t: [(i, m[i, t], [median(v[i, t, a]) / max(m[i, t], 1) for a in range(5)]) for i in order if (i, t, 0) in v] for t in kind}
print('ns a match (a text without one: ns a text), medians: today / dfa / DFA without groups / PCRE2 JIT / today again')
for t, r in rows.items():
    if not r: continue
    dist = sorted(abs(x[4] / x[0] - 1) for _, _, x in r); floor = 1 + dist[min(len(dist) - 1, math.ceil(.95 * len(dist)) - 1)]; bar = max(floor, 1.044)
    q = [x[1] / x[0] for _, _, x in r]; s = sum(y > bar for y in q); f = sum(y < 1 / bar for y in q)
    print('\n== %s: %d patterns, floor %.3f; dfa/today median %.3f, least %.3f, most %.3f; FASTER %d, SLOWER %d; dfa/JIT median %.2f; dfa/no groups median %.2f' % (kind[t], len(r), floor, median(q), min(q), max(q), f, s, median(x[1] / x[3] for _, _, x in r), median(x[1] / x[2] for _, _, x in r)))
    for (i, k, x), y in zip(r, q): print('%-15s %4d | %11.1f %10.1f %10.1f %10.1f %11.1f | %6.3f %s' % (i, k, *x, y, 'SLOWER' if y > bar else ''))
