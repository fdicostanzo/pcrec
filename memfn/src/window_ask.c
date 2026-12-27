/* SPDX-License-Identifier: 0BSD
 * Provenance: original pcrec-memory-functions text (memfn/PROVENANCE.md).
 *
 * memfn/src/window_ask.c — THE FRAMED ASK (plan_frame.md §2.2-§2.3): mf_wdecide (memfn.h) and its MF_TRACE agreement wf_agree.
 */
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "kit.h"
#include "window.h"

/* ---- THE FRAMED ASK (plan_frame.md §2.2-§2.3, unit 3.0b) -----------------
 *
 * A phase-1 ask with `call` DEFINE or EMIT answers, beside the decision,
 * THE FRAME PART: what the define of the same site, hooks and call renders
 * (T-FRAME's row, T-FIND's deciding row, the triple's search and stream, how
 * the pieces are joined, and the check's test kinds). The plan function
 * computes it (wf_frame_of); the define's own record answers it again from
 * what the define STORED (wf_agree, MF_TRACE), never through the plan
 * function, so a frame-part fault that moves no text is still seen. */

/* T-FIND's picks as the reply's search piece (mf_wsearch): the built picks;
 * every other pick renders no search, NONE. */
static const uint8_t wf_wsearch[] = {
    [FF_LIBC] = MF_WSEARCH_LIBC, [FF_LIBC_BACK] = MF_WSEARCH_LIBC_BACK,
    [FF_WALK] = MF_WSEARCH_WALK, [FF_PAIR] = MF_WSEARCH_PAIR, [FF_HORS] = MF_WSEARCH_HORS,
    [FF_MFIND] = MF_WSEARCH_NONE, /* the inline one-member finder renders no search piece */
};
/* Sized by its own initializers (the last designated form + 1) and held to
 * the enum's count FF__COUNT, as finder.c's ff_name is: a form added after
 * FF_MFIND and not declared here fails the assert, never answered NONE by
 * the bounds test (review r6 CHECKS-A1). */
_Static_assert(sizeof wf_wsearch / sizeof wf_wsearch[0] == FF__COUNT,
               "wf_wsearch declares every fd_form");

/* The reply's search piece for pick `f`. */
static uint8_t wsearch_of(fd_form f)
{
    return (unsigned)f < sizeof wf_wsearch / sizeof wf_wsearch[0] ? wf_wsearch[f] : MF_WSEARCH_NONE;
}

/* The reply's candidate stream (mf_wstream) for a stream row's key or a
 * fused row's declared stream (WF_ST_*, one bit). */
static uint8_t wstream_of(unsigned st)
{
    return st == WF_ST_SHIFT ? MF_WSTREAM_SHIFT : st == WF_ST_MASK ? MF_WSTREAM_MASK
         : st == WF_ST_RESTART ? MF_WSTREAM_RESTART : MF_WSTREAM_NONE;
}

/* THE FRAME PART as the plan function answers it: T-FRAME's row, T-FIND's
 * deciding row, the search and stream pieces, the join, and the check's
 * test kind per plan position (aligned with the decision's plan[]) and at
 * the stop. */
typedef struct {
    wf_frame_row erow;
    const char  *method;
    uint8_t      search, stream, fused;
    uint8_t     *plan_test;     /* the decision's np entries (the caller's
                                   allocation, kept by wf_frame_of)         */
    uint8_t      stop_test;
    const arm   *ren;       /* the row whose use renders the site (the
                               family's, or E-func/E-stmt's composer arm) */
} wf_fpart;

/* The test kind of tested position `k` of plan `w`: TABLE where the define's
 * hooks took the covering span's offered table (C-table) and the text tests
 * the position alone; OWN otherwise, a position inside a C-run compare
 * included (one compare of the stretch's bytes reads no table; d27fix F4:
 * the reply follows the text). */
static uint8_t test_of(const struct wf_plan *w, unsigned k)
{
    return w->table[k] && w->grp[k] < 0 ? MF_WTEST_TABLE : MF_WTEST_OWN;
}

