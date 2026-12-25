"""summary of losses.tsv: per cell, patterns, ratio trial/base quantiles, how many worse than x1.044 / x1.5 / x2."""
import csv, sys, collections, math
csv.field_size_limit(1 << 24)
R = list(csv.DictReader(open(sys.argv[1]), delimiter="\t", quoting=csv.QUOTE_NONE))
bad = [r for r in R if r["same"] not in ("same",)]
print("rows %d patterns %d; not-same or failed rows: %d %s" % (len(R), len({(r["pattern_esc"], r["enc"]) for r in R}), len(bad),
      collections.Counter(r["cell"][:40] for r in bad).most_common(8)))
G = collections.OrderedDict()
for r in R:
    if r["same"] == "same" and r["base"]: G.setdefault((r["cell"], r["kind"]), []).append((float(r["trial"]) / max(float(r["base"]), 1), r))
print("%-14s %5s %7s %6s %6s %6s %6s %6s | worse >1.044 >1.5 >2" % ("cell", "n", "geomean", "min", "p50", "p90", "p99", "max"))
for (c, k), v in G.items():
    x = sorted(a for a, _ in v); n = len(x); q = lambda p: x[min(n - 1, int(p * n))]
    print("%-12s %s %5d %7.3f %6.2f %6.2f %6.2f %6.2f %6.2f | %4d %4d %4d" % (c, k, n, math.exp(sum(map(math.log, x)) / n), x[0], q(.5), q(.9), q(.99), x[-1],
          sum(a > 1.044 for a in x), sum(a > 1.5 for a in x), sum(a > 2 for a in x)))
