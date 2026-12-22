/* src/facts/desc.c — [RUN-POS-SET] stage 2p: the fixed-width piece
 * description's arm combinators (desc.h; docs/design/alt_normal_form.md
 * §3.4-§3.5).
 *
 * The arms:
 *   unit  the empty string: one group, width 0 (CAT's identity; the walk
 *         seeds its accumulator with it, and T3's row E-1 passes it for an
 *         `A_EMPTY` node)
 *   zero  a node other than the empty string that consumes nothing (an
 *         assertion, `\G`, `\K`, a check callout, a lookaround read as no
 *         body: span_arms §4.1 E-4/E-5): one group,
 *         width 0, NOT exact (its strings are a subset of the empty
 *         string's), so a group built through it is not exact either
 *   pos   one position: one group, width 1, exact
 *   cat   the PRODUCT: every left group before every right group, widths
 *         add, positions concatenate; groups of one total width hull-merge
 *   alt   the UNION of the two group lists; same-width groups hull-merge
 *   pow   `k` copies: cat applied `k` times (span_arms §3.1 point 1, the
 *         REP arm of an exact repeat `X{k}`)
 *   none  a wall: no description, and none for anything built on it
 *
 * A HULL MERGE of two groups of one width is the position-wise union of the
 * positions both store (right-aligned: both store the LAST positions of
 * their width). It is a superset of the two, which is the statement a group
 * makes. It stays EXACT only where both are exact and they differ in at most
 * one position, the one case where the product of the unions is the union
 * of the products (rule M's fact, §3.2).
 *
 * Bounds: over `max_groups` groups the description is dropped (`PD_OVER`):
 * sound, a reader then has today's single run. A width saturates at
 * `PCREC_W_UNBOUNDED` (`pcrec_sat_add`/`pcrec_sat_mul`, the run walk's own
 * width arithmetic) and a saturated width is a wall: it is no fixed length. Each group stores at most
 * `max_pos` positions, its LAST ones: the walk builds right to left, so a
 * full group is reused whole by every step to its left (no copy), and a
 * suffix of a piece is a piece.
 *
 * WHICH arm a node takes is THE DESCRIPTION'S PER-KIND RULE
 * (`pcrec_pd_node`, its repeat decision `pcrec_pd_rep_form`), spelled once
 * here for every walker of the description, as the head's is
 * (`pcrec_ph_node`); the byte alphabet (`pcrec_pd_bytes`) sits beside it.
 *
 * THE ADJACENCY HEAD (`PdHead`, desc.h) is the second column: FIRST
 * positions, read through zero-width nodes, with the consumed width range and
 * WRITES. Its combinators sit after the description's. */
#include <string.h>

#include "core/internal.h"
#include "facts/desc.h"

PdDesc pcrec_pd_unit(void)
{
    static const void *nopos[1];
    static PdGroup g = { 0, 0, true, nopos };
    return (PdDesc){ 1, 0, &g };
}

PdDesc pcrec_pd_zero(void)
{
    static const void *nopos[1];
    static PdGroup g = { 0, 0, false, nopos };
    return (PdDesc){ 1, 0, &g };
}

PdDesc pcrec_pd_none(void)
{
    return (PdDesc){ -1, PD_WALL, NULL };
}

PdDesc pcrec_pd_pos(Ctx *cx, const void *pos)
{
    PdGroup *g = pcrec_arena_alloc(&cx->arena, sizeof *g);
    const void **p = pcrec_arena_alloc(&cx->arena, sizeof *p);
    p[0] = pos;
    *g = (PdGroup){ 1, 1, true, p };
    return (PdDesc){ 1, 0, g };
}

/* `l` followed by `r`, as one group: `r`'s stored positions, preceded by
 * as many of `l`'s last ones as fit, where `r` stores its whole width (a
 * truncated `r` has a gap before its first stored position). */
