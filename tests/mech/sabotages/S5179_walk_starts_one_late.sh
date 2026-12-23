#!/usr/bin/env bash
# S5179 (K219, review r310) -- the first target after the kept part of the last walk is not read: a save set misses what it writes and what it calls, and answers are wrong on calls without a cycle; tests/recursion.
SAB_ID='S5179-walk_starts_one_late'
SAB_FILE='src/gen/emit_vm.c'
SAB_SUITES='harness recursion'
SAB_DESC='the first target after the kept part of the last walk is not read: a save set misses what it writes and what it calls, and answers are wrong on calls without a cycle; tests/recursion'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5179.'
SAB_HARNESS_TARGET='tests/recursion'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    for (int h = n; h < v->reach_n; h++) {'
SAB_AFTER='    for (int h = n ? n + 1 : 0; h < v->reach_n; h++) {   /* SABOTAGE S5179 */'
