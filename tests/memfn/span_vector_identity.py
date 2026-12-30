#!/usr/bin/env python3
"""tests/memfn/span_vector_identity.py -- THE WRAP IDENTITY GATE, per form: the
vector span's (R-47 unit U2, docs/design/memfn/block_span.md rev 4.2 §10.2
G-4; `--form span-vector`, the default) and the walk macro's (R-64 unit
U2', docs/design/memfn/walk_vector.md rev 4.1 §6; `--form walk-vector`, deny
`--memfn=no-walk-vector`, no level layer and no seed cell at U2'). What
follows is said of V; for the walk form read its deny, its use
`<UP>_MF<h>_WV(<H>s, <H>n, <H>c) ` and its one define line. The declared shapes of
arm (3) are tests/memfn/wrap_shape_check.py's, which also runs that arm at
make tier (same binary, no reference). `--also-deny W,..` denies later
wrapping forms on the SUBJECT's arms, so V's gate can run against a parent
built before the walk macro (`--also-deny walk-vector`).

WHAT IT CHECKS. The deny `--memfn=no-span-vector` restores the bytes of the
build before the vector span, at every layer: each artifact the U2 binary
emits under the deny equals the artifact a REFERENCE binary (the lane's
merge base, built once, never "main", which moves) emits with no deny, after
the DECLARED mask below and nothing else. A second arm reads the default
(undenied) artifact against the same reference and reports its movers, and
holds three things of them (r75 CHECKS-1..3):
  (1) FLOOR: each cell's mover count is at least its declared floor
      (FLOORS: the V sites of the committed tests/memfn/span_seed.rxt, 28
      byte / 20 utf8 at width 32 and 31 at width 4095; c-vm has none), so a
      dead V row cannot pass by moving nothing. A cell with population 0 fails.
  (2) EVERY mover holds a vector span call, every artifact holding one moves.
  (3) AT a mover the default-vs-deny diff (same binary, same flags) is
      limited to the declared shape: one pure-insertion hunk per site (the
      `<p>_mf<h>_vs<j>__body` and selector definitions) and one single-line
      walk hunk per site whose only change is the stretch replaced by exactly
      one `<p>_mf<h>_vs<j>(S, C)`; one call per site, one definition pair per
      call. An extra byte, a doubled or a moved call at a V site fails.
      AT A LEVEL LAYER (LEVEL_LAYERS: -fmemfn-simd=x86-64-v3, U3,
      block_span.md §4.1, §5; -fmemfn-simd=armv8-a, N2, neon_v.md §3.3)
      the site's insertion also holds its level block (`__<s>_b`, `__<s>`,
      each function's lines in the FAMILY's BLOCK SHAPE below, spelled from
      those designs), its selector calls `__<s>`, the family's header line
      may be inserted once, and the `MEMFN_FORMS` and `SIMD_GUARDED_BYTES`
      stamp lines change: one `span-vector@<s>` token per site more, nothing
      else in the token list. `<s>` and the level's vw are READ from the
      levels dumper (tests/memfn/simd_levels.c, --levels): the widest level
      the layer's target admits (target_text.admitted); the block width the
      `__<s>` loop and flush use must be the level's vw rule, B = vw if
      K >= vw else 16 (neon_v.md §3.4), never a literal.

THE MASK, DECLARED BEFORE DATA (§10.2, drilled on real artifacts and a real
bump, §16 item 11): nine anchored spellings of the abi number, selected BY
NAME, each replacing a number group ONLY when it equals that side's own abi
number (read from the side's probe artifact, M1 and M2 agreeing); a group
holding any other number is left in place and shows as a difference. The
per-row hit counts are printed for each side. Out of the mask on purpose:
the support unit's `pcrec_subst_support_id` hash (no population here reaches
the support unit).

POPULATION. Every distinct pattern of every `.rxt` under tests/ (the
emit_sweep corpus enumeration, span_seed.rxt always included, even at
--every K, so the floors hold at any sampling), at the default engine and at
--engine=vm, byte and utf8, at -fno-memfn-simd, at -fmemfn-simd=x86-64
(the w16-only target), at -fmemfn-simd=x86-64-v3 and at
-fmemfn-simd=armv8-a; plus span_seed.rxt's own patterns (pcrec
--list-source) at --window-search-width=4095, byte, every layer. The
artifact TEXT is host-independent, so every layer runs on every host. Both sides compile with `-o -` (the -o basename trap:
emit_sweep.compile_stream_c).

The control (the reference binary) shares no source with the subject: it is
a separate build of an earlier commit. A reference that already carries the
vector span (N2's: the lane base has U3's w32 block) runs under --ref-deny,
the same deny on the reference side: U2's gate proved that deny restores the
pre-V bytes at that commit, so the reference is still "the build before the
vector span", from a separate build. This gate is a DELIVERY step (like
U2b's census), not a make target: its reference is a build of the lane's
merge base, which cannot exist after the merge; what repeats at make tier is
tests/axes/memfn_arm.py's span-vector DIFFER rows (design §10.1, §14 U1).

Usage: span_vector_identity.py --ref-bin REF --ref-abi N --bin BIN --abi N --levels DUMPER
       [--root TREE] [--ref-deny] [--jobs N] [--every K] [--cells LIST] [--layers LIST]
Exit 0 iff every cell's deny arm shows 0 differences, its movers hold the
floor and the shape above, on a non-empty population.
"""
import argparse
import collections
import concurrent.futures as cf
import os
import re
import subprocess
import sys
import tempfile
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../lib")); import pcrec_tmproot  # roots tempfile + TMPDIR under scripts/tmpdir.sh, never /tmp

