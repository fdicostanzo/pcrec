#!/usr/bin/env bash
# S4986 (lane bool7bfix, 2026-12-22; review r298) -- TWO COPIES OF A REPEATED NEWLINE COUNT AS ONE: the `$` of `a$\n{1,2}&...` becomes empty and `a\n\n` would match.
#
# Detector: tests/bool_ops/run_bool_ops_tests.sh, resolver_check.c, that row 8 case.
SAB_ID="S4986-two-newlines-count-as-one"
SAB_FILE="src/opt/span.c"
SAB_SUITES="boolops"
SAB_DESC='a repeat adds no shape for two copies and more'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7bfix_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4986."
SAB_REACH_POP='tests/bool_ops/resolver_check.c|n\{1,2\}&|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (hi < 0 || hi >= 2) r |= edge_cat(s, s);'
SAB_AFTER='    if (0 && (hi < 0 || hi >= 2)) r |= edge_cat(s, s);'
