#!/usr/bin/env bash
# S5984 -- R-64 U3 (r424 CHECKS-2 (j), S5896 split): leg (c)'s walk exemption drops "wholly inserted" and keeps "named by an admitted pair". Net: the in-script walk control `a walk selector present at OFF` (its pair still admitted) must red by `(c) SIMD FUNC ... replaced no floor call`. THE RED LINE: `walk control a walk selector present at OFF NOT rejected by (c) SIMD FUNC`.
# MENDED (lane r64u3rb, 2026-12-31, R-18/R-19, [REACHSHAPE]): the miss line no longer holds the expect, so the probe can fail (tests/mech/lib/reach_shape.py; checked under the two fake compilers, tests/mech/reach_fake_all.sh).
# (Lane r64u3fix, 2026-12-30: review r424 CHECKS-2, one row per arm; the kit manager's R-7 and R-8 ids.)
SAB_ID='S5984-wv-c-exempt-not-wholly-inserted'
SAB_FILE='tests/memfn/simd_floor_check.py'
SAB_SUITES='simdfloor'
SAB_DESC='leg (c) exempts a walk selector named by an admitted pair even where its lines stand at OFF'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5984. docs/dev/lanes/r64u3fix_report.md carries the lane run.'
SAB_REACH='if "$PCREC" --features all -p rx -o - -fmemfn-simd=armv8-a --pattern "\\d{8}" | grep -qF -- "define RX_MF1_WV(rx_mf1_s, rx_mf1_n, rx_mf1_c) rx_mf1_c = rx_mf1_wv(rx_mf1_s, rx_mf1_n, rx_mf1_c);"; then echo PAIR; else echo "miss: no pair"; fi'
SAB_REACH_EXPECT='PAIR'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            if fn in walk_stems(walks) and walk_wholly_inserted(fn, ton, toff, ins_code):'
SAB_AFTER='            if fn in walk_stems(walks):   # SABOTAGE S5984'
