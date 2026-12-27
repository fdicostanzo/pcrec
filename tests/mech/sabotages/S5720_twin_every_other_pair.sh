#!/usr/bin/env bash
# S5720 -- K223: only every other neighbour pair of the sorted keys is compared.
# (Lane kitbugs, 2026-12-26; review r392, "Owed sabotage rows".)
SAB_ID="S5720-twin-every-other-pair"
SAB_FILE="memfn/src/compose.c"
SAB_SUITES="resource"
SAB_DESC='mf_art_begin accepts a measurement set with a key twice where the twins are the second pair in key order'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5720."
SAB_REACH_POP='tests/resource/run_resource_tests.sh|mfbegin_calls 2000 dup|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    for (uint32_t k = 1; k < m; k++)
        if (!strcmp(v[k - 1].key'
SAB_AFTER='    for (uint32_t k = 1; k < m; k += 2)   /* SABOTAGE S5720 */
        if (!strcmp(v[k - 1].key'
