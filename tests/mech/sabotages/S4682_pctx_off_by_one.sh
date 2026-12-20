#!/usr/bin/env bash
# S4682 ([MEMFN] R-55 unit LC-1b, lane lc1bfix, review r257 CHECKS-2, 2026-12-20) -- pctx-off-by-one.
#
# WHAT IT BREAKS. the context chain reads s[c - d + 1] instead of s[c - d].
#
# WHERE IT IS SEEN. G2's landmark-context family (memfn/tests/run_g2_pctx.sh, called by run_g2_pres.sh):
# THE EXACT CHECK in layout U on an exact context of distinct bytes. The same edit is that runner's own plant S4682, its declared twin (`run_g2_pctx.sh --plant S4682`, RED on the Mac).
SAB_ID="S4682-pctx-off-by-one"
SAB_SUITES="g2pres"
SAB_DESC='the context chain reads s[c - d + 1] instead of s[c - d]'
SAB_DOC_FIGURE='HAND-MEASURED by lane lc1bfix 2026-12-20 through run_g2_pctx.sh --plant S4682 (RED by its detector); mech: docs/dev/lanes/lc1bfix_report.md "Plants and mech". Exact re-run: bash tests/mech/run_sabotage_matrix.sh S4682.'
SAB_EXPECT=DETECTED
SAB_FILE="memfn/src/ofsskip.c"
SAB_COUNT=1
SAB_BEFORE='set_at(art, o, subj, cand, -(int32_t)d, ctx->set'
SAB_AFTER='set_at(art, o, subj, cand, -(int32_t)d + 1, ctx->set   /* SABOTAGE S4682 */'
SAB_REACH='TMPDIR="$REACH_TMP" bash "$TREE/memfn/tests/run_g2_pctx.sh" --reach'
SAB_REACH_EXPECT="REACH-G2PC-MEMBER-PC1"
