#!/usr/bin/env python3
"""span_arms unit L2's CENSUS (docs/design/span_arms.md rev 3.7 §14.4 L2
"Census (first)", common (1), RULING-4; review r132 ROUTES-2, MODEL-3, POP-11):
the MODEL's predicted movers at the unit's base, and (with a SUBJECT build)
the two-sided compare of the model against the subject at the feature gate.

THE MODEL reads no compiler code and never calls `rb_top`. It applies TOP's
two rows (span_arms §14.3 D-4) by hand-rule over the ROOT's runs, built by
census_l1.py's exact-set scanner (census_l3.py's `meet_seq_lg`: the guards
met with the consumed positions, the left/right leftovers past the root's
edges):

  * the root: one sequence (a top-level alternation is COUNTED, not modelled);
    `lg` the left leftovers at -1, -2, ... and `rg` the right leftovers at
    0, 1, ... past the end, contiguous, each in the run domain (1..128);
    `head` the exact in-domain consumed positions from the start, `tail` the
    same from the end (its last 32 kept), `all` = every consumed slot exact
    and in domain and at most 32 of them (the root's language is one string);
  * `maxw` (the root's maximum width) is OBSERVED from the base compiler's
    `width` fact (an input to TOP, not its output);
  * the consumed `best` is OBSERVED as the base compiler's facts of the
    CONSUMED SPELLING: the pattern with every narrowed position respelled
    (census_l1's method) and every positive lookaround removed, so no TOP row
    can fire on it: `req_whole_run` and its `req_landmark_maxoff`;
  * BACK (lg.n > 0): `lg ++ head`, where `all` also `++ rg`, at -lg.n, extent
    `[lg.n, min(lg.n + head.n, 32))`; displaces where `fwd_reentry` is false,
    or (1) the consumed best is empty and the root's set states no byte at a
    bounded offset (the base's `req_set_maxoff` of the pattern), or (2) the
    best is at no static bound and the extent is non-empty;
  * AHEAD (rg.n > 0): `head ++ rg` at 0 where `all`, else `tail ++ rg` at
    `maxw - tail.n` (unbounded where `maxw` is); extent `[0, cons.n)` clipped;
    displaces where its K is BOUNDED, or (1), or (2), on EVERY route (R-1);
  * the run is the best of the consumed best and every displacing candidate
    by INFORMATION (8 - ceil(log2 |S|) per position); an information TIE is
    decided by the byte-rate rows, which the model does not model: COUNTED;
    a run under 16 bits is not listed.
  Routes (ROUTES-2, keyed on the walk's input): `fwd` = default and
  `--engine=vm -fprefilter`; `nofwd` = `--engine=vm` and `-fno-req-handoff`.

Spellings (POP-11): `(*pla:`, `(*positive_lookahead:`, `(?*`, `(*napla:`,
`(*non_atomic_positive_lookahead:` are read as `(?=`, and `(*plb:`,
`(*positive_lookbehind:`, `(?<*`, `(*naplb:`, `(*non_atomic_positive_lookbehind:`
as `(?<=` (the walk treats them identically).

THE COMPARE (MODEL-3): only `req_whole_run` and `req_landmark_maxoff` (and the
extent, read through `req_byte`: a consumed position's byte, or the set's
pick where the extent is empty) are compared; every other column (HANDOFF,
`run_pin`'s spelling, `RX_REQ_RUN`'s `@`, WHY, the prefilter form) is
REPORTED per mover.

usage: census_l2.py BASE TREE BENCH_FILE OUT_DIR [--subject PCREC] [--jobs N]
exit: 0 = PROCEED, every EXPECT row agreeing, and (with --subject) observed
movers == predicted movers with no read row disagreeing; 1 = a disagreement;
2 = STOP (the model predicts no mover); 3 = both.
"""
import concurrent.futures as cf
import importlib.util
import math
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, rel))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


