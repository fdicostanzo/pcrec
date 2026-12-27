#!/usr/bin/env bash
# S5706 -- r392 F7: the sink's block for a long line.
# (Lane kitbugs, 2026-12-26; review r392, "Owed sabotage rows".)
SAB_ID="S5706-nomem-long-line-dropped"
SAB_FILE="memfn/src/formhash.c"
SAB_SUITES="memfnnomem"
SAB_DESC='a rendered line over 512 bytes whose buffer was refused is left out, and the form'"'"'s hash is of the rest'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5706."
SAB_REACH_POP='tests/memfn/nomem_check.c|case C_FORM_SPAN:|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (!big) { ((nbuf *)u)->oom = 1; return; }'
SAB_AFTER='    if (!big) return;   /* SABOTAGE S5706 */'