/* The composing frames' check test kinds into `fp` (E-find's composed rows,
 * E-generic): per plan position, the define's entry at the same OFFSET
 * (`w->off[]` lists the stop too, so its indices are not plan[]'s), and on
 * E-find the stop's, by C-table alone (the find tests the stop, not a run
 * compare it may share). */
static void plan_tests(const wf_dec *d, const struct wf_plan *w, int stop, wf_fpart *fp)
{
    for (unsigned i = 0; i < d->np; i++)
        for (unsigned k = 0; k < w->n; k++)
            if (w->off[k] == d->poff[i]) fp->plan_test[i] = test_of(w, k);
    if (stop && w->stop_ix >= 0)
        fp->stop_test = w->table[w->stop_ix] ? MF_WTEST_TABLE : MF_WTEST_OWN;
}

/* The plan function's FRAME PART for Table E's row `r` over decision `d`,
 * plan `w`, E-find's setup `fx` and the legacy translation `L` (E-func,
 * E-stmt: the composer's arm walk over it, asked quietly, as the define
 * walks it). 0, or -1 where the define would refuse the translated site. */
static int wf_frame_of(const mf_art *art, const mf_hooks *def, unsigned gphases, size_t r,
                       const wf_dec *d, const struct wf_plan *w, const wf_fx *fx,
                       const wf_legacy *L, wf_fpart *fp)
{
    uint8_t *pt = fp->plan_test;
    memset(fp, 0, sizeof *fp);
    fp->plan_test = pt;
    if (d->np) memset(pt, 0, d->np);
    fp->erow = (wf_frame_row)r;
    fp->method = "";
    fp->ren = w->row;
    if (r == E_FIND && fx->fused) {
        fp->method = fx->brow;
        fp->fused = MF_WFUSED_FN;
        fp->search = wsearch_of(fx->fused->search);
        fp->stream = wstream_of(fx->fused->stream);
        return 0;
    }
    if (r == E_FIND || r == E_GENERIC) {
        if (r == E_FIND) fp->method = fx->brow;
        fp->fused = MF_WFUSED_NO;
        fp->search = r == E_FIND ? wsearch_of(fx->pick) : MF_WSEARCH_NONE;
        fp->stream = wstream_of(w->strm->k.keys);
        plan_tests(d, w, r == E_FIND, fp);
        return 0;
    }
    const char *rid = NULL;
    const arm *a = kit_legacy_arm(art, &L->site, def, gphases, &rid);
    if (!a) return -1;
    fp->ren = a;
    fp->fused = MF_WFUSED_ARM;
    if (r == E_FUNC && a == &ofsskip_arm) {
        fd_form pick;
        ofs_fn_serves(art, &L->site, def, &L->site.pred, &pick);
        fp->fused = MF_WFUSED_FN;
        fp->search = wsearch_of(pick);
        fp->stream = wstream_of(wf_legacy_stream(E_FUNC));
    } else if (r == E_STMT && wf_arm_pick(a) != FF_UNSTATED) {
        fp->method = rid ? rid : "";
        fp->fused = MF_WFUSED_NO;
        fp->search = wsearch_of(wf_arm_pick(a));
        fp->stream = wstream_of(wf_legacy_stream(E_STMT));
    }
    return 0;
}

/* The reply's FRAME PART from `fp` (`out`'s decision group already
 * written): framed 1, the ids spelled, the pieces copied, plan_test into the
 * caller's `rows` (nplan entries). The caller has checked rows_hold, framed. */
static void reply_frame(const wf_fpart *fp, mf_wreply *out, const mf_rows *rows)
{
    out->framed = 1;
    snprintf(out->frame_row, sizeof out->frame_row, "%s", wf_frame_name(fp->erow));
    snprintf(out->method, sizeof out->method, "%s", fp->method ? fp->method : "");
    out->search = fp->search;
    out->stream = fp->stream;
    out->fused = fp->fused;
    if (out->nplan) memcpy(rows->plan_test, fp->plan_test, out->nplan);
    out->plan_test = rows->plan_test;
    out->stop_test = fp->stop_test;
}

