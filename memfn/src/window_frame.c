/* SPDX-License-Identifier: 0BSD
 * Provenance: original pcrec-memory-functions text (memfn/PROVENANCE.md).
 *
 * memfn/src/window_frame.c — TABLE E, T-FRAME, the frame (window_site.md §2.6; span_pick 1e), and its searchers: wf_plan_site, wf_prepare, wf_frame_name, wf_tables_check.
 */
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "kit.h"
#include "window.h"

/* ---- TABLE E, T-FRAME: the frame (window_site.md §2.6; span_pick 1e) ----- */


typedef struct {
    const wf_dec         *d;
    struct wf_plan       *w;
    const mf_hooks       *def;
    unsigned              gphases;
    wf_legacy            *L;        /* the translation's storage, wf_prepare's */
    const wf_fx          *fx;       /* E-find's setup                          */
} wf_ex;

/* E-func / E-stmt hold where the plan translates with its own semantics
 * (legacy_ok) AND today's rows serve the translation in this frame (the
 * composer's walk, the finder's routed pick included, asked quietly): a
 * frame today's PF rows never meet (ON_MISS, AT_N, a NOP that does not
 * leave, ...) is E-find's or E-generic's. A REPORT site is never translated:
 * the composer refuses REPORT stated in terms (compose.c select_arm). */
static int e_legacy_holds(const void *x)
{
    const wf_ex *e = x;
    unsigned eb;
    if (e->d->s->site_kind == MF_SK_REPORT || !legacy_ok(e->d, e->w, &eb)) return 0;
    translate(e->d, e->w, eb, e->L);
    return kit_legacy_serves(e->d->art, &e->L->site, e->def, e->gphases);
}

/* E-func's and E-stmt's predicates state the frame their contracts key
 * (ct_e_func, ct_e_stmt below: form, handoff, and for E-func the expression
 * floor), so the gate never has to move a selection off one of them (N2's
 * zero rule: a row whose predicate holds wider than its contract is the
 * defect; K229). An unstated `wfloor` is not declined (no row uses it).
 * E-find and E-generic below state theirs too: E-find's frame, and for both
 * that no `moved` hook is stated. */
static int e_func_holds(const void *x)
{
    const mf_site *s = ((const wf_ex *)x)->d->s;
    return s->form == MF_FORM_FUNC && s->handoff == MF_H_RETURN
           && s->wfloor != MF_WFLOOR_EXPR && e_legacy_holds(x);
}

static int e_stmt_holds(const void *x)
{
    const mf_site *s = ((const wf_ex *)x)->d->s;
    return s->form == MF_FORM_STMT && (s->handoff == MF_H_ASSIGN || s->handoff == MF_H_ON_MISS)
           && e_legacy_holds(x);
}

/* No `moved` hook is stated: E-find's and the floor's texts cannot tell a
 * moved candidate from an unmoved one, so their contracts decline one. */
static int unmoved(const wf_ex *e)
{
    return !e->def || !e->def->moved;
}

/* E-FIND (D172 S3; the kit manager's R1 ruling): the family's own
 * find-then-verify text on the floor's candidate loop, wherever the frame
 * is STMT/ASSIGN (its contract) and its setup renders the plan: a STOP
 * (Table A chose one, its set short of every byte) whose find T-FIND decides
 * (D-hors's skip included) and one of B's renderer rows renders
 * (wf_find_decide). Keyed on no consumer kind: REPORT reaches it because
 * the legacy rows exclude REPORT, every other site only where no legacy
 * row serves its plan. */
static int e_find_holds(const void *x)
{
    const wf_ex *e = x;
    const mf_site *s = e->d->s;
    return s->form == MF_FORM_STMT && s->handoff == MF_H_ASSIGN && unmoved(e)
           && (e->fx->holds || e->fx->refused);
}

/* E-generic, the floor, serves every frame and plan but a REPORT site's:
 * there the floor's byte loop is COV, R-27's 10x loss to the default build
 * on literal cells, so a REPORT site E-find does not render (its deny
 * `window-search`, a frame E-find does not serve) is REFUSED, and the host keeps
 * its default (pcrec's C13 declines `cover`; window_site.md §5.2's deny row,
 * the kit manager's R2 ruling). */
