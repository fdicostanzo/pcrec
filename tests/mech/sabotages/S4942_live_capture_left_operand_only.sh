#!/usr/bin/env bash
# S4942 (lane bool7b, 2026-12-22; docs/design/checkers/span_row.md, unit U7b) -- THE LIVE-CAPTURE BIT IS READ FROM THE LEFT OPERAND: `\d+&(\d)\d*` would never set group 1.
#
# Detector: tests/bool_ops/run_bool_ops_tests.sh, the row 11 cases with the group in a filter.
SAB_ID="S4942-live-capture-left-operand-only"
SAB_FILE="src/facts/groups.c"
SAB_SUITES="boolops"
SAB_DESC='the group walk skips the filters'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7b_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4942."
SAB_REACH_POP='tests/bool_ops/refusals.tsv|^11	|4'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            PCREC_FILTER_EACH(f, a)
                go_visit(g, f->body, go_var, go_var,
                         f->neg && !path ? PF_GR_UNSET_PATH : path, live);
            a = a->l;
'
SAB_AFTER='            a = a->l;   /* SABOTAGE S4942 */
'
