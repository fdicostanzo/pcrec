#!/usr/bin/env bash
# S5822 (K266, lane k266) -- a quantifier over a body that can be empty is not seen as two ways
SAB_ID='S5822-poss_two_ways_rep_unseen'
SAB_FILE='src/opt/possessify.c'
SAB_SUITES='harness refempty'
SAB_HARNESS_TARGET='tests/possessify/twoways.rxt'
SAB_DESC='a quantifier over a body that can be empty is not seen as two ways'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5822. Witness: (?:()??b){2}\1 on bb'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        else if (r->empty_sets && (a->u.rep.rmin != 1 || a->u.rep.rmax != 1))'
SAB_AFTER='        else if (false)   /* SABOTAGE S5822 */'
