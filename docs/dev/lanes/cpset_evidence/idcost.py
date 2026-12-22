#!/usr/bin/env python3
"""idcost.py REF_BIN NEW_BIN OUT.tsv [JOBS]: identity and cost of two compilers over the whole
scripts/cls_identity.py population (corpus as written and widened, the bench patterns, classes, witnesses).
Per triple: stdout, exit code and stderr compared whole, and `perf stat` user instructions of both.
Prints movers, refusal/diagnostic changes, and every row dearer than x1.05; exit 1 on any of them."""
import concurrent.futures, os, subprocess, sys, tempfile
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import cls_identity as ci
ci.BENCH_ROOT = "/home/pcrec/projects/pcrec-bench/bench"      # this box's checkout, read only
ref, new, out = sys.argv[1:4]
jobs = int(sys.argv[4]) if len(sys.argv) > 4 else 4
tr, sizes = ci.build_population(new, ROOT, 60)
print("population", dict(sizes), "distinct", len(tr), flush=True)
assert len(tr) >= ci.PINS["triples"] and sizes["bench"] > 0, "population collapsed"
tmp = tempfile.mkdtemp(prefix="idcost.")

def one(b, t, tag):
    st = os.path.join(tmp, tag)
    argv = [os.fsencode(a) if isinstance(a, str) else a for a in ci.argv_for(b, t)]
    r = subprocess.run(["perf", "stat", "-x,", "-e", "instructions:u", "-o", st, "--"] + argv,
                       capture_output=True, timeout=300)
    n = [l for l in open(st) if "instructions" in l]
    return r.returncode, r.stdout, r.stderr.replace(os.fsencode(b), b"BIN"), int(n[0].split(",")[0])

def pair(it):
    i, t = it
    a, b = one(ref, t, "a%d" % i), one(new, t, "b%d" % i)
    if a[0] != b[0]:      # `perf stat` now and then loses the child's exit code: ask again without it
        a, b = ((subprocess.run(ci.argv_for(x, t), capture_output=True).returncode,) + r[1:] for x, r in ((ref, a), (new, b)))
    return t, a, b

mv = dg = slow = ok = refused = 0
ta = tb = 0
with concurrent.futures.ThreadPoolExecutor(jobs) as ex, open(out, "w") as f:
    f.write("pop\tenc\tengine\trc\tref_instr\tnew_instr\tratio\tpattern\n")
    for t, a, b in ex.map(pair, enumerate(tr)):
        ta += a[3]; tb += b[3]
        r = b[3] / a[3]
        ok += a[0] == 0; refused += a[0] != 0
        if a[1] != b[1]: mv += 1; print("MOVER", t.key())
        if a[0] != b[0] or a[2] != b[2]: dg += 1; print("DIAG", t.key(), a[0], b[0])
        if r > 1.05: slow += 1; print("DEARER x%.3f" % r, t.key())
        f.write("%s\t%s\t%s\t%d\t%d\t%d\t%.4f\t%r\n" % (t.pop, t.enc, t.engine or "auto", b[0], a[3], b[3], r, t.pat[:100]))
print("instructions %.1f G -> %.1f G" % (ta / 1e9, tb / 1e9))
print("== idcost COMPLETE: %d triples (%d compile, %d refused), %d movers, %d diagnostic changes, %d over x1.05"
      % (len(tr), ok, refused, mv, dg, slow))
sys.exit(1 if mv or dg or slow else 0)
