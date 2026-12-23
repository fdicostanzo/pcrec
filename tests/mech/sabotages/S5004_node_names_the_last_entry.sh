#!/usr/bin/env bash
# S5004 (lane bool7c, 2026-12-22; docs/design/checkers/span_row.md, unit U7c) -- A START AND A TEST NAME THE LAST ENTRY OF THEIR NODE.
#
# Ruling `entry-order`: the node names the first. With one filter the two are the same. Detector: span_check's entry list, on every
# program with two filters.
# Suite: tests/bool_ops/run_bool_ops_tests.sh, run_span_check.sh's slice.
SAB_ID="S5004-node-names-the-last-entry"
SAB_FILE="src/ir/nfa.c"
SAB_SUITES="boolops"
SAB_DESC='nfa_span_end returns the last filter'"'"'s entry'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7c_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5004."
SAB_REACH_POP='tests/bool_ops/span_check.c|x&~x|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return nfa_chk(b, first, role);'
SAB_AFTER='    return nfa_chk(b, first + sp->n - 1, role);'
