#!/usr/bin/env bash
# S5568 (lane joinphase1, 2026-12-26; docs/design/choice_join_plan.md phase 1) -- THE READER `jump` ASKS UNDER ANOTHER NAME.
# Detector: tests/core/scan_asks_check.py (its witness: an answer
# given to the reader by name must move the output).
SAB_ID="S5568-reader-jump-asks-another"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="core"
SAB_DESC='the reader `jump` of what the scan proves is no reader of scan_asks.def'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5568."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (pcrec_scan_says(cx, SCAN_ASK_JUMP)) return false;'
SAB_AFTER='    if (cx->job->fit.prefilter_collapsed) return false;   /* SABOTAGE S5568 */'
