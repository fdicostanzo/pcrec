#!/usr/bin/env bash
# S5136 (K216) -- a reference that meets its own group in progress forgets the members it has added up.
SAB_ID='S5136-widened_reference_keeps_no_sum'
SAB_FILE='src/opt/possessify.c'
SAB_SUITES='resource'
SAB_GROUPS="resource:possess"
SAB_DESC='a reference that meets its own group in progress forgets the members it has added up: same answers, quadratic; tests/resource group possess counts the steps'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5136.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^walkwork_case possess .N groups of one name|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='     * keep their memo and their sum. */
    list_keep(q, f);
'
SAB_AFTER='     * keep their memo and their sum. */
    /* SABOTAGE S5136 */
'