L3 = _load("census_l3", "../l3cen_evidence/census_l3.py")
L1 = L3.L1
E1 = L1.E1
ABSTAINS = L1.ABSTAINS
Pos, Look, Res, ZERO = L1.Pos, L1.Look, L1.Res, L1.ZERO
is_pos, in_domain = L1.is_pos, L1.in_domain
STORE = 32
UNB = None            # an unbounded K
MIN_BITS = 16         # PCREC_MIN_REQ_RUN_BITS
TIMEOUT = 60
ROUTES = {"default": [], "vm": ["--engine=vm"], "vmpf": ["--engine=vm", "-fprefilter"],
          "noh": ["-fno-req-handoff"]}
# OBSERVED only (identity-gate review, lane l2build): the utf8 listing of the default route, and the runs a
# compound split states for its parts (`RX__<part>_REQ_RUN`, default route) -- two populations the byte
# routes do not count. A move there is predicted at the PATTERN level (an alternation root by its parts).
OBS_EXTRA = ("u8", "parts")


def part_runs(rows):
    if rows is None:
        return None
    return (tuple(sorted((k, v) for k, v in rows.items() if re.match(r"RX__\w+_REQ_RUN$", k))), None, None, None)
FWD = {"default": True, "vmpf": True, "vm": False, "noh": False}

AHEAD_SP = [b"(*non_atomic_positive_lookahead:", b"(*positive_lookahead:", b"(*napla:", b"(*pla:", b"(?*"]
BEHIND_SP = [b"(*non_atomic_positive_lookbehind:", b"(*positive_lookbehind:", b"(*naplb:", b"(*plb:", b"(?<*"]
LOOKAHEAD_RE = re.compile(rb"\(\?=|\(\*pla:|\(\*positive_lookahead:|\(\?\*|\(\*napla:|\(\*non_atomic_positive_lookahead:")


CALLOUT_RE = re.compile(rb"\(\?C(?:[0-9]*|\"[^\"]*\"|'[^']*'|`[^`]*`|\{[^}]*\})\)")
UNROLL_RE = re.compile(rb"\{([1-4])\}")


def unroll(p):
    """`(?:G){n}` (n <= 4, G holding no capturing group and no backreference) as `(?:G)` written n times: the same
    language, and each copy's positions spellable one by one (a counted group's narrowing is not)."""
    i = 0
    while True:
        j = p.find(b"(?:", i)
        if j < 0:
            return p
        e = E1.group_end(p, j)
        m = UNROLL_RE.match(p, e)
        body = p[j + 3:e - 1]
        if m and not re.search(rb"\((?!\?)|\\[1-9gk]|\(\?P?<[A-Za-z]|\(\?'", body):
            p = p[:j] + p[j:e] * int(m.group(1)) + p[m.end():]
            i = j + 3
            continue
        i = j + 3


def normalize(p):
    """The alternative positive-lookaround spellings as `(?=` / `(?<=`,
    outside classes and escapes; callouts (zero-width, no byte) deleted; small counted
    non-capturing groups unrolled (`unroll`)."""
    p = CALLOUT_RE.sub(b"", p)
    out = bytearray(); i = 0
    while i < len(p):
        c = p[i:i + 1]
        if c == b"\\":
            if p[i + 1:i + 2] == b"Q":
                k = p.find(b"\\E", i + 2); k = len(p) if k < 0 else k + 2
                out += p[i:k]; i = k; continue
            out += p[i:i + 2]; i += 2; continue
        if c == b"[":
            j = E1.skip_class(p, i); out += p[i:j]; i = j; continue
        hit = False
        for sp, to in [(s, b"(?=") for s in AHEAD_SP] + [(s, b"(?<=") for s in BEHIND_SP]:
            if p.startswith(sp, i):
                out += to; i += len(sp); hit = True; break
        if not hit:
            out += c; i += 1
    try:
        return unroll(bytes(out))
    except Exception:
        return bytes(out)


def look_spans(p):
    """Every positive lookaround group's span (outside classes/escapes)."""
    spans = []; i = 0
    while i < len(p):
        c = p[i:i + 1]
        if c == b"\\":
            if p[i + 1:i + 2] == b"Q":
                k = p.find(b"\\E", i + 2); i = len(p) if k < 0 else k + 2; continue
            i += 2; continue
        if c == b"[":
            i = E1.skip_class(p, i); continue
        if p.startswith(b"(?=", i) or p.startswith(b"(?<=", i):
            e = E1.group_end(p, i)
            spans.append((i, e)); i = e; continue
        i += 1
    return spans


