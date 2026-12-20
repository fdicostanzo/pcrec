#!/usr/bin/env bash
# SPDX-License-Identifier: 0BSD
# Provenance: original pcrec-memory-functions text (G2's landmark-context family "pctx", R-55 unit LC-1b,
#   lane lc1b).
#
# memfn/tests/run_g2_pctx.sh — G2'S LANDMARK-CONTEXT FAMILY (docs/design/memfn/landctx_design.md "G2 tests and
# sabotage rows"; R-55 unit LC-1b's test half). Runnable alone; run_g2_pres.sh calls it and adds its counts.
#
#   1. g2/g2_pctx_gen.c against the kit (LIB, default build/libpcrec.a, linked from a COPY): widened sites of its
#      OWN stream (member landmarks, run landmarks on the BODY axis, ON_MISS and w = 0 landmark sites), each with
#      its twin (w = 0), the comments-open render and the firewall control in fresh arts;
#   2. the TRACE generator (memfn/src compiled -DMF_TRACE) over the same arguments with G2PC_G2SITE, its site file
#      and stated table held byte-equal to the plain run's; g2/g2_pctx_join.py joins its records PER ANSWER ART:
#      the ask count, PCTX, the render row, the twin flag, the comment checks, THE EXPECTED CHOICE (written for
#      the driver) and the reach counters (THE REACH COUNTERS' SOURCE);
#   3. g2/g2_pctx_run.c (never links the kit) over the site file and the D27 oracle
#      g2/pctx_oracle/g2_pctx_oracle.c: THE EXACT CHECK at entry and re-entry, layouts U and L; the ASan+UBSan
#      build layout A. A pass whose target is of ANOTHER family than this host's runs steps 1-2 only (its text
#      cannot execute here): TEXT-ONLY, counted, never a failure;
#   4. the floors (K35) below; a design population this host cannot draw is printed UNREACHED.
# PASSES: per target of TARGETS the default pass and the `mfind`-lever pass; on generic, the deny `pres-ctx`,
# the deny `no-precheck-assign-byte` and on_miss_leaves 0. Every pass runs both generators and the join.
#
#   --plant ID / --plants   the passes over a COPY of memfn/src (or of the generator, or the join's derivation)
#                           with one planted defect (plant_spec below); no ASan. Prints `PLANT <id> RED
#                           (<detector>): <line>` or `PLANT <id> GREEN (NOT DETECTED)` (or RED BUT NOT BY ITS
#                           DETECTOR); exits 0 only when every named plant is RED by its detector.
#   --reach                 the mech rows' witness probe (S4670-S4679's SAB_REACH): the generic default pass and
#                           its `no-pres-ctx` deny pass, printing a REACH-G2PC-* token per population counted.
#
# Env: CC (tests/lib/cc_resolve.sh), LIB, TMPDIR, G2PC_SITES (sites per pass, default 600), G2PC_SEED,
# G2PC_JOBS (parallel passes, default 6), G2PC_NOASAN, G2PC_KEEP (keep the work directory).
set -u
export LC_ALL=C
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
. "$ROOT/tests/lib/cc_resolve.sh"
. "$ROOT/tests/lib/timeout_bin.sh"
LIB="${LIB:-$ROOT/build/libpcrec.a}"
G2="$ROOT/memfn/tests/g2"
NSITES="${G2PC_SITES:-600}"
SEED="${G2PC_SEED:-20261220}"
JOBS="${G2PC_JOBS:-6}"
TARGETS="x86-64-v3 x86-64 generic armv8-a"
PASSES="$(for t in $TARGETS; do echo "$t 0 1 0"; echo "$t 1 1 0"; done; echo "generic 0 1 pres-ctx"; echo "generic 0 1 pab"; echo "generic 0 0 0")"

