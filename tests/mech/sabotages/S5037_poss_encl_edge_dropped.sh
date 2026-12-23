#!/usr/bin/env bash
# S5037 (lane possquadfix, review r299) -- what the loops around a call site start again with does not reach the called group through another context (F6).
SAB_ID='S5037-poss_encl_edge_dropped'
SAB_FILE='src/opt/possessify.c'
SAB_SUITES='harness'
SAB_HARNESS_TARGET='tests/recursion/k210.rxt'
SAB_REACH_POP='tests/recursion/k210.rxt|^# ENCLOSING LOOP|1'
SAB_DESC='what the loops around a call site start again with does not reach the called group through another context (F6)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5037.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    cc_edge(P, v, CC_ENCL, d.src, CC_ENCL);'
SAB_AFTER='    /* SABOTAGE S5037 */'
