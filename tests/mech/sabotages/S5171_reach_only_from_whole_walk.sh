#!/usr/bin/env bash
# S5171 (K219, review r310) -- a walk goes on only from the whole of the last one, not from a part of it: same answers, quadratic where many groups call one head; tests/resource Section 1f counts the steps.
SAB_ID='S5171-reach_only_from_whole_walk'
SAB_FILE='src/gen/emit_vm.c'
SAB_SUITES='resource'
SAB_DESC='a walk goes on only from the whole of the last one, not from a part of it: same answers, quadratic where many groups call one head; tests/resource Section 1f counts the steps'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5171.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^walkwork_case regions|10'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            if (v->in_rgn[r] && v->reach_end[r].n > n) {'
SAB_AFTER='            if (v->in_rgn[r] && v->reach_end[r].n == v->reach_n) {   /* SABOTAGE S5171 */'
