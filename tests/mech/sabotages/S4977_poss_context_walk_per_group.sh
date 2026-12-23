#!/usr/bin/env bash
# S4977 (lane possquad) -- the context walk runs once per group number again instead of once: same contexts, quadratic work in a call chain; tests/resource Section 1i counts it (K210).
SAB_ID='S4977-poss_context_walk_per_group'
SAB_FILE='src/opt/possessify.c'
SAB_SUITES='resource'
SAB_DESC='the context walk runs once per group number again instead of once: same contexts, quadratic work in a call chain; tests/resource Section 1i counts it (K210)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4977.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^walkwork_case possess '"'"'chain|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        pss_root(P, root);
        P->collect = false;'
SAB_AFTER='        for (int i = 0; i < P->ncc; i++) { P->nedge = 0; P->nctx = P->ncc; pss_root(P, root); }   /* SABOTAGE S4977 */
        P->collect = false;'
