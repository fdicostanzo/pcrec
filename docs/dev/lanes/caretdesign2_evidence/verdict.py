"""verdict.py [--answered] [--times FILE] -- the landing table of caret_scan_design.md ("The timing that decides the landing"), run over figures.

Without --times it reads the INSTRUCTION figures in results/ (the run the design asks for before the table is frozen). --times FILE reads the timed cells instead:
tab separated `unit kind encoding ratio pattern`, one line a cell, plus lines `control NAME LOW HIGH VALUE` for the validity rules.
--answered: the owner has said yes to `caret-price`, so the losses he was shown are the limits; without it the limit of every losing cell is noise (D208 add. 4).
Prints every row's cells over its limit, then the first row that fires."""
import os, statistics, sys
R = os.path.dirname(os.path.abspath(__file__)) + "/results/"
NOISE = 1.03      # the twin pair's band; the timed run replaces it by the band it measures
SLACK = 1.25      # U-A only: a time may exceed its instruction figure by a quarter before it is news (this lane's choice, named in the design)
SHOWN = {"ordinary": 1.21, "covered": 8.87, "dense": 5.49, "words": 4.83, "needed byte absent": 3.58, "listed worst": 3.00}   # caretdesign2_owner.md; largest found of each kind
GAIN_FLOOR = 0.20 # U-F: goal 3, at most a fifth of today's work where one match ends a long text
TOLD_MEDIAN = 0.38
def rows(f): return [l.rstrip("\n").split("\t") for l in open(R + f, encoding="latin1") if l.strip() and l[0] != "#"]
cells, controls = [], []
if "--times" in sys.argv:
    for l in open(sys.argv[sys.argv.index("--times") + 1], encoding="latin1"):
        x = l.rstrip("\n").split("\t")
        if x[0] == "control": controls.append((x[1], float(x[2]), float(x[3]), float(x[4])))
        elif len(x) == 5: cells.append((x[0], x[1], x[2], float(x[3]), x[4]))
else:
    for enc in ("byte", "utf8"):
        for x in rows("price_uf_%s.tsv" % enc):
            if x[0] == "NOBUILD": continue
            cells += [("U-F", "ordinary", enc, int(x[6]) / max(1, int(x[5])), x[-1]), ("U-F", "worst", enc, float(x[1]), x[-1])]
        for x in rows("final/price54_%s.tsv" % enc):
            if x[0] == "NOBUILD": continue
            cells += [("U-A", "ordinary", enc, int(x[6]) / max(1, int(x[5])), x[-1]), ("U-A", "listed worst", enc, float(x[1]), x[-1])]
        for x in rows("loss_%s.tsv" % enc):
            if x[1] != "newf1": continue
            for part in x[4].split():
                k, _, v = part.partition("=")
                k = {"cover": "covered", "far": "covered", "dense": "dense", "heads": "words", "words": "words", "nohit": "words", "absent": "needed byte absent", "front": "needed byte absent"}.get(k)
                if k and v: cells.append(("U-A", k, enc, float(v), x[0]))
    for l in open(R + "probe.txt", encoding="latin1"):
        if l.startswith((r"\bkey=", r"\s?foo")):
            n = [int(s) for s in __import__("re").findall(r"'(\d+)'", l)]; p = l.split(" ((")[0]
            cells += [("U-F", "one match at the end", "byte", n[2] / n[1], p), ("U-F", "one match at the end", "utf8", n[5] / n[4], p)]
yes = "--answered" in sys.argv; uf = {}
if yes:   # the U-F patterns named to him, each with its own figure
    for l in rows("uf_named.tsv"): uf[l[0], l[1], l[3]] = float(l[2])
def limit(c):
    u, k, enc, v, p = c
    if u == "U-F": return max(NOISE, uf.get((k, enc, p), 0) * NOISE)
    return SHOWN[k] * SLACK if yes else NOISE
def show(name, over, act):
    print("%-4s %4d cells over  %s" % (name, len(over), act if over else "-"))
    for c in sorted(over, key=lambda c: -c[3])[:3]: print("       %5.2f  %s, %s, %s" % (c[3], c[1], c[2], c[4][:70]))
    return bool(over)
fired = []
bad = [c for c in controls if not c[1] <= c[3] <= c[2]]
if bad: print("V1   a control outside its band:", bad); fired.append("V1")
T = [("V2", [c for c in cells if c[0] == "U-F" and c[1] != "one match at the end" and round(c[3], 2) > round(limit(c), 2)], "to the owner, by name"),
     ("V3", [c for c in cells if c[1] == "one match at the end" and c[3] > GAIN_FLOOR], "U-F does not do its job: back to the design"),
     ("V4", [c for c in cells if c[0] == "U-A" and round(c[3], 2) > round(limit(c), 2)], "to the owner, by kind")]
for n, o, a in T:
    if show(n, o, a): fired.append(n)
for enc in ("byte", "utf8"):
    v = [c[3] for c in cells if c[0] == "U-A" and c[1] == "ordinary" and c[2] == enc]
    if v:
        m = statistics.median(v); print("V5   ordinary median, %s, %d patterns: %.2f (limit %.2f)" % (enc, len(v), m, TOLD_MEDIAN * SLACK))
        if m > TOLD_MEDIAN * SLACK: fired.append("V5")
print("cells %d; first row that fires: %s" % (len(cells), fired[0] if fired else "V6, lands"))
for k in ("ordinary", "covered", "dense", "words", "needed byte absent", "listed worst"):
    v = [c for c in cells if c[0] == "U-A" and c[1] == k]
    if v: m = max(v, key=lambda c: c[3]); print("  kind %-20s n %4d  median %.2f  largest %.2f  %s %s" % (k, len(v), statistics.median(c[3] for c in v), m[3], m[2], m[4][:60]))
if "--emit-named" in sys.argv:
    with open(R + "uf_named.tsv", "w", encoding="latin1") as f:
        f.write("# kind, encoding, ratio, pattern: U-F's patterns over noise, the list the owner is shown\n")
        for c in sorted(T[0][1]): f.write("%s\t%s\t%.2f\t%s\n" % (c[1], c[2], c[3], c[4]))