def root_model(p):
    """-> dict(kind, lg, rg, head, tail, all, narrowed, limits)."""
    if b"(?x" in p or b"(?i" in p or re.search(rb"\(\?[a-zA-Z-]*i[a-zA-Z-]*[:)]", p):
        raise L1.Abstain("(?x) or (?i)")
    L1.E2.scan(p)
    br = E1.alts(p, 0, len(p))
    if len(br) > 1:
        return {"kind": "altroot", "limits": ["alternation root"]}
    res = Res()
    slots, nv = L1.flatten(p, br[0][0], br[0][1], res, True)
    nv2, left, right = L3.meet_seq_lg(slots, res)
    if nv or nv2:
        return {"kind": "dead", "limits": sorted(set(res.limits))}
    lg = []; k = -1
    while k in left and in_domain(left[k]):
        lg.append(left[k]); k -= 1
    lg.reverse()
    rg = []; k = 0
    while k in right and in_domain(right[k]):
        rg.append(right[k]); k += 1
    cons = [x for x in slots if x != ZERO and not isinstance(x, Look)]
    head = []
    for x in cons:
        if not is_pos(x) or not in_domain(x.narrow):
            break
        head.append(x.narrow)
    tail = []
    for x in reversed(cons):
        if not is_pos(x) or not in_domain(x.narrow):
            break
        tail.append(x.narrow)
    tail.reverse()
    allr = len(head) == len(cons) and len(cons) <= STORE
    head = head[:STORE]; tail = tail[-STORE:]
    narrowed = []; unspell = 0
    for q in res.positions:
        if q.narrow != q.set:
            if q.spellable:
                narrowed.append((q.span, q.narrow))
            else:
                unspell += 1
    return {"kind": "root", "lg": lg[-STORE:], "rg": rg[:STORE], "head": head, "tail": tail, "all": allr,
            "narrowed": narrowed, "unspellable": unspell, "limits": sorted(set(res.limits))}


def consumed_spelling(p, narrowed):
    edits = [((s, e), L1.spell_set(new)) for (s, e), new in narrowed]
    edits += [((s, e), b"") for s, e in look_spans(p)]
    q = p
    for (s, e), new in sorted(edits, key=lambda x: -x[0][0]):
        q = q[:s] + new + q[e:]
    return q


def info_sets(sets):
    return sum(8 - math.ceil(math.log2(len(s))) if len(s) <= 128 else 0 for s in sets)


def parse_sets(v):
    """req_whole_run listing -> list of frozensets, None for none, 'mask' if masked."""
    if not v or v == "none":
        return None
    if "/" in v:
        return "mask"
    sets = []; i = 0
    while i < len(v):
        if v[i] == "[":
            j = v.index("]", i); body = v[i + 1:j]; i = j + 1
            s = set(); q = 0
            while q < len(body):
                lo = int(body[q:q + 2], 16); q += 2; hi = lo
                if q < len(body) and body[q] == "-":
                    hi = int(body[q + 1:q + 3], 16); q += 3
                s.update(range(lo, hi + 1))
            sets.append(frozenset(s))
        else:
            sets.append(frozenset([int(v[i:i + 2], 16)])); i += 2
    return sets


def kval(v):
    if v in (None, "none"):
        return "none"
    if v == "unbounded":
        return UNB
    return int(v)


def facts(pcrec, pat, route=(), enc="byte"):
    try:
        r = subprocess.run([pcrec, "-p", "rx", "--features", "all", "--emit-facts=" + enc, *route, "--pattern", pat],
                           capture_output=True, timeout=TIMEOUT)
    except subprocess.TimeoutExpired:
        return None
    if r.returncode != 0:
        return None
    rows = {}; sec = None
    for line in r.stdout.decode("utf-8", "surrogateescape").splitlines():
        if line.startswith("#section "):
            sec = line.split()[1]; continue
        if line.startswith("#"):
            continue
        x = line.split("\t")
        if x[0] != enc or len(x) < 2:
            continue
        if sec == "facts" and len(x) > 6:
            rows[x[1]] = x[6]
            if len(x) > 7:
                rows["why:" + x[1]] = x[7]
        elif len(x) >= 3 and x[1].startswith("RX_"):
            rows[x[1]] = x[2]
    return rows


