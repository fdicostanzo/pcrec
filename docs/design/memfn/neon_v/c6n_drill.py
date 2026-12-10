#!/usr/bin/env python3
# SPDX-License-Identifier: 0BSD
"""NEON V rev 2.2 (lane neonvd4, review r214; rev 2.1 lane neonvd3, review r212): drills of the clauses c6n_rule.md ADDS
to C6's rule, on constructed outcomes, over C6's OWN functions (c6_arm, c6_pass, c6_cell, c6_decide, c6_owes, _standing)
imported read-only from memfn/tests/span_forms/cards.py. Design-time evidence, not a check: never run by `make`. The
clauses modelled here are neon_v.md §6.3 / §6.5's text, rev 2.2:

  TRIGGER 1.05 (CHOSEN). A cell's TRIGGER RATIO = max(V-N / H64, V-N / V-body) over the arms' UNIT medians [r212 N34-6].
  READ [r214 N4-4]: a real-site cell whose V-body arm is short of LAUNCHES valid launches is UNREAD (fail closed, as C6's
    RULE-1 makes a short arm NOISE for both comparisons).
  RE-TIME (C6's, plus) every READABLE real-site cell whose first-pass trigger ratio exceeds TRIGGER [N34-1]; a re-time
    re-times all FOUR arms (V-body joins C6_DISJOINT) [N4-4].
  FIRES: such a cell whose re-time ratio also exceeds TRIGGER; a re-time NOT-RUN or NOISE, or with V-body short, fires
    (fail closed) [N34-1, N4-4].
  POPULATION [N34-5, r214 N4-7]: a real-site cell reading NOISE, HARNESS or NOT-RUN, or UNREAD by READ, is RE-READ once
    in the same run on a fresh pool; the re-read's reading stands under C6's `_standing` with no second pass (a single-pass
    WIN reads TIE, a LOSS stands); a re-read whose trigger ratio exceeds TRIGGER FIRES (one pass, fail closed); a cell
    still unread blocks ACCEPTANCE (NOT ACCEPTED, never BLOCK).
  NARROW-OR-BLOCK on a standing LOSS, the verdict read WITHOUT its TRUNCATED prefix [r214 N4-8]: the narrowing is the
    narrowest that covers every standing LOSS AND still serves at least one real site, tried in order (a) a k RANGE
    (the widest range around a real site's k holding no LOSS cell's k), (b) one ROLE [r214 N4-3; r212 N34-3]; none ->
    BLOCK. NARROWED if the re-measure reads no LOSS and no fire where narrowed; the re-measure is the FINAL record.
  ARM ADOPTION, on a fire with no standing LOSS [r214 N4-9]: arm 1 is the scan-role narrowing under NARROW-OR-BLOCK's
    terms (admissible iff every fired cell is a scan-role cell and the narrowed row still serves a real site); its
    re-measure is the FINAL record; arm 1 inadmissible -> NOT ACCEPTED (arm 2 is a build lane, D77).
  ACCEPTANCE, written before data [N34-2, N4-8]: the FINAL record's verdict is an UNTRUNCATED NO LOSS, no real-site cell
    UNREAD, no real-site cell FIRES, and at least one real-site cell reads a standing WIN; synthetic WINs never accept.
  SPIN [r214 N4-6]: a launch attempt whose warm-up spin rate is below SPIN_FLOOR x the box's P-core reference is a VOID
    attempt (CPU-QUIET's void: re-launched up to QC_RETIMES more times); a run is REFUSED when more than SPIN_VOID_MAX of
    its attempts void on spin, or every attempt does.

Usage: python3 -I -B c6n_drill.py [TREE]   (TREE: a pcrec tree root; default: four directories above this file).
Prints one line per drill, then one line per MUTANT of the modelled rule (each must turn at least one drill FAIL, or is
declared EQUIVALENT with its reason), and a closing count line. Exit 0 iff every drill reads its stated word and every
non-equivalent mutant is killed.
"""
import os
import sys

