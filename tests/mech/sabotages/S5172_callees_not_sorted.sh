#!/usr/bin/env bash
# S5172 (K219, review r310) -- a target's callees are taken in number order, not the largest last: same answers, quadratic on a chain with helpers written after it; tests/resource Section 1f counts the steps.
SAB_ID='S5172-callees_not_sorted'
SAB_FILE='src/opt/callgraph.c'
SAB_SUITES='resource'
SAB_DESC='a target'\''s callees are taken in number order, not the largest last: same answers, quadratic on a chain with helpers written after it; tests/resource Section 1f counts the steps'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5172.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^walkwork_case regions|10'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (nc > 1) qsort(row, (size_t)nc, sizeof *row, cg_callee_cmp);
'
SAB_AFTER='        (void)cg_callee_cmp;   /* SABOTAGE S5172 */
'