static int e_generic_holds(const void *x)
{
    const wf_ex *e = x;
    return e->d->s->site_kind != MF_SK_REPORT && unmoved(e);
}

static const gate_use use_e_none[] = { { MF_ANY, MF_ANY, MF_PH_DEFINE, 0, GATE_ALWAYS } };
#define WF_CT_E(name, row, forms, handoffs, floors) \
    static const gate_contract name = { "wfE", row, NU(use_e_none), { \
        WF_SERVES_REST [FLD_moved] = MF_ANY, \
        [FLD_alts] = MF_ANY, [FLD_entry] = MF_ANY, [FLD_span_start] = MF_ANY, \
        [FLD_core] = MF_ANY, [FLD_verify] = MF_ANY, [FLD_toffer] = MF_ANY, \
        [FLD_form] = (forms), [FLD_handoff] = (handoffs), [FLD_wfloor] = (floors), \
    } };
/* E-func: FUNC/RETURN with no expression floor (today's `static inline
   size_t`, D155's seam); E-stmt: STMT/ASSIGN or ON_MISS (today's PF block).
   The legacy row they hand the plan to states its own contract over the
   hooks (miss n, identifiers, ...) and the composer's walk declines it where
   it does not serve them, down to the generic row. */
WF_CT_E(ct_e_func, "E-func", CM(FUNC), CM(RETURN), CM(W_SUBJECT))
WF_CT_E(ct_e_stmt, "E-stmt", CM(STMT), CM(ASSIGN) | CM(ON_MISS), MF_ANY)

/* E-find's and the floor's contracts are their arms' (window_find.c, window_floor.c). */

/* (the rows' ids: kit.h's wf_frame_row) */
/* THE ORDER (the kit manager's R1 ruling): the legacy rows first, so every
 * site the legacy translation serves keeps today's bytes; E-find before the
 * floor, so S3's movers are exactly the sites the legacy rows decline that
 * reach E-find: REPORT (which they exclude) and, inside E-find, D-hors. */
static const struct {
    int (*holds)(const void *x);
    const gate_contract *ct;
    const char *opt;            /* its options.def deny, or NULL            */
} wf_erows[] = {
    [E_FUNC]    = { e_func_holds,    &ct_e_func,   NULL },
    [E_STMT]    = { e_stmt_holds,    &ct_e_stmt,   NULL },
    [E_FIND]    = { e_find_holds,    &wf_find_ct,  WF_FIND_ID },
    [E_GENERIC] = { e_generic_holds, &wf_floor_ct, NULL },
};
#define WF_NEROWS (sizeof wf_erows / sizeof wf_erows[0])
_Static_assert(WF_NEROWS == E_GENERIC + 1, "every T-FRAME row is declared (wf_frame_row)");

static const gate_contract *e_ct(size_t i) { return wf_erows[i].ct; }
static int e_holds(size_t i, const void *x) { return wf_erows[i].holds(x); }
static const char *e_opt(size_t i) { return wf_erows[i].opt; }
static const kit_table wf_etable = { "wfE", WF_NEROWS, e_ct, NULL, NULL, e_holds, e_opt };


/* T-FRAME row `f`'s name (kit.h): Table E's ids. */
const char *wf_frame_name(wf_frame_row f)
{
    static const char *const names[] = { [E_FUNC] = "E-func", [E_STMT] = "E-stmt",
                                         [E_FIND] = "E-find", [E_GENERIC] = "E-generic" };
    return names[f];
}

/* THE TABLES' SELF-CHECK (kit.h; refused at mf_art_begin): what no
 * initializer states. (1) Every Table E row has its predicate and contract
 * (a designated hole would be a NULL row), and so does every span form row
 * (with its form), and a span form row renders V's text iff it has V's
 * define (the column's one reading). (2) An E-find search renderer
 * row with a predicate has, below it, a row with its frame and keys and
 * none: the renderable set asks the table over the SITE (T-FIND's gate,
 * before any plan exists, ren_x's `b` NULL, where a predicate over the plan
 * answers 0) and E-find's composition over the plan, so the pick is
 * rendered whichever way the predicate goes and the two askers cannot
 * disagree (R-62, walk_table.md; it lifts review 2026-11-09 r1 s30a F3's
 * "no predicate"). (3) A fused row's key is
 * REN_PICK of its declared search, so the lookup and Table S read one pick. */
