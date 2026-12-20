#!/usr/bin/env bash
# S4683 ([MEMFN] R-55 unit LC-1b, lane lc1bfix, review r257 CHECKS-2, 2026-12-20) -- pctx-skip-inner.
#
# WHAT IT BREAKS. the context chain omits position -1 (tests d in 2..w).
#
# WHERE IT IS SEEN. G2's landmark-context family (memfn/tests/run_g2_pctx.sh, called by run_g2_pres.sh):
# THE EXACT CHECK in layout U, class `single` (the single-failure subject at d = 1). The same edit is that runner's own plant S4683, its declared twin (`run_g2_pctx.sh --plant S4683`, RED on the Mac).
SAB_ID="S4683-pctx-skip-inner"
SAB_SUITES="g2pres"
SAB_DESC='the context chain omits position -1 (tests d in 2..w)'
SAB_DOC_FIGURE='HAND-MEASURED by lane lc1bfix 2026-12-20 through run_g2_pctx.sh --plant S4683 (RED by its detector); mech: docs/dev/lanes/lc1bfix_report.md "Plants and mech". Exact re-run: bash tests/mech/run_sabotage_matrix.sh S4683.'
SAB_EXPECT=DETECTED
SAB_FILE="memfn/src/ofsskip.c"
SAB_COUNT=1
SAB_BEFORE='for (unsigned d = ctx->w; d >= 1; d--)'
SAB_AFTER='for (unsigned d = ctx->w; d >= 2; d--)   /* SABOTAGE S4683 */'
SAB_REACH='TMPDIR="$REACH_TMP" bash "$TREE/memfn/tests/run_g2_pctx.sh" --reach'
SAB_REACH_EXPECT="REACH-G2PC-MEMBER-PC1"
