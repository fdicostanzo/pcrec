#!/usr/bin/env bash
# tests/core/run_core_tests.sh — [REVW.U L5-R0.3] THE DRIVER FOR THIS
# DIRECTORY: unit checks on an internal helper that belongs to no single
# feature (mrl.c/emit_vm.c/callgraph.c's shared saturating-arithmetic
# family is the first; sb.c/arena.c/the growable-array and text-kit
# primitives wave 1 builds are the population this directory is FOR — see
# tests/core/CLAUDE.md). `pcrec_sb_fragf` (wave 2 stage 3) is the second row.
#
# The ten pre-existing unit-shaped checks scattered across six directories
# (tests/codegen/cpset_model_check.c, tests/parse/branch_count_check.c,
# tests/mrl/cwmax_check.c, tests/backrefs/fold_agreement*_check.c,
# tests/utf8/startbnd_backend_check.c, tests/registry/*.c) STAY where they
# are — co-located with the suite that owns their subject, this tree's own
# directory convention. This directory is not a second home for them.
#
# Usage: bash tests/core/run_core_tests.sh
# Env: PCREC (the sibling pcrec-harness is the one run, so a sanitizer pair
#   is instrumented, r245 F3), CC (resolved via cc_resolve.sh), LIBPCREC (default
#   <root>/build/libpcrec.a — SAN-1 override), SANFLAGS (SAN-1, default
#   empty), KEEP=1

set -u

. "$(dirname "$0")/../../scripts/tmpdir.sh"    # TMPDIR -> the pcrec temp root even when not run under make
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
# every checker binary below runs under a wall bound (S3789 hung 3 h in product_check, cloud run 48415078121)
. "$ROOT_DIR/tests/lib/timeout_bin.sh"
. "$ROOT_DIR/tests/lib/unit_cc.sh"   # [REVW.U L5-R0] unit_build; also sources cc_resolve.sh
KEEP="${KEEP:-0}"

WORKDIR="$(mktemp -d "$TMPDIR/tmp.XXXXXXXXXX")"
cleanup() {
    if [ "$KEEP" = "1" ]; then echo "core: KEEP=1, temp dir: $WORKDIR" >&2
    else rm -rf "$WORKDIR"; fi
}
trap cleanup EXIT

pass=0; fail=0
ok()  { echo "PASS: $1"; pass=$((pass + 1)); }
bad() { echo "FAIL: $1" >&2; fail=$((fail + 1)); }

# ---------------------------------------------------------------------------
# [REVW.U L5-R2] / [PATFACTS] step 3.6 (R3) the saturating-arithmetic
# agreement — pcrec_sat_add/pcrec_sat_mul (src/opt/mrl.c, the shared
# primitive mrl.c and callgraph.c both call since step 3.6) against
# pcrec_vm_fadd/pcrec_vm_fmul (src/gen/emit_vm.c, the one copy step 3.6
# deliberately left out of scope), checked for cross-family equality and
# the three algebraic laws the callers rely on. See sat_arith_check.c's own
# header for the full argument, the domain choice, and the failing-direction
# story (four sabotages, one of which — the boundary-off-by-one in
# pcrec_sat_mul — is invisible to every answer-level check in this tree,
# because under-estimating is the safe direction).
# ---------------------------------------------------------------------------
BIN="$WORKDIR/sat_arith_check"
if ! unit_build "$BIN" "$SCRIPT_DIR/sat_arith_check.c"; then
    echo "core: FAILED TO BUILD sat_arith_check.c" >&2
    exit 1
fi
OUT="$WORKDIR/sat_arith_check.out"
"$TIMEOUT_BIN" 900 "$BIN" | tee "$OUT"
bin_rc="${PIPESTATUS[0]}"   # a pipeline's own $? is tee's, never $BIN's
if [ "$bin_rc" -eq 0 ]; then
    ok "sat_arith_check: $(grep -c '^PASS' "$OUT") sub-checks green"
else
    bad "sat_arith_check: $(grep -c '^FAIL' "$OUT") sub-check(s) failed — see above"
fi

# ---------------------------------------------------------------------------
# [REVW.2] wave 2 stage 3 — `pcrec_sb_fragf`, the fragment primitive. Its promise is
# that truncation is impossible BY CONSTRUCTION, and no answer-level check in
# this tree can see the difference between that holding and an off-by-one in
# its allocation: every corpus test runs at the two-byte prefix `rx`, where
# lens 10 measured that nothing truncates today anyway. See the check's own
# header for the oracle choice and the failing-direction transcript.
# ---------------------------------------------------------------------------
BIN2="$WORKDIR/sb_fragf_check"
if ! unit_build "$BIN2" "$SCRIPT_DIR/sb_fragf_check.c"; then
    echo "core: FAILED TO BUILD sb_fragf_check.c" >&2
    exit 1
fi
OUT2="$WORKDIR/sb_fragf_check.out"
"$TIMEOUT_BIN" 900 "$BIN2" | tee "$OUT2"
bin2_rc="${PIPESTATUS[0]}"   # a pipeline's own $? is tee's, never $BIN2's
if [ "$bin2_rc" -eq 0 ]; then
    ok "sb_fragf_check: $(grep -c '^PASS' "$OUT2") sub-checks green"
else
    bad "sb_fragf_check: $(grep -c '^FAIL' "$OUT2") sub-check(s) failed — see above"
fi

# A message too long for `pcrec_error.msg` (shared/message_fit.h): what gives
# way, by hand-written results and a sweep. Sabotage S5357, S5377.
BINM="$WORKDIR/message_fit_check"
if ! unit_build "$BINM" "$SCRIPT_DIR/message_fit_check.c"; then
    echo "core: FAILED TO BUILD message_fit_check.c" >&2
    exit 1
fi
OUTM="$WORKDIR/message_fit_check.out"
"$TIMEOUT_BIN" 60 "$BINM" | tee "$OUTM"
binm_rc="${PIPESTATUS[0]}"
if [ "$binm_rc" -eq 0 ] && [ "$(grep -c '^PASS' "$OUTM")" -eq 17 ]; then
    ok "message_fit_check: 17 sub-checks green"
else
    bad "message_fit_check: rc $binm_rc, $(grep -c '^PASS' "$OUTM") of 17 passed, $(grep -c '^FAIL' "$OUTM") failed — see above"
fi

# ---------------------------------------------------------------------------
# [ARENA-SCOPES] F1 — the arena registry's LIFO rules on a detached arena:
# the stale-handle and free-the-mark drills (docs/design/arena_scopes.md D-2),
# L5, L7, the unwind and the teardown. Each refusing step runs in its own
# forked child that must end in the code's own abort() (tagged). See the check's own header.
# ---------------------------------------------------------------------------
BINS="$WORKDIR/scope_check"
if ! unit_build "$BINS" "$SCRIPT_DIR/scope_check.c"; then
    echo "core: FAILED TO BUILD scope_check.c" >&2
    exit 1
fi
OUTS="$WORKDIR/scope_check.out"
# Under a timeout (r160 F-2): the frame drills exercise a jump mechanism, and
# a regression that leaves a live jmp_buf reachable re-enters the drills (a
# fork chain, measured 665 MB in 3 s) instead of failing; the timeout makes
# that a red (rc 124) rather than a hung suite. GNU timeout signals the
# whole process group, so the forked drill children die with it.
"$TIMEOUT_BIN" 60 "$BINS" 2>&1 | tee "$OUTS"
bins_rc="${PIPESTATUS[0]}"
if [ "$bins_rc" -eq 0 ] && [ "$(grep -c '^PASS' "$OUTS")" -ge 24 ]; then
    ok "scope_check: $(grep -c '^PASS' "$OUTS") sub-checks green"
else
    bad "scope_check: rc $bins_rc (124 = timed out), $(grep -c '^PASS' "$OUTS") passed (floor 24, half of 48 at r160 (D110)), $(grep -c '^FAIL' "$OUTS") failed — see above"
fi

# ---------------------------------------------------------------------------
# [DFA-MIN-FAST] B1 — the partition-refinement primitive (src/ir/partition.c)
# against its contract clauses (a)-(e) on literals and against a pair-table
# reference written from the DEFINITION of the coarsest stable partition
# (docs/design/dfa_engine/min_fast.md §B1). Sabotage S3663 (labels ignored) and S3665
# (canonical numbering by highest element) red here. See the check's header.
# ---------------------------------------------------------------------------
BINP="$WORKDIR/partition_check"
if ! unit_build "$BINP" "$SCRIPT_DIR/partition_check.c"; then
    echo "core: FAILED TO BUILD partition_check.c" >&2
    exit 1
fi
OUTP="$WORKDIR/partition_check.out"
"$TIMEOUT_BIN" 900 "$BINP" 2>&1 | tee "$OUTP"
binp_rc="${PIPESTATUS[0]}"
if [ "$binp_rc" -eq 0 ] && [ "$(grep -c '^PASS' "$OUTP")" -ge 14 ]; then
    ok "partition_check: $(grep -c '^PASS' "$OUTP") sub-checks green"
else
    bad "partition_check: rc $binp_rc, $(grep -c '^PASS' "$OUTP") passed (floor 14), $(grep -c '^FAIL' "$OUTP") failed — see above"
fi

