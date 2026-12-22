#!/usr/bin/env bash
# S4949 (lane bool7b, 2026-12-22; docs/design/checkers/span_row.md, unit U7b) -- ONE PATH READER OF THREE SEES NOTHING WHERE THE `&` STANDS (`ps_node`; `item_first` and `first_eval` still answer).
# The cut is not dropped: the readers' tie answers with an internal error, so this row tests that tie.
#
# Detector: tests/bool_ops/run_bool_ops_tests.sh, `(?>a+)(?:a&a)b` and `(a)a++(?:a&a)`: an internal error instead of row 9.
SAB_ID="S4949-path-reader-sees-no-span"
SAB_FILE="src/opt/possessify.c"
SAB_SUITES="boolops"
SAB_DESC='ps_node answers empty for an A_BOOL'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7b_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4949."
SAB_REACH_POP='tests/bool_ops/refusals.tsv|^9	|4'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    case A_CAP: case A_BOOL: case A_ATOMIC:
        return ps_node(P, a->l);'
SAB_AFTER='    case A_BOOL:
        r.nullable = true;
        return r;
    case A_CAP: case A_ATOMIC:
        return ps_node(P, a->l);'
