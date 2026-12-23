#!/usr/bin/env bash
# S5091 (lane bool7d, 2026-12-23; docs/design/checkers/span_row.md, unit U7d) -- THE ATTEMPT'S RECORD OF ITS CHECKERS FORGETS THE `&`.
#
# Detector: tests/bool_ops/run_bool_ops_tests.sh: every program with no lookaround is the driver's internal error.
SAB_ID="S5091-checker-bearing-forgets-span"
SAB_FILE="src/core/internal.h"
SAB_SUITES="boolops"
SAB_DESC='pcrec_checker_bearing drops its `&` clause'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7d_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5091."
SAB_REACH_POP='tests/bool_ops/runs.tsv|^-	|20'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return cx->product.dfa && (cx->product.first || cx->span);'
SAB_AFTER='    return cx->product.dfa && cx->product.first;'
