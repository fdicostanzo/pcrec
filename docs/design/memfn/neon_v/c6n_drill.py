#!/usr/bin/env python3
# SPDX-License-Identifier: 0BSD
"""NEON V rev 2.1 (lane neonvd3, review r212): drills of the clauses c6n_rule.md ADDS to C6's rule, on constructed
outcomes, over C6's OWN functions (c6_arm, c6_pass, c6_cell, c6_decide, c6_owes) imported read-only from
memfn/tests/span_forms/cards.py. Design-time evidence, not a check: never run by `make`. The clauses modelled here are
neon_v.md §6.3's text, rev 2.1:

  TRIGGER 1.05 (CHOSEN). A cell's TRIGGER RATIO = max(V-N / H64, V-N / V-body) over the arms' UNIT medians [r212 N34-6].
  RE-TIME (C6's, plus) every READABLE real-site cell whose first-pass trigger ratio exceeds TRIGGER [N34-1].
  FIRES: such a cell whose re-time ratio also exceeds TRIGGER; a re-time NOT-RUN or NOISE fires (fail closed) [N34-1].
  POPULATION: a real-site cell reading NOISE or HARNESS is UNREAD: it never fires, and it blocks acceptance [N34-5].
  NARROW-OR-BLOCK, first match, on a standing LOSS [N34-3]: every standing LOSS in one role (or at one k) -> NARROW,
    re-measured, if the narrowed row still serves at least one real site; NARROWED if its re-measure reads 0 LOSS where
    it was narrowed, else BLOCK; every other standing LOSS -> BLOCK.
  ACCEPTANCE, after the arms, written before data [N34-2]: the final record reads NO LOSS, no real-site cell UNREAD, no
    real-site cell FIRES (no TIE above TRIGGER), and at least one real-site cell reads a standing WIN; synthetic WINs
    alone never accept.

Usage: python3 -I -B c6n_drill.py [TREE]   (TREE: a pcrec tree root; default: four directories above this file).
Exit 0 iff every drill reads its stated word. Prints one line per drill and a closing count line.
"""
import os
import sys

TREE = sys.argv[1] if len(sys.argv) > 1 else os.path.abspath(os.path.join(os.path.dirname(__file__), *[".."] * 4))
sys.path.insert(0, os.path.join(TREE, "memfn", "tests", "span_forms"))
import cards  # noqa: E402  (C6's rule functions; read only)

TRIGGER = 1.05
CARD, LAYER = "C6-N", "on-a64"
J = [1.000, 1.005, 0.995, 1.0025, 0.9975]          # 0.5 % launch noise, deterministic (n34's drills used 0.5 %)
# C6's population (cards.py C6_SITE / C6_REAL / C6_BOUND), the timed regimes (APPROX ones are VOID BY METHOD)
SITE = dict(cards.C6_SITE)
REAL = list(cards.C6_REAL)
BOUND = list(cards.C6_BOUND)
TIMED = [r for r in cards.REGIMES if r not in cards.APPROX]


def regimes(pat):
    role, k = SITE[pat]
    rs = list(TIMED)
    if role == "window" and k + 1 <= 255:
        rs.append(cards.NMI)
    return rs


def calls(pat, reg):
    role, k = SITE[pat]
    return 0 if (role == "window" and k <= 32 and reg == "near-miss") else 1000      # C6's named N/A cut


def L(f, j=J):
    return [f * x for x in j]


def arms(v, h=1.0, hb=1.0, vb=1.0, vj=J):
    return {"V": L(v, vj), "H64": L(h), "H64.b": L(hb), "Vbody": L(vb)}


def med(xs):
    a = cards.c6_arm(xs)
    return a[0] if a else None


def tratio(a):
    """The trigger ratio of one pass's arms: max(V/H64, V/V-body) [N34-6]; None if an arm is unread."""
    v, h, b = med(a["V"]), med(a["H64"]), med(a["Vbody"])
    if None in (v, h, b):
        return None
    return max(v / h, v / b)


def readable_first(a):
    return cards.c6_pass(a)[0] in ("WIN", "LOSS", "TIE")


def c6n_owes(cell):
    """C6's RE-TIME, plus every readable real-site cell whose first-pass trigger ratio exceeds TRIGGER [N34-1]."""
    if cards.c6_owes(cell["arms"]):
        return True
    r = tratio(cell["arms"])
    return cell["pat"] in REAL and readable_first(cell["arms"]) and r is not None and r > TRIGGER


def build(spec, retime=None):
    """spec(pat, reg) -> arms dict (first pass). retime(pat, reg) -> arms dict of the re-time, given ONLY where the rule
    schedules one (c6n_owes); default: the first pass's factors re-drawn (the effect reproduces)."""
    out = []
    for p in REAL + BOUND:
        for r in regimes(p):
            a = spec(p, r)
            c = {"key": (CARD, p, r, LAYER), "pat": p, "calls": calls(p, r), "run": True, "arms": a}
            if c["calls"] and c6n_owes(c):
                c["retime"] = (retime or spec)(p, r)
            out.append(c)
    return out


