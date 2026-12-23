#!/usr/bin/env bash
# S4973 (lane possquad) -- a group's body does not read the contexts of its call sites, so a call inside it passes on only the lexical follow (K93, K210).
SAB_ID='S4973-poss_group_join_edge_dropped'
SAB_FILE='src/opt/possessify.c'
SAB_SUITES='harness'
SAB_HARNESS_TARGET='tests/recursion/k210.rxt'
SAB_DESC='a group'"'"'s body does not read the contexts of its call sites, so a call inside it passes on only the lexical follow (K93, K210)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4973.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        for (int k = 0; k < CC_CELLS; k++) cc_edge(P, v, k, no, k);'
SAB_AFTER='        (void)no;   /* SABOTAGE S4973 */'
