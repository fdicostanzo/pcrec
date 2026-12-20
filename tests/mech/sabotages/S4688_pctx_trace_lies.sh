#!/usr/bin/env bash
# S4688 ([MEMFN] R-55 unit LC-1b, lane lc1bfix, review r257 CHECKS-2, 2026-12-20) -- pctx-trace-lies.
#
# WHAT IT BREAKS. the PC1 record keeps no context copy (ctx NULL): the text skips the chain while the record says PC1 checked.
#
# WHERE IT IS SEEN. G2's landmark-context family (memfn/tests/run_g2_pctx.sh, called by run_g2_pres.sh):
# THE EXACT CHECK (the untraced pass) and the trace pass's PCTX compare. The same edit is that runner's own plant S4688, its declared twin (`run_g2_pctx.sh --plant S4688`, RED on the Mac).
SAB_ID="S4688-pctx-trace-lies"
SAB_SUITES="g2pres"
SAB_DESC='the PC1 record keeps no context copy (ctx NULL): the text skips the chain while the record says PC1 checked'
SAB_DOC_FIGURE='HAND-MEASURED by lane lc1bfix 2026-12-20 through run_g2_pctx.sh --plant S4688 (RED by its detector); mech: docs/dev/lanes/lc1bfix_report.md "Plants and mech". Exact re-run: bash tests/mech/run_sabotage_matrix.sh S4688.'
SAB_EXPECT=DETECTED
SAB_FILE="memfn/src/presence.c"
SAB_COUNT=1
SAB_BEFORE='    r->pc.ctx = cp;'
SAB_AFTER='    r->pc.ctx = NULL; (void)cp;   /* SABOTAGE S4688 */'
SAB_REACH='TMPDIR="$REACH_TMP" bash "$TREE/memfn/tests/run_g2_pctx.sh" --reach'
SAB_REACH_EXPECT="REACH-G2PC-MEMBER-PC1"
