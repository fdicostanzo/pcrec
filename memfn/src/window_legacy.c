/* SPDX-License-Identifier: 0BSD
 * Provenance: original pcrec-memory-functions text (memfn/PROVENANCE.md).
 *
 * memfn/src/window_legacy.c — the legacy rows' helpers (the plan as today's row's site: legacy_ok, run_bytes, run_rank, translate), called by Table E's rows in window_frame.c and window_ren.c.
 */
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "kit.h"
#include "window.h"

/* ---- TABLE E's legacy rows: the plan as today's row's site ----------------
 *
 * E-func and E-stmt render the plan through the row today's site of that
 * shape renders with (the offset-skip function, the prefilter finds, the
 * generic row), selected by the composer's walk over the plan TRANSLATED into
 * that row's site: one term per compare (a SET term per lone position, a RUN
 * term per C-run or C-pin stretch), the stop's term the scanned one, every
 * term REQUIRED, ascending. Such a site's semantics are the plan's exactly
 * where every tested position is CORE (a term reading outside the subject
 * fails, as a core position does), a full-set position is only the bounded
 * range's end (`end_back`), and its empty range is the plan's: `legacy_ok`. */


/* 1 iff the plan translates into a legacy site with the plan's semantics;
 * *eb its `end_back`. */
int legacy_ok(const wf_dec *d, const struct wf_plan *w, unsigned *eb)
{
    int32_t t = 0, tlo = 0;
    int terms = 0, neg_only = 1;
    for (unsigned i = 0; i < w->n; i++) {
        if (!w->core[i]) return 0;
        if (kit_pos_full(w->set[i])) continue;      /* the stop's own set, the whole alphabet */
        if (!terms || w->off[i] > t) t = w->off[i];
        if (!terms || w->off[i] < tlo) tlo = w->off[i];
        terms = 1;
        if (w->off[i] >= 0) neg_only = 0;
    }
    if (!terms) return 0;
    /* one term per compare at most: bounded by the positions, so a plan of
       more positions than a predicate holds terms stays the floor's */
    unsigned np = 0;
    for (unsigned i = 0; i < w->n; i++) np += !kit_pos_full(w->set[i]);
    if (np > MF_MAX_TERM) return 0;
    /* the bound past the terms is the range's end (`end_back`), at 1 only;
       inside the terms the core terms imply it; below them none expresses it */
    *eb = 0;
    if (w->ncore && w->clo < tlo) return 0;
    if (w->ncore && w->chi > t) {
        if (neg_only || w->chi > 1) return 0;
        *eb = (unsigned)w->chi;
    }
    /* the empty range: legacy reads-below `lo > n`, else `lo + eb >= n` */
    int legacy_rb = neg_only && !*eb;
    if (d->s->empty == MF_EMPTY_NOP || d->s->empty == MF_EMPTY_EXCLUDED) {
        if (legacy_rb ? w->hy_set : !w->hy_set || (unsigned)w->hy != *eb) return 0;
    }
    return 1;
}

/* The bytes and mask (T, K) of the RUN term over positions [from, to) of
 * `src`, read through `at`. Its two callers (translate, run_part_terms)
 * hand it only positions with a (T, K) spelling; one without (kit.h
 * kit_pos_spelled) is REFUSED, so (T, K) stays a complete spelling of every
 * RUN term (part_d.md §2.1 item 5, §2.3). 0, or -1 after kit_fail. */
int run_bytes(const mf_art *art, kit_pos_at *at, const void *src, unsigned from,
                     unsigned to, uint8_t *run, uint8_t *mask, int *exact)
{
    *exact = 1;
    for (unsigned i = from; i < to; i++) {
        uint8_t buf[32];
        const uint8_t *set = at(src, i, buf);
        int a, b;
        if (!kit_pos_spelled(set))
            return kit_fail((mf_art *)art, "window family: a RUN term's position %u has no "
                            "(T, K) spelling (one member or a two-member cube)", i);
        if (kit_pos_shape(set, &a, &b) == 2) {
            run[i - from] = (uint8_t)a;
            mask[i - from] = (uint8_t)~(a ^ b);
            *exact = 0;
        } else {
            run[i - from] = (uint8_t)a;
            mask[i - from] = 0xFF;
        }
    }
    return 0;
}

/* THE RUN TERM's RANKING (RQ-2): the run decision's order over the term's
 * `n` positions (consecutive 32-byte sets at `sets`), each answer asked again
 * from the last: the cheapest search first (kit_find_cost), ties per the options `o` its caller
 * states (the art's run options; a pinned R's term its member's tie,
 * translate), as pcrec_find_run_rank. ONE function, its two callers
 * translate and run_part_terms (part_d.md §2.1 item 3), so S3006's target is
 * one place. Fills rank_pos/rank_ppm/rank_n of `p`; 0, or -1 after kit_fail
 * (the tie row is no strict order). */
int run_rank(const mf_art *art, kit_run_opts o, const uint32_t *rate,
                    const uint8_t *sets, unsigned n, mf_pred *p)
{
    kit_run_reply r = KIT_RUN_NONE;
    for (unsigned k = 0; k < n; k++) {
        r = kit_run_decide(rate, o, sets_at, sets, n, k ? &r : NULL);
        if (!r.has_scan) {          /* the tie row is no strict order (see kit_run_member; kit_run_decide asks it) */
            p->rank_n = (uint8_t)k;
            return kit_fail((mf_art *)art, "window family: the run ranking lost position %u of "
                            "%u (the run decision's tie row must be a strict order)", k, n);
        }
        p->rank_pos[k] = (uint16_t)r.scan;
        p->rank_ppm[k] = kit_mass(rate, sets + 32u * r.scan, 1, KIT_MASS_SUM);
    }
    p->rank_n = (uint8_t)n;
    return 0;
}

