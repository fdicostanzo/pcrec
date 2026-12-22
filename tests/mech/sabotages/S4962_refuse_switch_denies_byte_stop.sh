#!/usr/bin/env bash
# S4962 (lane ledgerfix, 2026-12-22, K196) -- under --size-cap=refuse a default attempt stopped on bytes is refused as well.
#
# WHAT IT BREAKS. The size term chooses K under the switch when the default attempt completes, so its choice must not depend on where the attempt stopped.
#
# WHERE IT IS SEEN. tests/codegen/run_size_term.sh section 3c, "refuse, bytes".
SAB_ID="S4962-refuse-switch-denies-byte-stop"
SAB_FILE="src/core/compile.c"
SAB_SUITES="sizeterm"
SAB_DESC='under --size-cap=refuse a default attempt stopped on bytes is refused as well'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4962."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                (st_rescue_ok || !cx.size_stopped_nodes) &&'
SAB_AFTER='                st_rescue_ok &&   /* SABOTAGE S4962 */'
