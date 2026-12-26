#!/usr/bin/env bash
# S5566 (lane joinphase1, 2026-12-26; docs/design/choice_join_plan.md phase 1) -- THE READER `projection` ASKS UNDER ANOTHER NAME.
# Detector: tests/core/scan_asks_check.py (its witness: an answer
# given to the reader by name must move the output).
SAB_ID="S5566-reader-projection-asks-another"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="core"
SAB_DESC='the reader `projection` of what the scan proves is no reader of scan_asks.def'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5566."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (pcrec_scan_says(cx, SCAN_ASK_PROJECTION)) return hand;'
SAB_AFTER='    if (pcrec_scan_says(cx, SCAN_ASK_LISTING_SPAN)) return hand;   /* SABOTAGE S5566 */'
