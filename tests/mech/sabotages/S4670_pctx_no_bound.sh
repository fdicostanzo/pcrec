#!/usr/bin/env bash
# S4670 ([MEMFN] R-55 unit LC-1b, lane lc1b, 2026-12-20) -- pctx-no-bound.
#
# WHAT IT BREAKS. the context chain loses its read bound `c >= w` (both renders): a hit at c < w reads below the subject.
#
# WHERE IT IS SEEN. G2's landmark-context family (memfn/tests/run_g2_pctx.sh, called by run_g2_pres.sh):
# the EXACT check faults in layout L (the guard page below the subject) at a hit with c < w. The same edit is that runner's own plant `pctx-no-bound` (`run_g2_pctx.sh --plant pctx-no-bound`, RED on the Mac).
SAB_ID="S4670-pctx-no-bound"
SAB_SUITES="g2pres"
SAB_DESC='the context chain loses its read bound `c >= w` (both renders): a hit at c < w reads below the subject'
SAB_DOC_FIGURE='HAND-MEASURED by lane lc1b 2026-12-20 through run_g2_pctx.sh --plant pctx-no-bound (RED by its detector); mech: docs/dev/lanes/lc1b_report.md "Plants and mech". Exact re-run: bash tests/mech/run_sabotage_matrix.sh S4670.'
SAB_EXPECT=DETECTED
SAB_FILE="memfn/src/ofsskip.c"
SAB_COUNT=1
SAB_BEFORE='    o->puts(o->u, bnd.p);'
SAB_AFTER='    o->puts(o->u, "1");   /* SABOTAGE S4670 */'
SAB_REACH='TMPDIR="$REACH_TMP" bash "$TREE/memfn/tests/run_g2_pctx.sh" --reach'
SAB_REACH_EXPECT="REACH-G2PC-MEMBER-PC1"
