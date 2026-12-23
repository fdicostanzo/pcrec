#!/usr/bin/env bash
# S4953 (lane bool7b, 2026-12-22; docs/design/checkers/span_row.md, unit U7b) -- A POSITIVE FILTER THAT IS A CHAIN IS NOT FLATTENED.
#
# Detector: tests/bool_ops/run_bool_ops_tests.sh, `a&(?:b&c)` meets row 3, `a&(?:~b&~c)` row 1.
SAB_ID="S4953-chains-not-flattened"
SAB_FILE="src/parse/mod_boolops.c"
SAB_SUITES="boolops"
SAB_DESC='pcrec_bool_finish skips the flattening'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7b_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4953."
SAB_REACH_POP='tests/bool_ops/runs.tsv|^-	a&\(\?:|2'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    for (int i = 0; i < L.n; i++)
        if (L.v[i]->u.span) flatten(cx, L.v[i]);
'
SAB_AFTER='    (void)flatten;
'
