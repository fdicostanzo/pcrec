#!/usr/bin/env bash
# S4996 (lane bool7c, 2026-12-22; docs/design/checkers/span_row.md, unit U7c) -- AN ACCEPTING CHECKER DECIDES BEFORE TEST: a span reads the lookahead's resolution line.
#
# The likely mistake (span_row.md "The rows"). An `&` member is discharged early, so TEST meets a thread without it (its assertion); an
# `&~` one kills the thread early, which is wrong answers. Detector: the pin of `(?:a+&(?:aa)*)b`, and most programs of every family.
# Suite: tests/bool_ops/run_bool_ops_tests.sh, run_span_check.sh's slice.
SAB_ID="S4996-span-takes-the-lookahead-rows"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="boolops"
SAB_DESC='chk_resolve is always read at its non-span line'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7c_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4996."
SAB_REACH_POP='tests/bool_ops/span_check.c|"[(][?]:a[+]&[(][?]:aa[)][*][)]b"|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    switch (chk_resolve[(ChkSide)ce->side == CHK_SPAN][ce->pol][chk_state(pr, c, q, end)]) {'
SAB_AFTER='    switch (chk_resolve[0][ce->pol][chk_state(pr, c, q, end)]) {'