# ---------------------------------------------------------------------------
# [CHECKERS] U2b — the checker product (src/ir/dfa.c), dark: no row admits
# it, so this check points a test-local row at every lookaround through a
# compose hook and compares each machine (search minimized and not, reverse,
# match-here, the notempty retry, the marked walk) with libpcre2 over a
# generated subject set, plus the width walk over the product NFA against the
# ERASE NFA's. Exit 77 = libpcre2-8-0 absent: a loud SKIP, never a PASS.
# Sabotage S3781-S3792 and S3793-S3798 (r153) red here. See the check's header.
# ---------------------------------------------------------------------------
# The output is deterministic, so both counts are EXACT pins (r153
# FLOOR-SLACK: a floor let lines turn into NOTEs silently). A NOTE is a line
# with no positive subject or no
# reverse machine (ENG_ATTEMPT's route): never a pass. Re-pin both with the
# case list, in the same change.
# [CHECKERS] U2c-2: +2, the two OPTIONAL decline rows (k = 26 and k = 20,
# in-process under the row's own bound; product_check.c's optdecline_row).
# [CHECKERS] U2c-3: reverse lines are no longer gated on priming (14 NOTEs
# turned PASS and 6 new NOTEs, net -8: r161 CHECKS-6), the three @from
# machines per case (search, match-here, retry from every nonzero start
# position vs libpcre2 startoffset), one "facts" line per case (the
# machine-fact record and the start-index column) and the five COUNT rows
# (the projection pin, the priming row's cap and cells boundaries).
# Sabotage S3839-S3844 red here.
# [CHECKERS] r161 fixes (lane u2c3fix): 528/41 -> 543/51. +12 PASS +10 NOTE
# from the two `\G` cases (SIMULATE-3: `\Gc(?=ab)` 10 PASS, 1 NOTE (no
# reverse machine); `\G(?<=ab)c` 2 PASS, 9 NOTE (no positive subject, no
# reverse machine, the consumed+`\G` @from shape not driven)); +3 PASS rows:
# the priming-decline row (IDENTITY-1), the walk-table WORK count row
# (COMPLEXITY-3) and the CPU ratio row (COMPLEXITY-2). The behavioural facts
# lines (CHECKS-2/SIMULATE-2) and the scan-edge pass (CHECKS-1) changed what
# existing lines check, not their number. Sabotage S3904-S3913 red here.
# [CHECKERS] U2d (on its own base, 528/41 -> 675/51): +147 PASS / +10 NOTE: two machine lines per case, the
# reverse scan from every nonzero end through the RESOLVE twin
# (`reverse@from`) and find-all (search + reverse@from + notempty retry,
# libpcre2's pcre2demo iteration), both NOTE where there is no reverse
# machine; four new cases (`(?<=ba)c|ba[cd]`, `(?<=ab)c+`, `(?<!foo)bar`,
# `(?<=ab{3})b*`); three reverse COUNT rows (`(?<=ab{64})b*` exact, the
# reverse cap's binding point n = 250 exact, n = 260 refuses at the
# reverse build). Sabotage S3864-S3873 red here.
# The merge of the two (lane u2dfix): 543/51 -> 690/65: U2d's +147 PASS
# and +10 NOTE, plus 4 NOTEs on r161's two `\G` cases (each has no reverse
# machine, so reverse@from and find-all are NOTEs). `(?<!foo)bar`'s
# alphabet is `fobar` (exhaustive to length 6, reaching `foobar`, where
# r161's behavioural `primed` reads the column move).
# [CHECKERS] r162 fixes (lane u2dfix): 690/65 -> 704/65: +13 PASS from the
# CHECKS-1 witness `(?<=ba)d|ba[cd]|(?<=xy)e|xy[ef]` (red under both
# partition plants), +1 the k-alternated family's refusal row
# (COMPLEXITY-1); r161's CPU ratio row became the READ ratio row (an
# operation count, same one line). The phase-closure clause (SIMULATE-1/
# CHECKS-5) changed what the facts lines check, not their number.
# [CHECKERS] U2e (lane u2e): +4 PASS: the UTF-8 checker gate's CK_UTF8 cases
# (a checker built under -e utf8 through the wrap's gate NONE), each one
# `utf8-search@from` line from every character boundary. Merged onto u2dfix
# (lane u2efix): 704 + 4 = 708 PASS; the collide pass runs no CK_UTF8 case.
# [r163 R-3] (lane u2c2fix2) +1, the one-state-cap optional decline line
# (the emptied view; u2efix: the column emptied too): 708 -> 709.
# [CHECKERS] r164 fixes (lane u2efix): 709/65 -> 724/66: +1 the nullable
# CK_UTF8 case `(?<=éé)x?` (R-13, S3893's witness), +13 the case `z(?=ab)`
# (R-1: a primed reverse machine, row 0 dead), +1 the never-match proof's
# line (R-1, against libpcre2's positives; reach floor 6 of 12); +1 NOTE the
# accept-uniform line, a NOTE until U2e-2 brings its witness (R-15).
# K174 (lane u2e2b1): 724/66 -> 746/71: the two K174 cases as pins,
# `ab(?=cd)$|abcd` (+13 PASS; +1 NOTE: its reverse column is primed with no
# answer moved, the sampling rule's over-approximation NOTE) and
# `x(?=y{300})` with its 301-byte extra subject (+9 PASS, +4 NOTE).
# U2e-2 R4 (u2e2b1): 746 -> 748: the reach agreement line, and the CK_UTF8
# case `(?<=\xc3\xa9)c` (2 bytes, 1 character; S3995/S3996's witness).
# U2e-2 R8 (u2e2b1): 748/71 -> 791/80: the four chain-bearing / counted
# lookbehind cases (r168 B1), 43 PASS and 9 NOTE (three always-reject
# match-here/retry/marked lines each on the three cases with one positive).
# r170 CHECKSNEW-7 (u2e2b1fix): +1, the named "extra subjects" line: 792.
# r174 GENERAL-1 (u2e2b5fix): +13, the edge-only distance case `(?<![\s\S]{2})c+`: 805 (the
# simulator's reverse walk no longer models the deleted floor, GENERAL-2: no count moved).
# U2e-2 (j) (u2e2b6): 805/80 -> 819/79: `abcd\b|ab(?=cd)` (+13 PASS) and the
# accept-uniform NOTE turned into its `> 0` PASS pin (+1 PASS, -1 NOTE).
# r175 CHECKS-2 (u2e2b6fix): 819 -> 833: the edge-arm case `(?<!ab)c\b` (+13)
# and the uniformity pin split into its adist and edge arms (+1 PASS).
# K178 (k178fix): 833/79 -> 843/82: the never-match proof's negative control
# `(?<=ab)(?<!a)c` (+10 PASS, +3 NOTE).
# U3 step 1 R1 (u3s1, ruling R-5): 843 -> 844: R1's effect count row
# `xy(?:(?<=xy)){1000}z` (the walk-work row re-witnessed beside it).
# U3 step 3d-A (u3ba): 844 -> 845: the window premise's pair-walk row (r201 A-5).
# s3909tri: +1 (the 8-node count row); s3904fix: +1 (the 16 vs 32 distinct-node
# READ ratio row, S3904's witness): 847.
# U3 3d-B R-2 (u3bb): 847/82 -> 894/91: F-4's four fact-FAILS rows, the
# `s0-fresh` letter's control (+46 PASS, +9 NOTE), and the letter's line (+1).
# r208 FACT-3 (u3bbfix): the budget-exit case (`(?<=[^a]{7})aYZQW|...`, its
# s0-fresh walk declined by its bound): 894/91 -> 896/106 (+2 PASS, +15 NOTE:
# its machines' no-positive-subject notes; the s0-fresh line gains a count).
PRODUCT_CHECK_PASS=896
PRODUCT_CHECK_NOTE=106
# r162 CHECKS-2 the COLLIDE pass (`product_check collide`): the answer cases
# again with every product state hashed to one slot (src/ir/dfa.c's
# test-only `Dfa.hash_collide`), so intern's KEY COMPARE alone keeps ADMIT
# and RESOLVE states apart: the phase compare's only net (S3934). Its own
# pins (no count, decline or read rows: 704 - 15 = 689 PASS; +1 r163's
# one-state-cap line, which the collide pass also prints (u2efix): 690;
# r164 (u2efix): +13 `z(?=ab)`, +1 the never-match line = 704, +1 NOTE the
# accept-uniform line = 66).
# K174 (u2e2b1): the two cases again, 704/66 -> 726/71.
# U2e-2 R4 (u2e2b1): 726 -> 727, the reach agreement line (floor 0: the
# collide pass runs no CK_UTF8 case).
# U2e-2 R8 (u2e2b1): the four cases again, 727/71 -> 770/80.
# r170 CHECKSNEW-7 (u2e2b1fix): +1, the "extra subjects" line: 771.
# r174 GENERAL-1 (u2e2b5fix): +13, the edge-only case again: 784.
# U2e-2 (j) (u2e2b6): the (j) case again and the pin: 784/80 -> 798/79.
# r175 CHECKS-2 (u2e2b6fix): the edge-arm case again and the split pin: 812.
# K178 (k178fix): the control case again: 812/79 -> 822/82.
# U3 step 3d-A (u3ba): +1, the "window premise" line (the pair walk's premise
# check, tests/core/product_check.c): 823.
# U3 3d-B R-2 (u3bb): the four control cases again and the `s0-fresh` line
# (floor 31 hold: no CK_UTF8 case here): 823/82 -> 870/91.
# r208 FACT-3 (u3bbfix): the budget-exit case again: 870/91 -> 872/106.
PRODUCT_CHECK_COLLIDE_PASS=872
PRODUCT_CHECK_COLLIDE_NOTE=106
# The inconclusive count (reference calls libpcre2 could not answer, summed
# over every PASS/NOTE line) is pinned too (r155 FIXES-2): a line with
# inconclusive subjects stays a PASS while one positive remains, so only a
# pin shows a population quietly turning inconclusive. Today 0.
PRODUCT_CHECK_INC=0
# The decline row bounds its OWN child (tests/lib/heapcap.h, growth_driver's
# mechanism): RLIMIT_DATA, or under AddressSanitizer a live-heap budget built
# with the same flags run_growth.sh gives its ASan driver (r155 FIXES-1), so
# the row RUNS, and is a PASS, on every build; the pins do not move.
PC_CAPFLAGS=""
case "${SANFLAGS:-}" in
    *-fsanitize=address*) PC_CAPFLAGS="-DGROWTH_HEAPCAP -Wl,--wrap=malloc -Wl,--wrap=calloc -Wl,--wrap=realloc -Wl,--wrap=free" ;;
