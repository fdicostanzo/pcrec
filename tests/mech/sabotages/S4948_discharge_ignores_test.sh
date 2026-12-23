#!/usr/bin/env bash
# S4948 (lane bool7b, 2026-12-22; docs/design/checkers/span_row.md, unit U7b) -- THE DISCHARGE DOES NOT KNOW THAT A FILTER MAY REJECT: `(?>\d+)&^\d$` loses its cut and with it the answer.
#
# Detector: tests/bool_ops/run_bool_ops_tests.sh, the row 9 cases with the group in the left operand.
SAB_ID="S4948-discharge-ignores-test"
SAB_FILE="src/opt/possessify.c"
SAB_SUITES="boolops"
SAB_DESC='the left operand is walked as if nothing followed it'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7b_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4948."
SAB_REACH_POP='tests/bool_ops/refusals.tsv|^9	|4'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    pss_walk(P, a->l, all, true, encl, P->test_end);
}'
SAB_AFTER='    bs_clear(all);
    pss_walk(P, a->l, all, true, encl, NULL);   /* SABOTAGE */
}'
