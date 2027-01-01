#!/usr/bin/env bash
# S5898 -- R-64 U3: Main's plant (rev 4.1): the admitted pair placed INSIDE a function body. The lint judges shape, not place, so it is clean; leg (d) AMENDED catches it, and this row deletes the amended clause. Nets: simd_floor_check.py's in-script walk control `the pair inside a function body` (rejected by (d)), and routing_shape.py's own controls (`the walk pair inside a function body` and its siblings). THE RED LINES: `walk control the pair inside a function body NOT rejected by (d)` and routing_shape's `FAIL: control the walk pair inside ...`.
# MENDED (lane r64u3rb, 2026-12-31, R-18/R-19, [REACHSHAPE]): the miss line no longer holds the expect, so the probe can fail (tests/mech/lib/reach_shape.py; checked under the two fake compilers, tests/mech/reach_fake_all.sh).
# (Lane r64u3, 2026-12-30: walk_vector.md rev 4.1 §6, its sabotage table; the kit manager's ruling R-1 on u3-sab-scope, every U3 row lands with U3.)
SAB_ID='S5898-wv-d-walk-clause-deleted'
SAB_FILE='tests/memfn/routing_shape.py'
SAB_SUITES='simdfloor'
SAB_DESC='leg (d) no longer reads the walk macro'"'"'s #define/#undef inside a function body, so the redefinition pair placed in the matcher'"'"'s body is not seen'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5898. docs/dev/lanes/r64u3_report.md carries the lane run.'
SAB_REACH='if "$PCREC" --features all -p rx -o - -fmemfn-simd=armv8-a --pattern "\\d{8}" | grep -qF -- "define RX_MF1_WV(rx_mf1_s, rx_mf1_n, rx_mf1_c) rx_mf1_c = rx_mf1_wv(rx_mf1_s, rx_mf1_n, rx_mf1_c);"; then echo PAIR; else echo "miss: no pair"; fi'
SAB_REACH_EXPECT='PAIR'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            if WALKDEF.match(ln):'
SAB_AFTER='            if False:   # SABOTAGE S5898'
