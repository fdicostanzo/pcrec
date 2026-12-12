import sys, subprocess, concurrent.futures as cf
sys.path.insert(0, sys.argv[1] + "/scripts")
import emit_sweep as es
W, Q, S = sys.argv[1], sys.argv[2], sys.argv[3]
pats = es.enumerate_corpus(W + "/build/pcrec", W, 30)
def run(i):
    f, kind, p = pats[i]
    try:
        r = subprocess.run([Q, "-p", "rx", "--features", "all", "-o", f"{S}/r{i%8}.c", "--pattern", p], capture_output=True, timeout=60)
    except Exception: return []
    return [l for l in r.stderr.decode(errors="replace").splitlines() if l.startswith("MINPROBE")]
tot = merged = 0; maxr = 0; nonchain = 0; rows=[]
with cf.ThreadPoolExecutor(4) as ex:
    for lines in ex.map(run, range(len(pats))):
        for l in lines:
            kv = dict(x.split("=") for x in l.split()[1:])
            n, fin, r = int(kv["n"]), int(kv["final"]), int(kv["rounds"])
            tot += 1; merged += fin < n; maxr = max(maxr, r)
            nonchain += int(kv["tagged"]) ; rows.append((n, fin, r, int(kv["keys0"]), int(kv["has_end"])))
print("patterns", len(pats), "minimize_calls", tot, "calls_with_merge", merged, "max_rounds", maxr, "tagged_calls", nonchain)
print("calls_has_end", sum(x[4] for x in rows), "keys0>2", sum(x[3] > 2 for x in rows), "n>=1000", sum(x[0] >= 1000 for x in rows))
