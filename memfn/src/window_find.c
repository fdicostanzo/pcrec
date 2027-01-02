/* SPDX-License-Identifier: 0BSD
 * Provenance: original pcrec-memory-functions text (memfn/PROVENANCE.md).
 *
 * memfn/src/window_find.c — E-FIND's TEXT (D172 S3): the B rows' functions, its contract and its arm wf_find_arm.
 */
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "kit.h"
#include "window.h"

/* ---- E-FIND's TEXT (D172 S3; window_site.md §2 phase 2) ---------------------
 *
 * The floor's candidate loop with the stop's FIND at its head, in the
 * floor's STMT frame (wf_frame; E-find's contract is STMT/ASSIGN), its
 * search one statement expression:
 *
 *   ({ S, N, LO[, FL]; size_t C = LO; int F = 0;[ B's state;][ RAISE;]
 *      for (;;) { B; if (!(BOUND)) break; if (TEST) { F = 1; break; } C++; }
 *      F ? C : miss; })
 *
 *   RAISE  where a core offset is < 0: C raised to the bound's lower half
 *          (`|clo|`, or F + |clo| under an expression floor), ONCE: every
 *          resume only moves C forward, so the TEST drops the lower half
 *          and a stop below the candidate reads at or past max(F, 0).
 *
 *   B      the FIND of the stop d*: Table B's pick, by its renderer row
 *          (ren_search), written inline in the loop, or, where THE FUNCTION
 *          SLOT's row holds over it (window_ren.c ren_fn[]: walk-fn, over a
 *          WALK whose stop reads no host-offered table; walk_vector.md §0,
 *          §3.4), as the use `<UP>_MF<h>_WV(S, N, C) ` of a file-scope
 *          macro whose body is the search row's own find, byte for byte
 *          (wf_fn_define). B-memchr (LIBC, D1; LIBC_BACK, D1c): one `memchr`
 *          for the stop's byte from C + d*, a miss leaving the loop.
 *          B-walk-table (WALK, R-62; above B-walk where the stop has no
 *          offered table and its test writes WF_WALK_TABLE_CMPS compares
 *          or more): B-walk's walk on its own cursor K over a 256-byte
 *          table of the stop's set at file scope. B-walk (WALK, R7w or
 *          D1w, everywhere else): C advanced while the byte at C + d*
 *          lies inside the subject and outside the stop's set (C-table or
 *          C-own). B-pair (PAIR): fn-pair's two `memchr` streams, one per
 *          byte of the stop's two-member set, each kept as its frontier
 *          (`ha`, `hb`, raised to C + d* once it passes them) and searched
 *          in bounded look-aheads, the lower frontier first (kit.h's
 *          ofs_pair); C becomes the nearer hit less d*, a miss on both
 *          leaving the loop. A stop below the candidate
 *          (d* < 0, a FAILS before-side; never PAIR's) is a core offset, so
 *          RAISE placed C + d* at or past max(F, 0). Each way C becomes the
 *          first candidate at or past C whose stop byte holds.
 *   BOUND  the floor's hoisted core bound, upper half (`C + chi < N`, or
 *          `C <= N` where no core offset is >= 0); the stop is a core
 *          position, so a find past the subject fails it too.
 *   TEST   the floor's test less the stop where C-stop dropped it (B proved
 *          it): wf_test_to, a C-run stretch as ONE run compare (runcmp.c's
 *          rows).
 *   C++    the resume, C + 1 (resume_next).
 * Under D-HORS (T-FIND's first row; B-hors) B is replaced: BOUND first, then
 * the window's last position `hl` probed into `b`; a byte outside its tested
 * set resumes at C + sh[b] at once, and so does a candidate whose TEST fails
 * (TEST less the probed position, which the probe proved). sh[] is a
 * file-scope table the define writes.
 * Under B-FN (PAIR, where the plan IS the offset-skip function's predicate)
 * B, C and the resume are that function's (ofsskip.c: fn-pair's body, and its
 * PREFIX SIMD rows under -fmemfn-simd), defined at file scope as
 * `<prefix>_mf<handle>_ofsskip` (pcrec's FUNC suffix for that function, the
 * one D155's routing rule reads); the expression is its call, `n` read as
 * the miss. Every name is `<prefix>_mf<handle>_*`, as the floor's.
 * Under THE LOOP SLOT (walk-loop, R-67: window_ren.c ren_loop[]) the whole
 * `for (;;) { .. }` is the use `<UP>_MF<h>_WL(S, N, C, F) ` of a file-scope
 * macro defined by wf_loop_define, after RAISE as before. */

/* The declaration `const void *Q = P < N ? memchr(S + P, byte, N - P) : 0;`,
 * P = `p` (C + d). */
static void wf_b_search(const wf_rc *rc, kb *b, const char *p, int32_t d, int byte)
{
    kb_printf(b, "const void *%s = %s < %s ? memchr(%s + %s, %d, %s - %s%s%s) : 0; ",
              rc->Q, p, rc->N, rc->S, p, byte, rc->N, d ? "(" : "", p, d ? ")" : "");
}

/* B-memchr (LIBC, LIBC_BACK). */
int wf_b_memchr(wf_rc *rc, kb *b, const char *p, int32_t d)
{
    const struct wf_plan *w = rc->w;
    int a, x;
    kit_pos_shape(w->set[w->stop_ix], &a, &x);
    kb_puts(b, "{ ");
    wf_b_search(rc, b, p, d, a);
    kb_printf(b, "if (!%s) break; %s = (size_t)((const unsigned char *)%s - %s)",
              rc->Q, rc->C, rc->Q, rc->S);
    if (d > 0)      kb_printf(b, " - %d", d);
    else if (d < 0) kb_printf(b, " + %d", -d);
    kb_puts(b, "; } ");
    rc->art->includes |= MF_INC_STRING_H;
    return mf_art_note_libc(rc->art, "memchr");
}

/* B-walk (WALK). */
int wf_b_walk(wf_rc *rc, kb *b, const char *p, int32_t d)
{
    (void)d;
    kb_printf(b, "while (%s < %s && !(", p, rc->N);
    if (wf_member(rc, b, (unsigned)rc->w->stop_ix)) return -1;
    kb_printf(b, ")) %s++; ", rc->C);
    return 0;
}

/* B-walk-table (WALK, R-62; walk_table.md "The text"):
 * B-walk's find over the stop's table ST on its own cursor K,
 *   { size_t K = C; while (K + d < N && !ST[S[K + d]]) K++; C = K; }
 * The own cursor is the point: it keeps gcc from joining this step with the
 * resume after a failed window (the findwhy reading: three jumps a byte
 * where one is enough). The bound, the test and the resume are B-walk's. */
int wf_b_walk_table(wf_rc *rc, kb *b, const char *p, int32_t d)
{
    (void)p;
    kb at;
    kb_init(&at, rc->art->a);
    wf_at(&at, rc->K, d);
    if (at.oom || !at.p) return kit_fail(rc->art, WF_FIND_ID ": out of memory");
    kb_printf(b, "{ size_t %s = %s; while (%s < %s && !%s[%s[%s]]) %s++; %s = %s; } ", rc->K, rc->C,
              at.p, rc->N, rc->ST, rc->S, at.p, rc->K, rc->C, rc->K);
    rc->used |= PARAM_S;
    return 0;
}

