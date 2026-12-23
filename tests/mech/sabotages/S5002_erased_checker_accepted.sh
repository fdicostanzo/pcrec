#!/usr/bin/env bash
# S5002 (lane bool7c, 2026-12-22; docs/design/checkers/span_row.md, unit U7c) -- A FILTER BODY THAT WAS NOT LOWERED EXACTLY BECOMES A CHECKER.
#
# A superset is unsound under both polarities. The tree check refuses such a filter, so the witness puts `(?>a|ab)` into the tree
# itself, behind every check. Detector: span_check `pins`, the last case.
# Suite: tests/bool_ops/run_bool_ops_tests.sh, run_span_check.sh's slice.
SAB_ID="S5002-erased-checker-accepted"
SAB_FILE="src/opt/dfamemo.c"
SAB_SUITES="boolops"
SAB_DESC='checker_build no longer looks at the body'"'"'s erased bits'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7c_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5002."
SAB_REACH_POP='tests/bool_ops/span_check.c|[(][?]>a[|]ab[)]", hook_inexact|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    bool ok = bn->erased == 0;'
SAB_AFTER='    bool ok = true;'
