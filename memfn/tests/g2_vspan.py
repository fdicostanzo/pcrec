#!/usr/bin/env python3
# SPDX-License-Identifier: 0BSD
# Provenance: original pcrec-memory-functions text (G2-V, R-47 U4, lane bsu4g).
"""memfn/tests/g2_vspan.py — G2-V, the vector span's own checks (docs/design/memfn/block_span.md
rev 4.2 §10.2, the "G2-V unit" and "G2-V whole" rows). run_g2_win.sh's section V; runnable alone.

  g2_vspan.py unit  --root ROOT --lib LIB --work DIR [--seed N]
  g2_vspan.py whole --root ROOT --lib LIB --work DIR [--seed N]

UNIT. Every V rendering over a GENERATED space, at TARGET (default: the host family's V_TARGET,
x86-64-v3 on amd64, armv8-a on arm64; --target names another of the HOST's family, which the drivers
must run): the LEVEL is the widest level the
dumper (tests/memfn/simd_levels.c, built here against LIB, read by target_text.read_table) says
TARGET admits, and its stamp `<s>`, register width vw and family come from that row: sets of 1..8 byte ranges in both polarities, sets of bytes
>= 0x80, the empty set, 255-member sets, single-byte-removed sets; k at every rung edge (16, 17,
31, 32, 33, 63, 64, 65, 999, 1000) and random interior k; two byte-rate regimes per set (`dense`,
whose stop set is common, so the site routes D-hors: T-vwin; `rare`, R7w's walk: T-vscan).
The generator (g2/g2_vspan_gen.c, the one kit caller) renders each case twice: at TARGET,
the text under test, and at the portable target under the lever span-head=0, THE k SOURCE
(§10.1: `J = LO; for (; J < END;`, k = END - LO). This runner reads LO, K and the row's kind
off those texts, holds the kit's own numbers in its `__<s>` text (`p = S + C + LO`, the loop's K,
B; the `_b` calls may carry trailing arguments, arm64's `_b(p + i, t, b)`) to them, with B the
LEVEL's rule `vw if K >= vw else 16` (neon_v.md §3.4: x86's w32 reads 32 at K >= 32, arm64's q16
reads 16 at every K) (printing both; a disagreement is a failure), and drives g2/g2_vspan_drv.c: every
window FLUSH AGAINST A PROT_NONE PAGE at its low end, and again at its high end. THE CONTROL:
python `all(re.fullmatch(cls, bytes([b])) for b in window)`, with `cls` the class this file
WRITES (a regex string), never the kit's set and never a table the kit computed. The bytes the
kit is handed are derived from the same written spec by plain set arithmetic, and held equal to
re's reading of `cls` before anything runs (a disagreement is the test's own fault, a failure).

WHOLE. Patterns `cls{k+1}` and mixed patterns (a literal run beside a stretch, two stretches, a
stretch beside a non-core position) compiled by build/pcrec at -fno-memfn-simd and
-fmemfn-simd=TARGET, at --window-search-width 32 and 4095; each artifact's find-all (restart
at the match end) over subjects in the cards' six regimes and the forced near-miss staircases
(a failing index at each position of each stretch, at the first window and after a match),
every subject FLUSH AGAINST A PROT_NONE PAGE at its start, and again at its end. THE CONTROL:
python `re.finditer` over the same pattern string. Its V sites are counted by §10.1's k source
(the traced harness's `MFTRACE FDROUTE` row and frame, k and C-own off the head-0 lever
compile's loop text, the predicate D-hors 16..1000 / R7w 24..64 on E-find, first eligible
stretch), read and applied by tests/memfn/span_ksource.py, the ONE reader span_pins.py shares
(r78 PINS-7); the kit's own answer (the walk's selector calls) is printed beside it; a
disagreement is a failure. The unit's LO and K come from the same reader and are held to the
case's own k and row (LO 0 on T-vwin, 1 on T-vscan; r78 G2V-2).

WHAT WAS DRIVEN (r78 G2V-1), not only what was generated: each driver first reads one byte
below its data and one past it under a sigsetjmp and prints GUARD-LOW-LIVE / GUARD-HIGH-LIVE
only when each read faults in its own guard page (both lines required); it counts, BY ADDRESS,
the calls flush against the low guard and against the high guard (each must equal the windows
/ half the runs described); the whole's runs are floored per layer (SIMD-on and SIMD-off) and
for SIMD-on artifacts with a V site, the unit's staircase windows have their own floor.

Floors are LITERALS below (K35), measured on the Linux dev box, seed 20261122, less ~10%. The
(row, B) floors are keyed per level FAMILY (the B values a family's rule can produce: amd64 b16 and
b32, arm64 b16 only; arm64's measured on the Mac by unit N3); a family with no measured floors FAILS
its floor check, loudly, never passes it. The family-free floors (windows, kinds, subjects, runs) are
the dev box's and hold at arm64 too (the Mac read each above its literal, N3).
Prints `checks passed: N` / `checks failed: M`; exit 0 iff M == 0.
"""
import argparse
import os
import random
import re
import subprocess
import sys

ks = None    # tests/memfn/span_ksource.py, §10.1's ONE k-source reader (r78 PINS-7), from --root


def load_ksource(root):
    global ks
    sys.path.insert(0, os.path.join(root, "tests", "memfn"))
    import span_ksource
    ks = span_ksource


def coprime_stride(n, want=7):
    """The fill's stride: the smallest >= want coprime to n, so `every member, cycled` visits
    every member (r78 G2V-5: 7 divides `\\w`'s 63)."""
    import math
    st = want
    while math.gcd(st, n) != 1:
        st += 1
    return st


def guards(where, out):
    """Both guard pages witnessed themselves (the driver's start-up probe reads)."""
    for g in ("LOW", "HIGH"):
        if re.search(r"^GUARD-%s-LIVE$" % g, out, re.M):
            ok()
        else:
            bad("%s: the %s guard page did not witness itself (no GUARD-%s-LIVE: its probe read "
                "did not fault in it)" % (where, g.lower(), g))

