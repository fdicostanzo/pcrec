/* src/opt/scan_choice.c -- the scan-choice table, its walk, and the forecast
 * selection reads before an NFA exists. The contract is scan_choice.h's; the
 * design is docs/design/caret_scan_design.md ("The table", "The bound"). */
#include <stdio.h>

#include "enc/enc.h"
#include "facts/startanch.h"
#include "opt/scan_choice.h"

/* The ordinary scan can host every pattern without a start anchor. */
static bool sc_no_anchor(const PcrecScanAsk *q)
{
    return !q->anchor;
}

/* `\G` is a fact of one attempt's start, and only the attempt scan has
 * attempts (src/ir/nfa.c, above `pcrec_nfa_has_start_anchor`). */
static bool sc_gstart(const PcrecScanAsk *q)
{
    return q->gstart;
}

/* One attempt is all the search needs: every match begins at offset 0, or
 * the caller asked for one attempt. A long look-behind is no exception
 * (r383 F1): `^\w+(?<=ab)c` searches once, at 0. The question is "does every
 * way pass a start anchor", which reads a spliced call's body (r383 F2:
 * `(?<n>^a){0}(?&n)b`); the row above has taken every `\G`, so the anchor is
 * offset 0. The property is asked, not the `start_anchor` fact: a test lever
 * empties the fact, and must not move the scan. What the tree cannot see, a
 * branch that never matches (`^abc|(?!)x`), the machine says, and the driver
 * ends that one-pass run (`pcrec_dfa_starts_only_at_0`). */
static bool sc_pinned(const PcrecScanAsk *q)
{
    return pcrec_start_anchor_all(q->root) || pcrec_emit_one_attempt(q->cx);
}

/* The attempt scan jumps from one such byte to the next, so a text without it
 * costs one search for a byte. */
static bool sc_one_byte_before(const PcrecScanAsk *q)
{
    return pcrec_start_one_byte_before(q->root,
               pcrec_enc_by_id(q->cx->opt->encoding)->onebyte_max);
}

/* This run is the compile's second: the one-pass machines of the first passed
 * a limit. */
static bool sc_does_not_fit(const PcrecScanAsk *q)
{
    return q->cx->one_pass_denied;
}

static bool sc_rest(const PcrecScanAsk *q)
{
    (void)q;
    return true;
}

/* First match (`PCREC_FIRST_ROW`); the last row is the fallback, never asked.
 * Every row after the first is about a pattern that holds a start anchor.
 * Under `-fno-one-pass-caret` each pattern `ordinary` would take falls to
 * `denied`, the attempt scan. */
const PcrecScanRow pcrec_scan_rows[] = {
    { .name = "no-anchor",       .applies = sc_no_anchor,       .scan = PCREC_ENG_UNANCH,
      .desc = "the pattern holds no start anchor (^, \\A, \\G) -- one pass over the text" },
    { .name = "gstart",          .applies = sc_gstart,          .scan = PCREC_ENG_ATTEMPT,
      .desc = "the pattern holds a \\G -- one start after another" },
    { .name = "pinned",          .applies = sc_pinned,          .scan = PCREC_ENG_ATTEMPT,
      .desc = "every match begins at offset 0, or the caller wants one attempt -- one attempt" },
    { .name = "one-byte-before", .applies = sc_one_byte_before, .scan = PCREC_ENG_ATTEMPT,
      .desc = "every match that does not begin at offset 0 follows one and the same byte value "
              "((?m)^abc, the newline) -- one start after another, from one such byte to the next" },
    { .name = "does-not-fit",    .applies = sc_does_not_fit,    .scan = PCREC_ENG_ATTEMPT,
      .desc = "the one-pass search was built and passed a limit, or its machine showed that one "
              "attempt is enough (^abc|(?!)x), and the compile runs again -- one start after another" },
    { .name = "ordinary",        .applies = sc_rest,            .scan = PCREC_ENG_UNANCH,
      .present = true, .front = true, .run = true, .deny = PCREC_NO_ONE_PASS_CARET,
      .desc = "a start anchor on some branches only ((?:^|,)[^,]*), and none of the rows above -- "
              "one pass over the text" },
    { .name = "denied",          .applies = NULL,               .scan = PCREC_ENG_ATTEMPT,
      .desc = "always (fallback) -- one start after another" },
};
const int pcrec_scan_nrows = (int)(sizeof pcrec_scan_rows / sizeof pcrec_scan_rows[0]);

/* Is `r` passed over for this pattern though it applies? */
static bool row_denied(const PcrecScanRow *r, const PcrecScanAsk *q)
{
    return pcrec_opt_has(q->cx->opt, r->deny);
}

PcrecScanAsk pcrec_scan_ask_nfa(Ctx *cx, const Ast *root, const Nfa *nfa)
{
    return (PcrecScanAsk){ .cx = cx, .root = root,
                           .anchor = pcrec_nfa_has_start_anchor(nfa),
                           .gstart = pcrec_nfa_has_gstart(nfa) };
}

PcrecScanPick pcrec_scan_choice(const PcrecScanAsk *q)
{
    PcrecScanPick p;
    p.wants = PCREC_FIRST_ROW(pcrec_scan_rows, r, r->applies(q));
    p.takes = !row_denied(p.wants, q) ? p.wants
            : PCREC_FIRST_ROW(pcrec_scan_rows, r, !row_denied(r, q) && r->applies(q));
    return p;
}

/* What the walk below has found, and the called groups it has yet to enter. */
typedef struct {
    bool              anchor, gstart;
    struct CallGraph *cg;
    bool             *entered;   /* by call-graph index */
    const Ast       **todo;
    int               ntodo;
} TreeHolds;

