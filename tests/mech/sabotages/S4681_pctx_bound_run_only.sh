#!/usr/bin/env bash
# S4681 ([MEMFN] R-55 unit LC-1b, lane lc1bfix, review r257 CHECKS-2, 2026-12-20) -- pctx-bound-run-only.
#
# WHAT IT BREAKS. the chain's `c >= w` bound is dropped at the RUN landmark's call of kit_ctx_chain only (the member's keeps it).
#
# WHERE IT IS SEEN. G2's landmark-context family (memfn/tests/run_g2_pctx.sh, called by run_g2_pres.sh):
# THE EXACT CHECK in layout L on a run landmark hit at c < w: the read below 0 faults. The same edit is that runner's own plant S4681, its declared twin (`run_g2_pctx.sh --plant S4681`, RED on the Mac).
SAB_ID="S4681-pctx-bound-run-only"
SAB_SUITES="g2pres"
SAB_DESC='the chain'\''s `c >= w` bound is dropped at the RUN landmark'\''s call of kit_ctx_chain only (the member'\''s keeps it)'
SAB_DOC_FIGURE='HAND-MEASURED by lane lc1bfix 2026-12-20 through run_g2_pctx.sh --plant S4681 (RED by its detector); mech: docs/dev/lanes/lc1bfix_report.md "Plants and mech". Exact re-run: bash tests/mech/run_sabotage_matrix.sh S4681.'
SAB_EXPECT=DETECTED
SAB_FILE="memfn/src/ofsskip.c"
SAB_COUNT=1
SAB_BEFORE='    o->puts(o->u, bnd.p);'
SAB_AFTER='    o->puts(o->u, strcmp(cand, "cand") ? bnd.p : "1");   /* SABOTAGE S4681 */'
SAB_REACH='TMPDIR="$REACH_TMP" bash "$TREE/memfn/tests/run_g2_pctx.sh" --reach'
SAB_REACH_EXPECT="REACH-G2PC-RUN-PC1"
