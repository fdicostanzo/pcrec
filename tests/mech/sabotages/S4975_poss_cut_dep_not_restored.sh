#!/usr/bin/env bash
# S4975 (lane possquad) -- what a literal cuts off in one branch stays cut off in the next, so a call there does not pass its group's follow on (K210).
SAB_ID='S4975-poss_cut_dep_not_restored'
SAB_FILE='src/opt/possessify.c'
SAB_SUITES='harness'
SAB_HARNESS_TARGET='tests/recursion/k210.rxt'
SAB_DESC='what a literal cuts off in one branch stays cut off in the next, so a call there does not pass its group'"'"'s follow on (K210)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4975.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    pss_walk(P, t, cur, cur_end, encl, ck);   /* the spine'"'"'s head */
    P->dep = dep;'
SAB_AFTER='    pss_walk(P, t, cur, cur_end, encl, ck);   /* the spine'"'"'s head */
    (void)dep;   /* SABOTAGE S4975 */'
