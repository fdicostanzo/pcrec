#!/usr/bin/env bash
# S5096 (lane bool7d, 2026-12-23; docs/design/checkers/span_row.md, unit U7d) -- A LIMIT HAS NO TEXT FOR ONE ROUTE (r296 F4).
#
# Detector: tests/core/decline_refusal_check.c: the case of that cell reads an internal error, and the audit names the cell; tests/bool_ops/run_bool_ops_tests.sh, the limit `states behind ^`.
SAB_ID="S5096-advice-cell-forgotten"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core boolops"
SAB_DESC='the attempt machine'\''s row loses its cell for a program with an `&`'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7d_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5096."
SAB_REACH_POP='tests/core/decline_refusal_check.c|"states-goto", "span"|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='{ [ROUTE_VM] = ADVICE_VM, [ROUTE_SPAN] = "raise with --max-dfa-states-goto" }'
SAB_AFTER='{ [ROUTE_VM] = ADVICE_VM }'
