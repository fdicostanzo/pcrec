#!/usr/bin/env bash
# S5089 (lane bool7d, 2026-12-23; docs/design/checkers/span_row.md, unit U7d) -- THE TABLE STATE LIMIT ANSWERS AN `&` PROGRAM WITH THE COMMON TEXT, whose advice cell is empty there.
#
# Detector: tests/bool_ops/run_bool_ops_tests.sh, the limits `states, table`; tests/core/decline_refusal_check.c, row states, route span.
SAB_ID="S5089-span-states-text-names-the-vm"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core boolops"
SAB_DESC='refuse_table_states does not ask for an `&`'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7d_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5089."
SAB_REACH_POP='tests/bool_ops/limits.tsv|^states, table|3'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (cx->span)
        pcrec_ctx_decline(cx, 0, "this'
SAB_AFTER='    if (0 && cx->span)
        pcrec_ctx_decline(cx, 0, "this'
