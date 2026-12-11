/* SPDX-License-Identifier: 0BSD
 * Provenance: original pcrec-memory-functions text (memfn/PROVENANCE.md).
 *
 * memfn/src/window_span.c — THE SPAN FORM TABLE (wfS; block_span.md §3) and its searchers (wf_stretches, wf_span_render, wf_span_define, wf_span_check).
 */
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "kit.h"
#include "window.h"

/* ---- THE SPAN FORM TABLE (wfS; block_span.md §3, R-47 unit U1) -----------
 *
 * The form of one ONE-CLASS STRETCH, first match, asked once per stretch by
 * the enumerator (wf_stretches) at plan time:
 *   T-deny   `no-span-loop` given            I (every position inline)
 *   T-force  `span-loop` forced              L (h = 0)
 *   T-lever  the test-only lever span-head=N H(N) (the form cards' instrument,
 *                                            never a shipped compile)
 *   T-vwin   finder row D-hors, 16 <= k <= 1000, C-own, the site's first
 *            V stretch                       V (R-47 U2, job 710 row 1)
 *   T-vscan  finder row R7w, 24 <= k <= 64, C-own, the site's first V
 *            stretch                         V (job 710 row 2)
 *   T-head   always                          H(WF_SPAN_HEAD)
 * T-deny, T-force and T-lever stay ahead of every later row: the escape hatch
 * means "the text before the forms", and the cards' arms keep their names.
 * The rows read no FLD_* contract field (they read the options, the
 * artifact and the plan), so each contract serves every class of every
 * field. The `opt` column names `span-vector` on the two V rows (its deny
 * skips them, so the stretch takes T-head: today's text at every layer);
 * T-deny and T-force SELECT a row rather than skip one, so theirs is NULL.
 * V is the vector span (block_span.md §3-§5): the stretch tested by a call
 * of the site's selector `<p>_mf<h>_vs<j>`, whose `__body` is the stretch's
 * T-head text, at every layer (option A, D201 add. 2 and add. 4); the
 * finder rows are read by identity (fd_brow_is: one file spells their ids,
 * SEAM-7), and a brow is written only on E-find, so V never holds at the
 * floor. The last row, T-head, holds always (wf_tables_check), so the walk
 * always ends on a row. */
typedef struct {
    const wf_dec         *d;
    const struct wf_plan *w;
    unsigned              i, k;         /* the stretch                       */
    unsigned              nv;           /* the site's V stretches before it  */
} wf_sx;
/* THE BLOCK WIDTHS of V's level block (§4.1), in the enum (window.h): the smallest B a stretch may
 * use and the widest: vs_w32_block's safety assert, its refusal text and its
 * B choice all read these. Both rows' lower bounds are at or above the
 * smallest, so a re-measure that LOWERS a bound below it fails the build
 * (r76 SLOT-1); one that RAISES a bound leaves the assert true. */
_Static_assert(WF_VWIN_LO >= WF_VBLK_MIN, "T-vwin's lower bound is below the smallest block");
_Static_assert(WF_VSCAN_LO >= WF_VBLK_MIN, "T-vscan's lower bound is below the smallest block");

static int s_deny_holds(const wf_sx *x)  { return kit_opt_state(x->d->s->opts, WF_LOOP_ID) < 0; }
static int s_force_holds(const wf_sx *x) { return kit_opt_state(x->d->s->opts, WF_LOOP_ID) > 0; }
static int s_lever_holds(const wf_sx *x)
{
    return x->d->art->levers & KIT_LEVER_SPAN_HEAD;
}
/* The V rows' shared facts: the stretch is C-own (V's selector takes no
 * table: pcrec's offered tables are function-local statics, §3 R-5) and is
 * the site's first V stretch (SMALLEST FORM, §3.2: a later one takes T-head,
 * answer-identical). */
static int s_v_ok(const wf_sx *x)        { return !x->w->table[x->i] && !x->nv; }
static int s_vwin_holds(const wf_sx *x)
{
    return fd_brow_is(x->w->brow, FD_NAMED_DHORS) && x->k >= WF_VWIN_LO &&
           x->k <= WF_VWIN_HI && s_v_ok(x);
}
static int s_vscan_holds(const wf_sx *x)
{
    return fd_brow_is(x->w->brow, FD_NAMED_R7W) && x->k >= WF_VSCAN_LO &&
           x->k <= WF_VSCAN_HI && s_v_ok(x);
}
static int s_head_holds(const wf_sx *x)  { (void)x; return 1; }

