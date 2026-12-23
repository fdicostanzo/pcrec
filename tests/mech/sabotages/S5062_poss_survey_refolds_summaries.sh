#!/usr/bin/env bash
# S5062 (lane stackfix, review r302 F4) -- only the survey walk folds a group's gate summary again for every group around it; tests/resource Section 1i counts its own record
SAB_ID='S5062-poss_survey_refolds_summaries'
SAB_FILE='src/opt/possessify.c'
SAB_SUITES='resource'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^walkwork_case survey|1'
SAB_DESC='only the survey walk folds a group'"'"'s gate summary again for every group around it; tests/resource Section 1i counts its own record'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5062.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (!rec->sum) {'
SAB_AFTER='    if (!rec->sum || P->fn) {   /* SABOTAGE S5062 */'
