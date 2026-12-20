#!/usr/bin/env bash
# S4693 ([MEMFN] R-55 unit LC-1b, lane lc1bfix, review r257 CHECKS-2, 2026-12-20) -- pctx-comment-pc2.
#
# WHAT IT BREAKS. run_comment prints its PC1 form under PC2.
#
# WHERE IT IS SEEN. G2's landmark-context family (memfn/tests/run_g2_pctx.sh, called by run_g2_pres.sh):
# THE PC2 IDENTITY GATE's comments-open compare (THE COMMENTS-OPEN RENDER). The same edit is that runner's own plant S4693, its declared twin (`run_g2_pctx.sh --plant S4693`, RED on the Mac).
SAB_ID="S4693-pctx-comment-pc2"
SAB_SUITES="g2pres"
SAB_DESC='run_comment prints its PC1 form under PC2'
SAB_DOC_FIGURE='HAND-MEASURED by lane lc1bfix 2026-12-20 through run_g2_pctx.sh --plant S4693 (RED by its detector); mech: docs/dev/lanes/lc1bfix_report.md "Plants and mech". Exact re-run: bash tests/mech/run_sabotage_matrix.sh S4693.'
SAB_EXPECT=DETECTED
SAB_FILE="memfn/src/precheck.c"
SAB_COUNT=1
SAB_BEFORE='    if (pc && pc->row == KIT_PC1 && pc->ctx) {
        unsigned w = pc->ctx->w;'
SAB_AFTER='    if (pc && pc->decided) {   /* SABOTAGE S4693 */
        unsigned w = pc->ctx ? pc->ctx->w : 1;'
SAB_REACH='TMPDIR="$REACH_TMP" bash "$TREE/memfn/tests/run_g2_pctx.sh" --reach'
SAB_REACH_EXPECT="REACH-G2PC-DENY"
