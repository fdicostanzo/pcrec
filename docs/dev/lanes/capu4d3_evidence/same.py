#!/usr/bin/env python3
"""lane capu4d3: two builds of the test binary write the same artifact with the split on, over the corpus and gen.py's patterns.
  python3 -I same.py OLDHARNESS NEWHARNESS PCREC gen.tsv"""
import collections, os, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../tests/captures'))
import split_check as C
F = C.F; old, new, pcrec, tsv = sys.argv[1:5]
class Q(C.T):
    def __init__(self): self.t_cc = 60
t = Q(); pop = {}
for rel, row in F.emit_sweep.corpus_rows(pcrec, F.ROOT, 60):
    p = F.emit_sweep.decode_escape(row['pattern']); fl = row['flags']
    if b'\0' not in p: pop[('u' if row['encoding'].startswith('utf') else '') + ('i' if 'i' in fl else '') + ('p' if 'u' in fl else ''), p] = 1
corpus = len(pop)
for l in open(tsv):
    f = l.rstrip('\n').split('\t'); pop.setdefault((f[0], bytes.fromhex(f[1])), 1)
def one(k):
    x, y = (r.text if isinstance(r, C.Art) else 'REFUSED ' + r for r in (t.art(b, k[0], k[1], [C.LEVER]) for b in (old, new)))
    return ('DIFFERS' if x != y else 'refused alike' if x.startswith('REFUSED') else 'equal, split' if '\n#define RX_VM_SEARCH "dfa"' in x else 'equal'), k
n = collections.Counter()
with ThreadPoolExecutor(4) as pool:
    for v, k in pool.map(one, pop):
        n[v] += 1
        if v == 'DIFFERS' and n[v] < 10: print(v, k)
print('corpus', corpus, 'all', len(pop), dict(n)); sys.exit(bool(n['DIFFERS']))