TREE = sys.argv[1] if len(sys.argv) > 1 else os.path.abspath(os.path.join(os.path.dirname(__file__), *[".."] * 4))
sys.path.insert(0, os.path.join(TREE, "memfn", "tests", "span_forms"))
import cards  # noqa: E402  (C6's rule functions; read only)

TRIGGER = 1.05
SPIN_FLOOR = 0.7            # CHOSEN (r212 n34: P-core 1.02-1.07 vs background 0.33-0.37 M it/ms)
SPIN_VOID_MAX = 0.05        # CHOSEN before data [r214 N4-6]
CARD, LAYER = "C6-N", "on-a64"
J = [1.000, 1.005, 0.995, 1.0025, 0.9975]          # 0.5 % launch noise, deterministic (n34's drills used 0.5 %)
SITE = dict(cards.C6_SITE)
REAL = list(cards.C6_REAL)
BOUND = list(cards.C6_BOUND)
TIMED = [r for r in cards.REGIMES if r not in cards.APPROX]
MUT = None                  # the mutant under test (None: the rule as written)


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


def arms(v, h=1.0, hb=1.0, vb=1.0, vj=J, vbn=None):
    a = {"V": L(v, vj), "H64": L(h), "H64.b": L(hb), "Vbody": L(vb)}
    if vbn is not None:
        a["Vbody"] = a["Vbody"][:vbn]                  # V-body short of LAUNCHES (CPU-QUIET voids)
    return a


def med(xs):
    a = cards.c6_arm(xs)
    return a[0] if a else None


def tratio(a):
    """The trigger ratio of one pass's arms: max(V/H64, V/V-body) [N34-6]; None if an arm is unread."""
    v, h, b = med(a["V"]), med(a["H64"]), med(a["Vbody"])
    if None in (v, h, b):
        return None
    return max(v / h, v / b)


def vbody_short(a):
    return MUT != "m4" and med(a["Vbody"]) is None


def c6n_owes(cell):
    """C6's RE-TIME, plus every readable real-site cell whose first-pass trigger ratio exceeds TRIGGER [N34-1]."""
    if cards.c6_owes(cell["arms"]):
        return True
    r = tratio(cell["arms"])
    return (cell["pat"] in REAL and cards.c6_pass(cell["arms"])[0] in ("WIN", "LOSS", "TIE") and r is not None
            and r > TRIGGER)


def reading(c):
    """c6n's standing reading of a cell -> (reading, the re-read arms or None). C6's reading, except at a real site: UNREAD
    when C6 reads NOISE/HARNESS/NOT-RUN or V-body is short [N4-4]; an UNREAD cell's re-read stands under `_standing`
    with no second pass [N4-7]."""
    rd = cards.c6_cell(c)[0]
    if c["pat"] not in REAL or not c["calls"]:
        return rd, None
    if MUT == "m8" and rd == "NOT-RUN":
        return "TIE", None
    if rd in ("WIN", "LOSS", "TIE") and not (c.get("run", True) and vbody_short(c["arms"])):
        return rd, None
    if MUT == "m9" and rd == "NOISE":
        return "TIE", None
    rr = c.get("reread")
    if rr is None or MUT == "m11":
        return "UNREAD", None
    r1, aa = cards.c6_pass(rr)
    if vbody_short(rr):
        r1 = "NOISE"
    if r1 == "NOISE" or aa in ("WIN", "LOSS"):
        return "UNREAD", None
    if MUT == "m12":
        return r1, rr
    return cards._standing(r1, None)[0], rr


def fires(c):
    if c["pat"] not in REAL or not c["calls"]:
        return False
    rd, rr = reading(c)
    if rd == "UNREAD":
        return False                                    # it blocks ACCEPTANCE instead [N34-5, N4-7]
    trig = 1.059 if MUT == "m3" else TRIGGER
    if rr is not None:                                  # a re-read: one pass, fail closed [N4-7]
        return tratio(rr) > trig
    r1 = tratio(c["arms"])
    if MUT == "m9" and r1 is None:
        r1 = med(c["arms"]["V"]) / med(c["arms"]["H64"])
    if r1 is None or r1 <= trig:
        return False
    rt = c.get("retime")
    if rt is None or (cards.c6_pass(rt)[0] == "NOISE" and MUT != "m1"):
        return True                                     # fail closed: a trigger re-time not read stands
    r2 = tratio(rt)
    if r2 is None:
        return MUT != "m7"                              # V-body short on the re-time: fail closed [N4-4]
    return r2 > trig


