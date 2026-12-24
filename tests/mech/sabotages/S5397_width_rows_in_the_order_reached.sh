# S5397 (K164, r351 F1) -- the width loop leaves the component's order.
SAB_ID='S5397-width_rows_in_the_order_reached'
SAB_FILE='src/opt/callgraph.c'
SAB_SUITES='resource'
SAB_DESC='cg_iterate puts every row a change reaches off to the next round, one still ahead too: same widths, but a ladder of groups is evaluated about once a rung; tests/resource Section 1f counts the evaluations'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5397.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^walkwork_case cgwidth|2'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                if (l->place[p] > at) cg_put(now, &nnow, l->place[p]);
                else cg_put(next, &nnext, l->place[p]);'
SAB_AFTER='                cg_put(next, &nnext, l->place[p]);   /* SABOTAGE S5397 */'
