#!/usr/bin/env bash
# S5129 (K219) -- the save lists walk no inlined target, so a linked one that calls it starts from nothing: same answers, quadratic where the two kinds take turns; tests/resource Section 1f counts the steps.
SAB_ID='S5129-saves_skip_inlined_targets'
SAB_FILE='src/gen/emit_vm.c'
SAB_SUITES='resource'
SAB_DESC='the save lists walk no inlined target, so a linked one that calls it starts from nothing: same answers, quadratic where the two kinds take turns; tests/resource Section 1f counts the steps'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5129.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^walkwork_case regions|10'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            vm_reach(v, i);     /* a spliced target'\''s too: its callers go on from it */
            if (!v->rgn_emit[i]) continue;
'
SAB_AFTER='            if (!v->rgn_emit[i]) continue;   /* SABOTAGE S5129 */
            vm_reach(v, i);
'