def verdict(cells):
    """C6's verdict, split into (base, truncated?, the standing LOSS keys incl. re-read LOSS, C6's decision)."""
    d = cards.c6_decide(cells)[(CARD, LAYER)]
    v = d["verdict"]
    trunc = v.startswith("TRUNCATED: ")
    base = v[len("TRUNCATED: "):] if trunc else v
    loss = list(d["loss"])
    for c in cells:
        if c["key"] not in loss and c["pat"] in REAL and c["calls"] and c.get("reread") and reading(c)[0] == "LOSS":
            loss.append(c["key"])
    if base == "NO LOSS" and loss:
        base = "LOSS"
    return base, trunc, loss, d


def served(n, pat):
    """Whether the narrowed row n = (k range (lo, hi) or None, the role narrowed away or None) still serves pat."""
    rng, role = n
    r, k = SITE[pat]
    return r != role and (rng is None or rng[0] <= k <= rng[1])


def k_range(ks):
    """(a): the widest k range around a real site's k that holds none of the LOSS k's, serving the most real sites."""
    best = None
    for p in REAL:
        rk = SITE[p][1]
        if rk in ks:
            continue
        lo = max([k + 1 for k in ks if k < rk], default=0)
        hi = min([k - 1 for k in ks if k > rk], default=1 << 30)
        n = ((lo, hi), None)
        sv = sum(1 for q in REAL if served(n, q))
        if best is None or sv > best[0]:
            best = (sv, n)
    return best[1] if best else None


def narrowest(keys):
    """NARROW-OR-BLOCK's search [N4-3]: the first of (a) a k range, (b) one role that covers every key and still serves a
    real site; None -> BLOCK."""
    pats = {k[1] for k in keys}
    ks = {SITE[p][1] for p in pats}
    roles = {SITE[p][0] for p in pats}
    cands = [k_range(ks), (None, next(iter(roles))) if len(roles) == 1 else None]
    if MUT == "m6":
        cands.reverse()                                 # rev 2.1's role-first order
    for n in cands:
        if n is None:
            continue
        if all(not served(n, p) for p in pats) and (MUT == "m5" or any(served(n, p) for p in REAL)):
            return n
    return None


def desc(n):
    rng, role = n
    if role:
        return "role " + role
    lo, hi = rng
    return "k %s..%s" % (lo, "" if hi >= 1 << 30 else hi)


def after_narrow(n, rm, fail):
    """The narrowed row's re-measure (the FINAL record): NARROWED iff no LOSS and no fire where narrowed."""
    _, _, loss, d2 = verdict(rm)
    left = [k for k in loss if not served(n, k[1])] + [c["key"] for c in rm if not served(n, c["pat"]) and fires(c)]
    if left:
        return "%s (narrowed row re-measures %d LOSS or fire where narrowed)" % (fail, len(left)), d2
    o, d3 = accept(rm)
    return "NARROWED (%s) -> %s" % (desc(n), o), d3


