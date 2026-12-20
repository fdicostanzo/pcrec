#!/usr/bin/env bash
# S4697 ([MEMFN] R-55 unit LC-1b, lane lc1bfix, review r257 CHECKS-2, 2026-12-20) -- pctx-no-every-pos.
#
# WHAT IT BREAKS. the generator's BODY axis draws no fn-every-pos site (G2's own instrument).
#
# WHERE IT IS SEEN. G2's landmark-context family (memfn/tests/run_g2_pctx.sh, called by run_g2_pres.sh):
# the fn-every-pos reach floor (j.every). The same edit is that runner's own plant S4697, its declared twin (`run_g2_pctx.sh --plant S4697`, RED on the Mac).
SAB_ID="S4697-pctx-no-every-pos"
SAB_SUITES="g2pres"
SAB_DESC='the generator'\''s BODY axis draws no fn-every-pos site (G2'\''s own instrument)'
SAB_DOC_FIGURE='HAND-MEASURED by lane lc1bfix 2026-12-20 through run_g2_pctx.sh --plant S4697 (RED by its detector); mech: docs/dev/lanes/lc1bfix_report.md "Plants and mech". Exact re-run: bash tests/mech/run_sabotage_matrix.sh S4697.'
SAB_EXPECT=DETECTED
SAB_FILE="memfn/tests/g2/g2_pctx_gen.c"
SAB_COUNT=1
SAB_BEFORE='b < 11 ? B_PAIR : B_EVERY;'
SAB_AFTER='b < 11 ? B_PAIR : B_PAIR;   /* SABOTAGE S4697 */'
SAB_REACH='TMPDIR="$REACH_TMP" bash "$TREE/memfn/tests/run_g2_pctx.sh" --reach'
SAB_REACH_EXPECT="REACH-G2PC-EVERY-POS"
