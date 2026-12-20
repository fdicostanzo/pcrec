#!/usr/bin/env bash
# S4696 ([MEMFN] R-55 unit LC-1b, lane lc1bfix, review r257 CHECKS-2, 2026-12-20) -- pctx-no-member-sites.
#
# WHAT IT BREAKS. the generator draws no member-landmark site (its kind draw sends them to run sites; G2's own instrument).
#
# WHERE IT IS SEEN. G2's landmark-context family (memfn/tests/run_g2_pctx.sh, called by run_g2_pres.sh):
# the member-landmark reach floors (g.member, j.member_sites). The same edit is that runner's own plant S4696, its declared twin (`run_g2_pctx.sh --plant S4696`, RED on the Mac).
SAB_ID="S4696-pctx-no-member-sites"
SAB_SUITES="g2pres"
SAB_DESC='the generator draws no member-landmark site (its kind draw sends them to run sites; G2'\''s own instrument)'
SAB_DOC_FIGURE='HAND-MEASURED by lane lc1bfix 2026-12-20 through run_g2_pctx.sh --plant S4696 (RED by its detector); mech: docs/dev/lanes/lc1bfix_report.md "Plants and mech". Exact re-run: bash tests/mech/run_sabotage_matrix.sh S4696.'
SAB_EXPECT=DETECTED
SAB_FILE="memfn/tests/g2/g2_pctx_gen.c"
SAB_COUNT=1
SAB_BEFORE='    g->kind = r < 30 ? K_MEMBER :'
SAB_AFTER='    g->kind = r < 30 ? K_RUN :   /* SABOTAGE S4696 */'
SAB_REACH='TMPDIR="$REACH_TMP" bash "$TREE/memfn/tests/run_g2_pctx.sh" --reach'
SAB_REACH_EXPECT="REACH-G2PC-MEMBER-PC1"