/* mf_wdecide's ALLOCATOR: C-heap blocks chained from `head`, each freed by
 * wd_free before the ask returns (the ask is pure: it grows no arena).
 * `oom` is set by the first block the heap refuses and never cleared: the
 * ask then answers MF_NOMEM (R-59, K222), whatever the code it handed the
 * NULL to concluded from it, so a refused block is never read as "no form
 * applies". */
typedef struct wd_blk {
    struct wd_blk *next;
    max_align_t    data[];
} wd_blk;
typedef struct {
    wd_blk *head;
    int     oom;
} wd_heap;

/* A zeroed block of `n` bytes on the C heap, chained for wd_free; NULL with
 * `oom` set where the heap refuses it. */
static void *wd_alloc(void *u, size_t n)
{
    wd_heap *hp = u;
    wd_blk *b = calloc(1, sizeof *b + n);
    if (!b) {
        hp->oom = 1;
        return NULL;
    }
    b->next = hp->head;
    hp->head = b;
    return b->data;
}

/* Frees every block wd_alloc chained on `hp`. */
static void wd_free(wd_heap *hp)
{
    wd_blk *b = hp->head;
    while (b) {
        wd_blk *n = b->next;
        free(b);
        b = n;
    }
    hp->head = NULL;
}

/* The rows whose use refuses a NOP ASSIGN that declares its result
 * (kit_nop_decl): the family's statement frame (wf_frame: E-find, the
 * floor) and the generic row's (stmt_value). */
static const arm *const nop_decl_rows[] = { &wf_find_arm, &wf_floor_arm, &generic_arm };

/* 1 iff the use of a site rendered by `ren` under the one-call hooks `h`
 * refuses at its own text (mf_emit's use half), beyond the gate's re-check
 * the walk under DEFINE|USE already applied: a NOP ASSIGN declaring its
 * result on a row that refuses one. */
static int emit_use_refused(const arm *ren, const mf_site *s, const mf_hooks *h)
{
    if (!kit_nop_decl(s, h)) return 0;
    for (size_t i = 0; i < sizeof nop_decl_rows / sizeof *nop_decl_rows; i++)
        if (ren == nop_decl_rows[i]) return 1;
    return 0;
}

/* 1 iff mf_define would refuse window site `s` before its selection: an
 * unstated target, a policy bit outside the kit's named set, a part or frame
 * statement the family does not describe (window_route's checks), or denies
 * that are not the art's. */
static int framed_refused(const mf_art *art, const mf_site *s)
{
    return !art->target || (s->policy & ~(uint32_t)MF_P_KIT_NAMED) ||
           wf_parts_check(s) || wf_check(s, 1) || s->denies != art->denies;
}

/* The FRAMED ask's body (`gphases` the define's: DEFINE, or DEFINE|USE for
 * EMIT): the plan function over `def` on the heap allocator, then the reply,
 * decision group and frame part. 0, or -1 where the define would refuse, or
 * under `use` (an EMIT ask) where mf_emit's use half would: a `decl_point` 1
 * site (mf_emit places no mf_locals before its use) or emit_use_refused; or
 * MF_NOMEM where the heap refused a block (first: no reply is written then).
 * The agreement asks with `use` 0: it holds the define's half. */
