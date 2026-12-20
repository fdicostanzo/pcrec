#!/usr/bin/env bash
# S4665 ([MEMFN] R-55 unit LC-1a, review r256 F3, lane lc1afix, 2026-12-20) --
# pctx-window-preds-presence-unchecked: A WINDOW SITE'S `preds[]` MAY STATE A
# PRESENCE FACT.
#
# WHAT IT BREAKS. r256 F3: `ctx_exact` and the PRESENCE class are a pspans
# entry's facts. A window site never reaches site_check (pres_pred_clear), and
# the window route reads no `preds[]`, so window_check.c wf_old_fields refuses
# a window site whose `preds[]` entry states `ctx_exact`, `span_class`
# PRESENCE, `omin` or `member_order` (the last two by the kit manager's
# ruling R1). The plant drops that clause: the fact is silently dropped and the
# site rendered.
#
# WHERE IT IS SEEN. G2's window family (memfn/tests/run_g2_win.sh): the
# generator's control block perturbs its rendered control site ten ways,
# four of them a `preds[]` entry's `ctx_exact`, `span_class` PRESENCE, `omin`
# and `member_order`, each to be refused by wf_old_fields' preds[] rule; under
# the plant all four render (FAIL g2w ... not refused by wf_old_fields) and the
# runner's G2WCTX equality (10 of 10) goes red.
SAB_ID="S4665-pctx-window-preds-presence-unchecked"
SAB_FILE="memfn/src/window_check.c"
SAB_SUITES="g2win"
SAB_DESC="wf_old_fields no longer refuses a window site whose preds[] entry states ctx_exact, span_class PRESENCE, omin or member_order (r256 F3, R1)"
SAB_DOC_FIGURE="HAND-MEASURED by lane lc1afix 2026-12-20 (docs/dev/lanes/lc1afix_report.md \"Detection\"). Exact re-run: bash tests/mech/run_sabotage_matrix.sh S4665."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (s->preds[i].span_class == MF_SPAN_PRESENCE || s->preds[i].ctx_exact ||'
SAB_AFTER='        if (0 && (s->preds[i].span_class == MF_SPAN_PRESENCE || s->preds[i].ctx_exact ||   /* SABOTAGE S4665 */'
SAB_FILE2="memfn/src/window_check.c"
SAB_BEFORE2='            s->preds[i].omin || s->preds[i].member_order)   /* omin, member_order: r256 R1 */'
SAB_AFTER2='            s->preds[i].omin || s->preds[i].member_order))   /* SABOTAGE S4665 (2 of 2) */'
SAB_COUNT2=1
SAB_REACH='TMPDIR="$REACH_TMP" bash "$TREE/memfn/tests/run_g2_win.sh" --reach'
SAB_REACH_EXPECT="REACH-G2W-CTX-PREDS"
