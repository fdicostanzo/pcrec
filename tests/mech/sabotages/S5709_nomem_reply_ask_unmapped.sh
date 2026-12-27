#!/usr/bin/env bash
# S5709 -- K222: pcrec reads the kit's out-of-memory answer as an internal error.
# (Lane kitbugs, 2026-12-26; review r392, "Owed sabotage rows".)
SAB_ID="S5709-nomem-reply-ask-unmapped"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="resource"
SAB_DESC='a compile whose window ask ran out of memory fails with "internal error: the memfn kit refused", not "out of memory"'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5709."
SAB_REACH_POP='tests/core/alloc_check.c|"W1 \(DFA\)"|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (rc == MF_NOMEM)                 /* the kit'"'"'s own heap (memfn R-59, K222) */'
SAB_AFTER='    if (0)                              /* SABOTAGE S5709 */'
