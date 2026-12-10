#!/usr/bin/env python3
"""u3dial: join the bench's Part A verdict (the pcrec-bench ledger's two tables) to the
counter's acells0 and the emitted-artifact facts, then score budget candidates.

Inputs (all read-only):
  BENCH   pcrec-bench docs/dev/measurements/2026-12-09-b154read/partA_{pinned,quick}_table.md
  MEAS    scratch json written by the lane's measurement scripts (meas.json, meas_match.json,
          meas_nocomm.json, meas_norevend.json): counter build at 6a59f8296 (the bench pin),
          plain builds at 6a59f8296 and at the lane base e49e31d23
  REV10   docs/dev/lanes/u3plan_evidence/rev10_4a887001c.tsv (+ rev9 / composed D,L columns, as score10.py)
Outputs under OUT: join.tsv, budgets.tsv, population.tsv, gates.tsv, summary.txt (stdout).
Run:  python3 -I join.py SCRATCH_DIR OUT_DIR
"""
import csv, json, math, os, re, statistics, sys

S, OUT = sys.argv[1], sys.argv[2]
BENCH = "/home/pcrec/projects/pcrec-bench/docs/dev/measurements/2026-12-09-b154read"
EV = "/home/pcrec/projects/pcrec/worktrees/u3dial/docs/dev/lanes/u3plan_evidence"
BUDGETS = [16384, 9174, 9173, 8401, 8400, 8192, 7434, 7433, 4521, 4520, 4096, 2048, 1024, 589, 588, 512, 256, 128, 100]
LISTED = [16384, 8192, 4096, 2048, 1024]


def cells(line):
    return [c.strip() for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]


def fnum(s):
    return float(s.replace(",", ""))


# ---- bench tables -------------------------------------------------------------------------
pin = []
for l in open(BENCH + "/partA_pinned_table.md"):
    if not l.startswith("| ") or l.startswith("| row") or l.startswith("|---"):
        continue
    c = cells(l)
    m = re.search(r"\(([a-z0-9-]+|floor)\)$", c[1])
    name = m.group(1) if m else "floor"
    reg = "short" if c[2].startswith("short") else "large"
    twin = fnum(c[3].split("/")[0]); iqr = fnum(c[3].split("/")[1])
    pin.append(dict(set="lookflip", pattern=name, regime=reg, tier="pinned", twin=twin, iqr=iqr, lever=fnum(c[4]),
                    ratio=c[5], verdict=re.sub(r"\*", "", c[6]).split(" ")[0],
                    nr_med=c[7], nr_ratio=c[8], nr_verdict=c[9], stamps=c[10]))
quick = {}
for l in open(BENCH + "/partA_quick_table.md"):
    if not l.startswith("| ") or l.startswith("| row") or l.startswith("|---"):
        continue
    c = cells(l)
    st, pat = c[1].split(" ", 1)
    reg = {"throughput": "large", "search_short": "short", "match": "match"}[c[2]]
    k = (st, pat, reg)
    q = quick.setdefault(k, dict(set=st, pattern=pat, regime=reg, tier="scratch", ratios=[], verdicts=[], stamps=c[8],
                                 lever=[], twin=[]))
    q["ratios"].append(c[6]); q["verdicts"].append(re.sub(r"\*", "", c[7]))
    q["lever"].append(fnum(c[4].split("/")[0])); q["twin"].append(fnum(c[5].split("/")[0]))

# ---- measurements -----------------------------------------------------------------------
M = {r["pattern"]: r for r in json.load(open(S + "/meas.json"))}
MM = {r["pattern"].replace("@match", ""): r for r in json.load(open(S + "/meas_match.json"))}
NC = {r["pattern"]: r for r in json.load(open(S + "/meas_nocomm.json"))}
NR = {r["pattern"]: r for r in json.load(open(S + "/meas_norevend.json"))}


def ratio_val(s):
    return float(s.lstrip("x"))


join = []
for p in pin:
    m = M[p["pattern"]]
    join.append(dict(p, ratio_lo=ratio_val(p["ratio"]), ratio_hi=ratio_val(p["ratio"]), m=m, acells=m["acells0"],
                     lb=m["lb"], exit0=m["exit0"], wrapped=False))
for (st, pat, reg), q in quick.items():
    assert len(set(q["verdicts"])) == 1
    wrapped = reg == "match"
    m = MM[pat] if wrapped else M[pat]
    rs = [ratio_val(x) for x in q["ratios"]]
    join.append(dict(q, ratio="x%.3f-x%.3f" % (min(rs), max(rs)), ratio_lo=min(rs), ratio_hi=max(rs),
                     verdict=q["verdicts"][0], m=m, acells=m["acells0"], lb=m["lb"], exit0=m["exit0"], wrapped=wrapped,
                     nr_med="-", nr_ratio="-", nr_verdict="-"))
