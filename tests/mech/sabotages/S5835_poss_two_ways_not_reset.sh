#!/usr/bin/env bash
# S5835 (K266, review r404 F2, lane k266c) -- one loop with two empty ways costs every loop judged after it
SAB_ID='S5835-poss_two_ways_not_reset'
SAB_FILE='src/opt/possessify.c'
SAB_SUITES='possessify'
SAB_DESC='the two-ways flag is not cleared between loops: one loop that has them costs every loop judged after it its possessive form, and no answer moves'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5835. Witness: (?:ck)+b(?:b(?:|())k){2}\1, 1/2 marked, 0/2 planted'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    g->two_ways = false;'
SAB_AFTER='    /* SABOTAGE S5835 */'
