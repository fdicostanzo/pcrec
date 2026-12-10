#!/usr/bin/env python3
"""u3rev11 (checkers.md REVISION 11; r193 F2): score10.py with the verdict reading
THE PRODUCT-BEARING BIT AT EVERY SITE. Rev 10.1's score10.py tested the bit
(pb0: attempt 0 built a checker) at site B only, so the NFA-cap witness (no
checker) scored "C" while the design's own `applies` could not decline it.
Rev 11's bit is decided at the port (the `product` row recorded on a node,
r193 F2 ruled), before site A; its evidence form here: pb0 (a checker built)
OR the lever moved the artifact (L differs from D in engine or bytes: the
lever's only reader is the `product` row's test). A, B and C each require it.
Everything else is score10.py verbatim.

u3rev10: the cells budget scored AT SITE B, by site B's own instrument.

Usage: score10.py rev10_<base>.tsv cost10_<B>.tsv [cost10_<B2>.tsv ...]
Reads beside itself rev9_4a887001c.tsv (D/L instructions:u and bytes for the
546 rev-9 rows) and composed_4a887001c.tsv (the composed family); rev10's own
D/L columns win where present (rev 10's new witnesses, the two bench:utf8 rows
re-measured under -e utf8).

THE VERDICT of budget B on a row, first match (checkers.md rev 10, "The
decline"), every quantity read from the counter build's trace (rev10.py):
  A  site A: lb > B, lb = sum over attempt 0's first mandatory NFA's checker
     entries of (bmin + 1), bmin the body's minimum width in BYTES (the
     DFACHK line). THIS IS THE FORMULA THE DESIGN STATES (diffed: rev10.py
     parse_trace sums exactly that; no max, no sre, no width fact).
  B  site B: attempt 0 is product-bearing (built a checker) and its running
     mandatory-cells total acells0 > B.
  C  site C: attempt 0 ended in an exit other than B (a mandatory cap refused,
     or a later attempt exists: emit cap / N1 / NFA cap), declined to today's.
  admit otherwise (the lever's artifact ships).
COST of a declined row: A/B -> pre + D_ins (pre measured by cost10.py's exit
probe at that budget); C -> L_ins + D_ins (an UPPER bound: the lever's whole
compile). Admitted: L_bytes / D_bytes and L_ins / D_ins.
A MOVER is a corpus or bench row whose lever artifact is DFA and default VM.
"""
import csv, math, os, sys
EV = os.path.dirname(os.path.abspath(__file__))


def num(x, d=0):
    try: return int(float(x))
    except Exception: return d


R10 = list(csv.DictReader(open(sys.argv[1]), delimiter="\t"))
COST = {}
for f in sys.argv[2:]:
    b = int(os.path.basename(f).split("_")[1].split(".")[0])
    COST[b] = {r["tag"]: r for r in csv.DictReader(open(f), delimiter="\t")}
R9 = {r["tag"]: r for r in csv.DictReader(open(os.path.join(EV, "rev9_4a887001c.tsv")), delimiter="\t")}
CP = {}
for r in csv.DictReader(open(os.path.join(EV, "composed_4a887001c.tsv")), delimiter="\t"):
    CP["c:%s%s" % (r["family"], r["k"])] = r

rows = []
for r in R10:
    t = r["tag"]
    x = dict(tag=t, src=r["src"], pb0=r["pb0"] == "1", ac=num(r["acells0"]), exit0=r["exit0"], lb=num(r["lb"]),
             nlb=num(r["nlb"]), chk=num(r["chk_states"]), Te=r["T_eng"], pat=r["pattern"])
    if r["D_ins"]:
        x.update(Di=num(r["D_ins"]), Db=num(r["D_bytes"]), De=r["D_eng"], Li=num(r["L_ins"]), Lb=num(r["L_bytes"]))
    elif t in R9:
        s = R9[t]; x.update(Di=num(s["D_ins"]), Db=num(s["D_bytes"]), De=s["D_eng"], Li=num(s["L_ins"]), Lb=num(s["L_bytes"]))
    elif t in CP:
        s = CP[t]; x.update(Di=num(s["D_ins"]), Db=num(s["D_bytes"]), De=s["D_eng"], Li=num(s["L_ins"]), Lb=num(s["L_bytes"]))
    x["mover"] = x["src"].startswith(("corpus", "bench")) and x["Te"] == "dfa" and x.get("De") == "vm"
    x["lb9"] = num(R9[t]["LB"], None) if t in R9 else None
    rows.append(x)


def pb1(x):
    return x["pb0"] or (x.get("De") not in (None, x["Te"])) or (x.get("Db") and x.get("Lb") and x["Db"] != x["Lb"])


def verdict(x, B):
    if not pb1(x): return "admit"
    if x["lb"] > B: return "A"
    if x["ac"] > B: return "B"
    if x["exit0"] != "done": return "C"
    return "admit"


