#!/usr/bin/env bash
# S5098 (lane bool7d, 2026-12-23; docs/design/checkers/span_row.md, unit U7d) -- ROW 1 ADVISES A FORM ITS PLACE REFUSES (r298 F11).
#
# Detector: tests/bool_ops/run_bool_ops_tests.sh, the row 1 cases in a filter and in a lookbehind.
SAB_ID="S5098-complement-advice-everywhere"
SAB_FILE="src/parse/mod_boolops.c"
SAB_SUITES="boolops"
SAB_DESC='the advice of a chain of complements does not ask where the chain stands'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7d_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5098."
SAB_REACH_POP='tests/bool_ops/refusals.tsv|^1	-	x&~|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                          in.inside ? "" :'
SAB_AFTER='                          0 ? "" :'
