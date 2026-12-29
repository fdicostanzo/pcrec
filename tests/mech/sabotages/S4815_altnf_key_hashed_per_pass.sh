#!/usr/bin/env bash
# S4815 (lane altbound, 2026-12-22, K197 and K198) -- a merge pass hashes every position of every branch again.
#
# WHAT IT BREAKS. K197 in time: width times width steps per branch and level, 25 s for the stair witness.
#
# WHERE IT IS SEEN. tests/resource/run_resource_tests.sh section 1g (the stair and mstair witnesses, over the CPU stop;
# no counter records a key hashed again).
SAB_ID="S4815-altnf-key-hashed-per-pass"
SAB_FILE="src/opt/altnf.c"
SAB_SUITES="resource"
SAB_DESC='a merge pass hashes every position of every branch again'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4815."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return p < 0 ? b->sum : b->sum - anf_mix(b->cl[p]->h, p);'
SAB_AFTER='    AnfKey h = 0;   /* SABOTAGE S4815 */
    for (int i = 0; i < b->w; i++)
        if (i != p) h += anf_mix(b->cl[i]->h, i);
    return h;'
