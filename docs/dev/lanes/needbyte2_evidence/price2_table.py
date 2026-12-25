#!/usr/bin/env python3
"""price2_table.py OUT.json [NAME ..] -- price2.py's result: per text the ratio of each NAME over the first (the
control): median, worst, the count above 1.5 and the worst's pattern."""
import json, sys
R = json.load(open(sys.argv[1]))
names = list(R[0]["res"])
for n in sys.argv[2:] or names[1:]:
    print("== %s over %s   (reads: %s)" % (n, names[0], {w: sum(r["why"][n] == w for r in R) for w in {r["why"][n] for r in R}}))
    for t in dict.fromkeys(x if x[:4] != "rand" else "rand" for r in R for x in r["texts"]):
        v = []
        for r in R:
            for k in [k for k, x in enumerate(r["texts"]) if x == t or t == "rand" == x[:4]]:
                a, b = r["res"][names[0]][k], r["res"][n][k]
                v.append((b[2] / a[2], r["enc"], r["pat"], a, b))
        v.sort(key=lambda x: x[0])
        print("%-16s n=%3d min %5.2f med %5.2f max %5.2f >1.1:%3d >1.5:%3d  %s %s %s->%s" % (
            t, len(v), v[0][0], v[len(v) // 2][0], v[-1][0], sum(x[0] > 1.1 for x in v), sum(x[0] > 1.5 for x in v),
            v[-1][1], v[-1][2][:44], v[-1][3][2], v[-1][4][2]))