esac
BINX="$WORKDIR/product_check"
if ! unit_build "$BINX" "$SCRIPT_DIR/product_check.c" -ldl $PC_CAPFLAGS; then
    echo "core: FAILED TO BUILD product_check.c" >&2
    exit 1
fi
OUTX="$WORKDIR/product_check.out"
# Held under `ulimit -v` (r153 lesson 1: an in-process growth family is
# bounded by the process, never by the box). The decline row
# (CHARGE-UNTESTED's pin) does NOT depend on it: it runs in a forked child
# under the child's own 2 GB bound (product_check.c's decline_row, r154
# DECLINE-ROW, r155 FIXES-1), so its K7-vs-allocation-failure verdict holds
# under every sanitizer build, where this ulimit is dropped (a sanitizer's
# shadow reservation is refused by a virtual-memory limit).
(
    if [ -z "${SANFLAGS:-}" ]; then ulimit -v 2000000; fi
    exec "$TIMEOUT_BIN" 900 "$BINX"
) 2>&1 | tee "$OUTX"
binx_rc="${PIPESTATUS[0]}"
if [ "$binx_rc" -eq 77 ]; then
    echo "SKIP: product_check: libpcre2-8-0 absent (not a pass)"
elif [ "$binx_rc" -eq 0 ] && [ "$(grep -c '^PASS' "$OUTX")" -eq "$PRODUCT_CHECK_PASS" ] &&
     [ "$(grep -c '^NOTE' "$OUTX")" -eq "$PRODUCT_CHECK_NOTE" ] &&
     [ "$(awk '/^(PASS|NOTE):/ && match($0, /[0-9]+ inconclusive\)?$/) { n += substr($0, RSTART) + 0 } END { print n + 0 }' "$OUTX")" -eq "$PRODUCT_CHECK_INC" ]; then
    ok "product_check: $(grep -c '^PASS' "$OUTX") sub-checks green, $(grep -c '^NOTE' "$OUTX") notes, $PRODUCT_CHECK_INC inconclusive (all pinned)"
else
    bad "product_check: rc $binx_rc, $(grep -c '^PASS' "$OUTX") passed (pinned $PRODUCT_CHECK_PASS), $(grep -c '^NOTE' "$OUTX") notes (pinned $PRODUCT_CHECK_NOTE), inconclusive pinned $PRODUCT_CHECK_INC, $(grep -c '^FAIL' "$OUTX") failed — see above"
fi
if [ "$binx_rc" -ne 77 ]; then
    OUTC="$WORKDIR/product_check_collide.out"
    (
        if [ -z "${SANFLAGS:-}" ]; then ulimit -v 2000000; fi
        exec "$TIMEOUT_BIN" 900 "$BINX" collide
    ) 2>&1 | tee "$OUTC"
    binc_rc="${PIPESTATUS[0]}"
    if [ "$binc_rc" -eq 0 ] && [ "$(grep -c '^PASS' "$OUTC")" -eq "$PRODUCT_CHECK_COLLIDE_PASS" ] &&
       [ "$(grep -c '^NOTE' "$OUTC")" -eq "$PRODUCT_CHECK_COLLIDE_NOTE" ]; then
        ok "product_check collide: $(grep -c '^PASS' "$OUTC") sub-checks green, $(grep -c '^NOTE' "$OUTC") notes (pinned)"
    else
        bad "product_check collide: rc $binc_rc, $(grep -c '^PASS' "$OUTC") passed (pinned $PRODUCT_CHECK_COLLIDE_PASS), $(grep -c '^NOTE' "$OUTC") notes (pinned $PRODUCT_CHECK_COLLIDE_NOTE), $(grep -c '^FAIL' "$OUTC") failed — see above"
    fi
fi

# ---------------------------------------------------------------------------
# [REVW.2] wave 2, EP2 step 10 / lens 1 X8 — `pcrec_sb_stampf`/`pcrec_sb_stampwf`/
# `pcrec_sb_stamp_str`, the artifact-stamp primitives. UNLIKE `pcrec_sb_fragf` above,
# every byte these write lands in the emitted `.c`, so the four byte-identity
# gates DO see a defect in them; what this check adds is WHICH PROPERTY broke
# and the width x name-length space the shipped call sites (two widths, one
# two-byte prefix) never reach. See the check's own header for the argument
# and the four-plant failing-direction transcript.
# ---------------------------------------------------------------------------
BIN3="$WORKDIR/sb_stamp_check"
if ! unit_build "$BIN3" "$SCRIPT_DIR/sb_stamp_check.c"; then
    echo "core: FAILED TO BUILD sb_stamp_check.c" >&2
    exit 1
fi
OUT3="$WORKDIR/sb_stamp_check.out"
"$TIMEOUT_BIN" 900 "$BIN3" | tee "$OUT3"
bin3_rc="${PIPESTATUS[0]}"   # a pipeline's own $? is tee's, never $BIN3's
if [ "$bin3_rc" -eq 0 ]; then
    ok "sb_stamp_check: $(grep -c '^PASS' "$OUT3") sub-checks green"
else
    bad "sb_stamp_check: $(grep -c '^FAIL' "$OUT3") sub-check(s) failed — see above"
fi

# ---------------------------------------------------------------------------
# [REL-1.11] the library's own --features lever, pcrec_options.features.
# Four spec cases (NULL/all/std1/an unknown name) plus the D19 per-call-not-
# global claim (interleaved calls with no install/restore between them). See
# the check's own header for why this directory, not tests/spec_mod0/ (which
# runs the CLI as a black box and cannot exercise a library struct field).
# ---------------------------------------------------------------------------
BIN4="$WORKDIR/features_opt_check"
if ! unit_build "$BIN4" "$SCRIPT_DIR/features_opt_check.c"; then
    echo "core: FAILED TO BUILD features_opt_check.c" >&2
    exit 1
fi
OUT4="$WORKDIR/features_opt_check.out"
"$TIMEOUT_BIN" 900 "$BIN4" | tee "$OUT4"
bin4_rc="${PIPESTATUS[0]}"   # a pipeline's own $? is tee's, never $BIN4's
if [ "$bin4_rc" -eq 0 ]; then
    ok "features_opt_check: $(grep -c '^PASS' "$OUT4") sub-checks green"
else
    bad "features_opt_check: $(grep -c '^FAIL' "$OUT4") sub-check(s) failed — see above"
fi

# ---------------------------------------------------------------------------
# [CHOICE-TIES] a fact that reads the machines is asked only once they are built
# (the seals E4 and E5, src/facts/facts.h); run_asked_check.c's header.
# ---------------------------------------------------------------------------
BINRA="$WORKDIR/run_asked_check"
if ! unit_build "$BINRA" "$SCRIPT_DIR/run_asked_check.c"; then
    echo "core: FAILED TO BUILD run_asked_check.c" >&2
    exit 1
fi
OUTRA="$WORKDIR/run_asked_check.out"
"$TIMEOUT_BIN" 900 "$BINRA" | tee "$OUTRA"
binra_rc="${PIPESTATUS[0]}"   # a pipeline's own $? is tee's, never $BINRA's
if [ "$binra_rc" -eq 0 ] && [ "$(grep -c '^PASS' "$OUTRA")" -eq 9 ]; then
    ok "run_asked_check: 9 sub-checks green"
else
    bad "run_asked_check: rc $binra_rc, $(grep -c '^PASS' "$OUTRA") of 9 sub-checks green — see above"
fi

# ---------------------------------------------------------------------------
# [CHECKERS] U7a, U7d the refusal text of every cell of src/ir/dfa.c's
# `decline_kinds[]`, whole (decline_refusal_check.c's header). The check
# includes dfa.c and reads the table, so a row or a route with no case is red.
# Sabotage S4924, S4926.
# ---------------------------------------------------------------------------
BINDR="$WORKDIR/decline_refusal_check"
if ! unit_build "$BINDR" "$SCRIPT_DIR/decline_refusal_check.c"; then
    echo "core: FAILED TO BUILD decline_refusal_check.c" >&2
    exit 1
fi
OUTDR="$WORKDIR/decline_refusal_check.out"
"$TIMEOUT_BIN" 900 "$BINDR" | tee "$OUTDR"
bindr_rc="${PIPESTATUS[0]}"   # a pipeline's own $? is tee's, never $BINDR's
dr_audit="$(sed -n 's/^AUDIT //p' "$OUTDR")"
if [ "$bindr_rc" -eq 0 ] && [ "$(grep -c '^PASS' "$OUTDR")" -eq 26 ] && [ "$dr_audit" = "rows=11 cells=34" ]; then
    ok "decline_refusal_check: 26 texts, every cell of the decline table ($dr_audit)"
else
    bad "decline_refusal_check: rc $bindr_rc, $(grep -c '^PASS' "$OUTDR") of 26 texts as expected; audit '$dr_audit', want 'rows=11 cells=34'"
fi

# ---------------------------------------------------------------------------
# [VAR] M1 — the expansion grammar (src/core/varexp.c), checked below any
# artifact and below any match. See varexp_check.c's own header for what is
# and is NOT covered here: the grammar is, and the EVALUATOR is not, because
# evaluation needs the caller's environment and so lives in emitted C
# (tests/vars/ carries its oracle).
# ---------------------------------------------------------------------------
BIN5="$WORKDIR/varexp_check"
if ! unit_build "$BIN5" "$SCRIPT_DIR/varexp_check.c"; then
    echo "core: FAILED TO BUILD varexp_check.c" >&2
    exit 1
