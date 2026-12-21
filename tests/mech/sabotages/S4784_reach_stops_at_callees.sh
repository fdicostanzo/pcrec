#!/usr/bin/env bash
# S4784 (lane earlyrefuse, 2026-12-21) -- the closure walk stops at a target's direct callees.
#
# WHAT IT BREAKS. A save set misses what a callee's callee writes, so the caller reads a clobbered capture.
#
# WHERE IT IS SEEN. tests/recursion (the corpus and the differential against libpcre2).
SAB_ID="S4784-reach-stops-at-callees"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="harness recursion"
SAB_HARNESS_TARGET="tests/recursion"
SAB_DESC='the closure walk stops at a target'\''s direct callees'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4784."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    for (int h = 0; h < v->reach_n; h++) {
        const int j = v->reach_q[h];
        for (int x'
SAB_AFTER='    for (int h = 0; h < v->reach_n && h < 1; h++) {   /* SABOTAGE S4784 */
        const int j = v->reach_q[h];
        for (int x'
