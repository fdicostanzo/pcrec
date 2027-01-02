#!/usr/bin/env python3
"""emit the whole c-default corpus population (emit_sweep's own enumerate_corpus + compile_stream_c)
with three pcrec builds; OUT/<tree>/NNNNN.c + OUT/index.tsv (n, file, kind, pattern repr)"""
import os, sys
from concurrent.futures import ThreadPoolExecutor
WT = '/Users/claude/pcrec/worktrees/'
sys.path.insert(0, WT + 'r69z1/scripts')
import emit_sweep as E
out = sys.argv[1]; trees = sys.argv[2].split(',')
bins = [WT + t + '/build/pcrec' for t in trees]
pats = E.with_known_features(E.enumerate_corpus(bins[0], WT + 'r69z1', 30), bins, 30)
seen = {}; rows = []
for f, k, p in pats:
    key = (bytes(p), E.features_of(p))
    if key in seen: continue
    seen[key] = len(rows); rows.append((f, k, p))
os.makedirs(out, exist_ok=True)
with open(out + '/index.tsv', 'w') as ix:
    for i, (f, k, p) in enumerate(rows): ix.write('%05d\t%s\t%s\t%r\t%s\n' % (i, f, k, bytes(p), E.features_of(p)))
def one(job):
    t, b, i = job
    ok, txt, _ = E.compile_stream_c(b, rows[i][2], 30)
    d = os.path.join(out, t); os.makedirs(d, exist_ok=True)
    if ok and txt is not None:
        open(os.path.join(d, '%05d.c' % i), 'wb').write(txt)
    return ok
with ThreadPoolExecutor(4) as ex:
    r = list(ex.map(one, [(t, b, i) for t, b in zip(trees, bins) for i in range(len(rows))]))
print('patterns', len(rows), 'compiles', len(r), 'ok', sum(map(bool, r)))
