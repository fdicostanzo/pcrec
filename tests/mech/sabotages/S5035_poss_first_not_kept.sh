#!/usr/bin/env bash
# S5035 (lane possquadfix, review r299) -- a node's FIRST, a caseless reference's fold in it, is folded again for every loop around it; tests/resource Section 1i counts it (F3).
SAB_ID='S5035-poss_first_not_kept'
SAB_FILE='src/opt/possessify.c'
SAB_SUITES='resource'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^walkwork_case possess .N caseless references|1'
SAB_DESC='a node'"'"'s FIRST, a caseless reference'"'"'s fold in it, is folded again for every loop around it; tests/resource Section 1i counts it (F3)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5035.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        f->rec->has_first = true;'
SAB_AFTER='        f->rec->has_first = false;   /* SABOTAGE S5035 */'