def set_bounded(maxoff):
    """Does the set state a byte at a static bound? (`req_set_maxoff`)"""
    if not maxoff or maxoff == "none":
        return False
    return any(m.split(":")[1] != "unbounded" for m in maxoff.split(","))


def predict(m, best, best_k, set_has_bounded, maxw, fwd):
    """The model's run on one route: (sets, K, (lo, hi)) or None, and a tie flag."""
    bn = len(best) if best else 0
    cands = []
    lf1 = bn == 0 and not set_has_bounded
    def lf(lo, hi):
        return lf1 or (bn > 0 and best_k is UNB and lo < hi)
    if m["lg"]:
        t = len(m["lg"])
        r = (m["lg"] + m["head"])[:STORE]; hi = len(r)
        if m["all"] and m["rg"]:
            r = (r + m["rg"])[:STORE]
        if not fwd or lf(t, hi):
            cands.append((r, -t, (t, hi)))
    if m["rg"]:
        cons = m["head"] if m["all"] else m["tail"]
        r = (cons + m["rg"])[:STORE]
        if m["all"]:
            k = 0
        else:
            k = UNB if maxw is UNB else maxw - len(m["tail"])
        ext = (0, min(len(cons), len(r)))
        if k is not UNB or lf(*ext):
            cands.append((r, k, ext))
    win = (best, best_k, (0, bn)) if best else None
    tie = False
    for c in cands:
        ci = info_sets(c[0]); wi = info_sets(win[0]) if win else 0
        if ci > wi:
            win = c; tie = False
        elif ci == wi and win is not None and c[0] != win[0]:
            tie = True
    if win is None or info_sets(win[0]) < MIN_BITS:
        return None, tie
    return win, tie


def maxw_model(p, a, b):
    """The maximum byte width of p[a:b] by the scanner (UNB unbounded);
    abstains on a construct whose byte width it cannot read."""
    best = 0
    for sa, sb in E1.alts(p, a, b):
        tot = 0
        for (s, ae, e, kind, rmin, rmax) in E1.seq_items(p, sa, sb):
            if kind == "zero" or rmax == 0:
                continue
            if kind == "quote":
                raise L1.Abstain("width: \\Q")
            if kind == "cons":
                if p[s:s + 1] == b"\\" and (p[s + 1:s + 2] in (b"R", b"X", b"C", b"k", b"g") or p[s + 1:s + 2].isdigit()):
                    raise L1.Abstain("width: escape")
                w = 1
            else:
                w = maxw_model(p, kind[1], kind[2])
            if w == 0:
                continue
            if w is UNB or rmax is None:
                tot = UNB; break
            tot += w * rmax
        if tot is UNB:
            return UNB
        best = max(best, tot)
    return best


def width_max(rows):
    w = (rows or {}).get("width") or ""
    mm = re.match(r"\[(\d+),(inf|\d+)[\])]", w)
    if not mm:
        return "?"
    return UNB if mm.group(2) == "inf" else int(mm.group(2))


def obs(rows):
    if rows is None:
        return None
    return (rows.get("req_whole_run"), rows.get("req_landmark_maxoff"), rows.get("req_byte"),
            rows.get("why:req_whole_run"))


