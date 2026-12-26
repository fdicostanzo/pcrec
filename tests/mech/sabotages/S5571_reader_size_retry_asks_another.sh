#!/usr/bin/env bash
# S5571 (lane joinphase1, 2026-12-26; docs/design/choice_join_plan.md phase 1) -- THE READER `size-retry` ASKS UNDER ANOTHER NAME.
# Detector: tests/core/scan_asks_check.py (its witness: an answer
# given to the reader by name must move the output).
SAB_ID="S5571-reader-size-retry-asks-another"
SAB_FILE="src/core/compile.c"
SAB_SUITES="core"
SAB_DESC='the reader `size-retry` of what the scan proves is no reader of scan_asks.def'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5571."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='           !pcrec_scan_says(s->cx, SCAN_ASK_SIZE_RETRY) &&'
SAB_AFTER='           !j->fit.prefilter_collapsed &&   /* SABOTAGE S5571 */'
