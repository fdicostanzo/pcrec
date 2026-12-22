#!/usr/bin/env bash
# S4989 (lane bool7bfix, 2026-12-22; review r298) -- A DEFINITION'S OWN `features` LINE IS DROPPED IN SILENCE when it disagrees with the artifact on `bool-ops` (F5).
#
# Detector: tests/bool_ops/run_bool_ops_tests.sh, the definition cases off_in_def, only_in_def and on_in_def.
SAB_ID="S4989-definition-features-line-ignored"
SAB_FILE="src/parse/rxt_compose.c"
SAB_SUITES="boolops"
SAB_DESC='the disagreement is found and not refused'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7bfix_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4989."
SAB_REACH_POP='tests/bool_ops/run_bool_ops_tests.sh|^def_features |6'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (mod)
        pcrec_ctx_fail(cx, 0,'
SAB_AFTER='    if (0 && mod)
        pcrec_ctx_fail(cx, 0,'
