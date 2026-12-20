#!/usr/bin/env bash
# S4695 ([MEMFN] R-55 unit LC-1b, lane lc1bfix, review r257 CHECKS-2, 2026-12-20) -- pctx-cmt-closed.
#
# WHAT IT BREAKS. the generator's comments-open sink answers every comment gate closed (G2's own instrument, not the kit).
#
# WHERE IT IS SEEN. G2's landmark-context family (memfn/tests/run_g2_pctx.sh, called by run_g2_pres.sh):
# the compared-comment reach floors (j.cmt_*): the comment checks cannot go green on no witness. The same edit is that runner's own plant S4695, its declared twin (`run_g2_pctx.sh --plant S4695`, RED on the Mac).
SAB_ID="S4695-pctx-cmt-closed"
SAB_SUITES="g2pres"
SAB_DESC='the generator'\''s comments-open sink answers every comment gate closed (G2'\''s own instrument, not the kit)'
SAB_DOC_FIGURE='HAND-MEASURED by lane lc1bfix 2026-12-20 through run_g2_pctx.sh --plant S4695 (RED by its detector); mech: docs/dev/lanes/lc1bfix_report.md "Plants and mech". Exact re-run: bash tests/mech/run_sabotage_matrix.sh S4695.'
SAB_EXPECT=DETECTED
SAB_FILE="memfn/tests/g2/g2_pctx_gen.c"
SAB_COUNT=1
SAB_BEFORE='static int ck_cmt_open(void *u, int tier) { (void)tier; cbuf *c = u; c->in = 1; ck_put(c, "/*"); return 1; }'
SAB_AFTER='static int ck_cmt_open(void *u, int tier) { (void)tier; (void)u; return 0; }   /* SABOTAGE S4695 */'
SAB_REACH='TMPDIR="$REACH_TMP" bash "$TREE/memfn/tests/run_g2_pctx.sh" --reach'
SAB_REACH_EXPECT="REACH-G2PC-COMMENT-PC1"
