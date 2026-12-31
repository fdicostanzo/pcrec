#!/usr/bin/env bash
# S5986 -- R-64 U3 (r424 C18-3): walk_pairs' ORDER clause dropped (the pair must stand after the end of its selector `STEMwv`, match_api.md §6.3.10¶15), so a pair moved ahead of bracket A, where it rewrites the floor's own statement, is admitted. Net: the in-script walk control `the pair ahead of bracket A`, judged by `guard lint: the walk pair of` alone. THE RED LINE: `walk control the pair ahead of bracket A NOT rejected by guard lint: the walk pair of`.
# MENDED (lane r64u3rb, 2026-12-31, R-18/R-19, [REACHSHAPE]): the miss line no longer holds the expect, so the probe can fail (tests/mech/lib/reach_shape.py; checked under the two fake compilers, tests/mech/reach_fake_all.sh).
# (Lane r64u3fix, 2026-12-30: review r424 CHECKS-2, one row per arm; the kit manager's R-7 and R-8 ids.)
SAB_ID='S5986-wv-pair-order-clause-dropped'
SAB_FILE='tests/memfn/simd_floor_check.py'
SAB_SUITES='simdfloor'
SAB_DESC='the walk pair is admitted wherever it stands, ahead of its selector included'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5986. docs/dev/lanes/r64u3fix_report.md carries the lane run.'
SAB_REACH='if "$PCREC" --features all -p rx -o - -fmemfn-simd=armv8-a --pattern "\\d{8}" | grep -qF -- "define RX_MF1_WV(rx_mf1_s, rx_mf1_n, rx_mf1_c) rx_mf1_c = rx_mf1_wv(rx_mf1_s, rx_mf1_n, rx_mf1_c);"; then echo PAIR; else echo "miss: no pair"; fi'
SAB_REACH_EXPECT='PAIR'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if sel_end.get(st + '"'"'wv'"'"', len(tcut) + 1) > at2:'
SAB_AFTER='        if sel_end.get(st + '"'"'wv'"'"', len(tcut) + 1) > at2 and False:   # SABOTAGE S5986'
