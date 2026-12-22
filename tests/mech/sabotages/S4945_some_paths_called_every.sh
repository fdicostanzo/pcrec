#!/usr/bin/env bash
# S4945 (lane bool7b, 2026-12-22; docs/design/checkers/span_row.md, unit U7b) -- AN ANCHOR AT THE EDGE ON SOME PATHS IS TAKEN AS ALWAYS THERE.
#
# Detector: tests/bool_ops/run_bool_ops_tests.sh, row 8 and the resolver's refusals.
SAB_ID="S4945-some-paths-called-every"
SAB_FILE="src/opt/span.c"
SAB_SUITES="boolops"
SAB_DESC='row 8 never fires'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7b_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4945."
SAB_REACH_POP='tests/bool_ops/resolver_check.c|^static const Some some|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if ((gap & ok) && (gap & ~ok)) {'
SAB_AFTER='    if (0 && (gap & ok) && (gap & ~ok)) {'