static PdGroup pd_cat_group(Ctx *cx, const PdCfg *c, const PdGroup *l,
                            const PdGroup *r)
{
    PdGroup o = { pcrec_sat_add(l->w, r->w, PCREC_W_UNBOUNDED), r->n, false, r->pos };
    if (r->n == r->w && r->n < c->max_pos && l->n > 0) {
        int k = l->n < c->max_pos - r->n ? l->n : c->max_pos - r->n;
        const void **p = pcrec_arena_alloc(&cx->arena, (size_t)(k + r->n) * sizeof *p);
        memcpy(p, l->pos + (l->n - k), (size_t)k * sizeof *p);
        memcpy(p + k, r->pos, (size_t)r->n * sizeof *p);
        o.pos = p;
        o.n = k + r->n;
    }
    o.exact = l->exact && r->exact && o.n == o.w;
    return o;
}

/* The hull merge of two groups of one width (the header's statement). */
static PdGroup pd_hull(Ctx *cx, const PdCfg *c, const PdGroup *a,
                       const PdGroup *b)
{
    int n = a->n < b->n ? a->n : b->n, diff = 0;
    const void **p = pcrec_arena_alloc(&cx->arena, (size_t)(n ? n : 1) * sizeof *p);
    for (int i = 0; i < n; i++) {
        const void *x = a->pos[a->n - n + i], *y = b->pos[b->n - n + i];
        if (!c->alpha->same(x, y)) diff++;
        p[i] = c->alpha->join(cx, x, y);
    }
    return (PdGroup){ a->w, n, a->exact && b->exact && n == a->w && diff <= 1, p };
}

/* `g[0..n)` sorted by width, equal widths hull-merged, into a description;
 * over the group bound, none; a saturated width, a wall. */
static PdDesc pd_norm(Ctx *cx, const PdCfg *c, PdGroup *g, int n)
{
    for (int i = 0; i < n; i++)
        if (g[i].w >= PCREC_W_UNBOUNDED) return pcrec_pd_none();
    for (int i = 1; i < n; i++)
        for (int j = i; j > 0 && g[j - 1].w > g[j].w; j--) {
            PdGroup t = g[j]; g[j] = g[j - 1]; g[j - 1] = t;
        }
    int m = 0;
    for (int i = 0; i < n; i++) {
        if (m && g[m - 1].w == g[i].w) g[m - 1] = pd_hull(cx, c, &g[m - 1], &g[i]);
        else g[m++] = g[i];
    }
    if (m > c->max_groups) return (PdDesc){ -1, PD_OVER, NULL };
    return (PdDesc){ m, 0, g };
}

/* A description that reached either side's drop stays dropped. Its reason
 * does not depend on which side dropped (review r5 CONTRACT-2): a WALL on
 * either side wins, since no count of lengths makes a part without a fixed
 * length describable, so one language lists one reason however it is
 * spelled. */
static bool pd_dropped(PdDesc l, PdDesc r, PdDesc *o)
{
    if (l.ng >= 0 && r.ng >= 0) return false;
    bool wall = (l.ng < 0 && l.why == PD_WALL) || (r.ng < 0 && r.why == PD_WALL);
    *o = (PdDesc){ -1, wall ? PD_WALL : PD_OVER, NULL };
    return true;
}

PdDesc pcrec_pd_cat(Ctx *cx, const PdCfg *c, PdDesc l, PdDesc r)
{
    PdDesc o;
    if (pd_dropped(l, r, &o)) return o;
    /* The unit is the identity; a `zero` group is not, since the product
     * below carries its inexactness into every group. */
    if (l.ng == 1 && l.g[0].w == 0 && l.g[0].exact) return r;
    if (r.ng == 1 && r.g[0].w == 0 && r.g[0].exact) return l;
    long long n = (long long)l.ng * r.ng;
    if (n > c->max_groups * (long long)c->max_groups)
        return (PdDesc){ -1, PD_OVER, NULL };
    PdGroup *g = pcrec_arena_alloc(&cx->arena, (size_t)n * sizeof *g);
    int k = 0;
    for (int i = 0; i < l.ng; i++)
        for (int j = 0; j < r.ng; j++) g[k++] = pd_cat_group(cx, c, &l.g[i], &r.g[j]);
    return pd_norm(cx, c, g, k);
}