def cost(x, B, v):
    if v == "admit": return x["Lb"] / x["Db"], x["Li"] / x["Di"]
    if v in ("A", "B"):
        c = COST.get(B, {}).get(x["tag"])
        pre = num(c["pre_ins"]) if c else None
        return 1.0, (pre + x["Di"]) / x["Di"] if pre else float("nan")
    return 1.0, (x["Li"] + x["Di"]) / x["Di"]


def f(v): return "x%.2f" % v if v == v else "?"


print("== 0. ROWS WHERE THE BIT DIFFERS FROM pb0: %s" % [(x["tag"], verdict(x, 16384)) for x in rows if pb1(x) and not x["pb0"]])
print("== 1. THE COUNTER'S DISTRIBUTION (acells0 = attempt 0's mandatory cells at intern)")
movers = [x for x in rows if x["mover"]]
print("population rows %d (rev-9 546 + rev-10 new witnesses %d + composed %d); movers %d"
      % (len(rows), sum(x["src"] == "witness10" for x in rows), sum(x["src"] == "composed" for x in rows), len(movers)))
mv = sorted(movers, key=lambda x: -x["ac"])
print("movers, largest acells0 first (tag, acells0, lb, exit0, pattern):")
for x in mv[:8]:
    print("  %-8s %8d %6d %-24s %s" % (x["tag"], x["ac"], x["lb"], x["exit0"], x["pat"][:60]))
