#!/usr/bin/env bash
# S4907 (lane ledgerbuild, 2026-12-22, K196) -- the VM-node refusal is not labelled a size refusal.
#
# WHAT IT BREAKS. The unroll ladder does not answer it: a pattern that fits at a smaller factor is refused.
#
# WHERE IT IS SEEN. tests/codegen/run_size_term.sh section 3c, "node stop: the unroll ladder answers it".
SAB_ID="S4907-node-stop-not-a-size-refusal"
SAB_FILE="src/core/compile.c"
SAB_SUITES="sizeterm"
SAB_DESC='the VM-node refusal is not labelled a size refusal'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4907."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    size_refusal(cx, true, (unsigned long long)nodes, PCREC_MAX_VM_NODES);'
SAB_AFTER='    (void)nodes;   /* SABOTAGE S4907 */'