/* B-walk-table's file-scope text (its search row's `define`): the stop's
 * table, 1 for a byte of its set, in the skip table's layout. */
int b_walk_table_define(mf_art *art, const wf_rc *rc, mf_sink *out)
{
    const struct wf_plan *w = rc->w;
    if (out->cmt_open && out->cmt_open(out->u, MF_CMT_NONESSENTIAL)) {
        out->puts(out->u, "The window search's stop table: 1 for a byte the search stops on.");
        if (out->cmt_close) out->cmt_close(out->u);
    }
    kb b;
    kb_init(&b, art->a);
    kb_printf(&b, "static const unsigned char %s[256] = {", rc->ST);
    for (unsigned x = 0; x < 256; x++)
        kb_printf(&b, "%s%d", x ? ", " : " ", kit_pos_in(w->set[w->stop_ix], x) ? 1 : 0);
    kb_puts(&b, " };\n");
    return kit_flush(art, &b, out, "mf_define");
}

/* B-pair (PAIR): the PAIR leapfrog (ofsskip.c's ofs_pair_text, fn-pair's
 * own text) over the stop's two bytes, on one line of the loop: a search
 * position past the subject leaves first (no candidate's stop lies there),
 * then C is the nearer hit less d*. */
int wf_b_pair(wf_rc *rc, kb *b, const char *p, int32_t d)
{
    const struct wf_plan *w = rc->w;
    int m[2];
    kit_pos_two(w->set[w->stop_ix], m);
    const ofs_pair t = { rc->S, rc->N, rc->HA, rc->HB, rc->WA, rc->WB, rc->E, rc->Q, rc->C, p,
                         "break", "", "", " " };
    kb_printf(b, "if (%s >= %s) break; ", p, rc->N);
    ofs_pair_text(b, &t, m, d);
    rc->art->includes |= MF_INC_STRING_H;
    return mf_art_note_libc(rc->art, "memchr");
}

/* B-pair's LOOP STATE (its search renderer row's, before RAISE): the two
 * frontiers and their look-ahead widths (ofsskip.c's ofs_pair_decl). */
void b_pair_state(wf_rc *rc, kb *b)
{
    const ofs_pair t = { .ha = rc->HA, .hb = rc->HB, .wa = rc->WA, .wb = rc->WB };
    ofs_pair_decl(b, &t);
    kb_puts(b, " ");
}

/* The stop's FIND by its search renderer row (B-pair, B-memchr,
 * B-walk-table, B-walk) at P = C + d*: the text the loop's head writes
 * inline, and the body of the walk macro (wf_fn_define). */
static int wf_srch_find(wf_rc *rc, kb *b)
{
    const struct wf_plan *w = rc->w;
    int32_t d = w->off[w->stop_ix];
    kb at;
    kb_init(&at, rc->art->a);
    wf_at(&at, rc->C, d);
    return w->srch->find(rc, b, at.p ? at.p : rc->C, d);
}

/* B: the stop's FIND, the function slot's use where its row holds (the
 * plan's `fnslot`), else the search row's find, inline. */
static int wf_find_b(wf_rc *rc, kb *b)
{
    return rc->w->fnslot ? rc->w->fnslot->find(rc, b) : wf_srch_find(rc, b);
}

/* THE WALK MACRO's use (walk-fn's find, walk_vector.md §0, §3.4.1):
 * `<UP>_MF<h>_WV(S, N, C) ` in the loop's head, the same text at every
 * layer: the name and the site's own three names, which ARE the macro's
 * parameters (the identity substitution, §0.2), with no `;` (the body is the
 * find text whole, its own `;` or `}` included, §0.3). */
int wf_fn_call(wf_rc *rc, kb *b)
{
    kb_printf(b, "%s(%s, %s, %s) ", rc->WV, rc->S, rc->N, rc->C);
    return 0;
}

/* A walk function's head and brace: `static inline __attribute__((<attrs>))
 * size_t <name>(const unsigned char *S, size_t N, size_t C)`, the site's own
 * names as its parameters (walk_vector.md §3.4.1), so `__body`'s statement
 * is the macro's use with the identity substitution. */
static void wf_fn_head(mf_sink *o, const char *attrs, const char *name, const wf_rc *rc)
{
    kit_fn_head(o, attrs, name, "", rc->S, rc->N, rc->C);
}

/* The walk selector's line writers (kit_selector): its head (always_inline)
 * and its one call line `    return <callee>(S, N, C);`. */
static int wf_fn_sel_head(const void *ctx, const char *name, mf_sink *o)
{
    wf_fn_head(o, "always_inline", name, ctx);
    return 0;
}

static int wf_fn_sel_call(const void *ctx, const char *callee, mf_sink *o)
{
    const wf_rc *rc = ctx;
    kit_out(o, "    return %s(%s, %s, %s);\n", callee, rc->S, rc->N, rc->C);
    return 0;
}

/* ---- THE WALK FORM UNDER A VECTOR LEVEL (walk_vector.md §0.5 (b), §3.4.4,
 * §4.2; R-64 U3) -------------------------------------------------------------
 *
 * THE LEVEL ROWS are the walk form's rows of the ONE (form, level) table
 * (formlevels.def `walk-vector-w32`, `-w16`, `-q16`, widest first), walked
 * by kit_walk over `wv_table` (deny, gate, then the row's predicate: the
 * art admits its level, the define sink offers the bracket, its OVER is the
 * slot row `walk-fn`, and wv_applies: its COVERS test over the stop set and
 * the fit test), and the chosen row's rungs by the kit's one ladder walker
 * (kit_rungs). Each row's membership writer, first that covers: EQ-OR where
 * the stop set has at most WF_WV_EQ members (the x86 rows), else the row's
 * own (`wv_mem`): w32 truffle (always covers), w16 ranges (at most
 * WF_WV_RMAX ranges, UNMEASURED, labelled: `vector-loop-sse2-row`), q16
 * bitmap (always). A level body is the SET-FIND KERNEL (vany.c,
 * kit_kern_level) at the site's names, its offset d and always_inline, with
 * that membership: it returns, at every input, the value the macro's loop
 * leaves in C (§3.4.4), and falls to the next lower rendered level, finally
 * to `<H>wv__body`, whose one statement is the macro's use.
 */
enum { WV_EQOR, WV_RANGES, WV_TRUFFLE, WV_BITMAP };
static const struct { uint8_t eqor, alg; } wv_mem[MF_NFORMLV] = {
    [FLV_WV_W32] = { 1, WV_TRUFFLE },
    [FLV_WV_W16] = { 1, WV_RANGES },
    [FLV_WV_Q16] = { 0, WV_BITMAP },
};
static const unsigned wv_rows[] = { FLV_WV_W32, FLV_WV_W16, FLV_WV_Q16 };
#define WV_NROWS (sizeof wv_rows / sizeof wv_rows[0])

/* Row `d`'s membership writer over the walk input `x`, or -1 where the row
 * does not cover the stop set. */
