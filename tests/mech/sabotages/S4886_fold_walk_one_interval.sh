#!/usr/bin/env bash
# S4886 ([CPSET-ADD-QUAD], lane cpset) -- the Unicode fold walk stops at the set's first interval, so a caseless class folds only its lowest range.
SAB_ID='S4886-fold_walk_one_interval'
SAB_FILE='src/core/fold.c'
SAB_SUITES='harness'
SAB_HARNESS_TARGET='tests/utf8/fold.rxt'
SAB_DESC='fold_link_in never moves to the next interval, so (?i) under utf8 adds no partner for a member of a class above its first range; fold.rxt goes red'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4886.'
SAB_REACH_POP='tests/utf8/fold.rxt|^pattern|12'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    for (; *k < in->n && i < FOLD_NLINKS; ++*k) {'
SAB_AFTER='    for (; *k < 1 && *k < in->n && i < FOLD_NLINKS; ++*k) {   /* SABOTAGE S4886 */'
