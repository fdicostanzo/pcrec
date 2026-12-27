#!/usr/bin/env bash
# S5700 -- K222: the NONE ask reads a refused block as a refusal.
# (Lane kitbugs, 2026-12-26; review r392, "Owed sabotage rows".)
SAB_ID="S5700-nomem-plain-ask-refused"
SAB_FILE="memfn/src/window_ask.c"
SAB_SUITES="memfnnomem"
SAB_DESC='mf_wdecide with no frame answers -1 (no form applies) where the C heap refused one of its blocks'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5700."
SAB_REACH_POP='tests/memfn/nomem_check.c|case C_ASK_NONE:|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (hp.oom) {                       /* R-59, as the framed body */'
SAB_AFTER='    if (0) {                            /* SABOTAGE S5700 */'
