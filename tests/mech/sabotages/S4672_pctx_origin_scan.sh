#!/usr/bin/env bash
# S4672 ([MEMFN] R-55 unit LC-1b, lane lc1b, 2026-12-20) -- pctx-origin-scan.
#
# WHAT IT BREAKS. the run landmark's context is read from the SCAN position (cand + k) instead of the run's position 0 (cand).
#
# WHERE IT IS SEEN. G2's landmark-context family (memfn/tests/run_g2_pctx.sh, called by run_g2_pres.sh):
# the EXACT check on a run landmark at scan offset k >= 1 differs from the oracle. The same edit is that runner's own plant S4672, its declared twin (`run_g2_pctx.sh --plant S4672`, RED on the Mac).
SAB_ID="S4672-pctx-origin-scan"
SAB_SUITES="g2pres"
SAB_DESC='the run landmark'\''s context is read from the SCAN position (cand + k) instead of the run'\''s position 0 (cand)'
SAB_DOC_FIGURE='HAND-MEASURED by lane lc1b 2026-12-20 through run_g2_pctx.sh --plant S4672 (RED by its detector); mech: docs/dev/lanes/lc1b_report.md "Plants and mech". Exact re-run: bash tests/mech/run_sabotage_matrix.sh S4672.'
SAB_EXPECT=DETECTED
SAB_FILE="memfn/src/ofsskip.c"
SAB_COUNT=1
SAB_BEFORE='        if (kit_ctx_chain(art, o, "subject", "cand", x->ctx)) return -1;'
SAB_AFTER='        char oc[48]; snprintf(oc, sizeof oc, "(cand + %d)", x->k > 0 ? x->k : 0);   /* SABOTAGE S4672 */
        if (kit_ctx_chain(art, o, "subject", oc, x->ctx)) return -1;'
SAB_REACH='TMPDIR="$REACH_TMP" bash "$TREE/memfn/tests/run_g2_pctx.sh" --reach'
# the row's OWN witness, a run at scan offset k >= 1 (the join's memchr_k1; review r257 CHECKS-1)
SAB_REACH_EXPECT="REACH-G2PC-RUN-K1"
