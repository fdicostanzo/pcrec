import itertools, random
rows = []
Q = {"yz": "YZ", "abc": "abc", "mn": "mn", "q4": "YZQW"}
NEG = {"none": "", "nb": "(?<!b{Q})", "nx": "(?<!x{Q})", "nbd": "(?<!b.{Q})", "wb": "\\b", "Bb": "\\B", "nbb": "(?<!bb{Q})", "nw2": "(?<!\\w{Q})"}
BODY = {"lp": "(?:b{Q})*", "lp2": "(?:bc{Q})*", "opt": "(?:b{Q})?", "e": "", "y": "y*"}
T = {"nb": "[^b]", "e": "", "d": "d", "wb": "\\b", "ys": "y*", "la": "(?=d)", "dq": "d?"}
for (qk, q), (nk, n), (bk, b), (tk, t) in itertools.product(Q.items(), NEG.items(), BODY.items(), T.items()):
    if bk == "y" and tk == "ys": continue
    pat = "(?<=%s)%s%s%s" % (q, n.replace("{Q}", q), b.replace("{Q}", q), t)
    toks = sorted(set([q, "b" + q, "bc" + q, "x" + q, "b", "c", "x", "y", "d", "?", q[0], q[-1], "bb"]))
    rows.append(("k_%s_%s_%s_%s" % (qk, nk, bk, tk), pat, ",".join(toks)))
random.Random(6).shuffle(rows)
for r in rows: print("\t".join(r))
