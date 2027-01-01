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
#   --reach                 the mech rows' witness probe (the S4670-S4697 rows' SAB_REACH): the generic default,
#                           `no-pres-ctx`, `no-precheck-assign-byte` and on_miss_leaves 0 passes and the x86-64-v3
#                           default pass (text-only where it cannot run: the join is all it reads), generators and
#                           join only, printing a REACH-G2PC-* token per population counted.
#
# Env: CC (tests/lib/cc_resolve.sh), LIB, TMPDIR, G2PC_SITES (sites per pass, default 600), G2PC_SEED,
# G2PC_JOBS (parallel passes, default 6; per plant in plant mode, default 11), G2PC_PLANT_JOBS (plants at once,
# default 3), G2PC_NOASAN, G2PC_KEEP (keep the work directory).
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

# --- the floors (K35): each literal is the count measured on the Linux dev box (x86-64, gcc 15.2) less ~10% (house
# margin, int(0.9 * count), at least 1), seed 20261220, 600 sites per pass. MEASURED 2026-12-20 by lane lc1bland (the
# landing of kit LC-1b, 87794f68d), three runs, identical to the unit. The first pin (lane lc1b, Mac aarch64, gcc-16,
# no margin) measured the SAME counts on every key it had: the generator and the join are host-independent, and the
# cells' counts are seed-fixed. On Linux the x86-64-v3 and x86-64 passes EXECUTE, so their d./a. floors are pinned
# here for the first time (their counts equal the generic pass's); armv8-a is text-only there, so ITS d./a. floors
# skip on Linux and stay at the Mac-measured count less the same margin. Keys: g. the generator's G2CGEN census,
# j. the join's G2CJOIN reach line, d. the plain driver's `G2C cells` (name = cells, name.disc = cells whose two
# readings differ), a. the ASan driver's. A line `TAG KEY:MIN KEY:MIN ...` (a count measured 0 has no floor; see
# UNREACHED).
# 2026-12-22, lane keepbyte2 (R-58, the PRES row PL): no floor lowered. PL put a byte test in front of five runs vrun
# used to serve alone (sites 129 166 221 301 437), so j.c_rung, j.pc2, j.prefix_rung and j.cmt_PC2_masked read 24 < 26;
# the generator's odd run-landmark sites now deny PL (`no-lone-byte`) and four of the five are back. Two keys added,
# same margin: g.run_nolone (131), and g.run_led (37), the even run sites with a member in front of the run: with PL
# dead it reads 24, below its floor.
FLOORS="
x86-64-v3.default.oml1.deny-0 g.member:171 g.run:247 g.onmiss:55 g.w0:64 g.lm_not0:86 g.member_runabsent:131 g.member_declined:40 g.twins:540 g.twin_eq:146 g.firewall:540 g.cmt_renders:247 g.k0:68 g.k1:128 g.run_negomin:126 g.run_nolone:117 g.run_led:33 g.ctx_one:1631 g.ctx_cube:1193 g.ctx_wide:1417 g.ctx_all:451 j.asked:419 j.pc1:393 j.pc2:26 j.member_sites:171 j.lm_not0:86 j.memchr_k0:54 j.memchr_k1:91 j.pair:51 j.every:50 j.prefix_rung:26 j.c_rung:26 j.c_role:98 j.role_records:569 j.twins:540 j.cmt_PC1_masked:25 j.cmt_PC1_nterm:22 j.cmt_PC1_scanless:50 j.cmt_PC1_stretch:9 j.cmt_PC1_whole:113 j.cmt_PC2_masked:26 d.member_firstfail:504 d.member_firstfail.disc:504 d.member_single:2033 d.member_single.disc:2033 d.member_clow:753 d.member_clow.disc:526 d.member_belowlo:629 d.member_belowlo.disc:1 d.member_reentry_c1:611 d.member_reentry_c1.disc:3 d.member_restfail:248 d.member_restfail.disc:2 d.member_random:2516 d.member_random.disc:1166 d.run_firstfail:737 d.run_firstfail.disc:737 d.run_single:3053 d.run_single.disc:3053 d.run_clow:909 d.run_clow.disc:747 d.run_belowlo:823 d.run_belowlo.disc:1 d.run_reentry_c1:804 d.run_reentry_c1.disc:1 d.run_ominbelow:423 d.run_restfail:367 d.run_random:3294 d.run_random.disc:413 d.wd_pairs:32 a.member_firstfail:504 a.member_firstfail.disc:504 a.member_single:2033 a.member_single.disc:2033 a.member_clow:753 a.member_clow.disc:526 a.run_firstfail:737 a.run_firstfail.disc:737 a.run_single:3053 a.run_single.disc:3053 a.run_clow:909 a.run_clow.disc:747
x86-64-v3.mfind.oml1.deny-0 g.member:171 g.run:247 g.onmiss:55 g.w0:64 g.lm_not0:86 g.member_runabsent:131 g.member_declined:40 g.twins:540 g.twin_eq:292 g.firewall:540 g.cmt_renders:247 g.k0:68 g.k1:128 g.run_negomin:126 g.run_nolone:117 g.run_led:33 g.ctx_one:1631 g.ctx_cube:1193 g.ctx_wide:1417 g.ctx_all:451 j.asked:419 j.pc1:247 j.pc2:171 j.member_sites:171 j.lm_not0:86 j.pair:51 j.every:50 j.mfind:145 j.prefix_rung:163 j.c_body:145 j.c_rung:26 j.c_role:98 j.role_records:569 j.twins:540 j.cmt_PC1_masked:25 j.cmt_PC1_scanless:50 j.cmt_PC2_masked:26 j.cmt_PC2_nterm:22 j.cmt_PC2_stretch:9 j.cmt_PC2_whole:113 d.member_firstfail:504 d.member_firstfail.disc:504 d.member_single:2033 d.member_single.disc:2033 d.member_clow:753 d.member_clow.disc:526 d.member_belowlo:629 d.member_belowlo.disc:1 d.member_reentry_c1:611 d.member_reentry_c1.disc:3 d.member_restfail:248 d.member_restfail.disc:2 d.member_random:2516 d.member_random.disc:1166 d.run_firstfail:737 d.run_firstfail.disc:737 d.run_single:3053 d.run_single.disc:3053 d.run_clow:909 d.run_clow.disc:747 d.run_belowlo:823 d.run_belowlo.disc:1 d.run_reentry_c1:804 d.run_reentry_c1.disc:1 d.run_ominbelow:423 d.run_restfail:367 d.run_random:3294 d.run_random.disc:413 d.wd_pairs:32 a.member_firstfail:504 a.member_firstfail.disc:504 a.member_single:2033 a.member_single.disc:2033 a.member_clow:753 a.member_clow.disc:526 a.run_firstfail:737 a.run_firstfail.disc:737 a.run_single:3053 a.run_single.disc:3053 a.run_clow:909 a.run_clow.disc:747
x86-64.default.oml1.deny-0 g.member:171 g.run:247 g.onmiss:55 g.w0:64 g.lm_not0:86 g.member_runabsent:131 g.member_declined:40 g.twins:540 g.twin_eq:146 g.firewall:540 g.cmt_renders:247 g.k0:68 g.k1:128 g.run_negomin:126 g.run_nolone:117 g.run_led:33 g.ctx_one:1631 g.ctx_cube:1193 g.ctx_wide:1417 g.ctx_all:451 j.asked:419 j.pc1:393 j.pc2:26 j.member_sites:171 j.lm_not0:86 j.memchr_k0:54 j.memchr_k1:91 j.pair:51 j.every:50 j.prefix_rung:26 j.c_rung:26 j.c_role:98 j.role_records:569 j.twins:540 j.cmt_PC1_masked:25 j.cmt_PC1_nterm:22 j.cmt_PC1_scanless:50 j.cmt_PC1_stretch:9 j.cmt_PC1_whole:113 j.cmt_PC2_masked:26 d.member_firstfail:504 d.member_firstfail.disc:504 d.member_single:2033 d.member_single.disc:2033 d.member_clow:753 d.member_clow.disc:526 d.member_belowlo:629 d.member_belowlo.disc:1 d.member_reentry_c1:611 d.member_reentry_c1.disc:3 d.member_restfail:248 d.member_restfail.disc:2 d.member_random:2516 d.member_random.disc:1166 d.run_firstfail:737 d.run_firstfail.disc:737 d.run_single:3053 d.run_single.disc:3053 d.run_clow:909 d.run_clow.disc:747 d.run_belowlo:823 d.run_belowlo.disc:1 d.run_reentry_c1:804 d.run_reentry_c1.disc:1 d.run_ominbelow:423 d.run_restfail:367 d.run_random:3294 d.run_random.disc:413 d.wd_pairs:32 a.member_firstfail:504 a.member_firstfail.disc:504 a.member_single:2033 a.member_single.disc:2033 a.member_clow:753 a.member_clow.disc:526 a.run_firstfail:737 a.run_firstfail.disc:737 a.run_single:3053 a.run_single.disc:3053 a.run_clow:909 a.run_clow.disc:747
x86-64.mfind.oml1.deny-0 g.member:171 g.run:247 g.onmiss:55 g.w0:64 g.lm_not0:86 g.member_runabsent:131 g.member_declined:40 g.twins:540 g.twin_eq:292 g.firewall:540 g.cmt_renders:247 g.k0:68 g.k1:128 g.run_negomin:126 g.run_nolone:117 g.run_led:33 g.ctx_one:1631 g.ctx_cube:1193 g.ctx_wide:1417 g.ctx_all:451 j.asked:419 j.pc1:247 j.pc2:171 j.member_sites:171 j.lm_not0:86 j.pair:51 j.every:50 j.mfind:145 j.prefix_rung:160 j.c_body:145 j.c_rung:26 j.c_role:98 j.role_records:569 j.twins:540 j.cmt_PC1_masked:25 j.cmt_PC1_scanless:50 j.cmt_PC2_masked:26 j.cmt_PC2_nterm:22 j.cmt_PC2_stretch:9 j.cmt_PC2_whole:113 d.member_firstfail:504 d.member_firstfail.disc:504 d.member_single:2033 d.member_single.disc:2033 d.member_clow:753 d.member_clow.disc:526 d.member_belowlo:629 d.member_belowlo.disc:1 d.member_reentry_c1:611 d.member_reentry_c1.disc:3 d.member_restfail:248 d.member_restfail.disc:2 d.member_random:2516 d.member_random.disc:1166 d.run_firstfail:737 d.run_firstfail.disc:737 d.run_single:3053 d.run_single.disc:3053 d.run_clow:909 d.run_clow.disc:747 d.run_belowlo:823 d.run_belowlo.disc:1 d.run_reentry_c1:804 d.run_reentry_c1.disc:1 d.run_ominbelow:423 d.run_restfail:367 d.run_random:3294 d.run_random.disc:413 d.wd_pairs:32 a.member_firstfail:504 a.member_firstfail.disc:504 a.member_single:2033 a.member_single.disc:2033 a.member_clow:753 a.member_clow.disc:526 a.run_firstfail:737 a.run_firstfail.disc:737 a.run_single:3053 a.run_single.disc:3053 a.run_clow:909 a.run_clow.disc:747
generic.default.oml1.deny-0 g.member:171 g.run:247 g.onmiss:55 g.w0:64 g.lm_not0:86 g.member_runabsent:131 g.member_declined:40 g.twins:540 g.twin_eq:120 g.firewall:540 g.cmt_renders:247 g.k0:68 g.k1:128 g.run_negomin:126 g.run_nolone:117 g.run_led:33 g.ctx_one:1631 g.ctx_cube:1193 g.ctx_wide:1417 g.ctx_all:451 j.asked:419 j.pc1:419 j.member_sites:171 j.lm_not0:86 j.memchr_k0:54 j.memchr_k1:91 j.pair:51 j.every:50 j.c_role:98 j.role_records:569 j.twins:540 j.cmt_PC1_masked:51 j.cmt_PC1_nterm:22 j.cmt_PC1_scanless:50 j.cmt_PC1_stretch:9 j.cmt_PC1_whole:113 d.member_firstfail:504 d.member_firstfail.disc:504 d.member_single:2033 d.member_single.disc:2033 d.member_clow:753 d.member_clow.disc:526 d.member_belowlo:629 d.member_belowlo.disc:1 d.member_reentry_c1:611 d.member_reentry_c1.disc:3 d.member_restfail:248 d.member_restfail.disc:2 d.member_random:2516 d.member_random.disc:1166 d.run_firstfail:737 d.run_firstfail.disc:737 d.run_single:3053 d.run_single.disc:3053 d.run_clow:909 d.run_clow.disc:747 d.run_belowlo:823 d.run_belowlo.disc:1 d.run_reentry_c1:804 d.run_reentry_c1.disc:1 d.run_ominbelow:423 d.run_restfail:367 d.run_random:3294 d.run_random.disc:413 d.wd_pairs:32 a.member_firstfail:504 a.member_firstfail.disc:504 a.member_single:2033 a.member_single.disc:2033 a.member_clow:753 a.member_clow.disc:526 a.run_firstfail:737 a.run_firstfail.disc:737 a.run_single:3053 a.run_single.disc:3053 a.run_clow:909 a.run_clow.disc:747
generic.mfind.oml1.deny-0 g.member:171 g.run:247 g.onmiss:55 g.w0:64 g.lm_not0:86 g.member_runabsent:131 g.member_declined:40 g.twins:540 g.twin_eq:266 g.firewall:540 g.cmt_renders:247 g.k0:68 g.k1:128 g.run_negomin:126 g.run_nolone:117 g.run_led:33 g.ctx_one:1631 g.ctx_cube:1193 g.ctx_wide:1417 g.ctx_all:451 j.asked:419 j.pc1:273 j.pc2:145 j.member_sites:171 j.lm_not0:86 j.pair:51 j.every:50 j.mfind:145 j.c_body:145 j.c_role:98 j.role_records:569 j.twins:540 j.cmt_PC1_masked:51 j.cmt_PC1_scanless:50 j.cmt_PC2_nterm:22 j.cmt_PC2_stretch:9 j.cmt_PC2_whole:113 d.member_firstfail:504 d.member_firstfail.disc:504 d.member_single:2033 d.member_single.disc:2033 d.member_clow:753 d.member_clow.disc:526 d.member_belowlo:629 d.member_belowlo.disc:1 d.member_reentry_c1:611 d.member_reentry_c1.disc:3 d.member_restfail:248 d.member_restfail.disc:2 d.member_random:2516 d.member_random.disc:1166 d.run_firstfail:737 d.run_firstfail.disc:737 d.run_single:3053 d.run_single.disc:3053 d.run_clow:909 d.run_clow.disc:747 d.run_belowlo:823 d.run_belowlo.disc:1 d.run_reentry_c1:804 d.run_reentry_c1.disc:1 d.run_ominbelow:423 d.run_restfail:367 d.run_random:3294 d.run_random.disc:413 d.wd_pairs:32 a.member_firstfail:504 a.member_firstfail.disc:504 a.member_single:2033 a.member_single.disc:2033 a.member_clow:753 a.member_clow.disc:526 a.run_firstfail:737 a.run_firstfail.disc:737 a.run_single:3053 a.run_single.disc:3053 a.run_clow:909 a.run_clow.disc:747
armv8-a.default.oml1.deny-0 g.member:171 g.run:247 g.onmiss:55 g.w0:64 g.lm_not0:86 g.member_runabsent:131 g.member_declined:40 g.twins:540 g.twin_eq:120 g.firewall:540 g.cmt_renders:247 g.k0:68 g.k1:128 g.run_negomin:126 g.run_nolone:117 g.run_led:33 g.ctx_one:1631 g.ctx_cube:1193 g.ctx_wide:1417 g.ctx_all:451 j.asked:419 j.pc1:419 j.member_sites:171 j.lm_not0:86 j.memchr_k0:54 j.memchr_k1:91 j.pair:51 j.every:50 j.c_role:98 j.role_records:569 j.twins:540 j.cmt_PC1_masked:51 j.cmt_PC1_nterm:22 j.cmt_PC1_scanless:50 j.cmt_PC1_stretch:9 j.cmt_PC1_whole:113 d.member_firstfail:504 d.member_firstfail.disc:504 d.member_single:2033 d.member_single.disc:2033 d.member_clow:753 d.member_clow.disc:526 d.member_belowlo:629 d.member_belowlo.disc:1 d.member_reentry_c1:611 d.member_reentry_c1.disc:3 d.member_restfail:248 d.member_restfail.disc:2 d.member_random:2516 d.member_random.disc:1166 d.run_firstfail:737 d.run_firstfail.disc:737 d.run_single:3053 d.run_single.disc:3053 d.run_clow:909 d.run_clow.disc:747 d.run_belowlo:823 d.run_belowlo.disc:1 d.run_reentry_c1:804 d.run_reentry_c1.disc:1 d.run_ominbelow:423 d.run_restfail:367 d.run_random:3294 d.run_random.disc:413 d.wd_pairs:32 a.member_firstfail:504 a.member_firstfail.disc:504 a.member_single:2033 a.member_single.disc:2033 a.member_clow:753 a.member_clow.disc:526 a.run_firstfail:737 a.run_firstfail.disc:737 a.run_single:3053 a.run_single.disc:3053 a.run_clow:909 a.run_clow.disc:747
armv8-a.mfind.oml1.deny-0 g.member:171 g.run:247 g.onmiss:55 g.w0:64 g.lm_not0:86 g.member_runabsent:131 g.member_declined:40 g.twins:540 g.twin_eq:266 g.firewall:540 g.cmt_renders:247 g.k0:68 g.k1:128 g.run_negomin:126 g.run_nolone:117 g.run_led:33 g.ctx_one:1631 g.ctx_cube:1193 g.ctx_wide:1417 g.ctx_all:451 j.asked:419 j.pc1:273 j.pc2:145 j.member_sites:171 j.lm_not0:86 j.pair:51 j.every:50 j.mfind:145 j.c_body:145 j.c_role:98 j.role_records:569 j.twins:540 j.cmt_PC1_masked:51 j.cmt_PC1_scanless:50 j.cmt_PC2_nterm:22 j.cmt_PC2_stretch:9 j.cmt_PC2_whole:113 d.member_firstfail:504 d.member_firstfail.disc:504 d.member_single:2033 d.member_single.disc:2033 d.member_clow:753 d.member_clow.disc:526 d.member_belowlo:629 d.member_belowlo.disc:1 d.member_reentry_c1:611 d.member_reentry_c1.disc:3 d.member_restfail:248 d.member_restfail.disc:2 d.member_random:2516 d.member_random.disc:1166 d.run_firstfail:737 d.run_firstfail.disc:737 d.run_single:3053 d.run_single.disc:3053 d.run_clow:909 d.run_clow.disc:747 d.run_belowlo:823 d.run_belowlo.disc:1 d.run_reentry_c1:804 d.run_reentry_c1.disc:1 d.run_ominbelow:423 d.run_restfail:367 d.run_random:3294 d.run_random.disc:413 d.wd_pairs:32 a.member_firstfail:504 a.member_firstfail.disc:504 a.member_single:2033 a.member_single.disc:2033 a.member_clow:753 a.member_clow.disc:526 a.run_firstfail:737 a.run_firstfail.disc:737 a.run_single:3053 a.run_single.disc:3053 a.run_clow:909 a.run_clow.disc:747
generic.default.oml1.deny-pres-ctx g.member:171 g.run:247 g.onmiss:55 g.w0:64 g.lm_not0:86 g.member_runabsent:131 g.member_declined:40 g.twins:540 g.twin_eq:540 g.firewall:540 g.cmt_renders:247 g.k0:68 g.k1:128 g.run_negomin:126 g.run_nolone:117 g.run_led:33 g.ctx_one:1631 g.ctx_cube:1193 g.ctx_wide:1417 g.ctx_all:451 j.asked:419 j.pc2:419 j.member_sites:171 j.lm_not0:86 j.memchr_k0:54 j.memchr_k1:91 j.pair:51 j.every:50 j.c_deny:419 j.c_role:98 j.role_records:569 j.twins:540 j.cmt_PC2_masked:51 j.cmt_PC2_nterm:22 j.cmt_PC2_scanless:50 j.cmt_PC2_stretch:9 j.cmt_PC2_whole:113 d.member_firstfail:504 d.member_firstfail.disc:504 d.member_single:2033 d.member_single.disc:2033 d.member_clow:753 d.member_clow.disc:526 d.member_belowlo:629 d.member_belowlo.disc:1 d.member_reentry_c1:611 d.member_reentry_c1.disc:3 d.member_restfail:248 d.member_restfail.disc:2 d.member_random:2516 d.member_random.disc:1166 d.run_firstfail:737 d.run_firstfail.disc:737 d.run_single:3053 d.run_single.disc:3053 d.run_clow:909 d.run_clow.disc:747 d.run_belowlo:823 d.run_belowlo.disc:1 d.run_reentry_c1:804 d.run_reentry_c1.disc:1 d.run_ominbelow:423 d.run_restfail:367 d.run_random:3294 d.run_random.disc:413 d.wd_pairs:32 a.member_firstfail:504 a.member_firstfail.disc:504 a.member_single:2033 a.member_single.disc:2033 a.member_clow:753 a.member_clow.disc:526 a.run_firstfail:737 a.run_firstfail.disc:737 a.run_single:3053 a.run_single.disc:3053 a.run_clow:909 a.run_clow.disc:747
generic.default.oml1.deny-pab g.member:171 g.run:247 g.onmiss:55 g.w0:64 g.lm_not0:86 g.member_runabsent:131 g.member_declined:40 g.twins:540 g.twin_eq:292 g.firewall:540 g.cmt_renders:247 g.k0:68 g.k1:128 g.run_negomin:126 g.run_nolone:117 g.run_led:33 g.ctx_one:1631 g.ctx_cube:1193 g.ctx_wide:1417 g.ctx_all:451 j.asked:419 j.pc1:247 j.pc2:171 j.memchr_k0:54 j.memchr_k1:91 j.pair:51 j.every:50 j.c_render:171 j.c_role:98 j.role_records:569 j.twins:540 j.cmt_PC1_masked:51 j.cmt_PC1_nterm:22 j.cmt_PC1_scanless:50 j.cmt_PC1_stretch:9 j.cmt_PC1_whole:113 d.member_firstfail:504 d.member_firstfail.disc:504 d.member_single:2033 d.member_single.disc:2033 d.member_clow:753 d.member_clow.disc:526 d.member_belowlo:629 d.member_belowlo.disc:1 d.member_reentry_c1:611 d.member_reentry_c1.disc:3 d.member_restfail:248 d.member_restfail.disc:2 d.member_random:2516 d.member_random.disc:1166 d.run_firstfail:737 d.run_firstfail.disc:737 d.run_single:3053 d.run_single.disc:3053 d.run_clow:909 d.run_clow.disc:747 d.run_belowlo:823 d.run_belowlo.disc:1 d.run_reentry_c1:804 d.run_reentry_c1.disc:1 d.run_ominbelow:423 d.run_restfail:367 d.run_random:3294 d.run_random.disc:413 d.wd_pairs:32 a.member_firstfail:504 a.member_firstfail.disc:504 a.member_single:2033 a.member_single.disc:2033 a.member_clow:753 a.member_clow.disc:526 a.run_firstfail:737 a.run_firstfail.disc:737 a.run_single:3053 a.run_single.disc:3053 a.run_clow:909 a.run_clow.disc:747
generic.default.oml0.deny-0 g.member:171 g.run:247 g.onmiss:55 g.w0:64 g.lm_not0:86 g.member_runabsent:131 g.member_declined:40 g.twins:540 g.twin_eq:540 g.firewall:540 g.cmt_renders:247 g.k0:68 g.k1:128 g.run_negomin:126 g.run_nolone:117 g.run_led:33 g.ctx_one:1631 g.ctx_cube:1193 g.ctx_wide:1417 g.ctx_all:451 j.asked:419 j.pc2:419 j.c_render:419 j.c_role:98 j.role_records:569 j.twins:540 d.member_firstfail:504 d.member_firstfail.disc:504 d.member_single:2033 d.member_single.disc:2033 d.member_clow:753 d.member_clow.disc:526 d.member_belowlo:629 d.member_belowlo.disc:1 d.member_reentry_c1:611 d.member_reentry_c1.disc:3 d.member_restfail:248 d.member_restfail.disc:2 d.member_random:2516 d.member_random.disc:1166 d.run_firstfail:737 d.run_firstfail.disc:737 d.run_single:3053 d.run_single.disc:3053 d.run_clow:909 d.run_clow.disc:747 d.run_belowlo:823 d.run_belowlo.disc:1 d.run_reentry_c1:804 d.run_reentry_c1.disc:1 d.run_ominbelow:423 d.run_restfail:367 d.run_random:3294 d.run_random.disc:413 d.wd_pairs:32 a.member_firstfail:504 a.member_firstfail.disc:504 a.member_single:2033 a.member_single.disc:2033 a.member_clow:753 a.member_clow.disc:526 a.run_firstfail:737 a.run_firstfail.disc:737 a.run_single:3053 a.run_single.disc:3053 a.run_clow:909 a.run_clow.disc:747
"

