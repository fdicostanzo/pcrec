#!/usr/bin/env bash
# S5843 (K265, review r403 F3, lane refloop) -- one loop that holds a reference exempts every loop of the pattern, the one inside it included
SAB_ID='S5843-poss_refloop_inner_exempt'
SAB_FILE='src/opt/possessify.c'
SAB_SUITES='harness refempty'
SAB_HARNESS_TARGET='tests/possessify/refempty.rxt'
SAB_DESC='one loop that holds a reference exempts every loop of the pattern, the one inside it included'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5843. Witness: (?:c(?:b(c?)k)+\1)+ on cbkbck'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            if (gives_back && !pcrec_keymap_get(&F->refloop, (uintptr_t)a))'
SAB_AFTER='            if (gives_back && !F->refloop.n)   /* SABOTAGE S5843 */'
