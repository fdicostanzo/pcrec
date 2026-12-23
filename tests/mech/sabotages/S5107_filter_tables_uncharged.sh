#!/usr/bin/env bash
# S5107 (lane bool7dfix, 2026-12-23; docs/design/checkers/span_row.md, unit U7d, review r309) -- THE TABLES OF MANY FILTERS HAVE NO BOUND IN SUM: 240 of them took 3.6 GB (F2).
#
# Detector: tests/bool_ops/run_bool_ops_tests.sh, the limit `filter tables, in sum`, whose second program then builds.
SAB_ID="S5107-filter-tables-uncharged"
SAB_FILE="src/opt/dfamemo.c"
SAB_SUITES="boolops"
SAB_DESC='checker_build does not charge the cells of a finished checker to the element count'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7dfix_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5107."
SAB_REACH_POP='tests/bool_ops/limits.tsv|^filter tables|2'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    pcrec_subset_charge(cx, bd, (long long)bd->n * bd->ncls);'
SAB_AFTER='    pcrec_subset_charge(cx, bd, 0);'
