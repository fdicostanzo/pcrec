#!/usr/bin/env bash
# S4679 ([MEMFN] R-55 unit LC-1b, lane lc1b, 2026-12-20) -- pctx-rung-checked.
#
# WHAT IT BREAKS. the rung count is never handed to the `pc` ask, so a run landmark whose FUNC carries a SIMD rung is decided PC1 (rule P4 broken).
#
# WHERE IT IS SEEN. G2's landmark-context family (memfn/tests/run_g2_pctx.sh, called by run_g2_pres.sh):
# ofs_fn_decide's own P4 assertion refuses the define (an x86 pass, text generated on every host); on an x86 host the EXACT check too. The same edit is that runner's own plant `pctx-rung-checked` (`run_g2_pctx.sh --plant pctx-rung-checked`, RED on the Mac).
SAB_ID="S4679-pctx-rung-checked"
SAB_SUITES="g2pres"
SAB_DESC='the rung count is never handed to the `pc` ask, so a run landmark whose FUNC carries a SIMD rung is decided PC1 (rule P4 broken)'
SAB_DOC_FIGURE='HAND-MEASURED by lane lc1b 2026-12-20 through run_g2_pctx.sh --plant pctx-rung-checked (RED by its detector); mech: docs/dev/lanes/lc1b_report.md "Plants and mech". Exact re-run: bash tests/mech/run_sabotage_matrix.sh S4679.'
SAB_EXPECT=DETECTED
SAB_FILE="memfn/src/ofsskip.c"
SAB_COUNT=1
SAB_BEFORE='body->ct->row,
                   pl->nr))'
SAB_AFTER='body->ct->row,   /* SABOTAGE S4679 */
                   0))'
SAB_REACH='TMPDIR="$REACH_TMP" bash "$TREE/memfn/tests/run_g2_pctx.sh" --reach'
SAB_REACH_EXPECT="REACH-G2PC-RUN-PC1"
