#!/usr/bin/env bash
# S4678 ([MEMFN] R-55 unit LC-1b, lane lc1b, 2026-12-20) -- pctx-pc-reask.
#
# WHAT IT BREAKS. kit_pc_close re-asks a decided site (and the ask no longer refuses a second ask): two `SEL table=pc` records per site.
#
# WHERE IT IS SEEN. G2's landmark-context family (memfn/tests/run_g2_pctx.sh, called by run_g2_pres.sh):
# the join's ask count: 2 `SEL table=pc` records on the answer art, want 1. The same edit is that runner's own plant `pctx-pc-reask` (`run_g2_pctx.sh --plant pctx-pc-reask`, RED on the Mac).
SAB_ID="S4678-pctx-pc-reask"
SAB_SUITES="g2pres"
SAB_DESC='kit_pc_close re-asks a decided site (and the ask no longer refuses a second ask): two `SEL table=pc` records per site'
SAB_DOC_FIGURE='HAND-MEASURED by lane lc1b 2026-12-20 through run_g2_pctx.sh --plant pctx-pc-reask (RED by its detector); mech: docs/dev/lanes/lc1b_report.md "Plants and mech". Exact re-run: bash tests/mech/run_sabotage_matrix.sh S4678.'
SAB_EXPECT=DETECTED
SAB_FILE="memfn/src/compose.c"
SAB_COUNT=1
SAB_BEFORE='!r->wplan && !r->pc.decided && kit_pc_asks('
SAB_AFTER='!r->wplan && kit_pc_asks(   /* SABOTAGE S4678 */'
SAB_FILE2="memfn/src/presence.c"
SAB_COUNT2=1
SAB_BEFORE2='    if (r->pc.decided)
        return kit_fail(art, "presence: the'
SAB_AFTER2='    if (0)   /* SABOTAGE S4678 */
        return kit_fail(art, "presence: the'
SAB_REACH='TMPDIR="$REACH_TMP" bash "$TREE/memfn/tests/run_g2_pctx.sh" --reach'
SAB_REACH_EXPECT="REACH-G2PC-MEMBER-PC1"
