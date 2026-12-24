#!/usr/bin/env bash
# S5078 (K213) -- a library read by the closure leaves no digest.
SAB_ID='S5078-lib_digest_not_recorded'
SAB_FILE='src/parse/rxt_source.c'
SAB_SUITES='code'
SAB_DESC='a second lib line naming a file already read has no digest, so its wrong pin passes; tests/code arm 13'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5078.'
SAB_REACH_POP='tests/code/run_code_tests.sh|a wrong pin on the second line naming a library|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (!closure_read(cl, s->real, s->sha256)) return 0;'
SAB_AFTER='    if (!closure_read(cl, s->real, s == cl->root ? s->sha256 : NULL)) return 0;   /* SABOTAGE S5078 */'