fi
OUT5="$WORKDIR/varexp_check.out"
"$TIMEOUT_BIN" 900 "$BIN5" | tee "$OUT5"
bin5_rc="${PIPESTATUS[0]}"   # a pipeline's own $? is tee's, never $BIN5's
if [ "$bin5_rc" -eq 0 ]; then
    ok "varexp_check: $(grep -c '^PASS' "$OUT5") sub-checks green"
else
    bad "varexp_check: $(grep -c '^FAIL' "$OUT5") sub-check(s) failed — see above"
fi

# ---------------------------------------------------------------------------
# [FLAG-ACCESS] the option word's reader census as a gate: no raw read of
# `pcrec_options.flags` under src/ cli/ lib/ outside the accessors' own
# block in src/core/internal.h. A source scan, so it needs no build. See
# flag_access_check.py's header for the independent control (self-test
# fixtures + two population floors).
# ---------------------------------------------------------------------------
OUT6="$WORKDIR/flag_access_check.out"
python3 -I "$SCRIPT_DIR/flag_access_check.py" "$ROOT_DIR" | tee "$OUT6"
bin6_rc="${PIPESTATUS[0]}"
if [ "$bin6_rc" -eq 0 ]; then
    ok "flag_access_check: $(tail -1 "$OUT6" | sed "s/^PASS: flag_access_check: //")"
else
    bad "flag_access_check: $(grep -c '^FAIL' "$OUT6") finding(s) — see above"
fi

# ---------------------------------------------------------------------------
# K226's class: a file call's failure is asked "not there, or not known?". A
# source scan, no build; what the answers do is test-alloc's.
# ---------------------------------------------------------------------------
OUTFC="$WORKDIR/file_calls_check.out"
if python3 -I "$SCRIPT_DIR/file_calls_check.py" "$ROOT_DIR" >"$OUTFC"; then
    ok "$(sed 's/^PASS: //' "$OUTFC")"
else
    cat "$OUTFC"
    bad "file_calls_check: $(grep -c '^FAIL' "$OUTFC") finding(s) — see above"
fi

# ---------------------------------------------------------------------------
# K250: analyze/ links none of libpcrec, so it has an allocator of its own, and
# no allocation is made beside it. A source scan; what a failure then does is
# tests/findings/analyzer_alloc.py's.
# ---------------------------------------------------------------------------
OUTAC="$WORKDIR/alloc_calls_check.out"
if python3 -I "$SCRIPT_DIR/alloc_calls_check.py" "$ROOT_DIR" >"$OUTAC"; then
    ok "$(sed 's/^PASS: //' "$OUTAC")"
else
    cat "$OUTAC"
    bad "alloc_calls_check: $(grep -c '^FAIL' "$OUTAC") finding(s) — see above"
fi

# ---------------------------------------------------------------------------
# [K155] no heap builder on the compile path: every compile-path StrBuf is a
# scratch (arena) builder, every private Arena and raw heap call is on the
# allowlist with its reason, and every Job StrBuf is freed by job_cleanup.
# A source scan, no build; its independent control is alloc_check.c's
# stranded-heap property (test-alloc). See scratch_builder_check.py's header.
# ---------------------------------------------------------------------------
OUT6B="$WORKDIR/scratch_builder_check.out"
python3 -I "$SCRIPT_DIR/scratch_builder_check.py" "$ROOT_DIR" | tee "$OUT6B"
bin6b_rc="${PIPESTATUS[0]}"
if [ "$bin6b_rc" -eq 0 ]; then
    ok "scratch_builder_check: $(tail -1 "$OUT6B" | sed "s/^PASS: scratch_builder_check: //")"
else
    bad "scratch_builder_check: $(grep -c '^FAIL' "$OUT6B") finding(s) — see above"
fi

# ---------------------------------------------------------------------------
# [KNOW-SRC] K0 the knowledge module's DEPENDENCY RULE (S989): the parts
# (src/core/ksrc.c/.h) include libc + core/ksrc.h only and their object calls
# nothing `pcrec_`. A text scan and a standalone compile + `nm -u`, with a
# planted-include control; see ksrc_deps_check.sh's header.
# ---------------------------------------------------------------------------
OUT7="$WORKDIR/ksrc_deps_check.out"
mkdir -p "$WORKDIR/ksrc"
CC="$CC" bash "$SCRIPT_DIR/ksrc_deps_check.sh" "$ROOT_DIR" "$WORKDIR/ksrc" | tee "$OUT7"
bin7_rc="${PIPESTATUS[0]}"
if [ "$bin7_rc" -eq 0 ]; then
    ok "ksrc_deps_check: $(grep -c '^PASS' "$OUT7") sub-checks green"
else
    bad "ksrc_deps_check: $(grep -c '^FAIL' "$OUT7") sub-check(s) failed — see above"
fi

# ---------------------------------------------------------------------------
# [DATA-PLAN] A1 THE UCD WALL (S3575-S3579): one module (src/parse/
# ucd_tables.c) understands the Unicode tables' storage format; no other file
# names the generated file or its symbols. Text scan + a planted-include
# control + a population floor; see ucd_wall_check.sh's header.
# ---------------------------------------------------------------------------
OUT9="$WORKDIR/ucd_wall_check.out"
mkdir -p "$WORKDIR/ucdwall"
bash "$SCRIPT_DIR/ucd_wall_check.sh" "$ROOT_DIR" "$WORKDIR/ucdwall" | tee "$OUT9"
bin9_rc="${PIPESTATUS[0]}"
if [ "$bin9_rc" -eq 0 ]; then
    ok "ucd_wall_check: $(grep -c '^PASS' "$OUT9") sub-checks green"
else
    bad "ucd_wall_check: $(grep -c '^FAIL' "$OUT9") sub-check(s) failed — see above"
fi

# ---------------------------------------------------------------------------
# [INLINE-C] stage 1a THE PER-KIND ATTRIBUTE ROW IS COMPLETE (no mech row: a
# missing row is a compile error, so it is checked by compiling plants): the
# AKind/KIND_ROW census as text, a live-tree control, and four plants (a new
# kind, a deleted row, swapped rows, a duplicated row) that must each FAIL to
# compile. One -fsyntax-only per arm; see kindrow_check.sh's header.
# ---------------------------------------------------------------------------
OUT8="$WORKDIR/kindrow_check.out"
mkdir -p "$WORKDIR/kindrow"
CC="$CC" bash "$SCRIPT_DIR/kindrow_check.sh" "$ROOT_DIR" "$WORKDIR/kindrow" | tee "$OUT8"
bin8_rc="${PIPESTATUS[0]}"
if [ "$bin8_rc" -eq 0 ]; then
    ok "kindrow_check: $(grep -c '^PASS' "$OUT8") sub-checks green"
else
    bad "kindrow_check: $(grep -c '^FAIL' "$OUT8") sub-check(s) failed — see above"
fi

# ---------------------------------------------------------------------------
# [CHECKERS] U2e THE `product` ROW (checkers.md U2e As-built; its test-only
# lever until U3 step 4, the default since): a lookaround whose body the
# row admits (`pcrec_look_product_body_ok`) takes the `product` row, whose
# mask is the node's engine slot's ONE home since U2e-2 (f) deleted the
# `product-unemitted` decline: the product machine is the engine (`dfa`); a
# body outside the admission takes the fallback row (its own VM reason). Read
# off the artifact's RX_ENGINE / RX_ENGINE_WHY, one compile per row. The
# expectations are stated here from checkers.md 6.1, not read from the row.
# (f)'s island row, `(?<=ab)\bc` -e utf8 --ucp refused naming the island's
# exclusion, is the island-exclusion section below (R10).
# ---------------------------------------------------------------------------
HARN="${PCREC_HARNESS:-$(dirname "${PCREC:-$ROOT_DIR/build/pcrec}")/pcrec-harness}"
lever_rows=0
while read -r lpat lwant; do   # PATTERN WANT (no pattern holds a space)
    [ -n "$lpat" ] || continue
    ld="$WORKDIR/lever$lever_rows"; mkdir -p "$ld"
    if ! "$HARN" --features lookaround,assertions,atomic-groups \
            -p rx -o "$ld/g.c" --pattern "$lpat" 2>"$ld/err"; then
        bad "lever row: $lpat did not compile: $(head -1 "$ld/err")"; continue
    fi
    leng="$(sed -n 's/^#define RX_ENGINE "\(.*\)"$/\1/p' "$ld/g.h" "$ld/g.c" | head -1)"
    lwhy="$(sed -n 's/^#define RX_ENGINE_WHY "\(.*\)"$/\1/p' "$ld/g.h" "$ld/g.c" | head -1)"
    lgot="${leng:-?}"
    if [ "$lgot" = "$lwant" ]; then lever_rows=$((lever_rows + 1))
    else bad "lever row: $lpat answers $lgot (engine $leng, why '$lwhy'), want $lwant"; fi
