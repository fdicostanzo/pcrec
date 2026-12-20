#!/usr/bin/env bash
# S4651 ([MEMFN] R-55 unit LC-0, lane lc0, 2026-12-19) -- pctx-split-order:
# THE FUNC RENDERED BEFORE ITS COMMENT.
#
# WHAT IT BREAKS. landctx_design.md rev 3.1 ("THE FUNC DEFINE'S TWO HALVES",
# [r253 PFX-1], shape (i)): precheck_define runs the FUNC's DECIDE half, then
# run_comment, then the RENDER half, so the comment (a reader of the
# decision from LC-1b on) follows its writer and still precedes the function
# in the artifact. The plant calls the render half BEFORE run_comment (the
# rejected shape (ii)): the NECESSARY-RUN comment moves below the function.
# Answer-identical; the default artifact is identical (the comment is
# `-fcomments` prose).
#
# WHERE IT IS SEEN. memfn/tests/check_run_comment_order.sh (lane lc0fix,
# review r255 F4), hosted by tests/memfn/run_handoff_reach.sh (arm
# memfnreach, `make test-memfn-reach`): in the `-fcomments` artifact of
# `(?<=item )done` and two more witnesses the NECESSARY-RUN comment must
# precede `rx_reqrun__body`. The default tier is byte-identical on the plant
# (the comment is `-fcomments` prose), so the identity gates at the default
# tier and the harness arm never see it; LC-0's one-time emit_sweep
# `-fcomments` arm did (lane lc0, docs/dev/lanes/lc0_report.md "Plants").
# Declared UNDETECTED by lane lc0 until this net existed; flipped by lc0fix.
SAB_ID="S4651-pctx-split-order"
SAB_FILE="memfn/src/precheck.c"
SAB_SUITES="memfnreach"
SAB_DESC="precheck_define renders the FUNC (ofs_fn_render) before run_comment, so the -fcomments NECESSARY-RUN comment follows the function it describes (shape (ii) of r253 PFX-1)"
SAB_DOC_FIGURE="HAND-MEASURED by lane lc0fix 2026-12-19: memfnreach red on the planted build (comment after rx_reqrun__body); also emit_sweep -fcomments red vs the branch base (lane lc0). Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4651."
SAB_REACH='"$PCREC" --features all -fcomments -p rx -o - --pattern "(?<=item )done"'
SAB_REACH_EXPECT='THE NECESSARY-RUN SEARCH: the first position >= `pos` at
static inline size_t rx_reqrun__body(const unsigned char *subject, size_t n, size_t pos)'
SAB_EXPECT=DETECTED
SAB_COUNT=1
# RE-ANCHORED by lane lc1b (R-55 LC-1b, 2026-12-20): ofs_fn_decide gained its `ask` argument and run_comment
# its `pc` record (the PC1 clauses); the defect planted is the same order swap.
SAB_BEFORE='        if (ofs_fn_decide(art, handle, s, h, p, r->fns[i], o, lm_part, &pl)) return -1;
        run_comment(h, p, i, part++ > 0,
                    run >= 0 ? kit_pres_run_span(s, run).len : p->term[0].run_len,
                    lm_part ? &r->pc : NULL, o);
        if (ofs_fn_render(art, h, p, r->fns[i], &pl, o)) return -1;'
SAB_AFTER='        if (ofs_fn_decide(art, handle, s, h, p, r->fns[i], o, lm_part, &pl)) return -1;
        if (ofs_fn_render(art, h, p, r->fns[i], &pl, o)) return -1;   /* SABOTAGE S4651 */
        run_comment(h, p, i, part++ > 0,
                    run >= 0 ? kit_pres_run_span(s, run).len : p->term[0].run_len,
                    lm_part ? &r->pc : NULL, o);'
