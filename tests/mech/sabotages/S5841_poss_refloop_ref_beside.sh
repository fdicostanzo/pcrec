#!/usr/bin/env bash
# S5841 (K265, review r403 F3, lane refloop) -- a reference to the RIGHT of a loop is taken for one in its body, so the loop that gives back is not counted
SAB_ID='S5841-poss_refloop_ref_beside'
SAB_FILE='src/opt/possessify.c'
SAB_SUITES='harness refempty'
SAB_HARNESS_TARGET='tests/possessify/refempty.rxt'
SAB_DESC='a reference to the RIGHT of a loop is taken for one in its body, so the loop that gives back is not counted'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5841. Witness: (?:b(c?)k)+\1 on bkbck'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                if (in & HOLDS_REF)'
SAB_AFTER='                if ((holds | in) & HOLDS_REF)   /* SABOTAGE S5841 */'