def one(args):
    base, subj, src, pat = args
    rec = {"src": src, "pat": pat}
    np_ = normalize(pat)
    rec["obs_base"] = {r: obs(facts(base, pat, a)) for r, a in ROUTES.items()}
    if subj:
        rec["obs_subj"] = {r: obs(facts(subj, pat, a)) for r, a in ROUTES.items()}
        sf = facts(subj, pat)
        rec["subj_stamps"] = {k: (sf or {}).get(k) for k in ("RX_REQ_HANDOFF", "RX_REQ_RUN", "RX_REQ_WHY",
                                                           "RX_DFA_PREFILTER", "run_pin")}
    bf = facts(base, pat)
    rec["obs_base"]["u8"] = obs(facts(base, pat, ["-e", "utf8"], "utf8"))
    rec["obs_base"]["parts"] = part_runs(bf)
    if subj:
        rec["obs_subj"]["u8"] = obs(facts(subj, pat, ["-e", "utf8"], "utf8"))
        rec["obs_subj"]["parts"] = part_runs(sf)
    rec["base_stamps"] = {k: (bf or {}).get(k) for k in ("RX_REQ_HANDOFF", "RX_REQ_RUN", "RX_REQ_WHY",
                                                       "RX_DFA_PREFILTER", "run_pin")}
    try:
        m = root_model(np_)
    except ABSTAINS as e:
        rec["abstain"] = str(e); return rec
    except Exception as e:
        rec["abstain"] = "scanner: %s" % type(e).__name__; return rec
    rec["kind"] = m["kind"]
    if m["kind"] == "altroot":
        # a compound split states each top-level alternative's own run: predict each part as a pattern,
        # where the base splits the pattern at all (it states part runs)
        pp = []
        if not (rec["obs_base"]["parts"] or ((),))[0]:
            rec["pred_parts"] = pp
            return rec
        for sa, sb in E1.alts(np_, 0, len(np_)):
            alt = np_[sa:sb]
            if not LOOKAHEAD_RE.search(alt):
                continue
            s = one((base, None, src, alt))
            if "pred" in s and any(s["obs_base"][rt] is not None and not pred_equals(s["pred"][rt], s["obs_base"][rt])
                                   for rt in ROUTES):
                pp.append(alt)
        rec["pred_parts"] = pp
        return rec
    if m["kind"] != "root":
        return rec
    rec["m"] = m
    if bf is None:
        rec["refused"] = True; return rec
    if not m["rg"]:
        # §14.4 L2: both of L2's changes read the root's right guard (AHEAD's `when`, BACK's `++ rg`
        # clause); with none, every route keeps the base's run, K and extent.
        rec["pred"] = {r: ("=",) + tuple((rec["obs_base"][r] or (None, None, None))[:3]) for r in ROUTES}
        rec["ties"] = set(); rec["nomove"] = True
        return rec
    cs = consumed_spelling(np_, m["narrowed"])
    cf_ = facts(base, cs)
    if cf_ is None:
        rec["abstain"] = "consumed spelling refused"; return rec
    best = parse_sets(cf_.get("req_whole_run"))
    if best == "mask":
        rec["abstain"] = "masked run"; return rec
    best_k = kval(cf_.get("req_landmark_maxoff")) if best else "none"
    try:
        maxw = maxw_model(np_, 0, len(np_))
    except ABSTAINS as e:
        rec["abstain"] = str(e); return rec
    wf = width_max(bf)
    if wf != "?" and wf != maxw:
        rec["abstain"] = "width model disagrees with the width fact"; return rec
    sb = set_bounded(bf.get("req_set_maxoff"))
    pred = {}
    for r in ROUTES:
        p, tie = predict(m, best, best_k, sb, maxw, FWD[r])
        pred[r] = p; rec.setdefault("ties", set())
        if tie:
            rec["ties"].add(r)
    rec["pred"] = pred
    return rec


def fmtp(p):
    if p is None:
        return "none"
    if p[0] == "=":
        return "base(%s@%s)" % (p[1], p[2])
    return "%s@%s ext%s" % (L3.spell(p[0]).decode("latin-1"), p[1], p[2])


def ext_explains(r, rt):
    """The subject's run is the base's run with the model's right guard appended (at the base's K): AHEAD's
    `tail ++ rg` where the base run IS the tail the walk read (a tail the model's own reading stops short of)."""
    m = r.get("m") or {}
    b, s = r["obs_base"][rt], r["obs_subj"][rt]
    if not m.get("rg") or not b or not s:
        return False
    bs, ss = parse_sets(b[0]), parse_sets(s[0])
    if bs in (None, "mask") or ss in (None, "mask") or not bs:
        return False
    return ss == (bs + [frozenset(x) for x in m["rg"]])[:STORE] and kval(b[1]) == kval(s[1])


