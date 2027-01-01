#!/usr/bin/env python3
"""emit_texts.py PCREC OUTDIR ARM J TSV...: the R-69 jobs' texts, OUTDIR/c/ARM/ID.c (+ ID.h), each `PCREC -p rx --features all
ARGS -o OUTDIR/c/ARM/ID.c --pattern PAT` with ARGS and PAT from the population TSV (column 5, `-` = none; column 4, the
pattern with its escapes, decoded as r69job's r69run.sh `un()` decodes them). Lane r69b. Prints one line per failure and
`emit_texts: COMPLETE rows R ok K failed F`. EMIT_EXTRA (environment) adds arguments to every call (the deny check:
EMIT_EXTRA=--memfn=no-walk-loop)."""
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
pc, out, arm, j = sys.argv[1:5]
un = lambda s: s.encode('latin-1').decode('unicode_escape').encode('latin-1')
d = os.path.join(out, 'c', arm); os.makedirs(d, exist_ok=True)
rows = []
for t in sys.argv[5:]:
    for l in open(t, encoding='latin-1'):
        f = l.rstrip('\n').split('\t')
        rows.append((f[0], [] if f[4] in ('', '-') else f[4].split(), f[3]))
def emit(r):
    i, a, p = r
    x = subprocess.run([pc, '-p', 'rx', '--features', 'all', *a, *os.environ.get('EMIT_EXTRA', '').split(), '-o', os.path.join(d, i + '.c'), '--pattern', un(p)],
                       capture_output=True, timeout=120)
    return i, x.returncode, x.stderr.decode('latin-1')[-200:]
with ThreadPoolExecutor(int(j)) as ex:
    R = list(ex.map(emit, rows))
bad = [x for x in R if x[1]]
for i, rc, e in bad:
    print('FAILED', i, rc, e.strip())
print('emit_texts: COMPLETE rows %d ok %d failed %d' % (len(R), len(R) - len(bad), len(bad)))
