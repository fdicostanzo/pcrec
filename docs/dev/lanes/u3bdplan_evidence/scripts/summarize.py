"""summarize.py SCRATCH : the figures REVISION 12.3 quotes, from the raw outputs of the three queue jobs
(200-u3bdplan-census -> census.tsv; 200-u3bdplan-drillB -> drillB/*.out, cells.tsv; 200-u3bdplan-drillD ->
drillD/gD.out). Prints one block per source; a missing source prints MISSING (never a zero)."""
import os, re, sys
from collections import Counter
S = sys.argv[1]
CT_CAND = {"offset-set", "offset-set-bounded", "run-pinned", "run-pinned-bounded", "first-memchr-bounded", "first-class-bounded"}
RESEED_ROWS = {"offset-set", "offset-set-bounded", "run-pinned", "run-pinned-bounded", "handoff"}

def census():
    p = os.path.join(S, "census.tsv")
    if not os.path.exists(p): print("CENSUS MISSING"); return
    rows = [l.rstrip("\n").split("\t") for l in open(p)][1:]
    print("== CENSUS C-1: %d patterns" % len(rows))
    A = {"dflt": 1, "lev": 7, "plnt": 13}
    def g(r, arm, k): return r[A[arm] + ["ENGINE", "DFA_PREFILTER", "REQ_HANDOFF", "DFA_START", "REQ_RUN", "kind"].index(k)]
    err = Counter(arm for r in rows for arm in A if g(r, arm, "ENGINE") == "ERR")
    print("compile ERR per arm:", dict(err))
    lev_ok = [r for r in rows if g(r, "lev", "ENGINE") != "ERR"]
    kinds = Counter((g(r, "lev", "ENGINE"), g(r, "lev", "kind")) for r in lev_ok)
    print("lever (engine, kind):", dict(kinds))
    primed = [r for r in lev_ok if g(r, "lev", "kind") == "primed"]
    print("lever primed by engine:", dict(Counter(g(r, "lev", "ENGINE") for r in primed)))
    print("lever primed by s0-fresh:", dict(Counter(r[19] for r in primed)))
    print("lever primed NEXT today:", dict(Counter(g(r, "lev", "DFA_PREFILTER") for r in primed)))
    print("lever primed with RX_DFA_START landing:", sum(g(r, "lev", "DFA_START") == "landing" for r in primed))
    pe = [r for r in primed if g(r, "plnt", "ENGINE") == "ERR"]
    print("primed lever artifacts the plant refused:", len(pe))
    ch = [r for r in primed if g(r, "plnt", "ENGINE") != "ERR" and g(r, "plnt", "DFA_PREFILTER") != g(r, "lev", "DFA_PREFILTER")]
    for f in ("HOLDS", "FAILS"):
        sub = [r for r in ch if r[19] == f]
        print("primed NEXT changes under the plant, fact %s: %d; to %s; from %s; K<0 %d; engine %s" % (
            f, len(sub), dict(Counter(g(r, "plnt", "DFA_PREFILTER") for r in sub)),
            dict(Counter(g(r, "lev", "DFA_PREFILTER") for r in sub)),
            sum(g(r, "lev", "REQ_HANDOFF").startswith("-") for r in sub), dict(Counter(g(r, "lev", "ENGINE") for r in sub))))
    other = [r for r in ch if r[19] not in ("HOLDS", "FAILS")]
    print("primed NEXT changes with no fact reading:", len(other))
    vm_ch = [r for r in lev_ok if g(r, "lev", "kind") != "primed" and g(r, "plnt", "ENGINE") != "ERR"
             and (g(r, "plnt", "DFA_PREFILTER"), g(r, "plnt", "ENGINE")) != (g(r, "lev", "DFA_PREFILTER"), g(r, "lev", "ENGINE"))]
    print("NON-primed lever artifacts whose NEXT/engine changes under the plant (must be 0):", len(vm_ch))
    for arm in ("dflt", "lev"):
        ok = [r for r in rows if g(r, arm, "ENGINE") != "ERR"]
        ho = [r for r in ok if g(r, arm, "REQ_HANDOFF") not in ("none", "?")]
        cand = [r for r in ho if g(r, arm, "DFA_PREFILTER") in CT_CAND]
        print("3d-D %s: handoff entries %d; with a CT_CAND NEXT row %d (by engine %s; by row %s); of those RECOVER landing %d" % (
            arm, len(ho), len(cand), dict(Counter(g(r, arm, "ENGINE") for r in cand)),
            dict(Counter(g(r, arm, "DFA_PREFILTER") for r in cand)), sum(g(r, arm, "DFA_START") == "landing" for r in cand)))
        print("3d-D %s: any artifact with RECOVER landing AND a handoff entry: %d" % (arm, sum(g(r, arm, "DFA_START") == "landing" for r in ho)))

