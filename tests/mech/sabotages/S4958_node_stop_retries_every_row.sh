#!/usr/bin/env bash
# S4958 (lane ledgerfix, 2026-12-22, K196) -- after a stop at the VM-node limit a row that cannot change the node count is retried whenever the program has a counter loop.
#
# WHAT IT BREAKS. A compile that is refused anyway runs one more whole ladder, up to 43 s for 10.
#
# WHERE IT IS SEEN. tests/codegen/run_fallback_table.sh, `seq-nodes`.
SAB_ID="S4958-node-stop-retries-every-row"
SAB_FILE="src/core/compile.c"
SAB_SUITES="fallbacktable"
SAB_DESC='after a stop at the VM-node limit a row that cannot change the node count is retried whenever the program has a counter loop'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4958."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return !cx->size_stopped_nodes || cx->size_rung_past_nodes;'
SAB_AFTER='    return !cx->size_stopped_nodes || (cx->job && (cx->job->vm_rungs & 0x10u) != 0);   /* SABOTAGE S4958 */'
