/* SPDX-License-Identifier: 0BSD
 * Provenance: original pcrec-memory-functions text (memfn/PROVENANCE.md).
 *
 * memfn/src/window_cands.c — THE DECISION's candidate list (span_pick.md §The shape step 2): cands, rd_set, rd_core, wf_extent, run_role, pinned_yes.
 */
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "kit.h"
#include "window.h"



static wf_pos *pos_at(wf_alt *m, int32_t off)
{
    return off >= WF_LO && (unsigned)(off - WF_LO) < m->npos ? &m->p[off - WF_LO] : NULL;
}

static int span_in_core(const mf_wspan *sp, unsigned j)
{
    return j >= sp->core_lo && j < (unsigned)sp->core_lo + sp->core_len;
}

/* 1 iff span `sp` IS THE RUN R, by its ROLE (MF_SITE_ABI 29; part_d.md
 * §2.2, the joint F11 ruling): a verify-NO span of two or more positions,
 * whatever its sets. pcrec decides how far R reaches; the kit never infers
 * R from shape. At most one per alternative (wf_check). F-8's "R is
 * identified by its shape alone" is retired for R. */
int run_role(const mf_wspan *sp)
{
    return sp->verify == MF_VERIFY_NO && sp->len >= 2;
}

/* 1 iff span `sp` is THE VERIFY-YES PINNED SPAN's kind: verify YES, two or
 * more positions, each with a (T, K) spelling (kit_pos_spelled). Its
 * positions are verified anyway; that they are ONE compare with the stop
 * inside is the kit's spelling choice (part_d.md §2.2), today's rule kept
 * for verify-YES spans only. At most one per alternative (wf_check). */
int pinned_yes(const mf_wspan *sp)
{
    if (sp->verify != MF_VERIFY_YES || sp->len < 2) return 0;
    for (unsigned j = 0; j < sp->len; j++)
        if (!kit_pos_spelled(sp->set[j])) return 0;
    return 1;
}

/* The alternative's EXTENT: positions from WF_LO up to its largest stated
 * offset, offset 0 always inside (A-parked reads it), never above the
 * ceiling WF_NPOS (wf_check refuses an offset outside the reach). */
unsigned wf_extent(const mf_walt *alt)
{
    int32_t hi = 1;
    for (unsigned i = 0; i < alt->nspan; i++) {
        int32_t e = alt->spans[i].start + (int32_t)alt->spans[i].len;
        if (e > hi) hi = e;
    }
    unsigned n = (unsigned)(hi - WF_LO);
    return n < WF_NPOS ? n : WF_NPOS;
}

/* C-MEET (step 1): every offset the alternative states, as one position,
 * into `store` (wf_extent(alt) of them). */
static void merge(const mf_walt *alt, wf_alt *m, wf_pos *store)
{
    memset(m, 0, sizeof *m);
    m->alt = alt;
    m->run = -1;
    m->p = store;
    m->npos = wf_extent(alt);
    memset(store, 0, m->npos * sizeof *store);
    for (unsigned k = 0; k < m->npos; k++) {
        memset(m->p[k].set, 0xFF, 32);
        memset(m->p[k].yset, 0xFF, 32);
    }
    for (unsigned i = 0; i < alt->nspan; i++) {
        const mf_wspan *sp = &alt->spans[i];
        int yes = sp->verify == MF_VERIFY_YES;
        for (unsigned j = 0; j < sp->len; j++) {
            wf_pos *p = pos_at(m, sp->start + (int32_t)j);
            p->present = 1;
            for (unsigned x = 0; x < 32; x++) p->set[x] &= sp->set[j][x];
            if (span_in_core(sp, j)) p->core = 1;
            if (yes) {
                p->yes = 1;
                for (unsigned x = 0; x < 32; x++) p->yset[x] &= sp->set[j][x];
                if (span_in_core(sp, j)) p->ycore = 1;
            }
            if (sp->len == 1) p->one_pos = 1;
            else p->multi = 1;
        }
    }
    /* the member span: R first (by role), else the verify-YES pinned span */
    for (unsigned i = 0; i < alt->nspan && m->run < 0; i++)
        if (run_role(&alt->spans[i])) m->run = (int)i;
    for (unsigned i = 0; i < alt->nspan && m->run < 0; i++)
        if (pinned_yes(&alt->spans[i])) m->run = (int)i;
}

