#!/usr/bin/env bash
# S4956 (lane bool7bfix, 2026-12-22; review r298) -- A CALL INSIDE AN OPERAND IS LET THROUGH: `(?:(^a)(?1)&..)` would reuse a callee resolved for another place. S4943 is the other half.
#
# Detector: tests/bool_ops/run_bool_ops_tests.sh, the row 4 cases with the call in an operand, and the definition `in_operand`.
SAB_ID="S4956-row4-call-inside-operand-not-asked"
SAB_FILE="src/opt/span.c"
SAB_SUITES="boolops"
SAB_DESC='row 4 does not look inside an operand'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7bfix_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4956."
SAB_REACH_POP='tests/bool_ops/refusals.tsv|^4	-	\(\?:\(\^a\)\(\?1\)&|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='static bool in_call(const Ast *a)   { return a->k == A_CALL; }'
SAB_AFTER='static bool in_call(const Ast *a)   { return 0 && a->k == A_CALL; }'