# ---- THE FLOORS (K35): hand-written literals, measured 2026-11-22 (lane bsu4g, seed 20261122,
# the dev box), each the measure less ~10%. Raise when the space grows; never lower one to pass.
UNIT_FLOORS = {            # per family: V renderings per (row, B): the cases whose TARGET text is tested
    "amd64": {("vwin", 16): 172, ("vwin", 32): 518, ("vscan", 16): 124, ("vscan", 32): 279},  # (192 576 138 310)
    # arm64: b16 keys only (B is 16 at every K); measured by unit N3 on the Mac (M1 Max, gcc-16, seed
    # 20261122, 2026-12-12, at armv8-a), each the measure less ~10%
    "arm64": {("vwin", 16): 691, ("vscan", 16): 403},  # (768 448)
}
UNIT_EDGE_KS = [16, 17, 31, 32, 33, 63, 64, 65, 999, 1000]   # each must be reached at vwin
UNIT_VSCAN_KS = [24, 31, 32, 33, 63, 64]                     # each must be reached at vscan
UNIT_FLOOR_WINDOWS = 1060000   # windows driven, each at both placements (1177900)
UNIT_FLOOR_FALSE = 549000      # windows whose answer is 0: a non-member somewhere (610819)
UNIT_FLOOR_KINDS = {"ranges": 273, "neg": 273, "high": 85, "named": 68, "full255": 102,
                    "removed": 290}   # V cases per set kind (304 304 95 76 114 323)
UNIT_EMPTY_CASES = 19      # empty-set cases generated (22): the kit refuses each (no window can match), counted
WHOLE_FLOORS = {            # per family: V sites per (row, B), one per (pattern, width), by the k source
    "amd64": {("vwin", 16): 31, ("vwin", 32): 18, ("vscan", 16): 17, ("vscan", 32): 11},   # (35 20 19 13)
    "arm64": {("vwin", 16): 49, ("vscan", 16): 28},   # (55 32) unit N3, the Mac, as UNIT_FLOORS' arm64
}
WHOLE_FLOOR_SUBJECTS = 10150   # (11280)
WHOLE_FLOOR_STAIR = 9400       # staircase subjects, a failing index per stretch position (10440)
WHOLE_FLOOR_MATCHES = 5990     # matches python found over the V-site patterns' subjects (6659)
WHOLE_FLOOR_MIXED = 7          # mixed patterns x widths with a V site (8)
# ---- what was DRIVEN, not only generated (r78 G2V-1, lane bsu4fix, same seed and box) ----
UNIT_FLOOR_STAIR = 44000    # staircase windows (a non-member at a stretch position) (48876)
WHOLE_FLOOR_RUNS = {"off": 40600, "on": 40600}   # find-all runs per layer, both placements (45120 each)
WHOLE_FLOOR_VON = 20400     # SIMD-on runs of an artifact whose (pattern, width) has a V site (22664)
# Every placement is counted by ADDRESS in the drivers (`flush low N high M`) and must equal the
# runs / windows described; each driver's guards witness themselves (GUARD-*-LIVE) at start-up.

TARGET = None                 # --target, else V_TARGET of the HOST FAMILY (neon_v.md §8.1; N3)
# The target G2-V tests per host family (neon_v.md §8.1): a per-family FACT of this file, the family
# itself the kit's one host probe (target_text.host_family, r224 SLOT-4). A family with no entry fails.
V_TARGET = {"amd64": "x86-64-v3", "arm64": "armv8-a"}
# The vector register width per level FAMILY, a LITERAL (r224 CHECK-4; neon_v.md §9 registers arm64's
# 16 as the Q register's width): the B rule reads the dumper's vw only after it equals this, so a
# levels.def vw plant (16 -> 32) that would leave bytes of each block untested FAILS here.
VW = {"amd64": 32, "arm64": 16}
LEVEL = {}                    # TARGET's widest admitted level, from the dumper (load_level)
PASS = [0]
FAIL = [0]


def ok():
    PASS[0] += 1


def bad(msg):
    FAIL[0] += 1
    if FAIL[0] <= 60:
        print("FAIL: " + msg)


def floor(label, got, want):
    if got >= want:
        ok()
    else:
        bad("floor %s: %d < %d" % (label, got, want))


def run(argv, timeout=900, **kw):
    return subprocess.run(argv, capture_output=True, timeout=timeout, **kw)


def cc():
    return os.environ.get("CC", "gcc")


def load_level(a):
    """TARGET's level from the kit's own listing: the dumper built against LIB, its rows read by
    tests/memfn/target_text.py; the widest level TARGET admits. Its stamp, vw and family are the
    only per-level facts this file uses (never a `w32` literal)."""
    import target_text           # tests/memfn, on the path by load_ksource
    dmp = os.path.join(a.work, "simd_levels")
    os.makedirs(a.work, exist_ok=True)
    r = run([cc(), "-O2", "-I" + os.path.join(a.root, "memfn", "include"), "-o", dmp,
             os.path.join(a.root, "tests", "memfn", "simd_levels.c"), a.lib], timeout=600)
    if r.returncode:
        sys.exit("g2_vspan: the levels dumper does not build: " + r.stderr.decode()[:400])
    global TARGET
    host = target_text.host_family(dmp)
    if TARGET is None:
        if host not in V_TARGET:
            sys.exit("g2_vspan: host family %s has no V_TARGET entry (neon_v.md §8.1)" % host)
        TARGET = V_TARGET[host]
    levels, targets = target_text.read_table(dmp)
    t = [x for x in targets if x["name"] == TARGET]
    adm = target_text.admitted(t[0], levels) if len(t) == 1 else []
    if not adm:
        sys.exit("g2_vspan: the dumper lists no level target %s admits" % TARGET)
    top = max(adm, key=lambda l: int(l["vw"]))
    LEVEL.update(stamp=top["stamp"], vw=int(top["vw"]), family=top["family"], token=top["token"])
    if VW.get(top["family"]) != LEVEL["vw"]:     # CHECK-4: never trust the dumper's vw alone
        bad("level %s (family %s): the dumper's vw %d is not this file's literal %s (VW)"
            % (top["token"], top["family"], LEVEL["vw"], VW.get(top["family"])))
    else:
        ok()
    print("G2V level %s at %s: family %s stamp %s vw %d" % (top["token"], TARGET, top["family"], top["stamp"],
                                                          LEVEL["vw"]))


def block_b(k):
    """B at a stretch of k bytes: the LEVEL's rule (neon_v.md §3.4), vw from the dumper."""
    return LEVEL["vw"] if k >= LEVEL["vw"] else 16


def family_floors(table, what):
    """The (row, B) floors of the LEVEL's family; their keys must be the rows x the B values the
    family's rule can produce. A family with no measured row fails (once), never passes."""
    fl = table.get(LEVEL["family"])
    want_keys = {(r_, b_) for r_ in ("vwin", "vscan") for b_ in {16, LEVEL["vw"]}}
    if fl is None:
        bad("%s: no (row, B) floors measured for family %s (unit N3's); a population with no floor is not "
            "a pass" % (what, LEVEL["family"]))
        return {k: 0 for k in want_keys}, False
    if set(fl) != want_keys:
        bad("%s: family %s floors keyed %s, its B rule (vw %d) gives %s"
            % (what, LEVEL["family"], sorted(fl), LEVEL["vw"], sorted(want_keys)))
    return fl, True


