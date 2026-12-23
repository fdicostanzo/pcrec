#!/usr/bin/env bash
# S5113 (K220) -- the trust walk looks at every line of every file at each file it reaches.
SAB_ID='S5113-every_edge_at_every_file'
SAB_FILE='src/parse/rxt_source.c'
SAB_SUITES='resource'
SAB_DESC='the trust walk looks at every line of every file at each file it reaches: same answers, quadratic; tests/resource Section 1f counts the steps'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5113.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^work_case reachwalk chain|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        next[t->state] = e->next;
        lines++;
'
SAB_AFTER='        next[t->state] = i + 1 < g->n ? i + 1 : SIZE_MAX;   /* SABOTAGE S5113 */
        lines++;
        if (strcmp(e->from_real, g->e[t->state / 2].from_real) != 0) continue;
'
