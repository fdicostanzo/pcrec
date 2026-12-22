#!/usr/bin/env bash
# S4928 (lane bool7b, 2026-12-22; docs/design/checkers/span_row.md, unit U7b) -- `&` AND `~` ARE OPERATORS WITH THE PACKAGE OFF.
#
# Detector: tests/bool_ops/run_bool_ops_tests.sh, the off test.
SAB_ID="S4928-amp-special-while-off"
SAB_FILE="src/parse/mod_boolops.c"
SAB_SUITES="boolops"
SAB_DESC='pcrec_bool_on is always true'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7b_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4928."
SAB_REACH_POP='tests/bool_ops/run_bool_ops_tests.sh|^a&b a&b|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return pcrec_feature_enabled(cx->enabled_features, FEAT_BOOL_OPS);'
SAB_AFTER='    (void)cx; return true;'