for j in join:
    m = j["m"]
    j["declined16384"] = "yes" if (m["pinL"]["st"]["RX_ENGINE_SEL"] == "declined-lookaround-dfa") else "no"
    j["pred16384"] = "decline" if (j["lb"] > 16384 or (j["acells"] > 16384) or j["exit0"] != "done") else "admit"

# ---- join.tsv ---------------------------------------------------------------------------
hdr = ["set", "pattern", "regime", "tier", "ratio_lever_over_twin", "verdict", "norevend_ratio", "norevend_verdict",
       "acells0", "acells0_form", "acells0_norevend", "lb", "exit0",
       "L_bytes_nocomm", "D_bytes_nocomm", "L_bytes_fcomments", "D_bytes_fcomments", "bytes_ratio_LoverD_nocomm",
       "lever_engine/scan/start/match", "twin_engine/scan/start/match", "lever_ENGINE_SEL", "declined_at_16384(stamp)",
       "policy_predicts_decline_16384(acells0>B|lb>B|exit0!=done)", "cnt_vs_plain_artifact", "bench_stamps(lever->twin)"]
with open(OUT + "/join.tsv", "w") as f:
    f.write("\t".join(hdr) + "\n")
    for j in join:
        m = j["m"]; nc = NC[j["pattern"]]
        L = m["pinL"]["st"]; D = m["pinD"]["st"]
        nr = NR.get(j["pattern"]) if j["tier"] == "pinned" else None
        lbn = nc["pinL"]["bytes"]; dbn = nc["pinD"]["bytes"]
        row = [j["set"], j["pattern"], j["regime"], j["tier"], j["ratio"], j["verdict"],
               j.get("nr_ratio", "-"), j.get("nr_verdict", "-"), j["acells"],
               "match-form (?:P)\\z" if j["wrapped"] else "as written",
               nr["acells0"] if nr else "-", j["lb"], j["exit0"],
               lbn, dbn, m["pinL"]["bytes"], m["pinD"]["bytes"], "%.3f" % (lbn / dbn),
               "/".join(L[k] for k in ("RX_ENGINE", "RX_DFA_SCAN", "RX_DFA_START", "RX_DFA_MATCH")),
               "/".join(D[k] for k in ("RX_ENGINE", "RX_DFA_SCAN", "RX_DFA_START", "RX_DFA_MATCH")),
               L["RX_ENGINE_SEL"], j["declined16384"], j["pred16384"], m["cmp_cnt_vs_plain"], j["stamps"]]
        f.write("\t".join(str(x) for x in row) + "\n")

# ---- cell classes -----------------------------------------------------------------------
def cls(j, arm="lever"):
    v = j["verdict"] if arm == "lever" else j["nr_verdict"]
    return "slower" if v == "SLOWER" else "faster" if v == "FASTER" else "neutral"


# one pattern-regime cell is declined iff the pattern is declined: a budget decision is per PATTERN artifact
def declined(j, B, acells=None):
    a = j["acells"] if acells is None else acells
    return a > B or j["lb"] > B or j["exit0"] != "done"


tally = []
with open(OUT + "/budgets.tsv", "w") as f:
    f.write("budget\tslower_cells_declined\tslower_cells_kept\tfaster_cells_lost\tfaster_cells_kept\tneutral_declined"
            "\tslower_declined_list\tslower_kept_list\tfaster_lost_list\n")
    # lever arm cells: the 30 pinned + 16 quick (floor is neutral); norevend arm: the 16 end cells reported apart
    for B in BUDGETS:
        sl_d = [j for j in join if cls(j) == "slower" and declined(j, B)]
        sl_k = [j for j in join if cls(j) == "slower" and not declined(j, B)]
        fa_d = [j for j in join if cls(j) == "faster" and declined(j, B)]
        fa_k = [j for j in join if cls(j) == "faster" and not declined(j, B)]
        ne_d = [j for j in join if cls(j) == "neutral" and declined(j, B)]
        nm = lambda l: ", ".join("%s %s %s" % (j["pattern"], j["regime"], j["ratio"]) for j in l)
        f.write("%d\t%d\t%d\t%d\t%d\t%d\t%s\t%s\t%s\n" % (B, len(sl_d), len(sl_k), len(fa_d), len(fa_k), len(ne_d),
                                                          nm(sl_d), nm(sl_k), nm(fa_d)))
        tally.append((B, len(sl_d), len(sl_k), len(fa_d), len(fa_k), len(ne_d)))
