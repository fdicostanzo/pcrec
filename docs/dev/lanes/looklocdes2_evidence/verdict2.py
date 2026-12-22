"""verdict2.py [predict]: the timing verdict table of docs/design/memfn/look_locate.md rev 2 (F9): cell classes, first-match verdict, a drill
over constructed outcomes; `predict` applies the same functions to the lane's instruction counts. usage: python3 verdict2.py [predict]
A cell: (kind, O, N, same, ratio, answers_equal). kind: real | random | crafted (the named cells) | pop (the drawn population on real files). O, N: percent of the file's bytes in the set searched
before / after, computed from the file before any timing. ratio: after / before, the median of the paired runs."""
import sys
BAND = 1.05

def searched(m):
    """the set the FIRST search looks for, from the artifact's memchr bytes in order: the first, and the second when it is the first's pair (a
    two-member position differs in one bit: a caseless letter, a caseless Cyrillic tail)"""
    m = [int(x) for x in m]
    return {m[0], m[1]} if len(m) > 1 and bin(m[0] ^ m[1]).count("1") == 1 else set(m[:1])

def klass(O, N, same):
    if same: return "same"
    if N > O: return "new-dense" if N >= 5 else "commoner"
    return "old-dense" if O >= 5 and N <= O / 10 else "rarer"

def verdict(unit, cells, noise_ok=True, answered=False):
    k = [(c, klass(c[1], c[2], c[3])) for c in cells]
    lose = lambda c: c[4] > BAND
    if not all(c[5] for c in cells): return "STOP answers"
    if not noise_ok: return "NO VERDICT noise"
    if not {"new-dense", "old-dense"} <= {q for _, q in k} or not {"real", "random", "pop"} <= {c[0] for c in cells}: return "NO VERDICT missing class"
    if any(lose(c) and (q in ("rarer", "old-dense") or (q == "same" and c[0] != "crafted")) for c, q in k): return "STOP a loss the byte does not explain"
    od = [c for c, q in k if q == "old-dense"]
    if sum(c[4] <= 0.2 for c in od) * 2 < len(od): return "STOP the gain is not there"
    p = 1.0; pop = [c for c in cells if c[0] == "pop"]   # never the named cells: who picks them would decide
    for c in pop: p *= c[4] ** (1 / len(pop))
    if p > 0.95: return "STOP no gain over the population"
    if any(lose(c) for c in cells) and not answered: return "OWNER dense-in-new-byte"
    return "GO"

ok = [("real", 6, .1, 0, .1, 1), ("pop", 1, .5, 0, .6, 1), ("random", .4, .4, 0, 1, 1), ("crafted", 0, 50, 0, 1, 1)]
D = [("STOP answers", ok[:3] + [("crafted", 0, 50, 0, 1, 0)], {}), ("NO VERDICT noise", ok, dict(noise_ok=False)), ("NO VERDICT missing class", ok[1:], {}),
     ("NO VERDICT missing class", ok[:2] + ok[3:], {}), ("STOP a loss the byte does not explain", ok + [("real", 2, 1, 0, 1.2, 1)], {}),
     ("STOP a loss the byte does not explain", ok + [("real", 2, 2, 1, 1.1, 1)], {}), ("OWNER dense-in-new-byte", ok + [("crafted", 2, 2, 1, 1.1, 1)], {}),
     ("STOP the gain is not there", [("real", 6, .1, 0, .5, 1)] + ok[1:], {}), ("STOP no gain over the population", ok + [("pop", 1, 2, 0, 90, 1)], {}),
     ("NO VERDICT missing class", ok[:1] + ok[2:], {}), ("OWNER dense-in-new-byte", ok[:3] + [("crafted", 0, 50, 0, 200, 1)], {}), ("GO", ok[:3] + [("crafted", 0, 50, 0, 200, 1)], dict(answered=True)), ("GO", ok, {})]
bad = [(w, verdict("x", c, **a)) for w, c, a in D if verdict("x", c, **a) != w]
print("drill: %d outcomes, %d verdicts, %d wrong" % (len(D), len({w for w, _, _ in D}), len(bad)), *bad)
if sys.argv[1:] == ["predict"]:
    X = "/var/tmp/pcrec-pcrec/scratch/looklocdes2/"; sys.path.insert(0, X); sys.dont_write_bytecode = True
    import tables as T, spanreg as G, collections, re, ast
    share = lambda m, b: 100 * sum(b.count(bytes([x])) for x in searched(m)) / len(b)
    def report(name, cells):
        c = collections.Counter((klass(o, n, s), "loses" if r > BAND else "gains" if r < .95 else "even") for _, o, n, s, r, _, _ in cells)
        print("\n%s: %d cells" % (name, len(cells)))
        for q in ("same", "rarer", "old-dense", "commoner", "new-dense"): print("   %-10s" % q, {a: c[q, a] for a in ("loses", "even", "gains")})
        for x in sorted(cells, key=lambda x: -x[4])[:6]: print("     x%.2f  %.2f%% -> %.2f%% %s %s" % (x[4], x[1], x[2], x[0], x[6]))
        u = [x for x in cells if x[4] > BAND and (klass(*x[1:4]) in ("rarer", "old-dense") or klass(*x[1:4]) == "same" and x[0] != "crafted")]
        print("   losses the byte does not explain:", len(u), [("%.2f" % x[4], x[6]) for x in u][:8])
    GIVEN_UP = (b'(?:(?<=xw)a|(?<=yw)b)cd', b'(?<=ab|xyz)c')   # row 9's set clause: their C is today's (sub.txt)
    for cfg in ("byte", "uflat"):
        ts = {}; cells = []; memo = {}
        for l in open(X + "spanreg_%s.tsv" % cfg):
            f = l.rstrip("\n").split("\t"); p = ast.literal_eval(f[1]) if f[1][:2] in ("b'", 'b"') else f[1]; t = f[2]
            if float(f[5]) <= .001 or p in GIVEN_UP: continue
            if t not in ts: ts[t] = open(X + "t/s_%s_%s" % (cfg, t), "rb").read()
            if f[1] not in memo: memo[f[1]] = [G.exe(X + d + "/build/pcrec", p, cfg)[1] for d in ("N", "S3")]
            a, b = memo[f[1]]; cells.append(("random" if t[:4] == "rand" else "real", share(a, ts[t]), share(b, ts[t]), searched(a) == searched(b), float(f[6]) / float(f[5]), 1, f[1][:40] + " " + t, f[0]))
        for k in ("mover", "everyday"): report("SPAN %s, %s" % (cfg, k), [c[:7] for c in cells if c[7] == k])
    def pk(s):
        d = [(int(x[:2], 16), float(x[3:-1])) for x in s.split(",")] if s != "-" else []
        k = searched([x[0] for x in d]); return {a: b for a, b in d if a in k}
    import glob
    for arm, i in (("a", 3), ("b", 4)):
        cells = []
        for g in sorted(glob.glob(X + "tab_cv_*.tsv")):
            for l in open(g, encoding="utf8"):
                f = l.rstrip("\n").split("\t"); o, n = pk(f[2]), pk(f[i]); cells.append(("real", sum(o.values()), sum(n.values()), set(o) == set(n), float(f[i + 4]) / float(f[6]), 1, f[0] + " " + f[1]))
        report("TABLE (%s)" % arm, cells)
