#!/usr/bin/env bash
# S5047 (lane bool7cfix, 2026-12-22; review r300) -- AN EDIT ALREADY MADE IS MADE AGAIN (F2).
#
# No answer moves; the copies of a counted body cost filters times copies squared. Detector: the `edits` pins.
# Suite: tests/bool_ops/run_bool_ops_tests.sh, run_span_check.sh's slice.
SAB_ID="S5047-edit-memo-never-answers"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="boolops"
SAB_DESC='pay_edit never finds a remembered edit'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5047."
SAB_REACH_POP='tests/bool_ops/span_check.c|"[)][{]200[}]"|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    const int *hit = kept ? idmap_get(&pr->edits, key, 2) : NULL;'
SAB_AFTER='    const int *hit = NULL;'
