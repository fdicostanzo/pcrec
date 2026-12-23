#!/usr/bin/env bash
# S5102 (lane bool7d, 2026-12-23; docs/design/checkers/span_row.md, unit U7d) -- A `once` CALLOUT BESIDE AN `&` IS TOLD TO WRITE A CUT, which needs the VM as the callout does (r298 F10).
#
# Detector: tests/bool_ops/run_bool_ops_tests.sh, the row 10 case of a callout behind a quantifier.
SAB_ID="S5102-callout-told-to-cut"
SAB_FILE="src/opt/callout.c"
SAB_SUITES="boolops"
SAB_DESC='the fix of a choice point does not ask for an `&`'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7d_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5102."
SAB_REACH_POP='tests/bool_ops/refusals.tsv|^10	.*once	a.[(][?]C1|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                                      cx->span ? CO_SPAN_FIX : r->fix);'
SAB_AFTER='                                      r->fix);'
