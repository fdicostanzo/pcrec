#!/usr/bin/env bash
# S5051 (lane bool7cfix, 2026-12-22; review r300) -- THE RUNNER LEAVES A FAMILY OUT (F6).
#
# The population of the check itself. Detector: the runner's line that its families are the ones span_counts.tsv pins.
# Suite: tests/bool_ops/run_bool_ops_tests.sh, run_span_check.sh's slice.
SAB_ID="S5051-family-left-out"
SAB_FILE="tests/bool_ops/run_span_check.sh"
SAB_SUITES="boolops"
SAB_DESC='the look family is not in the list'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5051."
SAB_REACH_POP='tests/bool_ops/span_counts.tsv|slice.look|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='utf8 outer look alts chain"'
SAB_AFTER='utf8 outer alts chain"'