def outcome(cells, remeasure=None):
    """The c6n outcome on a record (and, for a NARROW or an adopted arm 1, the narrowed row's re-measure record)."""
    base, trunc, loss, d = verdict(cells)
    if base.startswith(("VOID", "INCONCLUSIVE")) or (MUT == "m10" and trunc):
        return "NOT READ (%s)" % d["verdict"], d
    if base == "LOSS":                                  # read without the TRUNCATED prefix [N4-8]
        n = narrowest(loss)
        if n is None:
            return "BLOCK (LOSS at %s: no narrowing covers every LOSS and serves a real site)" % sorted(
                "%s/%s" % k[1:3] for k in loss), d
        if remeasure is None:
            return "NARROW (%s; re-measure owed)" % desc(n), d
        return after_narrow(n, remeasure, "BLOCK")
    fired = [c["key"] for c in cells if fires(c)]
    if fired and MUT != "m13":                          # ARM ADOPTION [N4-9]
        n = (None, "scan")
        if not all(SITE[k[1]][0] == "scan" for k in fired) or not any(served(n, p) for p in REAL):
            return ("NOT ACCEPTED: trigger FIRES at %d real-site cell(s); arm 1 inadmissible (arm 2 is a build lane)"
                    % len(fired)), d
        if remeasure is None:
            return "FIRES at %d -> ARM 1: NARROW (role scan; re-measure owed)" % len(fired), d
        return after_narrow(n, remeasure, "NOT ACCEPTED")
    return accept(cells)


def accept(cells):
    """N34-2's post-arms criterion on the FINAL record (an UNTRUNCATED NO LOSS, N4-8)."""
    base, trunc, _, d = verdict(cells)
    if base != "NO LOSS" or (trunc and MUT != "m2"):
        return "NOT ACCEPTED (verdict %s)" % ("TRUNCATED: " + base if trunc else base), d
    realc = [c for c in cells if c["pat"] in REAL and c["calls"]]
    rds = {c["key"]: reading(c)[0] for c in realc}
    unread = [k for k, r in rds.items() if r == "UNREAD"]
    fired = [c for c in realc if fires(c)]
    wins = [k for k, r in rds.items() if r == "WIN"]
    why = []
    if unread:
        why.append("%d real-site cell(s) UNREAD" % len(unread))
    if fired:
        why.append("trigger FIRES at %d real-site cell(s)" % len(fired))
    if not wins:
        why.append("no real-site WIN (%d WIN(s), all synthetic)" % d["wtl"]["WIN"] if d["wtl"]["WIN"] else
                   "no real-site WIN")
    return ("NOT ACCEPTED: " + "; ".join(why)) if why else "ACCEPTED (%d real-site WIN)" % len(wins), d


def build(spec, retime=None, reread=None, notrun=()):
    """spec(pat, reg) -> arms dict (first pass). retime / reread (pat, reg) -> arms dict (or None: not run), given ONLY where
    the rule schedules one; default: the first pass's factors re-drawn (the effect reproduces). `notrun`: (pat, reg)
    cells the window cut (NOT-RUN)."""
    out = []
    for p in REAL + BOUND:
        for r in regimes(p):
            c = {"key": (CARD, p, r, LAYER), "pat": p, "calls": calls(p, r), "run": (p, r) not in notrun,
                 "arms": spec(p, r)}
            if c["run"] and c["calls"] and c6n_owes(c):
                c["retime"] = (retime or spec)(p, r)
            if c["run"] and c["calls"] and reading(c)[0] == "UNREAD":
                rr = (reread or spec)(p, r)
                if rr is not None:
                    c["reread"] = rr
            out.append(c)
    return out


# ---- SPIN [r214 N4-6] -------------------------------------------------------------------------------------------
def spin_launch(rates, ref):
    """One launch: the attempts' spin rates in order -> the index of the first valid attempt, or None (VOID)."""
    for i, s in enumerate(rates[:1 + cards.QC_RETIMES]):
        if MUT == "m14" or s >= SPIN_FLOOR * ref:
            return i
    return None


def spin_refused(attempts, ref):
    """A run's spin rates over every attempt -> REFUSED?"""
    if MUT == "m14":
        return False
    v = sum(1 for s in attempts if s < SPIN_FLOOR * ref)
    return v == len(attempts) or v / len(attempts) > SPIN_VOID_MAX


FAILS = []
N = 0
QUIET = False


def drill(name, got, want):
    global N
    N += 1
    ok = got.startswith(want)
    if not ok:
        FAILS.append(name)
    if not QUIET:
        print("%s  %s: %s  [want: %s]" % ("ok  " if ok else "FAIL", name, got, want))


