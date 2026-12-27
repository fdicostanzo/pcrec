#!/usr/bin/env bash
# S5824 (K266, lane k266) -- a callout does not count as a reader of the groups
SAB_ID='S5824-poss_two_ways_callout_no_reader'
SAB_FILE='src/opt/possessify.c'
SAB_SUITES='harness'
SAB_HARNESS_TARGET='tests/callouts/shapes.rxt'
SAB_DESC='a callout does not count as a reader of the groups'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5824. Witness: (?:b(?:|())k){2}(?C"g1set") on bkbk'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (a->k == A_CALLOUT) t->read[0] = true;'
SAB_AFTER='    /* SABOTAGE S5824 */'
