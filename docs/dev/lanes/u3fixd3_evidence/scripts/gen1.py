import itertools
rows = []
CTX = {"n2": "(?<!bc)", "n2d": "(?<!b.)", "n3": "(?<!abc)", "wbn": "\\b(?<!bc)", "Bn": "\\B(?<!bc)", "pn": "(?<=c)(?<!bc)",
       "pp2": "(?<=bc)", "alt": "(?<!bc|xd)", "cls": "(?<![bc][bc])", "nwb": "(?<!bc)\\b", "pq": "(?<=[^b]c)", "dbl": "(?<!b)(?<!bc)"}
L = {"xyz": "XYZ", "xy": "XY", "x": "X"}
SEP = {"bc": "bc", "b": "b", "cbc": "cbc", "c": "c"}
T = {"d": "d", "e": "", "wb": "\\b", "nb": "[^b]", "dp": "d+", "la": "(?=d)", "Bb": "\\B"}
for (ck, c), (lk, l), (sk, s), (tk, tt) in itertools.product(CTX.items(), L.items(), SEP.items(), T.items()):
    if lk == "x" and tk in ("e", "wb", "Bb"): continue
    if lk == "xy" and sk in ("c",): continue
    pat = "%s%s(?:%s%s)*%s" % (c, l, s, l, tt)
    toks = ",".join(sorted(set([l, s, s + l, "b", "c", "bc", "a", "d", "?", "x", l[0]])))
    rows.append(("g_%s_%s_%s_%s" % (ck, lk, sk, tk), pat, toks))
import random
random.Random(5).shuffle(rows)
for r in rows: print("\t".join(r))
