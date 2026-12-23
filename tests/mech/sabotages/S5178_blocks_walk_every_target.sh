#!/usr/bin/env bash
# S5178 (K219, review r310) -- the inlined calls' save blocks walk every target, not only what an inlined one reaches: same answers, all the walks done twice; tests/resource Section 1f counts the steps.
SAB_ID='S5178-blocks_walk_every_target'
SAB_FILE='src/gen/emit_vm.c'
SAB_SUITES='resource'
SAB_DESC='the inlined calls'\'' save blocks walk every target, not only what an inlined one reaches: same answers, all the walks done twice; tests/resource Section 1f counts the steps'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5178.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^walkwork_case regions|10'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (!need[i]) continue;
'
SAB_AFTER='        (void)need;   /* SABOTAGE S5178 */
'
