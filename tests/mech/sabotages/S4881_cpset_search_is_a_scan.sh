#!/usr/bin/env bash
# S4881 ([CPSET-ADD-QUAD], lane cpset) -- the set search halves nothing: it walks from the first interval again.
SAB_ID='S4881-cpset_search_is_a_scan'
SAB_FILE='src/core/cpset.c'
SAB_SUITES='resource'
SAB_DESC='cpset_first steps one interval at a time instead of halving: same answers, a linear search per add; tests/resource Section 1f counts it on reversed and shuffled letters'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4881.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^cpset_case |5'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        int m = a + (b - a) / 2;'
SAB_AFTER='        int m = a;   /* SABOTAGE S4881 */'