PdDesc pcrec_pd_alt(Ctx *cx, const PdCfg *c, PdDesc l, PdDesc r)
{
    PdDesc o;
    if (pd_dropped(l, r, &o)) return o;
    PdGroup *g = pcrec_arena_alloc(&cx->arena, (size_t)(l.ng + r.ng) * sizeof *g);
    memcpy(g, l.g, (size_t)l.ng * sizeof *g);
    memcpy(g + l.ng, r.g, (size_t)r.ng * sizeof *g);
    return pd_norm(cx, c, g, l.ng + r.ng);
}

/* `d` repeated `k` times (`k >= 0`; 0 copies is the unit): cat applied once
 * per copy, stopping where the rest is known without the walk. A dropped
 * description stays dropped, and every power of one width-0 group is the
 * unit at once (`pcrec_pd_cat` treats that group as its identity). A single group that stores no more than its
 * LAST `max_pos` positions already (full, or truncated) keeps them under
 * every further copy of a single-group `d` (`pd_cat_group` prepends only
 * to a group stored whole and short of the bound), so the remaining copies
 * add width alone, saturating as cat's widths do, and its strings are no
 * longer its positions' product. A description of two or more widths gains
 * a width per copy and reaches `max_groups` (`PD_OVER`) within that many
 * copies. So the loop is bounded by the two bounds, never by `k`. */
PdDesc pcrec_pd_pow(Ctx *cx, const PdCfg *c, PdDesc d, int k)
{
    PdDesc o = pcrec_pd_unit();
    if (d.ng == 1 && d.g[0].w == 0) return o;
    for (int i = 0; i < k; i++) {
        if (o.ng < 0) return o;
        if (d.ng == 1 && o.ng == 1 &&
            (o.g[0].n == c->max_pos || o.g[0].n < o.g[0].w)) {
            PdGroup *g = pcrec_arena_alloc(&cx->arena, sizeof *g);
            *g = o.g[0];
            g->w = pcrec_sat_add(g->w, pcrec_sat_mul(k - i, d.g[0].w, PCREC_W_UNBOUNDED), PCREC_W_UNBOUNDED);
            g->exact = false;
            return g->w >= PCREC_W_UNBOUNDED ? pcrec_pd_none() : (PdDesc){ 1, 0, g };
        }
        o = pcrec_pd_cat(cx, c, d, o);
    }
    return o;
}

/* ---- the byte alphabet ----------------------------------------------- */

/* The union of two byte positions: an argument where it equals the union
 * (no allocation), else a new set. */
static const void *pd_byte_join(Ctx *cx, const void *a, const void *b)
{
    const unsigned char *x = a, *y = b;
    bool xs = true, ys = true;
    for (int i = 0; i < 32; i++) {
        if (y[i] & ~x[i]) xs = false;
        if (x[i] & ~y[i]) ys = false;
    }
    if (xs) return a;
    if (ys) return b;
    unsigned char *u = pcrec_arena_alloc(&cx->arena, 32);
    for (int i = 0; i < 32; i++) u[i] = x[i] | y[i];
    return u;
}

/* Two byte positions hold the same bytes. */
static bool pd_byte_same(const void *a, const void *b)
{
    return memcmp(a, b, 32) == 0;
}

const PdAlpha pcrec_pd_bytes = { pd_byte_join, pd_byte_same };

/* ---- the description's per-kind rule --------------------------------- */

/* The one body of a one-body kind (a group, an atomic group, a repeat). A
 * NULL here is the caller's mismatch: a loud internal error. */
static const PdDesc *pd_body(Ctx *cx, const Ast *a, const PdDesc *body)
{
    if (!body)
        pcrec_ctx_fail(cx, 0, "internal error: the description's per-kind rule "
                       "got no body for a one-body node (kind %d)", (int)a->k);
    return body;
}

/* The repeat decision (desc.h). "Every group has width 0" reads the WIDEST
 * group (`pd_norm` sorts by width); a body with no description (a wall, or
 * over the group bound) has no groups, and the test must not hold of it
 * vacuously, or `xy(?:b*){2}(?:zw|u)` would join across a consuming repeat. */