/* Each row's form, as its inline head h. */
static int32_t s_inline_h(const wf_sx *x) { (void)x; return INT32_MAX; }
static int32_t s_loop_h(const wf_sx *x)   { (void)x; return 0; }
static int32_t s_lever_h(const wf_sx *x)
{
    return (int32_t)x->d->art->span_head;
}
static int32_t s_head_h(const wf_sx *x)   { (void)x; return WF_SPAN_HEAD; }

/* Each row's text of its stretch (E-FIND's TEXT, window_find.c), and the file-scope
 * text a row's stretch needs, or none (E-find's define, wf_find_define). */

#define WF_CT_S(name, row) \
    static const gate_contract name = { "wfS", row, NU(use_nothing), { \
        WF_SERVES_LEGACY WF_SERVES_WINDOW [FLD_entry] = MF_ANY, [FLD_core] = MF_ANY, \
    } };
WF_CT_S(ct_s_deny, "T-deny")
WF_CT_S(ct_s_force, "T-force")
WF_CT_S(ct_s_lever, "T-lever")
WF_CT_S(ct_s_vwin, "T-vwin")
WF_CT_S(ct_s_vscan, "T-vscan")
WF_CT_S(ct_s_head, "T-head")

enum { S_DENY, S_FORCE, S_LEVER, S_VWIN, S_VSCAN, S_HEAD };
static const struct {
    int     (*holds)(const wf_sx *x);
    int32_t (*h)(const wf_sx *x);       /* its form: the inline head h       */
    int     (*render)(wf_rc *rc, kb *t, const struct wf_stretch *st);
                                        /* the use's text of the stretch     */
    int     (*define)(wf_rc *rc, const struct wf_stretch *st, mf_sink *out);
                                        /* its file-scope text, or NULL. A
                                           row with one IS the V family, and
                                           this pointer is the V-family test
                                           at its two reads: wf_stretches
                                           (numbers the stretch j and counts
                                           it in nv, s_v_ok's smallest-form
                                           rule) and wf_find_define (writes
                                           the text). wf_tables_check pairs
                                           it with the V renderer, both ways */
    const gate_contract *ct;
    const char *opt;                    /* its options.def deny, or NULL     */
} wf_spanrows[] = {
    [S_DENY]  = { s_deny_holds,  s_inline_h, wf_span_h, NULL,             &ct_s_deny,  NULL },
    [S_FORCE] = { s_force_holds, s_loop_h,   wf_span_h, NULL,             &ct_s_force, NULL },
    [S_LEVER] = { s_lever_holds, s_lever_h,  wf_span_h, NULL,             &ct_s_lever, NULL },
    /* V's head is T-head's: its __body is the stretch's T-head text */
    [S_VWIN]  = { s_vwin_holds,  s_head_h,   wf_span_v, wf_span_v_define, &ct_s_vwin,  WF_SPAN_VECTOR_ID },
    [S_VSCAN] = { s_vscan_holds, s_head_h,   wf_span_v, wf_span_v_define, &ct_s_vscan, WF_SPAN_VECTOR_ID },
    [S_HEAD]  = { s_head_holds,  s_head_h,   wf_span_h, NULL,             &ct_s_head,  NULL },
};
#define WF_NSROWS (sizeof wf_spanrows / sizeof wf_spanrows[0])

static const gate_contract *s_ct(size_t i) { return wf_spanrows[i].ct; }
static int s_holds(size_t i, const void *x) { return wf_spanrows[i].holds(x); }
static const char *s_opt(size_t i) { return wf_spanrows[i].opt; }
/* wfS's columns for stretch `st` (its chosen row's): the use's text, and
 * the file-scope text where the row has a define (0 where none). */
int wf_span_render(wf_rc *rc, kb *t, const struct wf_stretch *st)
{
    return wf_spanrows[st->row].render(rc, t, st);
}

int wf_span_define(wf_rc *rc, const struct wf_stretch *st, mf_sink *out)
{
    return wf_spanrows[st->row].define && wf_spanrows[st->row].define(rc, st, out);
}

/* THE SPAN FORM TABLE's SELF-CHECK (wf_tables_check's part of item 1): the
 * first refusal, or NULL. */