# ======================================================================================
# UNIT
# ======================================================================================

def esc(b):
    return "\\x%02x" % b


def ranges_spec(ranges, neg):
    """(cls, members): the class this test WRITES, and its members by set arithmetic."""
    body = "".join(esc(a) if a == b else "%s-%s" % (esc(a), esc(b)) for a, b in ranges)
    mem = set()
    for a, b in ranges:
        mem |= set(range(a, b + 1))
    if neg:
        mem = set(range(256)) - mem
    return ("[^%s]" if neg else "[%s]") % body, mem


def gen_sets(rnd):
    """The generated set space: (kind, cls, members)."""
    out = []

    def rand_ranges(r, lo, hi):
        pts = sorted(rnd.sample(range(lo, hi + 1), 2 * r))
        return [(pts[2 * i], pts[2 * i + 1]) for i in range(r)]
    for r in range(1, 9):
        for neg in (0, 1):
            for rep in range(2):
                cls, mem = ranges_spec(rand_ranges(r, 0, 255), neg)
                out.append(("neg" if neg else "ranges", cls, mem))
    for rep in range(4):                                    # bytes >= 0x80 only
        cls, mem = ranges_spec(rand_ranges(1 + rnd.randrange(4), 0x80, 0xff), 0)
        out.append(("high", cls, mem))
    out.append(("high", "[\\x80-\\xbf]", set(range(0x80, 0xc0))))
    out.append(("named", "[0-9a-f]", set(b"0123456789abcdef")))
    out.append(("named", "[0-9]", set(b"0123456789")))
    out.append(("named", "\\w", set(b"abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_")))
    out.append(("named", "[aeiou]", set(b"aeiou")))
    out.append(("empty", "[^\\x00-\\xff]", set()))
    out.append(("full255", "[^\\n]", set(range(256)) - {10}))
    for b in (0x00, 0x7f, 0x80, 0xff, rnd.randrange(256)):
        out.append(("full255", "[^%s]" % esc(b), set(range(256)) - {b}))
    # single-byte-removed: a base set less its highest, lowest, or a random member, written
    # as a negative lookahead ahead of the base class (708's nib_drop drops the highest)
    bases = [("[0-9a-f]", set(b"0123456789abcdef")), ("[^\\n]", set(range(256)) - {10}),
             ("[\\x80-\\xbf]", set(range(0x80, 0xc0)))]
    for rep in range(3):
        bases.append(ranges_spec(rand_ranges(2 + rnd.randrange(5), 0, 255), rnd.randrange(2)))
    for cls, mem in bases:
        ms = sorted(mem)
        for b in {ms[-1], ms[0], rnd.choice(ms)}:
            out.append(("removed", "(?!%s)%s" % (esc(b), cls), mem - {b}))
    return out


def setspec_ok(cls, mem):
    """re's reading of the written class equals the set handed to the kit."""
    rx = re.compile(cls.encode("latin-1"))
    rd = {b for b in range(256) if rx.fullmatch(bytes([b]))}
    return rd == mem, rx


def bitmap_hex(mem):
    bm = bytearray(32)
    for b in mem:
        bm[b >> 3] |= 1 << (b & 7)
    return bm.hex()


WDEF = re.compile(r"^#define (\w+_MF\d+_W[VLT])\([^)\n]*\) ([^\n]*)$", re.M)


def expanded_calls(v, call):
    """How many `call` matches the matcher's BODY reaches, counted where the text expands: in the body
    itself and, for each use of a walk-family macro (`<UP>_MF<h>_W[VLT]`, every one the text defines at
    file scope: the walk, the window test, the loop), in that macro's body, transitively. A name defined
    twice under one `#if` (the loop macro's two arms) counts once per use, and its arms must agree (else
    the count is poisoned to -1: a reader that cannot say, never a pass)."""
    defs = {}
    for m in WDEF.finditer(v):
        defs.setdefault(m.group(1), []).append(m.group(2))

    def count(t, seen):
        n = len(call.findall(t))
        for name, bodies in defs.items():
            uses = len(re.findall(r"(?<!#define )\b%s\(" % re.escape(name), t))
            if not uses or name in seen:
                continue
            per = {count(b, seen | {name}) for b in bodies}
            if len(per) != 1 or -1 in per:
                return -1
            n += uses * per.pop()
        return n
    return count(v.split("/* ---- body ---- */")[-1], frozenset())


def read_case(work, cid):
    """The facts this runner reads off the two texts: the k source and the kit's own numbers."""
    v = open(os.path.join(work, "v_%d.txt" % cid), encoding="latin-1").read()
    h = open(os.path.join(work, "h_%d.txt" % cid), encoding="latin-1").read()
    loops = [(lo, end) for lo, end, _own in ks.loops(h).get(1, [])]     # the k source (span_ksource)
    p = "g2vu%d_mf1_" % cid
    f = {"loops": loops, "hors": "%ssh[256]" % p in v, "text": v}
    f["sel_calls"] = expanded_calls(v, re.compile(r"\b%svs\d+\(%ss, %sc\)" % (p, p, p)))
    st = re.escape(LEVEL["stamp"])
    targs = r"(?:, \w+)*"         # a `_b` call's trailing arguments (arm64: `, t, b`; x86: none)
    f["lvl_calls"] = len(re.findall(r"return %svs0__%s\(%ss, %sc\);" % (p, st, p, p), v))
    m = re.search(r"const unsigned char \*p = %ss \+ %sc(?: \+ (\d+)| - (\d+))?;" % (p, p), v)
    f["kit_lo"] = None if not m else (int(m.group(1)) if m.group(1) else -int(m.group(2)) if m.group(2) else 0)
    m = re.search(r"for \(; i \+ (\d+) < (\d+); i \+= (\d+)\) if \(!%svs0__%s_b\(p \+ i%s\)\) return 0;"
                  % (p, st, targs), v)
    f["kit_b"], f["kit_k"] = (int(m.group(1)), int(m.group(2))) if m and m.group(1) == m.group(3) else (None, None)
    m = re.search(r"return %svs0__%s_b\(p \+ \((\d+) - (\d+)\)%s\);" % (p, st, targs), v)
    f["kit_tail"] = (int(m.group(1)), int(m.group(2))) if m else None
    return f


