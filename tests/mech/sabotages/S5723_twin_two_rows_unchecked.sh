#!/usr/bin/env bash
# S5723 -- r392 F9: a set of two rows is not checked.
# (Lane kitbugs, 2026-12-26; review r392, "Owed sabotage rows".)
SAB_ID="S5723-twin-two-rows-unchecked"
SAB_FILE="memfn/src/compose.c"
SAB_SUITES="resource"
SAB_DESC='mf_art_begin accepts a measurement set of two rows with one key'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5723."
SAB_REACH_POP='tests/resource/mf_begin_work.c|small_set\("aa"\)|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (m < 2) return NULL;'
SAB_AFTER='    if (m < 3) return NULL;   /* SABOTAGE S5723 */'
