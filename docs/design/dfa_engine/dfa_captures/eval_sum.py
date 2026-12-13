import csv, sys, statistics as st
from collections import Counter
R = list(csv.DictReader(open(sys.argv[1]), delimiter="\t"))
print("rows", len(R), Counter(r["cls"] for r in R))
M = [r for r in R if r["cls"] in ("allfixed", "zeroreg", "ops")]
I = lambda r, k: int(r[k])
def q(xs, p): xs = sorted(xs); return xs[min(len(xs)-1, int(p * len(xs)))]
print("measured", len(M))
for c in ("allfixed", "zeroreg", "ops"):
    X = [r for r in M if r["cls"] == c]
    same = sum(1 for r in X if I(r, "mealy") == I(r, "ustates"))
    print(" %-9s %4d  tagged==untagged states: %d" % (c, len(X), same))
ops = [r for r in M if r["cls"] == "ops"]
add = [I(r, "moore") - I(r, "mealy") for r in M]
print("Q2 Moore added states over all measured: total %d, rows with any %d; ops rows: median %d p90 %d max %d"
      % (sum(add), sum(1 for a in add if a), q([I(r,'moore')-I(r,'mealy') for r in ops], .5), q([I(r,'moore')-I(r,'mealy') for r in ops], .9), max(I(r,'moore')-I(r,'mealy') for r in ops)))
rat = [I(r, "moore") / I(r, "mealy") for r in ops]
print("   ops rows moore/mealy ratio median %.2f p90 %.2f max %.2f; moore/untagged median %.2f p90 %.2f max %.2f"
      % (q(rat, .5), q(rat, .9), max(rat), q([I(r,'moore')/I(r,'ustates') for r in ops], .5), q([I(r,'moore')/I(r,'ustates') for r in ops], .9), max(I(r,'moore')/I(r,'ustates') for r in ops)))
print("   tag states per ops row: median %d p90 %d max %d; sum moore %d sum mealy %d sum untagged %d"
      % (q([I(r,'tagst') for r in ops], .5), q([I(r,'tagst') for r in ops], .9), max(I(r,'tagst') for r in ops),
         sum(I(r,'moore') for r in ops), sum(I(r,'mealy') for r in ops), sum(I(r,'ustates') for r in ops)))
cy = [r for r in M if I(r, "cyc") > 0]
print("Q4 rows with per-iteration op:", len(cy), "self-uniform", sum(1 for r in cy if I(r,'cyc_self_uniform')),
      "self-partial", sum(1 for r in cy if I(r,'cyc_self_partial')), "multi", sum(1 for r in cy if I(r,'cyc_multi')),
      "only-self", sum(1 for r in cy if I(r,'cyc_multi') == 0))
print("   rows with a tag state on a Moore cycle:", sum(1 for r in M if I(r,'tagloop')))
for r in cy:
    print("    su=%s sp=%s mu=%s tagloop=%s %s" % (r['cyc_self_uniform'], r['cyc_self_partial'], r['cyc_multi'], r['tagloop'], r['pattern_esc']))
print("Q3 scan-shaped self-loop states (anchored finish): untagged strict rows %d / span-known rows %d; Moore strict %d / span-known %d; rows with a head that is also a tag state %d"
      % tuple(sum(1 for r in M if I(r, k)) for k in ("scan_u_s", "scan_u_r", "scan_s", "scan_r", "headtag")))
print("   ops rows: untagged span-known heads rows %d, Moore span-known rows %d, lost by tagging %d"
      % (sum(1 for r in ops if I(r,'scan_u_r')), sum(1 for r in ops if I(r,'scan_r')), sum(1 for r in ops if I(r,'scan_u_r') and not I(r,'scan_r'))))
print("   all measured: rows where tagging loses every span-known head the untagged machine had:", sum(1 for r in M if I(r,'scan_u_r') and not I(r,'scan_r')))
