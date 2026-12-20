#!/usr/bin/env bash
# S4689 ([MEMFN] R-55 unit LC-1b, lane lc1bfix, review r257 CHECKS-2, 2026-12-20) -- pctx-never-pc1.
#
# WHAT IT BREAKS. the `pc` table's PC1 predicate never holds: every landmark is PC2.
#
# WHERE IT IS SEEN. G2's landmark-context family (memfn/tests/run_g2_pctx.sh, called by run_g2_pres.sh):
# THE EXACT CHECK on a widened landmark whose first occurrence fails its context. The same edit is that runner's own plant S4689, its declared twin (`run_g2_pctx.sh --plant S4689`, RED on the Mac).
SAB_ID="S4689-pctx-never-pc1"
SAB_SUITES="g2pres"
SAB_DESC='the `pc` table'\''s PC1 predicate never holds: every landmark is PC2'
SAB_DOC_FIGURE='HAND-MEASURED by lane lc1bfix 2026-12-20 through run_g2_pctx.sh --plant S4689 (RED by its detector); mech: docs/dev/lanes/lc1bfix_report.md "Plants and mech". Exact re-run: bash tests/mech/run_sabotage_matrix.sh S4689.'
SAB_EXPECT=DETECTED
SAB_FILE="memfn/src/presence.c"
SAB_COUNT=1
SAB_BEFORE='    return pc1_why(v) == KIT_PCW_NONE;'
SAB_AFTER='    (void)v; return 0;   /* SABOTAGE S4689 */'
SAB_REACH='TMPDIR="$REACH_TMP" bash "$TREE/memfn/tests/run_g2_pctx.sh" --reach'
SAB_REACH_EXPECT="REACH-G2PC-MEMBER-PC1"
