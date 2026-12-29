/* SPDX-License-Identifier: 0BSD
 * Provenance: original pcrec-memory-functions text (memfn/PROVENANCE.md).
 *
 * memfn/src/window_plan.c — THE PLAN the text tests (phase 2): offer_at, plan_of and the wf_plan_* accessors (kit.h).
 */
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "kit.h"
#include "window.h"

/* ---- THE PLAN the text tests (phase 2) ------------------------------------ */


/* C-table's offer at offset `off`: a covering span's table whose own set is
 * the set tested there; 0 where none is (C-own). */
uint32_t offer_at(const mf_walt *al, int32_t off, const uint8_t set[32])
{
    for (unsigned i = 0; i < al->nspan; i++) {
        const mf_wspan *sp = &al->spans[i];
        if (off < sp->start || off >= sp->start + sp->len) continue;
        unsigned j = (unsigned)(off - sp->start);
        if (sp->table_ref[j] && !memcmp(sp->set[j], set, 32)) return sp->table_ref[j];
    }
    return 0;
}

/* ---- THE SPAN FORMS (R-45 r45_reply rev 8 §3 "The forms") ----------------
 *
 * Over the existing segmenter, the plan's tested positions in offset order
 * (each the meet `merge` computed) fall into segments of one KIND, first
 * match:
 *   1. a LITERAL or cube stretch: C-run's run compare (find_groups), in EVERY
 *      form; the head never splits one;
 *   2. a ONE-CLASS REPEAT: a maximal stretch of two or more consecutive
 *      offsets, every position core, carrying one byte-identical set kind 1
 *      can never take (KIT_POS_WIDE: three or more members, or two that are
 *      no cube; WIDE includes the empty set, so an empty-meet stretch loops
 *      too, answer-neutral: no subject byte passes it either way) and one test (the same C-table offer, or none), across stated
 *      span boundaries (the meet is per offset); from offset h on it renders
 *      as ONE LOOP over its offsets, before h as today's lone tests;
 *   3. a LONE test: anything else (a non-core position keeps its three-way
 *      guard, so it never joins a loop).
 * The forms are the one knob h: I = H(h >= every offset: today's text), L =
 * H(0), H(h), chosen per stretch by THE SPAN FORM TABLE (wfS, window_span.c;
 * block_span.md §3) and stored once in the plan's stretch list. A periodic
 * segment, such as `(ab){500}`, is NOT built (r45_reply §3: UNMEASURED; its trigger is a census row with a periodic span of 36 or
 * more positions).
 *
 * THE DEFAULT HEAD. MEASURED: 64, label "grid top, CHOSEN". The form cards
 * ran (run fcards-zen4-1, frozen 33fec79b3, Zen 4, 2026-11-19): rule R1
 * picked h* = 64, and card C3 is complete at H(64) after its re-run of the
 * void-once cells. At pcrec's default window width (32: its largest stated
 * offset is 32) no span loops, so nothing moves. R5 records near-miss long
 * spans where H(64) loses to L (h0) on C3: hex500 near-miss, about 82 against
 * 41 ns/B, while today's text I is about 130 there. The cards' script is
 * memfn/tests/span_forms/cards.py; its record is cited by run id. */

int plan_of(const wf_dec *d, const mf_hooks *def, mf_arena *al, struct wf_plan *w)
{
    const wf_alt *m = &d->a[d->ch];
    memset(w, 0, sizeof *w);
    w->wfloor = d->s->wfloor;
    w->row = &wf_floor_arm;
    w->stop_ix = -1;
    w->skip = -1;                       /* the memset's 0 is a real entry */
    w->hix = -1;
    /* the plan's entries and the stop: d->np + 1 at most */
    size_t cap = (size_t)d->np + 1;
    w->off = al->alloc(al->u, cap * sizeof *w->off);
    w->set = al->alloc(al->u, cap * sizeof *w->set);
    w->core = al->alloc(al->u, cap * sizeof *w->core);
    w->table = al->alloc(al->u, cap * sizeof *w->table);
    w->key = al->alloc(al->u, cap * sizeof *w->key);
    w->grp = al->alloc(al->u, cap * sizeof *w->grp);
    if (!w->off || !w->set || !w->core || !w->table || !w->key || !w->grp) return -1;
    int32_t *offs = w->off;             /* gathered and sorted in place */
    unsigned n = 0;
    for (unsigned i = 0; i < d->np; i++) offs[n++] = d->poff[i];
    if (m->has_stop && !in_plan(d, m->stop)) offs[n++] = m->stop;
    for (unsigned i = 1; i < n; i++)
        for (unsigned j = i; j > 0 && offs[j] < offs[j - 1]; j--) {
            int32_t t = offs[j]; offs[j] = offs[j - 1]; offs[j - 1] = t;
        }
    for (unsigned i = 0; i < n; i++) {
        const wf_pos *p = &m->p[offs[i] - WF_LO];
        w->grp[i] = -1;
        w->off[i] = offs[i];
        if (m->has_stop && offs[i] == m->stop) w->stop_ix = (int)i;
        memcpy(w->set[i], rd_set(d, p), 32);
        w->core[i] = (uint8_t)rd_core(d, p);
        w->table[i] = def && def->table_name ? offer_at(m->alt, offs[i], w->set[i]) : 0;
        if (w->table[i]) w->reads_table = 1;
        if (w->core[i]) {
            if (!w->ncore || offs[i] < w->clo) w->clo = offs[i];
            if (!w->ncore || offs[i] > w->chi) w->chi = offs[i];
            w->ncore = 1;
        }
    }
    w->n = n;
    /* THE BOUND also spans every verify-YES core position the plan does not
       test (C-bound's full-set positions: a D11 `{1: any}` is the bound
       alone), since every yielded candidate must hold it inside the subject */
    for (unsigned k = 0; k < m->npos; k++) {
        const wf_pos *p = &m->p[k];
        int32_t o = (int32_t)k + WF_LO;
        if (!p->present || !p->yes || !p->ycore) continue;
        if (!w->ncore || o < w->clo) w->clo = o;
        if (!w->ncore || o > w->chi) w->chi = o;
        w->ncore = 1;
        if (o >= 0 && (!w->hy_set || o > w->hy)) {
            w->hy = o;
            w->hy_set = 1;
        }
    }
    return 0;
}


