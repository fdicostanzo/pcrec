#!/usr/bin/env bash
# S5707 -- r392 F7: the span lists of the window shape.
# (Lane kitbugs, 2026-12-26; review r392, "Owed sabotage rows".)
SAB_ID="S5707-nomem-span-lists-refused"
SAB_FILE="memfn/src/formhash.c"
SAB_SUITES="memfnnomem"
SAB_DESC='a window form'"'"'s hash whose span lists were refused answers -1 (names no form)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5707."
SAB_REACH_POP='tests/memfn/nomem_check.c|case C_FORM_SPAN:|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='if (!w->st_set || !w->st_tab) { nomem = 1; goto out; }'
SAB_AFTER='if (!w->st_set || !w->st_tab) goto out;   /* SABOTAGE S5707 */'
