#!/usr/bin/env python3
"""prices.py -- price.py's tables of the built compiler (results/price_ENC.tsv) beside the design's (caretdesign3_evidence): the medians and largest over the design's 54
patterns and over every pattern that moves today; each pattern of the 54 whose figure moved by over 2 %, or is absent."""
import os, statistics as st
H = os.path.dirname(os.path.abspath(__file__)); D = H + "/../caretdesign3_evidence/results/"
def rows(f):
    r = {}
    for l in open(f, encoding="latin1"):
        c = l.rstrip("\n").split("\t")
        if l[0] != "#" and len(c) > 10: r[c[-1]] = dict(answers=c[0], worst=max(map(float, c[1:4])), ordinary=int(c[6]) / max(1, int(c[5])), object=int(c[10]) / int(c[9]), here=int(c[12]) / max(1, int(c[11])))
    return r
for e in ("byte", "utf8"):
    a, b = rows(D + "price54_%s.tsv" % e), rows(H + "/results/price_%s.tsv" % e)
    if e == "utf8": a.update(rows(D + "price_held_utf8.tsv"))
    for name, r in (("design", a), ("built, the design's", {p: b[p] for p in a if p in b}), ("built, new since", {p: b[p] for p in b if p not in a})):
        print("%s %-20s %3d patterns, answers %s;" % (e, name, len(r), sorted({x["answers"] for x in r.values()})), "; ".join("%s %.2f (%.2f)" % (k, st.median(x[k] for x in r.values()), max(x[k] for x in r.values())) for k in ("ordinary", "worst", "object", "here")))
    for p in a:
        if p not in b: print("  absent:", p[:120]); continue
        for k in ("ordinary", "worst", "object", "here"):
            if abs(a[p][k] / max(b[p][k], 1e-9) - 1) > .02: print("  %-8s %.2f was %.2f  %s" % (k, b[p][k], a[p][k], p[:120]))
    for p in b:
        if p not in a and (b[p]["ordinary"] > 1.21 or b[p]["worst"] > 3): print("  new, over the page's largest: ordinary %.2f worst %.2f  %s" % (b[p]["ordinary"], b[p]["worst"], p[:120]))
