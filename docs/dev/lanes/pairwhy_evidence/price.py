"""price.py -- can a price rank the two choices right? Cost of looking for a set, in cycles a byte of text:  s*searches + h*(hits a byte) [+ m*misses].
Fitted on the counters (trained), scored on the TIMING's recorded ratios of the 261 cells: slower > 1.05, faster < 1/1.05.
'turns' = slower cells where the formula keeps the old choice; 'loses' = faster cells where it does. Read with the TEXT's shares (a subject
analysis) and with the TABLE's rates (what the price reads today). Every fit is also scored on a group it never saw (language, or byte-mode text)."""
import re
import numpy as np
from klass import load, H
import common as c
def rates(p, enc):
    s = open(p).read(); r = {int(a, 16): float(b) for a, b in re.findall(r"(?m)^\s+row ([0-9a-f]{2}) (\d+)$", s[s.index("freq"):])}; t = sum(r.values()); return [100 * r.get(i, 0) / t for i in range(256)]
W = H + "/../../../../"; U8 = rates(H + "/../pairprice_evidence/u8flat.txt", 1)
d = open(W + "src/findings/default.rxt").read(); BY = rates(W + "src/findings/default.rxt", 0) if len(re.findall(r"(?m)^\s+row ", d)) == 256 else None
P = [r for r in load() if r["kind"] == "pop"]; C = {(x[1], x[2]): x for x in c.cells()[0] if x[0] == "pop"}
for r in P:
    x = C[(r["name"], r["file"])]; r["sets"] = [c.P.scanset(open(__import__("os").path.dirname(e) + "/rx.c", "rb").read()) for e in x[3]]
    tab = BY if r["file"] in ("english", "csource", "apache") else U8; r["tab"] = [sum(tab[b] for b in s) if tab and s else None for s in r["sets"]]; r["g"] = r["file"]
print("byte-mode table read:", bool(BY))
one = lambda n: 1 if n != 2 else 2            # searches: a byte 1, a pair 2; 3 or more are one table walk
def row(r, i, sh): n = r["n%d" % i]; return [one(n) if n <= 2 else 0, sh if n == 1 else 0, sh if n == 2 else 0, 1 if n > 2 else 0]
def fit(Q, key="cyc"):
    X, y = [], []
    for r in Q:
        for i in (0, 1):
            k = r["bytes"]; X.append(row(r, i, r["share%d" % i])); y.append(r["%s%d" % (key, i)] / k)
    X, y = np.array(X), np.array(y); w = 1 / y; return np.linalg.lstsq(X * w[:, None], y * w, rcond=None)[0]
def score(Q, cost, src):
    t = l = ts = 0
    for r in Q:
        a, b = [cost(r, i, src(r, i)) for i in (0, 1)]
        if a < b: t += r["timed"] > 1.05; l += r["timed"] < 1 / 1.05; ts += np.log(r["timed"])
    return t, l, float(np.exp((sum(np.log(r["timed"]) for r in Q) - ts) / len(P)))
co = fit(P); print("fit: s %.4f cycles a byte a search; h one byte %.1f, pair %.1f cycles a hit; class walk %.3f" % (co[0], 100 * co[1], 100 * co[2], co[3]))
text = lambda r, i: r["share%d" % i]; table = lambda r, i: r["tab"][i]
lin = lambda co: lambda r, i, sh: float(np.dot(co, row(r, i, sh)))
S, G = sum(r["timed"] > 1.05 for r in P), sum(r["timed"] < 1 / 1.05 for r in P); print("slower %d faster %d; mean with every new choice x%.3f" % (S, G, np.exp(np.mean([np.log(r["timed"]) for r in P]))))
def line(n, f, src, Q=P): t, l, m = score(Q, f, src); print("%-58s turns %2d of %d, loses %3d of %d, mean x%.3f" % (n, t, S, l, G, m))
for nm, src in (("the text's share", text), ("the table's rate", table)):
    line("price 2 (PAIR's), " + nm, lambda r, i, sh: sh * one(r["n%d" % i]), src); line("price 1 (today's sum), " + nm, lambda r, i, sh: sh, src)
    line("fitted s, h1, h2, " + nm, lin(co), src)
    t = l = 0; ms = 0; 
    for g in sorted({r["g"] for r in P}):
        k = fit([r for r in P if r["g"] != g]); a, b, m = score([r for r in P if r["g"] == g], lin(k), src); t += a; l += b; ms += np.log(m)*len(P)
        if nm[4] == "t" and nm[6] == "x": print("    left out %-8s turns %d loses %d" % (g, a, b))
    print("%-58s turns %2d of %d, loses %3d of %d, mean x%.3f" % ("  the same, each group scored by a fit without it, " + nm, t, S, l, G, np.exp(ms / len(P))))
for m in (6, 12, 20, 30):
    line("  h + %d cycles of miss a hit (text's share)" % m, lin(co + np.array([0, m / 100, m / 100, 0])), text)
print("best possible (the slower cells kept old, nothing lost): mean x%.3f" % np.exp(sum(min(0, np.log(r["timed"])) for r in P) / len(P)))
k = fit(P, "ins"); print("the same fit on instructions: s %.4f a byte a search; h one byte %.1f, pair %.1f a hit" % (k[0], 100 * k[1], 100 * k[2]))
for k in ((.04, .2, .25, 1.1), (.04, .2, .2, 1.1), (.08, .2, .25, 1.1), (0, 1, 1.25, 1.1)): line("  round constants s %.2f h1 %.0f h2 %.0f (text)" % (k[0], 100*k[1], 100*k[2]), lin(np.array(k)), text); line("  the same (table)", lin(np.array(k)), table)
for r in P:
    a, b = [lin(co)(r, i, text(r, i)) for i in (0, 1)]
    if (a < b and r["timed"] < 1 / 1.05) or (a >= b and r["timed"] > 1.05): print("text formula wrong: %s %s timed %.3f, says %.3f, misses %.0f %.0f" % (r["name"], r["file"], r["timed"], b / a, r["miss0"], r["miss1"]))
