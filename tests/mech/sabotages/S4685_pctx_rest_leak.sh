#!/usr/bin/env bash
# S4685 ([MEMFN] R-55 unit LC-1b, lane lc1bfix, review r257 CHECKS-2, 2026-12-20) -- pctx-rest-leak.
#
# WHAT IT BREAKS. the rest loop (set_rest) is handed a context: a rest member must hold its d = 1 context at its first occurrence.
#
# WHERE IT IS SEEN. G2's landmark-context family (memfn/tests/run_g2_pctx.sh, called by run_g2_pres.sh):
# THE PC2 IDENTITY GATE (a PC2-by-role site's text differs from its twin's) and THE EXACT CHECK's member classes. The same edit is that runner's own plant S4685, its declared twin (`run_g2_pctx.sh --plant S4685`, RED on the Mac).
SAB_ID="S4685-pctx-rest-leak"
SAB_SUITES="g2pres"
SAB_DESC='the rest loop (set_rest) is handed a context: a rest member must hold its d = 1 context at its first occurrence'
SAB_DOC_FIGURE='HAND-MEASURED by lane lc1bfix 2026-12-20 through run_g2_pctx.sh --plant S4685 (RED by its detector); mech: docs/dev/lanes/lc1bfix_report.md "Plants and mech". Exact re-run: bash tests/mech/run_sabotage_matrix.sh S4685.'
SAB_EXPECT=DETECTED
SAB_FILE="memfn/src/precheck.c"
SAB_COUNT=1
SAB_BEFORE='            set_rest(h, s, i, o);'
SAB_AFTER='            set_rest(h, s, i, o);   /* SABOTAGE S4685 */
            for (uint32_t ri = i; ri < s->npred; ri++) { int rb = only_byte(&s->preds[ri]); for (unsigned re = 0; re < s->npspan; re++) { if ((int)re == kit_pres_run(s) || !s->pspans[re].nterm || kit_pos_first(kit_pres_member_term(&s->pspans[re])->set) != rb) continue; kit_ctx rc; kit_pres_ctx(s, re, &rc); if (rc.w >= 1 && kit_pos_count(rc.set[rc.w - 1]) == 1) kit_out(o, "%s{ const unsigned char *rq_q = (const unsigned char *)memchr(%s + %s, %d, %s - %s); if (rq_q && !(rq_q > (const unsigned char *)(%s) && rq_q[-1] == %d)) %s }", h->indent, h->s, h->lo, rb, h->n, h->lo, h->s, kit_pos_first(rc.set[rc.w - 1]), h->on_miss); } }'
SAB_REACH='TMPDIR="$REACH_TMP" bash "$TREE/memfn/tests/run_g2_pctx.sh" --reach'
SAB_REACH_EXPECT="REACH-G2PC-ROLE"
