#!/usr/bin/env bash
# S4882 ([CPSET-ADD-QUAD], lane cpset) -- the last interval is not asked first, so an append pays a whole binary search.
SAB_ID='S4882-cpset_append_not_first'
SAB_FILE='src/core/cpset.c'
SAB_SUITES='resource'
SAB_DESC='cpset_first loses the append test on the last interval (it still answers past-the-end after the search): same answers; tests/resource Section 1f holds in-order letters to 3 steps per operation'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4882.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^cpset_case |5'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (s->iv[s->n - 1].hi + 1 < lo) return s->n;
    int a = 0, b = s->n - 1;            /* the answer is in [a, b] */'
SAB_AFTER='    int a = 0, b = s->n;   /* SABOTAGE S4882 */'