# --- the floors (K35): literals measured on THIS box with NO margin; never lowered to make a run pass.
# MEASURED 2026-12-20 by lane lc1b (sub-lane pctx) on the Mac (aarch64, gcc-16), seed 20261220, 600 sites per
# pass, the kit of lane/lc1b 2b2a70a8e. RE-MEASURE ON LINUX: there the x86 passes execute (their d./a. floors are
# owed) and armv8-a is text-only (its d./a. floors are skipped). Keys: g. the generator's G2CGEN census, j. the
# join's G2CJOIN reach line, d. the plain driver's `G2C cells` (name = cells, name.disc = cells whose two readings
# differ), a. the ASan driver's. A line `TAG KEY:MIN KEY:MIN ...` (a count measured 0 has no floor; see UNREACHED).
FLOORS="
x86-64-v3.default.oml1.deny-0 g.member:191 g.run:275 g.onmiss:62 g.w0:72 g.lm_not0:96 g.member_runabsent:146 g.member_declined:45 g.twins:600 g.twin_eq:163 g.firewall:600 g.cmt_renders:275 g.k0:76 g.k1:143 g.run_negomin:140 g.ctx_one:1813 g.ctx_cube:1326 g.ctx_wide:1575 g.ctx_all:502 j.asked:466 j.pc1:437 j.pc2:29 j.member_sites:191 j.lm_not0:96 j.memchr_k0:60 j.memchr_k1:102 j.pair:57 j.every:56 j.prefix_rung:29 j.c_rung:29 j.c_role:109 j.role_records:633 j.twins:600 j.cmt_PC1_masked:28 j.cmt_PC1_nterm:25 j.cmt_PC1_scanless:56 j.cmt_PC1_stretch:11 j.cmt_PC1_whole:126 j.cmt_PC2_masked:29
x86-64-v3.mfind.oml1.deny-0 g.member:191 g.run:275 g.onmiss:62 g.w0:72 g.lm_not0:96 g.member_runabsent:146 g.member_declined:45 g.twins:600 g.twin_eq:325 g.firewall:600 g.cmt_renders:275 g.k0:76 g.k1:143 g.run_negomin:140 g.ctx_one:1813 g.ctx_cube:1326 g.ctx_wide:1575 g.ctx_all:502 j.asked:466 j.pc1:275 j.pc2:191 j.member_sites:191 j.lm_not0:96 j.pair:57 j.every:56 j.mfind:162 j.prefix_rung:182 j.c_body:162 j.c_rung:29 j.c_role:109 j.role_records:633 j.twins:600 j.cmt_PC1_masked:28 j.cmt_PC1_scanless:56 j.cmt_PC2_masked:29 j.cmt_PC2_nterm:25 j.cmt_PC2_stretch:11 j.cmt_PC2_whole:126
x86-64.default.oml1.deny-0 g.member:191 g.run:275 g.onmiss:62 g.w0:72 g.lm_not0:96 g.member_runabsent:146 g.member_declined:45 g.twins:600 g.twin_eq:163 g.firewall:600 g.cmt_renders:275 g.k0:76 g.k1:143 g.run_negomin:140 g.ctx_one:1813 g.ctx_cube:1326 g.ctx_wide:1575 g.ctx_all:502 j.asked:466 j.pc1:437 j.pc2:29 j.member_sites:191 j.lm_not0:96 j.memchr_k0:60 j.memchr_k1:102 j.pair:57 j.every:56 j.prefix_rung:29 j.c_rung:29 j.c_role:109 j.role_records:633 j.twins:600 j.cmt_PC1_masked:28 j.cmt_PC1_nterm:25 j.cmt_PC1_scanless:56 j.cmt_PC1_stretch:11 j.cmt_PC1_whole:126 j.cmt_PC2_masked:29
x86-64.mfind.oml1.deny-0 g.member:191 g.run:275 g.onmiss:62 g.w0:72 g.lm_not0:96 g.member_runabsent:146 g.member_declined:45 g.twins:600 g.twin_eq:325 g.firewall:600 g.cmt_renders:275 g.k0:76 g.k1:143 g.run_negomin:140 g.ctx_one:1813 g.ctx_cube:1326 g.ctx_wide:1575 g.ctx_all:502 j.asked:466 j.pc1:275 j.pc2:191 j.member_sites:191 j.lm_not0:96 j.pair:57 j.every:56 j.mfind:162 j.prefix_rung:178 j.c_body:162 j.c_rung:29 j.c_role:109 j.role_records:633 j.twins:600 j.cmt_PC1_masked:28 j.cmt_PC1_scanless:56 j.cmt_PC2_masked:29 j.cmt_PC2_nterm:25 j.cmt_PC2_stretch:11 j.cmt_PC2_whole:126
generic.default.oml1.deny-0 g.member:191 g.run:275 g.onmiss:62 g.w0:72 g.lm_not0:96 g.member_runabsent:146 g.member_declined:45 g.twins:600 g.twin_eq:134 g.firewall:600 g.cmt_renders:275 g.k0:76 g.k1:143 g.run_negomin:140 g.ctx_one:1813 g.ctx_cube:1326 g.ctx_wide:1575 g.ctx_all:502 j.asked:466 j.pc1:466 j.member_sites:191 j.lm_not0:96 j.memchr_k0:60 j.memchr_k1:102 j.pair:57 j.every:56 j.c_role:109 j.role_records:633 j.twins:600 j.cmt_PC1_masked:57 j.cmt_PC1_nterm:25 j.cmt_PC1_scanless:56 j.cmt_PC1_stretch:11 j.cmt_PC1_whole:126 d.member_firstfail:561 d.member_firstfail.disc:561 d.member_single:2259 d.member_single.disc:2259 d.member_clow:837 d.member_clow.disc:585 d.member_belowlo:699 d.member_belowlo.disc:2 d.member_reentry_c1:679 d.member_reentry_c1.disc:4 d.member_restfail:276 d.member_restfail.disc:3 d.member_random:2796 d.member_random.disc:1296 d.run_firstfail:819 d.run_firstfail.disc:819 d.run_single:3393 d.run_single.disc:3393 d.run_clow:1011 d.run_clow.disc:831 d.run_belowlo:915 d.run_belowlo.disc:1 d.run_reentry_c1:894 d.run_reentry_c1.disc:2 d.run_ominbelow:471 d.run_restfail:408 d.run_random:3660 d.run_random.disc:459 d.wd_pairs:36 a.member_firstfail:561 a.member_firstfail.disc:561 a.member_single:2259 a.member_single.disc:2259 a.member_clow:837 a.member_clow.disc:585 a.run_firstfail:819 a.run_firstfail.disc:819 a.run_single:3393 a.run_single.disc:3393 a.run_clow:1011 a.run_clow.disc:831
generic.mfind.oml1.deny-0 g.member:191 g.run:275 g.onmiss:62 g.w0:72 g.lm_not0:96 g.member_runabsent:146 g.member_declined:45 g.twins:600 g.twin_eq:296 g.firewall:600 g.cmt_renders:275 g.k0:76 g.k1:143 g.run_negomin:140 g.ctx_one:1813 g.ctx_cube:1326 g.ctx_wide:1575 g.ctx_all:502 j.asked:466 j.pc1:304 j.pc2:162 j.member_sites:191 j.lm_not0:96 j.pair:57 j.every:56 j.mfind:162 j.c_body:162 j.c_role:109 j.role_records:633 j.twins:600 j.cmt_PC1_masked:57 j.cmt_PC1_scanless:56 j.cmt_PC2_nterm:25 j.cmt_PC2_stretch:11 j.cmt_PC2_whole:126 d.member_firstfail:561 d.member_firstfail.disc:561 d.member_single:2259 d.member_single.disc:2259 d.member_clow:837 d.member_clow.disc:585 d.member_belowlo:699 d.member_belowlo.disc:2 d.member_reentry_c1:679 d.member_reentry_c1.disc:4 d.member_restfail:276 d.member_restfail.disc:3 d.member_random:2796 d.member_random.disc:1296 d.run_firstfail:819 d.run_firstfail.disc:819 d.run_single:3393 d.run_single.disc:3393 d.run_clow:1011 d.run_clow.disc:831 d.run_belowlo:915 d.run_belowlo.disc:1 d.run_reentry_c1:894 d.run_reentry_c1.disc:2 d.run_ominbelow:471 d.run_restfail:408 d.run_random:3660 d.run_random.disc:459 d.wd_pairs:36 a.member_firstfail:561 a.member_firstfail.disc:561 a.member_single:2259 a.member_single.disc:2259 a.member_clow:837 a.member_clow.disc:585 a.run_firstfail:819 a.run_firstfail.disc:819 a.run_single:3393 a.run_single.disc:3393 a.run_clow:1011 a.run_clow.disc:831
armv8-a.default.oml1.deny-0 g.member:191 g.run:275 g.onmiss:62 g.w0:72 g.lm_not0:96 g.member_runabsent:146 g.member_declined:45 g.twins:600 g.twin_eq:134 g.firewall:600 g.cmt_renders:275 g.k0:76 g.k1:143 g.run_negomin:140 g.ctx_one:1813 g.ctx_cube:1326 g.ctx_wide:1575 g.ctx_all:502 j.asked:466 j.pc1:466 j.member_sites:191 j.lm_not0:96 j.memchr_k0:60 j.memchr_k1:102 j.pair:57 j.every:56 j.c_role:109 j.role_records:633 j.twins:600 j.cmt_PC1_masked:57 j.cmt_PC1_nterm:25 j.cmt_PC1_scanless:56 j.cmt_PC1_stretch:11 j.cmt_PC1_whole:126 d.member_firstfail:561 d.member_firstfail.disc:561 d.member_single:2259 d.member_single.disc:2259 d.member_clow:837 d.member_clow.disc:585 d.member_belowlo:699 d.member_belowlo.disc:2 d.member_reentry_c1:679 d.member_reentry_c1.disc:4 d.member_restfail:276 d.member_restfail.disc:3 d.member_random:2796 d.member_random.disc:1296 d.run_firstfail:819 d.run_firstfail.disc:819 d.run_single:3393 d.run_single.disc:3393 d.run_clow:1011 d.run_clow.disc:831 d.run_belowlo:915 d.run_belowlo.disc:1 d.run_reentry_c1:894 d.run_reentry_c1.disc:2 d.run_ominbelow:471 d.run_restfail:408 d.run_random:3660 d.run_random.disc:459 d.wd_pairs:36 a.member_firstfail:561 a.member_firstfail.disc:561 a.member_single:2259 a.member_single.disc:2259 a.member_clow:837 a.member_clow.disc:585 a.run_firstfail:819 a.run_firstfail.disc:819 a.run_single:3393 a.run_single.disc:3393 a.run_clow:1011 a.run_clow.disc:831
armv8-a.mfind.oml1.deny-0 g.member:191 g.run:275 g.onmiss:62 g.w0:72 g.lm_not0:96 g.member_runabsent:146 g.member_declined:45 g.twins:600 g.twin_eq:296 g.firewall:600 g.cmt_renders:275 g.k0:76 g.k1:143 g.run_negomin:140 g.ctx_one:1813 g.ctx_cube:1326 g.ctx_wide:1575 g.ctx_all:502 j.asked:466 j.pc1:304 j.pc2:162 j.member_sites:191 j.lm_not0:96 j.pair:57 j.every:56 j.mfind:162 j.c_body:162 j.c_role:109 j.role_records:633 j.twins:600 j.cmt_PC1_masked:57 j.cmt_PC1_scanless:56 j.cmt_PC2_nterm:25 j.cmt_PC2_stretch:11 j.cmt_PC2_whole:126 d.member_firstfail:561 d.member_firstfail.disc:561 d.member_single:2259 d.member_single.disc:2259 d.member_clow:837 d.member_clow.disc:585 d.member_belowlo:699 d.member_belowlo.disc:2 d.member_reentry_c1:679 d.member_reentry_c1.disc:4 d.member_restfail:276 d.member_restfail.disc:3 d.member_random:2796 d.member_random.disc:1296 d.run_firstfail:819 d.run_firstfail.disc:819 d.run_single:3393 d.run_single.disc:3393 d.run_clow:1011 d.run_clow.disc:831 d.run_belowlo:915 d.run_belowlo.disc:1 d.run_reentry_c1:894 d.run_reentry_c1.disc:2 d.run_ominbelow:471 d.run_restfail:408 d.run_random:3660 d.run_random.disc:459 d.wd_pairs:36 a.member_firstfail:561 a.member_firstfail.disc:561 a.member_single:2259 a.member_single.disc:2259 a.member_clow:837 a.member_clow.disc:585 a.run_firstfail:819 a.run_firstfail.disc:819 a.run_single:3393 a.run_single.disc:3393 a.run_clow:1011 a.run_clow.disc:831
generic.default.oml1.deny-pres-ctx g.member:191 g.run:275 g.onmiss:62 g.w0:72 g.lm_not0:96 g.member_runabsent:146 g.member_declined:45 g.twins:600 g.twin_eq:600 g.firewall:600 g.cmt_renders:275 g.k0:76 g.k1:143 g.run_negomin:140 g.ctx_one:1813 g.ctx_cube:1326 g.ctx_wide:1575 g.ctx_all:502 j.asked:466 j.pc2:466 j.member_sites:191 j.lm_not0:96 j.memchr_k0:60 j.memchr_k1:102 j.pair:57 j.every:56 j.c_deny:466 j.c_role:109 j.role_records:633 j.twins:600 j.cmt_PC2_masked:57 j.cmt_PC2_nterm:25 j.cmt_PC2_scanless:56 j.cmt_PC2_stretch:11 j.cmt_PC2_whole:126 d.member_firstfail:561 d.member_firstfail.disc:561 d.member_single:2259 d.member_single.disc:2259 d.member_clow:837 d.member_clow.disc:585 d.member_belowlo:699 d.member_belowlo.disc:2 d.member_reentry_c1:679 d.member_reentry_c1.disc:4 d.member_restfail:276 d.member_restfail.disc:3 d.member_random:2796 d.member_random.disc:1296 d.run_firstfail:819 d.run_firstfail.disc:819 d.run_single:3393 d.run_single.disc:3393 d.run_clow:1011 d.run_clow.disc:831 d.run_belowlo:915 d.run_belowlo.disc:1 d.run_reentry_c1:894 d.run_reentry_c1.disc:2 d.run_ominbelow:471 d.run_restfail:408 d.run_random:3660 d.run_random.disc:459 d.wd_pairs:36 a.member_firstfail:561 a.member_firstfail.disc:561 a.member_single:2259 a.member_single.disc:2259 a.member_clow:837 a.member_clow.disc:585 a.run_firstfail:819 a.run_firstfail.disc:819 a.run_single:3393 a.run_single.disc:3393 a.run_clow:1011 a.run_clow.disc:831
generic.default.oml1.deny-pab g.member:191 g.run:275 g.onmiss:62 g.w0:72 g.lm_not0:96 g.member_runabsent:146 g.member_declined:45 g.twins:600 g.twin_eq:325 g.firewall:600 g.cmt_renders:275 g.k0:76 g.k1:143 g.run_negomin:140 g.ctx_one:1813 g.ctx_cube:1326 g.ctx_wide:1575 g.ctx_all:502 j.asked:466 j.pc1:275 j.pc2:191 j.memchr_k0:60 j.memchr_k1:102 j.pair:57 j.every:56 j.c_render:191 j.c_role:109 j.role_records:633 j.twins:600 j.cmt_PC1_masked:57 j.cmt_PC1_nterm:25 j.cmt_PC1_scanless:56 j.cmt_PC1_stretch:11 j.cmt_PC1_whole:126 d.member_firstfail:561 d.member_firstfail.disc:561 d.member_single:2259 d.member_single.disc:2259 d.member_clow:837 d.member_clow.disc:585 d.member_belowlo:699 d.member_belowlo.disc:2 d.member_reentry_c1:679 d.member_reentry_c1.disc:4 d.member_restfail:276 d.member_restfail.disc:3 d.member_random:2796 d.member_random.disc:1296 d.run_firstfail:819 d.run_firstfail.disc:819 d.run_single:3393 d.run_single.disc:3393 d.run_clow:1011 d.run_clow.disc:831 d.run_belowlo:915 d.run_belowlo.disc:1 d.run_reentry_c1:894 d.run_reentry_c1.disc:2 d.run_ominbelow:471 d.run_restfail:408 d.run_random:3660 d.run_random.disc:459 d.wd_pairs:36 a.member_firstfail:561 a.member_firstfail.disc:561 a.member_single:2259 a.member_single.disc:2259 a.member_clow:837 a.member_clow.disc:585 a.run_firstfail:819 a.run_firstfail.disc:819 a.run_single:3393 a.run_single.disc:3393 a.run_clow:1011 a.run_clow.disc:831
generic.default.oml0.deny-0 g.member:191 g.run:275 g.onmiss:62 g.w0:72 g.lm_not0:96 g.member_runabsent:146 g.member_declined:45 g.twins:600 g.twin_eq:600 g.firewall:600 g.cmt_renders:275 g.k0:76 g.k1:143 g.run_negomin:140 g.ctx_one:1813 g.ctx_cube:1326 g.ctx_wide:1575 g.ctx_all:502 j.asked:466 j.pc2:466 j.c_render:466 j.c_role:109 j.role_records:633 j.twins:600 d.member_firstfail:561 d.member_firstfail.disc:561 d.member_single:2259 d.member_single.disc:2259 d.member_clow:837 d.member_clow.disc:585 d.member_belowlo:699 d.member_belowlo.disc:2 d.member_reentry_c1:679 d.member_reentry_c1.disc:4 d.member_restfail:276 d.member_restfail.disc:3 d.member_random:2796 d.member_random.disc:1296 d.run_firstfail:819 d.run_firstfail.disc:819 d.run_single:3393 d.run_single.disc:3393 d.run_clow:1011 d.run_clow.disc:831 d.run_belowlo:915 d.run_belowlo.disc:1 d.run_reentry_c1:894 d.run_reentry_c1.disc:2 d.run_ominbelow:471 d.run_restfail:408 d.run_random:3660 d.run_random.disc:459 d.wd_pairs:36 a.member_firstfail:561 a.member_firstfail.disc:561 a.member_single:2259 a.member_single.disc:2259 a.member_clow:837 a.member_clow.disc:585 a.run_firstfail:819 a.run_firstfail.disc:819 a.run_single:3393 a.run_single.disc:3393 a.run_clow:1011 a.run_clow.disc:831
"

