#!/usr/bin/env bash
# S5979 -- R-64 U3 (r424 CHECKS-2 (e)): the q16 bitmap's SHRN narrows by 8, not 4, so each mask nibble holds the odd lane's high byte and the first member lane read (ctz >> 2) is wrong. The verifier's hand plant moved answers. Net: G2-WV at armv8-a (every q16 walk).
# MENDED (lane r64u3rb, 2026-12-31, R-18/R-19, [REACHSHAPE]): the miss line no longer holds the expect, so the probe can fail (tests/mech/lib/reach_shape.py; checked under the two fake compilers, tests/mech/reach_fake_all.sh).
# (Lane r64u3fix, 2026-12-30: review r424 CHECKS-2, one row per arm; the kit manager's R-7 and R-8 ids.)
SAB_ID='S5979-wv-q16-narrowing-shift'
SAB_FAMILY=arm64   # q16 is the arm64 level: on a host of another family the row reads SKIPPED-other-family (its reach still runs)
SAB_FILE='memfn/src/window_find.c'
SAB_SUITES='g2wv'
SAB_DESC='the walk'"'"'s q16 0xFF lanes are narrowed by 8, not 4, to the 64-bit mask'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5979. docs/dev/lanes/r64u3fix_report.md carries the lane run.'
SAB_REACH='if "$PCREC" --features all,bool-ops --no-captures -p rx -o - -fmemfn-simd=armv8-a --pattern "\\d{8}" | grep -qF "vshrn_n_u16(vreinterpretq_u16_u8(vtstq_u8(y, z)), 4)"; then echo SHRN-4; else echo "miss: no shrn 4"; fi'
SAB_REACH_EXPECT='SHRN-4'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        kit_out(o, "%s%s m = (%s)%s(%s(%s(%s(%s), 4)), 0);\n", ind, mt, mt, c[LC_LANE64],'
SAB_AFTER='        kit_out(o, "%s%s m = (%s)%s(%s(%s(%s(%s), 8)), 0);\n", ind, mt, mt, c[LC_LANE64],   /* SABOTAGE S5979 */'