void translate(const wf_dec *d, const struct wf_plan *w, unsigned eb, wf_legacy *L)
{
    const mf_site *s = d->s;
    const wf_alt *m = &d->a[d->ch];
    mf_site *t = &L->site;
    memset(L, 0, sizeof *L);
    /* the frame, as stated */
    t->abi = MF_SITE_ABI;
    t->form = s->form;
    t->op = s->op;
    t->handoff = s->handoff;
    t->empty = s->empty;
    t->end_back = (uint8_t)eb;
    t->use = s->use;
    t->on_miss_leaves = s->on_miss_leaves;
    t->span_lo = s->span_lo;
    t->span_hi = s->span_hi;
    t->cand_ppm_lo = s->cand_ppm_lo;
    t->cand_ppm_hi = s->cand_ppm_hi;
    t->policy = s->policy;
    t->denies = s->denies;
    t->opts = s->opts;
    t->decl_point = s->decl_point;
    t->body = s->body;
    t->site_kind = s->site_kind;
    t->hit_stream = s->hit_stream;
    t->ret_pred = MF_NO_PRED;
    mf_pred *p = &t->pred;
    p->need = MF_REQUIRED;
    p->fn_ref = s->pred.fn_ref;         /* the FUNC name: a frame fact (§0)    */
    p->plan_hint = MF_NO_PRED;
    int below = 1;
    unsigned hint_at = 0;               /* the plan_hint term's first position */
    /* the terms: each plan compare (pterm) and the stop, ascending */
    for (unsigned i = 0; i < w->n;) {
        if (kit_pos_full(w->set[i])) { i++; continue; }
        unsigned j = i + 1;
        int grouped = 0;
        if (in_plan(d, w->off[i])) {
            unsigned pi = 0;
            while (d->poff[pi] != w->off[i]) pi++;
            while (j < w->n && in_plan(d, w->off[j])) {
                unsigned pj = 0;
                while (d->poff[pj] != w->off[j]) pj++;
                if (d->pterm[pj] != d->pterm[pi]) break;
                j++;
            }
            grouped = j - i >= 2;
        }
        mf_term *tm = &p->term[p->nterm];
        tm->offset = w->off[i];
        tm->need = MF_REQUIRED;
        tm->ppm_lo = 0;
        tm->ppm_hi = MF_PPM_FULL;
        if (grouped) {
            int exact;
            tm->kind = MF_T_RUN;
            tm->run_len = j - i;
            if (run_bytes(d->art, sets_at, w->set, i, j, L->run[p->nterm], L->mask[p->nterm],
                          &exact))
                return;
            tm->run = L->run[p->nterm];
            tm->mask = exact ? NULL : L->mask[p->nterm];
        } else {
            tm->kind = MF_T_SET;
            memcpy(tm->set, w->set[i], 32);
            tm->table_ref = offer_at(m->alt, w->off[i], w->set[i]);
        }
        if (m->has_stop && m->stop >= w->off[i] && m->stop < w->off[j - 1] + 1) {
            p->plan_hint = p->nterm;
            p->plan_pos = (uint16_t)(m->stop - w->off[i]);
            hint_at = i;
        }
        if (w->off[j - 1] >= 0) below = 0;
        p->nterm++;
        i = j;
    }
    /* the scanned RUN term's ranking (RQ-2): THE RUN DECISION's order over
       its positions' sets (the plan's own, of which the term's run and mask
       are the derived cube; K38-1: kit_run_decide, option A of
       span_runs_sheet.md §5), each answer asked again from the last: the
       cheapest search first, ties to the higher position (T_MASS_STRETCH), as
       pcrec_find_run_rank. rank_pos[0] is the plan term's cheapest
       position; where C-pin fired the stop IS the run member, so it must be
       the member (a loud check, not an assumption: the member ranks R's own
       spans, the ranking the plan's sets). */
    if (p->plan_hint != MF_NO_PRED && p->term[p->plan_hint].kind == MF_T_RUN) {
        unsigned n = p->term[p->plan_hint].run_len;
        /* the art's tie; a pinned R's term ranks under its member's tie
           (member_opts: a verify-NO R's is the stretch row's whatever the
           lever, so the lever moves the ranking exactly where it moves the
           member; d27fix F1) */
        kit_run_opts ro = kit_run_opts_of(d->art, d->s, KIT_RUN_WHOLE);
        if (d->pinned) ro.tie = member_opts(d, &m->alt->spans[m->run]).tie;
        run_rank(d->art, ro, d->rate, w->set[hint_at], n, p);
        n = p->rank_n;
        if (n && d->pinned && p->rank_pos[0] != d->member - w->off[hint_at])
            kit_fail((mf_art *)d->art, "window family: the run ranking's first position %u is not the "
                     "run member (offset %d, term at %d)", (unsigned)p->rank_pos[0],
                     (int)d->member, (int)w->off[hint_at]);
    }
    /* span 0's class (MF_SITE_ABI 18): a context stop where every tested
       position lies below the candidate (each is core: a read outside the
       subject fails its term, the one rule the rows render), else span 0 */
    p->span_class = below ? MF_SPAN_CONTEXT : MF_SPAN_BOUNDED;
}