pass_tag() { echo "$1.$([ "$2" = 1 ] && echo mfind || echo default).oml$3.deny-$4"; }

if [ "${1:-}" != --plant ] && [ "${1:-}" != --plants ] && [ "${1:-}" != --reach ] && [ $# -gt 0 ]; then
    echo "usage: run_g2_pctx.sh [--plant ID | --plants | --reach]" >&2; exit 2
fi
WORK="$(mktemp -d "${TMPDIR:-/var/tmp}/g2pctx.XXXXXX")"
if [ -n "${G2PC_KEEP:-}" ]; then echo "work directory: $WORK"; else trap 'rm -rf "$WORK"' EXIT; fi
fail_setup() { echo "FAIL: $1"; echo "checks passed: 0"; echo "checks failed: 1"; exit 1; }

kit_objs() {   # kit_objs SRCDIR OUTDIR [CFLAGS..]: every kit source compiled into OUTDIR (parallel)
    local src="$1" out="$2" s; shift 2
    mkdir -p "$out"
    for s in "$src"/*.c; do
        "$CC" -std=gnu11 -O1 "$@" -I"$ROOT/memfn/include" -c -o "$out/$(basename "${s%.c}").o" "$s" &
    done
    wait
    for s in "$src"/*.c; do [ -f "$out/$(basename "${s%.c}").o" ] || return 1; done
}
build_gen() {  # build_gen GENSRC OUT KIT...
    local src="$1" out="$2"; shift 2
    "$CC" -std=gnu11 -O1 -Wall -Wextra -Werror -I"$ROOT/memfn/include" -I"$G2" "$src" "$@" -o "$out" \
        2> "$out.build" || { head -20 "$out.build"; return 1; }
}

# host_runs TAGDIR: 0 iff this host executes the pass's text (the generator's G2CHOST line: the target's
# family is the portable one or this host's; x86-64-v3 needs avx2+bmi2 where /proc/cpuinfo says)
host_runs() {
    local l tf hf t
    l=$(grep -m1 '^G2CHOST ' "$1/gen.log") || return 1
    t=$(echo "$l" | sed 's/.* target=\([^ ]*\).*/\1/')
    tf=$(echo "$l" | sed 's/.*target_family=\([^ ]*\).*/\1/')
    hf=$(echo "$l" | sed 's/.*host_family=\([^ ]*\).*/\1/')
    [ "$tf" = - ] || [ "$tf" = "$hf" ] || return 1
    if [ "$t" = x86-64-v3 ] && [ -r /proc/cpuinfo ]; then
        grep -qw avx2 /proc/cpuinfo && grep -qw bmi2 /proc/cpuinfo || return 1
    fi
    return 0
}

# run_pass DIR GEN TGEN TGT LEV OML DENY ASAN JOINFLAGS: one pass; FAIL lines land in the pass's logs
run_pass() {
    local d="$1" gen="$2" tgen="$3" tgt="$4" lev="$5" oml="$6" deny="$7" asan="$8" jf="$9"
    mkdir -p "$d/p" "$d/t"
    "$TIMEOUT_BIN" 300 "$gen" "$SEED" "$NSITES" "$d/p" "$tgt" "$lev" "$oml" "$deny" > "$d/gen.log" 2>&1
    [ $? = 0 ] || echo "FAIL: the generator exited non-zero" >> "$d/gen.log"
    G2PC_G2SITE=1 "$TIMEOUT_BIN" 300 "$tgen" "$SEED" "$NSITES" "$d/t" "$tgt" "$lev" "$oml" "$deny" \
        > "$d/tgen.log" 2> "$d/t/tgen.err"
    cmp -s "$d/p/g2c_sites.c" "$d/t/g2c_sites.c" \
        || echo "FAIL: the trace kit's site file differs from the plain kit's" >> "$d/gen.log"
    cmp -s "$d/p/g2c_stated.tsv" "$d/t/g2c_stated.tsv" \
        || echo "FAIL: the trace generator's stated table differs from the plain one's" >> "$d/gen.log"
    # shellcheck disable=SC2086
    "$TIMEOUT_BIN" 300 python3 -I "$G2/g2_pctx_join.py" --tag "$(pass_tag "$tgt" "$lev" "$oml" "$deny")" \
        --stated "$d/t/g2c_stated.tsv" --trace "$d/t/tgen.err" --expect-out "$d/expect.tsv" $jf \
        > "$d/join.log" 2>&1 || true
    if ! host_runs "$d"; then echo "TEXT-ONLY" > "$d/textonly"; return 0; fi
    "$CC" -std=gnu11 -O1 -Wall -Wextra -Werror -I"$G2" -I"$G2/pctx_oracle" "$G2/g2_pctx_run.c" \
        "$G2/pctx_oracle/g2_pctx_oracle.c" "$d/p/g2c_sites.c" -o "$d/drv" 2> "$d/drv.build" \
        || { echo "FAIL: the driver (the kit's text) does not build warning-free"; head -20 "$d/drv.build"; } >> "$d/run.log"
    [ -x "$d/drv" ] && "$TIMEOUT_BIN" 300 "$d/drv" --expect "$d/expect.tsv" --seed "$SEED" >> "$d/run.log" 2>&1
    if [ "$asan" = 1 ]; then
        "$CC" -std=gnu11 -O1 -g -fsanitize=address,undefined -fno-sanitize-recover=all -DG2C_ASAN -I"$G2" \
            -I"$G2/pctx_oracle" "$G2/g2_pctx_run.c" "$G2/pctx_oracle/g2_pctx_oracle.c" "$d/p/g2c_sites.c" \
            -o "$d/asan" 2> "$d/asan.build" \
            || { echo "FAIL: the ASan+UBSan build fails"; head -20 "$d/asan.build"; } >> "$d/asan.log"
        [ -x "$d/asan" ] && ASAN_OPTIONS=detect_leaks=0:handle_segv=0 "$TIMEOUT_BIN" 600 "$d/asan" \
            --expect "$d/expect.tsv" --seed "$SEED" >> "$d/asan.log" 2>&1
    fi
    return 0
}

# all_passes ROOTDIR GEN TGEN ASAN JOINFLAGS: every pass, JOBS at a time
all_passes() {
    local r="$1" gen="$2" tgen="$3" asan="$4" jf="$5" n=0 tgt lev oml deny
    while read -r tgt lev oml deny; do
        run_pass "$r/$(pass_tag "$tgt" "$lev" "$oml" "$deny")" "$gen" "$tgen" "$tgt" "$lev" "$oml" "$deny" "$asan" "$jf" &
        n=$((n + 1))
        if [ "$n" -ge "$JOBS" ]; then wait -n; n=$((n - 1)); fi
    done <<< "$PASSES"
    wait
}

# the FAIL lines of a pass directory (every log), one per line
pass_fails() {
    cat "$1"/gen.log "$1"/tgen.log "$1"/join.log "$1"/run.log "$1"/asan.log 2>/dev/null \
        | grep -E '^FAIL|ERROR: AddressSanitizer|runtime error:' || true
}

# value KEYPATH: one counter of a pass (g. j. d. a. keys; d./a. `name` cells, `name.disc` the disc count)
value() {
    local d="$1" key="$2" k="${2#*.}" f line
    case "$key" in
    g.*) line=$(grep -m1 '^G2CGEN ' "$d/gen.log") ;;
    j.*) line=$(grep -m1 '^G2CJOIN ' "$d/join.log") ;;
    d.*|a.*) f="$d/run.log"; [ "${key%%.*}" = a ] && f="$d/asan.log"
         line=$(grep -m1 '^G2C cells' "$f" 2>/dev/null | sed -E 's#([a-z0-9_]+)=([0-9]+)/([0-9]+)#\1=\2 \1.disc=\3#g') ;;
    esac
    echo " $line " | grep -oE " $k=[0-9]+ " | head -1 | sed -E 's/.*=([0-9]+) $/\1/' || echo ""
}

