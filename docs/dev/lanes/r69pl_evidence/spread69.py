#!/usr/bin/env python3
"""r69pl spread69.py TIMES.OUT [TEXT [IDS]]: R-69/R-69z's times.out (id, arm, round, text, bytes, -, hash, -, -, cycles a byte,
instructions, jumps, misses, -): per (row, arm) at TEXT (default none) the lowest round at each of the four placements,
then how many rows have their four figures within 2 % (PINNED to noise: the pad did not move the loop, or the loop does
not care) and how many spread more. A row whose N is flat and whose O moves is N-pinned by the pad's absorption."""
import collections, sys
txt = sys.argv[2] if len(sys.argv) > 2 else 'none'
m = collections.defaultdict(dict)
for ln in open(sys.argv[1]):
    f = ln.rstrip('\n').split('\t')
    if len(f) < 11 or f[3] != txt: continue
    k = (f[0].split(':')[-1], f[1]); z = int(f[2]) // 4 % 4; c = float(f[9])   # round k is placement k//4 % 4 (r67time_ptime.py)
    m[k][z] = min(c, m[k].get(z, 1e9))
by = collections.defaultdict(lambda: [0, 0]); flat = {}
for (i, a), zs in m.items():
    v = list(zs.values())
    if len(v) < 2: continue
    fl = max(v) / min(v) - 1 <= 0.02; flat[(i, a)] = fl; by[a][0 if fl else 1] += 1
for a, (f_, s_) in sorted(by.items()): print('%s %s: rows flat (4 placements within 2%%) %d, spread %d' % (txt, a, f_, s_))
both = collections.Counter((flat.get((i, 'O')), flat.get((i, 'N'))) for i in {k[0] for k in flat})
print('%s (O flat, N flat) -> rows:' % txt, dict(both))
for i in sys.argv[3:]:
    for a in ('O', 'N'): print(i, a, sorted(m[(i, a)].items()))
