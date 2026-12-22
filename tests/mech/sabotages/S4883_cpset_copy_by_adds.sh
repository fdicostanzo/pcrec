#!/usr/bin/env bash
# S4883 ([CPSET-ADD-QUAD], lane cpset) -- a set unioned into an empty one is re-added interval by interval.
SAB_ID='S4883-cpset_copy_by_adds'
SAB_FILE='src/core/cpset.c'
SAB_SUITES='resource'
SAB_DESC='pcrec_cpset_add_set loses its whole copy, so each fold of a one-letter alternation re-adds the set so far: same answers, quadratic work; tests/resource Section 1f counts it'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4883.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^cpset_case |5'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (s->n == 0 && n > 0) {'
SAB_AFTER='    if (s->n == 0 && n < 0) {   /* SABOTAGE S4883 */'