done <<'LEVER_ROWS'
(?<=ab)c dfa
x(?!a{2,3}) dfa
(?=ab|c)a dfa
(?<=[^a]{2})x dfa
(?<=a|^)b vm
x(?=a+) vm
(?=(?>ab))a vm
(?=a\b)a vm
(?<=a(?=b))b vm
(?<=a)b dfa
LEVER_ROWS
[ "$lever_rows" -eq 10 ] && ok "lever row: 10 lookarounds take the row 6.1 says by default (4 product, the DFA's product machine; 5 fallback; 1 ctx-node)"
# [CHECKERS] U2e-2 R2 (checkers.md (e), gate item 6): the shapes the
# `attempt-look` admission row declines (a start anchor outside every
# lookaround body beside a `product` lookbehind) and the sibling WHY class
# compile BYTE-IDENTICAL under the default and under the row's deny
# `-fno-long-lookaround-dfa` (artifact, stderr and rc, under --engine=auto
# and --engine=dfa): the declined shape's stamps are today's (r133 SEEDS-3).
# K190 (review r232, lane u3fix): the ONE exception is the NAME, where the
# default and the deny exclude DIFFERENT nodes: under the deny every
# lookaround is VM-only and the earliest is named; by default a lookaround
# the product hosts is never named, so the earliest node the DFA really
# excludes is (`\K`, an unbounded lookahead, or in the attempt form the
# product LOOKBEHIND after a hosted lookahead). Those rows name the node and
# offset the default must give (`NODE@OFFSET`; `-` = the deny's, byte for
# byte); their artifacts are compared without the WHY lines (`RX_ENGINE_WHY`, `.engine_why`), and
# `--engine=dfa`'s refusal must name that node. Two checker-free
# start-anchored controls (`^abc`, `\Gab`: RX_ENGINE "dfa").
# Both arms compile under `-fno-one-pass-caret`: by default `(?<=ab)c|^d` is
# searched in one pass, where the product is hosted (tuning.md §2.64).
attempt_same=0
while read -r apat awant areason; do   # areason: a moved row's one-line why (R-1), not read
    [ -n "$apat" ] || continue
    for aeng in auto dfa; do
        ad="$WORKDIR/attlook$attempt_same"; mkdir -p "$ad/off" "$ad/on"
        "$HARN" -fno-one-pass-caret -fno-long-lookaround-dfa \
            --features lookaround,assertions,modifiers,match-start-reset,atomic-groups \
            --engine=$aeng -p rx -o "$ad/off/g.c" --pattern "$apat" >"$ad/off.err" 2>&1; aoff=$?
        "$HARN" -fno-one-pass-caret --features lookaround,assertions,modifiers,match-start-reset,atomic-groups \
            --engine=$aeng -p rx -o "$ad/on/g.c" --pattern "$apat" >"$ad/on.err" 2>&1; aon=$?
        if [ "$awant" = - ]; then
            if [ "$aoff" = "$aon" ] && cmp -s "$ad/off.err" "$ad/on.err" &&
               { [ "$aoff" != 0 ] || { cmp -s "$ad/off/g.c" "$ad/on/g.c" && cmp -s "$ad/off/g.h" "$ad/on/g.h"; }; }; then
                attempt_same=$((attempt_same + 1))
            else
                bad "attempt-look: $apat --engine=$aeng moves between the default and the deny (rc $aoff -> $aon)"
            fi
            continue
        fi
        anode="${awant%@*}" aat="${awant##*@}"
        if [ "$aoff" != "$aon" ]; then
            bad "attempt-look K190: $apat --engine=$aeng rc moves between the default and the deny ($aoff -> $aon)"
        elif [ "$aon" != 0 ]; then
            if grep -qF "$anode requires the VM engine, which --engine=dfa excludes (pattern offset $aat)" "$ad/on.err"; then
                attempt_same=$((attempt_same + 1))
            else
                bad "attempt-look K190: $apat --engine=$aeng refusal does not name $anode at $aat: $(head -1 "$ad/on.err")"
            fi
        else
            awhy="$(sed -n 's/^#define RX_ENGINE_WHY "\(.*\)"$/\1/p' "$ad/on/g.h" "$ad/on/g.c" | head -1 | sed 's/\\\\/\\/g; s/\\?/?/g')"
            if [ "$awhy" = "$anode at pattern offset $aat" ] &&
               cmp -s <(sed '/^#define RX_ENGINE_WHY /d; /^ *\.engine_why = /d' "$ad/off/g.c") <(sed '/^#define RX_ENGINE_WHY /d; /^ *\.engine_why = /d' "$ad/on/g.c") &&
               cmp -s <(sed '/^#define RX_ENGINE_WHY /d; /^ *\.engine_why = /d' "$ad/off/g.h") <(sed '/^#define RX_ENGINE_WHY /d; /^ *\.engine_why = /d' "$ad/on/g.h"); then
                attempt_same=$((attempt_same + 1))
            else
                bad "attempt-look K190: $apat --engine=$aeng: default WHY '$awhy' (want '$anode at pattern offset $aat'), or the artifact moved beyond that line"
            fi
        fi
    done
done <<'ATTEMPT_ROWS'
\G(?<=ab)c -
(?<=ab)c|^d -
^(?<=ab)c -
^(?=ab)a(?<=ab) (?<=...)@8 the hosted (?=ab) is not an excluder (^(?=ab)ab compiles --engine=dfa); the attempt-form lookbehind is
^(?<=ab)c(?<=bc) -
^(a)(?<=ab)c -
(?m)^(?<=a\n)b -
(?<=ab)c\K \K@8 the hosted (?<=ab) is not an excluder ((?<=ab)c compiles --engine=dfa); \K is
(?<=ab)c(?=d+) (?=...)@8 the hosted (?<=ab) is not an excluder; the unbounded (?=d+) is VM-only (c(?=d+) is refused under --engine=dfa)
^abc -
\Gab -
ATTEMPT_ROWS
[ "$attempt_same" -eq 22 ] && ok "attempt-look: 11 shapes x 2 engines byte-identical by default and under the deny but the K190 name (R2; 3 rows name the node the DFA really excludes)"
# [CHECKERS] U2e-2 R5 (checkers.md (g), (a)): THE DECLINE SETS, read off
# the artifact by default (the lever's rows until U3 step 4; the product
# route open since (f)): a row's
# FORBIDDEN form must not be the artifact's LOCATE (`RX_DFA_SCAN`), and the
# marked build's swap (`revend_dist`, the tagged form's local) must be absent
# where `want` is 0. Rows: `landmark` (a primed adfa, the build gate);
# rev-end's `primed` member (a lookahead-only product); the marked build's
# erasure conjunct (`ab(?=cd)[cd\n]+$`, the COMPOSED plant's witness, S3999;
# and, since u2e2b6 deleted rev-end's `resolves` member (r174 GENERAL-4), a
# LOOKBEHIND product takes rev-end and the conjunct alone keeps the erased
# marked build out: `(?<=ab)c\s*$`, `=rev-end` with no `revend_dist`). Controls: an unprimed landmark-walk
# artifact keeps its row, and a DENIED (the lever plus `-fno-long-lookaround-
# dfa`, today's default; U3 step 2) erased `tagged` artifact keeps its swap
# (the conjunct accepts the erasure it replaces). Each forbidden row is
# reached on the tree before R5 (u2e2b1 report). The UNANCHORED `[a-z]+@(?<=ab@)x`
# is S3998's own witness ([U3-CHECKDEBT] 3, r195 RESPELLED-2): the `$` row's
# artifact is IDENTICAL under S3998's plant, this one moves to landmark-walk; r198 WITNESS-5
# dropped that `$` row from this table (it witnessed nothing here and inflated the count).
dsets=0
while read -r dlever dpat dnot dwant; do
    [ -n "$dpat" ] || continue
    dd="$WORKDIR/dset$dsets"; mkdir -p "$dd"
    case "$dlever" in (lever) dl="" ;;
                      (denied) dl="-fno-long-lookaround-dfa" ;; esac
    # shellcheck disable=SC2086
    if ! "$HARN" $dl --features lookaround,assertions,classes -p rx -o "$dd/g.c" \
            --pattern "$dpat" 2>"$dd/err"; then
        bad "decline set: $dpat did not compile: $(head -1 "$dd/err")"; continue
    fi
    dscan="$(sed -n 's/^#define RX_DFA_SCAN "\(.*\)"$/\1/p' "$dd/g.h" "$dd/g.c" | head -1)"
    ddist="$(grep -c revend_dist "$dd/g.c")"
    case "$dnot" in (=*) dok=$([ "$dscan" = "${dnot#=}" ] && echo 1) ;;
                    (*)  dok=$([ "$dscan" != "$dnot" ] && echo 1) ;; esac
    if [ -n "$dok" ] && { [ "$dwant" = any ] || { [ "$dwant" = 0 ] && [ "$ddist" -eq 0 ]; } ||
                          { [ "$dwant" = some ] && [ "$ddist" -gt 0 ]; }; }; then
        dsets=$((dsets + 1))
    else
        bad "decline set: $dpat ($dlever) LOCATE '$dscan' (rule '$dnot'), revend_dist $ddist (want $dwant)"
    fi
done <<'DSET_ROWS'
lever [a-z]+@(?<=ab@)x landmark-walk any
lever x(?=a\n)a$ rev-end any
lever ab(?=cd)[cd\n]+$ - 0
lever x(?=ab)[ab\n]+$ - 0
lever [a-z]+@(?=x\n)x$ =landmark-walk any
lever (?<=ab)c\s*$ =rev-end 0
denied (?<=ab)c\s*$ =rev-end some
DSET_ROWS
[ "$dsets" -eq 7 ] && ok "decline sets: 4 product rows decline their form by default, a lookbehind product takes rev-end without the erased swap, 2 controls keep theirs (R5, GENERAL-4)"
# [CHECKERS] U2e-2 R10 (checkers.md (e2), r168 A1): THE ISLAND's PRODUCT
# EXCLUSION. Under the lever (the product route open since (f)) a
# product lookaround beside the Unicode word set is REFUSED by the island's
# own exclusion row (without it the compile reaches the char-stepped island,
# whose machines ERASE the lookaround: `ab c` -> match 3 4, libpcre2
# nomatch, E-13); under the lever plus the row's deny (today's default, U3
# step 2) the shape keeps today's refusal; a set with no product node keeps
# the island (`char-step`).
islx=0
ild="$WORKDIR/islx"; mkdir -p "$ild"
if ! "$HARN" --features all -e utf8 --ucp \
        -p rx -o "$ild/a.c" --pattern '(?<=ab)\bc' 2>"$ild/a.err" &&
   grep -q 'a lookaround beside a word boundary over the Unicode word set is not supported yet' "$ild/a.err"; then
    islx=$((islx + 1))