/* ---- THE CANDIDATE LIST (span_pick.md §The shape step 2; unit 1d) ---------
 *
 * ONE builder of what Table A's rows (KEY) pick among, so no row enumerates
 * the statement itself: per alternative, every position after C-meet with
 * its cost under the handed rates (kit_find_cost: what a search for it costs)
 * and whether it may be a STOP (core, and not the full set: C-bound), and the walked offsets AS STATED (A-model's and
 * C-model's input is prefix_k's: each walked span's OWN set, in listed
 * order, F0's own set beside them; a meet may narrow a walked set where R
 * covers its offset, so the meet is not their input in stage 1). A-mass
 * compares the positions' costs; the walked rows (A-parked, A-model) price
 * their own offsets. */

/* F0, the first verify-YES span starting at offset 0 (its position 0 is F0;
 * a D11 bound rides it as a core `{1: any}`, window_site.md §1.2's bounded
 * PF row), or -1. */
static int f0_of(const mf_walt *a)
{
    for (unsigned i = 0; i < a->nspan; i++)
        if (a->spans[i].start == 0 && a->spans[i].verify == MF_VERIFY_YES)
            return (int)i;
    return -1;
}

/* 1 iff span `i` is a WALKED offset: one position, offset != 0 (§1.1: each
 * walked offset its own one-position span, listed in walk-index order). */
static int walked(const mf_walt *a, unsigned i)
{
    return a->spans[i].len == 1 && a->spans[i].start != 0;
}

/* 1 iff walked span `i` may be the STOP: one member, and core (B finds the
 * next byte of its set inside the subject, so a candidate whose stop lies off
 * it would be lost: §1.2 states every walked offset core). */
static int scan_ok(const mf_walt *a, unsigned i)
{
    return walked(a, i) && a->spans[i].core_len && kit_pos_count(a->spans[i].set[0]) == 1;
}

/* 1 iff position `p` lies inside a stated run stretch: one member or a cube,
 * covered by a span of two or more positions (the TIE table's first row). */
static int in_stretch(const wf_pos *p)
{
    int a, b;
    return p->multi && kit_pos_shape(p->set, &a, &b);
}

/* THE CANDIDATE BUILDER: alternative `alt`'s C-meet into `m`, then its
 * candidate list under the handed rates `rate` (NULL: the NONE row), a pair
 * counted at `price` where the position may be searched for. */
void cands(const mf_walt *alt, const uint32_t *rate, int price, wf_alt *m, wf_pos *store)
{
    merge(alt, m, store);
    for (unsigned k = 0; k < m->npos; k++) {
        wf_pos *p = &m->p[k];
        if (!p->present) continue;
        p->cost = kit_find_cost(rate, p->set, price);
        p->stretch = (uint8_t)in_stretch(p);
        p->stop_ok = p->core && !kit_pos_full(p->set);
        m->any_stop |= p->stop_ok;
        m->any_empty |= p->core && !kit_pos_count(p->set);
    }
    m->f0 = f0_of(alt);
    if (m->f0 >= 0) {
        m->f0_mass = kit_mass(rate, alt->spans[m->f0].set[0], 1, KIT_MASS_CAP);
        m->f0_members = kit_pos_count(alt->spans[m->f0].set[0]);
    }
    for (unsigned i = 0; i < alt->nspan; i++) {
        if (!walked(alt, i)) continue;
        wf_walk *w = &m->walk[m->nwalk++];
        w->off = alt->spans[i].start;
        w->mass = kit_mass(rate, alt->spans[i].set[0], 1, KIT_MASS_CAP);
        w->members = kit_pos_count(alt->spans[i].set[0]);
        w->scan = (uint8_t)scan_ok(alt, i);
        m->any_scan |= w->scan;
    }
}

/* What the plan may READ at position `p` of the chosen alternative: every
 * covering span's facts, or, on a PARKED alternative whose plan does not
 * re-seed, the verify-YES spans' only (the file header). */
const uint8_t *rd_set(const wf_dec *d, const wf_pos *p)
{
    return d->a[d->ch].alt->entry == MF_ENTRY_PARKED && !d->reseed ? p->yset : p->set;
}

int rd_core(const wf_dec *d, const wf_pos *p)
{
    return d->a[d->ch].alt->entry == MF_ENTRY_PARKED && !d->reseed ? p->ycore : p->core;
}
