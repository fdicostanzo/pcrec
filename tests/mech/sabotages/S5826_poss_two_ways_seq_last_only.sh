#!/usr/bin/env bash
# S5826 (K266, lane k266) -- a sequence sets a group while empty only when its first item does
SAB_ID='S5826-poss_two_ways_seq_last_only'
SAB_FILE='src/opt/possessify.c'
SAB_SUITES='harness refempty'
SAB_HARNESS_TARGET='tests/possessify/twoways.rxt'
SAB_DESC='a sequence sets a group while empty only when its first item does'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5826. Witness: (?:(?:|c?())b){2}\1 on bb'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            acc->empty_sets = nullable && (x.empty_sets || acc->empty_sets);'
SAB_AFTER='            acc->empty_sets = nullable && x.empty_sets;   /* SABOTAGE S5826 */'