def unit(a):
    rnd = random.Random("g2vu|%d" % a.seed)
    work = os.path.join(a.work, "vunit")
    os.makedirs(work, exist_ok=True)
    sets = gen_sets(rnd)
    cases = []                   # (id, kind, cls, mem, rx, regime, k)
    cid = 0
    for kind, cls, mem in sets:
        same, rx = setspec_ok(cls, mem)
        if not same:
            bad("the test's own class %s and its member set disagree (the test is wrong)" % cls)
            continue
        ks_d = UNIT_EDGE_KS + [rnd.randint(18, 998), rnd.randint(34, 62)]
        ks_r = [16, 17, 24, 31, 32, 33, 63, 64, 65, rnd.randint(25, 62)]
        for regime, ks in (("dense", ks_d), ("rare", ks_r)):
            for k in ks:
                cid += 1
                cases.append((cid, kind, cls, mem, rx, regime, k))
    spec = os.path.join(work, "spec.txt")
    with open(spec, "w") as f:
        for c in cases:
            f.write("%d %d %s %s\n" % (c[0], c[6] + 1, c[5], bitmap_hex(c[3])))
    g2 = os.path.join(a.root, "memfn", "tests", "g2")
    gen = os.path.join(work, "gen")
    r = run([cc(), "-std=gnu11", "-O1", "-Wall", "-Wextra", "-Werror", "-I" + os.path.join(a.root, "memfn", "include"),
             os.path.join(g2, "g2_vspan_gen.c"), a.lib, "-o", gen])
    if r.returncode:
        bad("unit: the generator does not build: " + r.stderr.decode()[:400])
        return
    r = run([gen, spec, work, TARGET], timeout=600)
    glog = r.stdout.decode()
    if r.returncode:
        bad("unit: the generator failed (rc %d): %s" % (r.returncode, (r.stderr.decode() + glog)[-400:]))
        return
    ok()
    refused = {int(m.group(1)) for m in re.finditer(r"^G2VU refused (\d+) ", glog, re.M)}
    # the cases, read off the texts
    vcases, pop, edge_seen, kinds_seen, empty = [], {}, {}, {}, 0
    for c in cases:
        cid, kind, cls, mem, rx, regime, k = c
        if kind == "empty":
            empty += 1
        if cid in refused:
            # the empty set has no E-find frame (no window can match): refused, counted
            if kind == "empty":
                ok()
            else:
                bad("unit case %d (%s, %s, k %d): refused by the kit: %s" % (
                    cid, cls, regime, k, re.search(r"^G2VU refused %d (.*)$" % cid, glog, re.M).group(1)))
            continue
        f = read_case(work, cid)
        has_v = "g2vu%d_mf1_vs0(" % cid in f["text"]
        if not has_v:
            continue
        if not f["loops"]:
            bad("unit case %d: a V text but no head-0 loop (the k source is unread)" % cid)
            continue
        lo, end = f["loops"][0]
        K = end - lo
        row = "vwin" if f["hors"] else "vscan"
        B = block_b(K)
        # the k source's geometry against the case's OWN k and row (r78 G2V-2): the stretch the
        # test asked for (k positions, the probe the pattern's last), at LO 0 on T-vwin's window
        # and LO 1 on T-vscan's walk (its first position is the walk's own byte)
        if K != k or lo != (0 if row == "vwin" else 1):
            bad("unit case %d (%s, %s, k %d): the k source reads LO %d K %d on %s; the case asks K %d, LO %d"
                % (cid, cls, regime, k, lo, K, row, k, 0 if row == "vwin" else 1))
            continue
        # the kit's own numbers beside the k source's
        kit = (f["kit_lo"], f["kit_k"], f["kit_b"], f["kit_tail"])
        if (f["kit_lo"], f["kit_k"], f["kit_b"], f["kit_tail"]) != (lo, K, B, (K, B)):
            bad("unit case %d (%s, k %d): the k source reads LO %d K %d (the level's rule: B %d), the kit's "
                "__%s text %r" % (cid, cls, k, lo, K, B, LEVEL["stamp"], kit))
            continue
        if f["sel_calls"] != 1 or f["lvl_calls"] != 1:
            bad("unit case %d: %d selector calls in the walk, %d __%s calls in the selector (1 and 1)"
                % (cid, f["sel_calls"], f["lvl_calls"], LEVEL["stamp"]))
            continue
        ok()
        pop[(row, B)] = pop.get((row, B), 0) + 1
        edge_seen.setdefault(row, set()).add(K)
        kinds_seen[kind] = kinds_seen.get(kind, 0) + 1
        vcases.append((cid, cls, mem, rx, lo, K, row, B))
    print("G2VU cases %d rendered-V %d refused %d (empty-set cases %d)" % (len(cases), len(vcases), len(refused), empty))
    ufl, measured = family_floors(UNIT_FLOORS, "unit")
    print("G2VU population " + " ".join("%s/b%d=%d" % (r_, b_, pop.get((r_, b_), 0))
                                        for r_, b_ in sorted(ufl)))
    print("G2VU kinds " + " ".join("%s=%d" % (k_, kinds_seen.get(k_, 0)) for k_ in sorted(UNIT_FLOOR_KINDS)))
    for key, want in sorted(ufl.items()):
        if measured:
            floor("unit %s/b%d" % key, pop.get(key, 0), want)
    for k_ in UNIT_EDGE_KS:
        floor("unit vwin reaches k %d" % k_, int(k_ in edge_seen.get("vwin", set())), 1)
    for k_ in UNIT_VSCAN_KS:
        floor("unit vscan reaches k %d" % k_, int(k_ in edge_seen.get("vscan", set())), 1)
    for k_, want in sorted(UNIT_FLOOR_KINDS.items()):
        floor("unit kind %s" % k_, kinds_seen.get(k_, 0), want)
    floor("unit empty-set cases", empty, UNIT_EMPTY_CASES)
    # ---- the windows and their expected answers (the CONTROL: re over the written class) ----
    wfile = os.path.join(work, "windows.txt")
    expect = {}                  # cid -> list of expected '0'/'1' per window
    hashes = {}                  # (cid, idx) -> window bytes (sampled)
    nfalse = nstairw = 0
    with open(wfile, "w") as wf:
        for cid, cls, mem, rx, lo, K, row, B in vcases:
            memb = [b for b in range(256) if rx.fullmatch(bytes([b]))]      # re's reading, per byte
            ismem = [bool(rx.fullmatch(bytes([b]))) for b in range(256)]
            non = [b for b in range(256) if not ismem[b]]
            fill = [rnd.choice(memb) for _ in range(min(8, len(memb)))] or [0]
            if rnd.randrange(3) == 0:
                fill = memb[:]                                               # every member, cycled
            nf = len(fill)
            stride = coprime_stride(nf)
            wf.write("C %d %d %d %d %d %s\n" % (cid, lo, K, nf, stride, " ".join(map(str, fill))))
            exp = []

            def window(fseed, ov):
                w = bytearray(fill[(i * stride + fseed) % nf] for i in range(K))
                for p_, b_ in ov:
                    w[p_] = b_
                return w

            def emit_w(fseed, ov):
                idx = len(exp)
                # the control, literally: every byte of the window a member of `cls` per re
                win = window(fseed, ov)
                e = all(ismem[b] for b in set(win))
                exp.append("1" if e else "0")
                if idx % 97 == 0:
                    hashes[(cid, idx)] = bytes(win)
                wf.write("W %d %d %s\n" % (fseed, len(ov), " ".join("%d %d" % x for x in ov)))
            # all-member windows
            for _ in range(3):
                emit_w(rnd.randrange(64), [])
            # the staircase: a non-member at each position (every position up to 65, else the
            # block edges near both ends and random interior positions)
            if K <= 65:
                stair = list(range(K))
            else:
                stair = sorted({p_ for p_ in [0, 1, 15, 16, 17, 31, 32, 33, 63, 64, 65,
                                               K - 33, K - 32, K - 31, K - 17, K - 16, K - 15, K - 2, K - 1]
                                + [rnd.randrange(K) for _ in range(16)] if 0 <= p_ < K})
            if non:
                for p_ in stair:
                    emit_w(rnd.randrange(64), [(p_, rnd.choice(non))])
                    nstairw += 1
            # random windows: 1..3 bytes from the whole byte space
            for _ in range(24):
                emit_w(rnd.randrange(64), [(rnd.randrange(K), rnd.randrange(256)) for _ in range(1 + rnd.randrange(3))])
            # sweeps: every byte value at the first, the last and a block-edge position
            for p_ in sorted({0, K - 1, min(K - 1, B - 1), min(K - 1, B)}):
                fseed = rnd.randrange(64)
                wf.write("S %d %d\n" % (fseed, p_))
                base = window(fseed, [])
                for v in range(256):
                    idx = len(exp)
                    win = bytearray(base)
                    win[p_] = v
                    exp.append("1" if all(ismem[b] for b in set(win)) else "0")
                    if idx % 97 == 0:
                        hashes[(cid, idx)] = bytes(win)
            wf.write("E\n")
            expect[cid] = exp
            nfalse += exp.count("0")
    drv = os.path.join(work, "drv")
    r = run([cc(), "-std=gnu11", "-O1", "-w", os.path.join(g2, "g2_vspan_drv.c"), os.path.join(work, "vsites.c"),
             "-o", drv], timeout=900)
    if r.returncode:
        bad("unit: the driver with the kit's text does not compile: " + r.stderr.decode()[:600])
        return
    with open(wfile) as wf:
        r = run([drv], stdin=wf, timeout=900)
    out = r.stdout.decode()
    if r.returncode == 4:
        print("SKIPPED ARM %s: %s; G2-V unit's %d cases NOT run" % (LEVEL["stamp"], out.strip(), len(vcases)))
        bad("unit: the host cannot run the %s text (a skip is not a pass)" % TARGET)
        return
    guards("unit", out)
    for m in re.finditer(r"^FAULT .*$", out, re.M):
        bad("unit: " + m.group(0) + "  (a read past the window's guarded end or below its start)")
    if r.returncode:
        bad("unit: the driver exited %d: %s" % (r.returncode, r.stderr.decode()[-300:]))
    got = {int(m.group(1)): m.group(2) for m in re.finditer(r"^R (\d+) ([01]*)$", out, re.M)}
    nwin = wrong = 0
    for cid, exp in expect.items():
        g = got.get(cid)
        if g is None:
            bad("unit case %d: no answers" % cid)
            continue
        if len(g) != 2 * len(exp):
            bad("unit case %d: %d answers for %d windows" % (cid, len(g), len(exp)))
            continue
        nwin += len(exp)
        cbad = 0
        for i, e in enumerate(exp):
            for place in (0, 1):
                if g[2 * i + place] != e:
                    cbad += 1
                    wrong += 1
                    if cbad <= 2:
                        c = next(x for x in vcases if x[0] == cid)
                        bad("unit case %d (%s, %s, LO %d K %d B %d) window %d flush %s: the kit says %s, re says %s"
                            % (cid, c[1], c[6], c[4], c[5], c[7], i, "high" if place else "low", g[2 * i + place], e))
        if cbad == 0:
            ok()
    # the windows this runner described are the windows the driver built
    hseen = 0
    for m in re.finditer(r"^H (\d+) (\d+) ([0-9a-f]{16})$", out, re.M):
        key = (int(m.group(1)), int(m.group(2)))
        if key not in hashes:
            continue
        h = 1469598103934665603
        for b in hashes[key]:
            h = ((h ^ b) * 1099511628211) & 0xFFFFFFFFFFFFFFFF
        if "%016x" % h != m.group(3):
            bad("unit case %d window %d: the driver built another window than the runner described" % key)
        hseen += 1
    floor("unit window hashes checked", hseen, len(hashes))
    print("G2VU windows %d (x2 placements) false %d wrong %d hashes %d" % (nwin, nfalse, wrong, hseen))
    floor("unit windows", nwin, UNIT_FLOOR_WINDOWS)
    floor("unit false windows", nfalse, UNIT_FLOOR_FALSE)
    # what was DRIVEN (r78 G2V-1): every described window called at BOTH placements, each placement
    # flush against its guard by address, and the staircase among them
    described = sum(len(e) for e in expect.values())
    m = re.search(r"^G2VU driver flush low (\d+) high (\d+)$", out, re.M)
    mc = re.search(r"^G2VU driver calls (\d+)$", out, re.M)
    flo, fhi = (int(m.group(1)), int(m.group(2))) if m else (-1, -1)
    calls = int(mc.group(1)) if mc else -1
    print("G2VU driven: calls %d, flush low %d high %d, of %d windows described; staircase windows %d"
          % (calls, flo, fhi, described, nstairw))
    if calls == 2 * described and flo == described and fhi == described:
        ok()
    else:
        bad("unit: the driver made %d calls, %d flush low and %d flush high, for %d windows (2x, 1x, 1x)"
            % (calls, flo, fhi, described))
    floor("unit staircase windows", nstairw, UNIT_FLOOR_STAIR)