def pred_equals(p, o):
    """Does the model's prediction equal an observation (run sets and K)?"""
    run, k, _ = o[0], o[1], o[2]
    if p is not None and p[0] == "=":
        return (p[1], p[2]) == (run, k)
    if p is None:
        return run in (None, "none")
    ps = parse_sets(run)
    if ps in (None, "mask"):
        return False
    return ps == list(p[0]) and kval(k) == p[1]


def extent_ok(p, o):
    """req_byte lies in a consumed position's set (or the extent is empty)."""
    if p is None or p[0] == "=":
        return True if p is None else p[3] == o[2]
    lo, hi = p[2]
    rb = o[2]
    if lo >= hi:
        return True
    if rb in (None, "none"):
        return False
    return any(int(rb) in s for s in p[0][lo:hi])


def esc(b):
    return b.decode("latin-1").encode("unicode_escape").decode()


EXPECT = [   # §14.4 L2's census model table (rev 3.7): (pattern, {route: (run hex or None, K)})
    (b"bar(?=baz)", {r: ("62617262617a", 0) for r in ROUTES}),
    (b"xyz(?=abc)", {r: ("78797a616263", 0) for r in ROUTES}),
    (b"[a-z]?[a-z]a(?=bc)", {r: ("[61-7a]616263", 1) for r in ROUTES}),
    (b"(?<=foo)bar(?=baz)", {"default": ("62617262617a", 0), "vmpf": ("62617262617a", 0),
                             "vm": ("666f6f62617262617a", -3), "noh": ("666f6f62617262617a", -3)}),
    (b"qz\\w*x(?=yz)", {r: ("717a", 0) for r in ROUTES}),
    (b"xyz\\d*(?=abcd)", {r: ("78797a", 0) for r in ROUTES}),
    (b"foo\\d+xy(?=zwvu)", {r: ("666f6f[30-39]", 0) for r in ROUTES}),
    (b"foo\\w*(?=bar)", {r: ("666f6f", 0) for r in ROUTES}),
    (b"(?=abc)", {r: ("616263", 0) for r in ROUTES}),
    (b"a*(?=bc)", {r: ("6263", UNB) for r in ROUTES}),
    (b"[a-c]?(?=qz)", {r: ("717a", 1) for r in ROUTES}),
    (b"(?<=foo)(?=bar)", {r: ("666f6f626172", -3) for r in ROUTES}),
    (b"abc(?=d)", {r: ("61626364", 0) for r in ROUTES}),
    (b"item(*pla: done)", {r: ("6974656d20646f6e65", 0) for r in ROUTES}),
    (b"ab(?*cd)", {r: ("61626364", 0) for r in ROUTES}),
]


def check_expect(base):
    lines = []; bad = 0
    for pat, want in EXPECT:
        r = one((base, None, "expect", pat))
        if "pred" not in r:
            lines.append("  EXPECT %-24s NOT-READ %s" % (pat.decode(), r.get("abstain") or r.get("kind")))
            bad += 1; continue
        for route, (run, k) in want.items():
            p = r["pred"][route]
            got = (None if p is None else p[0], None if p is None else p[1])
            ok = p is not None and list(p[0]) == parse_sets(run) and p[1] == k
            bad += not ok
            if not ok:
                lines.append("  EXPECT %-24s %-7s DIFF want %s K %s, model %s" % (
                    pat.decode(), route, run, k, fmtp(p)))
        lines.append("  EXPECT %-24s checked over %d routes" % (pat.decode(), len(want)))
    return lines, bad


