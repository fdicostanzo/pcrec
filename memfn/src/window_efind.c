/* SPDX-License-Identifier: 0BSD
 * Provenance: original pcrec-memory-functions text (memfn/PROVENANCE.md).
 *
 * memfn/src/window_efind.c — E-FIND's PLAN (wf_find_prepare): C-run's compares and D-hors's window.
 */
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "kit.h"
#include "window.h"

static int plan_ix(const struct wf_plan *w, int32_t o);

/* ---- E-FIND's PLAN (wf_find_prepare): C-run's compares and D-hors's window */

/* 1 iff every position of `w` in [from, to) is core and a run position (one
 * member or a cube): such a stretch is ONE run compare (runcmp.c reads
 * exactly its bytes, so every byte must lie inside the subject). */
static int run_group_ok(const struct wf_plan *w, unsigned from, unsigned to)
{
    int a, b;
    for (unsigned i = from; i < to; i++)
        if (!w->core[i] || !kit_pos_shape(w->set[i], &a, &b)) return 0;
    return 1;
}

/* C-run's compares over `w`: a maximal stretch of plan positions sharing
 * one compare (the decision's `pterm`) becomes one RUN term where
 * run_group_ok holds (w->grp, w->nrun); every other position is lone (-1),
 * the stop included where C-stop dropped it. The grouping alone: the query
 * reads the class, which reads the count; the terms are build_runs'. */
_Static_assert(MF_MAX_TERM - 1 <= INT8_MAX, "a C-run term index (< MF_MAX_TERM) is an int8_t: w->grp[k] = (int8_t)nterm");
static void find_groups(const wf_dec *d, struct wf_plan *w)
{
    int32_t *key = w->key;              /* the plan's own (plan_of), not a stack array */
    for (unsigned i = 0; i < w->n; i++) {
        key[i] = -1;
        w->grp[i] = -1;
        for (unsigned k = 0; k < d->np; k++)
            if (d->poff[k] == w->off[i]) key[i] = d->pterm[k];
    }
    w->nrun = 0;
    for (unsigned i = 0; i < w->n;) {
        unsigned j = i + 1;
        while (key[i] >= 0 && j < w->n && key[j] == key[i] && w->off[j] == w->off[j - 1] + 1) j++;
        if (j - i >= 2 && run_group_ok(w, i, j) && w->nrun < MF_MAX_TERM) {
            for (unsigned k = i; k < j; k++) w->grp[k] = (int8_t)w->nrun;
            w->nrun++;
        }
        i = j;
    }
}

/* C-run's RUN terms (w->runs, runcmp.c's input), one per group find_groups
 * formed, from allocator `al` (the art's arena: the define's alone). 0, or
 * -1 out of memory (or, after kit_fail on `art`, a grouped position with no
 * (T, K) spelling, which C-run's grouping never forms). */
static int build_runs(const mf_art *art, mf_arena *al, struct wf_plan *w)
{
    w->runs = al->alloc(al->u, sizeof *w->runs);
    if (!w->runs) return -1;
    memset(w->runs, 0, sizeof *w->runs);
    w->runs->need = MF_REQUIRED;
    for (unsigned i = 0; i < w->n;) {
        unsigned j = i + 1;
        if (w->grp[i] < 0) { i = j; continue; }
        while (j < w->n && w->grp[j] == w->grp[i]) j++;
        mf_term *t = &w->runs->term[w->grp[i]];
        uint8_t *run = al->alloc(al->u, j - i);
        uint8_t *mask = al->alloc(al->u, j - i);
        if (!run || !mask) return -1;
        int exact;
        if (run_bytes(art, sets_at, w->set, i, j, run, mask, &exact)) return -1;
        t->kind = MF_T_RUN;
        t->offset = w->off[i];
        t->need = MF_REQUIRED;
        t->ppm_hi = MF_PPM_FULL;
        t->run_len = j - i;
        t->run = run;
        t->mask = exact ? NULL : mask;
        w->runs->nterm++;
        i = j;
    }
    return 0;
}

/* D-hors's WINDOW: the core of the first verify-YES span of the chosen
 * alternative whose core holds the stop (window_site.md §2.5: "skip by the
 * window's end, the stop span's core"); *lo and *hi its least and largest
 * offsets; 0 where none. */