# floors ROOTDIR: one FLOOR line per floor below its literal; prints "FLOORS ok fail skipped"
floors() {
    local r="$1" ok=0 bad=0 sk=0 tag key min v kv rest
    while read -r tag rest; do
      [ -n "$tag" ] || continue
      for kv in $rest; do
        key="${kv%:*}" min="${kv##*:}"
        if [ -f "$r/$tag/textonly" ] && { [ "${key%%.*}" = d ] || [ "${key%%.*}" = a ]; }; then sk=$((sk + 1)); continue; fi
        if [ "${key%%.*}" = a ] && [ -n "${G2PC_NOASAN:-}${PLANTMODE:-}" ]; then sk=$((sk + 1)); continue; fi
        v=$(value "$r/$tag" "$key")
        if [ -z "$v" ]; then echo "FAIL FLOOR: $tag $key: no count printed"; bad=$((bad + 1))
        elif [ "$v" -lt "$min" ]; then echo "FAIL FLOOR: $tag $key = $v < floor $min"; bad=$((bad + 1))
        else ok=$((ok + 1)); fi
      done
    done <<< "$FLOORS"
    echo "FLOORS $ok $bad $sk"
}

# the design's populations this host may not draw (summed over the passes that EXECUTE here): UNREACHED, named
unreached() {
    local r="$1" key name v sum d
    while IFS='|' read -r key name; do
        sum=0
        for d in "$r"/*/; do
            [ -f "$d/textonly" ] && continue
            [ -f "$d/gen.log" ] || continue
            v=$(value "${d%/}" "$key"); sum=$((sum + ${v:-0}))
        done
        [ "$sum" = 0 ] && echo "UNREACHED: $name ($key is 0 on every pass this host executes)"
    done <<'EOF'
j.c_rung|THE EXACT CHECK on a run landmark whose FUNC carries a SIMD rung (P4 why=rung): rungs exist only at x86 targets
j.prefix_rung|a PREFIX-slot rung on an executed pass
j.cmt_PC2_whole|a PC2 whole-run comment
j.cmt_PC1_stretch|a PC1 stretch-branch comment
j.every|fn-every-pos BODY sites
j.mfind|fn-mfind BODY sites (the `mfind` lever)
j.member_sites|member-landmark sites (precheck_assign_byte)
EOF
}

# ===== --plant / --plants ===========================================================================================
# plant_spec ID: one line per edit, FILE@@FROM@@TO (FILE src/<kit file>, gen/g2_pctx_gen.c; `@N@` a newline), or
# `JOIN@@--drop oml` (the join's derivation planted). Each FROM must match its file EXACTLY ONCE.
plant_spec() {
    case "$1" in
    pctx-no-bound) echo 'src/ofsskip.c@@    o->puts(o->u, bnd.p);@@    o->puts(o->u, "1");' ;;
    pctx-bound-member-only) echo 'src/ofsskip.c@@    o->puts(o->u, bnd.p);@@    o->puts(o->u, strcmp(cand, "cand") ? bnd.p : "1");' ;;
    pctx-bound-run-only) echo 'src/ofsskip.c@@    o->puts(o->u, bnd.p);@@    o->puts(o->u, strcmp(cand, "cand") ? "1" : bnd.p);' ;;
    pctx-off-by-one) echo 'src/ofsskip.c@@set_at(art, o, subj, cand, -(int32_t)d, ctx->set@@set_at(art, o, subj, cand, -(int32_t)d + 1, ctx->set' ;;
    pctx-chain-short) echo 'src/ofsskip.c@@for (unsigned d = ctx->w; d >= 1; d--)@@for (unsigned d = ctx->w - 1; d >= 1; d--)' ;;
    pctx-skip-inner) echo 'src/ofsskip.c@@for (unsigned d = ctx->w; d >= 1; d--)@@for (unsigned d = ctx->w; d >= 2; d--)' ;;
    pctx-origin-scan) echo 'src/ofsskip.c@@        if (kit_ctx_chain(art, o, "subject", "cand", x->ctx)) return -1;@@        char oc[48]; snprintf(oc, sizeof oc, "(cand + %d)", x->k > 0 ? x->k : 0);@N@        if (kit_ctx_chain(art, o, "subject", oc, x->ctx)) return -1;' ;;
    pctx-floor-lo) echo 'src/precheck.c@@        if (kit_ctx_chain(art, o, subj.p, cand.p, pc->ctx)) return -1;@@        kit_out(o, "%s - %u >= %s && ", cand.p, pc->ctx->w, h->lo);@N@        if (kit_ctx_chain(art, o, subj.p, cand.p, pc->ctx)) return -1;' ;;
    pctx-floor-run) echo 'src/ofsskip.c@@        o->puts(o->u, " && (");@@        kit_out(o, " && (cand >= pos + %u) && (", x->ctx->w);' ;;
    pctx-wrong-entry) echo 'src/presence.c@@    if (s->preds[s->ret_pred].fn_ref) return kit_pres_run(s);@N@    return s->ret_pred == 0 ? kit_pres_head(s, cls) : -1;@@    (void)cls; if (s->preds[s->ret_pred].fn_ref) return 0;@N@    return s->ret_pred == 0 ? 0 : -1;' ;;
    pctx-rest-leak) echo 'src/precheck.c@@            set_rest(h, s, i, o);@@            if (r->pc.row == KIT_PC1 && r->pc.ctx) { mf_hooks rh = *h; rh.result = "rq_leak"; rh.result_decl = "size_t "; kit_out(o, "%s{\n", h->indent); if (landmark(art, handle, &rh, only_byte(&s->preds[i]), &r->pc, o)) return -1; kit_out(o, "%s}\n", h->indent); }@N@            set_rest(h, s, i, o);' ;;
    pctx-trace-lies) echo 'src/presence.c@@    r->pc.ctx = cp;@@    r->pc.ctx = NULL; (void)cp;' ;;
    pctx-deny-ignored) echo 'src/presence.c@@{ &pc1_ct, pc1_holds, "pres-ctx" },@@{ &pc1_ct, pc1_holds, NULL },' ;;
    pctx-never-pc1) echo 'src/presence.c@@    return pc_render_keeps(x->render) && pc_body_scalar(x->body) && x->rungs == 0;@@    return 0 && pc_render_keeps(x->render) && pc_body_scalar(x->body) && x->rungs == 0;' ;;
    pctx-generic-pc1) echo 'src/presence.c@@    return pc_render_keeps(x->render) && pc_body_scalar(x->body) && x->rungs == 0;@@    return pc_body_scalar(x->body) && x->rungs == 0;' ;;
    pctx-pc-reask)
        echo 'src/compose.c@@!r->wplan && !r->pc.decided && kit_pc_asks(@@!r->wplan && kit_pc_asks('
        echo 'src/presence.c@@    if (r->pc.decided)@N@        return kit_fail(art, "presence: the@@    if (0)@N@        return kit_fail(art, "presence: the' ;;
    pctx-ask-everywhere)
        echo 'src/compose.c@@!r->pc.decided && kit_pc_asks(&r->site, &r->cls) &&@@!r->pc.decided && kit_pres_landmark(&r->site, &r->cls) >= 0 &&'
        echo 'src/presence.c@@    if (c.w < 1 || c.w > MF_MAX_BACK)@N@        return kit_fail(art, "presence: the `pc` table asked with no stated@@    if (c.w > MF_MAX_BACK)@N@        return kit_fail(art, "presence: the `pc` table asked with no stated' ;;
    pctx-rung-by-target) echo 'src/ofsskip.c@@body->ct->row,@N@                   pl->nr))@@body->ct->row,@N@                   art->target && art->target->family ? 1u : pl->nr))' ;;
    pctx-loop-under-deny)
        echo 'src/precheck.c@@    if (pc->row == KIT_PC1 && pc->ctx) {@@    if (pc->decided) {'
        echo 'src/precheck.c@@        if (kit_ctx_chain(art, o, subj.p, cand.p, pc->ctx)) return -1;@@        if (pc->ctx ? kit_ctx_chain(art, o, subj.p, cand.p, pc->ctx) : (o->puts(o->u, "1"), 0)) return -1;' ;;
    pctx-comment-pc2) echo 'src/precheck.c@@    if (pc && pc->row == KIT_PC1 && pc->ctx) {@N@        unsigned w = pc->ctx->w;@@    if (pc && pc->decided) {@N@        unsigned w = pc->ctx ? pc->ctx->w : 1;' ;;
    pctx-comment-before-decide) echo 'src/precheck.c@@        if (ofs_fn_decide(art, handle, s, h, p, r->fns[i], o, lm_part, &pl)) return -1;@N@        run_comment(h, p, i, part++ > 0,@N@                    run >= 0 ? kit_pres_run_span(s, run).len : p->term[0].run_len,@N@                    lm_part ? &r->pc : NULL, o);@@        run_comment(h, p, i, part++ > 0,@N@                    run >= 0 ? kit_pres_run_span(s, run).len : p->term[0].run_len,@N@                    lm_part ? &r->pc : NULL, o);@N@        if (ofs_fn_decide(art, handle, s, h, p, r->fns[i], o, lm_part, &pl)) return -1;' ;;
    pctx-rung-checked) echo 'src/ofsskip.c@@body->ct->row,@N@                   pl->nr))@@body->ct->row,@N@                   0))' ;;
    pctx-cmt-closed) echo 'gen/g2_pctx_gen.c@@{ (void)tier; cbuf *c = u; c->in = 1; ck_put(c, "/*"); return 1; }@@{ (void)tier; (void)u; return 0; }' ;;
    pctx-no-member-sites) echo 'gen/g2_pctx_gen.c@@g->kind = r < 30 ? K_MEMBER :@@g->kind = r < 30 ? K_RUN :' ;;
    pctx-no-every-pos) echo 'gen/g2_pctx_gen.c@@b < 11 ? B_PAIR : B_EVERY;@@b < 11 ? B_PAIR : B_MEMCHRK;' ;;
    ctl-oml) echo 'JOIN@@--drop oml' ;;
    *) return 1 ;;
    esac
}
# plant_expect ID: the FAIL-line pattern (grep -E) naming the detector the plant is FOR
plant_expect() {
    case "$1" in
    pctx-no-bound) echo 'EXACT: layout L .* FAULTED' ;;
    pctx-bound-member-only) echo '\(run PC1 w=[0-9]+\): EXACT: layout L .* FAULTED' ;;
    pctx-bound-run-only) echo '\(member PC1 w=[0-9]+\): EXACT: layout L .* FAULTED' ;;
    pctx-off-by-one) echo 'PC1 w=[0-9]+\): EXACT: layout U ' ;;
    pctx-chain-short|pctx-skip-inner) echo 'PC1 w=[0-9]+\): EXACT: layout U (entry|re-entry) class single' ;;
    pctx-origin-scan) echo '\(run PC1 w=[0-9]+\): EXACT: layout U ' ;;
    pctx-floor-lo) echo '\(member PC1 w=[0-9]+\): EXACT: layout U (entry|re-entry) class (belowlo|reentry_c1)' ;;
    pctx-floor-run) echo '\(run PC1 w=[0-9]+\): EXACT: layout U (entry|re-entry) class ominbelow' ;;
    pctx-wrong-entry) echo 'PC1 w=[0-9]+\): EXACT: layout U ' ;;
    pctx-rest-leak) echo 'PC1 w=[0-9]+\): EXACT: layout U (entry|re-entry) class restfail' ;;
    pctx-trace-lies|pctx-never-pc1) echo 'PC1 w=[0-9]+\): EXACT: layout U ' ;;
    pctx-deny-ignored) echo 'deny-pres-ctx site [0-9]+ \((member|run) PC2 w=[0-9]+\): EXACT' ;;
    pctx-generic-pc1) echo 'oml0\.deny-0 site [0-9]+: PC: .END table=pc chosen=PC1.' ;;
    pctx-pc-reask) echo ': ASKS: 2 ' ;;
    pctx-ask-everywhere) echo 'ASKS: 1 .*\(w0 site' ;;
    pctx-rung-by-target) echo 'armv8-a\.default\.oml1\.deny-0 site [0-9]+ \(run PC1 w=[0-9]+\): EXACT' ;;
    pctx-loop-under-deny) echo 'deny-pres-ctx site [0-9]+: IDENTITY' ;;
    pctx-comment-pc2) echo 'deny-pres-ctx site [0-9]+: COMMENT: the PC2' ;;
    pctx-comment-before-decide) echo 'COMMENT: the PC1 comment' ;;
    pctx-rung-checked) echo 'x86-64.* mf_define: .*rule P4' ;;
    pctx-cmt-closed) echo 'FAIL FLOOR: .* j\.cmt_' ;;
    pctx-no-member-sites) echo 'FAIL FLOOR: .* j\.member_sites ' ;;
    pctx-no-every-pos) echo 'FAIL FLOOR: .* j\.every ' ;;
    ctl-oml) echo 'oml0\.deny-0 site [0-9]+: (RENDER|PC|IDENTITY)' ;;
    esac
}
PLANTS="pctx-no-bound pctx-bound-member-only pctx-bound-run-only pctx-off-by-one pctx-chain-short pctx-skip-inner
pctx-origin-scan pctx-floor-lo pctx-floor-run pctx-wrong-entry pctx-rest-leak pctx-trace-lies pctx-deny-ignored
pctx-never-pc1 pctx-generic-pc1 pctx-pc-reask pctx-ask-everywhere pctx-rung-by-target pctx-loop-under-deny
pctx-comment-pc2 pctx-comment-before-decide pctx-cmt-closed pctx-rung-checked pctx-no-member-sites
pctx-no-every-pos ctl-oml"

# apply_plant ID DIR: DIR/src (a copy of memfn/src) and DIR/gen.c (of the generator) with the plant's edits;
# prints the join flags; non-zero (a message) when an edit does not match exactly once
apply_plant() {
    local id="$1" d="$2"
    cp -R "$ROOT/memfn/src" "$d/src"; cp "$G2/g2_pctx_gen.c" "$d/gen.c"
    plant_spec "$id" | python3 -I -c '
import sys
d = sys.argv[1]
flags = []
for ln in sys.stdin.read().splitlines():
    f, rest = ln.split("@@", 1)
    if f == "JOIN":
        flags.append(rest); continue
    frm, to = rest.split("@@", 1)
    frm, to = frm.replace("@N@", "\n"), to.replace("@N@", "\n")
    p = d + "/" + ("gen.c" if f.startswith("gen/") else f)
    s = open(p).read()
    if s.count(frm) != 1:
        sys.exit("plant edit FROM matches %d times in %s: %r" % (s.count(frm), f, frm[:80]))
    open(p, "w").write(s.replace(frm, to))
print(" ".join(flags))
' "$d"
}

if [ "${1:-}" = --plant ] || [ "${1:-}" = --plants ]; then
    PLANTMODE=1
    if [ "$1" = --plant ]; then IDS="${2:?--plant ID}"; else IDS="$PLANTS"; fi
    for id in $IDS; do plant_spec "$id" > /dev/null || fail_setup "no plant $id"; done
    kit_objs "$ROOT/memfn/src" "$WORK/kp0" || fail_setup "the kit does not compile"
    kit_objs "$ROOT/memfn/src" "$WORK/kt0" -DMF_TRACE || fail_setup "the trace kit does not compile"
    plant_one() {
        local id="$1" d="$WORK/plant.$id" jf f b
        mkdir -p "$d/kp" "$d/kt" "$d/run"
        jf=$(apply_plant "$id" "$d") || { echo "PLANT $id SETUP-FAIL: $jf" > "$d/verdict"; return; }
        cp "$WORK"/kp0/*.o "$d/kp/"; cp "$WORK"/kt0/*.o "$d/kt/"
        for f in "$d"/src/*.c; do
            b=$(basename "${f%.c}")
            cmp -s "$f" "$ROOT/memfn/src/$b.c" && continue
            "$CC" -std=gnu11 -O1 -I"$ROOT/memfn/include" -c -o "$d/kp/$b.o" "$f" 2> "$d/build.err" \
                && "$CC" -std=gnu11 -O1 -DMF_TRACE -I"$ROOT/memfn/include" -c -o "$d/kt/$b.o" "$f" 2>> "$d/build.err" \
                || { echo "PLANT $id SETUP-FAIL: the planted kit does not compile: $(head -3 "$d/build.err")" > "$d/verdict"; return; }
        done
        build_gen "$d/gen.c" "$d/gen" "$d"/kp/*.o > "$d/build.err" 2>&1 \
            && build_gen "$d/gen.c" "$d/tgen" "$d"/kt/*.o >> "$d/build.err" 2>&1 \
            || { echo "PLANT $id SETUP-FAIL: the generator does not build: $(head -3 "$d/build.err")" > "$d/verdict"; return; }
        JOBS=11 all_passes "$d/run" "$d/gen" "$d/tgen" 0 "$jf"
        { for p in "$d"/run/*/; do pass_fails "${p%/}"; done; floors "$d/run" | grep '^FAIL'; } > "$d/fails"
        local pat red; pat=$(plant_expect "$id")
        red=$(grep -E -m1 -- "$pat" "$d/fails")
        if [ -n "$red" ]; then echo "PLANT $id RED   (${pat}): $red"
        elif [ -s "$d/fails" ]; then echo "PLANT $id RED BUT NOT BY ITS DETECTOR (${pat}): $(head -1 "$d/fails")"
        else echo "PLANT $id GREEN (NOT DETECTED)"; fi > "$d/verdict"
    }
    n=0
    for id in $IDS; do
        plant_one "$id" &
        n=$((n + 1)); if [ "$n" -ge "${G2PC_PLANT_JOBS:-3}" ]; then wait -n; n=$((n - 1)); fi
    done
    wait
    bad=0
    for id in $IDS; do
        v=$(cat "$WORK/plant.$id/verdict" 2>/dev/null || echo "PLANT $id SETUP-FAIL: no verdict")
        echo "$v" | cut -c1-400
        case "$v" in "PLANT $id RED   "*) ;; *) bad=$((bad + 1)) ;; esac
    done
    echo "plants: $(echo $IDS | wc -w | tr -d ' ') named, $bad not detected by their detector"
    [ "$bad" = 0 ]; exit $?
