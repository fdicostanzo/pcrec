#!/usr/bin/env bash
# S5821 (K266, lane k266) -- an alternation with two empty branches is not seen as two ways
SAB_ID='S5821-poss_two_ways_alt_unseen'
SAB_FILE='src/opt/possessify.c'
SAB_SUITES='harness refempty'
SAB_HARNESS_TARGET='tests/possessify/twoways.rxt'
SAB_DESC='an alternation with two empty branches is not seen as two ways'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5821. Witness: (?:(?:|())b){2}\1 on bb'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            if (x.nullable && acc->nullable && sets_one) g->two_ways = true;'
SAB_AFTER='            /* SABOTAGE S5821 */'
