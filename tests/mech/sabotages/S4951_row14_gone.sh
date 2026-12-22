#!/usr/bin/env bash
# S4951 (lane bool7b, 2026-12-22; docs/design/checkers/span_row.md, unit U7b) -- ROW 14 IS GONE, so the driver's invariant is what stands before the machine builds.
#
# Detector: tests/bool_ops/run_bool_ops_tests.sh, every row 14 case prints the internal error.
SAB_ID="S4951-row14-gone"
SAB_FILE="src/opt/select_engine.c"
SAB_SUITES="boolops"
SAB_DESC='engine selection lets an `&` program pass'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7b_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4951."
SAB_REACH_POP='tests/bool_ops/refusals.tsv|^14	|20'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (!PCREC_BOOL_BUILT)
'
SAB_AFTER='    if (0 && !PCREC_BOOL_BUILT)
'