fi

# ===== the family ===================================================================================================
[ -f "$LIB" ] || fail_setup "no kit archive $LIB"
cp "$LIB" "$WORK/kit.a"
kit_objs "$ROOT/memfn/src" "$WORK/trk" -DMF_TRACE || fail_setup "the trace kit (-DMF_TRACE) does not compile"
build_gen "$G2/g2_pctx_gen.c" "$WORK/gen" "$WORK/kit.a" || fail_setup "the generator does not build"
build_gen "$G2/g2_pctx_gen.c" "$WORK/tgen" "$WORK"/trk/*.o || fail_setup "the trace generator does not build"

# --reach: the mech rows' witness probe (R-55 LC-1b, S4670-S4679), the clean tree's kit: the generic default
# pass and its `no-pres-ctx` deny pass, generators and join only (no driver, no ASan); one REACH- token per
# population a row's detector reads, printed only where the join counted it
if [ "${1:-}" = --reach ]; then
    PASSES="generic 0 1 0
generic 0 1 pres-ctx"
    all_passes "$WORK/run" "$WORK/gen" "$WORK/tgen" 0 ""
    jv() { grep -m1 '^G2CJOIN ' "$WORK/run/$1/join.log" 2>/dev/null | grep -oE " $2=[0-9]+" | cut -d= -f2; }
    d=generic.default.oml1.deny-0; x=generic.default.oml1.deny-pres-ctx
    [ "$(jv $d member_sites)" -gt 0 ] 2>/dev/null && [ "$(jv $d pc1)" -gt 0 ] && echo "REACH-G2PC-MEMBER-PC1"
    [ "$(jv $d memchr_k0)" -gt 0 ] 2>/dev/null && [ "$(jv $d pair)" -gt 0 ] && echo "REACH-G2PC-RUN-PC1"
    [ "$(jv $d every)" -gt 0 ] 2>/dev/null && echo "REACH-G2PC-EVERY-POS"
    [ "$(jv $d cmt_PC1_whole)" -gt 0 ] 2>/dev/null && echo "REACH-G2PC-COMMENT-PC1"
    [ "$(jv $x c_deny)" -gt 0 ] 2>/dev/null && [ "$(jv $x cmt_PC2_whole)" -gt 0 ] && echo "REACH-G2PC-DENY"
    exit 0
fi
asan=1; [ -n "${G2PC_NOASAN:-}" ] && asan=0
all_passes "$WORK/run" "$WORK/gen" "$WORK/tgen" "$asan" ""

tp=0 tf=0 textonly=0
counts() { local p f; p=$(grep -m1 '^checks passed:' "$1" 2>/dev/null | grep -oE '[0-9]+'); f=$(grep -m1 '^checks failed:' "$1" 2>/dev/null | grep -oE '[0-9]+'); echo "${p:-x} ${f:-x}"; }
while read -r tgt lev oml deny; do
    tag=$(pass_tag "$tgt" "$lev" "$oml" "$deny"); d="$WORK/run/$tag"
    pass_fails "$d" | head -12
    line="PASS $tag:"
    for lg in join run asan; do
        [ -f "$d/$lg.log" ] || continue
        read -r p f <<< "$(counts "$d/$lg.log")"
        line="$line $lg $p/$f"
        if [ "$p" = x ] || [ "$f" = x ]; then tf=$((tf + 1)); echo "FAIL $tag: the $lg step printed no counts"; continue; fi
        tp=$((tp + p)); tf=$((tf + f))
    done
    gfl=$(cat "$d/gen.log" "$d/tgen.log" 2>/dev/null | grep -cE '^FAIL' || true)
    tp=$((tp + 1)); [ "${gfl:-0}" -gt 0 ] && { tp=$((tp - 1)); tf=$((tf + gfl)); }
    [ -f "$d/textonly" ] && { line="$line TEXT-ONLY (another family's target: the driver SKIPPED, counted)"; textonly=$((textonly + 1)); }
    echo "$line generator-fails ${gfl:-0}"
    grep -m1 '^G2CJOIN ' "$d/join.log" | cut -c1-600
    grep -m1 '^G2C cells' "$d/run.log" 2>/dev/null | cut -c1-600
done <<< "$PASSES"
read -r _ fo fb fs <<< "$(floors "$WORK/run" | tee "$WORK/floors.log" | tail -1)"
grep '^FAIL' "$WORK/floors.log"
echo "floors: $fo held, $fb below, $fs skipped (a text-only pass's driver floors, or ASan off)"
tp=$((tp + fo)); tf=$((tf + fb))
unreached "$WORK/run"
echo "text-only passes: $textonly"
echo "checks passed: $tp"
echo "checks failed: $tf"
[ "$tf" = 0 ]
