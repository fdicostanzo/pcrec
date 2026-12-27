#!/usr/bin/env bash
# S5705 -- K222: a refused block of the form hash's scratch arena.
# (Lane kitbugs, 2026-12-26; review r392, "Owed sabotage rows".)
SAB_ID="S5705-nomem-hash-block-refused"
SAB_FILE="memfn/src/formhash.c"
SAB_SUITES="memfnnomem"
SAB_DESC='a form hash whose scratch arena was refused a block answers -1 (names no form)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5705."
SAB_REACH_POP='tests/memfn/nomem_check.c|case C_FORM_HASH:|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    else a->oom = 1;'
SAB_AFTER='    /* SABOTAGE S5705 */'
