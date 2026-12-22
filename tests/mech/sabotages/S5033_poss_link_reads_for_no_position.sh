#!/usr/bin/env bash
# S5033 (lane possquadfix, review r299) -- an item with no position reads every successor of the sequence behind it, once per loop around it; tests/resource Section 1h counts it (F1).
SAB_ID='S5033-poss_link_reads_for_no_position'
SAB_FILE='src/opt/possessify.c'
SAB_SUITES='resource'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^walkwork_case possess .N zero-width items|1'
SAB_DESC='an item with no position reads every successor of the sequence behind it, once per loop around it; tests/resource Section 1h counts it (F1)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5033.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (bs_next(lasts, 0) == 256) return;'
SAB_AFTER='    /* SABOTAGE S5033 */'
