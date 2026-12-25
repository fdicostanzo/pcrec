"""verdict.py [--answered] [--times FILE] -- the landing table of caret_scan_design.md rev 3 ("The timing that decides the landing"), run over figures.

Without --times it reads the INSTRUCTION figures in results/. --times FILE reads timed cells: tab separated `kind encoding ratio pattern`, plus `control NAME LOW HIGH VALUE`.
--answered: the owner has said yes to `caret-price`: what he was shown is the limit. Without it the limit of every losing cell is noise (D208 add. 4).
A NAMED TEXT is held to its own figure, never to its kind's (r368 F10). A kind's figure is one PER ENCODING (r378 finding 3).
The kinds of a loss cell are the text's MATCH COUNT, as loss.py records it (finding 2). `match-here` is one call at position 1 on a text without a byte the pattern needs (finding 1). U-F is built and judged at its own landing; it has no row here."""
import os, re, statistics, sys
R = os.path.dirname(os.path.abspath(__file__)) + "/results/"
NOISE = 1.03      # the twin pair's band; the timed run replaces it by the band it measures
SLACK = 1.25      # a time may exceed its instruction figure by a quarter before it is news (this lane's choice, named on the owner's page)
KIND = {"ordinary": (1.21, 1.16), "listed worst": (3.00, 3.00), "match-here": (138.0, 180.1),   # byte, utf8: the largest found of each kind
        "one match": (8.87, 5.62), "many long matches": (7.59, 5.10), "many short matches": (3.16, 2.96), "no match": (3.35, 3.19)}
NAMED = {"csv short": 1.84, "csv quoted byte": 1.80, "csv quoted utf8": 3.22, "blank lines": 4.77, " foo ": 2.44, "short csv call": 1.61}
TOLD_MEDIAN = 0.38
def rows(f): return [l.rstrip("\n").split("\t") for l in open(R + f, encoding="latin1") if l.strip() and l[0] not in "# "]
cells, controls = [], []
MAP = {"one": "one match", "long": "many long matches", "short": "many short matches", "none": "no match"}
def named(p, t, enc):
    if p == r"(?:^|,)[^,\n]*": return "short csv call" if t == "ab,cd x5" else "csv short"
    if p == r'(?:^|,)"[^"\n]*"': return "csv quoted " + enc
    return {r"(?:^|\n)\s*(?:\n|$)": "blank lines", r"(?:^|\s)foo(?:\s|$)": " foo "}.get(p)
if "--times" in sys.argv:
    for l in open(sys.argv[sys.argv.index("--times") + 1], encoding="latin1"):
        x = l.rstrip("\n").split("\t")
        if x[0] == "control": controls.append((x[1], float(x[2]), float(x[3]), float(x[4])))
        elif len(x) == 4: cells.append((x[0], x[1], float(x[2]), x[3]))
else:
    for enc in ("byte", "utf8"):
        for f in ("price54_%s.tsv" % enc, "price_held_%s.tsv" % enc):
            for x in rows(f) if os.path.exists(R + f) else []:
                if x[0] != "NOBUILD": cells += [("ordinary", enc, int(x[6]) / max(1, int(x[5])), x[-1]), ("listed worst", enc, float(x[1]), x[-1])]
        for f, arm in (("loss_%s.tsv", "held"), ("loss_fixed_%s.tsv", "held")):
            for x in rows(f % enc) if os.path.exists(R + f % enc) else []:
                if len(x) > 5 and x[2] == arm:
                    for part in x[5].split(): k, _, v = part.partition("="); cells.append((MAP[k], enc, float(v), x[1]))
    for l in open(R + "mh_missing.txt", encoding="latin1"):   # mh.py over mh_missing.cells
        x = l.split()
        cells.append(("match-here", x[0], max(int(b) / int(a) for a, b in re.findall(r"(\d+) -> (\d+)", l)), x[2]))
    for f in ("named.txt", "named2.txt"):
        for l in open(R + f, encoding="latin1"):
            if l.startswith(("byte", "utf8")): enc = l[:4]; p, _, t = l[6:].partition("  |  "); t = t.strip(" +\n")
            m = re.match(r" +held +([\d.]+) ", l)
            if m and named(p, t, enc): cells.append((named(p, t, enc), enc, float(m[1]), p))
    cells.append(("csv short", "byte", 1.84, r"(?:^|,)[^,\n]* on witness.py's file (caretdesign2_evidence)"))
shown = lambda c: KIND[c[0]][c[1] == "utf8"] if c[0] in KIND else NAMED[c[0]]
lim = lambda c: shown(c) * SLACK if "--answered" in sys.argv else NOISE
fired = []; bad = [c for c in controls if not c[1] <= c[3] <= c[2]]
if bad: print("V1   a control outside its band:", bad); fired.append("V1")
for n, sel, act in (("V2", NAMED, "to the owner, by the text's name"), ("V3", KIND, "to the owner, by kind")):
    o = sorted((c for c in cells if c[0] in sel and round(c[2], 2) > round(lim(c), 2)), key=lambda c: -c[2]); print("%-4s %4d cells over  %s" % (n, len(o), act if o else "-"))
    for c in o[:3]: print("       %5.2f  %s, %s, %s" % (c[2], c[0], c[1], c[3][:70]))
    if o: fired.append(n)
for enc in ("byte", "utf8"):
    v = [c[2] for c in cells if c[0] == "ordinary" and c[1] == enc]
    if v:
        m = statistics.median(v); print("V4   ordinary median, %s, %d patterns: %.2f (limit %.2f)" % (enc, len(v), m, TOLD_MEDIAN * SLACK))
        if m > TOLD_MEDIAN * SLACK: fired.append("V4")
print("cells %d; first row that fires: %s" % (len(cells), fired[0] if fired else "V5, lands"))
for k in {**KIND, **NAMED}:
    v = [c for c in cells if c[0] == k]
    if v: m = max(v, key=lambda c: c[2]); print("  %-27s n %4d  median %.2f  largest %.2f (shown %.2f)  %s %s" % (k, len(v), statistics.median(c[2] for c in v), m[2], shown(m), m[1], m[3][:60]))
