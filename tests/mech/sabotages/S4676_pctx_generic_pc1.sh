#!/usr/bin/env bash
# S4676 ([MEMFN] R-55 unit LC-1b, lane lc1b, 2026-12-20) -- pctx-generic-pc1.
#
# WHAT IT BREAKS. rule P3 dropped: PC1 is chosen whatever the render row, so the generic row's site is recorded PC1.
#
# WHERE IT IS SEEN. G2's landmark-context family (memfn/tests/run_g2_pctx.sh, called by run_g2_pres.sh):
# the on_miss_leaves 0 pass's join: `END table=pc chosen=PC1` where the expected choice is PC2 (why render). The same edit is that runner's own plant S4676, its declared twin (`run_g2_pctx.sh --plant S4676`, RED on the Mac).
# RE-ANCHORED by lane lc1bfix (review r257 house-1/2/3): P3 is pc1_why's render test, by arm pointer.
SAB_ID="S4676-pctx-generic-pc1"
SAB_SUITES="g2pres"
SAB_DESC='rule P3 dropped: PC1 is chosen whatever the render row, so the generic row'\''s site is recorded PC1'
SAB_DOC_FIGURE='HAND-MEASURED by lane lc1b 2026-12-20 through run_g2_pctx.sh --plant S4676 (RED by its detector); mech: docs/dev/lanes/lc1b_report.md "Plants and mech". Exact re-run: bash tests/mech/run_sabotage_matrix.sh S4676.'
SAB_EXPECT=DETECTED
SAB_FILE="memfn/src/presence.c"
SAB_COUNT=1
SAB_BEFORE='    if (x->render != &precheck_assign_byte_arm && x->render != &precheck_assign_arm)'
SAB_AFTER='    if (0)   /* SABOTAGE S4676 */'
SAB_REACH='TMPDIR="$REACH_TMP" bash "$TREE/memfn/tests/run_g2_pctx.sh" --reach'
# the row's OWN witness, the oml0 and pab passes' render-row PC2 sites (j.c_render; review r257 CHECKS-1)
SAB_REACH_EXPECT="REACH-G2PC-RENDER-PC2"
