#!/usr/bin/env bash
# S4784 (lane earlyrefuse, 2026-12-21) -- the closure walk stops at a target's direct callees.
#
# WHAT IT BREAKS. A save set misses what a callee's callee writes, where the walk did not go on from that callee's (K219):
# through a cycle, or a second callee not reached before. The walk that starts one target late on calls without a cycle is
# S5179.
#
# WHERE IT IS SEEN. tests/recursion: wrong groups in the corpus, and patterns refused by an internal error (the last block
# of k219.rxt, the second count of run_recursion_diff.sh section 6). The first count there, 26, is right under it.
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
