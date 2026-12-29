#!/usr/bin/env bash
# S5813 (K265, lane k265) -- a loop around the group, the one that gives back included, is not seen
SAB_ID='S5813-poss_ref_loop_unseen'
SAB_FILE='src/opt/possessify.c'
SAB_SUITES='harness refempty'
SAB_HARNESS_TARGET='tests/possessify/refempty.rxt'
SAB_DESC='a loop around the group, the one that gives back included, is not seen'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5813. Witness: (?:b(c?)k)+\1 on bkbck'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            if (gives_back && !pcrec_keymap_get(&F->refloop, (uintptr_t)a))
                under = true;'
SAB_AFTER='            /* SABOTAGE S5813 */'
