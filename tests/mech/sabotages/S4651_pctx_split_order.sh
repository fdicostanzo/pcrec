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
# WHERE IT IS SEEN. LC-0's byte-identity gate: emit_sweep's `-fcomments` arm
# against the branch base, and the `-fcomments` artifact of `(?<=item )done`
# (lane lc0 measured both red on a planted build: docs/dev/lanes/lc0_report.md
# "Plants"). NO STANDING SUITE pins the comment's position, so the row is
# declared UNDETECTED here, measured: the harness arm compiles at the default
# comment tier. Its standing detector is owed with LC-1b's COMMENTS-OPEN
# RENDER (`pctx-comment-before-decide`'s order check, landctx_design.md
# "G2 tests and sabotage rows"); re-measure this row then and flip it.
SAB_ID="S4651-pctx-split-order"
SAB_FILE="memfn/src/precheck.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/litscan/spanarms.rxt"
SAB_DESC="precheck_define renders the FUNC (ofs_fn_render) before run_comment, so the -fcomments NECESSARY-RUN comment follows the function it describes (shape (ii) of r253 PFX-1)"
SAB_DOC_FIGURE="HAND-MEASURED by lane lc0 2026-12-19: emit_sweep -fcomments arm vs the branch base red on the planted build, the default arm green; see docs/dev/lanes/lc0_report.md \"Plants\"."
SAB_REACH='"$PCREC" --features all -fcomments -p rx -o - --pattern "(?<=item )done"'
SAB_REACH_EXPECT='THE NECESSARY-RUN SEARCH: the first position >= `pos` at
static inline size_t rx_reqrun__body(const unsigned char *subject, size_t n, size_t pos)'
SAB_EXPECT=UNDETECTED
SAB_COUNT=1
SAB_BEFORE='        if (ofs_fn_decide(art, handle, s, h, p, r->fns[i], o, &pl)) return -1;
        run_comment(h, p, i, part++ > 0,
                    run >= 0 ? kit_pres_run_span(s, run).len : p->term[0].run_len, o);
        if (ofs_fn_render(art, h, p, r->fns[i], &pl, o)) return -1;'
SAB_AFTER='        if (ofs_fn_decide(art, handle, s, h, p, r->fns[i], o, &pl)) return -1;
        if (ofs_fn_render(art, h, p, r->fns[i], &pl, o)) return -1;   /* SABOTAGE S4651 */
        run_comment(h, p, i, part++ > 0,
                    run >= 0 ? kit_pres_run_span(s, run).len : p->term[0].run_len, o);'
