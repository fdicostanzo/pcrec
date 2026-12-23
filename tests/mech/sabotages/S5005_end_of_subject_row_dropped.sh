#!/usr/bin/env bash
# S5005 (lane bool7c, 2026-12-22; docs/design/checkers/span_row.md, unit U7c) -- A SPAN'S MEMBERS ARE LEFT ALONE AT THE END OF THE SUBJECT.
#
# No answer moves, the machine is larger: 10/8 states for 15/4. Detector: the pin of `(?:[ab]+&~.*ab)\z`.
# Suite: tests/bool_ops/run_bool_ops_tests.sh, run_span_check.sh's slice.
SAB_ID="S5005-end-of-subject-row-dropped"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="boolops"
SAB_DESC='resolve_into reads a span'"'"'s live member as live at the end view'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7c_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5005."
SAB_REACH_POP='tests/bool_ops/span_check.c|"[(][?]:.ab.[+]&~[.][*]ab[)]|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    switch (chk_resolve[(ChkSide)ce->side == CHK_SPAN][ce->pol][chk_state(pr, c, q, end)]) {'
SAB_AFTER='    switch (chk_resolve[(ChkSide)ce->side == CHK_SPAN][ce->pol][chk_state(pr, c, q, end && (ChkSide)ce->side != CHK_SPAN)]) {'
