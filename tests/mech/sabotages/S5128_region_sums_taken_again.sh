#!/usr/bin/env bash
# S5128 (K219) -- a region's per-copy slots are summed over its whole walk again: same answers, quadratic on a chain; tests/resource group possess counts the steps.
# The restored loop counts its own steps, as the walk does: the counter sees no loop that does not.
SAB_ID='S5128-region_sums_taken_again'
SAB_FILE='src/gen/emit_vm.c'
SAB_SUITES='resource'
SAB_GROUPS="resource:possess"
SAB_DESC='a region'\''s per-copy slots are summed over its whole walk again: same answers, quadratic on a chain; tests/resource group possess counts the steps'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5128.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^walkwork_case regions|10'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            const int n = v->reach_cap + v->reach_own;
'
SAB_AFTER='            int n = v->reach_cap;   /* SABOTAGE S5128 */
            for (int h = 0; h < v->reach_n; h++, v->reach_steps++) n += v->rgn_own[v->reach_q[h]];
'
