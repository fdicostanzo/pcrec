#!/usr/bin/env bash
# S5572 (lane joinphase1, 2026-12-26; docs/design/choice_join_plan.md phase 1) -- THE READER `size-warning` ASKS UNDER ANOTHER NAME.
# Detector: tests/core/scan_asks_check.py (its witness: an answer
# given to the reader by name must move the output).
SAB_ID="S5572-reader-size-warning-asks-another"
SAB_FILE="src/core/compile.c"
SAB_SUITES="core"
SAB_DESC='the reader `size-warning` of what the scan proves is no reader of scan_asks.def'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5572."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='pcrec_scan_says(&cx, SCAN_ASK_SIZE_WARNING)'
SAB_AFTER='cx.job->fit.prefilter_collapsed /* SABOTAGE S5572 */'
