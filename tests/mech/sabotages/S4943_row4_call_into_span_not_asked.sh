#!/usr/bin/env bash
# S4943 (lane bool7b, 2026-12-22; docs/design/checkers/span_row.md, unit U7b) -- A CALL FROM OUTSIDE INTO AN OPERAND IS LET THROUGH.
#
# Detector: tests/bool_ops/run_bool_ops_tests.sh, row 4 `(a&b)(?1)` and the definition cases.
SAB_ID="S4943-row4-call-into-span-not-asked"
SAB_FILE="src/opt/span.c"
SAB_SUITES="boolops"
SAB_DESC='row 4 keeps only the calls inside an operand'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7b_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4943."
SAB_REACH_POP='tests/bool_ops/refusals.tsv|^4	|5'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (w.spanned[w.call[i].a->u.call.target])'
SAB_AFTER='        if (0 && w.spanned[w.call[i].a->u.call.target])'
