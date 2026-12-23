#!/usr/bin/env bash
# S5082 (K217) -- an include line reads its file again whether or not it was read.
SAB_ID='S5082-fragment_read_per_chain'
SAB_FILE='src/parse/rxt_source.c'
SAB_SUITES='resource'
SAB_DESC='a fragment is read once for every chain of include lines that reaches it: same program, x2 per level; tests/resource Section 1f counts the files read'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5082.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|files in 6 reads|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (k < fr->n) { r->file = fr->v[k]; continue; }
'
SAB_AFTER='        (void)k;   /* SABOTAGE S5082 */
'
