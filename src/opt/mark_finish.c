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
 * on the way declines it too (`pcrec_decline_framed`).
 *
 * THE LISTING is bounded by `finish-listing begin` and `finish-listing end`, or
 * is one `finish-listing declined` line. A decline that comes after the machine
 * is listed (the register pass) ends the open listing with that line and no
 * `end`. */

#include <stdio.h>
#include <string.h>

#include "opt/mark_finish.h"
#include "opt/scan_choice.h"

/* ---- which patterns have a finish ---- */

/* The fact states the first reason it met, so a group with a servable reason
 * may have one of these too: such a pattern is met by another row. */
const char *pcrec_mark_finish_unserved(const GroupOffsets *go)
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
    bool      (*applies)(const Ctx *cx, const EngineFit *fit);
} PatternDecline;

static bool pd_program(const Ctx *cx, const EngineFit *fit) { (void)fit; return cx->span != NULL; }
static bool pd_no_moving(const Ctx *cx, const EngineFit *fit) { (void)cx; return !pcrec_capv_tracked(fit->caps_verdict); }
static bool pd_island(const Ctx *cx, const EngineFit *fit) { (void)fit; return cx->island_route; }
static bool pd_search_limit(const Ctx *cx, const EngineFit *fit) { (void)cx; return fit->dfa_over_limit; }
static bool pd_needs_vm(const Ctx *cx, const EngineFit *fit) { (void)cx; return !(fit->hosts & ENGM_DFA); }

/* Each text is shown to the user (`pcrec_refuse_groups`), so it has to be true of
 * every pattern its row takes. */
static const PatternDecline pattern_declines[] = {
    { "a program with '&'",                       pd_program },
    { "no moving group",                          pd_no_moving },
    { "the character-stepped DFA",                pd_island },
    { PCREC_FIN_NO_SEARCH,                        pd_search_limit },
    { "the pattern needs the VM for more than its groups", pd_needs_vm },
};

const char *pcrec_mark_finish_pattern_why(const Ctx *cx, const EngineFit *fit)
{
    const PatternDecline *d =
        PCREC_FIRST_ROW_OR_NONE(pattern_declines, r, r->applies(cx, fit));
    return d ? d->why : NULL;
}

/* The same, asked of the finish's own NFA. */
typedef struct {
    const char *why;
    bool      (*applies)(const Nfa *nfa);
} NfaDecline;

static bool nd_checker(const Nfa *nfa) { return nfa->nchk != 0; }
static bool nd_erased(const Nfa *nfa) { return nfa->erased != 0; }

/* A checker is any lookaround but a test of one byte against a set: `(?=bc)`,
 * a character that can take several bytes (`(?=.)` in UTF-8), `(?!)`, `(?=a?)`. */
static const NfaDecline nfa_declines[] = {
    { "a lookaround that is not a plain test of one byte", nd_checker },
    { "\\G needs the VM where groups move",       pcrec_nfa_has_gstart },
    { "a construct the DFA only approximates",    nd_erased },
};

/* ---- the build ---- */

static void list_finish(Ctx *cx, const Nfa *nfa, const Dfa *d,
                        const PcrecMarkFinish *f);

typedef struct {
    Ast             *root;
    PcrecMarkFinish *f;
    bool             listed;   /* list the machine before its origins go */
} FinishCall;

/* The reason of a finish whose `what` crossed a limit: it names the limit. */
static const char *over_limit(Ctx *cx, const char *what)
{
    return pcrec_sb_fragf(&cx->arena, "%s is over a limit (%s)", what,
                          pcrec_decline_limit_text(cx));
}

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
    if (job->fdfa.overflowed) {
        f->declined = over_limit(cx, "the machine that finds them");
        return;
    }
    if (a->listed) list_finish(cx, &job->fnfa, &job->fdfa, f);
    pcrec_mark_regs(cx, &job->fnfa, &job->fdfa, 2 * f->nmoving, &f->regs);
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

void pcrec_mark_finish_build(Ctx *cx, Ast *root, bool listed, PcrecMarkFinish *f)
{
    memset(f, 0, sizeof *f);
    f->root = root;
    cx->crossed.kind = -1;
    f->declined = pcrec_mark_finish_pattern_why(cx, &cx->job->fit);
    if (f->declined) return;
    const GroupOffsets *go = f->groups = pcrec_fact_group_offsets(cx);
    f->declined = pcrec_mark_finish_unserved(go);
    if (f->declined) return;
    int *marks = pcrec_arena_alloc(&cx->arena, (size_t)(go->ngroups + 1) * sizeof(int));
    for (int g = 1; g <= go->ngroups; g++)
        if (go->g[g].value == PF_GV_TRACKED) marks[g] = ++f->nmoving;
    f->marks = marks;
    f->site = finish_site(cx);

    FinishCall a = { root, f, listed };
    if (!pcrec_decline_framed(cx, &cx->job->fdfa, true, finish_body, &a))
        f->declined = over_limit(cx, "building the machine that finds them");
}

