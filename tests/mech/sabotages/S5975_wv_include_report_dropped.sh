#!/usr/bin/env bash
# S5975 -- R-64 U3 (r424 CHECKS-2 (a)): the walk's level blocks report their header into a scratch word, not art->includes (window_find.c wv_define's kit_level_block call). A walk-only artifact then names its intrinsics with no <arm_neon.h>/<immintrin.h>. Net: G2-WV's ON compile at every target (a walk-only pattern such as \\d{8}).
# MENDED (lane r64u3rb, 2026-12-31, R-18/R-19, [REACHSHAPE]): the miss line no longer holds the expect, so the probe can fail (tests/mech/lib/reach_shape.py; checked under the two fake compilers, tests/mech/reach_fake_all.sh).
# (Lane r64u3fix, 2026-12-30: review r424 CHECKS-2, one row per arm; the kit manager's R-7 and R-8 ids.)
SAB_ID='S5975-wv-include-report-dropped'
SAB_FILE='memfn/src/window_find.c'
SAB_SUITES='g2wv'
SAB_DESC='the walk'"'"'s level blocks report their header bit into a local, so a walk-only artifact includes no intrinsics header'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5975. docs/dev/lanes/r64u3fix_report.md carries the lane run.'
SAB_REACH='if "$PCREC" --features all,bool-ops --no-captures -p rx -o - -fmemfn-simd=armv8-a --pattern "\\d{8}" | grep -qF "#include <arm_neon.h>"; then echo WALK-INCLUDE; else echo "miss: no walk include"; fi'
SAB_REACH_EXPECT='WALK-INCLUDE'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (kit_level_block(out, &art->includes, lv[j], wv_blk_text, &c)) return -1;'
SAB_AFTER='        uint32_t sab_inc = 0;   /* SABOTAGE S5975 */
        if (kit_level_block(out, &sab_inc, lv[j], wv_blk_text, &c)) return -1;'
