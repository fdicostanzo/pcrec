#!/usr/bin/env bash
# S5127 (K219) -- a cycle is asked for a walk to go on from through one of its targets only: same answers, quadratic on a chain of cycles; tests/resource Section 1f counts the steps.
SAB_ID='S5127-reach_asks_one_of_a_cycle'
SAB_FILE='src/gen/emit_vm.c'
SAB_SUITES='resource'
SAB_DESC='a cycle is asked for a walk to go on from through one of its targets only: same answers, quadratic on a chain of cycles; tests/resource Section 1f counts the steps'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5127.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^walkwork_case regions|10'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    for (int k = 0; k < nm; k++) {
        const int *c'
SAB_AFTER='    for (int k = 0; k < nm; k++) {
        if (m[k] != i) continue;   /* SABOTAGE S5127 */
        const int *c'
