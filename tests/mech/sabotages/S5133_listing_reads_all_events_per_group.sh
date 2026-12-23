#!/usr/bin/env bash
# S5133 (K219) -- the --emit-ir listing reads every event of the program for each capture group: same listing, quadratic; tests/resource Section 1f counts the events.
SAB_ID='S5133-listing_reads_all_events_per_group'
SAB_FILE='src/gen/emit_vm.c'
SAB_SUITES='resource'
SAB_DESC='the --emit-ir listing reads every event of the program for each capture group: same listing, quadratic; tests/resource Section 1f counts the events'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5133.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^walkwork_case listset|1'
SAB_FILE2='src/gen/emit_vm.c'
SAB_COUNT2=1
SAB_BEFORE2='    pcrec_walk_trace("listset", v->ngroups, nread);
'
SAB_AFTER2='    /* SABOTAGE S5133: recorded below */
'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        const bool w = written[k];
'
SAB_AFTER='        bool w = false;   /* SABOTAGE S5133 */
        for (int i = 0; i < v->nev; i++, nread++)
            w = w || (v->ev[i].k == VE_SET && v->ev[i].a / 2 == k);
        if (k == v->ngroups) pcrec_walk_trace("listset", v->ngroups, nread);
'
