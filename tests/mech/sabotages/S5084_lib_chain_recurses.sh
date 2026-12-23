#!/usr/bin/env bash
# S5084 (K218) -- the lib closure calls itself for each file it reads.
SAB_ID='S5084-lib_chain_recurses'
SAB_FILE='src/parse/rxt_source.c'
SAB_SUITES='resource'
SAB_DESC='a C frame per lib file again: a chain of 4,000 overflows a 1 MB stack; tests/resource Section 1f'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5084.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|a chain of $kind lines|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (closure_enter(cl, kid, rp) != 0) return -1;
        kid->up = s;
        kid->cur = 0;
        s = kid;
'
SAB_AFTER='        if (closure_walk(cl, kid, rp) != 0) return -1;   /* SABOTAGE S5084 */
'
