#!/usr/bin/env bash
# S4677 ([MEMFN] R-55 unit LC-1b, lane lc1b, 2026-12-20) -- pctx-comment-before-decide.
#
# WHAT IT BREAKS. run_comment runs before ofs_fn_decide asks `pc`, so the necessary-run comment never carries the PC1 clauses.
#
# WHERE IT IS SEEN. G2's landmark-context family (memfn/tests/run_g2_pctx.sh, called by run_g2_pres.sh):
# THE COMMENTS-OPEN RENDER: the PC1 comment is not the twin's with exactly the PC1 clauses inserted. The same edit is that runner's own plant `pctx-comment-before-decide` (`run_g2_pctx.sh --plant pctx-comment-before-decide`, RED on the Mac).
SAB_ID="S4677-pctx-comment-before-decide"
SAB_SUITES="g2pres"
SAB_DESC='run_comment runs before ofs_fn_decide asks `pc`, so the necessary-run comment never carries the PC1 clauses'
SAB_DOC_FIGURE='HAND-MEASURED by lane lc1b 2026-12-20 through run_g2_pctx.sh --plant pctx-comment-before-decide (RED by its detector); mech: docs/dev/lanes/lc1b_report.md "Plants and mech". Exact re-run: bash tests/mech/run_sabotage_matrix.sh S4677.'
SAB_EXPECT=DETECTED
SAB_FILE="memfn/src/precheck.c"
SAB_COUNT=1
SAB_BEFORE='        if (ofs_fn_decide(art, handle, s, h, p, r->fns[i], o, lm_part, &pl)) return -1;
        run_comment(h, p, i, part++ > 0,
                    run >= 0 ? kit_pres_run_span(s, run).len : p->term[0].run_len,
                    lm_part ? &r->pc : NULL, o);'
SAB_AFTER='        run_comment(h, p, i, part++ > 0,   /* SABOTAGE S4677 */
                    run >= 0 ? kit_pres_run_span(s, run).len : p->term[0].run_len,
                    lm_part ? &r->pc : NULL, o);
        if (ofs_fn_decide(art, handle, s, h, p, r->fns[i], o, lm_part, &pl)) return -1;'
SAB_REACH='TMPDIR="$REACH_TMP" bash "$TREE/memfn/tests/run_g2_pctx.sh" --reach'
SAB_REACH_EXPECT="REACH-G2PC-COMMENT-PC1"
