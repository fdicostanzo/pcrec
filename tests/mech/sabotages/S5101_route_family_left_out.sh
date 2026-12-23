#!/usr/bin/env bash
# S5101 (lane bool7d, 2026-12-23; docs/design/checkers/span_row.md, unit U7d) -- THE EMITTED RUN LEAVES THE ROUTE PROGRAMS OUT: no family beside them reaches the landmark walk or a size retry.
#
# Detector: tests/bool_ops/run_bool_ops_tests.sh, the emitted slice: the families it runs are not the pinned ones, and two routes read zero.
SAB_ID="S5101-route-family-left-out"
SAB_FILE="tests/bool_ops/run_span_check.sh"
SAB_SUITES="boolops"
SAB_DESC='the emitted run does not add the family `route`'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7d_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5101."
SAB_REACH_POP='tests/bool_ops/span_counts.tsv|^emit-slice	route|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='FAMILIES="$FAMILIES route census"'
SAB_AFTER='FAMILIES="$FAMILIES census"'
