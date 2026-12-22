#!/usr/bin/env bash
# S4885 ([CPSET-ADD-QUAD], lane cpset) -- a removal inside an interval loses the part above it.
SAB_ID='S4885-cpset_remove_drops_right_piece'
SAB_FILE='src/core/cpset.c'
SAB_SUITES='harness'
SAB_HARNESS_TARGET='tests/base/dot.rxt'
SAB_DESC='pcrec_cpset_remove keeps only the piece below the removed range; the dot keeps only the bytes below newline, so dot.rxt goes red; the bitset model check (run_cpset_structure.sh CHECK 4) sees it too'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4885.'
SAB_REACH_POP='tests/base/dot.rxt|^pattern|3'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (s->iv[j - 1].hi > hi) keep[nk++] = right;'
SAB_AFTER='    (void)right;   /* SABOTAGE S4885 */'