print("== BUDGET x CELL-REGIME TALLY (lever arm; 46 cell-regimes: 30 pinned + 16 scratch; the 1 -fno-rev-end SLOWER cell is reported apart)")
print("budget  slower_declined slower_kept  faster_lost faster_kept neutral_declined")
for t in tally:
    print("%6d  %15d %11d  %11d %11d %15d" % t)
ntot = {k: sum(1 for j in join if cls(j) == k) for k in ("slower", "faster", "neutral")}
print("lever-arm totals:", ntot)

# ---- per-pattern view -------------------------------------------------------------------
print("\n== PER PATTERN: acells0 and the cell verdicts it carries (lever arm)")
bypat = {}
for j in join:
    bypat.setdefault((j["set"], j["pattern"]), []).append(j)
pp = []
for (st, pat), js in bypat.items():
    a = max(j["acells"] for j in js)
    pp.append((a, st, pat, ";".join("%s:%s" % (j["regime"], cls(j)[0].upper()) for j in js), sorted(set(j["acells"] for j in js))))
for a, st, pat, v, al in sorted(pp):
    print("%7d %-9s %-22s %s  (acells0 per form %s)" % (a, st, pat, v, al))

# ---- the corpus population --------------------------------------------------------------
def num(x, d=0):
    try:
        return int(float(x))
    except Exception:
        return d


R10 = list(csv.DictReader(open(EV + "/rev10_4a887001c.tsv"), delimiter="\t"))
R9 = {r["tag"]: r for r in csv.DictReader(open(EV + "/rev9_4a887001c.tsv"), delimiter="\t")}
CP = {}
for r in csv.DictReader(open(EV + "/composed_4a887001c.tsv"), delimiter="\t"):
    CP["c:%s%s" % (r["family"], r["k"])] = r
rows = []
for r in R10:
    t = r["tag"]
    x = dict(tag=t, src=r["src"], pb0=r["pb0"] == "1", ac=num(r["acells0"]), exit0=r["exit0"], lb=num(r["lb"]),
             Te=r["T_eng"], pat=r["pattern"])
    s = r if r["D_ins"] else R9.get(t) or CP.get(t)
    if s:
        x.update(Db=num(s["D_bytes"]), De=s["D_eng"], Lb=num(s["L_bytes"]))
    x["mover"] = x["src"].startswith(("corpus", "bench")) and x["Te"] == "dfa" and x.get("De") == "vm"
    x["mover_all"] = x["Te"] == "dfa" and x.get("De") == "vm"
    rows.append(x)
movers = [x for x in rows if x["mover"]]
moversall = [x for x in rows if x["mover_all"]]
print("\n== POPULATION: rev10 tsv rows %d; movers (corpus+bench, lever DFA / default VM) %d; movers incl. witnesses+composed %d"
      % (len(rows), len(movers), len(moversall)))


def verdict(x, B):
    if x["lb"] > B:
        return "A"
    if x["pb0"] and x["ac"] > B:
        return "B"
    if x["exit0"] != "done":
        return "C"
    return "admit"


def sigma(x):
    return 1 - x["Db"] / x["Lb"]


with open(OUT + "/population.tsv", "w") as f:
    f.write("budget\tmovers_kept\tmovers_declined_A\tmovers_declined_B\tmovers_declined_C\tkept_of_520_pct\t"
            "movers_all_kept\tmovers_all_total\tnewly_declined_vs_16384\tnewly_declined_sigma_median\n")
    print("budget  kept/declA/declB/declC (of %d corpus+bench movers)  kept%%  all-movers kept/%d  newly declined vs 16384, median sigma(deny)" % (len(movers), len(moversall)))
    for B in BUDGETS:
        v = [verdict(x, B) for x in movers]
        kept = v.count("admit"); a_ = v.count("A"); b_ = v.count("B"); c_ = v.count("C")
        va = [verdict(x, B) for x in moversall]
        nd = [x for x in movers if verdict(x, B) != "admit" and verdict(x, 16384) == "admit"]
        sm = statistics.median(sigma(x) for x in nd) if nd else float("nan")
        f.write("%d\t%d\t%d\t%d\t%d\t%.1f\t%d\t%d\t%d\t%.3f\n" % (B, kept, a_, b_, c_, 100 * kept / len(movers), va.count("admit"),
                                                           len(moversall), len(nd), sm))
        print("%6d  %4d/%3d/%3d/%3d   %5.1f%%   %4d/%d   newly %3d  sigma_med %.3f" % (B, kept, a_, b_, c_, 100 * kept / len(movers),
                                                                      va.count("admit"), len(moversall), len(nd), sm))
