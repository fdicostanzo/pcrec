#!/usr/bin/env bash
# S5708 -- r392 F6: the form hash drops mf_emit's out-of-memory answer.
# (Lane kitbugs, 2026-12-26; review r392, "Owed sabotage rows".)
SAB_ID="S5708-nomem-hash-emit-dropped"
SAB_FILE="memfn/src/formhash.c"
SAB_SUITES="memfnnomem"
SAB_DESC='in an MF_TRACE kit a form hash whose mf_emit ran out of memory answers -1 (names no form)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5708."
SAB_REACH_POP='tests/memfn/nomem_check.c|case C_FORM_PAIR:|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (rc == MF_NOMEM) *nomem = 1;'
SAB_AFTER='    (void)nomem;   /* SABOTAGE S5708 */'
