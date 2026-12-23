#!/usr/bin/env bash
# S5118 (K216) -- the group facts mark all groups of a name again at every reference to it.
SAB_ID='S5118-members_marked_per_reference'
SAB_FILE='src/facts/groups.c'
SAB_SUITES='resource'
SAB_DESC='the group facts mark all groups of a name again at every reference to it: same answers, quadratic; tests/resource Section 1f counts the steps'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5118.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^walkwork_case refread|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            if (*c) return;
'
SAB_AFTER='            /* SABOTAGE S5118 */
'