static int wdecide_framed(const mf_art *art, const mf_site *site, const mf_hooks *def,
                          unsigned gphases, int use, mf_wreply *out, const mf_rows *rows)
{
    if (framed_refused(art, site)) return -1;
    if (use && site->decl_point) return -1;
    wd_heap hp = { NULL, 0 };
    mf_arena heap = { &hp, wd_alloc };
    wf_dec *d = wd_alloc(&hp, sizeof *d);
    struct wf_plan *w = wd_alloc(&hp, sizeof *w);
    wf_legacy *L = wd_alloc(&hp, sizeof *L);
    wf_fx *fx = wd_alloc(&hp, sizeof *fx);
    wf_fpart *fp = wd_alloc(&hp, sizeof *fp);
    size_t r;
    const char *why;
    int rc = -1;
    if (d && w && L && fx && fp &&
        !wf_plan_site(art, &heap, site, def, gphases, 1, d, w, L, fx, &r, &why)) {
        unsigned eb;
        fp->plan_test = wd_alloc(&hp, (size_t)d->np + 1);  /* the decision's np */
        /* the translation the define renders E-func/E-stmt from (wf_prepare) */
        if (r == E_FUNC || r == E_STMT) {
            legacy_ok(d, w, &eb);
            translate(d, w, eb, L);
        }
        /* every refusal first, then the writes, as statements (review r27
           SEAM-1/HOUSE-1): a refused ask writes nothing to `rows` */
        int ok = fp->plan_test && !wf_frame_of(art, def, gphases, r, d, w, fx, L, fp);
        if (ok && use && emit_use_refused(fp->ren, site, def)) ok = 0;
        /* `!art->err[0]`: UNREACHED by a sound site (review r28 R28-3,
           recorded by lane forms): wf_plan_site sets the art's error only on
           a kit invariant failure (run_bytes' unspelled position, run_rank's
           non-strict tie row, the pinned rank's first position), each a
           fenced defect no stated input reaches; a witness needs a planted
           defect beside the conjunct's own plant */
        if (ok && !hp.oom && !art->err[0] && rows_hold(d, rows, 1)) {
            reply_of(d, out, rows);
            reply_frame(fp, out, rows);
            rc = 0;
        }
    }
    wd_free(&hp);
    /* R-59: a refused block is the answer, ahead of whatever the plan made
       of its NULL (no reply was written: the test above) */
    if (hp.oom) {
        memset(out, 0, sizeof *out);
        return MF_NOMEM;
    }
    /* the fenced defect path (§2.2 Purity) set the art's error: the define
       refuses there, so the ask does too, never 0 with the error set */
    if (art->err[0]) {
        memset(out, 0, sizeof *out);
        rc = -1;
    }
    return rc;
}

/* -1 where `call` is UNSTATED or unknown, the art has failed, the site is
 * not a window site the family reads, or a framed ask's define would refuse
 * it; MF_NOMEM where a heap allocation is refused (R-28 put the working
 * state there; R-59 gave its failure its own answer): pcrec turns -1 into
 * pcrec_ctx_fail and MF_NOMEM into pcrec_ctx_nomem, so neither is read as
 * a reply. */
int mf_wdecide(const mf_art *art, const mf_site *site, const mf_hooks *def, uint8_t call,
               mf_wreply *out, mf_rows *rows)
{
    memset(out, 0, sizeof *out);
    if (call == MF_WCALL_UNSTATED || call > MF_WCALL_EMIT) return -1;
    if (art->err[0] || site->abi != MF_SITE_ABI || !site->nalt) return -1;
    if (call != MF_WCALL_NONE)
        return wdecide_framed(art, site, def,
                              call == MF_WCALL_EMIT ? MF_PH_DEFINE | MF_PH_USE : MF_PH_DEFINE,
                              call == MF_WCALL_EMIT, out, rows);
    /* NONE: the decision reads no frame fact (§0), so only the window facts
       are held, and `def` is not read */
    if (wf_check(site, 0)) return -1;
    /* the decision and its working state live on the heap (R-28: a stack
       frame above 4 KB is a kit defect); the ask is pure, so not the art's
       arena; a refused allocation is -1 */
    wd_heap hp = { NULL, 0 };
    mf_arena heap = { &hp, wd_alloc };
    wf_dec *d = wd_alloc(&hp, sizeof *d);
    int rc = -1;
    if (d && !decide(art, site, 1, &heap, d) && !hp.oom && rows_hold(d, rows, 0)) {
        reply_of(d, out, rows);
        rc = 0;
    }
    wd_free(&hp);
    if (hp.oom) {                       /* R-59, as the framed body */
        memset(out, 0, sizeof *out);
        return MF_NOMEM;
    }
    return rc;
}

#ifdef MF_TRACE
/* The reply members by offset, for naming the first one two replies differ
 * at (the agreement's refusal; a NONE reply's frame part is zero). */
