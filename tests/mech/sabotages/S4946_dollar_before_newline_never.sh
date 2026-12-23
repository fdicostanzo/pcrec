#!/usr/bin/env bash
# S4946 (lane bool7b, 2026-12-22; docs/design/checkers/span_row.md, unit U7b) -- `$` BEFORE ONE FINAL NEWLINE IS CALLED NEVER.
#
# Detector: tests/bool_ops/run_bool_ops_tests.sh, resolver_check.c: `a$\n&..`.
SAB_ID="S4946-dollar-before-newline-never"
SAB_FILE="src/opt/span.c"
SAB_SUITES="boolops"
SAB_DESC='`$` and `\Z` hold only at the very end'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7b_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4946."
SAB_REACH_POP='tests/bool_ops/resolver_check.c|a\$\\\\n&\.\.|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (v.in) settle(a, v.r, EDGE_EMPTY | EDGE_NL, some);'
SAB_AFTER='        if (v.in) settle(a, v.r, EDGE_EMPTY, some);'
