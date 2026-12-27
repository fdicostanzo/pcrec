#!/usr/bin/env bash
# S5734 -- K229: E-func holds where its contract declines.
# (Lane kitbugs, 2026-12-26; review r392, "Owed sabotage rows".)
SAB_ID="S5734-func-row-wider"
SAB_FILE="memfn/src/window_frame.c"
SAB_SUITES="n2sample"
SAB_DESC='E-func'"'"'s predicate asks nothing of the frame its contract keys, so the gate declines a row that holds (no choice and no byte moves)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5734."
SAB_REACH_POP='tests/memfn/n2_sample_patterns.txt|.|8'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return s->form == MF_FORM_FUNC && s->handoff == MF_H_RETURN
           && s->wfloor != MF_WFLOOR_EXPR && e_legacy_holds(x);'
SAB_AFTER='    return s && e_legacy_holds(x);   /* SABOTAGE S5734 */'
