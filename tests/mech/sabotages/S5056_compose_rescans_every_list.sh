#!/usr/bin/env bash
# S5056 (K213) -- the composer reads every earlier list again after each definition.
SAB_ID='S5056-compose_rescans_every_list'
SAB_FILE='src/parse/rxt_compose.c'
SAB_SUITES='resource'
SAB_DESC='the composer reads every earlier list again after each definition: same artifact, quadratic; tests/resource Section 1f counts the references read'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5056.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|compose_case chain|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    for (size_t i = 0; i < co.nbound; i++)
        rc_bind_wanted(&co, co.bound[i].pend);
'
SAB_AFTER='    for (size_t i = 0; i < co.nbound; i++)   /* SABOTAGE S5056 */
        for (size_t j = 0; j <= i; j++)
            rc_bind_wanted(&co, co.bound[j].pend);
'
