#!/usr/bin/env bash
# S4679 ([MEMFN] R-55 unit LC-1b, lane lc1b, 2026-12-20) -- pctx-rung-checked.
#
# WHAT IT BREAKS. the rung count is never handed to the `pc` ask, so a run landmark whose FUNC carries a SIMD rung is decided PC1 (rule P4 broken).
#
# WHERE IT IS SEEN. G2's landmark-context family (memfn/tests/run_g2_pctx.sh, called by run_g2_pres.sh):
# ofs_fn_decide's own P4 assertion refuses the define (a pass at a target admitting a SIMD rung, its text generated on every host),
# and the refused rung sites drop the pass's g.run floor. The EXACT check never sees a rung site under the plant: the refused
# define never reaches the site file, on any host (review r257 CHECKS-3), so the assertion is this class's one guard. The same edit is that runner's own plant S4679, its declared twin (`run_g2_pctx.sh --plant S4679`, RED on the Mac).
SAB_ID="S4679-pctx-rung-checked"
SAB_SUITES="g2pres"
SAB_DESC='the rung count is never handed to the `pc` ask, so a run landmark whose FUNC carries a SIMD rung is decided PC1 (rule P4 broken)'
SAB_DOC_FIGURE='HAND-MEASURED by lane lc1b 2026-12-20 through run_g2_pctx.sh --plant S4679 (RED by its detector); mech: docs/dev/lanes/lc1b_report.md "Plants and mech". Exact re-run: bash tests/mech/run_sabotage_matrix.sh S4679.'
SAB_EXPECT=DETECTED
SAB_FILE="memfn/src/ofsskip.c"
SAB_COUNT=1
SAB_BEFORE='body->ct,
                   pl->nr))'
SAB_AFTER='body->ct,   /* SABOTAGE S4679 */
                   0))'
SAB_REACH='TMPDIR="$REACH_TMP" bash "$TREE/memfn/tests/run_g2_pctx.sh" --reach'
# the row's OWN witness, a PREFIX-slot rung at a rung-bearing target's pass (j.prefix_rung, joined text-only; review r257 CHECKS-1)
SAB_REACH_EXPECT="REACH-G2PC-RUNG"
