#!/usr/bin/env bash
# S4976 (lane possquad) -- a call at the end of a group does not learn that the match may end after the group, so a lazy loop is made possessive (K210).
SAB_ID='S4976-poss_end_edge_dropped'
SAB_FILE='src/opt/possessify.c'
SAB_SUITES='harness'
SAB_HARNESS_TARGET='tests/recursion/k210.rxt'
SAB_DESC='a call at the end of a group does not learn that the match may end after the group, so a lazy loop is made possessive (K210)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4976.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (d.end)    cc_edge(P, v, CC_END, d.src, CC_END);
'
SAB_AFTER='    /* SABOTAGE S4976 */
'
