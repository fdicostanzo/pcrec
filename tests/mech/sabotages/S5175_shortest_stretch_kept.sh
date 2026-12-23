#!/usr/bin/env bash
# S5175 (K219, review r310) -- of its callees' walks a target goes on from the shortest: same answers, quadratic on a chain with one shared helper; tests/resource Section 1f counts the steps.
SAB_ID='S5175-shortest_stretch_kept'
SAB_FILE='src/gen/emit_vm.c'
SAB_SUITES='resource'
SAB_DESC='of its callees'\'' walks a target goes on from the shortest: same answers, quadratic on a chain with one shared helper; tests/resource Section 1f counts the steps'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5175.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^walkwork_case regions|10'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            if (v->in_rgn[r] && v->reach_end[r].n > n) {'
SAB_AFTER='            if (v->in_rgn[r] && v->reach_end[r].n && (!n || v->reach_end[r].n < n)) {   /* SABOTAGE S5175 */'
