#!/usr/bin/env bash
# S5823 (K266, lane k266) -- a fixed count over a body that can be empty is taken for one way
SAB_ID='S5823-poss_two_ways_fixed_count'
SAB_FILE='src/opt/possessify.c'
SAB_SUITES='harness refempty'
SAB_HARNESS_TARGET='tests/possessify/twoways.rxt'
SAB_DESC='a fixed count over a body that can be empty is taken for one way'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5823. Witness: (?:(c?){2}b){2}\1k on cbcbck'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        else if (r->empty_sets && (a->u.rep.rmin != 1 || a->u.rep.rmax != 1))'
SAB_AFTER='        else if (r->empty_sets && a->u.rep.rmin != a->u.rep.rmax)   /* SABOTAGE S5823 */'