# The mask: (name, anchored regex). Rows are SELECTED BY NAME (MASK_ROWS) and
# applied first-match in this order; the number group(s) of a row are replaced
# by `N` only where the group equals the side's own abi number.
MASK = [
    ("M1", r"^/\* Generated by pcrec \S+ \(abi (\d+)\)\. "),
    ("M2", r"^    \.abi = (\d+),$"),
    ("M3", r"^#if defined\(PCREC_RX_ABI_H\) && \(PCREC_RX_ABI_H \+ 0\) != (\d+)$"),
    ("M4", r"^#error \"pcrec: this artifact \(abi (\d+)\) shares a translation unit "),
    ("M5", r"^#define PCREC_RX_ABI_H (\d+)$"),
    ("M6", r"^#if !defined\(PCREC_RX_ABI_H\) \|\| \(PCREC_RX_ABI_H \+ 0\) != (\d+)$"),
    ("M7", r"^#error \"pcrec: this subst code \(abi (\d+)\) needs the rx shared block of abi (\d+); "),
    ("M8", r"^#define PCREC_SUBST_H (\d+)$"),
]
MASK_RE = [(n, re.compile(r)) for n, r in MASK]
# M9 as declared is `^#define (pcrec_subst_\w+) \1_v(N)$`: a back-reference.
M9 = ("M9", re.compile(r"^#define (pcrec_subst_\w+) (\w+)_v(\d+)$"))
MASK_NAMES = [n for n, _ in MASK] + [M9[0]]

# THE DECLARED SHAPES (the default-vs-deny diff at a mover, arm (3)) are
# tests/memfn/wrap_shape_check.py's, per form: V's BLOCK family shapes, its
# Level, and the walk macro's (walk_vector.md §6 U2': one checker, a
# declared shape per form; its make-tier arm runs from run_simd_floor.sh).
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wrap_shape_check import BLOCK, Level, FORMS, shape_diff, calls_in  # noqa: E402

LAYERS = {"off": [], "x8664": ["-fmemfn-simd=x86-64"], "v3": ["-fmemfn-simd=x86-64-v3"],
          "a64": ["-fmemfn-simd=armv8-a"]}
# the layers whose V sites carry a level block (U3's w32, N2's arm64 level), by
# the target the layer names; the stamp, vw and family are the dumper's
LEVEL_LAYERS = {"v3": "x86-64-v3", "a64": "armv8-a"}
ENCS = {"byte": [], "utf8": ["-e", "utf8"]}
STREAMS = {"c-default": None, "c-vm": "vm"}
# THE FORM under test (--form; FORMS in wrap_shape_check.py): its deny word,
# and the other forms' deny words the SUBJECT takes on both arms (--also-deny:
# a reference that predates a later wrapping form, e.g. the vector span's
# gate run against a parent built before the walk macro, compares the
# subject with that later form denied too).
FORM = {"name": "span-vector", "also": []}


