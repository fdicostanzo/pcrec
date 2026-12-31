#!/usr/bin/env bash
# S5891 -- R-64 U2' (walk_vector.md rev 4.1 §0.2, §6, its sabotage table; id from main, 2026-12-29, was rev 4's S5672): an argument of the walk macro's USE is written as an expression, `(<H>c)` in place of `<H>c`. Answers and machine code are unchanged (`(x)++` is `x++`), so only the declared shape can see it: the row is the check's own witness that it reads the SHAPE (main's plain-name rule, checked by the literal declared shape, r414 W13 choice (i)), not the answers.
# (Lane r64u2p, 2026-12-29.) Detector: tests/memfn/wrap_shape_check.py (suite simdfloor, run by tests/memfn/run_simd_floor.sh). THE RED LINE: simdfloor's `FAIL: [wrap-shape-byte] ...: uses [] vs definitions ['RX_MF1_WV']: not one use per defined site` (and `text naming a walk macro lies outside the declared define line and use`).
SAB_ID='S5891-walk-macro-arg-expression'
SAB_FILE='memfn/src/window_find.c'
SAB_SUITES='simdfloor'
SAB_DESC='the walk macro'"'"'s use writes its cursor argument as the expression (C), which no answer and no machine code shows: only the literal declared shape can'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5891. docs/dev/lanes/r64u2p_report.md carries the lane run.'
SAB_REACH='if "$PCREC" --features all -p rx -o - --pattern "\\d{8}" | grep -q "RX_MF[0-9]*_WV(rx_mf[0-9]*_s, rx_mf[0-9]*_n, rx_mf[0-9]*_c) if"; then echo WV-USE-PLAIN; else echo "miss: no walk macro use with plain arguments"; fi'
SAB_REACH_EXPECT='WV-USE-PLAIN'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    kb_printf(b, "%s(%s, %s, %s) ", rc->WV, rc->S, rc->N, rc->C);'
SAB_AFTER='    kb_printf(b, "%s(%s, %s, (%s)) ", rc->WV, rc->S, rc->N, rc->C);   /* SABOTAGE S5891 */'
