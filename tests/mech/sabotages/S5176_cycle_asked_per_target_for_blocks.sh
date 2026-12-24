#!/usr/bin/env bash
# S5176 (K219, review r310) -- the inlined calls' save blocks ask a cycle once for each of its targets, each reading all the cycle's calls: same answers, quadratic on one large cycle; tests/resource Section 1f counts the steps.
SAB_ID='S5176-cycle_asked_per_target_for_blocks'
SAB_FILE='src/gen/emit_vm.c'
SAB_SUITES='resource'
SAB_DESC='the inlined calls'\'' save blocks ask a cycle once for each of its targets, each reading all the cycle'\''s calls: same answers, quadratic on one large cycle; tests/resource Section 1f counts the steps'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5176.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^walkwork_case regions|10'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (k && pcrec_callgraph_same_cycle(v->cg, pcrec_callgraph_order(v->cg, k - 1), i))
            continue;
'
SAB_AFTER='        /* SABOTAGE S5176 */
'
