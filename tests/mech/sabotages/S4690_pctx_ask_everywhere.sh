#!/usr/bin/env bash
# S4690 ([MEMFN] R-55 unit LC-1b, lane lc1bfix, review r257 CHECKS-2, 2026-12-20) -- pctx-ask-everywhere.
#
# WHAT IT BREAKS. the define's close asks `pc` at every landmark still undecided (not THE ASK POPULATION), and the ask no longer refuses w < 1.
#
# WHERE IT IS SEEN. G2's landmark-context family (memfn/tests/run_g2_pctx.sh, called by run_g2_pres.sh):
# the trace pass's ask count: one `SEL table=pc` record at a site outside THE ASK POPULATION (a w = 0 landmark), where none is wanted. The same edit is that runner's own plant S4690, its declared twin (`run_g2_pctx.sh --plant S4690`, RED on the Mac).
SAB_ID="S4690-pctx-ask-everywhere"
SAB_SUITES="g2pres"
SAB_DESC='the define'\''s close asks `pc` at every landmark still undecided (not THE ASK POPULATION), and the ask no longer refuses w < 1'
SAB_DOC_FIGURE='HAND-MEASURED by lane lc1bfix 2026-12-20 through run_g2_pctx.sh --plant S4690 (RED by its detector); mech: docs/dev/lanes/lc1bfix_report.md "Plants and mech". Exact re-run: bash tests/mech/run_sabotage_matrix.sh S4690.'
SAB_EXPECT=DETECTED
SAB_FILE="memfn/src/compose.c"
SAB_COUNT=1
SAB_BEFORE='!r->wplan && !r->pc.decided && kit_pc_asks(&r->site, &r->cls) &&'
SAB_AFTER='!r->wplan && !r->pc.decided && kit_pres_landmark(&r->site, &r->cls) >= 0 &&   /* SABOTAGE S4690 */'
SAB_FILE2="memfn/src/presence.c"
SAB_COUNT2=1
SAB_BEFORE2='    if (c.w < 1 || c.w > MF_MAX_BACK)
        return kit_fail(art, "presence: the `pc` table asked with no stated context");'
SAB_AFTER2='    if (c.w > MF_MAX_BACK)   /* SABOTAGE S4690 */
        return kit_fail(art, "presence: the `pc` table asked with no stated context");'
SAB_REACH='TMPDIR="$REACH_TMP" bash "$TREE/memfn/tests/run_g2_pctx.sh" --reach'
SAB_REACH_EXPECT="REACH-G2PC-NOASK-SITES"