# ======================================================================================
# WHOLE
# ======================================================================================

# The patterns: a token list per pattern, so the staircase knows each stretch position's class.
# ('c', CLS, N): CLS repeated N times; ('l', BYTES): a literal run; ('r', REGEX, SAMPLE): a
# position the window states outside its core (context), matched by SAMPLE in a witness.
W_CLASSES = ["[0-9a-f]", "[0-9]", "[^\\n]", "[\\x80-\\xbf]", "[aeiou]", "\\w", "[A-Z]", "[+.0-9]"]
W_NS = [16, 17, 24, 25, 32, 33, 41, 65, 66]


def w_patterns():
    pats = []
    for cls in W_CLASSES:
        for n in W_NS:
            pats.append(("cls", [("c", cls, n)]))
    pats.append(("cls", [("c", "[0-9a-f]", 1001)]))
    pats.append(("cls", [("c", "[^\\n]", 1000)]))
    pats.append(("cls", [("c", "[0-9a-f]", 300)]))
    # mixed: two stretches; a stretch beside non-core positions (word boundaries); literal runs
    # beside a stretch (the literal is D1's stop, so the k source routes no V there: counted)
    pats.append(("two", [("c", "[0-9a-f]", 20), ("c", "[g-z]", 20)]))
    pats.append(("two", [("c", "[0-9]", 30), ("c", "[a-f]", 30)]))
    pats.append(("two", [("c", "[^\\n]", 40), ("c", "[0-9]", 20)]))
    pats.append(("ctx", [("r", "\\b", b""), ("c", "[0-9a-f]", 32), ("r", "\\b", b"")]))
    pats.append(("ctx", [("r", "\\b", b""), ("c", "\\w", 40), ("r", "\\b", b"")]))
    pats.append(("ctx", [("r", "\\b", b""), ("c", "[0-9]", 25)]))
    pats.append(("lit", [("l", b"abc"), ("c", "[0-9]", 30)]))
    pats.append(("lit", [("c", "[0-9a-f]", 30), ("l", b"xyz")]))
    pats.append(("lit", [("c", "[0-9a-f]", 25), ("l", b"."), ("c", "[0-9]", 25)]))
    out = []
    for kind, toks in pats:
        rx = ""
        for t in toks:
            if t[0] == "c":
                rx += "%s{%d}" % (t[1], t[2])
            elif t[0] == "l":
                rx += "".join(re.escape(chr(c)) if chr(c).isalnum() else "\\x%02x" % c for c in t[1])
            else:
                rx += t[1]
        out.append((kind, rx, toks))
    return out


