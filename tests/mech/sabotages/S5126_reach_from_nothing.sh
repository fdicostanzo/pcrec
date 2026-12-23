#!/usr/bin/env bash
# S5126 (K219) -- every closure walk starts from nothing: same answers, quadratic on a chain; tests/resource Section 1f counts the steps.
SAB_ID='S5126-reach_from_nothing'
SAB_FILE='src/gen/emit_vm.c'
SAB_SUITES='resource'
SAB_DESC='every closure walk starts from nothing: same answers, quadratic on a chain; tests/resource Section 1f counts the steps'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5126.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^walkwork_case regions|10'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            if (v->in_rgn[r] && v->reach_end[r].n > n) {'
SAB_AFTER='            if (0 && v->reach_end[r].n > n) {   /* SABOTAGE S5126 */'