def main():
    a = sys.argv[1:]
    jobs = 12; subj = None
    if "--jobs" in a:
        k = a.index("--jobs"); jobs = int(a[k + 1]); del a[k:k + 2]
    if "--subject" in a:
        k = a.index("--subject"); subj = a[k + 1]; del a[k:k + 2]
    base, tree, bench_file, out = a
    t0 = time.time()
    os.makedirs(out, exist_ok=True)
    pop = L1.population(base, tree, bench_file)
    seen = {}
    for src, pat in pop:
        seen.setdefault(pat, []).append(src)
    work = [(base, subj, srcs[0], pat) for pat, srcs in seen.items() if LOOKAHEAD_RE.search(pat)]
    with cf.ThreadPoolExecutor(jobs) as ex:
        recs = list(ex.map(one, work))
    for r in recs:
        r["srcs"] = seen[r["pat"]]
        r["in_bench"] = any(s.startswith("bench:") for s in r["srcs"])
    nb = sum(1 for r in recs if r["in_bench"])
    read = [r for r in recs if "pred" in r]
    # predicted movers: the model's run on some route differs from the base's observation
    def pmoves(r):
        return [rt for rt in ROUTES if r["obs_base"][rt] is not None and not pred_equals(r["pred"][rt], r["obs_base"][rt])]
    for r in read:
        r["pmoved"] = pmoves(r)
    tied = [r for r in read if r["ties"]]
    movers = [r for r in read if r["pmoved"] and not r["ties"]]
    for r in recs:
        if r.get("pred_parts"):
            r["pmoved"] = ["parts"]; r["pred"] = {rt: None for rt in ROUTES}; r["ties"] = set()
            movers.append(r)
    lines = [
        "population: %d rows, %d distinct texts; with a positive lookahead (any spelling, POP-11): %d (%d bench)"
        % (len(pop), len(seen), len(recs), nb),
        "abstained: %d; alternation root: %d; dead root: %d; base refuses: %d; read: %d; information tie (not modelled): %d"
        % (sum(1 for r in recs if "abstain" in r), sum(1 for r in recs if r.get("kind") == "altroot"),
           sum(1 for r in recs if r.get("kind") == "dead"), sum(1 for r in recs if r.get("refused")), len(read), len(tied)),
        "PREDICTED MOVERS (run or K moves on some route): %d (bench %d)" % (len(movers), sum(1 for r in movers if r["in_bench"])),
    ]
    for rt in ROUTES:
        lines.append("  on %-7s %d" % (rt, sum(1 for r in movers if rt in r["pmoved"])))
    for r in sorted(movers, key=lambda r: r["srcs"][0]):
        p = r["pred"]["default"]; pv = r["pred"]["vm"]
        lines.append("  MOVER [%s] %s routes=%s base=%s pred(fwd)=%s pred(nofwd)=%s" % (
            r["srcs"][0][-48:], esc(r["pat"]), ",".join(r["pmoved"]), r["obs_base"]["default"][:2],
            fmtp(p), fmtp(pv)) + (" parts=%s" % [esc(a) for a in r["pred_parts"]] if r.get("pred_parts") else ""))
    for r in sorted(tied, key=lambda r: r["srcs"][0]):
        lines.append("  TIE [%s] %s routes=%s" % (r["srcs"][0][-48:], esc(r["pat"]), ",".join(sorted(r["ties"]))))
    ab = {}
    for r in recs:
        if "abstain" in r:
            ab[r["abstain"]] = ab.get(r["abstain"], 0) + 1
    lines.append("abstentions by reason: " + ", ".join("%s %d" % kv for kv in sorted(ab.items())))
    # base disagreement: where the model predicts NO move but the base differs, or read rows the model
    # reproduces on the base (a self-check of the model on today's routes is the 'unmoved' agreement)
    el, bad = check_expect(base)
    lines.append("§14.4 L2 census table rows (%d patterns, %d disagreements):" % (len(EXPECT), bad))
    lines += el
    sdis = 0
    if subj:
        def omoves(r):
            return [rt for rt in list(ROUTES) + list(OBS_EXTRA) if r["obs_base"][rt] != r["obs_subj"][rt]
                    and (r["obs_base"][rt] or (None,))[:2] != (r["obs_subj"][rt] or (None,))[:2]]
        obsm = [r for r in recs if omoves(r)]
        pm = {r["pat"] for r in movers}
        om = {r["pat"] for r in obsm}
        lines.append("OBSERVED MOVERS (subject vs base, run or K, any route): %d" % len(om))
        unpred = [r for r in obsm if r["pat"] not in pm]
        unobs = [r for r in movers if r["pat"] not in om]
        lines.append("  observed but not predicted: %d" % len(unpred))
        nexp = 0
        for r in unpred:
            why = r.get("abstain") or r.get("kind") or ("tie" if r.get("ties") else "read")
            dead = why == "dead" and all((r["obs_base"][rt] or (0,) * 4)[3] == "dead" == (r["obs_subj"][rt] or (0,) * 4)[3]
                                         for rt in omoves(r))
            tag = "EXPLAINED-DEAD" if dead else "UNPREDICTED"
            lines.append("    %s [%s] %s model=%s routes=%s base=%s subj=%s" % (
                tag, r["srcs"][0][-48:], esc(r["pat"]), why, ",".join(omoves(r)), r["obs_base"]["default"],
                r["obs_subj"]["default"]))
            if dead:
                nexp += 1   # facts_listing §4.1.3¶4a: a dead run lists `dead`; its value is free to move
            else:
                sdis += 1
        lines.append("  of which explained by the `dead` clause (the why stays `dead` on every moved route): %d" % nexp)
        lines.append("  predicted but not observed: %d" % len(unobs))
        for r in unobs:
            sdis += 1
            lines.append("    UNOBSERVED [%s] %s" % (r["srcs"][0][-48:], esc(r["pat"])))
        # every read, untied row: the model equals the subject on run, K and the extent's req_byte
        rowdis = 0
        for r in read:
            if r["ties"]:
                continue
            for rt in ROUTES:
                o = r["obs_subj"][rt]
                if o is None:
                    continue
                if not pred_equals(r["pred"][rt], o) or not extent_ok(r["pred"][rt], o):
                    if ext_explains(r, rt):
                        lines.append("    ROW-EXT [%s] %s %s model=%s subj=%s (base run ++ rg at the base K)" % (
                            r["srcs"][0][-48:], esc(r["pat"]), rt, fmtp(r["pred"][rt]), o))
                        continue
                    rowdis += 1
                    p = r["pred"][rt]
                    lines.append("    ROW-DIFF [%s] %s %s model=%s subj=%s" % (
                        r["srcs"][0][-48:], esc(r["pat"]), rt,
                        fmtp(p), o))
        lines.append("  read rows where the model and the subject differ (run/K/extent): %d" % rowdis)
        sdis += rowdis
        lines.append("  REPORTED columns of the observed movers (MODEL-3; not compared):")
        for r in sorted(obsm, key=lambda r: r["srcs"][0]):
            ch = ["%s %s->%s" % (k, r["base_stamps"].get(k), r["subj_stamps"].get(k))
                  for k in r["base_stamps"] if r["base_stamps"].get(k) != r["subj_stamps"].get(k)]
            lines.append("    %s: %s" % (esc(r["pat"]), "; ".join(ch) or "-"))
        with open(os.path.join(out, "observed_movers.tsv"), "w") as h:
            h.write("# src\tpattern (unicode_escape)\tmoved routes (census_l2.py: subject vs base, run or K)\n")
            for r in sorted(obsm, key=lambda r: r["srcs"][0]):
                h.write("%s\t%s\t%s\n" % (r["srcs"][0], esc(r["pat"]), ",".join(omoves(r))))
        lines.append("TWO-SIDED: %d disagreements (unpredicted read movers + unobserved + row diffs)" % sdis)
    verdict = "STOP (0 predicted movers)" if not movers else "PROCEED (%d predicted movers)" % len(movers)
    lines.append("CENSUS-VERDICT: " + verdict)
    lines.append("== census COMPLETE: %d predicted movers, %d expectation disagreements, %d two-sided disagreements, %.0f s"
                 % (len(movers), bad, sdis, time.time() - t0))
    with open(os.path.join(out, "summary.txt" if not subj else "twosided.txt"), "w") as h:
        h.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return (1 if bad or sdis else 0) | (2 if not movers else 0)


if __name__ == "__main__":
    sys.exit(main())