const char *wf_span_check(void)
{
    for (size_t i = 0; i < WF_NSROWS; i++)
        if (!wf_spanrows[i].holds || !wf_spanrows[i].h || !wf_spanrows[i].render ||
            !wf_spanrows[i].ct)
            return "a span form row is a hole";
    for (size_t i = 0; i < WF_NSROWS; i++)
        if ((wf_spanrows[i].render == wf_span_v) != (wf_spanrows[i].define != NULL))
            return "a span form row's define and the V renderer do not pair";
    if (!wf_spanrows[WF_NSROWS - 1].holds(NULL))
        return "the last span form row does not hold always";
    return NULL;
}

static const kit_table wf_spantable = { "wfS", WF_NSROWS, s_ct, NULL, NULL, s_holds, s_opt };

static unsigned wf_loop_len(const struct wf_plan *w, unsigned i);

/* THE STRETCH LIST of plan `w` (from allocator `al`), stored once for the
 * define and the use: today's segmentation in offset order (the entry the
 * search proved and a C-run compare's entries are no stretch's), each
 * stretch of two or more entries at head 0 given its form by one walk of
 * the span form table at `gphases`, traced unless `quiet`. 0, or -1 out of
 * memory. */
int wf_stretches(mf_arena *al, const wf_dec *d, struct wf_plan *w, unsigned gphases,
                        int quiet)
{
    w->nstr = 0;
    unsigned nv = 0;                    /* V stretches so far: the next j    */
    /* A stretch is two or more entries, so at most n/2 of them (n/2 + 1 is
     * exact for n >= 2 and keeps the allocation non-empty). */
    w->str = al->alloc(al->u, (w->n / 2 + 1) * sizeof *w->str);
    if (!w->str) return -1;
    const mf_art *art = d->art;
    wf_facts f = { d->s, d->a[d->ch].alt };
    gate_in in = { .s = d->s, .wf = &f };
    char tag[48];                       /* the record's `at=I k=K` (SLOT-7) */
    gate_tctx tc = { art, "wfS", art->nsites + 1, MF_PH_DEFINE, &in, 0, quiet, 0, tag };
    for (unsigned i = 0; i < w->n; i++) {
        if ((int)i == w->skip || w->grp[i] >= 0) continue;
        unsigned k = wf_loop_len(w, i);
        if (!k) continue;
        gate_verdict why = { 0, 0 };
        wf_sx x = { d, w, i, k, nv };
        snprintf(tag, sizeof tag, "at=%u k=%u", i, k);
        size_t r = kit_walk(&wf_spantable, 0, &in, gphases, 0, &x, &tc, &why);
        /* The last row holds always (wf_tables_check), so this is a stated
         * invariant, not an allocation failure: named, never "out of memory". */
        if (r >= WF_NSROWS) return kit_fail((mf_art *)art, "window family: no span form row holds");
        unsigned j = wf_spanrows[r].define ? nv++ : 0;
        w->str[w->nstr++] = (struct wf_stretch){ i, k, (unsigned)r, wf_spanrows[r].h(&x), j };
        i += k - 1;
    }
    return 0;
}


/* The ONE-CLASS STRETCH at tested entry `i` (kind 2 of THE SPAN FORMS):
 * its length k, the number of entries from `i` on that one loop at head 0
 * would test, at least 2 (the minimum of two is DERIVED, r45_reply rev 7
 * §3 "The forms": a one-entry loop is a lone test plus loop overhead, and
 * gcc unrolls two trips), or 0 where entry `i` starts none (its offset is
 * negative, it is not a kind-2 position, or fewer than two such entries
 * follow at consecutive offsets). The enumerator's alone (wf_stretches):
 * the use renders from the stored k (review r72 SLOT-1). Entry `w->skip`
 * (the position E-find's search proved) and a C-run compare's entries end a
 * stretch: neither is tested here. */
static unsigned wf_loop_len(const struct wf_plan *w, unsigned i)
{
    if (w->off[i] < 0) return 0;
    unsigned j = i;
    for (; j < w->n; j++) {
        if ((int)j == w->skip || w->grp[j] >= 0 || !w->core[j] ||
            kit_pos_class_of(w->set[j]) != KIT_POS_WIDE)
            break;
        if (j > i && (w->off[j] != w->off[j - 1] + 1 || w->table[j] != w->table[i] ||
                      memcmp(w->set[j], w->set[i], 32)))
            break;
    }
    return j - i >= 2 ? j - i : 0;
}