else
    bad "island exclusion: (?<=ab)\\bc -e utf8 --ucp by default is not refused by the exclusion: $(head -1 "$ild/a.err") $(grep -h 'RX_DFA_SCAN ' "$ild/a.c" "$ild/a.h" 2>/dev/null)"
fi
if ! "$HARN" -fno-long-lookaround-dfa --features all -e utf8 --ucp \
        -p rx -o "$ild/b.c" --pattern '(?<=ab)\bc' 2>"$ild/b.err" &&
   grep -q 'needs the character-stepped DFA, and (?<=...) at pattern offset 0 needs the VM engine' "$ild/b.err"; then
    islx=$((islx + 1))
else
    bad "island exclusion: the denied (today's default) refusal of (?<=ab)\\bc -e utf8 --ucp moved: $(head -1 "$ild/b.err")"
fi
if "$HARN" --features all -e utf8 --ucp \
        -p rx -o "$ild/c.c" --pattern 'a\bc' 2>"$ild/c.err" &&
   grep -q '^#define RX_DFA_SCAN "char-step"$' "$ild/c.h" "$ild/c.c"; then
    islx=$((islx + 1))
else
    bad "island exclusion: a\\bc -e utf8 --ucp by default left the island: $(head -1 "$ild/c.err")"
fi
[ "$islx" -eq 3 ] && ok "island exclusion: a product lookaround beside the Unicode word set refused by default, the deny's refusal and a product-free island unchanged (R10)"
# [CHECKERS] U3 step 2 (checkers.md, r194 F6/F7) and step 4a (the flip): the
# row's DENY, its DEFAULT, and its `-fprefilter` YIELD, held to the public
# binary `pcrec`, the sibling of $HARN.
# (1) the deny's kill (S4423): `pcrec -fno-long-lookaround-dfa` keeps
# `(?<=ab)c` on the VM with the fallback's WHY (step 4a: the step-2 probe
# without the lever, deleted at step 4c).
# (2) the flip (S3898, the inverse plant: the admission gate returning false):
# the default `pcrec` compiles `(?<=ab)c` to the DFA (the checker product).
# (3) the yield's witness (S4424): under `-fprefilter` it compiles (rc 0; a
# product node would leave no VM to attach the prefilter to) to the VM
# hybrid; its BYTES are (4)'s pins (review r232 F2: the comparison with
# `pcrec -fprefilter` compared one program with itself).
PUB="$(dirname "$HARN")/pcrec"
ld="$WORKDIR/lever-deny"; mkdir -p "$ld/ref" "$ld/got"
if "$PUB" -fno-long-lookaround-dfa --features lookaround \
        -p rx -o "$ld/got/g.c" --pattern '(?<=ab)c' 2>"$ld/got.err" &&
   grep -q '^#define RX_ENGINE "vm"$' "$ld/got/g.h" "$ld/got/g.c" &&
   grep -q '^#define RX_ENGINE_WHY "(\\?<=\.\.\.) at pattern offset 0"$' "$ld/got/g.h" "$ld/got/g.c"; then
    ok "deny row: pcrec -fno-long-lookaround-dfa keeps (?<=ab)c on the VM with the fallback's WHY (the deny)"
else
    bad "deny row: (?<=ab)c under -fno-long-lookaround-dfa is not the VM artifact: $(grep -h 'RX_ENGINE' "$ld/got/g.h" "$ld/got/g.c" 2>/dev/null | head -2 | tr '\n' ' ')$(head -1 "$ld/got.err")"
fi
ld="$WORKDIR/default-flip"; mkdir -p "$ld"
if "$PUB" --features lookaround -p rx -o "$ld/g.c" --pattern '(?<=ab)c' 2>"$ld/err" &&
   grep -q '^#define RX_ENGINE "dfa"$' "$ld/g.h" "$ld/g.c"; then
    ok "default-flip row: pcrec compiles (?<=ab)c to the DFA's checker product by default (U3 step 4)"
else
    bad "default-flip row: the default pcrec does not compile (?<=ab)c to the DFA: $(grep -h 'RX_ENGINE' "$ld/g.h" "$ld/g.c" 2>/dev/null | head -2 | tr '\n' ' ')$(head -1 "$ld/err")"
fi
ld="$WORKDIR/lever-pf"; mkdir -p "$ld/got"
if "$PUB" -fprefilter --features lookaround \
        -p rx -o "$ld/got/g.c" --pattern '(?<=ab)c' 2>"$ld/got.err" &&
   grep -q '^#define RX_ENGINE "vm"$' "$ld/got/g.h" "$ld/got/g.c"; then
    ok "yield row: -fprefilter compiles (?<=ab)c to the VM hybrid (row 2 yields to the forced hybrid; its bytes: the twin pins below)"
else
    bad "yield row: (?<=ab)c under -fprefilter is not the VM hybrid: $(grep -h 'RX_ENGINE' "$ld/got/g.h" "$ld/got/g.c" 2>/dev/null | head -1)$(head -1 "$ld/got.err")"
fi
# (4) THE TWIN PINS (review r232 F2, lane u3fix): the deny's and `-fprefilter`'s
# artifacts of two lookbehinds are the PRE-FLIP default's bytes (GU4: the deny
# restores them; stream 7: `-fprefilter` shows no mover), pinned as hashes
# taken from the pre-flip BASE b95e667b9's DEFAULT compile, since no default
# arm of the tree compiles that program any more (the comparison it replaces,
# pcrec-harness against pcrec, compared one program with itself). Hash: the
# sha256 (16 hex digits) of a.c + a.h, the abi NUMBER normalized (its four
# spellings); pinned at abi 116 (normalized, so they held across 116 -> 117: the
# deny restores the pre-unit-4 bytes); re-pinned at 118 (lane stampabi: the
# rx_info comment on subject_ceiling is the one line that moved). Every
# emitted-scaffolding change moves them: an abi event re-pins them (D94; readers found by grep for this note).
# Re-pinned for [K262] (r384 repairs, 2026-12-26): these VM artifacts can give
# up and need a byte, so they carry the question at the give-up (cold text).
# With its three pieces cut out (k262late_evidence/movers.py's FN, EXIT, LOOP)
# each still hashes to the OLD pin: bf19d8d98b019cff -> b827f00d0e8953d9
# ((?<=ab)c), 12e17a8242c20526 -> 9222873e627f508e ((?<=a|bc)c).
# Re-pinned at abi 121 ([ENG-TDFA] U4d-iii): VM artifacts gained the stamp
# line `RX_VM_SEARCH "vm"`. With that one line cut out each still hashes to the
# pin before it (b827f00d0e8953d9, 9222873e627f508e).
# Re-pinned for the span store (lane caprepb, 2026-12-27): a match's end is stored
# as unsigned, one line in each. With that spelling undone each still hashes to
# the pin before it (aaea7b8009cfa451, 532569d0a2319e20; caprepb_evidence/twins.txt).
# The tip's DEFAULT of the same patterns differs (the product), so the pins
# discriminate.
twin_hash() { # twin_hash DIR ARGS...: the normalized hash of $PUB ARGS -o DIR/a.c, or rcN
    local d="$1" rc; shift; mkdir -p "$d"; rm -f "$d/a.c" "$d/a.h"
    "$PUB" "$@" -o "$d/a.c" >/dev/null 2>&1; rc=$?
    [ "$rc" -eq 0 ] || { echo "rc$rc"; return; }
    python3 -I -c 'import hashlib, re, sys
h = hashlib.sha256()
for f in sys.argv[1:]:
    h.update(re.sub(rb"(\(abi |\.abi = |PCREC_RX_ABI_H \+ 0\) != |#define PCREC_RX_ABI_H )[0-9]+", rb"\1N", open(f, "rb").read()))
print(h.hexdigest()[:16])' "$d/a.c" "$d/a.h"
}
twin_ok=0
while read -r tflag tpat twant; do
    [ -n "$tpat" ] || continue
    tgot="$(twin_hash "$WORKDIR/twinpin" "$tflag" --features lookaround -p rx --pattern "$tpat")"
    if [ "$tgot" = "$twant" ]; then twin_ok=$((twin_ok + 1))
    else bad "twin pin: $tflag $tpat hashes $tgot, pinned $twant (the pre-flip default's bytes, b95e667b9; an abi event re-pins)"; fi
done <<'TWIN_PINS'
-fno-long-lookaround-dfa (?<=ab)c 2aa0de4d12fb2852
-fno-long-lookaround-dfa (?<=a|bc)c fd3ea377c06742f6
-fprefilter (?<=ab)c 2aa0de4d12fb2852
-fprefilter (?<=a|bc)c fd3ea377c06742f6
TWIN_PINS
[ "$twin_ok" -eq 4 ] && ok "twin pins: the deny and -fprefilter compile (?<=ab)c and (?<=a|bc)c to the pre-flip default's bytes (4 hashes from b95e667b9, abi-normalized)"

