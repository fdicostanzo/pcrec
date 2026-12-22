#!/usr/bin/env bash
# S4960 (lane ledgerfix, 2026-12-22, K196) -- under --size-cap=refuse the unroll ladder answers a default attempt past the VM-node limit.
#
# WHAT IT BREAKS. The switch ships K=1 for a pattern it promises to refuse.
#
# WHERE IT IS SEEN. tests/codegen/run_size_term.sh section 3c, "refuse, nodes: six nested {41}".
SAB_ID="S4960-refuse-switch-ladders-past-nodes"
SAB_FILE="src/core/compile.c"
SAB_SUITES="sizeterm"
SAB_DESC='under --size-cap=refuse the unroll ladder answers a default attempt past the VM-node limit'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4960."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                (st_rescue_ok || !cx.size_stopped_nodes) &&'
SAB_AFTER='                /* SABOTAGE S4960 */'
