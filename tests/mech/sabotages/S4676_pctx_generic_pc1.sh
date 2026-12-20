#!/usr/bin/env bash
# S4676 ([MEMFN] R-55 unit LC-1b, lane lc1b, 2026-12-20) -- pctx-generic-pc1.
#
# WHAT IT BREAKS. rule P3 dropped: PC1 is chosen whatever the render row, so the generic row's site is recorded PC1.
#
# WHERE IT IS SEEN. G2's landmark-context family (memfn/tests/run_g2_pctx.sh, called by run_g2_pres.sh):
# the on_miss_leaves 0 pass's join: `END table=pc chosen=PC1` where the expected choice is PC2 (why render). The same edit is that runner's own plant `pctx-generic-pc1` (`run_g2_pctx.sh --plant pctx-generic-pc1`, RED on the Mac).
SAB_ID="S4676-pctx-generic-pc1"
SAB_SUITES="g2pres"
SAB_DESC='rule P3 dropped: PC1 is chosen whatever the render row, so the generic row'\''s site is recorded PC1'
SAB_DOC_FIGURE='HAND-MEASURED by lane lc1b 2026-12-20 through run_g2_pctx.sh --plant pctx-generic-pc1 (RED by its detector); mech: docs/dev/lanes/lc1b_report.md "Plants and mech". Exact re-run: bash tests/mech/run_sabotage_matrix.sh S4676.'
SAB_EXPECT=DETECTED
SAB_FILE="memfn/src/presence.c"
SAB_COUNT=1
SAB_BEFORE='    return pc_render_keeps(x->render) && pc_body_scalar(x->body) && x->rungs == 0;'
SAB_AFTER='    return pc_body_scalar(x->body) && x->rungs == 0;   /* SABOTAGE S4676 */'
SAB_REACH='TMPDIR="$REACH_TMP" bash "$TREE/memfn/tests/run_g2_pctx.sh" --reach'
SAB_REACH_EXPECT="REACH-G2PC-MEMBER-PC1"
