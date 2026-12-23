#!/usr/bin/env bash
# S5106 (lane bool7dfix, 2026-12-23; docs/design/checkers/span_row.md, unit U7d, review r309) -- WHERE THE TABLE ENTRIES BIND BEHIND A `^`, THE USER IS TOLD TO RAISE THE STATE LIMIT, which they did and which cannot help (F10).
#
# Detector: tests/bool_ops/run_bool_ops_tests.sh, the limit `entries behind ^`.
SAB_ID="S5106-entries-bind-and-raise-advised"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="boolops"
SAB_DESC='build_dfa_body keeps `raisable` where the table entries lower the state limit'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7dfix_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5106."
SAB_REACH_POP='tests/bool_ops/limits.tsv|^entries behind|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        d->raisable = false;   /* the entries bind, and no option moves them */'
SAB_AFTER='        ;'
