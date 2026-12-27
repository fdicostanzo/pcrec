#!/usr/bin/env bash
# S5732 -- K229: A-model holds where its contract declines.
# (Lane kitbugs, 2026-12-26; review r392, "Owed sabotage rows".)
SAB_ID="S5732-model-row-wider"
SAB_FILE="memfn/src/window_stop.c"
SAB_SUITES="memfnfinder"
SAB_DESC='A-model'"'"'s predicate does not ask for the re-seeded entry its contract keys; the N2 sample reaches no such site, the traced purity run does'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5732."
SAB_REACH_POP='tests/memfn/run_finder.sh|for tab in wfE wfA|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return entry_is(x, MF_ENTRY_RESEED) && m->f0'
SAB_AFTER='    return m->f0   /* SABOTAGE S5732 */'