PdRepForm pcrec_pd_rep_form(const Ast *a, PdDesc body)
{
    if (body.ng >= 1 && body.g[body.ng - 1].w == 0) return PD_REP_UNIT;
    return a->u.rep.rmin == a->u.rep.rmax ? PD_REP_POW : PD_REP_NONE;
}

/* The description a repeat decision `f` writes for the repeat `a` of body
 * description `body`: the unit, the body's `rmin` copies, or none. */
PdDesc pcrec_pd_of_rep(Ctx *cx, const PdCfg *c, const Ast *a, PdRepForm f,
                       PdDesc body)
{
    switch (f) {
    case PD_REP_UNIT: return pcrec_pd_unit();
    case PD_REP_POW:  return pcrec_pd_pow(cx, c, body, a->u.rep.rmin);
    case PD_REP_NONE: return pcrec_pd_none();
    }
    return pcrec_pd_none();   /* unreachable under -Wswitch */
}

/* `d` as the description of a node whose strings are some of `d`'s: the same
 * groups, none exact (`zero`'s argument). */
static PdDesc pd_inexact(Ctx *cx, PdDesc d)
{
    if (d.ng <= 0) return d;
    PdGroup *g = pcrec_arena_alloc(&cx->arena, (size_t)d.ng * sizeof *g);
    memcpy(g, d.g, (size_t)d.ng * sizeof *g);
    for (int i = 0; i < d.ng; i++) g[i].exact = false;
    d.g = g;
    return d;
}

/* THE DESCRIPTION'S PER-KIND RULE (desc.h): node `a`'s description from its
 * body's `body` (NULL for a leaf) and the caller's position `pos` for a leaf
 * that consumes one symbol. Which leaf is a position is the ALPHABET's fact,
 * the caller's answer (`A_WCLASS` as `A_CLASS`, as the head's rule reads it).
 * A zero-width node other than the empty string is `zero`: its strings are a
 * subset of the empty string's, so it is not CAT's identity. */
PdDesc pcrec_pd_node(Ctx *cx, const PdCfg *c, const Ast *a, const PdDesc *body,
                     const void *pos)
{
    switch (a->k) {
    case A_CLASS:
        return pos ? pcrec_pd_pos(cx, pos) : pcrec_pd_none();
    case A_WCLASS:    /* its own arm: never shares A_CLASS's (wclass census [5b]) */
        return pos ? pcrec_pd_pos(cx, pos) : pcrec_pd_none();
    case A_EMPTY:
        return pcrec_pd_unit();
    case A_EOL:
    case A_CTX:
    case A_GSTART:
    case A_KRESET:
    case A_LOOK:
        return pcrec_pd_zero();
    case A_CALLOUT:
        if (pcrec_ast_row(a).text == KTEXT_ANY) return pcrec_pd_none();
        return pcrec_pd_zero();
    case A_BREF:
    case A_VAR:
    case A_CALL:
        return pcrec_pd_none();
    case A_CAP:
    case A_ATOMIC:
        return *pd_body(cx, a, body);
    case A_REP: {
        PdDesc b = *pd_body(cx, a, body);
        return pcrec_pd_of_rep(cx, c, a, pcrec_pd_rep_form(a, b), b);
    }
    case A_CAT:
    case A_ALT:
        pcrec_ctx_fail(cx, 0, "internal error: a %s spine reached the description's "
                       "per-kind rule; its walker folds it with pcrec_pd_%s",
                       a->k == A_CAT ? "CAT" : "ALT", a->k == A_CAT ? "cat" : "alt");
    case A_BOOL:         /* the left operand's strings, less some: never exact */
        return pd_inexact(cx, *pd_body(cx, a, body));
    }
    return pcrec_pd_none();   /* unreachable under -Wswitch */
}

/* ---- the adjacency head ---------------------------------------------- */

PdHead pcrec_ph_unit(void)
{
    return (PdHead){ 0, true, true, false, 0, 0, NULL };
}

PdHead pcrec_ph_pos(Ctx *cx, const void *pos)
{
    const void **p = pcrec_arena_alloc(&cx->arena, sizeof *p);
    p[0] = pos;
    return (PdHead){ 1, true, true, false, 1, 1, p };
}