/* Collects the start anchors under `a` that the forward NFA of the same tree
 * can hold. A lookaround is not entered (its body is a checker's or erased);
 * an `&`'s left operand is, as the NFA carries it (its filters are checkers;
 * src/opt/span.c leaves no anchor in either today); a call queues its
 * target, once a walk, since the NFA may carry a called group's body wherever
 * the group itself stands. Spines are walked iteratively (D10); no `default:`
 * (-Wswitch, mrl.c:18-24). */
static void tree_holds(Ctx *cx, const Ast *a, TreeHolds *h)
{
    for (;;) {
        switch (a->k) {
        case A_GSTART:
            h->anchor = h->gstart = true;
            return;
        case A_CTX:
            h->anchor |= pcrec_bot_node(false, true, a->u.ctx.fn);
            return;
        case A_CLASS: case A_EMPTY: case A_EOL: case A_KRESET:
        case A_BREF: case A_VAR: case A_CALLOUT: case A_LOOK:
            return;
        case A_CALL: {
            const int i = pcrec_callgraph_index(h->cg, a->u.call.target);
            if (i < 0 || !a->u.call.body)
                pcrec_ctx_fail(cx, 0, "internal error: the scan forecast met a "
                               "call the call graph does not know");
            if (!h->entered[i]) {
                h->entered[i] = true;
                h->todo[h->ntodo++] = a->u.call.body;
            }
            return;
        }
        case A_WCLASS: case A_CAP: case A_REP: case A_ATOMIC: case A_BOOL:
            a = a->l;
            continue;
        case A_CAT: case A_ALT: {
            const AKind k = a->k;
            for (; a->k == k; a = a->l) tree_holds(cx, a->r, h);
            continue;
        }
        }
        return;
    }
}

/* The record before an NFA exists: the anchors are the tree's. The tree may
 * hold one the NFA has not (`(?:\G){0}`), never the other way. */
static PcrecScanAsk scan_ask_tree(Ctx *cx, const Ast *root)
{
    TreeHolds h = { .cg = cx->callgraph };
    if (h.cg) {
        const size_t n = (size_t)pcrec_callgraph_ntargets(h.cg);
        h.entered = pcrec_arena_alloc(&cx->arena, n * sizeof *h.entered);
        h.todo = pcrec_arena_alloc(&cx->arena, n * sizeof *h.todo);
    }
    tree_holds(cx, root, &h);
    while (h.ntodo > 0) tree_holds(cx, h.todo[--h.ntodo], &h);
    return (PcrecScanAsk){ .cx = cx, .root = root,
                           .anchor = h.anchor, .gstart = h.gstart };
}

/* `--harness=scan-choice`: one line for each time the table is asked. */
static void scan_say(const Ctx *cx, const char *when, const PcrecScanPick *p)
{
    if (!pcrec_harness_lever_on(pcrec_harness_of(cx), LEVER_SCAN_CHOICE)) return;
    fprintf(stderr, "SCANCHOICE\t%s\t%s\t%s\n",
            pcrec_is_part(cx) ? cx->emit_in->part_role : "-", when, p->wants->name);
}

void pcrec_scan_choice_bound(Ctx *cx, const Ast *root)
{
    const PcrecScanAsk q = scan_ask_tree(cx, root);
    cx->scan_bound = pcrec_scan_choice(&q);
    scan_say(cx, "bound", &cx->scan_bound);
}

bool pcrec_scan_may_attempt(Ctx *cx)
{
    if (!cx->scan_bound.takes)
        pcrec_ctx_fail(cx, 0, "internal error: the scan forecast was read "
                       "before it was made");
    return cx->scan_bound.takes->scan == PCREC_ENG_ATTEMPT;
}

/* Did the forecast promise the ordinary scan where the table answers the
 * attempt scan? That is the one direction selection cannot stand. */
static bool bound_too_small(const PcrecScanRow *bound, const PcrecScanRow *row)
{
    return bound->scan == PCREC_ENG_UNANCH && row->scan == PCREC_ENG_ATTEMPT;
}

void pcrec_scan_choice_record(Ctx *cx, const Ast *root)
{
    const PcrecScanAsk q = pcrec_scan_ask_nfa(cx, root, &cx->job->nfa);
    const PcrecScanPick p = pcrec_scan_choice(&q);
    scan_say(cx, "table", &p);
    (void)pcrec_scan_may_attempt(cx);   /* the forecast was made */
    /* Before the denial as well as after it: under `-fno-one-pass-caret`, only
     * the first comparison can see a wrong forecast among the anchored rows. */
    if (bound_too_small(cx->scan_bound.wants, p.wants) ||
        bound_too_small(cx->scan_bound.takes, p.takes))
        pcrec_ctx_fail(cx, 0, "internal error: selection foresaw scan row '%s', "
                       "but the machine takes '%s'",
                       cx->scan_bound.wants->name, p.wants->name);
    cx->job->fit.scan_row = p.takes;
}

const PcrecScanRow *pcrec_scan_choice_of(Ctx *cx)
{
    const PcrecScanRow *r = cx->job->fit.scan_row;
    if (!r)
        pcrec_ctx_fail(cx, 0, "internal error: the scan choice was read on an "
                       "attempt whose driver recorded none");
    return r;
}

bool pcrec_scan_moved(const Ctx *cx)
{
    const PcrecScanRow *r = cx->job ? cx->job->fit.scan_row : NULL;
    return r ? r->present : cx->one_pass_foreseen;
}