# N4-1's directional whole-search ratios (r214 n4 lens, rounds 2; V12 re-measured the window cells): V-N / H64 and
# V-body / H64 per real-site cell, C6's own regimes (§13 item 12)
MEAS = {("c6_hex32", "hit-dense"): (0.1034 / 0.4968, 0.4960 / 0.4968),
        ("c6_hex32", cards.NMI): (1.486 / 4.740, 4.738 / 4.740),
        ("c6_hex32", "miss-heavy"): (0.2011 / 0.2215, 0.2223 / 0.2215),
        ("c6_hex32", "random"): (0.1159 / 0.1171, 0.1171 / 0.1171),
        ("c6_hexb32", "hit-dense"): (0.2014 / 0.6216, 0.6238 / 0.6216),
        ("c6_hexb32", cards.NMI): (1.245 / 1.483, 1.483 / 1.483),
        ("c6_hexb32", "miss-heavy"): (0.2028 / 0.2141, 0.2127 / 0.2141),
        ("c6_hexb32", "random"): (0.1173 / 0.1189, 0.1185 / 0.1189),
        ("c6_dig32", "hit-dense"): (0.0959 / 0.2570, 0.2497 / 0.2570),
        ("c6_dig32", "near-miss"): (1.214 / 3.999, 3.996 / 3.999),
        ("c6_dig32", "miss-heavy"): (0.5827 / 0.5321, 0.5309 / 0.5321),
        ("c6_dig32", "random"): (0.7242 / 0.6431, 0.6473 / 0.6431)}


