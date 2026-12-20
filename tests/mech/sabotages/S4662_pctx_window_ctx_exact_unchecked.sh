#!/usr/bin/env bash
# S4662 ([MEMFN] R-55 unit LC-1a, lane lc1a, 2026-12-19) -- pctx-window-ctx-exact-unchecked:
# A WINDOW SITE'S `pred` MAY STATE `ctx_exact`.
#
# WHAT IT BREAKS. landctx_design.md rev 3.1 "The statement" [r252 F16(c)]:
# `ctx_exact` is a pspans entry's fact, 0 on every other predicate, and the
# clear checks are THREE: compose.c pres_pred_clear and pres_span0_clear (via
# site_check) and window_check.c wf_old_fields (a window site's host `pred`,
# which site_check never sees). The plant drops `ctx_exact` from
# wf_old_fields, so a window site stating it is rendered.
#
# WHERE IT IS SEEN. G2's window family (memfn/tests/run_g2_win.sh): the
# generator's control block perturbs its rendered control site three ways
# (`ctx_exact`, `omin`, `member_order`) and each must be refused by
# wf_old_fields' rule; under the plant the `ctx_exact` case renders (FAIL g2w
# ... not refused by wf_old_fields) and the runner's G2WCTX equality (3 of 3)
# goes red.
SAB_ID="S4662-pctx-window-ctx-exact-unchecked"
SAB_FILE="memfn/src/window_check.c"
SAB_SUITES="g2win"
SAB_DESC="wf_old_fields no longer refuses a window site whose host pred states ctx_exact (the third clear site of the presence facts)"
SAB_DOC_FIGURE="HAND-MEASURED by lane lc1a 2026-12-19 (docs/dev/lanes/lc1a_report.md \"Plants and mech\"). Exact re-run: bash tests/mech/run_sabotage_matrix.sh S4662."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (p->omin || p->member_order || p->ctx_exact)'
SAB_AFTER='    if (p->omin || p->member_order)   /* SABOTAGE S4662 */'
SAB_REACH='TMPDIR="$REACH_TMP" bash "$TREE/memfn/tests/run_g2_win.sh" --reach'
SAB_REACH_EXPECT="REACH-G2W-CTX-OLDFIELDS"
