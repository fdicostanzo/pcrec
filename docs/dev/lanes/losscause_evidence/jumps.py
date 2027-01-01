"""question 1: the low four bits of each state's own jump, in main and the mend as gcc placed them, beside job 115's wrong guesses on W.   jumps.py"""
import sys, csv
from lab import *
R = list(csv.reader(open('/var/tmp/pcrec-pcrec/scratch/placed/CELLS115.tsv'), delimiter='\t')); C = [dict(zip(R[0], r)) for r in R[1:]]
for n in (191, 192, 193, 194, 195, 196, 197, 198, 199, 200, 945):
    for p in ('Zt', 'Zm'):
        w = Walk(rd(n, p), p); q = where(w.s, w); f = q[w.first][1] % 16; o = [v[1] % 16 for l, v in q.items() if l != w.first]
        print(n, {'Zt': 'main', 'Zm': 'mend'}[p], 'first %2d, others with the same %3d of %3d;' % (f, o.count(f), len(o)), ', '.join('%s %s' % (d['kind'], d['wrong_' + p[1]]) for d in C if int(d['n']) == n and d['kind'] in ('W', 'M', 'PM')))