static int wv_alg(const wf_wvin *x, const mf_formdecl *d)
{
    const size_t r = (size_t)(d - mf_formlv);
    if (wv_mem[r].eqor && x->k <= WF_WV_EQ) return WV_EQOR;
    if (wv_mem[r].alg == WV_RANGES && x->nr > WF_WV_RMAX) return -1;
    return wv_mem[r].alg;
}

/* The ops each membership writer spells (r424 EMIT-1): a SHARED writer's
 * own published list (kit_eqor_ops, vs_nib_ops, vs_tbl_ops), never a copy,
 * then the walk's own ops beside it: the ranges writer (the walk's alone)
 * and the first-lane reductions truffle and the bitmap add (wv_mask). */
static const unsigned wv_own_ranges[] = { LC_TYPE, LC_SET1, LC_LOAD, LC_OR, LC_CMPEQ,
                                          LC_MOVEMASK, LC_SUB, LC_MINU };
static const unsigned wv_red_truffle[] = { LC_MOVEMASK, LC_CMPEQ, LC_SETZERO };
static const unsigned wv_red_bitmap[] = { LC_SHRN, LC_REIN16, LC_REIN64, LC_LANE64 };
#define WV_OPS(a) { a, sizeof a / sizeof a[0] }

/* One level body's membership context: the walk input, the row, its
 * membership writer and the level's cells. */
typedef struct {
    const wf_wvin *x;
    const mf_formdecl *d;
    int alg;
    const char *c[LC_NOP];
    kit_eqor e;
} wv_mctx;

static int wv_mctx_init(wv_mctx *m, const wf_wvin *x, const mf_formdecl *d)
{
    static const struct { const kit_ops *shared; kit_ops own; } ops[] = {
        [WV_EQOR] = { &kit_eqor_ops, { NULL, 0 } },
        [WV_RANGES] = { NULL, WV_OPS(wv_own_ranges) },
        [WV_TRUFFLE] = { &vs_nib_ops, WV_OPS(wv_red_truffle) },
        [WV_BITMAP] = { &vs_tbl_ops, WV_OPS(wv_red_bitmap) },
    };
    memset(m, 0, sizeof *m);
    m->x = x;
    m->d = d;
    m->alg = wv_alg(x, d);
    if (m->alg < 0)
        return kit_fail(x->rc->art, WF_FIND_ID ": walk row %s rendered over a set it does not "
                        "cover", d->name);
    const unsigned lv = d->level, vw = kit_level(lv)->vw;
    if ((ops[m->alg].shared && kit_level_ops(x->rc->art, lv, vw, ops[m->alg].shared, m->c)) ||
        kit_level_ops(x->rc->art, lv, vw, &ops[m->alg].own, m->c))
        return -1;
    m->e = (kit_eqor){ m->c, d->mtype, x->m, x->k };
    return 0;
}

/* The membership's setup lines, after the kernel's entry test: EQ-OR's
 * broadcasts; the ranges' `r<j>` (low end) and `q<j>` (width) broadcasts;
 * the bitmap's tables (V's setup writer, the table named `wm`: the block
 * mask is `m`); truffle's tables are written in the block (V's writer). */
static int wv_setup(const void *ctx, mf_sink *o)
{
    const wv_mctx *m = ctx;
    const wf_wvin *x = m->x;
    switch (m->alg) {
    case WV_EQOR:
        kit_eqor_setup(o, &m->e);
        return 0;
    case WV_RANGES:
        kit_out(o, "    const %s ", m->c[LC_TYPE]);
        for (unsigned j = 0; j < x->nr; j++)
            kit_out(o, "%sr%u = %s((char)%u), q%u = %s((char)%u)", j ? ", " : "", j,
                    m->c[LC_SET1], x->lo[j], j, m->c[LC_SET1], (unsigned)(x->hi[j] - x->lo[j]));
        o->puts(o->u, ";\n");
        return 0;
    case WV_BITMAP: {
        kb t;
        kb_init(&t, x->rc->art->a);
        vs_tbl_setup(&t, m->c, "wm", x->bm);
        return wf_put(x->rc->art, o, &t);
    }
    default:
        return 0;
    }
}

/* One block's member mask `m` at `addr`, its first-lane reduction the
 * row's: EQ-OR's and the ranges' MOVEMASK of the OR of the lane tests (a
 * range's lane test: x - lo <= hi - lo, unsigned, as MINU(t, q) == t);
 * truffle's the complement of MOVEMASK(CMPEQ(member, 0)); the bitmap's the
 * 0xFF lanes narrowed by 4 to a 64-bit mask (the row's lane shift 2). */
static int wv_mask(const void *ctx, mf_sink *o, const char *ind, const char *addr)
{
    const wv_mctx *m = ctx;
    const wf_wvin *x = m->x;
    const char *const *c = m->c, *mt = m->d->mtype;
    mf_art *art = x->rc->art;
    const char *e = NULL;
    switch (m->alg) {
    case WV_EQOR:
        kit_eqor_mask(o, &m->e, ind, addr);
        return 0;
    case WV_RANGES:
        kit_out(o, "%sconst %s x = %s((const %s *)(%s));\n", ind, c[LC_TYPE], c[LC_LOAD],
                c[LC_TYPE], addr);
        for (unsigned j = 0; j < x->nr; j++)
            kit_out(o, "%sconst %s t%u = %s(x, r%u);\n", ind, c[LC_TYPE], j, c[LC_SUB], j);
        kit_out(o, "%s%s m = (%s)%s(", ind, mt, mt, c[LC_MOVEMASK]);
        for (unsigned j = 0; j + 1 < x->nr; j++) kit_out(o, "%s(", c[LC_OR]);
        for (unsigned j = 0; j < x->nr; j++)
            kit_out(o, "%s%s(%s(t%u, q%u), t%u)%s", j ? ", " : "", c[LC_CMPEQ], c[LC_MINU], j, j,
                    j, j ? ")" : "");
        o->puts(o->u, ");\n");
        return 0;
    case WV_TRUFFLE: {
        kb a;
        kb_init(&a, art->a);
        kb_printf(&a, "(%s)", addr);
        if (a.oom || !a.p) return kit_fail(art, WF_FIND_ID ": out of memory");
        if (vs_nib_member(o, art, c, kit_level(m->d->level)->vw, x->bm, ind, a.p, &e)) return -1;
        kit_out(o, "%s%s m = (%s)~%s(%s(%s, %s()));\n", ind, mt, mt, c[LC_MOVEMASK], c[LC_CMPEQ],
                e, c[LC_SETZERO]);
        return 0;
    }
    case WV_BITMAP:
        if (vs_tbl_member(o, art, c, "t", "b", ind, addr, &e)) return -1;
        kit_out(o, "%s%s m = (%s)%s(%s(%s(%s(%s), 4)), 0);\n", ind, mt, mt, c[LC_LANE64],
                c[LC_REIN64], c[LC_SHRN], c[LC_REIN16], e);
        return 0;
    default:
        return kit_fail(art, WF_FIND_ID ": no membership writer %d", m->alg);
    }
}

/* kit.h: a walk level row's body, UNBRACKETED: the kernel at row `d`'s
 * level over the site's names and offset, always_inline, falling to `fall`
 * (x: a const wf_wvin *; h unread). */
