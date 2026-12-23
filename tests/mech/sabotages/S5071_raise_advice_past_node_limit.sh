#!/usr/bin/env bash
# S5071 (lane stackfix, review r304 UNROLL-2) -- a refusal whose program is past the node limit too advises raising the byte limits, which does not help; run_size_term.sh 3d, 'past the node limit too'
SAB_ID='S5071-raise_advice_past_node_limit'
SAB_FILE='src/core/compile.c'
SAB_SUITES='sizeterm'
SAB_REACH_POP='tests/codegen/run_size_term.sh|^advice .advice, past the node limit too|1'
SAB_DESC='a refusal whose program is past the node limit too advises raising the byte limits, which does not help; run_size_term.sh 3d, '"'"'past the node limit too'"'"''
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5071.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (cx->job->fit.chosen == ENGM_VM && !cx->job->vm_nodes_fit) return;
'
SAB_AFTER='    /* SABOTAGE S5071 */
'