def drills():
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
    # ---- r214 N4-5: the rows no rev 2.1 drill moved (each names the mutant it kills) ------------------------------
    bi = [1.0, 1.0, 2.5, 2.5, 2.5]
    one["retime"] = arms(1.0, vj=[1.0, 1.0, 1.0, 0.4, 0.4])          # NOISE (spread 0.6), its median 1.00
    drill("N4-5 [m1] the 1.06 TIE, re-time NOISE (bimodal, median 1.00) fires (fail closed)", "FIRES" if fires(one) else "not fired",
          "FIRES")
    one["retime"] = arms(1.06, vbn=4)
    drill("N4-5 [m7] the 1.06 TIE, re-time with V-body short (ratio unread) fires", "FIRES" if fires(one) else
          "not fired", "FIRES")
    for f, w in ((1.05, "not fired"), (1.051, "FIRES")):
        c = dict(one, arms=arms(f), retime=arms(f))
        drill("N4-5 [m3] the TRIGGER boundary: %.3f reproduced" % f, "FIRES" if fires(c) else "not fired", w)

    # ---- N34-6: V-body 4 % faster than H64 hides an 8 % V-N regression from a V-N/H64 trigger ----------------------
    h = build(lambda p, r: arms(1.04, vb=0.96) if p in REAL else arms(1.0))
    nf = sum(1 for c in h if fires(c))
    drill("N34-6 drill H (V-N 1.04 x H64, V-body 0.96 x H64 at every real cell)", "FIRES at %d" % nf if nf else
          "silent", "FIRES at")

    # ---- N34-5 / N4-7: an unread real-site cell, its one re-read ---------------------------------------------------
    def nspec(p, r):
        if p == "c6_hex32" and r == "random":
            return arms(1.0, vj=bi)
        return arms(0.80) if p in REAL else arms(1.0)
    ns = build(nspec)
    c = next(x for x in ns if x["key"][1:3] == ("c6_hex32", "random"))
    drill("N34-5 a bimodal real-site cell (C6 reading %s, trigger ratio %.2f)" % (
        cards.c6_cell(c)[0], tratio(c["arms"])), "FIRES" if fires(c) else "not fired", "not fired")
    drill("N34-5 [m9] acceptance with that cell UNREAD after its re-read (still bimodal)", outcome(ns)[0],
          "NOT ACCEPTED: 1 real-site cell(s) UNREAD")
    rr = build(nspec, reread=lambda p, r: arms(0.80))
    drill("N4-7 [m11] the same cell re-read once on a fresh pool (0.80: a single-pass WIN reads TIE)", outcome(rr)[0],
          "ACCEPTED (11 real-site WIN)")

    def wspec(p, r):                                    # every real cell a TIE but one, unread on its first pass
        if p == "c6_hex32" and r == "hit-dense":
            return arms(0.5, vj=bi)
        return arms(1.0)
    drill("N4-7 [m12] the only real-site WIN is a re-read's single pass", outcome(build(
        wspec, reread=lambda p, r: arms(0.5)))[0], "NOT ACCEPTED: no real-site WIN")
    drill("N4-7 a re-read reading 1.10 x H64 fires (one pass, fail closed)", outcome(build(
        nspec, reread=lambda p, r: arms(1.10)))[0], "NOT ACCEPTED: trigger FIRES at 1")
    hs = build(lambda p, r: arms(0.80, hb=1.30) if (p, r) == ("c6_hexb32", "random") else
               (arms(0.80) if p in REAL else arms(1.0)))
    drill("N4-5 a HARNESS real-site cell (A/A 1.30, re-read alike) is UNREAD", outcome(hs)[0],
          "NOT ACCEPTED: 1 real-site cell(s) UNREAD")
    nr = build(lambda p, r: arms(0.80) if p in REAL else arms(1.0), notrun={("c6_dig32", "random")})
    drill("N4-5 [m2] a NOT-RUN real-site cell (window cut)", outcome(nr)[0], "NOT ACCEPTED (verdict TRUNCATED: NO LOSS)")
    nrs = build(lambda p, r: arms(0.80) if p in REAL else arms(1.0), notrun={("c6_hex1001", "random")})
    drill("N4-8 [m2] a NOT-RUN synthetic cell: ACCEPTANCE needs an untruncated NO LOSS", outcome(nrs)[0],
          "NOT ACCEPTED (verdict TRUNCATED: NO LOSS)")
    vd = build(lambda p, r: arms(0.80, hb=1.30) if p in BOUND else arms(0.80))
    drill("N4-5 [m2] an A/A that fails at every synthetic cell", outcome(vd)[0], "NOT READ (VOID")

    # ---- N4-4: an unread V-body arm never disables the trigger -------------------------------------------------
    def aspec4(vbn):
        return lambda p, r: (arms(1.10, vbn=vbn) if p == "c6_dig32" else arms(0.80) if p in REAL else arms(1.0))
    drill("N4-4 [m4] (a) dig32 V-N 1.10 x H64, V-body short at first pass and re-read", outcome(build(aspec4(4)))[0],
          "NOT ACCEPTED: 4 real-site cell(s) UNREAD")
    drill("N4-4 (a') the same, V-body read on the re-read", outcome(build(aspec4(4), reread=aspec4(None)))[0],
          "FIRES at 4 -> ARM 1: NARROW (role scan")
    drill("N4-4 (a0) control: V-body read at first pass", outcome(build(aspec4(None)))[0],
          "FIRES at 4 -> ARM 1: NARROW (role scan")

    # ---- drill A, rev 2.2: N4-1's MEASURED directional ratios (replaces rev 2.1's assumed 0.95) ------------------
    def aspec(p, r):
        if (p, r) in MEAS:                              # (a window k 31 near-miss is N/A: never read)
            v, vb = MEAS[(p, r)]
            return arms(v, vb=vb)
        return arms(0.10 if p == "c6_hex1001" else 1.0)
    a = build(aspec)
    oa = outcome(a)[0]
    drill("drill A (N4-1 measured, directional) [m13] before the arms", oa, "FIRES at 2 -> ARM 1: NARROW (role scan")
    a1 = build(lambda p, r: arms(1.0) if SITE[p][0] == "scan" else aspec(p, r))      # arm 1: scan role -> __body
    oa1 = outcome(a, a1)[0]
    drill("drill A arm 1 adopted and re-measured (scan role at __body)", oa1, "NARROWED (role scan) -> ACCEPTED (4")

    # ---- drill B (N34-2): 1.06 at every real-site cell, one synthetic WIN -----------------------------------------
    def bspec(p, r):
        if p in REAL:
            return arms(1.06)
        return arms(0.10 if p == "c6_hex1001" else 1.0)
    b = build(bspec)
    db = cards.c6_decide(b)[(CARD, LAYER)]
    drill("drill B C6's own verdict (W/T/L %d/%d/%d)" % (db["wtl"]["WIN"], db["wtl"]["TIE"], db["wtl"]["LOSS"]),
          db["verdict"], "NO LOSS")
    ob = outcome(b)[0]
    drill("drill B under N34-2 (fires in both roles: arm 1 inadmissible)", ob, "NOT ACCEPTED: trigger FIRES at 12")
    b1 = build(lambda p, r: arms(1.0) if p == "c6_dig32" else bspec(p, r))
    drill("drill B' fires at the window sites only (arm 1 is the scan role: inadmissible)", outcome(b1)[0],
          "NOT ACCEPTED: trigger FIRES at 8")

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
    drill("drill G first match, no re-measure yet", outcome(g)[0], "NARROW (role scan")
    gn = build(lambda p, r: arms(1.0) if SITE[p][0] == "scan" else gspec(p, r))   # narrowed: scan stretches -> __body
    og = outcome(g, gn)[0]
    drill("drill G first match, narrowed row re-measured", og, "NARROWED (role scan) -> ACCEPTED")
    drill("drill G' narrowed row still loses at the scan site", outcome(g, g)[0], "BLOCK")

    def g2spec(p, r):                                   # LOSS in both roles at the real sites: no narrowing applies
        if p in REAL and r == "random":
            return arms(1.20)
        return arms(0.80) if p in REAL else arms(1.0)
    drill("drill G'' [m5] LOSS in both roles", outcome(build(g2spec))[0], "BLOCK (LOSS at")
    drill("N4-8 [m10] drill G'' with one synthetic cell NOT-RUN (TRUNCATED: LOSS)", outcome(build(
        g2spec, notrun={("c6_hex1001", "random")}))[0], "BLOCK (LOSS at")

    # ---- N4-3: a synthetic-only LOSS never narrows away a role ---------------------------------------------------
    def kspec(loss):
        return lambda p, r: (arms(1.25) if (p, r) in loss else arms(0.80) if p in REAL else arms(1.0))
    lb = {("c6_hex1001", "random")}
    kb = build(kspec(lb))
    drill("N4-3 [m6] (b) LOSS only at k 1000 (window), every real site WIN", outcome(kb)[0], "NARROW (k 0..999;")
    kbn = build(lambda p, r: arms(1.0) if SITE[p][1] >= 1000 else kspec(lb)(p, r))
    okb = outcome(kb, kbn)[0]
    drill("N4-3 (b) the k-range narrowing re-measured", okb, "NARROWED (k 0..999) -> ACCEPTED (12")
    lc = {("c6_hex33", "random"), ("c6_hex1001", "random")}
    drill("N4-3 (c) LOSS at k 32 and k 1000", outcome(build(kspec(lc)))[0], "NARROW (k 0..31;")
    ld = {("c6_dig25", "random"), ("c6_hex1001", "random")}
    drill("N4-3 (d) LOSS at scan k 24 and window k 1000 (two roles, no real k)", outcome(build(kspec(ld)))[0],
          "NARROW (k 25..999;")
    le = {("c6_hex1001", "random"), ("c6_hex1001", "hit-dense")}
    drill("N4-3 (e) LOSS at window k 1000 in two regimes", outcome(build(kspec(le)))[0], "NARROW (k 0..999;")
    lf = {("c6_dig32", "random"), ("c6_hex1001", "random")}
    drill("N4-3 (f) LOSS at the scan real site AND window k 1000 (no single narrowing: Q-10)",
          outcome(build(kspec(lf)))[0], "BLOCK (LOSS at")

    # ---- N4-6: the spin-rate VOID and REFUSED ----------------------------------------------------------------
    ref = 1.05
    drill("N4-6 [m14] a launch whose first attempt spins at 0.35 (E-core), the next at 1.04", str(spin_launch(
        [0.35, 1.04], ref)), "1")
    drill("N4-6 a launch whose every attempt spins at 0.35", str(spin_launch([0.35, 0.35, 0.35], ref)), "None")
    drill("N4-6 a run, 4 of 100 attempts void on spin", "REFUSED" if spin_refused([0.35] * 4 + [1.04] * 96, ref)
          else "run", "run")
    drill("N4-6 [m14] a run, 6 of 100 attempts void on spin", "REFUSED" if spin_refused([0.35] * 6 + [1.04] * 94, ref)
          else "run", "REFUSED")
    drill("N4-6 [m14] a whole run on E-cores", "REFUSED" if spin_refused([0.35] * 100, ref) else "run", "REFUSED")
    return {"A": oa1, "G": og, "N4-3b": okb}


