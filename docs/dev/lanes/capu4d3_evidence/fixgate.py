#!/usr/bin/env python3
"""lane capu4d3fix: the repaired compiler writes its base's text, over the corpus and gen.py's patterns: the default compile, the
split forced on, and forced on under --part-inline-rank=R3, where only the embedded scan's inline attribute may differ, and only
on a split (r388 F2).
  python3 -I fixgate.py BASEBINDIR BINDIR gen.tsv"""
import collections, difflib, os, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../tests/captures'))
import split_check as C
F = C.F; base, new, tsv = sys.argv[1:4]
class Q(C.T):
    def __init__(self): self.t_cc = 60
t = Q(); pop = {}
for rel, row in F.emit_sweep.corpus_rows(new + '/pcrec', F.ROOT, 60):
    p = F.emit_sweep.decode_escape(row['pattern']); fl = row['flags']
    if b'\0' not in p: pop[('u' if row['encoding'].startswith('utf') else '') + ('i' if 'i' in fl else '') + ('p' if 'u' in fl else ''), p] = 1
corpus = len(pop)
for l in open(tsv):
    f = l.rstrip('\n').split('\t'); pop.setdefault((f[0], bytes.fromhex(f[1])), 1)
ARMS = {'default': ('pcrec', []), 'split': ('pcrec-harness', [C.LEVER]), 'splitR3': ('pcrec-harness', [C.LEVER, '--part-inline-rank=R3'])}
def layout(x, y):
    """the differing lines are the scan's own head and what stands above it"""
    d = [l[1:] for l in difflib.unified_diff(x.split('\n'), y.split('\n'), n=0, lineterm='') if l[:1] in '+-' and l[:3] not in ('+++', '---')]
    return all(not s.strip() or 'int rx_prefilter(' in s or s.startswith(('__attribute__', '#if', '#endif', '#else')) for s in d)
def one(j):
    a, (o, p) = j
    b, args = ARMS[a]
    x, y = (r.text if isinstance(r, C.Art) else 'REFUSED ' + r for r in (t.art(d + '/' + b, o, p, args) for d in (base, new)))
    split = '\n#define RX_VM_SEARCH "dfa"' in y
    if x == y: return a, 'refused alike' if x.startswith('REFUSED') else 'equal, split' if split else 'equal', None
    return a, 'layout only, split' if a == 'splitR3' and split and layout(x, y) else 'DIFFERS', (o, p)
n = collections.Counter(); shown = 0
with ThreadPoolExecutor(4) as pool:
    for a, v, k in pool.map(one, [(a, k) for a in ARMS for k in pop]):
        n[a, v] += 1
        if v == 'DIFFERS' and shown < 10: print(v, a, k); shown += 1
for k, v in sorted(n.items()): print(v, *k)
print('corpus', corpus, 'all', len(pop)); sys.exit(any(v == 'DIFFERS' for _, v in n))
