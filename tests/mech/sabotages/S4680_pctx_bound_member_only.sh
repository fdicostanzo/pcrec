#!/usr/bin/env bash
# S4680 ([MEMFN] R-55 unit LC-1b, lane lc1bfix, review r257 CHECKS-2, 2026-12-20) -- pctx-bound-member-only.
#
# WHAT IT BREAKS. the chain's `c >= w` bound is dropped at the MEMBER landmark's call of kit_ctx_chain only (the run's keeps it).
#
# WHERE IT IS SEEN. G2's landmark-context family (memfn/tests/run_g2_pctx.sh, called by run_g2_pres.sh):
# THE EXACT CHECK in layout L (guard page below the subject) on a member landmark hit at c < w: the read below 0 faults. The same edit is that runner's own plant S4680, its declared twin (`run_g2_pctx.sh --plant S4680`, RED on the Mac).
SAB_ID="S4680-pctx-bound-member-only"
SAB_SUITES="g2pres"
SAB_DESC='the chain'\''s `c >= w` bound is dropped at the MEMBER landmark'\''s call of kit_ctx_chain only (the run'\''s keeps it)'
SAB_DOC_FIGURE='HAND-MEASURED by lane lc1bfix 2026-12-20 through run_g2_pctx.sh --plant S4680 (RED by its detector); mech: docs/dev/lanes/lc1bfix_report.md "Plants and mech". Exact re-run: bash tests/mech/run_sabotage_matrix.sh S4680.'
SAB_EXPECT=DETECTED
SAB_FILE="memfn/src/ofsskip.c"
SAB_COUNT=1
SAB_BEFORE='    o->puts(o->u, bnd.p);'
SAB_AFTER='    o->puts(o->u, strcmp(cand, "cand") ? "1" : bnd.p);   /* SABOTAGE S4680 */'
SAB_REACH='TMPDIR="$REACH_TMP" bash "$TREE/memfn/tests/run_g2_pctx.sh" --reach'
SAB_REACH_EXPECT="REACH-G2PC-MEMBER-PC1"