const char *wf_tables_check(void)
{
    const char *e;
    for (size_t i = 0; i < WF_NEROWS; i++)
        if (!wf_erows[i].holds || !wf_erows[i].ct) return "a Table E row is a hole";
    if ((e = wf_span_check())) return e;
    return wf_ren_check();
}

/* The room for wf_prepare's refusal: its REPORT text is 176 bytes and its
 * frame text a 34-byte head before gate_describe's description, which
 * truncates to the room left. UNMEASURED DEFAULT: ample, not derived (no
 * shared bound exists; compose.c's own buffers are 200). */
enum { WF_WHY_MAX = 320 };

/* Room from allocator `al` for a refusal of wf_plan_site's, into *why
 * ("out of memory" where none is left): NULL then. */
static char *why_room(mf_arena *al, const char **why)
{
    char *buf = al->alloc(al->u, WF_WHY_MAX);
    *why = buf ? buf : "out of memory";
    return buf;
}

/* THE PLAN FUNCTION (plan_frame.md §4.1): a window site's decision (its
 * first half, `decide`, which mf_wdecide reads alone) and, under the
 * define's hooks, WHAT THE DEFINE RENDERS: T-FRAME's row (Table E, into
 * *erow), on E-find T-FIND's row and pick with the fused or search
 * renderer row (wf_find_decide), and on a composing frame (E-find,
 * E-generic) the skeleton row, Table S's stream with its stream renderer
 * row and the check renderer row, each stored in `w`, where the define
 * renders from it. 0; -1 with *why where no Table E row serves the frame,
 * a piece has no row on it, Table S's row on it refuses (ST-none, or the
 * ST-many T-FIND's walk refused: raised here, only where Table E answers
 * E-find, so a site another frame renders keeps it), or out of memory.
 * Everything it allocates comes from `al` (plan_frame.md §2.2
 * "Allocation"): the define passes the art's arena, mf_wdecide a heap
 * allocator it frees before it returns, so a phase-1 ask grows no arena. */
