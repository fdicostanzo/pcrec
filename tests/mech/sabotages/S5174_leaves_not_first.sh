#!/usr/bin/env bash
# S5174 (K219, review r310) -- the targets that call nothing are not put first, so a helper of one caller comes between two callers of a chain: same answers, quadratic; tests/resource Section 1f counts the steps.
SAB_ID='S5174-leaves_not_first'
SAB_FILE='src/opt/callgraph.c'
SAB_SUITES='resource'
SAB_DESC='the targets that call nothing are not put first, so a helper of one caller comes between two callers of a chain: same answers, quadratic; tests/resource Section 1f counts the steps'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5174.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^walkwork_case regions|10'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (cg->eoff[i] == cg->eoff[i + 1]) edst[m++] = i + 1;
    }
    for (int k = n - 1; k >= 0; k--) {
        const int i = first->comp[k];
        if (cg->eoff[i] != cg->eoff[i + 1]) edst[m++] = i + 1;'
SAB_AFTER='        (void)i;   /* SABOTAGE S5174 */
    }
    for (int k = n - 1; k >= 0; k--) {
        const int i = first->comp[k];
        edst[m++] = i + 1;'
