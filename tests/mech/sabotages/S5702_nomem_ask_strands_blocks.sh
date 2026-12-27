#!/usr/bin/env bash
# S5702 -- R-59: a refused ask strands its blocks.
# (Lane kitbugs, 2026-12-26; review r392, "Owed sabotage rows".)
SAB_ID="S5702-nomem-ask-strands-blocks"
SAB_FILE="memfn/src/window_ask.c"
SAB_SUITES="memfnnomem"
SAB_DESC='mf_wdecide with no frame never frees its working blocks'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5702."
SAB_REACH_POP='tests/memfn/nomem_check.c|stranded a block|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    wd_free(&hp);
    if (hp.oom) {                       /* R-59'
SAB_AFTER='    (void)wd_free;   /* SABOTAGE S5702 */
    if (hp.oom) {                       /* R-59'
