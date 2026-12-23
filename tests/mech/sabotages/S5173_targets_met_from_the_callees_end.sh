#!/usr/bin/env bash
# S5173 (K219, review r310) -- the call graph's order starts from the callees' end, so no target is met through its callers and the sorted rows decide nothing: same answers, quadratic where a chain's helpers call helpers; tests/resource Section 1f counts the steps.
SAB_ID='S5173-targets_met_from_the_callees_end'
SAB_FILE='src/opt/callgraph.c'
SAB_SUITES='resource'
SAB_DESC='the call graph'\''s order starts from the callees'\'' end, so no target is met through its callers and the sorted rows decide nothing: same answers, quadratic where a chain'\''s helpers call helpers; tests/resource Section 1f counts the steps'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5173.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^walkwork_case regions|10'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    for (int k = n - 1; k >= 0; k--) {
        const int i = first->comp[k];'
SAB_AFTER='    for (int k = 0; k < n; k++) {   /* SABOTAGE S5173 */
        const int i = first->comp[k];'
