#!/usr/bin/env bash
# S4674 ([MEMFN] R-55 unit LC-1b, lane lc1b, 2026-12-20) -- pctx-wrong-entry.
#
# WHAT IT BREAKS. kit_pres_landmark names entry 0 always: the context checked is another entry's, not the landmark's.
#
# WHERE IT IS SEEN. G2's landmark-context family (memfn/tests/run_g2_pctx.sh, called by run_g2_pres.sh):
# the EXACT check on a site whose landmark is not entry 0 differs from the oracle. The same edit is that runner's own plant `pctx-wrong-entry` (`run_g2_pctx.sh --plant pctx-wrong-entry`, RED on the Mac).
SAB_ID="S4674-pctx-wrong-entry"
SAB_SUITES="g2pres"
SAB_DESC='kit_pres_landmark names entry 0 always: the context checked is another entry'\''s, not the landmark'\''s'
SAB_DOC_FIGURE='HAND-MEASURED by lane lc1b 2026-12-20 through run_g2_pctx.sh --plant pctx-wrong-entry (RED by its detector); mech: docs/dev/lanes/lc1b_report.md "Plants and mech". Exact re-run: bash tests/mech/run_sabotage_matrix.sh S4674.'
SAB_EXPECT=DETECTED
SAB_FILE="memfn/src/presence.c"
SAB_COUNT=1
SAB_BEFORE='    if (s->preds[s->ret_pred].fn_ref) return kit_pres_run(s);
    return s->ret_pred == 0 ? kit_pres_head(s, cls) : -1;'
SAB_AFTER='    (void)cls; if (s->preds[s->ret_pred].fn_ref) return 0;   /* SABOTAGE S4674 */
    return s->ret_pred == 0 ? 0 : -1;'
SAB_REACH='TMPDIR="$REACH_TMP" bash "$TREE/memfn/tests/run_g2_pctx.sh" --reach'
SAB_REACH_EXPECT="REACH-G2PC-MEMBER-PC1"
