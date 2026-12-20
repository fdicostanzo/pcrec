#!/usr/bin/env bash
# S4673 ([MEMFN] R-55 unit LC-1b, lane lc1b, 2026-12-20) -- pctx-floor-lo.
#
# WHAT IT BREAKS. the member landmark's loop refuses context reads below `lo` (a `c - w >= lo` bound): the reads below lo are legal and a hit there is lost.
#
# WHERE IT IS SEEN. G2's landmark-context family (memfn/tests/run_g2_pctx.sh, called by run_g2_pres.sh):
# the EXACT check's below-lo class (a hit whose context lies below lo) differs from the oracle. The same edit is that runner's own plant `pctx-floor-lo` (`run_g2_pctx.sh --plant pctx-floor-lo`, RED on the Mac).
SAB_ID="S4673-pctx-floor-lo"
SAB_SUITES="g2pres"
SAB_DESC='the member landmark'\''s loop refuses context reads below `lo` (a `c - w >= lo` bound): the reads below lo are legal and a hit there is lost'
SAB_DOC_FIGURE='HAND-MEASURED by lane lc1b 2026-12-20 through run_g2_pctx.sh --plant pctx-floor-lo (RED by its detector); mech: docs/dev/lanes/lc1b_report.md "Plants and mech". Exact re-run: bash tests/mech/run_sabotage_matrix.sh S4673.'
SAB_EXPECT=DETECTED
SAB_FILE="memfn/src/precheck.c"
SAB_COUNT=1
SAB_BEFORE='        if (kit_ctx_chain(art, o, subj.p, cand.p, pc->ctx)) return -1;'
SAB_AFTER='        kit_out(o, "%s - %u >= %s && ", cand.p, pc->ctx->w, h->lo);   /* SABOTAGE S4673 */
        if (kit_ctx_chain(art, o, subj.p, cand.p, pc->ctx)) return -1;'
SAB_REACH='TMPDIR="$REACH_TMP" bash "$TREE/memfn/tests/run_g2_pctx.sh" --reach'
SAB_REACH_EXPECT="REACH-G2PC-MEMBER-PC1"
