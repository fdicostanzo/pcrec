#!/usr/bin/env bash
# S4898 (lane altboundfix2, 2026-12-22, review r287) -- a false match is charged its whole width in units, not the positions its comparison read.
#
# WHAT IT BREAKS. F2: 256 words with one 64-bit key are given up after less than a millisecond of comparing.
#
# WHERE IT IS SEEN. tests/resource/run_resource_tests.sh section 1g (samekey).
SAB_ID="S4898-altnf-false-match-charged-whole"
SAB_FILE="src/opt/altnf.c"
SAB_SUITES="resource"
SAB_DESC='a false match is charged its whole width in units, not the positions its comparison read'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4898."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    anf_tick_reads(r, 1 + d);
    return false;'
SAB_AFTER='    anf_tick(r, 1 + b->w);   /* SABOTAGE S4898 */
    return false;'
