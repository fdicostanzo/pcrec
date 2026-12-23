#!/usr/bin/env bash
# S4974 (lane possquad) -- an item that must match does not cut the enclosing context off the calls before it, so their groups see follows they never have: a verdict is lost, no answer moves; run_possessify_tests.sh section 12 reads the stamp.
SAB_ID='S4974-poss_literal_does_not_cut_dep'
SAB_FILE='src/opt/possessify.c'
SAB_SUITES='possessify'
SAB_DESC='an item that must match does not cut the enclosing context off the calls before it, so their groups see follows they never have: a verdict is lost, no answer moves; run_possessify_tests.sh section 12 reads the stamp'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4974.'
SAB_REACH_POP='tests/possessify/run_possessify_tests.sh|^1/1 0 \(a\+\)b\(\(\?1\)c\)d|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        P->dep.follow = P->dep.end = false;
    }
    memcpy(cur'
SAB_AFTER='        /* SABOTAGE S4974 */
    }
    memcpy(cur'
