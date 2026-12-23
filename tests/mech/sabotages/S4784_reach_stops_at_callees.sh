#!/usr/bin/env bash
# S4784 (lane earlyrefuse, 2026-12-21) -- the closure walk stops at a target's direct callees.
#
# WHAT IT BREAKS. A save set misses what a callee's callee writes. Answers move only through a cycle of two or more
# targets; three acyclic shapes tried kept theirs (review r274 F7), so the slot count is held too.
#
# WHERE IT IS SEEN. tests/recursion (the corpus, the differential against libpcre2, and run_recursion_diff.sh section 6: 17
# slots where 26 are due).
SAB_ID="S4784-reach-stops-at-callees"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="harness recursion"
SAB_HARNESS_TARGET="tests/recursion"
SAB_DESC='the closure walk stops at a target'\''s direct callees'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4784."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    for (int h = n; h < v->reach_n; h++) {
        const int j = v->reach_q[h];
        for (int x'
SAB_AFTER='    for (int h = n; h < v->reach_n && h < n + 1; h++) {   /* SABOTAGE S4784 */
        const int j = v->reach_q[h];
        for (int x'
