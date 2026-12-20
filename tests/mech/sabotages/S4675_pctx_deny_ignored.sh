#!/usr/bin/env bash
# S4675 ([MEMFN] R-55 unit LC-1b, lane lc1b, 2026-12-20) -- pctx-deny-ignored.
#
# WHAT IT BREAKS. the `pc` table's PC1 row names no option, so `--memfn=no-pres-ctx` no longer denies it.
#
# WHERE IT IS SEEN. G2's landmark-context family (memfn/tests/run_g2_pctx.sh, called by run_g2_pres.sh):
# the deny pass's EXACT check (expected PC2, w = 0) differs, and its identity gate reds. The same edit is that runner's own plant `pctx-deny-ignored` (`run_g2_pctx.sh --plant pctx-deny-ignored`, RED on the Mac).
SAB_ID="S4675-pctx-deny-ignored"
SAB_SUITES="g2pres"
SAB_DESC='the `pc` table'\''s PC1 row names no option, so `--memfn=no-pres-ctx` no longer denies it'
SAB_DOC_FIGURE='HAND-MEASURED by lane lc1b 2026-12-20 through run_g2_pctx.sh --plant pctx-deny-ignored (RED by its detector); mech: docs/dev/lanes/lc1b_report.md "Plants and mech". Exact re-run: bash tests/mech/run_sabotage_matrix.sh S4675.'
SAB_EXPECT=DETECTED
SAB_FILE="memfn/src/presence.c"
SAB_COUNT=1
SAB_BEFORE='{ &pc1_ct, pc1_holds, "pres-ctx" },'
SAB_AFTER='{ &pc1_ct, pc1_holds, NULL },   /* SABOTAGE S4675 */'
SAB_REACH='TMPDIR="$REACH_TMP" bash "$TREE/memfn/tests/run_g2_pctx.sh" --reach'
SAB_REACH_EXPECT="REACH-G2PC-DENY"
