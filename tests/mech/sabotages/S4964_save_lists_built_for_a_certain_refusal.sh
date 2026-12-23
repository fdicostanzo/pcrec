#!/usr/bin/env bash
# S4964 (lane ledgerfix, 2026-12-22, K196) -- the save lists are built though the slot counts already prove the VM-node limit is passed.
#
# WHAT IT BREAKS. A ring of calls writes over a gigabyte of lists for a refusal that was certain.
#
# WHERE IT IS SEEN. tests/thread/run_compile_stack.sh, the MEMORY arm, "a ring of twelve calls, each over seven nested {41}".
SAB_ID="S4964-save-lists-built-for-a-certain-refusal"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="compilestack"
SAB_DESC='the save lists are built though the slot counts already prove the VM-node limit is passed'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4964."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                                         node_floor > PCREC_MAX_VM_NODES || v->repl_over);'
SAB_AFTER='                                         false);   /* SABOTAGE S4964 */'
