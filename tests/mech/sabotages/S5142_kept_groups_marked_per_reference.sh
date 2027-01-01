#!/usr/bin/env bash
# S5142 (K216) -- the composer marks all groups of a name again at every reference to it.
SAB_ID='S5142-kept_groups_marked_per_reference'
SAB_FILE='src/parse/rxt_compose.c'
SAB_SUITES='resource'
SAB_GROUPS="resource:possess"
SAB_DESC='the composer marks all groups of a name again at every reference to it: same answers, quadratic; tests/resource group possess counts the steps'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5142.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^work_case kept shared|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                if (*m) continue;
'
SAB_AFTER='                /* SABOTAGE S5142 */
'