int wv_render(mf_art *art, const mf_hooks *h, const void *x, const mf_formdecl *d,
              const char *fall, mf_sink *o)
{
    (void)art;
    (void)h;
    const wf_wvin *in = x;
    const wf_rc *rc = in->rc;
    wv_mctx m;
    if (wv_mctx_init(&m, in, d)) return -1;
    const kit_kern k = { rc->WVF, "always_inline", rc->S, rc->N, rc->C, fall,
                         in->d, d, wv_setup, wv_mask, &m };
    if (kit_kern_text((void *)&k, o)) {
        kit_fail(rc->art, WF_FIND_ID ": out of memory (the walk's level body)");
        return -1;
    }
    return 0;
}

/* `<H>wv__<suffix>`, a walk function's helper name. */
static const char *wv_name(wf_rc *rc, const char *suffix)
{
    kb b;
    kb_init(&b, rc->art->a);
    kb_printf(&b, "%s__%s", rc->WVF, suffix);
    if (b.oom || !b.p) {
        kit_fail(rc->art, WF_FIND_ID ": out of memory");
        return NULL;
    }
    return b.p;
}

/* BRACKET A's text: `<H>wv__body` (always_inline, unused), whose one
 * statement is the walk macro's use, so the scalar loop's text is written
 * once, in the macro line (§0.5 (b)); then `return C;`. */
static int wv_body_text(wf_rc *rc, const char *body, mf_sink *o)
{
    kb u;
    kb_init(&u, rc->art->a);
    wf_fn_call(rc, &u);
    if (u.oom || !u.p) return kit_fail(rc->art, WF_FIND_ID ": out of memory");
    wf_fn_head(o, "always_inline, unused", body, rc);
    kit_out(o, "    %s\n    return %s;\n}\n", u.p, rc->C);
    return 0;
}

/* BRACKET B's text: the selector `<H>wv`, ONE call to the top rendered
 * level `top` by the kit-wide selector writer with `top` NULL (it opens no
 * bracket of its own and reads no level: r414 W1), then the walk macro's
 * redefinition, the pair C18's amended exclusivity lint admits (§0.5):
 * `#undef <UP>_MF<h>_WV` and `#define <UP>_MF<h>_WV(S, N, C) C = <H>wv(S, N,
 * C);`, so the statement's use names the function. */
static int wv_sel_text(wf_rc *rc, const char *top, mf_sink *o)
{
    if (kit_selector(rc->WVF, top, NULL, -1, wf_fn_sel_head, wf_fn_sel_call, rc, o)) return -1;
    kit_out(o, "#undef %s\n#define %s(%s, %s, %s) %s = %s(%s, %s, %s);\n", rc->WV, rc->WV, rc->S,
            rc->N, rc->C, rc->C, rc->WVF, rc->S, rc->N, rc->C);
    return 0;
}

/* The fit test's counted text for row `d`: bracket A, the row's level body
 * (falling to `__body`, the longest fall-through name) and bracket B with
 * the row's helper as the selector's callee. */
typedef struct { const wf_wvin *x; const mf_formdecl *d; } wv_fit_ctx;
static int wv_fit_text(void *ctx, mf_sink *o)
{
    const wv_fit_ctx *f = ctx;
    wf_rc *rc = f->x->rc;
    const char *body = wv_name(rc, "body"), *lvn = wv_name(rc, kit_level(f->d->level)->stamp);
    if (!body || !lvn) return -1;
    return wv_body_text(rc, body, o) || wv_render(rc->art, NULL, f->x, f->d, body, o) ||
           wv_sel_text(rc, lvn, o) ? -1 : 0;
}

/* kit.h: a walk level row's own shape: it COVERS the stop set (wv_alg)
 * and its rendering FITS its guarded_max (kit_fits), so the declared bound
 * holds by construction. */
int wv_applies(const void *x, const mf_formdecl *d)
{
    const wf_wvin *in = x;
    if (wv_alg(in, d) < 0) return 0;
    wv_fit_ctx f = { in, d };
    return kit_fits(in->rc->art, d->guarded_max, wv_fit_text, &f);
}

/* wv_table's accessors (kit_table): row i's contract, its predicate (the
 * art admits the row's level, the sink offers the bracket, OVER the slot
 * row, then the row's applies) and its deny (options.def). */
static const gate_contract *wvt_ct(size_t i)
{
    return mf_formlv[wv_rows[i]].ct;
}

static int wvt_holds(size_t i, const void *x)
{
    const wf_wvin *in = x;
    const mf_formdecl *d = &mf_formlv[wv_rows[i]];
    if (!in->lv.brackets || !(in->rc->art->levels >> d->level & 1)) return 0;
    int over = 0;
    for (const char *const *o = d->over; o && *o && !over; o++)
        over = in->lv.body_row && strcmp(*o, in->lv.body_row) == 0;
    return over && d->applies(x, d);
}

static const char *wvt_opt(size_t i)
{
    return mf_formlv[wv_rows[i]].opt;
}

static const kit_table wv_table = { "wfWV", WV_NROWS, wvt_ct, NULL, NULL, wvt_holds, wvt_opt };

/* The walk row named `name` (a declaration's rung), WV_NROWS when none. */
static size_t wv_named(const char *name)
{
    for (size_t i = 0; i < WV_NROWS; i++)
        if (strcmp(mf_formlv[wv_rows[i]].name, name) == 0) return i;
    return WV_NROWS;
}

/* The walk input of the site of `rc`: its stop set's facts. */
static void wv_in_init(wf_wvin *x, wf_rc *rc, const mf_sink *out)
{
    const struct wf_plan *w = rc->w;
    const uint8_t *set = w->set[w->stop_ix];
    memset(x, 0, sizeof *x);
    x->lv = (mf_lvin){ rc->site, NULL, "walk-fn", out->simd_open && out->simd_close };
    x->rc = rc;
    x->d = w->off[w->stop_ix];
    for (unsigned b = 0; b < 256; b++)
        if (kit_pos_in(set, b)) {
            if (x->k < WF_WV_EQ) x->m[x->k] = (uint8_t)b;
            x->k++;
            x->bm[b >> 3] |= (uint8_t)(1u << (b & 7));
        }
    x->nr = kit_pos_ranges(set, x->lo, x->hi, WF_WV_RMAX);
}

/* One walk level's text context inside kit_level_block. */
typedef struct { const wf_wvin *x; const mf_formdecl *d; const char *fall; } wv_blk;
static int wv_blk_text(void *ctx, mf_sink *o)
{
    const wv_blk *c = ctx;
    return wv_render(c->x->rc->art, NULL, c->x, c->d, c->fall, o);
}

/* (b) of §0.5: only where kit_walk over wv_table chooses a row, the
 * BRACKETED whole lines after the macro: bracket A (`__body`), one level
 * block per rendered rung through kit_level_block, the lowest first (each
 * falls to the next lower rendered one, finally to `__body`), and bracket
 * B (the selector and the redefinition); then the site's MEMFN_FORMS token
 * `walk-vector@<stamp>[+<stamp>]` over the rendered rows, top-down. Each
 * bracket holds more than one line, so each stands for 0 SIMD-off bytes
 * (pcrec's bracket_stands_for): the ON text minus its brackets is the OFF
 * text. Brackets never nest (kit_selector is called with `top` NULL). No
 * walk at OFF: an art that admits no level, or a sink with no bracket,
 * writes (a) alone. */
