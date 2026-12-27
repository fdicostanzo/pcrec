#!/usr/bin/env bash
# S5722 -- r392 F9: the earlier of two equal rows is marked.
# (Lane kitbugs, 2026-12-26; review r392, "Owed sabotage rows".)
SAB_ID="S5722-twin-marks-earlier-row"
SAB_FILE="memfn/src/compose.c"
SAB_SUITES="resource"
SAB_DESC='a set with a bad value between two equal keys is refused for the key, not for the value that comes first'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5722."
SAB_REACH_POP='tests/resource/mf_begin_work.c|small_set\("aBa"\)|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='again[v[k].i] = 1;'
SAB_AFTER='again[v[k - 1].i] = 1;   /* SABOTAGE S5722 */'
