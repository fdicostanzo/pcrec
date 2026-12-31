#!/usr/bin/env bash
# S5950 -- R-64 U2' (walk_vector.md rev 4.1 §0.2, §6; review r415 F2; id from main, 2026-12-29): the walk macro's DEFINE writes its parameter list in another order than the use's arguments (`#define <UP>_MF<h>_WV(S, C, N) T`), so the expanded walk tests and steps the wrong names. S5890 and S5891 plant the USE line; this row plants the define side, whose spelling only the literal declared shape holds (r415 mutant M9).
# (Lane r64u2pfix, 2026-12-29.) Detectors: tests/memfn/wrap_shape_check.py's LITERAL declared shape (suite simdfloor, run by tests/memfn/run_simd_floor.sh: the define line is not `#define <UP>_MF<h>_WV(<H>s, <H>n, <H>c) `, so no define matches its use and the macro's name is left in the undone text) and the corpus answers (suite harness, scoped to tests/ucp, whose `\d`/`\s`/`\w` windows are walk sites: the walk compares the length against the cursor). It compiles (the names are all size_t but the subject). THE RED LINES: simdfloor's `FAIL: [wrap-shape-byte] ...: uses ['RX_MF1_WV'] vs definitions []: not one use per defined site` and the harness's per-case answer lines on tests/ucp.
SAB_ID='S5950-walk-macro-params-reordered'
SAB_FILE='memfn/src/window_find.c'
SAB_SUITES='simdfloor harness'
SAB_HARNESS_TARGET='tests/ucp'
SAB_DESC='the walk macro'"'"'s define names its cursor and length parameters in each other'"'"'s place, so the window search walks the wrong names'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5950. docs/dev/lanes/r64u2pfix_report.md carries the lane run.'
SAB_REACH='if "$PCREC" --features all -p rx -o - --pattern "\\d{8}" | grep -q "^#define RX_MF[0-9]*_WV(rx_mf[0-9]*_s, rx_mf[0-9]*_n, rx_mf[0-9]*_c) "; then echo WV-DEFINE-IN-ORDER; else echo "miss: no walk macro define with its parameters in order"; fi'
SAB_REACH_EXPECT='WV-DEFINE-IN-ORDER'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    kit_out(out, "#define %s(%s, %s, %s) %s\n", rc->WV, rc->S, rc->N, rc->C, t.p);'
SAB_AFTER='    kit_out(out, "#define %s(%s, %s, %s) %s\n", rc->WV, rc->S, rc->C, rc->N, t.p);   /* SABOTAGE S5950 */'
