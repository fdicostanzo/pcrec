#!/usr/bin/env bash
# S5893 -- R-64 U3: This site's redefinition with another body shape (`.. = <H>wv__body(..);`, the floor called past the level). Net: C18's amended exclusivity lint, its body rule; its answers are unchanged, so only the lint sees it. THE RED LINE: `guard lint: '#undef RX_MF1_WV' inserted`. ITS INDENTED VARIANT (rev 4.1 W5, the pair indented by four spaces; net the detector `^\s*#`) is the in-script walk control `the pair indented` of simd_floor_check.py's W_PLANTS, run on every invocation (one edit per row).
# (Lane r64u3, 2026-12-30: walk_vector.md rev 4.1 §6, its sabotage table; the kit manager's ruling R-1 on u3-sab-scope, every U3 row lands with U3.)
SAB_ID='S5893-wv-pair-body-calls-floor'
SAB_FILE='memfn/src/window_find.c'
SAB_SUITES='simdfloor'
SAB_DESC='the walk'"'"'s vector redefinition assigns the cursor from the scalar floor `<H>wv__body` rather than the selector, so no level body runs'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5893. docs/dev/lanes/r64u3_report.md carries the lane run.'
SAB_REACH='if "$PCREC" --features all -p rx -o - -fmemfn-simd=armv8-a --pattern "\\d{8}" | grep -qF -- "define RX_MF1_WV(rx_mf1_s, rx_mf1_n, rx_mf1_c) rx_mf1_c = rx_mf1_wv(rx_mf1_s, rx_mf1_n, rx_mf1_c);"; then echo PAIR; else echo NO-PAIR; fi'
SAB_REACH_EXPECT='PAIR'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    kit_out(o, "#undef %s\n#define %s(%s, %s, %s) %s = %s(%s, %s, %s);\n", rc->WV, rc->WV, rc->S,'
SAB_AFTER='    kit_out(o, "#undef %s\n#define %s(%s, %s, %s) %s = %s__body(%s, %s, %s);\n", rc->WV, rc->WV, rc->S,   /* SABOTAGE S5893 */'