/* The form class of the text the family row renders for the plan (kit.h):
 * a PROVING class (MF_CLASS_V 11, r45_reply.md §1), its range sized from the
 * window site `ws`'s largest stated position and the plan's TESTED offsets;
 * a tested offset outside [MF_PROOF_LO, MF_MAX_FWD) is refused (R-out),
 * never clipped. */
const char *wf_plan_class(const struct wf_plan *w, const mf_site *ws, mf_class *out,
                          const kit_proof_st *st)
{
    memset(out, 0, sizeof *out);
    out->v = MF_CLASS_V;
    out->exists = 1;
    /* the libc and include bounds of the text the family row renders for
       this plan (wf_find_prepare; the floor's own compares need neither) */
    out->libc_free = !w->libc;
    out->includes = w->includes;
    long tlo = 0, tlast = 0;
    for (unsigned i = 0; i < w->n; i++) {
        if (w->off[i] < tlo) tlo = w->off[i];
        if (w->off[i] > tlast) tlast = w->off[i];
    }
    uint8_t (*rows)[32];
    const char *why = kit_proof_open(out, kit_last_stated(ws), tlo, tlast, 1, st, &rows);
    if (why) {
        memset(out, 0, sizeof *out);
        return why;
    }
    /* R-25: every position the text tests, at every candidate it yields (an
       off-subject position is the core rule's, window_site.md §1.4) */
    for (unsigned i = 0; rows && i < w->n; i++) {
        int32_t d = w->off[i];
        for (unsigned x = 0; x < 32; x++) rows[d - MF_PROOF_LO][x] &= w->set[i][x];
    }
    kit_proof_close(out);
    return NULL;
}

uint32_t wf_stated_offsets(const mf_site *s)
{
    /* the offsets lie in [-MF_MAX_BACK, MF_WREACH) (wf_check): a BIT set over
       that range on the stack (MF_WPLAN_MAX bits, 520 B at 4104: inside
       R-28's frame bar), so mf_rows_need, its sizing caller, stays PURE: no
       allocation, no failure path (review r27 TRI-1/HOUSE-5). An offset off
       the range (a site wf_check would refuse) counts once per statement, an
       over-estimate the caller may pass. */
    if (!s->nalt || !s->alts) return 0;
    uint64_t seen[(MF_WPLAN_MAX + 63) / 64] = { 0 };
    uint32_t n = 0;
    for (unsigned i = 0; i < s->nalt; i++)
        for (unsigned j = 0; j < s->alts[i].nspan; j++) {
            const mf_wspan *sp = &s->alts[i].spans[j];
            for (unsigned k = 0; k < sp->len; k++) {
                long off = (long)sp->start + k + MF_MAX_BACK;
                if (off < 0 || off >= MF_WPLAN_MAX) { n++; continue; }
                uint64_t bit = (uint64_t)1 << (off % 64);
                if (!(seen[off / 64] & bit)) { seen[off / 64] |= bit; n++; }
            }
        }
    return n;
}

/* 1 iff the plan's text reads a table pcrec offered (kit.h). */
int wf_plan_reads_table(const struct wf_plan *w)
{
    return w->reads_table;
}

/* The FIND slot's row that decided E-find's stop (kit.h; its renderer row is
 * wf_plan_bren's), NULL where none did (the floor). D-hors is one of them. */
const char *wf_plan_brow(const struct wf_plan *w)
{
    return w->row == &wf_find_arm && (w->fused || w->srch) ? w->brow : NULL;
}

/* The renderer row that renders E-find's find: the fused row (B-fn) or the
 * search renderer row (B-pair, B-memchr, B-walk-table, B-walk, B-hors), NULL
 * where the plan is not E-find's. The ids keep their B- names: they are FDROUTE's
 * `ren=` values, pinned in tests/memfn/renderer_rows.tsv and the trace
 * format, so the names of the retired Table B stay as ids only. Where the
 * function slot wraps a WALK (wf_plan_fn, R-64 U2) the renderer row is still
 * the walk's: its text is the walk function's body, the statement its call. */
const char *wf_plan_bren(const struct wf_plan *w)
{
    if (w->row != &wf_find_arm) return NULL;
    return w->fused ? w->fused->k.id : w->srch ? w->srch->k.id : NULL;
}

/* The function slot's row over E-find's search row (kit.h), NULL where
 * none holds or the plan is not E-find's. */
const char *wf_plan_fn(const struct wf_plan *w)
{
    return w->row == &wf_find_arm && w->fnslot ? w->fnslot->id : NULL;
}

/* The T-FRAME row whose skeleton renders the plan (kit.h). */
const char *wf_plan_frame(const struct wf_plan *w)
{
    return w->skel ? w->skel->k.id : NULL;
}

/* The family row that renders the plan: E-find's arm or the floor's. */
const arm *wf_plan_row(const struct wf_plan *w)
{
    return w->row;
}