def deny_flags(with_form):
    """The subject's --memfn= words: the form's deny (`with_form`), then --also-deny's."""
    words = ([FORMS[FORM["name"]][0]] if with_form else []) + FORM["also"]
    return ["--memfn=" + ",".join("no-" + w for w in words)] if words else []

# THE FLOORS: the default arm's mover count per cell is at least this. They are
# the V sites of the committed tests/memfn/span_seed.rxt (41 patterns: 28 byte /
# 20 utf8 are eligible at the default width 32, 31 at --window-search-width=4095),
# measured on U2 at every layer (r75 checks lens: 28/20 and 31, off and v3;
# x86-64 31). c-vm emits no V call. A tighter number is a re-pin with its reason.
# The walk macro's floors (walk-vector, R-64 U2') are its E-find WALK sites
# over the corpus, MEASURED by lane r64u2p (below); c-vm renders no window
# search.
FLOORS_BY_FORM = {
    "span-vector": {("c-default", "byte"): 28, ("c-default", "utf8"): 20,
                    ("c-vm", "byte"): 0, ("c-vm", "utf8"): 0, ("seed4095", "byte"): 31},
    # R-64 U2' (lane r64u2p): the walk macro's movers against the base
    # 1c85db268, every corpus walk site of B-walk and B-walk-table, MEASURED
    # (the same counts as memfn_arm.py's DIFFER cells and emit_sweep's arm;
    # U2's 407 / 120 were its own tree's corpus); c-vm none
    "walk-vector": {("c-default", "byte"): 411, ("c-default", "utf8"): 122,
                    ("c-vm", "byte"): 0, ("c-vm", "utf8"): 0},
}
FLOORS = FLOORS_BY_FORM["span-vector"]
SEED_PATTERNS = 41


def mask_line(line, abi, hits):
    """`line` with each declared spelling's number group(s) equal to the side's
    own `abi` replaced by `N`; `hits` counts the rows that replaced."""
    m = M9[1].match(line)
    if m and m.group(2) == m.group(1) and m.group(3) == abi:
        hits[M9[0]] += 1
        return line[:m.start(3)] + "N" + line[m.end(3):]
    for name, r in MASK_RE:
        m = r.match(line)
        if m:
            if any(m.group(g) != abi for g in range(1, (m.lastindex or 0) + 1)):
                return line          # another number: it stays and shows
            out, last = [], 0
            for g in range(1, (m.lastindex or 0) + 1):
                out.append(line[last:m.start(g)])
                out.append("N")
                last = m.end(g)
            hits[name] += 1
            return "".join(out) + line[last:]
    return line


def masked(text, abi, hits):
    return "\n".join(mask_line(l, abi, hits)
                     for l in text.decode("utf-8", "surrogateescape").split("\n"))


def side_abi(es, binp, timeout, stated):
    """The side's abi number: the one the operator STATES (--ref-abi / --abi,
    an independent source), which its probe artifact's M1 and M2 spellings
    must both equal (a binary spelling another number, as a plant does, is
    refused here instead of being masked)."""
    ok, txt, _ = es.compile_stream_c(binp, "a", timeout)
    if not ok:
        sys.exit(f"span_vector_identity: {binp} cannot compile the probe pattern")
    t = txt.decode("utf-8", "surrogateescape")
    m1 = re.search(r"^/\* Generated by pcrec \S+ \(abi (\d+)\)\. ", t, re.M)
    m2 = re.search(r"^    \.abi = (\d+),$", t, re.M)
    if not (m1 and m2 and m1.group(1) == stated and m2.group(1) == stated):
        sys.exit(f"span_vector_identity: {binp}: the probe's abi spellings "
                 f"(M1 {m1 and m1.group(1)}, M2 {m2 and m2.group(1)}) are not the stated abi {stated}")
    return stated


