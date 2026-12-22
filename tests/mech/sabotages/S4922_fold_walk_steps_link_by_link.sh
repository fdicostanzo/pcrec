#!/usr/bin/env bash
# S4922 ([CPSET-ADD-QUAD], lane landfix, r292 F2) -- the fold walk does not search for the next interval's first link: it steps to it one link at a time.
SAB_ID='S4922-fold_walk_steps_link_by_link'
SAB_FILE='src/core/fold.c'
SAB_SUITES='resource'
SAB_DESC='fold_link_in reaches the interval one link at a time: same answers, a walk of the fold table per caseless character; tests/resource Section 1f counts it on a caseless word'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4922.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^walkwork_case cpset |1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            i = fold_link_first(in->iv[*k].lo);'
SAB_AFTER='            { i++; --*k; continue; }   /* SABOTAGE S4922 */'
