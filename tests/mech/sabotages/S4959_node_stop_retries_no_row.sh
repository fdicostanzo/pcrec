#!/usr/bin/env bash
# S4959 (lane ledgerfix, 2026-12-22, K196) -- after a stop at the VM-node limit no such row is retried, though a smaller unroll factor got past the limit.
#
# WHAT IT BREAKS. A pattern that fits at K=1 without the handoff is refused.
#
# WHERE IT IS SEEN. tests/codegen/run_size_term.sh section 3c, "node stop, handoff row".
SAB_ID="S4959-node-stop-retries-no-row"
SAB_FILE="src/core/compile.c"
SAB_SUITES="sizeterm"
SAB_DESC='after a stop at the VM-node limit no such row is retried, though a smaller unroll factor got past the limit'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4959."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return !cx->size_stopped_nodes || cx->size_rung_past_nodes;'
SAB_AFTER='    return !cx->size_stopped_nodes;   /* SABOTAGE S4959 */'
