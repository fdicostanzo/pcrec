#!/usr/bin/env bash
# S5014 (lane unrollfit, 2026-12-22, K207) -- the replication-product refusal is not a size refusal.
#
# WHAT IT BREAKS. Seven nested {7} end the compile at the count pass, and the unroll ladder is not asked.
#
# WHERE IT IS SEEN. tests/codegen/run_size_term.sh 3d, "small counts, replication product".
SAB_ID="S5014-replication-product-not-a-size-refusal"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="sizeterm"
SAB_DESC='the replication-product refusal is not a size refusal'
SAB_DOC_FIGURE="FIG14 Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5014."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (v->repl_over) pcrec_size_stop_count(cx, SIZE_REF_PRODUCT, v->repl_over, 0);'
SAB_AFTER='    if (v->repl_over)   /* SABOTAGE S5014 */
        pcrec_ctx_fail(cx, 0, "pattern too large: nested bounded repeats would replicate a body %lld times in total", v->repl_over);'