/* A member's KIND (the deep-compare rule, r45_reply.md §5 (a)): a value
 * compared by its bytes, or a COUNTED LIST (`elem` bytes per entry, nplan
 * entries) compared over the count, its pointer never compared. */
#define WR_M(m) { #m, offsetof(mf_wreply, m), sizeof ((mf_wreply *)0)->m, 0 }
#define WR_L(m) { #m, offsetof(mf_wreply, m), sizeof ((mf_wreply *)0)->m, \
                  sizeof *((mf_wreply *)0)->m }
static const struct { const char *name; size_t off, size, elem; } wr_members[] = {
    WR_M(alt), WR_M(reseed), WR_M(has_stop), WR_M(stop), WR_M(stop_set), WR_M(nplan),
    WR_L(plan), WR_L(plan_term), WR_M(pinned), WR_M(run_stated), WR_M(run_member),
    WR_M(run_lo), WR_M(run_len), WR_M(path), WR_M(framed), WR_M(frame_row), WR_M(method),
    WR_M(search), WR_M(stream), WR_M(fused), WR_L(plan_test), WR_M(stop_test),
};
#undef WR_M
#undef WR_L

/* The name of the first member at which `a` and `b` differ ("padding"
 * where only padding does). A list member differs where the counts differ
 * or an entry below the count does (two NULL lists agree; one NULL list
 * differs from a held one at a nonzero count). */
static const char *wr_first_diff(const mf_wreply *a, const mf_wreply *b)
{
    for (size_t i = 0; i < sizeof wr_members / sizeof *wr_members; i++) {
        const char *pa = (const char *)a + wr_members[i].off;
        const char *pb = (const char *)b + wr_members[i].off;
        if (!wr_members[i].elem) {
            if (memcmp(pa, pb, wr_members[i].size)) return wr_members[i].name;
            continue;
        }
        const void *la, *lb;
        memcpy(&la, pa, sizeof la);
        memcpy(&lb, pb, sizeof lb);
        if (a->nplan != b->nplan) return wr_members[i].name;
        if (!a->nplan) continue;
        if (la != lb && (!la || !lb || memcmp(la, lb, a->nplan * wr_members[i].elem)))
            return wr_members[i].name;
    }
    mf_wreply x = *a, y = *b;           /* the padding, pointers set aside */
    x.plan = y.plan = NULL;
    x.plan_term = y.plan_term = NULL;
    x.plan_test = y.plan_test = NULL;
    return memcmp(&x, &y, sizeof x) ? "padding" : NULL;
}

/* THE AGREEMENT (MF_TRACE; plan_frame.md §4.1 "The agreement's two
 * halves"): window site `ws`, just defined as record `r` under the hooks
 * `def` and the define's phases `gphases`, re-asked through mf_wdecide's
 * framed body with those phases (its define half: mf_emit's use half
 * refuses after this, at its own text), equals byte for byte a reply whose
 * DECISION GROUP is re-derived (`decide` on `ws`) and whose FRAME PART is read off what the
 * define STORED (`r`'s plan, arm, finder row and BODY row; the field map),
 * never through the plan function. NULL, or the first reply member that
 * differs (a static name; "the framed ask's refusal" where the re-ask
 * refuses); `*nomem` is set where the heap refused this check's storage or
 * the re-ask answered MF_NOMEM (R-59): no comparison was made, and the
 * define reports out of memory, not a disagreement. */
