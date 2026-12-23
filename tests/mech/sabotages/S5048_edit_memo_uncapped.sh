#!/usr/bin/env bash
# S5048 (lane bool7cfix, 2026-12-22; review r300) -- THE EDIT MEMO HAS NO SIZE OF ITS OWN (F2).
#
# Detector: the `a{1,160}b` `edits` pin, 48,055 edits kept for 32,768.
# Suite: tests/bool_ops/run_bool_ops_tests.sh, run_span_check.sh's slice.
SAB_ID="S5048-edit-memo-uncapped"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="boolops"
SAB_DESC='pay_edit remembers every edit'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5048."
SAB_REACH_POP='tests/bool_ops/span_check.c|"a[{]1,160[}]b"|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (kept && idmap_room(&pr->edits, 2, machine_held(pr->d, pr))) {'
SAB_AFTER='    if (kept) {'
