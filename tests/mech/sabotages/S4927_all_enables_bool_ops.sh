#!/usr/bin/env bash
# S4927 (lane bool7b, 2026-12-22; docs/design/checkers/span_row.md, unit U7b) -- `all` ENABLES THE PACKAGE (D214 forbids it).
#
# Detector: tests/bool_ops/run_bool_ops_tests.sh, the off test: `a&b` under `all` is refused.
SAB_ID="S4927-all-enables-bool-ops"
SAB_FILE="src/parse/enabled.c"
SAB_SUITES="boolops"
SAB_DESC='a named set and `all` keep the by-name modules'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7b_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4927."
SAB_REACH_POP='tests/bool_ops/run_bool_ops_tests.sh|^for set in none std1 all; do|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    mask &= ~outside_sets_mask();'
SAB_AFTER='    mask &= ~invoker_only_mask();'
