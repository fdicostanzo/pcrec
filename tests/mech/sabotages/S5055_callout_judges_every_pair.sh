#!/usr/bin/env bash
# S5055 (K205, r301 SMALL-3) -- the callout witness search judges the same subject again for every pair of ways.
SAB_ID='S5055-callout_judges_every_pair'
SAB_FILE='src/opt/callout.c'
SAB_SUITES='resource'
SAB_DESC='co_try judges a subject the last try of the same way already failed on: same refusal, cubic in the ways of the alternation; tests/resource Section 1f counts the subjects judged'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5055.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|walkwork_case cotry |1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (same) return NULL;
    wk->judged++;'
SAB_AFTER='    (void)same;   /* SABOTAGE S5055 */
    wk->judged++;'
