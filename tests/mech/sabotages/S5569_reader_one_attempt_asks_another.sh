#!/usr/bin/env bash
# S5569 (lane joinphase1, 2026-12-26; docs/design/choice_join_plan.md phase 1) -- THE READER `one-attempt` ASKS UNDER ANOTHER NAME.
# Detector: tests/core/scan_asks_check.py (its witness: an answer
# given to the reader by name must move the output).
SAB_ID="S5569-reader-one-attempt-asks-another"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="core"
SAB_DESC='the reader `one-attempt` of what the scan proves is no reader of scan_asks.def'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5569."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='!pcrec_scan_says(cx, SCAN_ASK_ONE_ATTEMPT))'
SAB_AFTER='!cx->job->fit.prefilter_collapsed) /* SABOTAGE S5569 */'
