#!/usr/bin/env bash
# S5064 (lane stackfix, review r302 F5) -- a gate added to a list is not marked, so its copies count against the limit of different gates; tests/resource Section 1i reads the stamp
SAB_ID='S5064-poss_joined_gate_unmarked'
SAB_FILE='src/opt/possessify.c'
SAB_SUITES='resource'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^posslimit_is .3 different gates|1'
SAB_DESC='a gate added to a list is not marked, so its copies count against the limit of different gates; tests/resource Section 1i reads the stamp'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5064.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        c->g->mark = P->mark;
'
SAB_AFTER='        /* SABOTAGE S5064 */
'
