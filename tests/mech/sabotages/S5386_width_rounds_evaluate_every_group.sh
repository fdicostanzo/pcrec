# S5386 (K164) -- a round of the width loop evaluates every group of the cycle.
SAB_ID='S5386-width_rounds_evaluate_every_group'
SAB_FILE='src/opt/callgraph.c'
SAB_SUITES='resource'
SAB_DESC='cg_iterate queues the whole component when any value falls, not the groups that read it: same widths, quadratic; tests/resource Section 1f counts the evaluations'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5386.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^walkwork_case cgwidth|2'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            for (int k = l->roff[r]; k < l->roff[r + 1]; k++) {
                const int p = l->rsrc[k];'
SAB_AFTER='            for (int k = 0; k < size; k++) {   /* SABOTAGE S5386 */
                const int p = row[k];'
