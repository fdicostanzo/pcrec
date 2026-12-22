#!/usr/bin/env bash
# S5034 (lane possquadfix, review r299) -- a group's gate summary is folded again for every group around it; tests/resource Section 1h counts it (F2).
SAB_ID='S5034-poss_summary_not_kept'
SAB_FILE='src/opt/possessify.c'
SAB_SUITES='resource'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^walkwork_case possess .(N gates in N groups|two lists of N gates)|2'
SAB_DESC='a group'"'"'s gate summary is folded again for every group around it; tests/resource Section 1h counts it (F2)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5034.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (!rec->sum) {'
SAB_AFTER='    if (true) {   /* SABOTAGE S5034 */'
