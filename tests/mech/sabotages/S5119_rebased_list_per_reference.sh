#!/usr/bin/env bash
# S5119 (K216) -- re-basing a definition gives each reference to a name its own list.
SAB_ID='S5119-rebased_list_per_reference'
SAB_FILE='src/parse/rxt_compose.c'
SAB_SUITES='resource'
SAB_DESC='re-basing a definition gives each reference to a name its own list: same answers, quadratic; tests/resource Section 1f counts the steps'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5119.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^work_case possess shared|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (*made) { pr->node->u.bref.refs = *made; continue; }
'
SAB_AFTER='        /* SABOTAGE S5119 */
'
