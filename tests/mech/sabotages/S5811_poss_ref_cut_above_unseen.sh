#!/usr/bin/env bash
# S5811 (K265, lane k265) -- a cut AROUND the group is not seen, only one inside it
SAB_ID='S5811-poss_ref_cut_above_unseen'
SAB_FILE='src/opt/possessify.c'
SAB_SUITES='harness refempty'
SAB_HARNESS_TARGET='tests/possessify/refempty.rxt'
SAB_DESC='a cut AROUND the group is not seen, only one inside it'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5811. Witness: b+(?>(k*))\1 on bbk'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            holds |= HOLDS_CUT;
            under = true;'
SAB_AFTER='            holds |= HOLDS_CUT;   /* SABOTAGE S5811 */'