_Noreturn void pcrec_mark_finish_refuse(Ctx *cx, const PcrecMarkFinish *f, const char *why)
{
    if (pcrec_is_part(cx))
        pcrec_ctx_decline(cx, 0, "a part's moving groups have no finish: %s", why);
    pcrec_refuse_groups(cx, f->root, why);
}

void pcrec_mark_finish_attach(Ctx *cx, Ast *root)
{
    if (!pcrec_finisher_walks(&cx->job->fit) ||
        pcrec_fact_never_matches(cx) == PF_NEVER_MACHINE)
        return;
    PcrecMarkFinish *f = pcrec_arena_alloc(&cx->arena, sizeof *f);
    pcrec_mark_finish_build(cx, root, false, f);
    if (f->declined) pcrec_mark_finish_refuse(cx, f, f->declined);
    cx->job->finish = f;
}

/* ---- the listing ---- */

/* THE LISTING is the finish as text, one record a line on standard error, all
 * numbers but the keyword and complete: tests/captures/finish_replay.c walks a
 * match with it and nothing else. `finish-listing begin` and `end` bound it, or
 * one `finish-listing declined` line says why there is none. An attempt that
 * the compile gives up prints its own: the last one stands.
 *
 *   shape    classes, atoms, 1 if the last newline has a step of its own, the
 *            newline's class, groups, marks, states
 *   class    the class of each byte; atom: the context atom of each class
 *   group    g, then: 0 (never set) | 1 and its two ends, each 1 k (S + k) or
 *            2 k (E - k) | 2 and its place among the moving groups
 *   start    family (1: the retry after an empty match), 0 or 1 + the atom of
 *            the byte before S, state, record
 *   chain    its number, its parent, its last mark (2 * place, + 1 the close)
 *   state    its number, how a walk enters it (PCREC_FIN_*), then for each view
 *            its entries and whether it accepts
 *   step     state, cell (the class, or the class count for the last newline),
 *            target, record, and the entries of the source view the byte moves
 *   record   its number and its cells (PcrecOrigins)
 *
 * and then the same machine with registers (src/opt/mark_regs.h), merged:
 *
 *   registers  states, registers (one more is the spare), and the work of the slot
 *            analysis: slots times steps, slots looked at
 *   rstart   as `start`, with the list it runs
 *   ops      a list: its number, its operations of four cells (PCREC_MO_*)
 *   reading  its number, three cells a mark (PCREC_MV_*)
 *   rstate   its number, the reading a walk can stop with there or -1, its loop's
 *            list or -1, and the reading of each cell and of the text's end
 *   loop     its number and the cells its loop stays on
 *   rstep    state, cell, target, list */
static void list_group(int g, const PfGroupOffset *o, int place)
{
    switch ((PfGoValue)o->value) {
    case PF_GV_DEAD:
        fprintf(stderr, "group %d 0\n", g);
        return;
    case PF_GV_FIXED:
        fprintf(stderr, "group %d 1 %d %lld %d %lld\n", g, o->start.anchor,
                o->start.k, o->end.anchor, o->end.k);
        return;
    case PF_GV_TRACKED:
        fprintf(stderr, "group %d 2 %d\n", g, place);
        return;
    }
}

/* Tuple `i` of a table, as one line. */
static void list_cells(const char *key, int i, const int *cell, const int *off)
{
    fprintf(stderr, "%s %d", key, i);
    for (int k = off[i]; k < off[i + 1]; k++) fprintf(stderr, " %d", cell[k]);
    fputc('\n', stderr);
}

/* A step and the entries of its source's view that its byte moves. */
static void list_step(const Nfa *nfa, const Dfa *d, int s, int cell, int *place)
{
    if (d->st[s].tr[cell] < 0) return;   /* no line: the walk dies */
    fprintf(stderr, "step %d %d %d %d", s, cell, d->st[s].tr[cell], d->st[s].org[cell]);
    const int n = pcrec_fin_preset(nfa, d, s, cell, place);
    for (int i = 0; i < n; i++) fprintf(stderr, " %d", place[i]);
    fputc('\n', stderr);
}