def fires(c):
    if c["pat"] not in REAL or not c["calls"]:
        return False
    r1 = tratio(c["arms"])
    if r1 is None or r1 <= TRIGGER or not readable_first(c["arms"]):
        return False
    rt = c.get("retime")
    if rt is None or cards.c6_pass(rt)[0] == "NOISE":
        return True                                     # fail closed: a trigger re-time not read stands
    r2 = tratio(rt)
    return r2 is None or r2 > TRIGGER


def outcome(cells, remeasure=None):
    """The c6n outcome on a record (and, for a NARROW, the narrowed row's re-measure record)."""
    d = cards.c6_decide(cells)[(CARD, LAYER)]
    v = d["verdict"]
    if v.startswith(("VOID", "INCONCLUSIVE", "TRUNCATED")):
        return "NOT READ (%s)" % v, d
    if v == "LOSS":                                     # N34-3, first match
        lc = d["loss"]
        roles = {SITE[k[1]][0] for k in lc}
        ks = {SITE[k[1]][1] for k in lc}
        role = next(iter(roles)) if len(roles) == 1 else None
        kk = next(iter(ks)) if len(ks) == 1 else None
        served = [p for p in REAL if (SITE[p][0] != role if role else SITE[p][1] != kk)]
        if (role or kk is not None) and served:          # a narrowing that leaves no real site served is a BLOCK

            if remeasure is None:
                return "NARROW (%s; re-measure owed)" % ("role " + role if role else "k %d" % kk), d
            d2 = cards.c6_decide(remeasure)[(CARD, LAYER)]
            left = [k for k in d2["loss"] if (SITE[k[1]][0] == role if role else SITE[k[1]][1] == kk)]
            if left:
                return "BLOCK (narrowed row re-measures %d LOSS)" % len(left), d2
            o, d3 = accept(remeasure)
            return "NARROWED -> " + o, d3
        return "BLOCK (LOSS in roles %s at k %s: no narrowing leaves a real site served)" % (sorted(roles), sorted(ks)), d
    return accept(cells)


def accept(cells):
    """N34-2's post-arms criterion on the final record."""
    d = cards.c6_decide(cells)[(CARD, LAYER)]
    if d["verdict"] != "NO LOSS":
        return "NOT ACCEPTED (verdict %s)" % d["verdict"], d
    rows = {r[0]: r for r in d["rows"]}
    realc = [c for c in cells if c["pat"] in REAL and c["calls"]]
    unread = [c for c in realc if rows[c["key"]][1] in ("NOISE", "HARNESS", "NOT-RUN")]
    fired = [c for c in realc if fires(c)]
    wins = [c for c in realc if rows[c["key"]][1] == "WIN"]
    why = []
    if unread:
        why.append("%d real-site cell(s) UNREAD" % len(unread))
    if fired:
        why.append("trigger FIRES at %d real-site cell(s)" % len(fired))
    if not wins:
        why.append("no real-site WIN (%d WIN(s), all synthetic)" % d["wtl"]["WIN"] if d["wtl"]["WIN"] else
                   "no real-site WIN")
    return ("NOT ACCEPTED: " + "; ".join(why)) if why else "ACCEPTED (%d real-site WIN)" % len(wins), d


FAILS = []
N = 0


def drill(name, got, want):
    global N
    N += 1
    ok = got.startswith(want)
    if not ok:
        FAILS.append(name)
    print("%s  %s: %s  [want: %s]" % ("ok  " if ok else "FAIL", name, got, want))


def flat(f):
    return lambda p, r: arms(f(p, r))


