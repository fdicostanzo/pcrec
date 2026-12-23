#!/usr/bin/env bash
# S5080 (K213) -- pass 2 finds each reference by walking the list from its head.
SAB_ID='S5080-compose_pass2_walks_by_index'
SAB_FILE='src/parse/rxt_compose.c'
SAB_SUITES='resource'
SAB_DESC='the delivering-site pass walks the pending list by index: same artifact, quadratic; tests/resource Section 1f counts the references read'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5080.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|compose_case wide|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            PendingRef *pr = v[back];
            co.steps++;
'
SAB_AFTER='            PendingRef *pr = list;   /* SABOTAGE S5080 */
            for (size_t j = 0; j < back; j++) { pr = pr->next; co.steps++; }
'
