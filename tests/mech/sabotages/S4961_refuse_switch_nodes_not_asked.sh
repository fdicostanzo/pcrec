#!/usr/bin/env bash
# S4961 (lane ledgerfix, 2026-12-22, K196) -- under --size-cap=refuse the count pass does not ask whether the program is past the VM-node limit.
#
# WHAT IT BREAKS. A byte limit stops the attempt first, so the ladder answers and the switch ships K=1.
#
# WHERE IT IS SEEN. tests/codegen/run_size_term.sh section 3c, "refuse, nodes: six nested {41}".
SAB_ID="S4961-refuse-switch-nodes-not-asked"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="sizeterm"
SAB_DESC='under --size-cap=refuse the count pass does not ask whether the program is past the VM-node limit'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4961."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (cx->size_ask_nodes && nctr_total > 0 && vm_prog_floor(v) > PCREC_MAX_VM_NODES)'
SAB_AFTER='    if (false && vm_prog_floor(v) > PCREC_MAX_VM_NODES)   /* SABOTAGE S4961 */'