MUTANTS = [("m1", "a trigger re-time NOISE no longer fires"), ("m2", "the TRUNCATED/VOID checks dropped from ACCEPTANCE"),
           ("m3", "TRIGGER 1.05 -> 1.059"), ("m4", "V-body short ignored (rev 2.1: the trigger silently off)"),
           ("m5", "no served-check on a narrowing"), ("m6", "role tried before the k range (rev 2.1's order)"),
           ("m7", "a re-time ratio unread (V-body short) does not fire"),
           ("m8", "a NOT-RUN real-site cell read as TIE"),
           ("m9", "readability dropped (a NOISE real-site cell read and fired)"),
           ("m10", "TRUNCATED: LOSS read as NOT READ (rev 2.1's drill, N4-8)"), ("m11", "no re-read of an UNREAD cell"),
           ("m12", "a re-read's single-pass WIN counted as a WIN"), ("m13", "no arm adoption on a fire (rev 2.1)"),
           ("m14", "the spin floor not applied")]
EQUIVALENT = {"m5": "in C6's population every role holds a real site and `k_range` only builds ranges holding a real "
                    "site's k, so no candidate narrowing can serve none: the served-check is unreachable here (it binds "
                    "on a population with a real-site-free role)",
              "m8": "a NOT-RUN cell always prefixes the verdict TRUNCATED, and ACCEPTANCE needs an untruncated NO LOSS "
                    "(N4-8), so the UNREAD reading of a NOT-RUN real-site cell never decides alone (killed only with m2)"}


