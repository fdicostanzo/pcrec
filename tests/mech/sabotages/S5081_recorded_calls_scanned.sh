#!/usr/bin/env bash
# S5081 (K213) -- each call of a definition is looked up by a scan of its recorded calls.
SAB_ID='S5081-recorded_calls_scanned'
SAB_FILE='src/parse/rxt_compose.c'
SAB_SUITES='resource'
SAB_GROUPS="resource:possess"
SAB_DESC='the search for a whole-pattern recursion scans the recorded calls: same artifact, quadratic; tests/resource group possess counts the entries compared'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5081.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|compose_case inner|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        const size_t mid = lo + (hi - lo) / 2;
'
SAB_AFTER='        const size_t mid = lo;   /* SABOTAGE S5081 */
'
