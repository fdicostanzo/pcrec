#!/usr/bin/env bash
# S5121 (K216) -- the lookbehind width table gets an edge to every group of a name at every reference to it.
SAB_ID='S5121-members_edged_per_reference'
SAB_FILE='src/opt/callgraph.c'
SAB_SUITES='resource'
SAB_DESC='the lookbehind width table gets an edge to every group of a name at every reference to it: same answers, quadratic; tests/resource Section 1f counts the steps'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5121.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^work_case lbedges|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                    cg_w_push(w, -1 - cg_w_list(w, a->u.bref.refs, a->u.bref.nrefs));
'
SAB_AFTER='                    /* SABOTAGE S5121 */
                    for (int i = 0; i < a->u.bref.nrefs; i++) cg_w_push(w, a->u.bref.refs[i]);
'
