#!/usr/bin/env bash
# S5721 -- K223: each measured row is read against every earlier one again.
# (Lane kitbugs, 2026-12-26; review r392, "Owed sabotage rows".)
SAB_ID="S5721-twin-scan-per-row"
SAB_FILE="memfn/src/compose.c"
SAB_SUITES="resource"
SAB_DESC='mf_art_begin compares each measured row'"'"'s key with every earlier key, n(n-1)/2 string compares'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5721."
SAB_REACH_POP='tests/resource/run_resource_tests.sh|mfbegin_calls 4000|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (again && again[i]) return "a key twice";'
SAB_AFTER='        for (uint32_t j = 0; again && j < i; j++)   /* SABOTAGE S5721 */
            if (!strcmp(ms->rows[j].key, r->key)) return "a key twice";'