static int wv_define(mf_art *art, wf_rc *rc, mf_sink *out)
{
    if (!art->levels || !out->simd_open || !out->simd_close) return 0;
    wf_wvin x;
    wv_in_init(&x, rc, out);
    gate_in in = { .s = rc->site, .art = art };
    gate_tctx tc = { art, "wfWV", rc->handle, MF_PH_DEFINE, &in, 1, 0, 0, NULL };
    gate_verdict why = { 0, 0 };
    size_t top = kit_walk(&wv_table, 0, &in, MF_PH_DEFINE, art->denies, &x, &tc, &why);
    if (top >= WV_NROWS) return 0;
    size_t ix[MF_NLEVEL];
    unsigned nr = kit_rungs(&wv_table, top, mf_formlv[wv_rows[top]].rungs, wv_named, &in, &tc,
                            art->denies, &x, ix, MF_NLEVEL);
    const char *body = wv_name(rc, "body"), *name[MF_NLEVEL];
    unsigned lv[MF_NLEVEL];
    if (!body) return -1;
    for (unsigned j = 0; j < nr; j++) {
        lv[j] = mf_formlv[wv_rows[ix[j]]].level;
        if (!(name[j] = wv_name(rc, kit_level(lv[j])->stamp))) return -1;
    }
    out->simd_open(out->u, (int)lv[0]);
    int rcode = wv_body_text(rc, body, out);
    if (!rcode) out->puts(out->u, "\n");
    out->simd_close(out->u);
    if (rcode) return -1;
    for (unsigned j = nr; j-- > 0;) {
        wv_blk c = { &x, &mf_formlv[wv_rows[ix[j]]], j + 1 < nr ? name[j + 1] : body };
        if (kit_level_block(out, &art->includes, lv[j], wv_blk_text, &c)) return -1;
    }
    out->simd_open(out->u, (int)lv[0]);
    rcode = wv_sel_text(rc, name[0], out);
    out->simd_close(out->u);
    if (rcode) return -1;
    rc->wv_on = 1;                      /* read by wf_loop_define's PLACE CLAUSE */
    rc->wv_lv = lv[0];
    kit_note_form(&art->forms, mf_formlv[wv_rows[ix[0]]].form, lv, nr);
    return 0;
}

/* THE WALK MACRO (walk-fn's define, walk_vector.md §0, §0.6, §3.4.2), at
 * file scope after the search row's own file-scope text (B-walk-table's
 * stop table), one line: `#define <UP>_MF<h>_WV(S, N, C) T`, where T is the
 * chosen search row's find exactly as the loop would write it (B-walk's, or
 * B-walk-table's over its table), its own trailing space kept. Expanded,
 * the statement is the inline loop's token for token, so its machine code
 * is the loop's (§0.4). Never #undef'ed by the kit outside its own vector
 * redefinition (§0.1); under a vector level (b) of §0.5 follows
 * (wv_define), and at OFF nothing else is written.
 * THE PHASE MOVE (r415 F7): the find writer runs HERE, at DEFINE, on
 * wf_find_define's own rc, and the use (wf_fn_call) runs no writer, so a
 * writer's rc side effects (`rc->used |= PARAM_S`: wf_b_walk_table,
 * wf_member_of) never reach the statement's rc. Identity holds only because
 * E-find's open passes `s = 1` unconditionally (wf_find_expr); a change that
 * opens on `rc->used & PARAM_S` (the floor's idiom) must first carry those
 * effects to the use. */
int wf_fn_define(mf_art *art, wf_rc *rc, mf_sink *out)
{
    kb t;
    kb_init(&t, art->a);
    if (wf_srch_find(rc, &t)) return -1;
    if (t.oom || !t.p) return kit_fail(art, WF_FIND_ID ": out of memory");
    kit_out(out, "#define %s(%s, %s, %s) %s\n", rc->WV, rc->S, rc->N, rc->C, t.p);
    return wv_define(art, rc, out);
}

/* ---- THE LOOP SLOT's text (walk-loop, R-67; walk_loop.md rev 2 §2) -------
 *
 * At file scope, directly after the walk macro's line, the window's TEST as
 * one macro and the whole LOOP as another, defined twice by one `#if`:
 *
 *   #define <UP>_MF<h>_WT(S, N, C) TEST
 *   #if defined(__GNUC__) && !defined(__clang__)
 *   #define <UP>_MF<h>_WL(S, N, C, F) { const unsigned char *P = START, *L = LIM;
 *       for (; P < L; P++) { if (__builtin_expect(!(STOP), 1)) continue;
 *       C = (size_t)(P - S); if (!(BOUND)) break;
 *       if <UP>_MF<h>_WT(S, N, C) { F = 1; break; } } }
 *   #else
 *   #define <UP>_MF<h>_WL(S, N, C, F) for (;;) { HEAD if <UP>_MF<h>_WT(S, N, C)
 *       { F = 1; break; } NEXT; }
 *   #endif
 *
 * (each `#define` one line). TEST is the check row's own text, rendered
 * here and nowhere else (the use names WT), so both arms test the window by
 * one text. The `#else` arm is today's loop token for token: HEAD is the
 * search row's head (the walk macro's use and the bound), NEXT the stream's
 * resume. The gcc arm runs P over the CANDIDATE, START = `S + C`, to the
 * STOP byte's bound (R-69, walk_bound.md §2.2): LIM = `S + (N > d ? N - d :
 * 0)` at d > 0, `S + N` at d = 0 (d >= 0 by loop_walk_holds), so `P < L` is
 * the walk's bound `C + d < N`, and it reads the stop at `P[d]` (`*P` at
 * d = 0). At each stop the WINDOW's bound BOUND (wf_bound's text, the one
 * the `#else` arm tests after its walk: `C + w < N`, `C < N` at w = 0) is
 * tested before the test; a failed bound leaves with F = 0, as every later
 * candidate would fail it too, which is today's `break`. START is
 * a pointer formed before its bound is known: it is in range only where
 * C <= N holds at the use. The start LO does hold it (E-find returns before
 * the search when the start is past the subject), but RAISE (wf_raises) sets
 * C to |clo| or F + |clo|, past N when N is shorter (R-12, r426 LOOP-1): at
 * such a site START is `S + (C < N ? C : N)`, and P = L (or past L) leaves
 * with F = 0, today's answer. So no pointer outside [S, S + N] is formed and
 * no byte today's walk does not read is read. A byte that is not a stop goes round under the hint; at a stop C is
 * set and the test asked, so F, and C where F = 1, are today's. STOP is the
 * stop's membership test over that byte, the compare chain at every site
 * (R-69 deleted R-67's bit test, walk_bound.md §3.1). The `#if` stands only here, in
 * the form's own macro (D252, R-D252b): which arm a compiler takes is the
 * preprocessor's, and no kit table or decision reads a compiler. */

/* 1 iff RAISE writes (wf_raise: a core offset below the candidate). The ONE
 * fact every reader of "C may exceed N before the loop" reads: RAISE itself,
 * the floor's F read, and the gcc arm's START (R-12). */