# [CHECKERS] u2efix (r164 R-1/R-14): the START-STATE READER CENSUS as a
# structural check: every function under src/ reading a machine's start
# states directly is a row of tests/core/start_readers.tsv (role, the exact
# members it reads and the accessor calls it rests on (r165 R-5),
# disposition), and every decline site is asked by exactly one
# `pcrec_dfa_site_declines` call (sabotage S3951, S3952, S3967).
if srout="$(python3 -I "$SCRIPT_DIR/start_readers_check.py" "$ROOT_DIR" 2>&1)"; then
    while IFS= read -r l; do ok "${l#PASS: }"; done <<<"$srout"
else
    while IFS= read -r l; do
        case "$l" in PASS:*) ok "${l#PASS: }" ;; *) bad "${l#FAIL: }" ;; esac
    done <<<"$srout"
fi

# Every line of src/gen that prints a label is entered, by file and function, in
# tests/core/label_printers.tsv: a second writer of DFA states cannot come in
# unseen (docs/design/dfa_engine/one_writer_design.md section 8; sabotage S6040).
if lpout="$(python3 -I "$SCRIPT_DIR/label_printers_check.py" "$ROOT_DIR" 2>&1)"; then
    while IFS= read -r l; do ok "${l#PASS: }"; done <<<"$lpout"
else
    while IFS= read -r l; do
        case "$l" in PASS:*) ok "${l#PASS: }" ;; *) bad "${l#FAIL: }" ;; esac
    done <<<"$lpout"
fi

# The one writer (src/gen/state_code.c) on machines described by hand, judged by
# python's `re`, on records it has to refuse, and on its two customers' patterns (sabotage
# S6039, S6042, S6043, S6101, S6102, S6108).
BINSC="$WORKDIR/state_code_check"
if ! unit_build "$BINSC" "$SCRIPT_DIR/state_code_check.c"; then
    echo "core: FAILED TO BUILD state_code_check.c" >&2
    exit 1
fi
if scout="$("$TIMEOUT_BIN" 600 python3 -I "$SCRIPT_DIR/state_code_check.py" "$BINSC" "$WORKDIR" "$HARN" 2>&1)"; then
    while IFS= read -r l; do ok "${l#PASS: }"; done <<<"$scout"
else
    while IFS= read -r l; do
        case "$l" in PASS:*) ok "${l#PASS: }" ;; *) bad "${l#FAIL: }" ;; esac
    done <<<"$scout"
fi

# K244: the `--tune` positions a compile refused for its bytes is run at
# (TUNE_RETURN, src/core/compile.c) cover every cell of the dial, read from
# TUNE_TABLE and the class-form tables: a cell, value, column or reader the
# check does not name is red until that list is looked at (sabotage S5349).
if trout="$(python3 -I "$SCRIPT_DIR/tune_return_check.py" "$ROOT_DIR" 2>&1)"; then
    while IFS= read -r l; do ok "${l#PASS: }"; done <<<"$trout"
else
    while IFS= read -r l; do
        case "$l" in PASS:*) ok "${l#PASS: }" ;; *) bad "${l#FAIL: }" ;; esac
    done <<<"$trout"
fi

# [CHOICE-TIES] every reader of "what does the scan prove" (src/gen/scan_asks.def) is shown to read it: its
# hand-written truth moves nothing, the other answer writes its witness's line; scan_asks_check.py's header.
if saout="$(python3 -I "$SCRIPT_DIR/scan_asks_check.py" "$ROOT_DIR" 2>&1)"; then
    ok "scan_asks: $(printf '%s\n' "$saout" | grep -c '^PASS') sub-checks green"
else
    printf '%s\n' "$saout" | grep -v '^PASS' >&2
    bad "scan_asks: a reader of what the scan proves is not shown to read it — see above"
fi

# ---------------------------------------------------------------------------
# [CHECKERS] U2e-2 R3 (checkers.md (h)): THE LEVER TABLE's structural check:
# every PcrecHarnessOptions member is exactly one src/core/harness_levers.def
# row of the right kind, and every row has a reader under src/ (the dead-lever
# arm, r168b F2); its own self-test plants go red first (sabotage S3992-S3994).
if hlout="$(python3 -I "$SCRIPT_DIR/harness_levers_check.py" "$ROOT_DIR" 2>&1)"; then
    while IFS= read -r l; do ok "${l#PASS: }"; done <<<"$hlout"
else
    while IFS= read -r l; do
        case "$l" in PASS:*) ok "${l#PASS: }" ;; *) bad "${l#FAIL: }" ;; esac
    done <<<"$hlout"
fi

# Register row 19 (lane lookrm): THE FALLBACK-ROW CHECK. `PCREC_FIRST_ROW` takes
# a table's last row without asking it, so every table walked that way ends in
# a row no option denies and whose test always holds; its own self-test plants
# go red first (sabotage S4800, S4801).
if frout="$(python3 -I "$SCRIPT_DIR/first_row_check.py" "$ROOT_DIR" 2>&1)"; then
    while IFS= read -r l; do ok "${l#PASS: }"; done <<<"$frout"
else
    while IFS= read -r l; do
        case "$l" in PASS:*) ok "${l#PASS: }" ;; *) bad "${l#FAIL: }" ;; esac
    done <<<"$frout"
fi

# [GITFREE2] R-1: the HISTORY-FREE WITNESS for the marked set (sabotage S1656,
# formerly scored only by the pinned-commit backref identity gate, which cannot
# run in a plant tree and is retired in a real one). Under --no-captures a
# BACKREFERENCE-FREE pattern keeps no group: `(a)(b)c` has no SLOT_GROUP in its
# artifact, while the capture build of the same pattern does (the control: the
# fact is "no-captures drops", not "SLOT_GROUP never appears"). Needs only the
# in-tree compiler, no git, no oracle.
nc="$WORKDIR/nocap"; mkdir -p "$nc"
if "$HARN" -p rx --no-captures --engine=vm -o "$nc/d.c" --pattern '(a)(b)c' 2>"$nc/d.err" &&
   "$HARN" -p rx --engine=vm -o "$nc/k.c" --pattern '(a)(b)c' 2>"$nc/k.err" &&
   grep -qF SLOT_GROUP "$nc/k.c"; then
    if ! grep -qF SLOT_GROUP "$nc/d.c"; then
        ok "no-captures witness: a backreference-free pattern's --no-captures artifact keeps no group ((a)(b)c has no SLOT_GROUP; the capture build does)"
    else
        bad "no-captures witness: (a)(b)c under --no-captures keeps a group (SLOT_GROUP present) -- the marked set marks a group nothing references"
    fi
else
    bad "no-captures witness: could not compile the control pair: $(head -1 "$nc/d.err") $(head -1 "$nc/k.err")"
fi

# [ENG-TDFA] RF-2 / K188: ONE recorded captures verdict (EngineFit.caps_verdict)
# is read by `--emit-ir`'s refusal, `finisher_rows[]` and the refusals its rows
# give: `--engine=dfa`'s (`refuse_dfa`) and `island_refusals[]`. These rows
# cover `--emit-ir` and `--engine=dfa`'s refusal: `--emit-ir` names
# the cause the compiler recorded, the `island` route first (r231 F3: its
# advice is `(?aW)`, never --engine=vm alone), then NONE (no capture slots:
# `abc` was told "every capture slot ... permanently UNSET"), DEAD (slots, none
# ever set) and LIVE (a settable group: `refuse_dfa`'s --no-captures advice is
# true); the last row pins D67 note 1's PRECEDENCE (a node-derived exclusion's
# text beats the captures advice), not the verdict. `island_refusals[]`'s captures
# test is covered by tests/reject/run_reject_tests.sh's row "the leftmost
# Unicode word context named" (r231 F9).
rf2="$WORKDIR/rf2"; mkdir -p "$rf2"
rf2_err() { "$HARN" "$@" 2>&1 >/dev/null | head -1; }
rf2_chk() { # rf2_chk <label> <want-substring> <must-not-substring> -- <args...>
    local label="$1" want="$2" not="$3" got; shift 4
    got="$(rf2_err "$@")"
    case "$got" in
        *"$want"*) ;;
        *) bad "RF-2 $label: want '$want'; got: $got"; return ;;
    esac
    if [ -n "$not" ]; then case "$got" in *"$not"*) bad "RF-2 $label: names '$not': $got"; return ;; esac; fi
    ok "RF-2 $label"
}
rf2_chk "K188: --emit-ir on abc (no slots) names no dead slots" "promises no capture slots" "permanently UNSET" -- --emit-ir --pattern abc
rf2_chk "K188: --emit-ir on (a){0}b (every slot dead) names the dead slots" "permanently UNSET" "promises no capture slots" -- --emit-ir --pattern '(a){0}b'
rf2_chk "F3: --emit-ir on an island-route pattern names the word set and (?aW)" "Restrict the word set with (?aW)" "promises no capture slots" -- --emit-ir --features all -e utf8 --pattern '(*UCP)\bx'
rf2_chk "K188: --emit-ir on a never-matching pattern names that" "because it matches nothing" "permanently UNSET" -- --emit-ir -p rx --features all --pattern '[^\x00-\xff]'
rf2_chk "U4c: --emit-ir --engine=dfa on (a)b names the fixed places" "every capture slot it promises is UNSET or a fixed distance from the match's start or end. Pass --engine=vm" "permanently UNSET" -- --emit-ir --engine=dfa --pattern '(a)b'
rf2_chk "T2: --emit-ir --engine=dfa on (a)|b names the second walk" "a second walk over the match finds its capture slots. Pass --engine=vm" "internal error" -- --emit-ir --engine=dfa --pattern '(a)|b'
rf2_chk "U4c: --emit-ir on a group beside a UCP boundary in utf8 names the word set" "Restrict the word set with (?aW)" "fixed distance" -- --emit-ir --features all -e utf8 --pattern '(*UCP)\b(ab)\b'
# K180: `--emit-ir` lists exactly when the compile ships a VM artifact, for
# every reason a compile gives for its VM (`RX_ENGINE_WHY`), one witness each;
# `none` is a DFA artifact, which states no reason and is refused. A row's
# engine and reason are read off the REAL compile, then `--emit-ir` runs on
# the same arguments. Until K180 the size-cap decline (the DFA over the cap,
# given up after emission) was refused with "compiles to the DFA engine".
# Row: the reason's own words ~ the flags ~ the pattern.
k180n=0
while IFS='~' read -r why flags pat; do
    [ -n "$why" ] || continue
    k180n=$((k180n + 1))
    # shellcheck disable=SC2086
    if ! "$HARN" -p rx --features all $flags -o "$rf2/k180.c" --pattern "$pat" 2>"$rf2/k180.err"; then
        bad "K180 $why: the compile refused: $(head -1 "$rf2/k180.err")"; continue
    fi
    eng="$(sed -n 's/^#define RX_ENGINE "\(.*\)"$/\1/p' "$rf2/k180.c")"
    real="$(sed -n 's/^#define RX_ENGINE_WHY "\(.*\)"$/\1/p' "$rf2/k180.c")"
    # shellcheck disable=SC2086
    "$HARN" --emit-ir --features all $flags --pattern "$pat" >"$rf2/k180.ir" 2>"$rf2/k180.err"; ir=$?
    if [ "$why" = none ]; then
        if [ "$eng" = dfa ] && [ -z "$real" ] && [ "$ir" -eq 1 ] && grep -q "compiles to the DFA engine because" "$rf2/k180.err"; then
            ok "K180 a DFA artifact is refused as one ($flags '$pat')"
        else bad "K180 none ($flags '$pat'): engine '$eng', reason '$real', --emit-ir exit $ir: $(head -1 "$rf2/k180.err")"; fi
        continue
    fi
    case "$real" in *"$why"*) ;; *) bad "K180 $why ($flags '$pat'): the compile's reason is '$real' (engine $eng): the witness moved"; continue ;; esac
    if [ "$eng" = vm ] && [ "$ir" -eq 0 ] && grep -q '^#section program' "$rf2/k180.ir"; then
        ok "K180 '$why' is a VM artifact and --emit-ir lists it"
    else bad "K180 $why ($flags '$pat'): engine '$eng', --emit-ir exit $ir: $(grep -v '^pcrec: note' "$rf2/k180.err" | head -1)"; fi
