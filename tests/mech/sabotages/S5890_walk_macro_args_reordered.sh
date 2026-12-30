#!/usr/bin/env bash
# S5890 -- R-64 U2' (walk_vector.md rev 4.1 §0.2, §6, its sabotage table; id from main, 2026-12-29, was rev 4's S5671): the walk macro's USE writes its arguments in another order than the macro's parameters (`<UP>_MF<h>_WV(S, C, N) `), so the expanded walk tests and steps the wrong names.
# (Lane r64u2p, 2026-12-29.) Detectors: tests/memfn/wrap_shape_check.py's LITERAL declared shape (suite simdfloor, run by tests/memfn/run_simd_floor.sh: the use is not `<UP>_MF<h>_WV(<H>s, <H>n, <H>c) `, so no use matches its define and the macro's name is left in the undone text) and the corpus answers (suite harness, scoped to tests/ucp, whose `\d`/`\s`/`\w` windows are walk sites: the walk compares the length against the cursor). It compiles (the names are all size_t but the subject). THE RED LINES: simdfloor's `FAIL: [wrap-shape-byte] ...: uses [] vs definitions ['RX_MF1_WV']: not one use per defined site` and the harness's per-case answer lines on tests/ucp.
SAB_ID='S5890-walk-macro-args-reordered'
SAB_FILE='memfn/src/window_find.c'
SAB_SUITES='simdfloor harness'
SAB_HARNESS_TARGET='tests/ucp'
SAB_DESC='the walk macro'"'"'s use passes the cursor and the length in each other'"'"'s place, so the window search walks the wrong names'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5890. docs/dev/lanes/r64u2p_report.md carries the lane run.'
SAB_REACH='if "$PCREC" --features all -p rx -o - --pattern "\\d{8}" | grep -q "RX_MF[0-9]*_WV(rx_mf[0-9]*_s, rx_mf[0-9]*_n, rx_mf[0-9]*_c) if"; then echo WV-USE-IN-ORDER; else echo "miss: no walk macro use with its arguments in order"; fi'
SAB_REACH_EXPECT='WV-USE-IN-ORDER'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    kb_printf(b, "%s(%s, %s, %s) ", rc->WV, rc->S, rc->N, rc->C);'
SAB_AFTER='    kb_printf(b, "%s(%s, %s, %s) ", rc->WV, rc->S, rc->C, rc->N);   /* SABOTAGE S5890 */'
