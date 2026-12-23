#!/usr/bin/env bash
# S5141 (K220) -- the later lines of a file are linked right behind its first, newest first.
SAB_ID='S5141-reach_lines_linked_backwards'
SAB_FILE='src/parse/rxt_source.c'
SAB_SUITES='code'
SAB_DESC='the later lines of a file are linked right behind its first, newest first: the trust refusal names the last unpinned line that reaches the code, not the first'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5141.'
SAB_REACH_POP='tests/code/run_code_tests.sh|dual_three.rxt:2|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (first != i) g->e[g->e[first].tail].next = i;
    g->e[first].tail = i;
'
SAB_AFTER='    if (first != i) { g->e[i].next = g->e[first].next; g->e[first].next = i; }   /* SABOTAGE S5141 */
'
