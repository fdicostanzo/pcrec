#!/usr/bin/env bash
# S4941 (lane bool7b, 2026-12-22; docs/design/checkers/span_row.md, unit U7b) -- ROW 2 COMPARES AT THE `&` ALONE: `(?i)(?:(?-i)a.&ab)` reads `ab` case-sensitively in silence.
#
# Detector: tests/bool_ops/run_bool_ops_tests.sh, that case (H1).
SAB_ID="S4941-row2-first-operand-not-compared"
SAB_FILE="src/parse/parse.c"
SAB_SUITES="boolops"
SAB_DESC='the comparison at the start of the first operand is gone'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7b_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4941."
SAB_REACH_POP='tests/bool_ops/refusals.tsv|^2	-	\(\?i\)\(\?:\(\?-i\)|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (pcrec_bool_flags_moved(cx)) ch.flag_at = cx->pos;
'
SAB_AFTER='    /* SABOTAGE S4941 */
'