static int wf_raises(const struct wf_plan *w)
{
    return w->ncore && w->clo < 0;
}

/* The stop's byte at the gcc arm's pointer: `*P` at d = 0, `P[d]` else. */
static void wl_stop_byte(const wf_rc *rc, kb *b, int32_t d)
{
    if (d) kb_printf(b, "%s[%d]", rc->P, d);
    else   kb_printf(b, "*%s", rc->P);
}

/* The gcc arm's STOP: the stop's membership test of its byte, the compare
 * chain (C-own: walk-fn's predicate refused an offered table). */
static int wl_stop(wf_rc *rc, kb *b)
{
    const struct wf_plan *w = rc->w;
    const int i = w->stop_ix;
    kb byte;
    kb_init(&byte, rc->art->a);
    wl_stop_byte(rc, &byte, w->off[i]);
    if (byte.oom || !byte.p) return kit_fail(rc->art, WF_FIND_ID ": out of memory");
    return wf_member_of(rc, b, (unsigned)i, byte.p);
}

/* THE LOOP MACRO's use (walk-loop's find): `<UP>_MF<h>_WL(S, N, C, F) ` in
 * place of the whole `for (;;) { .. }`, the site's own four names as its
 * arguments (the identity substitution, walk_loop.md §2.4). */
int wf_loop_call(wf_rc *rc, kb *b)
{
    kb_printf(b, "%s(%s, %s, %s, %s) ", rc->WL, rc->S, rc->N, rc->C, rc->F);
    return 0;
}

/* THE LOOP MACROS (walk-loop's define, after the walk macro's line): WT,
 * then the one `#if` block defining WL twice (the header above), written by
 * kit_compiler_block over both arms finished first (walk_bound.md §4.1).
 * THE PLACE CLAUSE (R-67 §4; walk_bound.md §2.3 and its rev 3.1 note, R-7):
 * where wv_define wrote bracket B (a vector level), the walk is that
 * level's, so WL is the #else arm under every compiler: a bracket of its own
 * DIRECTLY AFTER the block holds `#undef WL` and the one-arm `#define`, the
 * #else line's byte copy by the same writer (`gnu_arm` NULL). Like bracket
 * B it stands for no SIMD-off text (the ON text minus its brackets is the
 * OFF text). tests/memfn/simd_floor_check.py's exclusivity lint admits it
 * there and nowhere else. */
int wf_loop_define(mf_art *art, wf_rc *rc, mf_sink *out)
{
    const struct wf_plan *w = rc->w;
    const int32_t d = w->off[w->stop_ix];
    kb t, bound, lim, start, st, g, o, pa;
    kit_out(out, "#define %s(%s, %s, %s) ", rc->WT, rc->S, rc->N, rc->C);
    kb_init(&t, art->a);
    if (w->chk->test(rc, &t, NULL, out) || wf_put(art, out, &t)) return -1;
    out->puts(out->u, "\n");
    kb_init(&bound, art->a);
    wf_bound(rc, &bound);
    /* THE STOP PATH'S BOUND, gcc arm of the window search's one loop (R-67,
     * R-69; tuning.md §2.67). DO NOT FOLD IT INTO THE LOOP'S LIMIT. The owner
     * asked for this note ("Add notes around that loop code if it passes so
     * it doesn't get edited away in the future", R-69). The loop runs P to
     * the STOP byte's bound and tests the WINDOW's bound at each stop, as
     * today's loop (the #else arm) does after its walk; it is written at
     * every site, where the two bounds are one too. Moving that bound into
     * the limit (`S + N - w`, R-67's first form) and dropping this test gives
     * the same answers and looks like a compare saved a stop. It is not: at
     * equal instructions a byte, gcc 15.2's layout of that form took 0.15 to
     * 1.84 more wrong branch guesses a stop on Zen 4 (lane r69why,
     * docs/dev/lanes/r69why_evidence/cause.md, "The cause, as checked"), up
     * to 1.27 times today's cycles on the 13 cells at one and two compares
     * (R-67's night: the same cause.md, its RESULTS table's night column);
     * this form has today's (R-69's timing,
     * docs/dev/lanes/r69time_result/README.md). BEFORE ANY CHANGE TO
     * ITS LOOPS, THEIR BOUNDS, THE HINT, THE #if OR THE MACRO, A NEW TIMING IS
     * OWED (R-69's rule, on the box it was taken on). THE LIMIT of the checks
     * that hold it (tests/memfn/wrap_shape_check.py's walk-loop form and its
     * planted row S6075): they read OUR TEXT, not what a later compiler does
     * with it; a gcc that folds the test itself turns nothing red (the
     * landing's stop-path listing, walk_bound.md §4.3, only reads it once).
     * SO A LATER COMPILER OWES A TIMING TOO, because the check reads our
     * text only. */
    /* The row admits w = d = 0 sites only (loop_walk_holds, lane r69z1: class c.wd FAILED job
     * 114 and keeps today's text), so LIM is `S + N` at every site written today; the d > 0
     * spelling stays the form's general text, reached by no site. */
    kb_init(&lim, art->a);              /* LIM: P < L is the walk's bound C + d < N */
    if (d > 0) kb_printf(&lim, "%s + (%s > %d ? %s - %d : 0)", rc->S, rc->N, d, rc->N, d);
    else       kb_printf(&lim, "%s + %s", rc->S, rc->N);
    kb_init(&start, art->a);            /* START: in [S, S + N] where RAISE may pass N */
    if (wf_raises(w)) kb_printf(&start, "%s + (%s < %s ? %s : %s)", rc->S, rc->C, rc->N, rc->C, rc->N);
    else              kb_printf(&start, "%s + %s", rc->S, rc->C);
    kb_init(&st, art->a);
    if (wl_stop(rc, &st)) return -1;
    if (lim.oom || !lim.p || start.oom || !start.p || st.oom || !st.p || bound.oom || !bound.p)
        return kit_fail(art, WF_FIND_ID ": out of memory");
    kb_init(&g, art->a);
    kb_printf(&g, "{ const unsigned char *%s = %s, *%s = %s; ", rc->P, start.p, rc->L, lim.p);
    kb_printf(&g, "for (; %s < %s; %s++) { if (__builtin_expect(!(%s), 1)) continue; ", rc->P, rc->L, rc->P, st.p);
    kb_printf(&g, "%s = (size_t)(%s - %s); if (!(%s)) break; if %s(%s, %s, %s) { %s = 1; break; } } } ",
              rc->C, rc->P, rc->S, bound.p, rc->WT, rc->S, rc->N, rc->C, rc->F);
    kb_init(&o, art->a);
    kb_puts(&o, "for (;;) { ");
    if (w->srch->head(rc, &o, bound.p)) return -1;
    kb_printf(&o, "if %s(%s, %s, %s) { %s = 1; break; } ", rc->WT, rc->S, rc->N, rc->C, rc->F);
    w->strm->next(rc, &o);
    kb_puts(&o, "; } \n");
    kb_puts(&g, "\n");
    kb_init(&pa, art->a);
    kb_printf(&pa, "%s, %s, %s, %s", rc->S, rc->N, rc->C, rc->F);
    if (g.oom || !g.p || o.oom || !o.p || pa.oom || !pa.p)
        return kit_fail(art, WF_FIND_ID ": out of memory");
    /* R-69 v2 (P2, lane r69b; walk_bound.md rev 4): where the test is `(1)` (w = d = 0), WL is the
     * #else arm under every compiler, one `#define` and no `#if`. gcc-16 arm64 lays the gcc arm's
     * pointer loop with its step after the stop test there, and a test branch that leaves on "not a
     * stop" then pays a second taken jump a byte (lane r69zwhy; r69b_evidence/arm64_O_N0.txt z0098,
     * z0101); the #else arm is today's loop instruction for instruction (arm64_O_N0else.txt), and with
     * no test there is no stop path for the gcc arm's bound to save (r69why). Such a WL is already
     * the #else line under every compiler, so the place clause's bracket would be its byte copy:
     * none is written there (the walk it calls is WV, which bracket B redefines). */
    const int one_arm = w->chk->test == c_find_test && wf_test_is_true(w);
    if (kit_compiler_block(out, rc->WL, pa.p, one_arm ? NULL : g.p, o.p)) return -1;
    if (!rc->wv_on || one_arm) return 0;
    out->simd_open(out->u, (int)rc->wv_lv);
    kit_out(out, "#undef %s\n", rc->WL);
    int rcode = kit_compiler_block(out, rc->WL, pa.p, NULL, o.p);
    out->simd_close(out->u);
    return rcode;
}