pass_tag() { echo "$1.$([ "$2" = 1 ] && echo mfind || echo default).oml$3.deny-$4"; }

if [ "${1:-}" != --plant ] && [ "${1:-}" != --plants ] && [ "${1:-}" != --reach ] && [ "${1:-}" != --plant-check ] && [ $# -gt 0 ]; then
    echo "usage: run_g2_pctx.sh [--plant ID | --plants | --reach]" >&2; exit 2
fi
# no work directory for --plant-check: it execs the applier (an EXIT trap would never run) and builds nothing
if [ "${1:-}" != --plant-check ]; then
    . "$ROOT/tests/lib/keep_tmpdir.sh"
    WORK="$(mktemp -d "${TMPDIR:-/var/tmp}/g2pctx.XXXXXX")"
    if [ -n "${G2PC_KEEP:-}" ]; then echo "work directory: $WORK"; else trap 'rm -rf "$WORK"' EXIT; fi
fi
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

# ===== --plant / --plants / --plant-check ==========================================================================
# plant_spec ID: one line per edit, FILE@@FROM@@TO, FILE `src/<kit file>` or `tests/g2/g2_pctx_gen.c` (the
# generator; both under the copy's root, which mirrors memfn/), `\n` a newline; THE ONE APPLIER,
# tests/lib/plants.py, dialect `win`, applies them (each FROM exactly once). Every row of the design's list
# (landctx_design.md "G2 tests and sabotage rows", LC-1b's) is a case here. PLANT_TWINS names the ids that are
# also tests/mech/sabotages rows: the same plant, detected by this runner, which the mech arm g2pres runs through
# run_g2_pres.sh. The two that are NOT (runner-only, the design's list says why): S4686 pctx-pick-leak (its
# detector is the kit's own define refusal) and S4698 the join's control-on-the-control (it plants the join's
# flags, which no mech row can carry).
plant_spec() {
    case "$1" in
    S4670) # pctx-no-bound
        echo 'src/ofsskip.c@@    o->puts(o->u, bnd.p);@@    o->puts(o->u, "1");' ;;
    S4671) # pctx-chain-short
        echo 'src/ofsskip.c@@for (unsigned d = ctx->w; d >= 1; d--)@@for (unsigned d = ctx->w - 1; d >= 1; d--)' ;;
    S4672) # pctx-origin-scan
        echo 'src/ofsskip.c@@        if (kit_ctx_chain(art, o, "subject", "cand", x->ctx)) return -1;@@        char oc[48]; snprintf(oc, sizeof oc, "(cand + %d)", x->k > 0 ? x->k : 0);\n        if (kit_ctx_chain(art, o, "subject", oc, x->ctx)) return -1;' ;;
    S4673) # pctx-floor-lo
        echo 'src/precheck.c@@        if (kit_ctx_chain(art, o, subj.p, cand.p, pc->ctx)) return -1;@@        kit_out(o, "%s - %u >= %s && ", cand.p, pc->ctx->w, h->lo);\n        if (kit_ctx_chain(art, o, subj.p, cand.p, pc->ctx)) return -1;' ;;
    S4674) # pctx-wrong-entry
        echo 'src/presence.c@@    if (s->preds[s->ret_pred].fn_ref) return kit_pres_run(s);\n    return s->ret_pred == 0 ? kit_pres_head(s, cls) : -1;@@    (void)cls; if (s->preds[s->ret_pred].fn_ref) return 0;\n    return s->ret_pred == 0 ? 0 : -1;' ;;
    S4675) # pctx-deny-ignored
        echo 'src/presence.c@@{ &pc1_ct, pc1_holds, "pres-ctx" },@@{ &pc1_ct, pc1_holds, NULL },' ;;
    S4676) # pctx-generic-pc1
        echo 'src/presence.c@@    if (x->render != &precheck_assign_byte_arm && x->render != &precheck_assign_arm)@@    if (0)' ;;
    S4677) # pctx-comment-before-decide
        echo 'src/precheck.c@@        if (ofs_fn_decide(art, handle, s, h, p, r->fns[i], o, lm_part, &pl)) return -1;\n        run_comment(h, p, i, part++ > 0,\n                    run >= 0 ? kit_pres_run_span(s, run).len : p->term[0].run_len,\n                    lm_part ? &r->pc : NULL, o);@@        run_comment(h, p, i, part++ > 0,\n                    run >= 0 ? kit_pres_run_span(s, run).len : p->term[0].run_len,\n                    lm_part ? &r->pc : NULL, o);\n        if (ofs_fn_decide(art, handle, s, h, p, r->fns[i], o, lm_part, &pl)) return -1;' ;;
    S4678) # pctx-pc-reask
        echo 'src/compose.c@@!r->wplan && !r->pc.decided && kit_pc_asks(@@!r->wplan && kit_pc_asks('
        echo 'src/presence.c@@    if (r->pc.decided)\n        return kit_fail(art, "presence: the@@    if (0)\n        return kit_fail(art, "presence: the' ;;
    S4679) # pctx-rung-checked
        echo 'src/ofsskip.c@@body->ct,\n                   pl->nr))@@body->ct,\n                   0))' ;;
    S4680) # pctx-bound-member-only
        echo 'src/ofsskip.c@@    o->puts(o->u, bnd.p);@@    o->puts(o->u, strcmp(cand, "cand") ? "1" : bnd.p);' ;;

    S4681) # pctx-bound-run-only
        echo 'src/ofsskip.c@@    o->puts(o->u, bnd.p);@@    o->puts(o->u, strcmp(cand, "cand") ? bnd.p : "1");' ;;

    S4682) # pctx-off-by-one
        echo 'src/ofsskip.c@@set_at(art, o, subj, cand, -(int32_t)d, ctx->set@@set_at(art, o, subj, cand, -(int32_t)d + 1, ctx->set' ;;

    S4683) # pctx-skip-inner
        echo 'src/ofsskip.c@@for (unsigned d = ctx->w; d >= 1; d--)@@for (unsigned d = ctx->w; d >= 2; d--)' ;;

    S4684) # pctx-floor-run
        echo 'src/ofsskip.c@@        o->puts(o->u, " && (");@@        kit_out(o, " && cand - %u >= pos && (", x->ctx->w);' ;;

    S4685) # pctx-rest-leak
        echo 'src/precheck.c@@            set_rest(h, s, i, o);@@            set_rest(h, s, i, o);\n            for (uint32_t ri = i; ri < s->npred; ri++) { int rb = only_byte(&s->preds[ri]); for (unsigned re = 0; re < s->npspan; re++) { if ((int)re == kit_pres_run(s) || !s->pspans[re].nterm || kit_pos_first(kit_pres_member_term(&s->pspans[re])->set) != rb) continue; kit_ctx rc; kit_pres_ctx(s, re, &rc); if (rc.w >= 1 && kit_pos_count(rc.set[rc.w - 1]) == 1) kit_out(o, "%s{ const unsigned char *rq_q = (const unsigned char *)memchr(%s + %s, %d, %s - %s); if (rq_q && !(rq_q > (const unsigned char *)(%s) && rq_q[-1] == %d)) %s }", h->indent, h->s, h->lo, rb, h->n, h->lo, h->s, kit_pos_first(rc.set[rc.w - 1]), h->on_miss); } }' ;;

    S4686) # pctx-pick-leak
        echo 'src/presence.c@@    return &p->term[p->nterm ? p->nterm - 1 : 0];@@    return &p->term[0];' ;;

    S4687) # pctx-run-view
        echo 'src/presence.c@@    v.start = 0;\n    v.len = (uint16_t)(v.len - c.w);@@    return v;\n    v.start = 0;\n    v.len = (uint16_t)(v.len - c.w);' ;;

    S4688) # pctx-trace-lies
        echo 'src/presence.c@@    r->pc.ctx = cp;@@    r->pc.ctx = NULL; (void)cp;' ;;

    S4689) # pctx-never-pc1
        echo 'src/presence.c@@    return pc1_why(v) == KIT_PCW_NONE;@@    (void)v; return 0;' ;;

    S4690) # pctx-ask-everywhere
        echo 'src/compose.c@@!r->wplan && !r->pc.decided && kit_pc_asks(&r->site, &r->cls) &&@@!r->wplan && !r->pc.decided && kit_pres_landmark(&r->site, &r->cls) >= 0 &&'
        echo 'src/presence.c@@    if (c.w < 1 || c.w > MF_MAX_BACK)\n        return kit_fail(art, "presence: the `pc` table asked with no stated context");@@    if (c.w > MF_MAX_BACK)\n        return kit_fail(art, "presence: the `pc` table asked with no stated context");' ;;

    S4691) # pctx-rung-by-target
        echo 'src/ofsskip.c@@body->ct,\n                   pl->nr))@@body->ct,\n                   pl->nr ? pl->nr : (kit_target_levels(art->target) ? 1u : 0u)))' ;;

    S4692) # pctx-loop-under-deny
        echo 'src/precheck.c@@    if (pc->row == KIT_PC1 && pc->ctx) {\n        const char *pf@@    if (pc->decided) {\n        const char *pf'
        echo 'src/precheck.c@@        if (kit_ctx_chain(art, o, subj.p, cand.p, pc->ctx)) return -1;@@        if (pc->ctx ? kit_ctx_chain(art, o, subj.p, cand.p, pc->ctx) : (o->puts(o->u, "1"), 0)) return -1;' ;;

    S4693) # pctx-comment-pc2
        echo 'src/precheck.c@@    if (pc && pc->row == KIT_PC1 && pc->ctx) {\n        unsigned w = pc->ctx->w;@@    if (pc && pc->decided) {\n        unsigned w = pc->ctx ? pc->ctx->w : 1;' ;;

    S4695) # pctx-cmt-closed
        echo 'tests/g2/g2_pctx_gen.c@@static int ck_cmt_open(void *u, int tier) { (void)tier; cbuf *c = u; c->in = 1; ck_put(c, "/*"); return 1; }@@static int ck_cmt_open(void *u, int tier) { (void)tier; (void)u; return 0; }' ;;

    S4696) # pctx-no-member-sites
        echo 'tests/g2/g2_pctx_gen.c@@    g->kind = r < 30 ? K_MEMBER :@@    g->kind = r < 30 ? K_RUN :' ;;

    S4697) # pctx-no-every-pos
        echo 'tests/g2/g2_pctx_gen.c@@b < 11 ? B_PAIR : B_EVERY;@@b < 11 ? B_PAIR : B_PAIR;' ;;

    S4698) # pctx-control-oml, the control-on-the-control: the join's derivation without on_miss_leaves (plant_one passes the join `--drop oml`; the edit only marks the copy)
        echo 'tests/g2/g2_pctx_gen.c@@/* PLANT-SITE kinds */@@/* PLANT-SITE kinds (control) */' ;;
    *) return 1 ;;
    esac
}
# plant_expect ID: the FAIL-line pattern (grep -E) naming the detector the plant is FOR
plant_expect() {
    case "$1" in
    S4670) echo 'EXACT: layout L .* FAULTED' ;;
    S4671) echo 'PC1 w=[0-9]+\): EXACT: layout U (entry|re-entry) class single' ;;
    S4672) echo '\(run PC1 w=[0-9]+\): EXACT: layout U ' ;;
    S4673) echo '\(member PC1 w=[0-9]+\): EXACT: layout U (entry|re-entry) class (belowlo|reentry_c1)' ;;
    S4674) echo 'PC1 w=[0-9]+\): EXACT: layout U ' ;;
    S4675) echo 'deny-pres-ctx site [0-9]+ \((member|run) PC2 w=[0-9]+\): EXACT' ;;
    S4676) echo 'oml0\.deny-0 site [0-9]+: PC: .END table=pc chosen=PC1.' ;;
    S4677) echo 'COMMENT: the PC1 comment' ;;
    S4678) echo ': ASKS: 2 ' ;;
    S4679) echo 'x86-64.* mf_define: .*rule P4' ;;
    S4680) echo '\(member PC1 w=[0-9]+\): EXACT: layout L .*FAULTED' ;;
    S4681) echo '\(run PC1 w=[0-9]+\): EXACT: layout L .*FAULTED' ;;
    S4682) echo 'PC1 w=[0-9]+\): EXACT: layout U ' ;;
    S4683) echo 'PC1 w=[0-9]+\): EXACT: layout U (entry|re-entry) class single' ;;
    S4684) echo '\(run PC1 w=[0-9]+\): EXACT: layout U ' ;;
    S4685) echo 'EXACT: layout U |IDENTITY:' ;;
    S4686) echo 'mf_define: .*the pre-check.s parts are not its presence links. layout' ;;
    S4687) echo 'FIREWALL' ;;
    S4688) echo 'PC1 w=[0-9]+\): EXACT' ;;
    S4689) echo 'PC1 w=[0-9]+\): EXACT' ;;
    S4690) echo ': ASKS: 1 .*want 0' ;;
    S4691) echo 'x86-64[^ ]* site [0-9]+: PC: .END table=pc chosen=PC2., the expected choice is PC1' ;;
    S4692) echo 'IDENTITY: the widened text differs from the twin.s .*expected choice is PC2' ;;
    S4693) echo 'COMMENT: the PC2 comments-open text' ;;
    S4695) echo 'FAIL FLOOR: .* j\.cmt_' ;;
    S4696) echo 'FAIL FLOOR: .* (g\.member|j\.member_sites)' ;;
    S4697) echo 'FAIL FLOOR: .* j\.every' ;;
    S4698) echo 'oml0\.deny-0 site [0-9]+: (RENDER|PC|IDENTITY|EXACT)' ;;
    esac
}
PLANTS="S4670 S4671 S4672 S4673 S4674 S4675 S4676 S4677 S4678 S4679 S4680 S4681 S4682 S4683 S4684 S4685 S4686 S4687 S4688 S4689 S4690 S4691 S4692 S4693 S4695 S4696 S4697 S4698"
# PLANT_TWINS: the PLANTS ids that are the same plant as the tests/mech/sabotages row of that id (an explicit list)
PLANT_TWINS="S4670 S4671 S4672 S4673 S4674 S4675 S4676 S4677 S4678 S4679 S4680 S4681 S4682 S4683 S4684 S4685 S4687 S4688 S4689 S4690 S4691 S4692 S4693 S4695 S4696 S4697"
# plant_edits ID: EDITS=(the plant's edits, one per plant_spec output line), or 1 if no plant ID
plant_edits() {
    local s l; s="$(plant_spec "$1")" || return 1
    EDITS=(); while IFS= read -r l; do EDITS+=("$l"); done <<< "$s"
}
# --plant-check [check|dump]: every plant through the applier's loop over an in-memory copy of memfn/src (the
# copy --plant makes), never applied or built (scripts/m6read_check_sab_anchors.py's plant pass)
if [ "${1:-}" = "--plant-check" ]; then
    case "${2:-check}" in check|dump) ;; *) echo "--plant-check [check|dump]" >&2; exit 2 ;; esac
    args=()
    for id in $PLANTS; do
        if plant_edits "$id"; then args+=(--plant "$id" "${#EDITS[@]}" "${EDITS[@]}"); else args+=(--plant "$id" 0); fi
    done
    exec python3 -I "$ROOT/tests/lib/plants.py" "${2:-check}" win "$ROOT/memfn" \
        "$ROOT/memfn/tests/run_g2_pctx.sh" --labels <(declare -f plant_spec) \
        --files base <(cd "$ROOT/memfn" && ls src/*; echo tests/g2/g2_pctx_gen.c) --twins "$PLANT_TWINS" -- "${args[@]}"
fi

# apply_plant ID DIR: DIR/src (a copy of memfn/src) with the plant's edits, by THE ONE APPLIER
apply_plant() {
    local id="$1" d="$2"
    cp -R "$ROOT/memfn/src" "$d/src"; mkdir -p "$d/tests/g2"; cp "$G2/g2_pctx_gen.c" "$d/tests/g2/g2_pctx_gen.c"
    plant_edits "$id" || { echo "no plant $id"; return 1; }
    python3 -I "$ROOT/tests/lib/plants.py" apply win "$d" -- "${EDITS[@]}" 2>&1 || return 1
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
        jf=""; [ "$id" = S4698 ] && jf="--drop oml"; msg=$(apply_plant "$id" "$d") || { echo "PLANT $id SETUP-FAIL: $msg" > "$d/verdict"; return; }
        cp "$WORK"/kp0/*.o "$d/kp/"; cp "$WORK"/kt0/*.o "$d/kt/"
        for f in "$d"/src/*.c; do
            b=$(basename "${f%.c}")
            cmp -s "$f" "$ROOT/memfn/src/$b.c" && continue
            "$CC" -std=gnu11 -O1 -I"$ROOT/memfn/include" -c -o "$d/kp/$b.o" "$f" 2> "$d/build.err" \
                && "$CC" -std=gnu11 -O1 -DMF_TRACE -I"$ROOT/memfn/include" -c -o "$d/kt/$b.o" "$f" 2>> "$d/build.err" \
                || { echo "PLANT $id SETUP-FAIL: the planted kit does not compile: $(head -3 "$d/build.err")" > "$d/verdict"; return; }
        done
        build_gen "$d/tests/g2/g2_pctx_gen.c" "$d/gen" "$d"/kp/*.o > "$d/build.err" 2>&1 \
            && build_gen "$d/tests/g2/g2_pctx_gen.c" "$d/tgen" "$d"/kt/*.o >> "$d/build.err" 2>&1 \
            || { echo "PLANT $id SETUP-FAIL: the generator does not build: $(head -3 "$d/build.err")" > "$d/verdict"; return; }
        JOBS="${G2PC_JOBS:-11}" all_passes "$d/run" "$d/gen" "$d/tgen" 0 "$jf"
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

# --reach: the mech rows' witness probe (R-55 LC-1b), the clean tree's kit: the passes below, generators and join
# only (no driver, no ASan); one REACH- token per population a row's detector reads, printed only where the join
# (j.) or the generator (g.) counted it, each read on the pass the row's detector reads (review r257 CHECKS-1)
if [ "${1:-}" = --reach ]; then
    PASSES="generic 0 1 0
generic 0 1 pres-ctx
generic 0 1 pab
generic 0 0 0
x86-64-v3 0 1 0"
    all_passes "$WORK/run" "$WORK/gen" "$WORK/tgen" 0 ""
    jv() { value "$WORK/run/$1" "j.$2"; }
    gv() { value "$WORK/run/$1" "g.$2"; }
    pos() { [ "${1:-0}" -gt 0 ] 2>/dev/null; }
    d=generic.default.oml1.deny-0; x=generic.default.oml1.deny-pres-ctx; b=generic.default.oml1.deny-pab
    z=generic.default.oml0.deny-0; v=x86-64-v3.default.oml1.deny-0
    pos "$(jv $d member_sites)" && pos "$(jv $d pc1)" && echo "REACH-G2PC-MEMBER-PC1"
    pos "$(jv $d memchr_k0)" && pos "$(jv $d pair)" && echo "REACH-G2PC-RUN-PC1"
    pos "$(jv $d memchr_k1)" && pos "$(jv $d pc1)" && echo "REACH-G2PC-RUN-K1"
    pos "$(gv $d run_negomin)" && pos "$(jv $d pc1)" && echo "REACH-G2PC-RUN-NEGOMIN"
    pos "$(jv $d c_role)" && echo "REACH-G2PC-ROLE"
    pos "$(gv $d onmiss)" && pos "$(gv $d w0)" && echo "REACH-G2PC-NOASK-SITES"
    pos "$(jv $d every)" && echo "REACH-G2PC-EVERY-POS"
    pos "$(jv $d cmt_PC1_whole)" && echo "REACH-G2PC-COMMENT-PC1"
    pos "$(jv $x c_deny)" && pos "$(jv $x cmt_PC2_whole)" && echo "REACH-G2PC-DENY"
    pos "$(jv $x c_deny)" && pos "$(jv $x member_sites)" && echo "REACH-G2PC-DENY-MEMBER"
    pos "$(jv $z c_render)" && pos "$(jv $b c_render)" && echo "REACH-G2PC-RENDER-PC2"
    pos "$(jv $v prefix_rung)" && echo "REACH-G2PC-RUNG"
    pos "$(jv $v pc1)" && echo "REACH-G2PC-RUNGTGT-PC1"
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
