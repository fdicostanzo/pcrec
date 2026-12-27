#!/usr/bin/env bash
# S5731 -- K229: A-mass holds where its contract declines.
# (Lane kitbugs, 2026-12-26; review r392, "Owed sabotage rows".)
SAB_ID="S5731-mass-row-wider"
SAB_FILE="memfn/src/window_stop.c"
SAB_SUITES="n2sample"
SAB_DESC='A-mass'"'"'s predicate does not ask for the unstated entry its contract keys, so the gate declines a row that holds (no choice and no byte moves)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5731."
SAB_REACH_POP='tests/memfn/n2_sample_patterns.txt|.|8'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return entry_is(x, MF_ENTRY_NONE) && x->d'
SAB_AFTER='    return x->d   /* SABOTAGE S5731 */'
