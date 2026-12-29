#!/usr/bin/env bash
# S5820 (K266, lane k266) -- the verdict does not ask whether two empty ways leave a group differently
SAB_ID='S5820-poss_two_ways_ignored'
SAB_FILE='src/opt/possessify.c'
SAB_SUITES='harness refempty'
SAB_HARNESS_TARGET='tests/possessify/twoways.rxt'
SAB_DESC='the verdict does not ask whether two empty ways leave a group differently'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5820. Witness: (?:b(?:|())k){2}\1 on bkbk'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (g->two_ways) { *why = "two-empty-ways"; return false; }'
SAB_AFTER='    /* SABOTAGE S5820 */'
