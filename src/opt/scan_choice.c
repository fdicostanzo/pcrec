/* src/opt/scan_choice.c -- the scan-choice table and its walk. The contract
 * is scan_choice.h's; the design is docs/design/caret_scan_design.md. */
#include "opt/scan_choice.h"

/* The ordinary scan can host every pattern without a start anchor. */
static bool sc_no_anchor(const PcrecScanAsk *q)
{
    return !q->anchor;
}

/* First match (`PCREC_FIRST_ROW`); the last row is the fallback, never
 * asked. `any-anchor`: the backward pass of the ordinary scan has no form
 * for "no previous character", nor has either pass one for `\G`'s position
 * (src/ir/nfa.c, above `pcrec_nfa_has_start_anchor`). */
static const PcrecScanRow scan_rows[] = {
    { "no-anchor",  sc_no_anchor, PCREC_ENG_UNANCH },
    { "any-anchor", NULL,         PCREC_ENG_ATTEMPT },
};

PcrecScanAsk pcrec_scan_ask_nfa(Ctx *cx, const Ast *root, const Nfa *nfa)
{
    return (PcrecScanAsk){ .cx = cx, .root = root,
                           .anchor = pcrec_nfa_has_start_anchor(nfa) };
}

const PcrecScanRow *pcrec_scan_choice(const PcrecScanAsk *q)
{
    return PCREC_FIRST_ROW(scan_rows, r, r->applies(q));
}

const PcrecScanRow *pcrec_scan_choice_of(Ctx *cx)
{
    const PcrecScanRow *r = cx->job->fit.scan_row;
    if (!r)
        pcrec_ctx_fail(cx, 0, "internal error: the scan choice was read on an "
                       "attempt whose driver recorded none");
    return r;
}
