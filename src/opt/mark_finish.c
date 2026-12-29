/* src/opt/mark_finish.c -- [ENG-TDFA] the finish: which patterns have one, its NFA
 * and its machine, and its text listing (mark_finish.h says what it is; the design
 * is docs/design/dfa_engine/tag_design.md).
 *
 * WHAT DECLINES IT is one first-match table over the pattern
 * (`pattern_declines[]`) and one over its NFA (`nfa_declines[]`, section 4).
 * The second is there because some patterns cannot be told by their text: the
 * finish starts at S knowing one byte before it and stops at E, so a thread
 * that needs an earlier byte, the search's start or a byte past E would be
 * read wrong. The NFA says so by a node: a checker, or a `\G`. A limit crossed
 * on the way declines it too (`pcrec_decline_framed`). */

#include <stdio.h>
#include <string.h>

#include "opt/mark_finish.h"
#include "opt/scan_choice.h"

/* ---- which patterns have a finish ---- */

/* The name of a tracked group's reason that no finish serves, or NULL. The
 * fact states the first reason it met, so a group with a servable reason may
 * have one of these too: such a pattern is met by another row. */
static const char *unserved_reason(const GroupOffsets *go)
{
    static const char *const names[PF_GR_N] = {
        [PF_GR_DELIVERED]   = "a subroutine call delivers a group",
        [PF_GR_LOOKAROUND]  = "a group inside a lookaround",
        [PF_GR_READ]        = "a backreference reads a group",
        [PF_GR_START_RESET] = "\\K",
        [PF_GR_CALLOUT]     = "a callout",
    };
    for (int g = 1; g <= go->ngroups; g++)
        if (go->g[g].value == PF_GV_TRACKED && names[go->g[g].reason])
            return names[go->g[g].reason];
    return NULL;
}

/* One reason a pattern has no finish: a test, and what the listing says. */
typedef struct {
    const char *why;
    bool      (*applies)(Ctx *cx);
} PatternDecline;

static bool pd_program(Ctx *cx) { return cx->span != NULL; }
static bool pd_no_moving(Ctx *cx) { return cx->job->fit.caps_verdict != CAPV_LIVE; }
static bool pd_island(Ctx *cx) { return cx->island_route; }
static bool pd_needs_vm(Ctx *cx) { return !cx->job->fit.dfa_but_captures; }

static const PatternDecline pattern_declines[] = {
    { "a program with '&'",                       pd_program },
    { "no moving group",                          pd_no_moving },
    { "the character-stepped DFA",                pd_island },
    { "the pattern needs the VM for more than its groups", pd_needs_vm },
};

/* The same, asked of the finish's own NFA. */
typedef struct {
    const char *why;
    bool      (*applies)(const Nfa *nfa);
} NfaDecline;

static bool nd_checker(const Nfa *nfa) { return nfa->nchk != 0; }
static bool nd_erased(const Nfa *nfa) { return nfa->erased != 0; }

static const NfaDecline nfa_declines[] = {
    { "a lookaround of more than one character",  nd_checker },
    { "\\G",                                      pcrec_nfa_has_gstart },
    { "a construct the DFA only approximates",    nd_erased },
};

/* ---- the build ---- */

typedef struct {
    Ast         *root;
    PcrecMarkFinish *f;
} FinishCall;

/* The finish's NFA and machine, run under its decline frame
 * (src/core/frame.c names what it may write). */
static void finish_body(Ctx *cx, void *arg)
{
    const FinishCall *a = arg;
    PcrecMarkFinish *f = a->f;
    Job *job = cx->job;
    NfaLower lo = pcrec_nfa_lower_product;
    lo.marks = f->marks;
    pcrec_build_nfa(cx, a->root, &job->fnfa, false, false, &lo, true);
    const NfaDecline *d = PCREC_FIRST_ROW_OR_NONE(nfa_declines, r, r->applies(&job->fnfa));
    if (d) {
        f->declined = d->why;
        return;
    }
    pcrec_build_min_dfa(cx, f->site, &job->fnfa, &job->fdfa, job->fnfa.start);
    if (job->fdfa.overflowed) f->declined = "its machine is over a limit";
}

/* Which build-site row: the scan the pattern has, or where this attempt built
 * no scan, the one the forecast names. */
static const PcrecBuildSite *finish_site(Ctx *cx)
{
    const PcrecScanRow *row = cx->job->fit.scan_row ? pcrec_scan_choice_of(cx)
                                                    : cx->scan_bound.takes;
    if (!row)
        pcrec_ctx_fail(cx, 0, "internal error: a finish was asked for before "
                       "any scan was forecast");
    return row->scan == PCREC_ENG_ATTEMPT ? &pcrec_bs_finish_attempt
                                          : &pcrec_bs_finish_search;
}

void pcrec_mark_finish_build(Ctx *cx, Ast *root, PcrecMarkFinish *f)
{
    memset(f, 0, sizeof *f);
    const PatternDecline *d =
        PCREC_FIRST_ROW_OR_NONE(pattern_declines, r, r->applies(cx));
    if (d) {
        f->declined = d->why;
        return;
    }
    const GroupOffsets *go = f->groups = pcrec_fact_group_offsets(cx);
    f->declined = unserved_reason(go);
    if (f->declined) return;
    int *marks = pcrec_arena_alloc(&cx->arena, (size_t)(go->ngroups + 1) * sizeof(int));
    for (int g = 1; g <= go->ngroups; g++)
        if (go->g[g].value == PF_GV_TRACKED) marks[g] = ++f->nmoving;
    f->marks = marks;
    f->site = finish_site(cx);

    FinishCall a = { root, f };
    if (!pcrec_decline_framed(cx, &cx->job->fdfa, true, finish_body, &a))
        f->declined = "it is over a limit";
}

/* ---- the listing ---- */

void pcrec_mark_finish_listing(Ctx *cx, Ast *root)
{
    if (pcrec_is_part(cx)) return;   /* the whole pattern's compile lists it */
    PcrecMarkFinish f;
    pcrec_mark_finish_build(cx, root, &f);
    if (f.declined) {
        fprintf(stderr, "FINISH\tdeclined\t%s\n", f.declined);
        return;
    }
    fprintf(stderr, "FINISH\tbuilt\t%s\t%d\n", f.site->name, cx->job->fdfa.n);
}
