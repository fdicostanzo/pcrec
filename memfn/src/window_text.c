/* SPDX-License-Identifier: 0BSD
 * Provenance: original pcrec-memory-functions text (memfn/PROVENANCE.md).
 *
 * memfn/src/window_text.c — THE TEXT KIT every renderer calls: wf_rc's writers and the H form.
 */
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "kit.h"
#include "window.h"

/* ---- THE FLOOR ROW (E-generic; window_site.md §2 "floor: generic") ---------
 *
 * A byte loop over the candidates in [lo, n], each tested at every plan
 * position (the stop's included: the floor has no find). The loop's own
 * condition is the ONE hoisted core bound's upper half (`c + chi < n`, the
 * largest core offset), its first conjunct the lower half (`c >= |clo|`, or
 * `c >= F + |clo|` under an expression floor); a core position is then a
 * plain membership test. Every other position takes the THREE-WAY guard:
 * off the subject it passes, inside [0, F) it is pcrec's edge (the candidate
 * is not covered: the test fails), else membership. A table pcrec offers for
 * a position's set is read through `table_name` (C-table), else the kit's
 * own range test (C-own). The resume is the renderer row's. Every name is
 * `<prefix>_mf<handle>_*`, as the generic row's. The text is GNU C.
 *
 * THE SHARED PIECES (code review r1 C9): the floor and E-find write the same
 * statement frame (wf_frame: ON_MISS, or ASSIGN with NOP's guard and the
 * on_miss test), the same statement expression's head and tail (wf_open,
 * wf_cand, wf_close) and the same candidate test (wf_test_to: the bound's
 * lower half, then every position, a C-run stretch as one compare). */


/* A site's name `<pre><mf><handle><suffix>`: its identifiers at `pre` the
 * prefix and `mf` "_mf", its macro at the uppercased prefix and "_MF". */
static const char *wf_name(mf_art *art, const char *pre, const char *mf, uint32_t handle,
                           const char *suffix)
{
    kb b;
    kb_init(&b, art->a);
    kb_printf(&b, "%s%s%u%s", pre, mf, handle, suffix);
    return b.p ? b.p : "mf";
}

static const char *wf_nm(mf_art *art, uint32_t handle, const char *suffix)
{
    return wf_name(art, art->prefix, "_mf", handle, suffix);
}

void wf_rc_init(wf_rc *rc, mf_art *art, uint32_t handle, const mf_hooks *h)
{
    memset(rc, 0, sizeof *rc);
    rc->art = art;
    rc->w = art->sites[handle - 1].wplan;
    rc->h = h;
    rc->S = wf_nm(art, handle, "_s");
    rc->N = wf_nm(art, handle, "_n");
    rc->LO = wf_nm(art, handle, "_lo");
    rc->FL = wf_nm(art, handle, "_fl");
    rc->C = wf_nm(art, handle, "_c");
    rc->F = wf_nm(art, handle, "_f");
    rc->MISS = wf_nm(art, handle, "_miss");
    rc->Q = wf_nm(art, handle, "_q");
    rc->B = wf_nm(art, handle, "_b");
    rc->SH = wf_nm(art, handle, "_sh");
    rc->K = wf_nm(art, handle, "_k");
    rc->ST = wf_nm(art, handle, "_st");
    rc->HA = wf_nm(art, handle, "_ha");
    rc->HB = wf_nm(art, handle, "_hb");
    rc->WA = wf_nm(art, handle, "_wa");
    rc->WB = wf_nm(art, handle, "_wb");
    rc->E = wf_nm(art, handle, "_e");
    rc->FN = wf_nm(art, handle, "_ofsskip");
    rc->J = wf_nm(art, handle, "_j");
    rc->VS = wf_nm(art, handle, "_vs");
    rc->WV = wf_name(art, art->up, "_MF", handle, "_WV");
    rc->WVF = wf_nm(art, handle, "_wv");
    rc->WT = wf_name(art, art->up, "_MF", handle, "_WT");
    rc->WL = wf_name(art, art->up, "_MF", handle, "_WL");
    rc->P = wf_nm(art, handle, "_p");
    rc->L = wf_nm(art, handle, "_l");
    rc->site = &art->sites[handle - 1].site;
    rc->handle = handle;
}