/* RAISE (the header's): C to the bound's lower half, before the loop, where
 * a core offset is < 0. */
static void wf_raise(wf_rc *rc, kb *b)
{
    const struct wf_plan *w = rc->w;
    if (!wf_raises(w)) return;
    if (w->wfloor == MF_WFLOOR_EXPR) {
        kb_printf(b, "if (%s < %s + %d) %s = %s + %d; ", rc->C, rc->FL, -w->clo, rc->C, rc->FL,
                  -w->clo);
        rc->used |= PARAM_FL;
    } else {
        kb_printf(b, "if (%s < %d) %s = %d; ", rc->C, -w->clo, rc->C, -w->clo);
    }
}

/* 1 iff E-find's text reads F (an expression floor's `floor` hook): RAISE
 * (a core offset below the candidate, the stop's included) or a non-core
 * position below it (its edge guard). The stop and the probe are core, so
 * no position the TEST skips reads F. */
static int wf_find_reads_fl(const struct wf_plan *w)
{
    if (w->wfloor != MF_WFLOOR_EXPR) return 0;
    if (wf_raises(w)) return 1;
    for (unsigned i = 0; i < w->n; i++)
        if (!w->core[i] && w->off[i] < 0) return 1;
    return 0;
}

/* B-fn's expression: the function's call, its `n` the miss. */
int wf_find_fn(wf_rc *rc, mf_sink *o)
{
    mf_hooks hh = *rc->h;
    kb b;
    kb_init(&b, rc->art->a);
    wf_open(rc, &b, 1, 0);
    kb_printf(&b, "size_t %s = ", rc->C);
    if (wf_put(rc->art, o, &b)) return -1;
    hh.s = rc->S;
    hh.n = rc->N;
    hh.lo = rc->LO;
    if (ofs_fn_call(rc->art, &hh, &rc->w->fsite->pred, rc->FN, o)) return -1;
    kb_init(&b, rc->art->a);
    kb_printf(&b, "; %s < %s ? %s : (%s); })", rc->C, rc->N, rc->C, kit_miss(rc->h));
    return wf_put(rc->art, o, &b);
}

/* D-hors's loop head (B-hors, its search renderer row): the bound (chi >=
 * hl >= 0: finder.c's hors_facts), then the probe of the window's last
 * position into B, a byte outside its tested set resuming at once by the
 * stream row's text (S-shift's). */
int d_hors_head(wf_rc *rc, kb *b, const char *bound)
{
    const struct wf_plan *w = rc->w;
    int ih = w->hix;
    kb_printf(b, "if (!(%s)) break; ", bound);
    kb_printf(b, "unsigned char %s = %s[", rc->B, rc->S);
    wf_at(b, rc->C, w->hl);
    kb_puts(b, "]; ");
    if (ih >= 0) {
        kb_puts(b, "if (!(");
        if (wf_member_of(rc, b, (unsigned)ih, rc->B)) return -1;
        kb_puts(b, ")) { ");
        w->strm->next(rc, b);
        kb_puts(b, "; continue; } ");
    }
    return 0;
}

/* B-hors's `skip`: the probed position where the test may drop it (a lone
 * position D-hors's probe proved), else -1. */
int hors_skip(const struct wf_plan *w)
{
    int ih = w->hix;
    return ih >= 0 && w->grp[ih] < 0 ? ih : -1;
}

/* The loop head of every renderer row that finds the stop: its find,
 * then the bound. */
int find_head(wf_rc *rc, kb *b, const char *bound)
{
    if (wf_find_b(rc, b)) return -1;
    kb_printf(b, "if (!(%s)) break; ", bound);
    return 0;
}

/* The find rows' `skip`: the stop where C-stop dropped it from the test (B
 * proved it), else -1. */
int stop_skip(const struct wf_plan *w)
{
    return w->stop_alone ? w->stop_ix : -1;
}

/* S-shift's text, D-hors's resume: C by the shift of the probed byte. */
void d_hors_next(const wf_rc *rc, kb *b)
{
    kb_printf(b, "%s += %s[%s]", rc->C, rc->SH, rc->B);
}

/* S-shift's file-scope text: D-hors's shift table. */
int d_hors_define(mf_art *art, const wf_rc *rc, mf_sink *out)
{
    if (out->cmt_open && out->cmt_open(out->u, MF_CMT_NONESSENTIAL)) {
        out->puts(out->u, "The window search's skip table: from a byte at the window's last\n"
                          " * position, the distance to the next candidate that can hold it.");
        if (out->cmt_close) out->cmt_close(out->u);
    }
    kb b;
    kb_init(&b, art->a);
    kb_printf(&b, "static const unsigned char %s[256] = {", rc->SH);
    for (unsigned x = 0; x < 256; x++) kb_printf(&b, "%s%u", x ? ", " : " ", rc->w->sh[x]);
    kb_puts(&b, " };\n");
    return kit_flush(art, &b, out, "mf_define");
}

/* E-find's search as one statement expression, its SKELETON row's text: the
 * candidate loop with the search row's loop state and head (B's find and the
 * bound, or D-hors's probe), the check row's test less the position the head
 * proved, and the stream row's resume; a fused row's is its own text (B-fn:
 * the function's call, wf_find_fn). Its frame is ASSIGN alone (its
 * contract), so the value is always wanted. */
