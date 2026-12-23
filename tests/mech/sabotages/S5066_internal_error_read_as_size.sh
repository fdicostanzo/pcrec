#!/usr/bin/env bash
# S5066 (lane stackfix, review r304 UNROLL-1) -- an internal error carries no label of its own, so a ladder trial or the probe takes it for a pattern that does not fit; tests/resource Section 2b (alloc_check W9 internal)
SAB_ID='S5066-internal_error_read_as_size'
SAB_FILE='src/core/compile.c'
SAB_SUITES='resource'
SAB_REACH_POP='tests/core/alloc_check.c|W9 internal \((the probe|the ladder)|2'
SAB_DESC='an internal error carries no label of its own, so a ladder trial or the probe takes it for a pattern that does not fit; tests/resource Section 2b (alloc_check W9 internal)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5066.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='(cx->failed_internal ? FIT_L_INTERNAL : 0u) |'
SAB_AFTER='(0 && cx->failed_internal ? FIT_L_INTERNAL : 0u) |   /* SABOTAGE S5066 */'