/* Writes `b`'s text to sink `o`: 0, or -1 (out of memory) recorded. */
int wf_put(mf_art *art, mf_sink *o, kb *b)
{
    if (b->oom) return kit_fail(art, "window family: out of memory");
    if (b->p) o->puts(o->u, b->p);
    return 0;
}

/* `C + k`, `C - k` or `C`. */
void wf_at(kb *b, const char *c, long long k)
{
    if (k > 0)      kb_printf(b, "%s + %lld", c, k);
    else if (k < 0) kb_printf(b, "%s - %lld", c, -k);
    else            kb_puts(b, c);
}

/* Position i's membership test of the byte `bx` (C text): C-table or C-own. */
int wf_member_of(wf_rc *rc, kb *b, unsigned i, const char *bx)
{
    const struct wf_plan *w = rc->w;
    if (w->table[i]) {
        const char *tbl = rc->h && rc->h->table_name
                        ? rc->h->table_name(rc->h->u, w->table[i]) : NULL;
        if (!tbl || !*tbl)
            return kit_fail(rc->art, "window floor: no table name for the offered table %u "
                            "(`table_name`)", w->table[i]);
        kb_printf(b, "%s[%s]", tbl, bx);
        rc->used |= PARAM_S;
        return 0;
    }
    if (kit_set_test(b, w->set[i], bx)) rc->used |= PARAM_S;
    return 0;
}

/* Position i's membership test of its byte, `S[C + off]`. */
int wf_member(wf_rc *rc, kb *b, unsigned i)
{
    kb byte;
    kb_init(&byte, rc->art->a);
    kb_printf(&byte, "%s[", rc->S);
    wf_at(&byte, rc->C, rc->w->off[i]);
    kb_puts(&byte, "]");
    return wf_member_of(rc, b, i, byte.p ? byte.p : "0");
}

/* THE HOISTED CORE BOUND's upper half, the candidate loop's condition:
 * `C + chi < N` (the largest core offset), or `C <= N` with none >= 0. */
void wf_bound(const wf_rc *rc, kb *cond)
{
    const struct wf_plan *w = rc->w;
    if (w->ncore && w->chi >= 0) {
        kb_puts(cond, rc->C);
        if (w->chi) kb_printf(cond, " + %d", w->chi);
        kb_printf(cond, " < %s", rc->N);
    } else {
        kb_printf(cond, "%s <= %s", rc->C, rc->N);
    }
}

/* Its lower half, the test's first conjunct where a core offset is < 0
 * (`C >= |clo|`, or `C >= F + |clo|`): 1 iff written. */
int wf_lower(wf_rc *rc, kb *t)
{
    const struct wf_plan *w = rc->w;
    if (!w->ncore || w->clo >= 0) return 0;
    kb_printf(t, "%s >= ", rc->C);
    if (w->wfloor == MF_WFLOOR_EXPR) { kb_printf(t, "%s + ", rc->FL); rc->used |= PARAM_FL; }
    kb_printf(t, "%d", -w->clo);
    return 1;
}

/* Position i's test at C: a core position by membership (the bound placed
 * it inside the subject), any other by the THREE-WAY guard: off the subject
 * it passes, inside [0, F) it is pcrec's edge (fails), else membership. */
