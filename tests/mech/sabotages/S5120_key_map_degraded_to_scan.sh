#!/usr/bin/env bash
# S5120 (K215) -- the key map starts every probe at cell 0, so an atomic group is searched for from the start of the discharge set.
SAB_ID='S5120-key_map_degraded_to_scan'
SAB_FILE='src/core/keymap.c'
SAB_SUITES='resource'
SAB_DESC='the key map starts every probe at cell 0, so an atomic group is searched for from the start of the discharge set: same answers, quadratic; tests/resource Section 1f counts the steps'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5120.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^walkwork_case discharge|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    uint64_t h = key * UINT64_C(0x9E3779B97F4A7C15);
'
SAB_AFTER='    uint64_t h = 0;   /* SABOTAGE S5120 */
'
