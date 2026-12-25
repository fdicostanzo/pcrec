#!/usr/bin/env python3
"""summary.py PRICE.json -- the owner's table (ruling R-1): cells that gain and lose against main, by kind of text."""
import json, sys
R = json.load(open(sys.argv[1]))
K = {"one letter repeated": ("scan-byte", "scan-byte-late", "scan-byte-500"), "prose, word absent": ("absent",),
     "prose, word late": ("late", "prose-late"), "prose, word every 500": ("every500",), "prose as it is": ("prose",),
     "matches back to back": ("dense",), "word inside words": ("inside", "inside-late"), "short words around it": ("words",),
     "accented text, word late": ("accented",)}
r = lambda c, a="after", b="main": c["i"][a] / c["i"][b]
def row(name, v):
    x = sorted(map(r, v)); g = sum(y < 0.99 for y in x); l = sum(y > 1.01 for y in x)
    print("%-26s %5d cells: gain %4d, within 1%% %4d, lose %4d; best %.3f median %.2f worst %.2f; above 2.3: %d (before this change %d)" % (
        name, len(v), g, len(x) - g - l, l, x[0], x[len(x) // 2], x[-1], sum(y > 2.3 for y in x), sum(r(c, "before") > 2.3 for c in v)))
assert {c["text"] for c in R} == {t for v in K.values() for t in v}
row("all", R)
for fin in (True, False): row("  K " + ("finite" if fin else "not finite"), [c for c in R if (c["k"] != "none") == fin])
for n in sorted({c["n"] for c in R}): row("  %d bytes" % n, [c for c in R if c["n"] == n])
for k, t in K.items(): row(k, [c for c in R if c["text"] in t])
rep = {t for k in ("one letter repeated", "matches back to back", "word inside words", "short words around it", "accented text, word late") for t in K[k]}
for name, v in (("one letter repeated", [c for c in R if c["text"] in K["one letter repeated"]]),
                ("repeated words", [c for c in R if c["text"] in rep and c["text"] not in K["one letter repeated"]]),
                ("NOT one letter or word repeated", [c for c in R if c["text"] not in rep]),
                ("the same, 1 KiB and up", [c for c in R if c["text"] not in rep and c["n"] >= 1024])):
    for c in sorted(v, key=r)[:-4:-1]: print("worst, %s: %.2f %s %s %d %s" % (name, r(c), c["pat"], c["text"], c["n"], c["i"]))
