"""sumB.py OUT... : aggregate drill-B row lines per (shape, mode)."""
import re, sys, collections
agg = collections.defaultdict(lambda: collections.Counter())
rows = collections.Counter(); bad = []
for fn in sys.argv[1:]:
    for ln in open(fn):
        ln = ln.rstrip("\n")
        if not ln: continue
        f = ln.split("\t")
        tag, pat, rest = f[0], f[1], "\t".join(f[2:])
        rows["total"] += 1
        if "COMPILEFAIL" in rest: rows["compilefail"] += 1; continue
        m = re.search(r"eng=(\S+) K=(\S*) run=(\S*) (\S+) fact=(\S*)", rest)
        eng, K, run, pr, fact = m.groups() if m else ("?",)*5
        rows["eng=%s %s fact=%s" % (eng, pr, fact)] += 1
        for ms in re.finditer(r"shape=(\S+) (\w+) F\[(.*?)\] A\[(.*?)\](?: \{ctl (\S+?): (wrong (\d+))?\})?", rest):
            shape, mode, F, A, cn, _, cw = ms.groups()
            def g(s, k):
                x = re.search(k + r" (\d+)", s); return int(x.group(1)) if x else 0
            key = (shape, mode + ("" if mode == "hand" or run != "none" else "~oa"))
            c = agg[key]; c["rows"] += 1
            c["Fwrong"] += g(F, "wrong"); c["Awrong"] += g(A, "wrong")
            c["Fmoves"] += g(F, "moves"); c["Amoves"] += g(A, "moves")
            c["Fretest"] += g(F, "retest"); c["Aretest"] += g(A, "retest")
            c["fallback"] += g(F, "fallback") + g(A, "fallback")
            c["Fmatched"] += g(F, "matched")
            c["reached"] += (g(F, "moves") > 0)
            if K.startswith("-"): c["Kneg"] += 1
            if cn:
                c["ctl:" + cn + ":rows"] += 1
                c["ctl:" + cn + ":wrong"] += int(cw or 0)
                c["ctl:" + cn + ":rowsred"] += int(cw or 0) > 0
            if g(F, "wrong") or g(A, "wrong"): bad.append((tag, pat, key[1], shape, F[:40], A[:40]))
for k, v in sorted(rows.items()): print("ROWS", k, v)
for (shape, mode), c in sorted(agg.items()):
    print("%-10s %-5s " % (shape, mode) + " ".join("%s=%d" % (k, c[k]) for k in sorted(c)))
print("FIX WRONG ROWS:", len(bad))
for b in bad[:20]: print("  BAD", b)
