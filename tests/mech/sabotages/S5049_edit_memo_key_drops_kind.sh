#!/usr/bin/env bash
# S5049 (lane bool7cfix, 2026-12-22; review r300) -- THE EDIT MEMO TAKES ONE KIND OF EDIT FOR ANOTHER (F2).
#
# A TEST and a START of one node, or a step on byte 1 and an edit at node 1, share a key. Detector: wrong answers and pins.
# Suite: tests/bool_ops/run_bool_ops_tests.sh, run_span_check.sh's slice.
SAB_ID="S5049-edit-memo-key-drops-kind"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="boolops"
SAB_DESC='the memo'"'"'s key leaves out the kind of the edit'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5049."
SAB_REACH_POP='tests/bool_ops/span_check.c|"[(][?]:a[+]&[(][?]:aa[)][*][)]b"|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    const int key[2] = { pid, arg * PE_N + (int)op };'
SAB_AFTER='    const int key[2] = { pid, arg * PE_N };'
