#!/usr/bin/env bash
# S5083 (K217) -- the reach graph walks a fragment once per chain that reaches it.
SAB_ID='S5083-reach_edges_per_chain'
SAB_FILE='src/parse/rxt_source.c'
SAB_SUITES='resource'
SAB_DESC='the include edges are added again for every chain: same trust answers, x2 per level; tests/resource Section 1f counts the edges'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5083.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|files in 6 reads|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        f->walked = g;
'
SAB_AFTER='        /* SABOTAGE S5083 */
'