int hors_window(const wf_dec *d, int32_t *lo, int32_t *hi)
{
    const wf_alt *m = &d->a[d->ch];
    for (unsigned i = 0; i < m->alt->nspan; i++) {
        const mf_wspan *sp = &m->alt->spans[i];
        if (sp->verify != MF_VERIFY_YES || !sp->core_len) continue;
        int32_t a = sp->start + sp->core_lo, b = a + sp->core_len - 1;
        if (m->stop < a || m->stop > b) continue;
        *lo = a;
        *hi = b;
        return 1;
    }
    return 0;
}

/* D-hors's shift table: sh[b] the least t >= 1 with b in the set the text
 * TESTS at offset whi - t (every byte where an offset is untested), else the
 * window's length: a candidate c + u, 0 < u < sh[b], would need b at its
 * own offset whi - u, which no tested set there holds. */
/* A shift is a uint8_t: one over a window longer than 255 is CAPPED at
 * 255, a shorter shift (any shift below the least unsafe one is safe; at
 * every window of 255 or fewer positions the table is unchanged). */
static void hors_table(const struct wf_plan *w, int32_t wlo, int32_t whi, uint8_t sh[256])
{
    for (unsigned b = 0; b < 256; b++) {
        int32_t t = 1;
        for (; whi - t >= wlo && t < 255; t++) {
            int tested = 0, in = 0;
            for (unsigned i = 0; i < w->n; i++)
                if (w->off[i] == whi - t) { tested = 1; in = kit_pos_in(w->set[i], b); }
            if (!tested || in) break;
        }
        sh[b] = (uint8_t)t;
    }
}


/* D-hors's plan, its two pieces' halves: the SEARCH's probe at the window's
 * last offset (B-hors's prepare) and the STREAM's shift table over the
 * window (S-shift's prepare). */
void b_hors_prepare(struct wf_plan *w, const wf_fx *fx)
{
    w->hl = fx->whi;
    w->hix = plan_ix(w, w->hl);
}
void s_shift_prepare(struct wf_plan *w, const wf_fx *fx)
{
    hors_table(w, fx->wlo, fx->whi, w->sh);
}

/* The libc bound of a composing frame's text: the OR over its three pieces
 * (§2.6.4): the search row's (E-find; the floor has none), the stream row's,
 * and the check row's where the plan has a run compare. */
uint8_t pieces_libc(const struct wf_plan *w)
{
    return (uint8_t)((w->srch && w->srch->libc) || w->strm->libc || (w->chk->libc_runs && w->nrun));
}

/* E-find's plan from its setup and its pieces' rows: B (the pick, its row
 * and renderer; B-fn's translated site), the stop's role, C-run's compares
 * (the terms at the define), the search's and the stream's preparation
 * (D-hors's probe and shift table), the entry the search proves (`skip`),
 * the stretch list (the span form table walked at `gphases`, traced where
 * `build`), and the text's libc and include bounds (pieces_libc). The run
 * terms and the list come from allocator `al`. 0, or -1 out of memory. */
int wf_find_prepare(mf_arena *al, const wf_dec *d, struct wf_plan *w,
                           const wf_fx *fx, int build, unsigned gphases)
{
    w->row = &wf_find_arm;
    w->pick = fx->pick;
    w->brow = fx->brow;
    w->srch = fx->srch;
    w->fused = fx->fused;
    w->fnslot = fx->fnslot;
    w->loopslot = fx->loopslot;
    w->stop_alone = !in_plan(d, d->a[d->ch].stop);
    if (w->fused) {
        w->fsite = &fx->fn->site;
        w->libc = w->fused->libc;
        w->includes = w->libc ? MF_INC_STRING_H : 0;
        return 0;
    }
    find_groups(d, w);
    w->text_first = !kit_opt_denied(d->s->opts, "text-first");
    if (build && build_runs(d->art, al, w)) return -1;
    if (w->srch->prepare) w->srch->prepare(w, fx);
    if (w->strm->prepare) w->strm->prepare(w, fx);
    w->skip = w->srch->skip(w);
    if (wf_stretches(al, d, w, gphases, !build)) return -1;
    /* memchr where the search calls it (not B-hors: D-hors's probe); a run
       compare's memcmp row and its words' memcpy loads (runcmp.c) */
    w->libc = pieces_libc(w);
    w->includes = w->libc ? MF_INC_STRING_H : 0;
    return 0;
}

/* `w`'s index of offset `o`, or -1. */
static int plan_ix(const struct wf_plan *w, int32_t o)
{
    for (unsigned i = 0; i < w->n; i++) if (w->off[i] == o) return (int)i;
    return -1;
}
