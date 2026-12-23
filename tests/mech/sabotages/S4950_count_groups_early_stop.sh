#!/usr/bin/env bash
# S4950 (lane bool7b, 2026-12-22; docs/design/checkers/span_row.md, unit U7b) -- `--count-groups` COUNTS THE GROUPS OF A PROGRAM THE COMPILE REFUSES.
#
# Detector: tests/bool_ops/run_bool_ops_tests.sh, the `--count-groups` cases.
SAB_ID="S4950-count-groups-early-stop"
SAB_FILE="src/core/compile.c"
SAB_SUITES="boolops"
SAB_DESC='the describe route stops before engine selection'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7b_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4950."
SAB_REACH_POP='tests/bool_ops/refusals.tsv|--count-groups|3'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (describe_ncap && !cx.span && !pcrec_lookaround_any_pending(root)) {'
SAB_AFTER='        if (describe_ncap && !pcrec_lookaround_any_pending(root)) {'
