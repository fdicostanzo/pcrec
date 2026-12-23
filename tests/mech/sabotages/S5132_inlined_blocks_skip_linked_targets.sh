#!/usr/bin/env bash
# S5132 (K219) -- the inlined calls' save blocks are sized without walking the linked targets between them: same answers, quadratic where the two kinds take turns; tests/resource Section 1f counts the steps.
SAB_ID='S5132-inlined_blocks_skip_linked_targets'
SAB_FILE='src/gen/emit_vm.c'
SAB_SUITES='resource'
SAB_DESC='the inlined calls'\'' save blocks are sized without walking the linked targets between them: same answers, quadratic where the two kinds take turns; tests/resource Section 1f counts the steps'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5132.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^walkwork_case regions|10'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        vm_reach(v, i);
        if (!v->rgn_emit[i]) v->spl_nw[i] = v->reach_cap;'
SAB_AFTER='        if (v->rgn_emit[i]) continue;   /* SABOTAGE S5132 */
        vm_reach(v, i);
        v->spl_nw[i] = v->reach_cap;'
