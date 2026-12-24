"""psum.py A.tsv [B.tsv] -- price.py's columns: medians and how many are over a mark. With B, the better of the two per pattern (by the largest
ratio, then by ordinary text)."""
import statistics, sys
def load(f): return {l.rstrip("\n").split("\t")[-1]: l.rstrip("\n").split("\t") for l in open(f, encoding="latin1") if not l.startswith("#")}
T = [load(f) for f in sys.argv[1:]]
def q(x, i): return int(x[i + 1]) / max(1, int(x[i]))
C = {"largest over all texts": lambda x: float(x[1]), "same, today > 20,000 only": lambda x: float(x[13]), "largest, at 256 KiB": lambda x: float(x[3]), "costliest text": lambda x: float(x[4]), "ordinary text, find-all": lambda x: q(x, 5),
     "ordinary text, one call": lambda x: q(x, 7), "object bytes": lambda x: q(x, 9), "match-here": lambda x: q(x, 11)}
def show(rows, name):
    print("==", name, len(rows), "patterns; answers different:", sum(x[0] != "same" for x in rows))
    for k, f in C.items():
        v = sorted((f(x), x[-1]) for x in rows)
        print("%-24s median %.2f  min %.2f  max %.2f | over 1.05: %d, 1.25: %d, 1.5: %d, 2: %d | max at %s" % (k, statistics.median(a for a, _ in v), v[0][0], v[-1][0], *(sum(a > m for a, _ in v) for m in (1.05, 1.25, 1.5, 2)), v[-1][1][:70]))
for f, t in zip(sys.argv[1:], T): show(list(t.values()), f.split("/")[-1])
if len(T) == 2:
    for k in ("largest over all texts", "ordinary text, find-all"): show([min((t[p] for t in T), key=C[k]) for p in T[0]], "better of the two, chosen by " + k)