def main():
    global MUT, QUIET
    print("c6n_drill: C6 rule sha %s, constants %s, LAUNCHES %d, TRIGGER %.2f, SPIN_FLOOR %.2f, SPIN_VOID_MAX %.2f; "
          "cards.py from %s" % (cards.C6_RULE_SHA, cards.C6_CONST, cards.LAUNCHES, TRIGGER, SPIN_FLOOR, SPIN_VOID_MAX,
                                os.path.join(TREE, "memfn/tests/span_forms")))
    last = drills()
    n, f = N, list(FAILS)
    killed = live = 0
    QUIET = True
    for m, what in MUTANTS:
        MUT = m
        del FAILS[:]
        drills()
        k = len(FAILS)
        if m in EQUIVALENT:
            print("mut   %s (%s): %d drill(s) FAIL; EQUIVALENT: %s" % (m, what, k, EQUIVALENT[m]))
        elif k:
            killed += 1
            print("mut   %s (%s): KILLED by %d drill(s), first: %s" % (m, what, k, FAILS[0]))
        else:
            live += 1
            print("mut   %s (%s): SURVIVES" % (m, what))
    MUT = None
    print("c6n_drill: %d drills, %d failed; mutants %d killed, %d survive, %d equivalent; drill A (measured) after arm 1: "
          "%s; N4-3 (b): %s; drill G: %s" % (n, len(f), killed, live, len(EQUIVALENT), last["A"], last["N4-3b"],
                                            last["G"]))
    return 1 if (f or live) else 0


if __name__ == "__main__":
    sys.exit(main())