SEG = re.compile(r"shape=([a-z-]+) (hand|pin|pinb) F\[matched (\d+) wrong (\d+) \| moves (\d+) retest (\d+) fallback (\d+)[^\]]*\] A\[matched (\d+) wrong (\d+) \| moves (\d+)[^\]]*\](?: \{ctl (\w+): wrong (\d+)\})?")
def drillB():
    d = os.path.join(S, "drillB")
    if not os.path.isdir(d): print("DRILLB MISSING"); return
    for st in ("g5", "g4", "gW", "gF"):
        p = os.path.join(d, st + ".out")
        if not os.path.exists(p): print(st, "MISSING"); continue
        lines = [l for l in open(p) if l.strip()]
        tot = Counter(); rows_red = Counter(); ctl_red = Counter(); drilled = 0
        facts = Counter(re.search(r"fact=(\S*)", l).group(1) if re.search(r"fact=(\S*)", l) else "?" for l in lines)
        for l in lines:
            segs = SEG.findall(l)
            if segs: drilled += 1
            for sh, m, fm, fw, mv, rt, fb, am, aw, amv, cn, cw in segs:
                tot["F_wrong"] += int(fw); tot["A_wrong"] += int(aw); tot["moves"] += int(mv) + int(amv); tot["fallback"] += int(fb)
                tot["F_matched"] += int(fm); tot["retest"] += int(rt); tot["shape_" + sh] += 1; tot["legs"] += 1
                if int(fw) or int(aw): rows_red[m] += 1
                if cw and int(cw): ctl_red[m + ":" + cn] += 1; tot["ctl_wrong"] += int(cw)
        print("== DRILLB %s: %d rows, facts %s, %d drilled, %s; rows wrong per landing %s; controls red per landing %s" % (
            st, len(lines), dict(facts), drilled, dict(tot), dict(rows_red), dict(ctl_red)))

DSEG = re.compile(r"\| (def|lev)\[[^\]]*\] shape=(\S+) keep F\[matched (\d+) wrong (\d+)\] A\[matched (\d+) wrong (\d+)\] \{ctl skip-accept: wrong (\d+)\}")
BSEG = re.compile(r"\|\| B\+D keep F\[matched (\d+) wrong (\d+)\] A\[matched (\d+) wrong (\d+)\] \{ctl skip-accept: wrong (\d+)\}")
def drillD():
    p = os.path.join(S, "drillD", "gD.out")
    if not os.path.exists(p): print("DRILLD MISSING"); return
    lines = [l for l in open(p) if l.strip()]
    t = Counter()
    for l in lines:
        for arm, sh, fm, fw, am, aw, sw in DSEG.findall(l):
            t["patched"] += 1; t["shape " + sh] += 1; t["matched"] += int(fm) + int(am); t["keep_wrong"] += int(fw) + int(aw)
            t["skip_wrong"] += int(sw); t["skip_rows_red"] += int(sw) > 0
        for fm, fw, am, aw, sw in BSEG.findall(l):
            t["BD rows"] += 1; t["BD keep_wrong"] += int(fw) + int(aw); t["BD skip_wrong"] += int(sw); t["BD skip_rows_red"] += int(sw) > 0
        t["n/a"] += l.count("n/a(")
    print("== DRILLD: %d rows, %s" % (len(lines), dict(t)))

def cells():
    p = os.path.join(S, "cells.tsv")
    if not os.path.exists(p): print("CELLS MISSING"); return
    print("== CELLS"); print(open(p).read())

census(); drillB(); drillD(); cells()