qs = sorted(x["ac"] for x in movers)
print("movers' acells0: median %d, p90 %d, p99 %d" % (qs[len(qs) // 2], qs[int(len(qs) * .9)], qs[int(len(qs) * .99)]))

print("\n== 2. THE GAP in the counter's unit")
corpus_keep = [x for x in movers if x["exit0"] == "done" and x["lb"] <= 32000 and x["ac"] < 100000]
ck = max(corpus_keep, key=lambda x: x["ac"])
print("largest corpus/bench mover the policy keeps: %s %d" % (ck["tag"], ck["ac"]))
pL = min((x for x in movers if x["ac"] >= 100000), key=lambda x: x["ac"])
print("smallest corpus/bench mover above it: %s %d (%s)" % (pL["tag"], pL["ac"], pL["pat"][:40]))
INTENT_ADMIT = ["w:ab64", "c:layered4", "m5904", "m5141", "w:ab32", "w:ab36", "w:y300", "x:utf8-e100", "c:layered3",
                "x:F1-define", "x:F1-row1", "x:pin-rep2"]
INTENT_DECLINE = ["w:F1-dw10", "w:LB-a2000", "w:F6-zz12", "w:F6-zz13", "c:layered5", "w:F1-aab13", "w:F1-AZ12",
                  "w:F1-adot12", "w:ucp", "w:r161rep1", "w:r161rep2", "w:r161rep5", "m256", "m257", "x:F4-crep",
                  "x:pin-two"]
by = {x["tag"]: x for x in rows}
amax = max(INTENT_ADMIT, key=lambda t: by[t]["ac"]); dmin = min(INTENT_DECLINE, key=lambda t: by[t]["ac"])
lo, hi = by[amax]["ac"], by[dmin]["ac"]
print("witness intent: admit max %s %d; decline min %s %d -> budget gap [%d, %d)" % (amax, lo, dmin, hi, lo, hi))
gc = math.sqrt(lo * hi)
p2 = 2 ** round(math.log2(gc))
print("gap geometric centre %.0f (log2 %.2f); nearest power of two %d (log2 %d); inside the gap: %s"
      % (gc, math.log2(gc), p2, round(math.log2(gc)), lo <= p2 < hi))
print("margins at %d: x%.2f over the largest kept corpus mover, x%.2f over the largest kept witness, x%.2f under the smallest intended decline"
      % (p2, p2 / ck["ac"], p2 / lo, hi / p2))

for B in sorted(COST):
    print("\n== 3. VERDICTS AT B = %d" % B)
    lost = [x for x in movers if verdict(x, B) != "admit" and x["tag"] not in ("m256", "m257", "m5070", "m5072")]
    print("corpus/bench movers declined beyond the \\p{L} pair and the x65 pair: %s"
          % (", ".join("%s (%d)" % (x["tag"], x["ac"]) for x in lost) or "none"))
    cnt = {}
    for x in rows:
        if not x["src"].startswith(("corpus", "bench")): continue
        v = verdict(x, B); cnt[v] = cnt.get(v, 0) + 1
    print("corpus/bench rows by verdict: %s" % cnt)
    adm = [(x, cost(x, B, "admit")) for x in rows if verdict(x, B) == "admit" and x.get("Db")]
    wb = max(adm, key=lambda p: p[1][0]); wi = max(adm, key=lambda p: p[1][1])
    print("admitted rows %d: worst bytes %s %s (%s); worst instructions %s %s (%s)"
          % (len(adm), wb[0]["tag"], f(wb[1][0]), wb[0]["pat"][:40], wi[0]["tag"], f(wi[1][1]), wi[0]["pat"][:40]))
    tot_l = sum((cost(x, B, verdict(x, B))[1]) * x["Di"] for x in rows if x.get("Di") and x["src"] != "composed")
    tot_d = sum(x["Di"] for x in rows if x.get("Di") and x["src"] != "composed")
    print("total compile instructions (rows with D, composed excluded) vs today: x%.2f" % (tot_l / tot_d))
    print("per witness (tag, acells0, lb, exit0, verdict, bytes, instr):")
    for x in rows:
        if x["src"] in ("corpus",) and x["tag"] not in ("m256", "m257", "m5070", "m5072", "m5904", "m5141", "m5173", "m5167"):
            continue
        if x["src"].startswith("bench"): continue
        if x["src"] == "composed" and not x["tag"].startswith("c:layered"): continue
        v = verdict(x, B); b, i = cost(x, B, v) if x.get("Di") else (float("nan"), float("nan"))
        print("  %-18s %8d %6d %-26s %-5s %7s %7s  %s" % (x["tag"], x["ac"], x["lb"], x["exit0"], v, f(b), f(i), x["pat"][:44]))

print("\n== 4. THE BOUND'S PREMISES, re-checked on the trace (rows with a completed first checker group)")
bad1 = [x for x in rows if x["chk"] and x["lb"] > x["chk"]]
bad2 = [x for x in rows if x["pb0"] and x["exit0"] == "done" and x["lb"] > x["ac"]]
n1 = sum(1 for x in rows if x["chk"]); n2 = sum(1 for x in rows if x["pb0"] and x["exit0"] == "done")
print("premise (1) summed, lb <= interned checker states of that NFA: %d rows checked, %d violations %s"
      % (n1, len(bad1), [x["tag"] for x in bad1]))
print("premise (2), lb <= the attempt's mandatory cells (acells0), completed attempts: %d rows, %d violations %s"
      % (n2, len(bad2), [x["tag"] for x in bad2]))
eq = sum(1 for x in rows if x["chk"] and x["lb"] == x["chk"])
print("lb == interned checker states exactly: %d of %d" % (eq, n1))

print("\n== 5. rev 9's LB column vs the stated formula (r191 F3)")
d = [x for x in rows if x["lb9"] is not None and x["lb9"] != x["lb"]]
print("rows where rev9.py's LB (max over bodies, sre characters) differs from rev 10's lb: %d of %d"
      % (len(d), sum(1 for x in rows if x["lb9"] is not None)))
for x in sorted(d, key=lambda x: -abs(x["lb"] - x["lb9"]))[:12]:
    print("  %-12s rev9 %6d  rev10 %6d  %s" % (x["tag"], x["lb9"], x["lb"], x["pat"][:50]))
mm = max((x for x in movers if x["src"].startswith("corpus")), key=lambda x: x["lb"])
print("largest lb over corpus movers: %s %d (%s)" % (mm["tag"], mm["lb"], mm["pat"][:40]))

print("\n== 6. THE OPTIONS TABLE'S SITE-B ROWS, on rev 9's population of 546 (rev 9's columns)")
P9 = [x for x in rows if x["lb9"] is not None and x.get("Db")]
def pct(v, q):
    v = sorted(v); return v[min(len(v) - 1, int(len(v) * q))]
def option(name, vfun, B):
    mv_b, mv_i, pb, pi = [], [], [], []; dm = dw = 0; tl = td = 0
    for x in P9:
        v = vfun(x)
        b, i = cost(x, B, v)
        if v != "admit":
            if x["src"].startswith(("corpus", "bench")): dm += 1
            else: dw += 1
        if x["src"].startswith(("corpus", "bench")) and x["Te"] == "dfa" or x["tag"] in ("m5070", "m5072"):
            mv_b.append(b); mv_i.append(i)
        pb.append(b); pi.append(i); tl += i * x["Di"]; td += x["Di"]
    print("  %-22s declines %d / %d; movers bytes p99 %s max %s, instr p99 %s max %s; population max bytes %s instr %s; total instr x%.2f"
          % (name, dm, dw, f(pct(mv_b, .99)), f(max(mv_b)), f(pct(mv_i, .99)), f(max(mv_i)), f(max(pb)), f(max(pi)), tl / td))
for B in sorted(COST):
    option("LB alone, B=%d" % B, lambda x: "A" if x["lb"] > B else ("C" if x["exit0"] != "done" else "admit"), B)
    option("LB + P4 cells, B=%d" % B, lambda x: verdict(x, B), B)
