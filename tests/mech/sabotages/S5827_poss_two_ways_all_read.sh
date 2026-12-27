#!/usr/bin/env bash
# S5827 (K266, lane k266) -- every group counts as read, so a loop loses its possessive form with nothing to read its groups
SAB_ID='S5827-poss_two_ways_all_read'
SAB_FILE='src/opt/possessify.c'
SAB_SUITES='refempty'
SAB_DESC='every group counts as read, so a loop loses its possessive form with nothing to read its groups'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5827. Witness: (?:b(?:|())k){2}: the sweep'\''s floor of loops that keep it'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (t.read[0]) memset(t.read, true, n * sizeof *t.read);'
SAB_AFTER='    memset(t.read, true, n * sizeof *t.read);   /* SABOTAGE S5827 */'