def one(es, ref, binp, abis, pat, stream, flags, timeout, level=None, ref_deny=False):
    """(pattern, ref_ok, deny_same, default_moves, vcalls, shape problems,
    ref mask hits, subject mask hits) for one cell."""
    eng = STREAMS[stream]
    rh, sh = collections.Counter(), collections.Counter()
    rdeny = ["--memfn=no-" + FORMS[FORM["name"]][0]] if ref_deny else []
    rok, rtxt, _ = es.compile_stream_c(ref, pat, timeout, engine=eng, extra=flags + rdeny)
    dok, dtxt, _ = es.compile_stream_c(binp, pat, timeout, engine=eng, extra=flags + deny_flags(True))
    wok, wtxt, _ = es.compile_stream_c(binp, pat, timeout, engine=eng, extra=flags + deny_flags(False))
    if not rok:
        # a pattern the reference refuses must be refused by both U2 arms too
        return pat, False, (not dok and not wok), False, 0, [], rh, sh
    mref = masked(rtxt, abis[0], rh)
    deny_same = dok and masked(dtxt, abis[1], sh) == mref
    moves = (not wok) or masked(wtxt, abis[1], sh) != mref
    vcalls = calls_in(FORM["name"], wtxt) if wok else -1
    probs = []
    if moves and wok and dok:
        probs, _, _ = shape_diff(FORM["name"], dtxt, wtxt, level)
    return pat, True, deny_same, moves, vcalls, probs, rh, sh


