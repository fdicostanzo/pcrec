#!/usr/bin/env bash
# S5009 (lane bool7c, 2026-12-22; docs/design/checkers/span_row.md, unit U7c) -- A SPAN'S CHECKER IS BUILT IN THE CONSUMED FORM.
#
# It then accepts when some suffix of the stretch matches the filter. Detector: wrong answers in every family.
# Suite: tests/bool_ops/run_bool_ops_tests.sh, run_span_check.sh's slice.
SAB_ID="S5009-span-checker-built-as-suffix"
SAB_FILE="src/opt/dfamemo.c"
SAB_SUITES="boolops"
SAB_DESC='checker_build wraps the body of every checker but an upcoming one in the unanchored loop'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7c_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5009."
SAB_REACH_POP='tests/bool_ops/span_check.c|"[(][?]:a[+]&[(][?]:aa[)][*][)]b"|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if ((ChkSide)c->side == CHK_CONSUMED)'
SAB_AFTER='    if ((ChkSide)c->side != CHK_UPCOMING)'
