#!/usr/bin/env bash
# S5704 -- K222: the define-time query's storage.
# (Lane kitbugs, 2026-12-26; review r392, "Owed sabotage rows".)
SAB_ID="S5704-nomem-query-storage-refused"
SAB_FILE="memfn/src/compose.c"
SAB_SUITES="memfnnomem"
SAB_DESC='in an MF_TRACE kit a define whose query storage was refused answers -1, a refusal'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5704."
SAB_REACH_POP='tests/memfn/nomem_check.c|case C_DEFINE:|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (!qr.proof) return kit_nomem(art, "mf_define");     /* R-59 */'
SAB_AFTER='        if (!qr.proof) return kit_fail(art, "mf_define: out of memory");   /* SABOTAGE S5704 */'