PdHead pcrec_ph_wall(long long minw, bool bounded, long long maxw, bool writes)
{
    return (PdHead){ 0, false, bounded, writes, minw, bounded ? maxw : 0, NULL };
}

/* `l` followed by `r`: `l`'s head, continued by `r`'s where `l` is closed. */
PdHead pcrec_ph_cat(Ctx *cx, const PdCfg *c, PdHead l, PdHead r)
{
    PdHead o = l;
    o.writes = l.writes || r.writes;
    o.minw = l.minw + r.minw;
    o.bounded = l.bounded && r.bounded;
    o.maxw = o.bounded ? l.maxw + r.maxw : 0;
    if (!l.closed) return o;
    int k = r.h < c->max_pos - l.h ? r.h : c->max_pos - l.h;
    if (k > 0 && l.h == 0) {
        o.pos = r.pos;
    } else if (k > 0) {
        const void **p = pcrec_arena_alloc(&cx->arena, (size_t)(l.h + k) * sizeof *p);
        memcpy(p, l.pos, (size_t)l.h * sizeof *p);
        memcpy(p + l.h, r.pos, (size_t)k * sizeof *p);
        o.pos = p;
    }
    o.h = l.h + k;
    o.closed = r.closed && k == r.h;
    return o;
}

/* `l` or `r`: the position-wise union over the heads both have. */
PdHead pcrec_ph_alt(Ctx *cx, const PdCfg *c, PdHead l, PdHead r)
{
    int h = l.h < r.h ? l.h : r.h;
    const void **p = NULL;
    if (h > 0) {
        p = pcrec_arena_alloc(&cx->arena, (size_t)h * sizeof *p);
        for (int i = 0; i < h; i++) p[i] = c->alpha->join(cx, l.pos[i], r.pos[i]);
    }
    bool bounded = l.bounded && r.bounded;
    return (PdHead){ h, l.closed && r.closed && l.minw == r.minw, bounded,
                     l.writes || r.writes, l.minw < r.minw ? l.minw : r.minw,
                     bounded ? (l.maxw > r.maxw ? l.maxw : r.maxw) : 0, p };
}

/* `x * k` for a head width, false past `PCREC_W_UNBOUNDED` (then the width
 * is unbounded): `pcrec_sat_mul` with its ceiling one PAST ours, so a product
 * of exactly the ceiling is still a width (the `<=` boundary). `*out` is
 * written only on success. */
static bool ph_wmul(long long x, int k, long long *out)
{
    long long p = pcrec_sat_mul(x, k, PCREC_W_UNBOUNDED + 1);
    if (p > PCREC_W_UNBOUNDED) return false;
    *out = p;
    return true;
}

/* The one body of a one-body kind (a lookaround, a group, an atomic group, a
 * repeat). Which kinds pass one is the caller's kind list, so a NULL here is
 * a caller's mismatch: a loud internal error, not a NULL dereference. */
static const PdHead *ph_body(Ctx *cx, const Ast *a, const PdHead *body)
{
    if (!body)
        pcrec_ctx_fail(cx, 0, "internal error: the head's per-kind rule got no "
                       "body for a one-body node (kind %d)", (int)a->k);
    return body;
}

/* A leaf that consumes one symbol: the caller's position, or a wall. */
static PdHead ph_leaf(Ctx *cx, const Ast *a, PhLeafPos pos, void *env)
{
    const void *p = pos(env, a);
    return p ? pcrec_ph_pos(cx, p) : pcrec_ph_wall(0, false, 0, true);
}

/* THE HEAD'S PER-KIND RULE (span_arms §14.3 D-10, register row 27): node
 * `a`'s adjacency head, given its body's head `body` (NULL for a leaf) and
 * the caller's position reader `pos` for a leaf that consumes one symbol
 * (NULL from it = no position here: a wall). A zero-width node is read
 * THROUGH; a repeat contributes no head (FIX-1: `rmin >= 1` included, a REP
 * head waits for [REPEAT-RUN] R2) but its widths; a backreference, a
 * variable, a `consume` callout and a call have no head and unknown writes;
 * a call reads no cached field (FIX-3: unset before the call graph). The
 * caller walks: it folds a CAT or ALT spine itself with `pcrec_ph_cat` /
 * `pcrec_ph_alt`, so those two kinds never reach here. Which leaf is a
 * position is the ALPHABET's fact, `pos`'s answer (`A_WCLASS`: a wall at
 * code-point level, a position at byte level). */
