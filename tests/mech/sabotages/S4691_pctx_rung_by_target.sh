#!/usr/bin/env bash
# S4691 ([MEMFN] R-55 unit LC-1b, lane lc1bfix, review r257 CHECKS-2, 2026-12-20) -- pctx-rung-by-target.
#
# WHAT IT BREAKS. rule P4 reads "the art's target admits a rung" instead of the PREFIX walk's rung count, so a run landmark at a SIMD target is PC2 why=rung.
#
# WHERE IT IS SEEN. G2's landmark-context family (memfn/tests/run_g2_pctx.sh, called by run_g2_pres.sh):
# the trace pass's join at a rung-bearing target's pass (text-only on a host of another family): `END table=pc chosen=PC2` where the expected choice is PC1; THE EXACT CHECK there on a host of that target's family. The same edit is that runner's own plant S4691, its declared twin (`run_g2_pctx.sh --plant S4691`, RED on the Mac).
SAB_ID="S4691-pctx-rung-by-target"
SAB_SUITES="g2pres"
SAB_DESC='rule P4 reads "the art'\''s target admits a rung" instead of the PREFIX walk'\''s rung count, so a run landmark at a SIMD target is PC2 why=rung'
SAB_DOC_FIGURE='HAND-MEASURED by lane lc1bfix 2026-12-20 through run_g2_pctx.sh --plant S4691 (RED by its detector); mech: docs/dev/lanes/lc1bfix_report.md "Plants and mech". Exact re-run: bash tests/mech/run_sabotage_matrix.sh S4691.'
SAB_EXPECT=DETECTED
SAB_FILE="memfn/src/ofsskip.c"
SAB_COUNT=1
SAB_BEFORE='body->ct,
                   pl->nr))'
SAB_AFTER='body->ct,   /* SABOTAGE S4691 */
                   pl->nr ? pl->nr : (kit_target_levels(art->target) ? 1u : 0u)))'
SAB_REACH='TMPDIR="$REACH_TMP" bash "$TREE/memfn/tests/run_g2_pctx.sh" --reach'
SAB_REACH_EXPECT="REACH-G2PC-RUNGTGT-PC1"
