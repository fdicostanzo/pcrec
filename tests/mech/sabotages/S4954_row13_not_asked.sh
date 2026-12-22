#!/usr/bin/env bash
# S4954 (lane bool7b, 2026-12-22; docs/design/checkers/span_row.md, unit U7b) -- A `\b` OVER THE UNICODE WORD SET BESIDE AN `&` IS NOT NAMED.
#
# Detector: tests/bool_ops/run_bool_ops_tests.sh, the row 13 cases.
SAB_ID="S4954-row13-not-asked"
SAB_FILE="src/opt/select_engine.c"
SAB_SUITES="boolops"
SAB_DESC='sr_island never applies'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7b_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4954."
SAB_REACH_POP='tests/bool_ops/refusals.tsv|^13	|2'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    const Ast *n = pcrec_island_needed(cx, root);
    if (!n) return NULL;
    *at'
SAB_AFTER='    const Ast *n = NULL;
    if (!n) return NULL;
    *at'