int wf_pos_test(wf_rc *rc, kb *t, unsigned i)
{
    int32_t d = rc->w->off[i];
    int expr = rc->w->wfloor == MF_WFLOOR_EXPR;
    if (rc->w->core[i]) return wf_member(rc, t, i);
    if (d >= 0) {
        /* off the subject past n passes; [0, F) lies below lo <= c */
        kb_puts(t, "(");
        wf_at(t, rc->C, d);
        kb_printf(t, " >= %s || ", rc->N);
        if (wf_member(rc, t, i)) return -1;
        kb_puts(t, ")");
        return 0;
    }
    kb_printf(t, "(%s < %d || ", rc->C, -d);
    if (expr) {
        kb_printf(t, "(%s >= %s + %d && ", rc->C, rc->FL, -d);
        rc->used |= PARAM_FL;
    }
    if (wf_member(rc, t, i)) return -1;
    kb_puts(t, expr ? "))" : ")");
    return 0;
}

/* The loop over tested entries `i` .. `i + len - 1` into `t`: one statement
 * expression whose value is 1 iff every byte `S[C + J]`, J over the
 * stretch's offsets, is a member (the stretch is core: the hoisted bound
 * placed every byte inside the subject, as a run compare's). */
static int wf_loop(wf_rc *rc, kb *t, unsigned i, unsigned len)
{
    int32_t lo = rc->w->off[i], end = lo + (int32_t)len;
    kb byte;
    kb_init(&byte, rc->art->a);
    kb_printf(&byte, "%s[%s + %s]", rc->S, rc->C, rc->J);
    kb_printf(t, "({ size_t %s = %d; for (; %s < %d; %s++) if (!", rc->J, lo, rc->J, end, rc->J);
    if (wf_member_of(rc, t, i, byte.p ? byte.p : "0")) return -1;
    kb_printf(t, ") break; %s == %d; })", rc->J, end);
    return 0;
}

/* A stretch's text in form H(h) (I: h past every offset; L: h 0), the
 * rows' render column but V's: its entries at offsets below h as lone
 * tests, then one loop over the rest where two or more remain (one left is
 * a lone test), joined by `&&`. The extent is the stored k alone. */
int wf_span_h(wf_rc *rc, kb *t, const struct wf_stretch *st)
{
    const struct wf_plan *w = rc->w;
    unsigned a = st->i, end = st->i + st->k;
    while (a < end && w->off[a] < st->h) a++;
    if (end - a < 2) a = end;
    for (unsigned i = st->i; i < a; i++) {
        if (i > st->i) kb_puts(t, " && ");
        if (wf_pos_test(rc, t, i)) return -1;
    }
    if (a == end) return 0;
    if (a > st->i) kb_puts(t, " && ");
    return wf_loop(rc, t, a, end - a);
}


/* The statement expression's head: `({ ` and the hooks as locals, the
 * subject where `s` is read and the floor's F where `fl` is. */
void wf_open(const wf_rc *rc, kb *e, int s, int fl)
{
    const mf_hooks *h = rc->h;
    kb_puts(e, "({ ");
    if (s) kb_printf(e, "const unsigned char *%s = (const unsigned char *)(%s); ", rc->S, h->s);
    kb_printf(e, "size_t %s = %s; size_t %s = %s; ", rc->N, h->n, rc->LO, h->lo);
    if (fl) kb_printf(e, "size_t %s = %s; ", rc->FL, h->floor);
}

/* The candidate loop's state: the candidate C from LO, the found flag F. */
void wf_cand(const wf_rc *rc, kb *e)
{
    kb_printf(e, "size_t %s = %s; int %s = 0; ", rc->C, rc->LO, rc->F);
}

/* Its tail: the first candidate or `miss` (`want_value`), else whether one
 * exists. */
void wf_close(const wf_rc *rc, kb *e, int want_value)
{
    if (want_value) kb_printf(e, "%s ? %s : (%s); })", rc->F, rc->C, kit_miss(rc->h));
    else            kb_printf(e, "%s; })", rc->F);
}

/* S-restart's text, the resume both loops share: C + 1, the floor's (every
 * T-FIND row's but D-hors's, whose stream is S-shift). */