int wf_find_expr(wf_rc *rc, mf_sink *o, int want_value)
{
    const struct wf_plan *w = rc->w;
    mf_art *art = rc->art;
    (void)want_value;
    if (w->fused) return w->fused->expr(rc, o);
    kb b, bound;
    kb_init(&b, art->a);
    kb_init(&bound, art->a);
    wf_bound(rc, &bound);
    if (bound.oom || !bound.p) return kit_fail(art, WF_FIND_ID ": out of memory");
    wf_open(rc, &b, 1, wf_find_reads_fl(w));
    wf_cand(rc, &b);
    if (w->srch->state) w->srch->state(rc, &b);
    if (w->strm->state) w->strm->state(rc, &b);
    wf_raise(rc, &b);
    if (w->loopslot) {                  /* the loop slot: the loop macro's use */
        if (w->loopslot->find(rc, &b)) return -1;
        wf_close(rc, &b, 1);
        return wf_put(art, o, &b);
    }
    kb_puts(&b, "for (;;) { ");
    if (w->srch->head(rc, &b, bound.p)) return -1;
    kb_puts(&b, "if ");
    if (w->chk->test(rc, &b, NULL, o) || wf_put(art, o, &b)) return -1;
    kb_init(&b, art->a);
    kb_printf(&b, " { %s = 1; break; } ", rc->F);
    w->strm->next(rc, &b);
    kb_puts(&b, "; } ");
    wf_close(rc, &b, 1);
    return wf_put(art, o, &b);
}

/* B-fn's define (its fused row's file-scope text): the offset-skip function,
 * its run compare's word loads first, as the offset-skip site's. */
int b_fn_define(mf_art *art, uint32_t handle, const mf_hooks *h, const wf_rc *rc,
                       mf_sink *out)
{
    const struct wf_plan *w = rc->w;
    return run_cmp_prepare(art, &w->fsite->pred, out) ||
           ofs_fn_define_at(art, handle, w->fsite, h, &w->fsite->pred, rc->FN, out) ? -1 : 0;
}


/* E-find's define: at file scope, a fused row's text (B-fn's function),
 * else the run compares' word loads (runcmp.c), the search row's own text
 * (B-walk-table's stop table), the function slot's (walk-fn: the walk
 * macro, whose body may read that table), the stream row's (S-shift: D-hors's
 * shift table) and the file-scope text of each stored
 * stretch whose span form row has one (its `define` column: V's). The rc
 * here is this define's own: the walk macro's find text is rendered on it,
 * and none of its effects reach the use's rc (wf_fn_define, r415 F7). */
static int wf_find_define(mf_art *art, uint32_t handle, const mf_hooks *h, mf_sink *out)
{
    site_rec *r = &art->sites[handle - 1];
    const struct wf_plan *w = r->wplan;
    if (kit_sink_ok(art, out, WF_FIND_ID)) return -1;
    wf_rc rc;
    wf_rc_init(&rc, art, handle, h);
    if (w->fused) return w->fused->define(art, handle, h, &rc, out);
    if (w->runs->nterm && run_cmp_prepare(art, w->runs, out)) return -1;
    if (w->srch->define && w->srch->define(art, &rc, out)) return -1;
    /* ORDER: the fn slot's define (wf_fn_define, whose wv_define writes
     * bracket B) runs BEFORE the loop slot's (wf_loop_define) on this one
     * rc: it sets rc.wv_on/wv_lv, which wf_loop_define's PLACE CLAUSE reads
     * to write the one-arm WL pair after the WL block (R-7). Swap these
     * two, or route a site with a vector WV through the fused path above
     * (which runs no wv_define), and the pair is silently not written
     * (r448 HOUSE-3). */
    if (w->fnslot && w->fnslot->define(art, &rc, out)) return -1;
    if (w->loopslot && w->loopslot->define(art, &rc, out)) return -1;
    if (w->strm->define && w->strm->define(art, &rc, out)) return -1;
    for (unsigned i = 0; i < w->nstr; i++)
        if (wf_span_define(&rc, &w->str[i], out))
            return -1;
    return 0;
}

/* E-find's use: its search in the floor's statement frame (wf_frame). */
static int wf_find_use(mf_art *art, uint32_t handle, const mf_hooks *h, mf_sink *out)
{
    site_rec *r = &art->sites[handle - 1];
    if (wf_need(art, h, r) || kit_sink_ok(art, out, WF_FIND_ID)) return -1;
    wf_rc rc;
    wf_rc_init(&rc, art, handle, h);
    return wf_frame(&rc, &r->site, WF_FIND_ID, rc.w->skel->expr, out);
}

/* The family rows' applicability: every site the family selected them for
 * (Table E chose; their contracts are the gate's). */
int wf_family_applies(const mf_site *s, const mf_hooks *def)
{
    (void)s;
    (void)def;
    return 1;
}
/* E-find's contract: what wf_find_use/define read, in the one frame it
 * renders (STMT/ASSIGN); a stated `moved` declines it as it does the floor
 * (neither can tell a moved candidate from an unmoved one). */
static const gate_use wf_find_uses[] = {
    { CM(STMT), CM(ASSIGN), MF_PH_USE, FM(s) | FM(n) | FM(lo) | FM(result) | FM(miss),
      GATE_ALWAYS },
    { MF_ANY, MF_ANY, MF_PH_USE, FM(floor), GATE_WHEN(CM(W_EXPR), wfloor) },
};
#define WF_FIND_SERVES(tbl, row) { tbl, row, NU(wf_find_uses), { \
    WF_SERVES_REST WF_SERVES_WINDOW \
    [FLD_form] = CM(STMT), [FLD_handoff] = CM(ASSIGN), \
    [FLD_entry] = MF_ANY, [FLD_core] = MF_ANY, \
    [FLD_moved] = 0, \
} }
const gate_contract wf_find_ct = WF_FIND_SERVES("wfE", "E-find");

/* The function slot's row's contract (walk-fn, table wfn): E-find's own by
 * construction (one initializer, WF_FIND_SERVES), so the slot cannot decline
 * where E-find was chosen (r411 SLOT-2). */
const gate_contract wf_fn_ct = WF_FIND_SERVES("wfn", "walk-fn");

/* The walk form's level rows' contracts (formlevels.def's ct cells; kit.h):
 * E-find's own by construction, as the slot row's, so a level row cannot
 * decline where the slot was chosen (walk_vector.md §3.2 H2's contract
 * column, R-64 U3). */
const gate_contract wf_wv_w32_ct = WF_FIND_SERVES("wfWV", "walk-vector-w32");
const gate_contract wf_wv_w16_ct = WF_FIND_SERVES("wfWV", "walk-vector-w16");
const gate_contract wf_wv_q16_ct = WF_FIND_SERVES("wfWV", "walk-vector-q16");

/* The loop slot's row's contract (walk-loop, table wfl, R-67): E-find's own
 * by the same construction, for the same reason. */
const gate_contract wf_loop_ct = WF_FIND_SERVES("wfl", "walk-loop");

const arm wf_find_arm = {
    WF_FIND_ID,
    0,
    wf_family_applies,
    wf_find_define,
    wf_find_use,
    &wf_find_ct,
    WF_FIND_ID,     /* its deny is Table E's row's (wf_erows[E_FIND]) */
    1,              /* C-table: an offered table, named by `table_name` */
    MF_INC_STRING_H,    /* its widest text: memchr (B-memchr, B-pair, B-fn) and a run
                           compare's memcmp/memcpy; a plan's own bounds are its
                           (wf_find_prepare, wf_plan_class) */
    1,              /* likewise: B's memchr, runcmp's memcmp row */
    ARM_TESTS_EVERY,
};