def main():
    print("c6n_drill: C6 rule sha %s, constants %s, LAUNCHES %d, TRIGGER %.2f; cards.py from %s" % (
        cards.C6_RULE_SHA, cards.C6_CONST, cards.LAUNCHES, TRIGGER, os.path.join(TREE, "memfn/tests/span_forms")))

    # ---- N34-1: a 1.06 real-site TIE is re-timed and FIRES -------------------------------------------------------
    one = {"key": (CARD, "c6_hex32", "random", LAYER), "pat": "c6_hex32", "calls": 1000, "run": True,
           "arms": arms(1.06)}
    rd = cards.c6_cell(dict(one))[0]
    drill("N34-1 C6's own RE-TIME on a 1.06 real-site cell (reading %s)" % rd,
          "OWES" if cards.c6_owes(one["arms"]) else "NO RE-TIME", "NO RE-TIME")
    drill("N34-1 c6n RE-TIME on the same cell", "OWES" if c6n_owes(one) else "NO RE-TIME", "OWES")
    one["retime"] = arms(1.06)
    drill("N34-1 the 1.06 TIE, re-time reproduces 1.06", "FIRES" if fires(one) else "not fired", "FIRES")
    one["retime"] = arms(1.00)
    drill("N34-1 the 1.06 TIE, re-time reads 1.00", "FIRES" if fires(one) else "not fired", "not fired")
    del one["retime"]
    drill("N34-1 the 1.06 TIE, re-time NOT-RUN (fail closed)", "FIRES" if fires(one) else "not fired", "FIRES")
    syn = {"key": (CARD, "c6_hex1001", "random", LAYER), "pat": "c6_hex1001", "calls": 1000, "run": True,
           "arms": arms(1.06)}
    drill("N34-1 a 1.06 SYNTHETIC cell (the trigger is real-site only)", "OWES" if c6n_owes(syn) else "NO RE-TIME",
          "NO RE-TIME")

    # ---- N34-6: V-body 4 % faster than H64 hides an 8 % V-N regression from a V-N/H64 trigger ----------------------
    h = build(lambda p, r: arms(1.04, vb=0.96) if p in REAL else arms(1.0))
    nf = sum(1 for c in h if fires(c))
    drill("N34-6 drill H (V-N 1.04 x H64, V-body 0.96 x H64 at every real cell)", "FIRES at %d" % nf if nf else
          "silent", "FIRES at")

    # ---- N34-5: a NOISE real-site cell never fires and blocks acceptance ------------------------------------------
    bi = [1.0, 1.0, 2.5, 2.5, 2.5]

    def nspec(p, r):
        if p == "c6_hex32" and r == "random":
            return arms(1.0, vj=bi)
        return arms(0.80) if p in REAL else arms(1.0)
    ns = build(nspec)
    c = next(x for x in ns if x["key"][1:3] == ("c6_hex32", "random"))
    drill("N34-5 a bimodal real-site cell (reading %s, trigger ratio %.2f)" % (
        cards.c6_cell(c)[0], tratio(c["arms"])), "FIRES" if fires(c) else "not fired", "not fired")
    drill("N34-5 acceptance with that cell UNREAD (every other real cell WIN)", outcome(ns)[0],
          "NOT ACCEPTED: 1 real-site cell(s) UNREAD")

    # ---- drill A: the design's own directional prediction (n34's drill A) ----------------------------------------
    def aspec(p, r):
        if p == "c6_dig32":
            return arms({"random": 1.13, "miss-heavy": 1.13, "hit-dense": 0.871, "near-miss": 0.922}[r])
        if p in REAL:
            return arms(0.95)
        return arms(0.10 if p == "c6_hex1001" else 1.0)
    a = build(aspec)
    drill("drill A (prediction) before the arms", outcome(a)[0], "NOT ACCEPTED: trigger FIRES at 2")
    a1 = build(lambda p, r: arms(1.0) if p == "c6_dig32" else aspec(p, r))      # arm 1: scan role -> __body
    drill("drill A after arm 1 (scan-role narrowing)", outcome(a1)[0], "NOT ACCEPTED: no real-site WIN")

    # ---- drill B (N34-2): 1.06 at every real-site cell, one synthetic WIN -----------------------------------------
    def bspec(p, r):
        if p in REAL:
            return arms(1.06)
        return arms(0.10 if p == "c6_hex1001" else 1.0)
    b = build(bspec)
    db = cards.c6_decide(b)[(CARD, LAYER)]
    drill("drill B C6's own verdict (W/T/L %d/%d/%d)" % (db["wtl"]["WIN"], db["wtl"]["TIE"], db["wtl"]["LOSS"]),
          db["verdict"], "NO LOSS")
    drill("drill B under N34-2, before the arms", outcome(b)[0], "NOT ACCEPTED: trigger FIRES")
    b1 = build(lambda p, r: arms(1.0) if p == "c6_dig32" else bspec(p, r))
    ob1 = outcome(b1)[0]
    drill("drill B under N34-2, after arm 1 (window sites untouched)", ob1, "NOT ACCEPTED: trigger FIRES")

    # ---- drill G (N34-3): a reproduced 1.17 LOSS at the scan real site, window sites WIN ---------------------------
    def gspec(p, r):
        if p == "c6_dig32":
            return arms(1.17 if r in ("random", "miss-heavy") else 1.0)
        if p in REAL:
            return arms(0.80)
        return arms(1.0)
    g = build(gspec)
    dg = cards.c6_decide(g)[(CARD, LAYER)]
    drill("drill G C6's own verdict (LOSS cells %s)" % sorted("%s/%s" % k[1:3] for k in dg["loss"]), dg["verdict"],
          "LOSS")
    drill("drill G N34-3 first match, no re-measure yet", outcome(g)[0], "NARROW (role scan")
    gn = build(lambda p, r: arms(1.0) if SITE[p][0] == "scan" else gspec(p, r))   # narrowed: scan stretches -> __body
    og = outcome(g, gn)[0]
    drill("drill G N34-3 first match, narrowed row re-measured", og, "NARROWED -> ACCEPTED")
    drill("drill G' narrowed row still loses at the scan site", outcome(g, g)[0], "BLOCK")

    def g2spec(p, r):                                   # LOSS in both roles at the real sites: no narrowing applies
        if p in REAL and r == "random":
            return arms(1.20)
        return arms(0.80) if p in REAL else arms(1.0)
    drill("drill G'' LOSS in both roles", outcome(build(g2spec))[0], "BLOCK (LOSS in")

    print("c6n_drill: %d drills, %d failed; drill B after the arms: %s; drill G: %s" % (N, len(FAILS), ob1, og))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
