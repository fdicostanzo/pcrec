#!/usr/bin/env bash
# S5573 (lane joinphase1, 2026-12-26; docs/design/choice_join_plan.md phase 1) -- THE READER `dominated` ASKS UNDER ANOTHER NAME.
# Detector: tests/core/scan_asks_check.py (its witness: an answer
# given to the reader by name must move the output).
SAB_ID="S5573-reader-dominated-asks-another"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="core"
SAB_DESC='the reader `dominated` of what the scan proves is no reader of scan_asks.def'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5573."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (scan_answer(s->cx, SCAN_ASK_DOMINATED,
                    req_proving_scan(s->cx, &cs) == CLP_SELF)) return true;'
SAB_AFTER='    if (req_proving_scan(s->cx, &cs) == CLP_SELF) return true;   /* SABOTAGE S5573 */'