done <<'K180ROWS'
capture group~~a(b|c)+d
>...) at pattern~~(?>ab|a)c
possessive quantifier~~(?i)a*+A
K at pattern~~foo\Kbar
R) at pattern~~^x|a(?R)?b
C1) at pattern~~a(?C1)b
{name} at pattern~~^${prefix}-[0-9]+$
--engine=vm~--engine=vm~abc
dfa overflowed: >32000 states~~[ab]*a[ab]{18}c
dfa overflowed: >131072 NFA states~~a{0,65535}b
dfa over the emitted-size cap: ~~[ab]*a[ab]{13}c?d?e?f?
lookaround DFA: ~~(?<=a{65535})x
none~~abc
none~--max-emit-bytes=2000000~[ab]*a[ab]{13}c?d?e?f?
none~--no-captures~(a)b
K180ROWS
[ "$k180n" -ge 15 ] || bad "K180: $k180n rows read, want 15"
rf2_chk "override: a group only the VM reports keeps the --no-captures advice" "pass --no-captures for an artifact without groups" "" -- -p rx --features assertions --engine=dfa -o "$rf2/o.c" --pattern '(?:\G(a)|b)'
rf2_chk "r418 F2: an artifact over the code limit by its groups' walk names --no-captures" "or pass --no-captures" "" -- -p rx --engine=dfa -o "$rf2/o.c" --pattern '^(.+)\W(.+)\W(.+)\W(.+)\W(.+)\W(.+)\W(.+)\W(.+)\W(.+)\W(.+)\W(.+)\W(.+)\W(.+)\W(.+)\W(.+)\W(.+)\W(.+)\W(.+)\W(.+)\W(.+)\W(.+)$'
rf2_chk "r418 F2: one over it without groups too does not" "raise --max-emit-code-bytes" "--no-captures" -- -p rx --warn-emit-bytes=0 --max-attempt-dfa-cells=300000 --no-captures --engine=dfa -o "$rf2/o.c" --pattern '(?:^|x)[ab]*a[ab]{12}c'
rf2_chk "override: a group that moves compiles ([ENG-TDFA] T2)" "" "captures" -- -p rx --engine=dfa -o "$rf2/o.c" --pattern '(a)|b'
rf2_chk "precedence (D67 note 1): a node-derived exclusion's text beats the captures advice" "requires the VM engine, which --engine=dfa excludes" "--no-captures" -- -p rx --features lookaround --engine=dfa -o "$rf2/o.c" --pattern '(a){0}(?<=a{65535})x'

# K190 (review r232, lane u3fix; the bug's every witness, lane u3cmp's V7):
# the name `--engine=dfa`'s refusal and `RX_ENGINE_WHY` give is the earliest
# node the DFA REALLY excludes (`dfa_excludes_node`, src/opt/select_engine.c),
# never a lookaround the `product` row hosts. Each row (`~`-separated): flags, pattern, the
# node and offset the refusal must name (cli.md §1.13¶1). Before the fix
# every hosted-lookbehind row named `(?<=...)` at offset 0. Controls: a bare
# `\Kbar`, the same pattern under the deny (every lookaround VM-only: the
# lookbehind IS the cause), and the attempt form (`^a(?<=a)b`, a product
# lookbehind `attempt-look` excludes: still named).
k190=0
while IFS='~' read -r kflags kpat knode kat; do
    [ -n "$kpat" ] || continue
    # shellcheck disable=SC2086  # kflags is a word list on purpose
    kerr="$("$ROOT_DIR/tests/lib/pcrec_lever" "$PUB" -p rx --features all --engine=dfa $kflags -o "$rf2/k190.c" --pattern "$kpat" 2>&1 >/dev/null | head -1)"
    case "$kerr" in
        *"$knode requires the VM engine, which --engine=dfa excludes (pattern offset $kat)"*) k190=$((k190 + 1)) ;;
        *) bad "K190: --engine=dfa $kflags '$kpat' must name $knode at $kat; got: $kerr" ;;
    esac
done <<'K190_ROWS'
~(?<=foo)\Kbar~\K~8
~(?<=ba)\Kab~\K~7
~(?<=foo)ba\Kr~\K~10
~(?<=foo)bar\K~\K~11
~(?<=x{1,2})(?:ab|a\Kd|ad)~\K~18
~(?<=foo)(?>bar)~(?>...)~8
~(?<=ab)ab(\w)\1~\1~13
~(?<=ab)ab[a-z]*q(\w*)\1~\1~21
-e utf8~^(?:(\((?=.)[^()]*(?1)?\))(x(?1)y)){0}(?2)$~(?1)~18
~\Kbar~\K~0
-fno-long-lookaround-dfa~(?<=foo)\Kbar~(?<=...)~0
--harness=no-ctx-node~^a(?<=a)b~(?<=...)~2
K190_ROWS
# The default artifact's RX_ENGINE_WHY reads the same predicate.
kwhy() { "$ROOT_DIR/tests/lib/pcrec_lever" "$PUB" -p rx --features all "$@" -o "$rf2/k190w.c" >/dev/null 2>&1 &&
         sed -n 's/^#define RX_ENGINE_WHY //p' "$rf2/k190w.h" "$rf2/k190w.c" | head -1; }
[ "$(kwhy --pattern '(?<=foo)\Kbar')" = '"\\K at pattern offset 8"' ] && k190=$((k190 + 1)) ||
    bad "K190: RX_ENGINE_WHY of (?<=foo)\\Kbar is $(kwhy --pattern '(?<=foo)\Kbar'), want \\K at 8"
[ "$(kwhy --harness=no-ctx-node --pattern '(?:(?<=a)|b(?R))c')" = '"(\?R) at pattern offset 11"' ] && k190=$((k190 + 1)) ||
    bad "K190: RX_ENGINE_WHY of (?:(?<=a)|b(?R))c --harness=no-ctx-node is $(kwhy --harness=no-ctx-node --pattern '(?:(?<=a)|b(?R))c'), want (?R) at 11"
[ "$k190" -eq 14 ] && ok "K190: 12 --engine=dfa refusals and 2 RX_ENGINE_WHY stamps name the node the DFA really excludes (9 witnesses, 3 controls)"

# WHO FINISHES IS WRITTEN IN ONE PLACE (finisher_set, src/opt/select_engine.c): every assignment, compound
# ones too, to a member `chosen`, `search` or `by[]` under src/, whatever the pointer is called; `p.chosen` of
# ksrc.c is another record's. NOT SEEN: a write through a pointer, a memcpy, or a whole-struct write.
fw="$(cd "$ROOT_DIR/src" && grep -rnE '(\.|->)(chosen|search|by\[[^]]*\])[[:space:]]*[-+*/%|&^]?=([^=]|$)' . | grep -v '^\./core/ksrc\.c:[0-9]*: *p\.chosen = ' | sed 's/:[0-9]*: */: /' | LC_ALL=C sort)"
[ "$fw" = "./opt/select_engine.c: else                    fit->chosen = row->finishes;
./opt/select_engine.c: fit->by[entry == FE_SEARCH] = row;
./opt/select_engine.c: if (entry == FE_SEARCH) fit->search = row->finishes;" ] &&
    ok "who finishes a match is written by finisher_set alone" || bad "who finishes a match is written elsewhere too: $fw"

echo
echo "checks passed: $pass"
echo "checks failed: $fail"
[ "$fail" -eq 0 ] || exit 1
