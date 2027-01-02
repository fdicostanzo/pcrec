#!/usr/bin/env python3
"""emit every row of the three TSVs with each tree's pcrec: -p rx --features all ARGS [EXTRA] -> OUT/<tree>/<id>.c"""
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
S = '/var/tmp/pcrec-claude/scratch/r69z1'
WT = '/Users/claude/pcrec/worktrees/'
out, extra, trees = sys.argv[1], sys.argv[2], sys.argv[3].split(',')
extra = [] if extra == '-' else extra.split()
def unesc(pe): return pe.encode('latin-1').decode('unicode_escape').encode('latin-1')
rows = []
for f in ('fresh69.tsv', 'fresh69z.tsv', 'fresh69b.tsv'):
    for l in open(os.path.join(S, f), encoding='latin-1'):
        c = l.rstrip('\n').split('\t')
        if len(c) > 4: rows.append((c[0], unesc(c[3]), c[4]))
def one(job):
    t, (i, p, a) = job
    d = os.path.join(out, t); os.makedirs(d, exist_ok=True)
    args = [] if a == '-' else a.replace('_', ' ').split()
    r = subprocess.run([WT + t + '/build/pcrec', '-p', 'rx', '--features', 'all', *args, *extra, '-o', os.path.join(d, i + '.c'), '--pattern', p], capture_output=True, timeout=60)
    return (t, i, r.returncode)
with ThreadPoolExecutor(6) as ex:
    res = list(ex.map(one, [(t, r) for t in trees for r in rows]))
bad = [x for x in res if x[2]]
print('rows', len(rows), 'emits', len(res), 'nonzero', len(bad), bad[:5])
