#!/usr/bin/env bash
# S5730 -- K229: A-parked holds where its contract declines.
# (Lane kitbugs, 2026-12-26; review r392, "Owed sabotage rows".)
SAB_ID="S5730-parked-row-wider"
SAB_FILE="memfn/src/window_stop.c"
SAB_SUITES="n2sample"
SAB_DESC='A-parked'"'"'s predicate does not ask for the parked entry its contract keys, so the gate declines a row that holds (no choice and no byte moves)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5730."
SAB_REACH_POP='tests/memfn/n2_sample_patterns.txt|.|8'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (!entry_is(x, MF_ENTRY_PARKED)) return 0;'
SAB_AFTER='    /* SABOTAGE S5730 */'
