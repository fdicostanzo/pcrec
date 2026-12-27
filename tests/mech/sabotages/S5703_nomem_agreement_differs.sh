#!/usr/bin/env bash
# S5703 -- K222: a traced define reads the re-ask's refused block as a disagreement.
# (Lane kitbugs, 2026-12-26; review r392, "Owed sabotage rows".)
SAB_ID="S5703-nomem-agreement-differs"
SAB_FILE="memfn/src/window_ask.c"
SAB_SUITES="memfnnomem"
SAB_DESC='in an MF_TRACE kit a define whose re-ask ran out of memory is refused as a reply that differs, not as MF_NOMEM'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5703."
SAB_REACH_POP='tests/memfn/nomem_check.c|case C_DEFINE:|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        *nomem = asked_rc == MF_NOMEM;'
SAB_AFTER='        *nomem = 0;   /* SABOTAGE S5703 */'