const char *wf_agree(const mf_art *art, const mf_site *ws, const mf_hooks *def,
                     unsigned gphases, const site_rec *r, int *nomem)
{
    *nomem = 0;
    mf_wreply asked, held;
    memset(&asked, 0, sizeof asked);
    /* each holder its OWN plan storage (r45_reply.md §5), freed with `d` */
    uint32_t cap = wf_stated_offsets(ws);
    mf_rows ra = { NULL, 0, calloc(cap + 1, sizeof (int32_t)), calloc(cap + 1, sizeof (uint16_t)),
                   calloc(cap + 1, 1), cap };
    mf_rows rh = { NULL, 0, calloc(cap + 1, sizeof (int32_t)), calloc(cap + 1, sizeof (uint16_t)),
                   calloc(cap + 1, 1), cap };
    const char *res = NULL;
    wf_dec *d = NULL;
    wd_heap hp = { NULL, 0 };
    mf_arena heap = { &hp, wd_alloc };
    if (!ra.plan || !ra.plan_term || !ra.plan_test || !rh.plan || !rh.plan_term ||
        !rh.plan_test) {
        *nomem = 1;
        res = "(out of memory)";
        goto out;
    }
    int asked_rc = wdecide_framed(art, ws, def, gphases, 0, &asked, &ra);
    if (asked_rc) {
        *nomem = asked_rc == MF_NOMEM;
        res = *nomem ? "(out of memory)" : "the framed ask's refusal";
        goto out;
    }
    d = wd_alloc(&hp, sizeof *d);
    if (!d || decide(art, ws, 1, &heap, d) || hp.oom) {
        *nomem = !d || hp.oom;
        res = *nomem ? "(out of memory)" : "the held reply's decision refused";
        goto out;
    }
    if (!rows_hold(d, &rh, 1)) { res = "(the held reply's storage)"; goto out; }
    reply_of(d, &held, &rh);
    const struct wf_plan *w = r->wplan;
    wf_frame_row erow = w ? (w->row == &wf_find_arm ? E_FIND : E_GENERIC)
                          : r->site.form == MF_FORM_FUNC ? E_FUNC : E_STMT;
    held.framed = 1;
    snprintf(held.frame_row, sizeof held.frame_row, "%s", wf_frame_name(erow));
    if (w && w->fused) {                        /* E-find, B-fn */
        snprintf(held.method, sizeof held.method, "%s", w->brow ? w->brow : "");
        held.fused = MF_WFUSED_FN;
        held.search = wsearch_of(w->fused->search);
        held.stream = wstream_of(w->fused->stream);
    } else if (w) {                             /* E-find composed, E-generic */
        if (erow == E_FIND) snprintf(held.method, sizeof held.method, "%s", w->brow ? w->brow : "");
        held.fused = MF_WFUSED_NO;
        held.search = erow == E_FIND ? wsearch_of(w->pick) : MF_WSEARCH_NONE;
        held.stream = wstream_of(w->strm->k.keys);
        /* the check, matched by OFFSET (written out here, not plan_tests:
           this half shares no code with the plan function's frame part) */
        for (unsigned i = 0; i < d->np; i++)
            for (unsigned k = 0; k < w->n; k++)
                if (w->off[k] == d->poff[i])
                    rh.plan_test[i] = w->table[k] && w->grp[k] < 0 ? MF_WTEST_TABLE
                                                                    : MF_WTEST_OWN;
        if (erow == E_FIND && w->stop_ix >= 0)
            held.stop_test = w->table[w->stop_ix] ? MF_WTEST_TABLE : MF_WTEST_OWN;
    } else if (erow == E_FUNC && r->arm == &ofsskip_arm) {
        held.fused = MF_WFUSED_FN;
        held.search = wsearch_of((fd_form)r->fn_pick);
        held.stream = wstream_of(wf_legacy_stream(E_FUNC));
    } else if (erow == E_STMT && wf_arm_pick(r->arm) != FF_UNSTATED) {
        snprintf(held.method, sizeof held.method, "%s", r->fd_row ? r->fd_row : "");
        held.fused = MF_WFUSED_NO;
        held.search = wsearch_of(wf_arm_pick(r->arm));
        held.stream = wstream_of(wf_legacy_stream(E_STMT));
    } else {
        held.fused = MF_WFUSED_ARM;
    }
    held.plan_test = rh.plan_test;
    res = wr_first_diff(&asked, &held);
out:
    wd_free(&hp);
    free(ra.plan); free(ra.plan_term); free(ra.plan_test);
    free(rh.plan); free(rh.plan_term); free(rh.plan_test);
    return res;
}
#endif