WORDS = ("the of and to in is you that it he was for on are as with his they at be this have from or one "
         "had by word but not what all were we when your can said there use an each which she do how their "
         "if will up other about out many then them these so some her would make like him into time has look "
         "two more write go see number no way could people my than first water been call who oil its now find "
         "long down day did get come made may part 404 200 0x1f ab12 deadbeef c0ffee 2026 e5 x86").split()


def w_subjects(rnd, toks, rx):
    """(label, subject) per regime, plus the staircases and edges."""
    mem = {}
    for t in toks:
        if t[0] == "c" and t[1] not in mem:
            r1 = re.compile(t[1].encode("latin-1"))
            ms = [b for b in range(256) if r1.fullmatch(bytes([b]))]
            mem[t[1]] = (ms, [b for b in range(256) if b not in set(ms)])
    ctx = any(t[0] == "r" for t in toks)
    sep = b" " if ctx else b""

    def witness():
        w = bytearray()
        pos = []                                  # (index, class) of every stretch position
        for t in toks:
            if t[0] == "c":
                for _ in range(t[2]):
                    pos.append((len(w), t[1]))
                    w.append(rnd.choice(mem[t[1]][0]))
            elif t[0] == "l":
                w += t[1]
            else:
                w += t[2]
        return w, pos
    npos = sum(t[2] for t in toks if t[0] == "c")
    big = npos > 200
    n = 3000 if big else 700
    out = []
    # the cards' six regimes (memfn/tests/span_forms/cards.py's names; written here)
    s = bytearray()
    while len(s) < n:
        s += witness()[0] + sep
    out.append(("hit-dense", bytes(s[:n])))
    s = bytearray()
    while len(s) < n:
        w, pos = witness()
        i, c = pos[-1]
        if mem[c][1]:
            w[i] = rnd.choice(mem[c][1])
        s += w + sep
    out.append(("near-miss", bytes(s[:n])))
    out.append(("random", bytes(rnd.getrandbits(8) for _ in range(n))))
    s = bytearray()
    while len(s) < n:
        rec = bytearray()
        ln = rnd.randint(48, 80)
        while len(rec) < ln:
            rec += (rnd.choice(WORDS) + " ").encode()
        if rnd.randrange(3) == 0:
            at = rnd.randrange(len(rec) + 1)
            rec[at:at] = b" " + witness()[0] + b" "
        s += rec.replace(b"\n", b" ") + b"\n"
    out.append(("short-subject", bytes(s[:n])))
    for lab in ("miss-heavy", "not-warm"):
        s = bytearray()
        while len(s) < n:
            s += (rnd.choice(WORDS) + (" " if rnd.randrange(12) else "\n")).encode()
        out.append((lab, bytes(s[:n])))
    # the forced near-miss staircases: a failing index at each stretch position, as the whole
    # subject (the first window, flush against both guards in turn) and after a match
    nst = 0
    for i, c in witness()[1]:
        if not mem[c][1]:
            continue
        w, _ = witness()
        w[i] = rnd.choice(mem[c][1])
        out.append(("stair-first", bytes(w)))
        w2, _ = witness()
        out.append(("stair-after", bytes(w2 + sep + w)))
        nst += 2
    # edges: a match alone (flush at both ends), one byte short, empty, two matches then a near-miss
    w, pos = witness()
    out.append(("alone", bytes(w)))
    out.append(("short", bytes(w[:-1])))
    out.append(("empty", b""))
    w2, _ = witness()
    w3, p3 = witness()
    i, c = p3[len(p3) // 2]
    if mem[c][1]:
        w3[i] = rnd.choice(mem[c][1])
    out.append(("pair-miss", bytes(w + sep + w2 + sep + w3)))
    return out, nst


def k_source(htr, rx, width, work):
    """§10.1's k source for one (pattern, width): {site: (row, k)} of each site's FIRST eligible
    stretch, by the traced build's FDROUTE row and frame and the head-0 lever compile's loops."""
    out = os.path.join(work, "k.c")
    r = run([htr, "-p", "k", "--features", "all", "--harness=span-head=0", "--window-search-width=%d" % width,
             "-o", out, "--pattern", rx], timeout=120)
    if r.returncode:
        return None, "the traced harness refused: " + r.stderr.decode()[-200:]
    # the reading and the predicate are span_ksource's (one reader with span_pins.py)
    routes = ks.routes(r.stderr.decode("latin-1"))
    loops = ks.loops(open(out, encoding="latin-1").read())
    return {site: (row, k) for site, (row, k, _i, _lo, _end) in ks.v_sites(routes, loops).items()}, None


def whole(a):
    rnd = random.Random("g2vw|%d" % a.seed)
    work = os.path.join(a.work, "vwhole")
    os.makedirs(work, exist_ok=True)
    g2 = os.path.join(a.root, "memfn", "tests", "g2")
    pcrec = os.path.join(a.root, "build", "pcrec")
    # the k source's traced harness: the tree's kit compiled -DMF_TRACE into a copy of LIB
    trlib = os.path.join(work, "libpcrec_mftrace.a")
    r = run(["bash", os.path.join(a.root, "tests", "memfn", "mk_mftrace_lib.sh"), trlib, a.lib], timeout=600,
            env=dict(os.environ, CC=cc()))
    if r.returncode:
        bad("whole: the traced library does not build: " + r.stderr.decode()[-300:])
        return
    htr = os.path.join(work, "htr")
    r = run([cc(), "-O1", "-std=gnu11", "-I" + os.path.join(a.root, "lib"), "-I" + os.path.join(a.root, "src"),
             "-DPCREC_HARNESS", "-o", htr, os.path.join(a.root, "cli", "main.c"), trlib], timeout=600)
    if r.returncode:
        bad("whole: the traced harness does not build: " + r.stderr.decode()[-300:])
        return
    pats = w_patterns()
    subjects = []           # (pat index, label, bytes)
    nstair = 0
    for pi, (kind, rx, toks) in enumerate(pats):
        subs, nst = w_subjects(rnd, toks, rx)
        nstair += nst
        for lab, sb in subs:
            subjects.append((pi, lab, sb))
    arts = []               # (pat index, width, layer, prefix)
    pop, kit_disagree, mixed_v, vsite_pats, vsite_arts = {}, 0, 0, set(), set()
    for pi, (kind, rx, toks) in enumerate(pats):
        for width in (32, 4095):
            v, err = k_source(htr, rx, width, work)
            if v is None:
                bad("whole %s at %d: %s" % (rx, width, err))
                continue
            for site, (row, k) in v.items():
                key = ("vwin" if row == "D-hors" else "vscan", block_b(k))
                pop[key] = pop.get(key, 0) + 1
            if v:
                vsite_pats.add(pi)
                if kind != "cls":
                    mixed_v += 1
            for layer in ("off", "on"):
                pfx = "w%d" % len(arts)
                c = os.path.join(work, pfx + ".c")
                flags = ["-fmemfn-simd=%s" % TARGET] if layer == "on" else ["-fno-memfn-simd"]
                r = run([pcrec, "-p", pfx, "--features", "all", "--window-search-width=%d" % width] + flags
                        + ["-o", c, "--pattern", rx], timeout=120)
                if r.returncode:
                    bad("whole %s at %d %s: pcrec refused: %s" % (rx, width, layer, r.stderr.decode()[-200:]))
                    continue
                txt = open(c, encoding="latin-1").read()
                # the kit's own answer beside the k source's: one walk call of a selector per V site,
                # and (SIMD-on only) one __<s> call in each selector
                calls = {int(m.group(1)) for m in re.finditer(r"\b%s_mf(\d+)_vs\d+\(%s_mf\1_s, %s_mf\1_c\)" % (pfx, pfx, pfx), txt)}
                lvl = len(re.findall(r"return %s_mf\d+_vs\d+__%s\(%s_mf\d+_s, %s_mf\d+_c\);"
                                     % (pfx, re.escape(LEVEL["stamp"]), pfx, pfx), txt))
                want_lvl = len(v) if layer == "on" else 0
                if calls != set(v) or lvl != want_lvl:
                    kit_disagree += 1
                    bad("whole %s at %d %s: the k source routes V at sites %s, the kit's text calls a selector at %s "
                        "(__%s calls %d, %d expected)" % (rx, width, layer, sorted(v), sorted(calls), LEVEL["stamp"],
                                                          lvl, want_lvl))
                else:
                    ok()
                if v:
                    vsite_arts.add(len(arts))
                arts.append((pi, width, layer, pfx))
    print("G2VW patterns %d artifacts %d subjects %d (staircase %d)" % (len(pats), len(arts), len(subjects), nstair))
    wfl, measured = family_floors(WHOLE_FLOORS, "whole")
    print("G2VW population (k source, per pattern x width) " + " ".join(
        "%s/b%d=%d" % (r_, b_, pop.get((r_, b_), 0)) for r_, b_ in sorted(wfl)))
    print("G2VW mixed patterns x widths with a V site %d; kit/k-source disagreements %d" % (mixed_v, kit_disagree))
    for key, want in sorted(wfl.items()):
        if measured:
            floor("whole %s/b%d" % key, pop.get(key, 0), want)
    floor("whole mixed V", mixed_v, WHOLE_FLOOR_MIXED)
    floor("whole staircase subjects", nstair, WHOLE_FLOOR_STAIR)
    floor("whole subjects", len(subjects), WHOLE_FLOOR_SUBJECTS)
    # compile the artifacts and the driver
    import concurrent.futures as cf

    def comp(pfx):
        c = os.path.join(work, pfx + ".c")
        return pfx, run([cc(), "-std=gnu11", "-O2", "-w", "-I" + work, "-c", "-o", c[:-2] + ".o", c], timeout=600)
    # parallelism review (owner 2026-11-23; R-48 unit N3): the pool is sized to nproc (G2V_JOBS
    # overrides; 1 = serial). ex.map keeps list order, so the output is the serial run's (the
    # control: G2V_JOBS=1 and the default print the same lines, N3's report).
    with cf.ThreadPoolExecutor(max_workers=int(os.environ.get("G2V_JOBS", str(os.cpu_count() or 4)))) as ex:
        for pfx, r in ex.map(comp, [x[3] for x in arts]):
            if r.returncode:
                bad("whole: artifact %s does not compile: %s" % (pfx, r.stderr.decode()[:300]))
                return
    tab = os.path.join(work, "vw_tab.c")
    with open(tab, "w") as f:
        f.write("#include <stddef.h>\ntypedef int (*vw_fn)(const unsigned char *, size_t, size_t, ptrdiff_t (*)[2]);\n")
        for pi, w_, l_, pfx in arts:
            f.write("int %s_search(const unsigned char *, size_t, size_t, ptrdiff_t (*)[2]);\n" % pfx)
        f.write("struct vw_art { int pat; vw_fn fn; };\nconst struct vw_art vw_arts[] = {\n")
        for pi, w_, l_, pfx in arts:
            f.write("    { %d, %s_search },\n" % (pi, pfx))
        f.write("};\nconst unsigned vw_narts = %d;\n" % len(arts))
    drv = os.path.join(work, "drv")
    r = run([cc(), "-std=gnu11", "-O1", "-w", os.path.join(g2, "g2_vwhole_drv.c"), tab]
            + [os.path.join(work, x[3] + ".o") for x in arts] + ["-o", drv], timeout=600)
    if r.returncode:
        bad("whole: the driver does not link: " + r.stderr.decode()[:400])
        return
    sfile = os.path.join(work, "subjects.bin")
    with open(sfile, "wb") as f:
        f.write(len(subjects).to_bytes(4, "little"))
        for pi, lab, sb in subjects:
            f.write(pi.to_bytes(4, "little") + len(sb).to_bytes(4, "little") + sb)
    r = run([drv, sfile], timeout=900)
    out = r.stdout.decode()
    if r.returncode == 4:
        print("SKIPPED ARM %s: %s; G2-V whole NOT run" % (LEVEL["stamp"], out.strip()))
        bad("whole: the host cannot run the %s artifacts (a skip is not a pass)" % TARGET)
        return
    guards("whole", out)
    for m in re.finditer(r"^FAULT (\d+) (\d+) (\S+) (-?\d+) (\S+).*$", out, re.M):
        ai, si = int(m.group(1)), int(m.group(2))
        pi, w_, l_, pfx = arts[ai]
        bad("whole: %s at width %d, %s: subject %d (%s, %d bytes) flush %s FAULTS reading s[%s] (%s)"
            % (pats[pi][1], w_, l_, si, subjects[si][1], len(subjects[si][2]), m.group(3), m.group(4), m.group(5)))
    if r.returncode:
        bad("whole: the driver exited %d" % r.returncode)
    # the control: python re over the same pattern string
    exp = {}
    nmatch = 0
    for si, (pi, lab, sb) in enumerate(subjects):
        rxc = re.compile(pats[pi][1].encode("latin-1"))
        h = 1469598103934665603
        cnt = 0
        for mm in rxc.finditer(sb):
            cnt += 1
            for ch in ("%d,%d;" % (mm.start(), mm.end())).encode():
                h = ((h ^ ch) * 1099511628211) & 0xFFFFFFFFFFFFFFFF
        exp[si] = (cnt, "%016x" % h)
        if pi in vsite_pats:
            nmatch += cnt
    nrun = wrong = 0
    seen = set()
    by_layer, by_place, von = {"off": 0, "on": 0}, {0: 0, 1: 0}, 0
    for m in re.finditer(r"^M (\d+) (\d+) (\d) (-?\d+) (\d+) ([0-9a-f]{16})$", out, re.M):
        ai, si, place, rc, cnt, h = int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4)), int(m.group(5)), m.group(6)
        seen.add((ai, si, place))
        nrun += 1
        by_layer[arts[ai][2]] += 1
        by_place[place] = by_place.get(place, 0) + 1
        von += arts[ai][2] == "on" and ai in vsite_arts
        if rc or (cnt, h) != exp[si]:
            wrong += 1
            if wrong <= 12:
                pi, w_, l_, pfx = arts[ai]
                bad("whole: %s at width %d, %s: subject %d (%s) flush %s: %d matches (rc %d), re finds %d%s"
                    % (pats[pi][1], w_, l_, si, subjects[si][1], "high" if place else "low", cnt, rc, exp[si][0],
                       "" if cnt != exp[si][0] else " (other spans)"))
    want = sum(2 for ai, x in enumerate(arts) for si, s_ in enumerate(subjects) if s_[0] == x[0])
    if nrun != want:
        bad("whole: %d find-all runs answered, %d expected" % (nrun, want))
    elif not wrong:
        ok()
    print("G2VW find-all runs %d (both placements) wrong %d; matches over V-site patterns %d" % (nrun, wrong, nmatch))
    floor("whole matches", nmatch, WHOLE_FLOOR_MATCHES)
    # what was DRIVEN (r78 G2V-1): runs per layer (SIMD-on executes the V text) and per placement,
    # each placement flush against its guard by address
    m = re.search(r"^G2VW driver flush low (\d+) high (\d+)$", out, re.M)
    flo, fhi = (int(m.group(1)), int(m.group(2))) if m else (-1, -1)
    print("G2VW driven: runs off %d on %d (V-site artifacts on %d), placement low %d high %d, flush low %d high %d"
          % (by_layer["off"], by_layer["on"], von, by_place[0], by_place[1], flo, fhi))
    for ly, want in sorted(WHOLE_FLOOR_RUNS.items()):
        floor("whole runs at layer %s" % ly, by_layer[ly], want)
    floor("whole SIMD-on runs of V-site artifacts", von, WHOLE_FLOOR_VON)
    if by_place[0] == by_place[1] == flo == fhi and 2 * flo == nrun:
        ok()
    else:
        bad("whole: placements low %d high %d, flush by address low %d high %d, of %d runs (each half)"
            % (by_place[0], by_place[1], flo, fhi, nrun))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["unit", "whole", "both"])
    ap.add_argument("--root", required=True)
    ap.add_argument("--lib", required=True)
    ap.add_argument("--work", required=True)
    ap.add_argument("--seed", type=int, default=20261122)
    ap.add_argument("--target", default=None, help="the target whose widest admitted level is tested "
                    "(default: V_TARGET of this host's family, %s)" % V_TARGET)
    a = ap.parse_args()
    globals()["TARGET"] = a.target
    load_ksource(a.root)
    load_level(a)
    if a.what in ("unit", "both"):
        unit(a)
    if a.what in ("whole", "both"):
        whole(a)
    print("checks passed: %d" % PASS[0])
    print("checks failed: %d" % FAIL[0])
    return 1 if FAIL[0] else 0


if __name__ == "__main__":
    sys.exit(main())
