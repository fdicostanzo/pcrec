#!/usr/bin/env bash
# S5097 (lane bool7d, 2026-12-23; docs/design/checkers/span_row.md, unit U7d) -- A REFUSAL ABOUT A DEFINITION'S TEXT GIVES AN OFFSET INTO IT AND NO NAME (r298 F6).
#
# Detector: tests/bool_ops/run_bool_ops_tests.sh, the definitions `atomic` and `vm_only`.
SAB_ID="S5097-refusal-forgets-the-definition"
SAB_FILE="src/opt/span.c"
SAB_SUITES="boolops"
SAB_DESC='first_walk does not follow the wrapper group of a definition'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7d_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5097."
SAB_REACH_POP='tests/bool_ops/run_bool_ops_tests.sh|^def_one atomic|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        first_walk(cx, a->l, d >= 0 ? d : def, test, ud, best);'
SAB_AFTER='        first_walk(cx, a->l, d >= 0 ? def : def, test, ud, best);'
