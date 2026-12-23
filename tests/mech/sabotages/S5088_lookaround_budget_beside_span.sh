#!/usr/bin/env bash
# S5088 (lane bool7d, 2026-12-23; docs/design/checkers/span_row.md, unit U7d) -- A LOOKBEHIND BESIDE AN `&` PAST THE CELLS BUDGET IS SENT TO A LIMIT THAT HAS NO TEXT FOR IT: an internal error at the empty `span` cell of `lookaround-cells`, before any retry.
#
# Detector: tests/bool_ops/run_bool_ops_tests.sh, the limit row `lookaround cells: no limit here`, and the `route` family.
SAB_ID="S5088-lookaround-budget-beside-span"
SAB_FILE="src/core/internal.h"
SAB_SUITES="boolops"
SAB_DESC='pcrec_look_product_bearing answers yes beside an `&`'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7d_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5088."
SAB_REACH_POP='tests/bool_ops/limits.tsv|^lookaround cells|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return cx->product.first && cx->product.dfa && !cx->span;'
SAB_AFTER='    return cx->product.first && cx->product.dfa;'