PdHead pcrec_ph_node(Ctx *cx, const Ast *a, const PdHead *body,
                     PhLeafPos pos, void *env)
{
    /* [CHECKERS] U7b the kind-level half is the row's TEXT column (register
     * row 5): a kind that adds no text is read THROUGH, one of unknown text
     * is a wall. Only what the node itself WRITES is asked here. */
    switch (pcrec_ast_row(a).text) {
    case KTEXT_ZERO: {
        PdHead u = pcrec_ph_unit();
        if (a->k == A_KRESET) u.writes = true;   /* moves the match's reported start */
        if (a->k == A_LOOK) u.writes = ph_body(cx, a, body)->writes;
        return u;
    }
    case KTEXT_ANY:
        return pcrec_ph_wall(0, false, 0, true);
    case KTEXT_OWN:
        break;
    }
    switch (a->k) {
    case A_CLASS:
        return ph_leaf(cx, a, pos, env);
    case A_WCLASS:    /* its own arm: never shares A_CLASS's (wclass census [5b]) */
        return ph_leaf(cx, a, pos, env);
    case A_EMPTY: case A_EOL: case A_CTX: case A_GSTART: case A_KRESET:
    case A_LOOK: case A_CALLOUT: case A_BREF: case A_VAR:
        break;        /* answered by the row above */
    case A_CALL:
        return pcrec_ph_wall(0, false, 0, true);
    /* the left operand's head; a filter may hold a group, unseen here */
    case A_BOOL:
    case A_CAP: {
        PdHead b = *ph_body(cx, a, body);
        b.writes = true;
        return b;
    }
    case A_ATOMIC:
        return *ph_body(cx, a, body);
    case A_REP: {
        long long lo = 0, hi = 0;
        body = ph_body(cx, a, body);
        if (!ph_wmul(body->minw, a->u.rep.rmin, &lo)) lo = PCREC_W_UNBOUNDED;
        bool bounded = body->bounded && a->u.rep.rmax >= 0 &&
                       ph_wmul(body->maxw, a->u.rep.rmax, &hi);
        return pcrec_ph_wall(lo, bounded, hi, body->writes);
    }
    case A_CAT:
    case A_ALT:
        pcrec_ctx_fail(cx, 0, "internal error: a %s spine reached the head's "
                       "per-kind rule; its walker folds it with pcrec_ph_%s",
                       a->k == A_CAT ? "CAT" : "ALT", a->k == A_CAT ? "cat" : "alt");
    }
    return pcrec_ph_wall(0, false, 0, true);   /* unreachable under -Wswitch */
}

/* A described subtree's LAST positions as a head (desc.h): every width group
 * reversed, the groups united by `pcrec_ph_alt`. A group stores its last
 * positions (`max_pos` at most) contiguous to its end, so reading it backwards
 * from its end is exact whatever it stores; `closed` where it stores its
 * whole width. */
PdHead pcrec_pd_tail_head(Ctx *cx, const PdCfg *c, PdDesc d)
{
    if (d.ng < 1) return pcrec_ph_wall(0, false, 0, false);
    PdHead o = pcrec_ph_unit();
    for (int i = 0; i < d.ng; i++) {
        const PdGroup *g = &d.g[i];
        const void **p = NULL;
        if (g->n > 0) {
            p = pcrec_arena_alloc(&cx->arena, (size_t)g->n * sizeof *p);
            for (int k = 0; k < g->n; k++) p[k] = g->pos[g->n - 1 - k];
        }
        PdHead h = { g->n, g->n == g->w, true, false, g->w, g->w, p };
        o = i == 0 ? h : pcrec_ph_alt(cx, c, o, h);
    }
    return o;
}
