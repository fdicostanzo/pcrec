"""ctr.py -- counters of two or more executables on one file: one pinned core, interleaved, medians; an A/A null beside each reading.
  read(exes, file, pairs=9, events=EV) -> [ {event: per-pass median} per exe ]; ms = the driver's own clock."""
import statistics, subprocess, os
import common as c
CORE = os.environ.get("PW_CORE", "7")
EV = ["cycles:u", "instructions:u", "branches:u", "branch-misses:u", "l1-dcache-load-misses:u"]
EV2 = ["cycles:u", "ex_ret_brn_tkn:u", "bp_de_redirect:u", "ex_no_retire.empty:u", "l1-icache-load-misses:u"]
def run(x, f, n, ev):
    r = subprocess.run(["taskset", "-c", CORE, "perf", "stat", "-x,", "-e", ",".join(ev), x, f, str(n)], capture_output=True, text=True, check=True)
    ms, ans = r.stdout.split(); d = {"ms": float(ms), "ans": ans}
    for l in r.stderr.split("\n"):
        q = l.split(",")
        if len(q) > 4 and q[2]: d[q[2]] = float(q[0]) / (n + 1); assert float(q[4]) > 99, l    # never multiplexed
    return d
def read(exes, f, pairs=9, ev=EV):
    ns = [max(3, int(24 / c.K.one(x, f, 3)[0])) for x in exes]; G = [[] for _ in exes]
    for i in range(pairs):
        o = list(range(len(exes)))
        for j in (o if i % 2 == 0 else o[::-1]): G[j].append(run(exes[j], f, ns[j], ev))
    assert len({r["ans"] for g in G for r in g}) == 1, "answers differ"
    return [{k: statistics.median(r[k] for r in g) for k in g[0] if k != "ans"} for g in G]
def show(tag, R, names):
    for n, r in zip(names, R): print("%-22s %-8s ms %.5f | " % (tag, n, r["ms"]) + "  ".join("%s %.0f" % (k.replace(":u", ""), v) for k, v in r.items() if k != "ms"), flush=True)
if __name__ == "__main__":
    for t, n in (("A", c.A), ("B", c.B), ("D", c.D)):
        x, f = c.cell(*n); a, b = x[3]
        for ev in (EV, EV2):
            R = read([a, b, a], f, 15, ev); show(t, R, ["before", "after", "before'"])
            print("    ratio ms %.3f cyc %.3f | null ms %.3f cyc %.3f" % (R[1]["ms"]/R[0]["ms"], R[1]["cycles:u"]/R[0]["cycles:u"], R[2]["ms"]/R[0]["ms"], R[2]["cycles:u"]/R[0]["cycles:u"]))