void resume_next(const wf_rc *rc, kb *b)
{
    kb_printf(b, "%s++", rc->C);
}


/* THE EMPTY RANGE (wf_plan's `hy`): no candidate can hold a verify-YES core
 * position at or past n; with none at offset >= 0, lo > n. */
static void wf_nonempty(const wf_rc *rc, kb *b)
{
    const struct wf_plan *w = rc->w;
    if (!w->hy_set)   kb_printf(b, "(%s) <= (%s)", rc->h->lo, rc->h->n);
    else if (!w->hy)  kb_printf(b, "(%s) < (%s)", rc->h->lo, rc->h->n);
    else              kb_printf(b, "(%s) + %d < (%s)", rc->h->lo, w->hy, rc->h->n);
}

/* Refuses a use missing a hook the family's text reads: `s`, `n`, `lo`, and
 * `floor` under an expression floor. 0, or -1 recorded. */
int wf_need(mf_art *art, const mf_hooks *h, const site_rec *r)
{
    if (!h || !h->s || !h->n || !h->lo)
        return kit_fail(art, "window floor: a use needs the `s`, `n` and `lo` hooks");
    if (r->site.wfloor == MF_WFLOOR_EXPR && !h->floor)
        return kit_fail(art, "window floor: an expression floor needs the `floor` hook");
    return 0;
}

/* THE STATEMENT FRAME, the floor's and E-find's (`who` names the row in a
 * refusal): ON_MISS, `if ([nonempty && ]!found) { on_miss }`; ASSIGN,
 * `result = value;` then the on_miss test, under NOP's nonempty guard. The
 * search is `expr`'s statement expression. */
int wf_frame(wf_rc *rc, const mf_site *s, const char *who,
                    int (*expr)(wf_rc *rc, mf_sink *o, int want_value), mf_sink *o)
{
    mf_art *art = rc->art;
    const mf_hooks *h = rc->h;
    const char *ind = h->indent ? h->indent : "";
    int nop = s->empty == MF_EMPTY_NOP;
    kb ne, b;
    kb_init(&ne, art->a);
    kb_init(&b, art->a);
    wf_nonempty(rc, &ne);
    const char *nep = ne.p ? ne.p : "1";
    if (s->handoff == MF_H_ON_MISS) {
        if (!h->on_miss) return kit_fail(art, "%s: ON_MISS needs the `on_miss` hook", who);
        kb_printf(&b, "%sif (%s%s!", ind, nop ? nep : "", nop ? " && " : "");
        if (wf_put(art, o, &b) || expr(rc, o, 0)) return -1;
        kb_init(&b, art->a);
        kb_printf(&b, ") {\n%s    %s\n%s}\n", ind, h->on_miss, ind);
        return wf_put(art, o, &b);
    }
    if (!h->result || !kit_miss(h))
        return kit_fail(art, "%s: ASSIGN needs the `result` and `miss` hooks", who);
    if (kit_nop_decl(s, h))
        return kit_fail(art, "%s: a NOP ASSIGN cannot declare its result", who);
    const char *in = ind;
    if (nop) {
        kb deeper;
        kb_init(&deeper, art->a);
        kb_printf(&b, "%sif (%s) {\n", ind, nep);
        kb_printf(&deeper, "%s    ", ind);
        in = deeper.p ? deeper.p : ind;
    }
    kb_printf(&b, "%s%s%s = ", in, h->result_decl ? h->result_decl : "", h->result);
    if (wf_put(art, o, &b) || expr(rc, o, 1)) return -1;
    kb_init(&b, art->a);
    kb_puts(&b, ";\n");
    if (h->on_miss)
        kb_printf(&b, "%sif (%s == (%s)) {\n%s    %s\n%s}\n", in, h->result, kit_miss(h), in,
                  h->on_miss, in);
    if (nop) kb_printf(&b, "%s}\n", ind);
    return wf_put(art, o, &b);
}