/* The machine as built, with origins. */
static void list_finish(Ctx *cx, const Nfa *nfa, const Dfa *d,
                        const PcrecMarkFinish *f)
{
    const PcrecOrigins *o = d->org;
    fprintf(stderr, "finish-listing begin %s\n", f->site->name);
    fprintf(stderr, "shape %d %d %d %d %d %d %d\nclass", d->ncls, d->natoms,
            o->has_nl, o->nlcls, f->groups->ngroups, 2 * f->nmoving, d->n);
    for (int b = 0; b < 256; b++) fprintf(stderr, " %d", d->clsmap[b]);
    fprintf(stderr, "\natom");
    for (int c = 0; c < d->ncls; c++) fprintf(stderr, " %d", d->catom[c]);
    fputc('\n', stderr);
    for (int g = 1; g <= f->groups->ngroups; g++)
        list_group(g, &f->groups->g[g], f->marks[g] - 1);
    for (int fam = 0; fam < 2; fam++)
        for (int k = 0; k <= d->natoms; k++)
            if (o->start[fam][k] >= 0)
                fprintf(stderr, "start %d %d %d %d\n", fam, k, o->start[fam][k],
                        o->startrec[fam][k]);
    for (int k = 1; k < o->nchain; k++)
        fprintf(stderr, "chain %d %d %d\n", k, o->chain[2 * k], o->chain[2 * k + 1]);
    int *place = pcrec_arena_alloc(&cx->arena, (size_t)nfa->n * sizeof(int));
    for (int s = 0; s < d->n; s++) {
        if (o->entered[s] == PCREC_FIN_NEVER) continue;
        fprintf(stderr, "state %d %d", s, o->entered[s]);
        for (int w = 0; w < d->natoms + 2; w++) {
            const DView *v = pcrec_fin_view(d, s, w);
            fprintf(stderr, " %d %d", w == d->natoms + 1 ? 0 : v->nlist, v->accept != 0);
        }
        fputc('\n', stderr);
        for (int c = 0; o->entered[s] == PCREC_FIN_ROW && c < pcrec_dfa_ncell(d); c++)
            list_step(nfa, d, s, c, place);
    }
    for (int r = 1; r < o->nrec; r++) list_cells("record", r, o->rec, o->off);
}

/* The same machine with registers, merged. */
static void list_registers(const Dfa *d, const PcrecMarkRegs *r)
{
    const PcrecOrigins *o = d->org;
    const int ncell = pcrec_dfa_ncell(d);
    fprintf(stderr, "registers %d %d %lld %lld\n", d->n, r->nreg, r->slots, r->looked);
    for (int fam = 0; fam < 2; fam++)
        for (int k = 0; k <= d->natoms; k++)
            if (o->start[fam][k] >= 0)
                fprintf(stderr, "rstart %d %d %d %d\n", fam, k, o->start[fam][k],
                        r->startop[fam][k]);
    for (int l = 0; l < r->nlist; l++) list_cells("ops", l, r->op, r->opoff);
    for (int v = 0; v < r->nreading; v++) list_cells("reading", v, r->val, r->valoff);
    for (int s = 0; s < d->n; s++) {
        fprintf(stderr, "rstate %d %d %d", s, r->settled[s], r->loop[s]);
        for (int c = 0; c < d->ncls + 2; c++) fprintf(stderr, " %d", d->st[s].read[c]);
        fprintf(stderr, "\nloop %d", s);
        for (int c = 0; c < ncell; c++)
            if (r->incell[(size_t)s * (size_t)ncell + (size_t)c]) fprintf(stderr, " %d", c);
        fputc('\n', stderr);
        for (int c = 0; c < ncell; c++)
            if (d->st[s].tr[c] >= 0)
                fprintf(stderr, "rstep %d %d %d %d\n", s, c, d->st[s].tr[c],
                        pcrec_dfa_step_op(&d->st[s], c));
    }
    fprintf(stderr, "finish-listing end\n");
}

/* THE LISTING ONLY LOOKS: the compile goes on as if it had not been asked. The
 * attach builds into `Job.fdfa` again, which the build's entry resets (K283);
 * the element charge is given back here, since the attach pays it. */
void pcrec_mark_finish_listing(Ctx *cx, Ast *root)
{
    if (pcrec_is_part(cx)) return;   /* the whole pattern's compile lists it */
    const long long charged = cx->subset_elems;
    PcrecMarkFinish f;
    pcrec_mark_finish_build(cx, root, true, &f);
    if (f.declined)
        fprintf(stderr, "finish-listing declined %s\n", f.declined);
    else
        list_registers(&cx->job->fdfa, &f.regs);
    cx->subset_elems = charged;
}
