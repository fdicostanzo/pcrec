#!/usr/bin/env bash
# S5893 -- R-64 U3: This site's redefinition with another body shape (`.. = <H>wv__body(..);`, the floor called past the level). Net: C18's amended exclusivity lint, its body rule; its answers are unchanged, so only the lint sees it. THE RED LINE: `guard lint: '#undef RX_MF1_WV' inserted`. ITS INDENTED VARIANT (rev 4.1 W5, the pair indented by four spaces; net the detector `^\s*#`) is the in-script walk control `the pair indented` of simd_floor_check.py's W_PLANTS, run on every invocation (one edit per row). RE-PLANTED (lane r64u3, 2026-12-30): the first plant named only `__body`, so the selector went unused and C9's -Werror compile failed (matrix ANOMALY); the pair now calls `(0 ? <H>wv : <H>wv__body)(..)`, which calls the body past the level and still references the selector, warning-clean (second site: the argument line).
# MENDED (lane r64u3rb, 2026-12-31, R-18/R-19, [REACHSHAPE]): the miss line no longer holds the expect, so the probe can fail (tests/mech/lib/reach_shape.py; checked under the two fake compilers, tests/mech/reach_fake_all.sh).
# (Lane r64u3, 2026-12-30: walk_vector.md rev 4.1 §6, its sabotage table; the kit manager's ruling R-1 on u3-sab-scope, every U3 row lands with U3.)
SAB_ID='S5893-wv-pair-body-calls-floor'
SAB_FILE='memfn/src/window_find.c'
SAB_SUITES='simdfloor'
SAB_DESC='the walk'"'"'s vector redefinition assigns the cursor from the scalar floor `<H>wv__body` rather than the selector, so no level body runs'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5893. docs/dev/lanes/r64u3_report.md carries the lane run.'
SAB_REACH='if "$PCREC" --features all -p rx -o - -fmemfn-simd=armv8-a --pattern "\\d{8}" | grep -qF -- "define RX_MF1_WV(rx_mf1_s, rx_mf1_n, rx_mf1_c) rx_mf1_c = rx_mf1_wv(rx_mf1_s, rx_mf1_n, rx_mf1_c);"; then echo PAIR; else echo "miss: no pair"; fi'
SAB_REACH_EXPECT='PAIR'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    kit_out(o, "#undef %s\n#define %s(%s, %s, %s) %s = %s(%s, %s, %s);\n", rc->WV, rc->WV, rc->S,'
SAB_AFTER='    kit_out(o, "#undef %s\n#define %s(%s, %s, %s) %s = (0 ? %s : %s__body)(%s, %s, %s);\n", rc->WV, rc->WV, rc->S,   /* SABOTAGE S5893 */'
SAB_FILE2='memfn/src/window_find.c'
SAB_BEFORE2='            rc->N, rc->C, rc->C, rc->WVF, rc->S, rc->N, rc->C);'
SAB_AFTER2='            rc->N, rc->C, rc->C, rc->WVF, rc->WVF, rc->S, rc->N, rc->C);   /* SABOTAGE S5893 */'
