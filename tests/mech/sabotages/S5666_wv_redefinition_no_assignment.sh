#!/usr/bin/env bash
# S5666 -- R-64 U3: Returns at U3 (withdrawn at U2'): the redefinition written without its assignment (`#define <UP>_MF<h>_WV(S, N, C) <H>wv(S, N, C);`). FIRST net, C18's amended exclusivity lint (rev 4.1 r414 W14): the redefinition is not of the admitted shape (`(?P=p3) = ` missing), red at every vector-level site. THE RED LINE: simd_floor_check.py's `guard lint: '#define RX_MF1_WV(...' inserted`. The answers are a second net (the TEST drops the stop B proved), not shown to reach with the lint in the suites. `%.0s` consumes the cursor argument and prints nothing.
# MENDED (lane r64u3rb, 2026-12-31, R-18/R-19, [REACHSHAPE]): the miss line no longer holds the expect, so the probe can fail (tests/mech/lib/reach_shape.py; checked under the two fake compilers, tests/mech/reach_fake_all.sh).
# (Lane r64u3, 2026-12-30: walk_vector.md rev 4.1 §6, its sabotage table; the kit manager's ruling R-1 on u3-sab-scope, every U3 row lands with U3.)
SAB_ID='S5666-wv-redefinition-no-assignment'
SAB_FILE='memfn/src/window_find.c'
SAB_SUITES='simdfloor'
SAB_DESC='the walk macro'"'"'s vector redefinition calls the selector without assigning its answer to the cursor, so the statement keeps the stop the loop never proved'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5666. docs/dev/lanes/r64u3_report.md carries the lane run.'
SAB_REACH='if "$PCREC" --features all -p rx -o - -fmemfn-simd=armv8-a --pattern "\\d{8}" | grep -qF -- "define RX_MF1_WV(rx_mf1_s, rx_mf1_n, rx_mf1_c) rx_mf1_c = rx_mf1_wv(rx_mf1_s, rx_mf1_n, rx_mf1_c);"; then echo PAIR; else echo "miss: no pair"; fi'
SAB_REACH_EXPECT='PAIR'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    kit_out(o, "#undef %s\n#define %s(%s, %s, %s) %s = %s(%s, %s, %s);\n", rc->WV, rc->WV, rc->S,'
SAB_AFTER='    kit_out(o, "#undef %s\n#define %s(%s, %s, %s) %.0s%s(%s, %s, %s);\n", rc->WV, rc->WV, rc->S,   /* SABOTAGE S5666 */'
