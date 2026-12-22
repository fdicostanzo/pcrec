#!/usr/bin/env bash
# S4957 (lane ledgerfix, 2026-12-22, K196) -- the frames of a nest of repeats are multiplied without a stop.
#
# WHAT IT BREAKS. The product wraps past 2^63, the artifact declares one resume frame and gives up on the shortest subjects.
#
# WHERE IT IS SEEN. tests/codegen/run_size_term.sh section 3c, "capacities: N nested {1,M}".
SAB_ID="S4957-frame-cost-not-clamped"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="sizeterm"
SAB_DESC='the frames of a nest of repeats are multiplied without a stop'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4957."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (c->frames > VM_COST_MOST) c->frames = VM_COST_MOST;'
SAB_AFTER='    /* SABOTAGE S4957 */'
