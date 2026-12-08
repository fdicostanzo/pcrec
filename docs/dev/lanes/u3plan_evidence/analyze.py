#!/usr/bin/env python3
"""u3plan: read movers.tsv; print mover classes, bench cells, size stats."""
import csv, sys, collections, statistics

rows = list(csv.DictReader(open(sys.argv[1]), delimiter="\t"))
rows = [r for r in rows if r["idx"].isdigit()]
print("population", len(rows))
c = collections.Counter((r["D_RX_ENGINE"], r["L_RX_ENGINE"]) for r in rows)
for k, v in sorted(c.items(), key=lambda x: -x[1]):
    print("  %-10s -> %-10s %d" % (k[0], k[1], v))
movers = [r for r in rows if r["D_RX_ENGINE"] != r["L_RX_ENGINE"]]
art = [r for r in rows if r["D_RX_ENGINE"] == r["L_RX_ENGINE"] and r["D_RX_ENGINE"] not in ("REFUSED", "TIMEOUT")
       and (r["D_bytes"] != r["L_bytes"] or r["D_RX_ENGINE_SEL"] != r["L_RX_ENGINE_SEL"]
            or r["D_RX_DFA_START"] != r["L_RX_DFA_START"])]
print("engine movers", len(movers), " same-engine artifact movers (bytes/sel/start)", len(art))
for r in art[:40]:
    print("   ART", r["src"], r["D_RX_ENGINE"], r["D_RX_ENGINE_SEL"], "->", r["L_RX_ENGINE_SEL"],
          r["D_bytes"], "->", r["L_bytes"], r["pattern_esc"][:90])
vd = [r for r in movers if r["D_RX_ENGINE"] == "vm" and r["L_RX_ENGINE"] == "dfa"]
print("vm->dfa", len(vd), " corpus", sum(r["src"] == "corpus" for r in vd),
      " bench", sum(r["src"].startswith("bench") for r in vd))
ratios = sorted(int(r["L_bytes"]) / max(1, int(r["D_bytes"])) for r in vd)
q = lambda p: ratios[min(len(ratios) - 1, int(p * len(ratios)))]
print("bytes ratio L/D: min %.2f p10 %.2f p50 %.2f p90 %.2f p99 %.2f max %.2f" % (
    ratios[0], q(.1), q(.5), q(.9), q(.99), ratios[-1]))
for th in (1.0, 1.5, 2, 3, 5, 10):
    print("  ratio > %.1f: %d" % (th, sum(x > th for x in ratios)))
for th in (100000, 250000, 500000, 1000000):
    print("  L_bytes > %d: %d (D_bytes > %d: %d)" % (th, sum(int(r["L_bytes"]) > th for r in vd), th,
                                                    sum(int(r["D_bytes"]) > th for r in vd)))
sc = collections.Counter(r["L_RX_DFA_SCAN"] for r in vd)
print("lever scan forms", dict(sc))
st = collections.Counter(r["L_RX_DFA_START"] for r in vd)
print("lever start forms", dict(st))
print("BENCH vm->dfa cells:")
for r in vd:
    if r["src"].startswith("bench"):
        print("  ", r["src"], r["name"], r["enc"], r["flags"], r["L_RX_DFA_SCAN"], r["L_RX_DFA_START"],
              r["D_bytes"], "->", r["L_bytes"], r["pattern_esc"][:100])
print("other movers:")
for r in movers:
    if not (r["D_RX_ENGINE"] == "vm" and r["L_RX_ENGINE"] == "dfa"):
        print("  ", r["src"], r["D_RX_ENGINE"], "->", r["L_RX_ENGINE"], r["L_RX_ENGINE_WHY"][:80], r["pattern_esc"][:80])
print("rev-end movers:")
for r in vd:
    if r["L_RX_DFA_SCAN"] == "rev-end":
        print("  ", r["src"], r["name"], r["pattern_esc"][:90])
print("top 15 by L_bytes:")
for r in sorted(vd, key=lambda r: -int(r["L_bytes"]))[:15]:
    print("  ", r["L_bytes"], r["D_bytes"], r["L_CELLS"], r["src"], r["pattern_esc"][:90])
