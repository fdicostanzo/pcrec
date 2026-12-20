#!/usr/bin/env bash
# S4671 ([MEMFN] R-55 unit LC-1b, lane lc1b, 2026-12-20) -- pctx-chain-short.
#
# WHAT IT BREAKS. the context chain skips its deepest position (d = w): a hit whose context fails only there is accepted.
#
# WHERE IT IS SEEN. G2's landmark-context family (memfn/tests/run_g2_pctx.sh, called by run_g2_pres.sh):
# the EXACT check's single-failure class (each d in 1..w failed alone) differs from the oracle. The same edit is that runner's own plant `pctx-chain-short` (`run_g2_pctx.sh --plant pctx-chain-short`, RED on the Mac).
SAB_ID="S4671-pctx-chain-short"
SAB_SUITES="g2pres"
SAB_DESC='the context chain skips its deepest position (d = w): a hit whose context fails only there is accepted'
SAB_DOC_FIGURE='HAND-MEASURED by lane lc1b 2026-12-20 through run_g2_pctx.sh --plant pctx-chain-short (RED by its detector); mech: docs/dev/lanes/lc1b_report.md "Plants and mech". Exact re-run: bash tests/mech/run_sabotage_matrix.sh S4671.'
SAB_EXPECT=DETECTED
SAB_FILE="memfn/src/ofsskip.c"
SAB_COUNT=1
SAB_BEFORE='for (unsigned d = ctx->w; d >= 1; d--)'
SAB_AFTER='for (unsigned d = ctx->w - 1; d >= 1; d--)   /* SABOTAGE S4671 */'
SAB_REACH='TMPDIR="$REACH_TMP" bash "$TREE/memfn/tests/run_g2_pctx.sh" --reach'
SAB_REACH_EXPECT="REACH-G2PC-MEMBER-PC1"
