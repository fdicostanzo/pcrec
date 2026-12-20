#!/usr/bin/env bash
# S4687 ([MEMFN] R-55 unit LC-1b, lane lc1bfix, review r257 CHECKS-2, 2026-12-20) -- pctx-run-view.
#
# WHAT IT BREAKS. kit_pres_run_span returns the widened span (the context's positions included).
#
# WHERE IT IS SEEN. G2's landmark-context family (memfn/tests/run_g2_pctx.sh, called by run_g2_pres.sh):
# the FIREWALL control: mf_ask's class (the run's scan and extent) moves with the stated context. The same edit is that runner's own plant S4687, its declared twin (`run_g2_pctx.sh --plant S4687`, RED on the Mac).
SAB_ID="S4687-pctx-run-view"
SAB_SUITES="g2pres"
SAB_DESC='kit_pres_run_span returns the widened span (the context'\''s positions included)'
SAB_DOC_FIGURE='HAND-MEASURED by lane lc1bfix 2026-12-20 through run_g2_pctx.sh --plant S4687 (RED by its detector); mech: docs/dev/lanes/lc1bfix_report.md "Plants and mech". Exact re-run: bash tests/mech/run_sabotage_matrix.sh S4687.'
SAB_EXPECT=DETECTED
SAB_FILE="memfn/src/presence.c"
SAB_COUNT=1
SAB_BEFORE='    v.start = 0;
    v.len = (uint16_t)(v.len - c.w);'
SAB_AFTER='    return v;   /* SABOTAGE S4687 */
    v.start = 0;
    v.len = (uint16_t)(v.len - c.w);'
SAB_REACH='TMPDIR="$REACH_TMP" bash "$TREE/memfn/tests/run_g2_pctx.sh" --reach'
SAB_REACH_EXPECT="REACH-G2PC-RUN-PC1"
