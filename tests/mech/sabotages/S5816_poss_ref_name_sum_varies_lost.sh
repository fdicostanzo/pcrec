#!/usr/bin/env bash
# S5816 (K265, lane k265b) -- a name's kept sum does not say that a member's text varies
SAB_ID='S5816-poss_ref_name_sum_varies_lost'
SAB_FILE='src/opt/possessify.c'
SAB_SUITES='harness refempty'
SAB_HARNESS_TARGET='tests/possessify/refempty.rxt'
SAB_DESC='a name'\''s kept sum does not say that a member'\''s text varies'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5816. Witness: (?J)b+(?<n>k)?+(?<n>)\k<n>|c\k<n> on bbk'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (known) f->varies = known->varies;'
SAB_AFTER='        /* SABOTAGE S5816 */'
