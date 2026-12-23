#!/usr/bin/env bash
# S5117 (K216) -- each reference to a name gets its own copy of the list of its groups, so no reader can tell that it has read it.
SAB_ID='S5117-member_list_per_reference'
SAB_FILE='src/parse/mod_backrefs.c'
SAB_SUITES='resource'
SAB_DESC='each reference to a name gets its own copy of the list of its groups, so no reader can tell that it has read it: same answers, quadratic; tests/resource Section 1f counts the steps'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5117.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^walkwork_case refread|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                pr->node->u.bref.refs  = run->v;
'
SAB_AFTER='                int *own = pcrec_arena_alloc(&cx->arena, (size_t)run->n * sizeof *own);   /* SABOTAGE S5117 */
                memcpy(own, run->v, (size_t)run->n * sizeof *own);
                pr->node->u.bref.refs  = own;
'