int wf_plan_site(const mf_art *art, mf_arena *al, const mf_site *s,
                        const mf_hooks *def, unsigned gphases, int quiet, wf_dec *d,
                        struct wf_plan *w, wf_legacy *L, wf_fx *fx, size_t *erow,
                        const char **why)
{
    if (decide(art, s, quiet, al, d) || plan_of(d, def, al, w)) { *why = "out of memory"; return -1; }
    fx->fn = NULL;
    if (wf_find_decide(art, al, d, w, def, 1, fx)) { *why = "out of memory"; return -1; }
    wf_facts f = { s, d->a[d->ch].alt };
    gate_in in = { .s = s, .h = def, .wf = &f };
    gate_tctx tc = { art, "wfE", art->nsites + 1, MF_PH_DEFINE, &in, 0, quiet, 0, NULL };
    gate_verdict v = { 0, 0 };
    wf_ex e = { d, w, def, gphases, L, fx };
    size_t r = kit_walk(&wf_etable, 0, &in, gphases, 0, &e, &tc, &v);
    *erow = r;
    if (r >= WF_NEROWS) {
        /* no row: a REPORT site E-find does not render (E-generic declines
           REPORT), or a frame only a contract leaves with none (a stated
           `moved`, an unstated hook a row uses) */
        char *buf = why_room(al, why);
        if (!buf) return -1;
        if (s->site_kind == MF_SK_REPORT && !(v.r1 | v.r2))
            snprintf(buf, WF_WHY_MAX, "no Table E row serves this REPORT site: E-find does "
                     "not render it (denied `" WF_FIND_ID "`, no stop, or no FIND form) and "
                     "the floor serves no REPORT site (the kit manager's R2 ruling)");
        else {
            snprintf(buf, WF_WHY_MAX, "no Table E row serves this frame: ");
            gate_describe(buf + strlen(buf), WF_WHY_MAX - strlen(buf), &v, &in);
        }
        return -1;
    }
    /* the define records E-find's selection (T-FIND's walk, traced) */
    if (r == E_FIND && !quiet && wf_find_decide(art, al, d, w, def, 0, fx)) {
        *why = "out of memory";
        return -1;
    }
    if (r != E_FIND && r != E_GENERIC) return 0;
    /* the composing frame's pieces (§2.5.4): its skeleton; the stream Table
       S answers for the search (the floor has none; a refused pick is asked
       too, and Table S's row refuses it) and its stream row; the check row.
       A fused row renders its triple whole: Table S holds its declared
       stream to its search, and it has no stream or check row */
    const ren_fused_row *fu = r == E_FIND ? fx->fused : NULL;
    fd_form search = r != E_FIND ? WF_NO_SEARCH : fu ? fu->search : fx->pick;
    const char *swhy = wf_ren_pieces(w, (wf_frame_row)r, fu, search);
    const char *frame = wf_frame_name((wf_frame_row)r);
    if (swhy) {
        char *buf = why_room(al, why);
        if (!buf) return -1;
        snprintf(buf, WF_WHY_MAX, "%s: %s", frame, swhy);
        return -1;
    }
    const char *none = !w->skel ? "skeleton"
                     : r == E_FIND && !fu && !fx->srch ? "search"
                     : !fu && !w->strm ? "stream" : !fu && !w->chk ? "check" : NULL;
    if (none) {
        char *buf = why_room(al, why);
        if (!buf) return -1;
        snprintf(buf, WF_WHY_MAX, "%s has no %s renderer row", frame, none);
        return -1;
    }
    if (r == E_FIND && wf_find_prepare(al, d, w, fx, !quiet, gphases)) {
        *why = "out of memory";
        return -1;
    }
    /* the floor's libc bound is its pieces' too, and its stretch list (skip
       -1) is the same enumerator's (E-find's: wf_find_prepare) */
    if (r == E_GENERIC) {
        w->libc = pieces_libc(w);
        w->includes = w->libc ? MF_INC_STRING_H : 0;
        if (wf_stretches(al, d, w, gphases, quiet)) {
            *why = "out of memory";
            return -1;
        }
    }
    return 0;
}

/* PHASE 2's selection for a window site: the plan function, then the
 * define's inputs from it (kit.h): the path id, and the plan (E-find,
 * E-generic) or the legacy translation (E-func, E-stmt). */
int wf_prepare(const mf_art *art, const mf_site *s, const mf_hooks *def,
               unsigned gphases, int quiet, const mf_site **legacy,
               const struct wf_plan **plan, const char **path, const char **why)
{
    *legacy = NULL;
    *plan = NULL;
    *path = NULL;
    *why = NULL;
    wf_dec *d = art->a->alloc(art->a->u, sizeof *d);
    struct wf_plan *w = art->a->alloc(art->a->u, sizeof *w);
    char *pid = art->a->alloc(art->a->u, sizeof d->path);
    /* the legacy translation (~5 KB) is the art's too, not a stack local of
       e_legacy_holds (R-28); every translate() rewrites it whole */
    wf_legacy *L = art->a->alloc(art->a->u, sizeof *L);
    wf_fx *fx = art->a->alloc(art->a->u, sizeof *fx);
    if (!d || !w || !pid || !L || !fx) { *why = "out of memory"; return -1; }
    size_t r;
    if (wf_plan_site(art, art->a, s, def, gphases, quiet, d, w, L, fx, &r, why)) return -1;
    snprintf(pid, sizeof d->path, "%s%s", d->path,
             r == E_FIND && fx->srch ? fx->srch->path : "");
    *path = pid;
    if (r == E_FIND || r == E_GENERIC) {
        *plan = w;
        return 0;
    }
    unsigned eb;
    legacy_ok(d, w, &eb);
    translate(d, w, eb, L);
    *legacy = &L->site;
    return 0;
}
