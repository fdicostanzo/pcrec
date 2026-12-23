#!/usr/bin/env bash
# S4985 (lane bool7bfix, 2026-12-22; review r298) -- A CALL FROM OUTSIDE TO A GROUP INSIDE AN OPERAND IS LET THROUGH: `(?:(^a)&.)(?1)`, the group holding no `&` itself.
#
# Detector: tests/bool_ops/run_bool_ops_tests.sh, that case under --no-captures: it compiles instead of meeting row 4.
SAB_ID="S4985-row4-callee-in-operand-not-marked"
SAB_FILE="src/opt/span.c"
SAB_SUITES="boolops"
SAB_DESC='a group is marked only when it holds an `&`, not when it lies in an operand'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7bfix_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4985."
SAB_REACH_POP='tests/bool_ops/refusals.tsv|^4	--no-captures	|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (holds || place != AT_OUTSIDE) w->spanned[no] = true;'
SAB_AFTER='        if (holds) w->spanned[no] = true;'
