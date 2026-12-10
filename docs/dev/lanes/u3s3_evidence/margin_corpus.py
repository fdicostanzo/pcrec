#!/usr/bin/env python3
"""R-1 (rulings file): over the CORPUS declined population (the lever sweep's
`decline` keys), each declined compile's margin to both emitted-size caps
(code 500,000; total 1,000,000) and the WHY delta. VERDICT RULE (stated
before the data): a finding is any declined compile whose TODAY figure sits
within the max measured delta of either cap (cap - today <= delta_max)."""
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
W, MOVERS, LEVER = sys.argv[1], sys.argv[2], sys.argv[3]
sys.path.insert(0, W + "/scripts")
import emit_sweep as es
keys = {l.rstrip("\n").split("\t")[2] for l in open(MOVERS) if "\tdecline\t" in l}
items = es.enumerate_corpus(W + "/build/pcrec", W, 60)
pats = sorted({p for f, k, p in items if f"{f}:{k}:{p[:60]!r}" in keys})
NOTE = re.compile(rb"large artifact: (\d+) bytes of emitted C source \((\d+) of code\)")
def fig(b, p):
    r = subprocess.run([b, "-p", "rx", "--features", "all", "--warn-emit-bytes=1", "-o", "-", "--pattern", p],
                       capture_output=True, timeout=600)
    m = NOTE.search(r.stderr)
    return (int(m.group(1)), int(m.group(2))) if m else None
def job(p):
    return p, fig(W + "/build/pcrec", p), fig(LEVER, p)
res = list(ThreadPoolExecutor(int(os.environ.get("J", "8"))).map(job, pats))
ok = [(p, d, t) for p, d, t in res if d and t]
print("decline keys %d, distinct patterns %d, measured %d" % (len(keys), len(pats), len(ok)))
if not ok:
    sys.exit(0 if not keys else 1)
dmax = max(max(t[0] - d[0], t[1] - d[1]) for p, d, t in ok)
rows = sorted((min(1000000 - d[0], 500000 - d[1]), p, d, t) for p, d, t in ok)
print("max WHY delta %d bytes" % dmax)
for m, p, d, t in rows[:8]:
    print("min-margin %d today=%s declined=%s %r" % (m, d, t, p[:70]))
nf = sum(1 for r in rows if r[0] <= dmax)
print("FINDINGS (margin <= delta): %d" % nf)
sys.exit(1 if nf else 0)
