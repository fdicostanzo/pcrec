#!/usr/bin/env bash
# S4935 (lane eqclass, 2026-12-22, K203) -- two classes with one hash share a record whatever their intervals are.
#
# WHAT IT BREAKS. Two different classes count as equal: a branch is dropped as a duplicate, or a prefix is factored out that the branches do not share.
#
# WHERE IT IS SEEN. tests/altcls/altnf_rules.rxt, the two K203 blocks: two different classes built to have one 64-bit hash. In the first rule M would drop
# the second branch, in the second only rule P compares the two (MERGES 0, FACTORED 1).
SAB_ID="S4935-altnf-class-record-trusts-its-hash"
SAB_FILE="src/opt/altnf.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/altcls/altnf_rules.rxt"
SAB_DESC='two classes with one hash share a record whatever their intervals are'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4935."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (e->n == n && d == n) return e;'
SAB_AFTER='        if (d >= 0) return e;   /* SABOTAGE S4935 */'
