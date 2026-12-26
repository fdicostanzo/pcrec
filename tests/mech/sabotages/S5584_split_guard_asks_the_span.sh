#!/usr/bin/env bash
# S5584 (lane joinp1fix, 2026-12-26; review r389 question 8, r388 F4) -- THE SPLIT'S GUARD ASKS A SPAN QUESTION. A split's
# search has a DFA finisher, so SPAN is "yes" for it by routing whatever its machine accepts, and the guard holds nothing.
# Detector: tests/core/scan_asks_check.py (`split-search`: told its machine is inexact, the compile must stop).
SAB_ID="S5584-split-guard-asks-the-span"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="core"
SAB_DESC='the guard of a search that runs no VM asks whether the span is the match'\''s, not whether the machine is exact'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5584."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (!pcrec_scan_says(cx, SCAN_ASK_SPLIT_SEARCH))'
SAB_AFTER='    if (!pcrec_scan_says(cx, SCAN_ASK_LISTING_SPAN))   /* SABOTAGE S5584 */'
