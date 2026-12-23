#!/usr/bin/env bash
# S4913 (lane ledgerbuild, 2026-12-22, K196) -- slot counts that prove the VM-node limit is passed do not stop the attempt.
#
# WHAT IT BREAKS. The attempt builds its program up to the limit first, for a refusal that was certain.
#
# WHERE IT IS SEEN. tests/thread/run_compile_stack.sh, the MEMORY arm, "twelve nested {41} at --unroll=8".
SAB_ID="S4913-node-floor-not-asked"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="compilestack"
SAB_DESC='slot counts that prove the VM-node limit is passed do not stop the attempt'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4913."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (node_floor > PCREC_MAX_VM_NODES) pcrec_size_stop_nodes(cx, node_floor);'
SAB_AFTER='    /* SABOTAGE S4913 */'
