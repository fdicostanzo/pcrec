#!/usr/bin/env bash
# S4963 (lane ledgerfix, 2026-12-22, K196) -- the nodes of a repeated body are counted for one copy only.
#
# WHAT IT BREAKS. The count never reaches the VM-node limit, so --size-cap=refuse ships K=1.
#
# WHERE IT IS SEEN. tests/codegen/run_size_term.sh section 3c, "refuse, nodes: six nested {41}".
SAB_ID="S4963-repeat-nodes-counted-once"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="sizeterm"
SAB_DESC='the nodes of a repeated body are counted for one copy only'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4963."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='&v->prog_nodes, &v->prog_isl, &v->prog_chain };'
SAB_AFTER='&v->prog_isl, &v->prog_chain };   /* SABOTAGE S4963 */'
