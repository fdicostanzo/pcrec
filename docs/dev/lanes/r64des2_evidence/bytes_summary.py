#!/usr/bin/env python3
"""r64des2: summarise bytes_per_call.tsv into walk_vector.md §3.4's tables.
Bytes are bytes the B piece STEPPED OVER (a trip's L). A vector at width 16
can take a trip's bytes in blocks only where L >= 16; shorter trips are the
helper's entry test and the scalar body (vany's shape). So:
  (C) reaches   first-trip bytes in trips of L >= 16
  (B) reaches   those plus later-trip bytes in trips of L >= 16
  (B) - (C)     later_ge16: what separates them (r390 F4)
Usage: bytes_summary.py bytes_per_call.tsv"""
import sys, collections
rows = [l.rstrip('\n').split('\t') for l in open(sys.argv[1])][1:]
rows = [r for r in rows if len(r) == 16]
by = collections.defaultdict(lambda: [0] * 13)
pp = collections.defaultdict(dict)
for r in rows:
    v = list(map(int, r[2:15]))
    for k in range(13): by[r[1]][k] += v[k]
    pp[r[0]][r[1]] = v
order = ['prose', 'csrc', 'csv', 'none', 'dense', 'gap8', 'gap24', 'gap100', 'short0_15', 'short16_63', 'short64_255']
print('TABLE 1: bytes stepped over, pooled over the 143 patterns')
print('text\tcalls\tbytes\tfirst%\tlater%\t(C) reaches%\t(B) reaches%\t(B)-(C)%')
for t in order:
    c, tr, fb, lb, l16, l32, h0, h1, h16, h32, h64, f16n, f16b = by[t]
    tot = fb + lb or 1
    print(f'{t}\t{c}\t{fb + lb}\t{100*fb/tot:.1f}\t{100*lb/tot:.1f}\t{100*f16b/tot:.1f}\t{100*(f16b+l16)/tot:.1f}\t{100*l16/tot:.1f}')
print()
print('TABLE 2: trip-length histogram (later trips: one (B) helper call each; first trips: one per call)')
print('text\tlater trips\tL=0\t1-15\t16-31\t32-63\t64+\tlater L<16 %\tfirst L<16 % of calls')
for t in order:
    c, tr, fb, lb, l16, l32, h0, h1, h16, h32, h64, f16n, f16b = by[t]
    lt = h0 + h1 + h16 + h32 + h64
    print(f'{t}\t{lt}\t{h0}\t{h1}\t{h16}\t{h32}\t{h64}\t{100*(h0+h1)/(lt or 1):.1f}\t{100*f16n/(c or 1):.1f}')
print()
print('TABLE 3: the checkable (C) condition, per (pattern, text) cell: later_ge16 / bytes <= X')
nat = ('prose', 'csrc', 'csv')
for X in (1, 5, 10):
    cells = [(p, t) for p in pp for t in nat if t in pp[p]]
    ok = [1 for p, t in cells if pp[p][t][4] <= X / 100 * max(1, pp[p][t][2] + pp[p][t][3])]
    pats = [p for p in pp if all(pp[p][t][4] <= X / 100 * max(1, pp[p][t][2] + pp[p][t][3]) for t in nat + ('gap8', 'gap24', 'gap100', 'dense'))]
    print(f'X={X}%\tnatural cells meeting it {len(ok)}/{len(cells)}\tpatterns meeting it on every natural, gap and dense text {len(pats)}/{len(pp)}')
one = [p for p in pp if all(pp[p][t][3] == 0 for t in pp[p])]
print(f'patterns with no later-trip bytes on any text (every find a match: one-position windows): {len(one)}/{len(pp)}')
