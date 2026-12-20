#!/usr/bin/env bash
# S4684 ([MEMFN] R-55 unit LC-1b, lane lc1bfix, review r257 CHECKS-2, 2026-12-20) -- pctx-floor-run.
#
# WHAT IT BREAKS. the run landmark's context reads are bounded by the run's floor (`cand - w >= pos`), not by 0.
#
# WHERE IT IS SEEN. G2's landmark-context family (memfn/tests/run_g2_pctx.sh, called by run_g2_pres.sh):
# THE EXACT CHECK in layout U on a run with omin < 0 whose context lies below lo + omin (class ominbelow). The same edit is that runner's own plant S4684, its declared twin (`run_g2_pctx.sh --plant S4684`, RED on the Mac).
SAB_ID="S4684-pctx-floor-run"
SAB_SUITES="g2pres"
SAB_DESC='the run landmark'\''s context reads are bounded by the run'\''s floor (`cand - w >= pos`), not by 0'
SAB_DOC_FIGURE='HAND-MEASURED by lane lc1bfix 2026-12-20 through run_g2_pctx.sh --plant S4684 (RED by its detector); mech: docs/dev/lanes/lc1bfix_report.md "Plants and mech". Exact re-run: bash tests/mech/run_sabotage_matrix.sh S4684.'
SAB_EXPECT=DETECTED
SAB_FILE="memfn/src/ofsskip.c"
SAB_COUNT=1
SAB_BEFORE='        o->puts(o->u, " && (");'
SAB_AFTER='        kit_out(o, " && cand - %u >= pos && (", x->ctx->w);   /* SABOTAGE S4684 */'
SAB_REACH='TMPDIR="$REACH_TMP" bash "$TREE/memfn/tests/run_g2_pctx.sh" --reach'
SAB_REACH_EXPECT="REACH-G2PC-RUN-NEGOMIN"