def run_cell(es, args, abis, name, pats, stream, flags, floor, level=None):
    deny_bad, mover_bad, movers, refused, n = [], [], 0, 0, 0
    rh, sh = collections.Counter(), collections.Counter()
    with cf.ThreadPoolExecutor(args.jobs) as ex:
        futs = [ex.submit(one, es, args.ref_bin, args.bin, abis, p, stream, flags, args.timeout, level,
                          args.ref_deny)
                for p in pats]
        for f in futs:
            pat, rok, same, moves, vc, probs, r1, s1 = f.result()
            rh.update(r1)
            sh.update(s1)
            n += 1
            if not rok:
                refused += 1
                if not same:
                    deny_bad.append((pat, "the reference refuses, a U2 arm compiles"))
                continue
            if not same:
                deny_bad.append((pat, "deny differs after the mask"))
            if moves:
                movers += 1
            if moves != (vc > 0):
                mover_bad.append((pat, f"moves={moves} vcalls={vc}"))
            for pr in probs:
                mover_bad.append((pat, f"{FORM['name']} site diff shape: {pr}"))
    fl_bad = []
    if n - refused == 0:
        fl_bad.append(("-", "population 0: the cell compiled nothing"))
    if movers < floor:
        fl_bad.append(("-", f"default movers {movers} below the floor {floor}"))
    fmt = lambda h: " ".join(f"{k}={h[k]}" for k in MASK_NAMES)
    print(f"cell {name} stream={stream} flags={' '.join(flags) or '-'}: population={n} "
          f"refused={refused} deny_differs={len(deny_bad)} default_movers={movers} "
          f"floor={floor} mover_not_vsite={len(mover_bad)} floor_fail={len(fl_bad)}")
    print(f"  mask hits ref(abi {abis[0]}): {fmt(rh)}")
    print(f"  mask hits subject(abi {abis[1]}): {fmt(sh)}")
    for p, why in (deny_bad + mover_bad + fl_bad)[:8]:
        print(f"  {why}: {p!r}")
    return n - refused, len(deny_bad), len(mover_bad) + len(fl_bad), movers


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--ref-bin", required=True)
    ap.add_argument("--bin", required=True)
    ap.add_argument("--ref-abi", required=True, help="the reference build's abi number")
    ap.add_argument("--abi", required=True, help="the subject build's abi number")
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.dirname(
        os.path.abspath(__file__)))))
    ap.add_argument("--jobs", type=int, default=8)
    ap.add_argument("--every", type=int, default=1)
    ap.add_argument("--timeout", type=int, default=60)
    ap.add_argument("--cells", default="corpus,seed4095")
    ap.add_argument("--layers", default=",".join(LAYERS), help="a subset of " + ",".join(LAYERS))
    ap.add_argument("--levels", required=True, help="the simd_levels dumper (tests/memfn/simd_levels.c)")
    ap.add_argument("--ref-deny", action="store_true",
                    help="run the reference under the deny too (a reference that already carries the form)")
    ap.add_argument("--form", default="span-vector", choices=sorted(FORMS),
                    help="the wrapping form whose deny is checked (span-vector, walk-vector)")
    ap.add_argument("--also-deny", default="",
                    help="comma list of other forms' deny words the SUBJECT takes on both arms")
    args = ap.parse_args()
    FORM["name"] = args.form
    FORM["also"] = [w for w in args.also_deny.split(",") if w]
    global FLOORS
    FLOORS = FLOORS_BY_FORM[args.form]
    if args.form != "span-vector":
        # the walk macro renders no level at U2' (walk_vector.md §9.2) and
        # has no seed cell: the corpus at every layer is its population
        LEVEL_LAYERS.clear()
        args.cells = ",".join(c for c in args.cells.split(",") if c != "seed4095")
    sys.path.insert(0, os.path.join(args.root, "scripts"))
    sys.path.insert(0, os.path.join(args.root, "tests/memfn"))
    import emit_sweep as es
    import target_text

    layers = args.layers.split(",")
    if not layers or any(ly not in LAYERS for ly in layers):
        sys.exit(f"span_vector_identity: --layers {args.layers}: not a subset of {','.join(LAYERS)}")
    lv_rows, tg_rows = target_text.read_table(args.levels)
    levels = {}
    for ly, tname in LEVEL_LAYERS.items():
        tg = [t for t in tg_rows if t["name"] == tname]
        adm = target_text.admitted(tg[0], lv_rows) if len(tg) == 1 else []
        if not adm:
            sys.exit(f"span_vector_identity: the dumper lists no level target {tname} admits")
        top = max(adm, key=lambda l: int(l["vw"]))
        if top["family"] not in BLOCK:
            sys.exit(f"span_vector_identity: level {top['token']}: family {top['family']} has no BLOCK shape")
        levels[ly] = Level(top["family"], top["stamp"], top["vw"])
        print(f"level layer {ly} ({tname}): {top['token']} family {top['family']} stamp {top['stamp']} vw {top['vw']}")

    cells = args.cells.split(",")
    total = bad = 0
    abis = (side_abi(es, args.ref_bin, args.timeout, args.ref_abi),
            side_abi(es, args.bin, args.timeout, args.abi))
    print(f"abi: reference {abis[0]}, subject {abis[1]}")
    seed = os.path.join(args.root, "tests/memfn/span_seed.rxt")
    seed_pats = sorted(set(p for _, p in es.list_source_patterns(args.bin, seed, 60)))
    if len(seed_pats) < SEED_PATTERNS:
        print(f"span_vector_identity: FAIL: {len(seed_pats)} span_seed.rxt patterns, "
              f"fewer than the committed {SEED_PATTERNS}")
        return 1
    if "corpus" in cells:
        pats = es.distinct_patterns(es.enumerate_corpus(args.bin, args.root, 60), args.every)
        pats = sorted(set(pats) | set(seed_pats))      # the floors hold at any --every
        print(f"corpus: {len(pats)} distinct patterns (every {args.every}, + span_seed.rxt)")
        for ly in layers:
            lf = LAYERS[ly]
            for en, ef in ENCS.items():
                for st in STREAMS:
                    fl = FLOORS[(st, en)]
                    if fl is None:
                        sys.exit(f"span_vector_identity: form {args.form} has no floor for {st}/{en}")
                    # span-vector's floors are unscaled: span_seed.rxt is
                    # always unioned in, so they hold at any --every. The
                    # walk form's population is the corpus sample alone, so
                    # under --every K > 1 it has NO floor, wrap_shape_check.py's
                    # and memfn_arm.py's rule (a scaled floor red a clean tree
                    # at K = 100, r415 F5)
                    if args.form == "walk-vector" and args.every > 1:
                        fl = 0
                    ok, d, m, _ = run_cell(es, args, abis, f"{ly}_{en}", pats, st, ef + lf,
                                           fl, levels.get(ly))
                    total += ok
                    bad += d + m
    if "seed4095" in cells:
        print(f"seed4095: {len(seed_pats)} distinct span_seed.rxt patterns")
        for ly in layers:
            lf = LAYERS[ly]
            ok, d, m, _ = run_cell(es, args, abis, f"seed4095_{ly}", seed_pats, "c-default",
                                   ["--window-search-width=4095"] + lf,
                                   FLOORS[("seed4095", "byte")], levels.get(ly))
            total += ok
            bad += d + m
    print(f"span_vector_identity: compiled={total} failures={bad}")
    if total == 0:
        print("span_vector_identity: FAIL: empty population")
        return 1
    print("span_vector_identity: " + ("PASS" if bad == 0 else "FAIL"))
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
