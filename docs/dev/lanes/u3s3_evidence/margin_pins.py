import sys, re, subprocess, os
from concurrent.futures import ThreadPoolExecutor
W, S = sys.argv[1], sys.argv[2]
rows = [l.rstrip("\n").split("\t") for l in open(sys.argv[3])]
extra = [("w-"+str(i), "auto", "-", f, p) for i,(f,p) in enumerate([("--size-cap=refuse", r"(?<=\d\w{10})\s")])]
NOTE = re.compile(rb"large artifact: (\d+) bytes of emitted C source \((\d+) of code\)")
def fig(argv, pat, d):
    os.makedirs(d, exist_ok=True)
    r = subprocess.run(argv + ["--warn-emit-bytes=1", "-o", d + "/a.c", "--pattern", pat], capture_output=True, env=dict(os.environ, PCREC_DFA_BUILD_TRACE="1"), timeout=600)
    m = NOTE.search(r.stderr); s = re.search(rb"decline=product\tsite=(\S+)", r.stderr)
    return (int(m.group(1)), int(m.group(2))) if m else None, (s.group(1).decode() if s else "")
def job(a):
    i, (tag, arm, site, base, pat) = a
    if arm != "auto": return None
    fl = ["--features", "all", "-p", "rx"] + ([] if base == "-" else base.split())
    t, s = fig([W + "/build/pcrec-harness", "--harness=product"] + fl, pat, "%s/mg/%d/t" % (S, i))
    if not s: return None
    d, _ = fig([W + "/build/pcrec"] + fl, pat, "%s/mg/%d/d" % (S, i))
    return tag, s, d, t
res = [r for r in ThreadPoolExecutor(16).map(job, enumerate(rows + extra)) if r]
dmax = max(max(t[0]-d[0], t[1]-d[1]) for _,_,d,t in res)
print("declined compiles: %d; max WHY delta (total, code): %d" % (len(res), dmax))
worst = []
for tag, s, d, t in res:
    mt, mc = 1000000 - d[0], 500000 - d[1]
    worst.append((min(mt, mc), tag, s, d, t, mt, mc))
worst.sort()
for w in worst[:8]: print("min-margin %d  %s site=%s today(total,code)=%s declined=%s margins total=%d code=%d" % w)
print("FINDINGS (margin <= delta):", sum(1 for w in worst if w[0] <= dmax))