qs = sorted(x["ac"] for x in movers)
print("movers' acells0: min %d, median %d, p90 %d, p99 %d, max %d" % (qs[0], qs[len(qs) // 2], qs[int(len(qs) * .9)], qs[int(len(qs) * .99)], qs[-1]))
print("mover count by acells0 bucket:", {b: sum(1 for q in qs if q <= b) for b in (100, 128, 256, 512, 1024, 2048, 4096, 8192, 16384)})
bs = [x["Lb"] / x["Db"] for x in movers]
print("all movers: median bytes L/D %.4f; sigma(deny)=1-D/L median %.4f" % (statistics.median(bs), statistics.median(sigma(x) for x in movers)))

# ---- gates: the deny and each budget, as facts -------------------------------------------
print("\n== GATE FACTS")
bench_cells = [j for j in join if j["set"] != "lookflip" or j["pattern"] != "floor"]
# m = time(denied)/time(default) = twin/lever = 1/ratio.  Worst population = max m.
def mval(j):
    # m = twin/lever: from the medians for a pinned cell (the ratio text rounds x0.000), 1/min(pass ratio) for a scratch cell
    return j["twin"] / j["lever"] if j["tier"] == "pinned" else 1 / j["ratio_lo"]


allm = [(mval(j), j) for j in bench_cells]
worst = max(allm, key=lambda p: p[0]); best = min(allm, key=lambda p: p[0])
print("DENY (all movers to the VM twin): m = twin/lever over %d bench cell-regimes: max %.4g at %s %s %s; min %.4g at %s %s %s" % (
    len(allm), worst[0], worst[1]["set"], worst[1]["pattern"], worst[1]["regime"], best[0], best[1]["set"], best[1]["pattern"], best[1]["regime"]))
n_gt = lambda t: sum(1 for m_, _ in allm if m_ > t)
print("  cells with m > 1.10: %d; m > 2.00: %d; m < 1 (denying faster): %d (of %d)" % (n_gt(1.10), n_gt(2.0), sum(1 for m_, _ in allm if m_ < 1), len(allm)))
sg = [1 - NC[j["pattern"]]["pinD"]["bytes"] / NC[j["pattern"]]["pinL"]["bytes"] for j in bench_cells if j["regime"] in ("short", "match")]
print("  sigma(deny) over the 21 bench patterns (no-comments bytes, one per pattern): median %.3f" % statistics.median(
    1 - NC[p]["pinD"]["bytes"] / NC[p]["pinL"]["bytes"] for p in {j["pattern"] for j in bench_cells}))
print("  sigma(deny) over %d corpus+bench movers (rev9/rev10 tsv bytes): median %.3f; share with sigma>0.05: %.3f" % (
    len(movers), statistics.median(sigma(x) for x in movers), sum(1 for x in movers if sigma(x) > .05) / len(movers)))

with open(OUT + "/gates.tsv", "w") as f:
    f.write("budget\tnewly_declined_bench_patterns\tworst_m_over_declined_bench_cells\tbest_m\tcells_m_gt_1.10\tcells_m_gt_2.00"
            "\tnewly_declined_corpus_movers\tsigma_median_corpus\tsign_reverses_within_a_declined_pattern\n")
    for B in BUDGETS:
        if B >= 16384:
            continue
        nd = [j for j in bench_cells if declined(j, B) and not declined(j, 16384)]
        pats = sorted({j["pattern"] for j in nd})
        ms = [mval(j) for j in nd]
        rev = []
        for p in pats:
            cs = {cls(j) for j in nd if j["pattern"] == p}
            if {"slower", "faster"} <= cs:
                rev.append(p)
        cm = [x for x in movers if verdict(x, B) != "admit" and verdict(x, 16384) == "admit"]
        sm = statistics.median(sigma(x) for x in cm) if cm else float("nan")
        f.write("%d\t%s\t%s\t%s\t%d\t%d\t%d\t%.3f\t%s\n" % (
            B, ",".join(pats) or "-", "%.4g" % max(ms) if ms else "-", "%.4g" % min(ms) if ms else "-",
            sum(1 for m_ in ms if m_ > 1.10), sum(1 for m_ in ms if m_ > 2.0), len(cm), sm, ",".join(rev) or "-"))
        print("B=%-6d newly declined bench patterns %-60s worst m %s; best m %s; m>1.10 in %d, m>2.00 in %d cells; corpus movers newly declined %d (sigma median %.3f); sign reverses within: %s" % (
            B, ",".join(pats) or "-", "%.4g" % max(ms) if ms else "-", "%.4g" % min(ms) if ms else "-", sum(1 for m_ in ms if m_ > 1.10),
            sum(1 for m_ in ms if m_ > 2.0), len(cm), sm, ",".join(rev) or "-"))

# -fno-rev-end SLOWER cell
print("\n== -fno-rev-end arm (16 cells): acells0 under the arm:", {k: v["acells0"] for k, v in NR.items()})
