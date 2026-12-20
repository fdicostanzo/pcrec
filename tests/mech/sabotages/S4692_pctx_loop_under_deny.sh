#!/usr/bin/env bash
# S4692 ([MEMFN] R-55 unit LC-1b, lane lc1bfix, review r257 CHECKS-2, 2026-12-20) -- pctx-loop-under-deny.
#
# WHAT IT BREAKS. the member landmark renders the PC1 loop form under PC2 (`no-pres-ctx`), with a true chain.
#
# WHERE IT IS SEEN. G2's landmark-context family (memfn/tests/run_g2_pctx.sh, called by run_g2_pres.sh):
# THE PC2 IDENTITY GATE on the deny pass: the widened text differs from its w = 0 twin's. The same edit is that runner's own plant S4692, its declared twin (`run_g2_pctx.sh --plant S4692`, RED on the Mac).
SAB_ID="S4692-pctx-loop-under-deny"
SAB_SUITES="g2pres"
SAB_DESC='the member landmark renders the PC1 loop form under PC2 (`no-pres-ctx`), with a true chain'
SAB_DOC_FIGURE='HAND-MEASURED by lane lc1bfix 2026-12-20 through run_g2_pctx.sh --plant S4692 (RED by its detector); mech: docs/dev/lanes/lc1bfix_report.md "Plants and mech". Exact re-run: bash tests/mech/run_sabotage_matrix.sh S4692.'
SAB_EXPECT=DETECTED
SAB_FILE="memfn/src/precheck.c"
SAB_COUNT=1
SAB_BEFORE='    if (pc->row == KIT_PC1 && pc->ctx) {
        const char *pf'
SAB_AFTER='    if (pc->decided) {   /* SABOTAGE S4692 */
        const char *pf'
SAB_FILE2="memfn/src/precheck.c"
SAB_COUNT2=1
SAB_BEFORE2='        if (kit_ctx_chain(art, o, subj.p, cand.p, pc->ctx)) return -1;'
SAB_AFTER2='        if (pc->ctx ? kit_ctx_chain(art, o, subj.p, cand.p, pc->ctx) : (o->puts(o->u, "1"), 0)) return -1;   /* SABOTAGE S4692 */'
SAB_REACH='TMPDIR="$REACH_TMP" bash "$TREE/memfn/tests/run_g2_pctx.sh" --reach'
SAB_REACH_EXPECT="REACH-G2PC-DENY-MEMBER"
