"""summary of split3.py's output. The rules compared (each names the artifact a pattern gets):
  move   the DFA serves every entry (r354's subject), on the 458 admitted patterns
  split  search and find-all from the DFA, match-here from today's VM, wherever the hybrid has a scan
  mixed  F1's: split where the VM program is frameless (RX_VM_FRAMELESS 1), else move
  python3 sum3.py split_TUNE.tsv [recount-facts.json: the critic's ev_facts.json for `nullable`]"""
import csv, sys, json, math, collections
csv.field_size_limit(1 << 24)
R = list(csv.DictReader(open(sys.argv[1]), delimiter="\t", quoting=csv.QUOTE_NONE))
NULL = {tuple(k.split("|", 2)[::2]) for k, v in json.load(open(sys.argv[2])).items() if v["null"] == "yes"}
key = lambda r: (r["enc"], r["pattern_esc"])
bad = [r for r in R if r["same"] != "same"]
P = collections.OrderedDict((key(r), r) for r in R if r["cell"] == "size")
print("rows %d, patterns %d, not equal or failed %d; nullable %d; split differs from today on %d; frameless %d of them" % (
    len(R), len(P), len(bad), sum(k in NULL for k in P), sum(r["splits"] == "1" for r in P.values()),
    sum(r["splits"] == "1" and r["frameless"] == "1" for r in P.values())))
gm = lambda x: math.exp(sum(math.log(max(a, 1e-9)) for a in x) / len(x)) if x else float("nan")
def col(r, rule):
    if rule == "mixed": rule = "split" if P[key(r)]["frameless"] == "1" else "move"
    return float(r[rule]) / max(float(r["today"]), 1)
def table(S, name):
    G = collections.OrderedDict()
    for r in R:
        if key(r) in S and r["same"] == "same" and r["today"]: G.setdefault((r["cell"], r["kind"]), []).append(r)
    print("\n== %s: %d patterns ==\n%-14s %5s" % (name, len(S), "cell", "n") + "".join(" | %-6s mean  med  p90   max worse" % m for m in ("move", "split", "mixed")))
    for (c, k), v in G.items():
        s = "%-12s %s %5d" % (c, k, len(v))
        for m in ("move", "split", "mixed"):
            x = sorted(col(r, m) for r in v); n = len(x)
            s += " |       %5.2f %5.2f %5.2f %5.2f %4d" % (gm(x), x[n // 2], x[min(n - 1, int(.9 * n))], x[-1], sum(a > 1.044 for a in x))
        print(s)
    z = [r for r in R if key(r) in S and r["cell"] == "size"]
    print("bytes: today %d" % sum(int(r["today"]) for r in z), " ".join("%s %d" % (m, sum(col(r, m) * float(r["today"]) for r in z)) for m in ("move", "split", "mixed")))
A = {k for k, r in P.items() if r["splits"] == "1"}
table(A, "ALL the split reaches")
table({k for k in A if P[k]["frameless"] == "1"}, "frameless VM")
table({k for k in A if P[k]["frameless"] != "1"}, "VM with a resume stack")
for c, k in (("size", "-"), ("one", "s"), ("one", "f"), ("here", "m"), ("here-mid", "m"), ("here-last", "m"), ("none4096", "s"), ("sparse4096", "s"), ("dense4096", "f"), ("prose4096", "s"), ("long", "s")):
    v = sorted(((col(r, "split"), r["today"], r["split"], r["move"], r["pattern_esc"][:70]) for r in R if (r["cell"], r["kind"]) == (c, k) and key(r) in A and r["same"] == "same"), reverse=True)[:7]
    print("worst split", c, k, *("\n    %.2f %s -> %s (move %s) %s" % x for x in v if x[0] > 1.01))
