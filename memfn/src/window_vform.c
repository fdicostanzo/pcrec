/* SPDX-License-Identifier: 0BSD
 * Provenance: original pcrec-memory-functions text (memfn/PROVENANCE.md).
 *
 * memfn/src/window_vform.c — THE V FORM: wf_span_v, its define, the V LEVEL TABLE (at which level a V
 * stretch's block renders) and its block writers, one per algorithm (neon_v.md §4.1-§4.2).
 */
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "kit.h"
#include "window.h"

/* A stretch's text in form V, the V rows' render column: the call of its
 * selector `<p>_mf<h>_vs<j>(S, C)` (block_span.md §5), which the define
 * wrote at file scope (wf_span_v_define). */
static const char *vs_name(wf_rc *rc, const struct wf_stretch *st, const char *part, int blk);

int wf_span_v(wf_rc *rc, kb *t, const struct wf_stretch *st)
{
    const char *fn = vs_name(rc, st, NULL, 0);
    if (!fn) return -1;
    kb_printf(t, "%s(%s, %s)", fn, rc->S, rc->C);
    return 0;
}
/* A V function's name: the stretch's selector `<p>_mf<h>_vs<j>`, or with
 * `part` its part `<p>_mf<h>_vs<j>__<part>`, `_b` appended where `blk` (the
 * level's block helper). Arena text, NULL out of memory (recorded). */
static const char *vs_name(wf_rc *rc, const struct wf_stretch *st, const char *part, int blk)
{
    kb b;
    kb_init(&b, rc->art->a);
    kb_printf(&b, "%s%u%s%s%s", rc->VS, st->j, part ? "__" : "", part ? part : "", blk ? "_b" : "");
    if (b.oom || !b.p) {
        kit_fail(rc->art, "window family: out of memory");
        return NULL;
    }
    return b.p;
}

/* THE V HEAD, every V function's (block_span.md §4.1, §5): `static inline
 * __attribute__((<attrs>)) int <name>(const unsigned char *<s>, size_t <c>)`
 * and its brace; with no `c`, the one pointer parameter (the block helper).
 * `more` is the text of any further parameters (", T t, T b": a block
 * writer's, written beside its call arguments), or NULL. */
static void vs_head(mf_sink *o, const char *attrs, const char *name, const char *s,
                    const char *c, const char *more)
{
    kit_out(o, "static inline __attribute__((%s)) int %s(const unsigned char *%s", attrs, name, s);
    if (c) kit_out(o, ", size_t %s", c);
    if (more) kit_out(o, "%s", more);
    kit_out(o, ")\n{\n");
}

/* The V selector's line writers (kit_selector): its head (V's, always_inline)
 * and its one call line `    return <callee>(S, C);`. */
static int vs_sel_head(const void *ctx, const char *name, mf_sink *o)
{
    const wf_rc *rc = ctx;
    vs_head(o, "always_inline", name, rc->S, rc->C, NULL);
    return 0;
}

static int vs_sel_call(const void *ctx, const char *callee, mf_sink *o)
{
    const wf_rc *rc = ctx;
    kit_out(o, "    return %s(%s, %s);\n", callee, rc->S, rc->C);
    return 0;
}

/* One nibble table of the block helper into `o`: `t` (16 entries, the bits
 * of the high nibbles h0..h0+7 of each low nibble) written HIGHEST LANE FIRST
 * (the set op's order: t[15] .. t[0]) `copies` times, a value over 127
 * as its signed char (block_span.md §4.1 "Lane order"). */
static void vs_table(mf_sink *o, const uint8_t t[16], unsigned copies)
{
    for (unsigned c = 0; c < copies; c++)
        for (int l = 15; l >= 0; l--)
            kit_out(o, "%s%d", c || l < 15 ? ", " : "", t[l] > 127 ? (int)t[l] - 256 : (int)t[l]);
}

/* A V BLOCK WRITER (the V level table's column): writes the block helper
 * `blk`, which tests B = `b` bytes from `p` against the stretch's set `bm`
 * (a 256-bit bitmap, bit x of byte x >> 3) by the writer's ALGORITHM, every
 * op spelled by the level's cells (kit_level_c; no intrinsic is spelled
 * here), and returns the level's two per-call facts: `*setup`, the lines the
 * span function writes after its head, and `*args`, the trailing arguments
 * of its calls of `blk`. 0, or -1 recorded on the art. Each is its
 * algorithm's MEMBERSHIP writer (the per-lane member test of a loaded block,
 * walk_vector.md §3.2 H5) followed by V's ALL-LANES reduction. */
typedef int (*vs_block_writer)(mf_sink *o, mf_art *art, unsigned lv, unsigned b, const char *blk,
                               const uint8_t bm[32], const char **setup, const char **args);

/* A membership's LANE FORM, which the reduction reads: a member lane is
 * nonzero (VS_LANE_NONZERO: truffle's AND of the table bits) or all ones
 * (VS_LANE_ONES: the bitmap's test-bits). */
enum { VS_LANE_NONZERO, VS_LANE_ONES };

/* THE TRUFFLE TABLES (the one source of the nibble algorithm's tables, H5):
 * from the set's bitmap `bm`, `lo[l]` (`hi[l]`) holds bit h of each member
 * whose low nibble is l and whose high nibble is h (h - 8), h < 8 (h >= 8). */
static void vs_truffle_tables(const uint8_t bm[32], uint8_t lo[16], uint8_t hi[16])
{
    memset(lo, 0, 16);
    memset(hi, 0, 16);
    for (unsigned x = 0; x < 256; x++)
        if (bm[x >> 3] >> (x & 7) & 1) {
            if (x >> 4 < 8) lo[x & 15] |= (uint8_t)(1u << (x >> 4));
            else            hi[x & 15] |= (uint8_t)(1u << ((x >> 4) - 8));
        }
}

/* V's ALL-LANES REDUCTION (H5's reduction column, V's): the helper's last
 * line, true iff every lane of membership `m` (C text) is a member, by its
 * lane form: no lane equal to zero (MOVEMASK of CMPEQ against SETZERO is 0),
 * or the minimum over the lanes 255 (MINV); then the helper's closing brace
 * and blank line. `c` the level's cells the block writer fetched. */
static void vs_all_lanes(mf_sink *o, const char *const *c, const char *m, int form)
{
    if (form == VS_LANE_NONZERO)
        kit_out(o, "    return %s(%s(%s, %s())) == 0;\n}\n\n", c[LC_MOVEMASK], c[LC_CMPEQ], m,
                c[LC_SETZERO]);
    else
        kit_out(o, "    return %s(%s) == 255;\n}\n\n", c[LC_MINV], m);
}

/* window.h: the ops the truffle membership (vs_nib_member) spells,
 * published for the walk form (r424 EMIT-1); V's nibble test adds its
 * all-lanes reduction's (nib_lanes). */
static const unsigned nib_ops[] = { LC_TYPE, LC_LOAD, LC_SHUFFLE, LC_SETV, LC_XOR, LC_SET1, LC_OR,
                                    LC_AND, LC_SRLI16 };
const kit_ops vs_nib_ops = { nib_ops, sizeof nib_ops / sizeof nib_ops[0] };
static const unsigned nib_lanes[] = { LC_MOVEMASK, LC_CMPEQ, LC_SETZERO };

/* THE TRUFFLE MEMBERSHIP (H5's membership writer, the nibble algorithm;
 * block_span.md §4.1): the block's load `x` from `p`, its two nibble-table
 * lookups by the low nibble (the high half of the byte range through the
 * top bit's flip) OR-ed into `bm`, and the high nibble's bit `bit`; a lane
 * is a member iff AND(bm, bit) is nonzero, the expression written into
 * `*m` (arena text). B is 32 or 16; the lines at indent `ind`, the load at
 * `addr` (V's `p`; the walk form's block address, window_find.c). 0, or -1
 * out of memory (recorded). */
int vs_nib_member(mf_sink *o, mf_art *art, const char *const *c, unsigned b,
                  const uint8_t bm[32], const char *ind, const char *addr, const char **m)
{
    const char *v = c[LC_TYPE], *shuf = c[LC_SHUFFLE], *setv = c[LC_SETV];
    uint8_t lo_t[16], hi_t[16];
    vs_truffle_tables(bm, lo_t, hi_t);
    kit_out(o, "%sconst %s x = %s((const %s *)%s);\n", ind, v, c[LC_LOAD], v, addr);
    kit_out(o, "%sconst %s b0 = %s(%s(", ind, v, shuf, setv);
    vs_table(o, lo_t, b / 16);
    kit_out(o, "), x);\n%sconst %s b1 = %s(%s(", ind, v, shuf, setv);
    vs_table(o, hi_t, b / 16);
    kit_out(o, "), %s(x, %s(-128)));\n", c[LC_XOR], c[LC_SET1]);
    kit_out(o, "%sconst %s bm = %s(b0, b1);\n", ind, v, c[LC_OR]);
    kit_out(o, "%sconst %s hn = %s(%s(x, 4), %s(15));\n", ind, v, c[LC_AND], c[LC_SRLI16],
            c[LC_SET1]);
    kit_out(o, "%sconst %s bit = %s(%s(", ind, v, shuf, setv);
    for (unsigned g = 0; g < b / 8; g++)
        kit_out(o, "%s-128, 64, 32, 16, 8, 4, 2, 1", g ? ", " : "");
    kit_out(o, "), hn);\n");
    kb e;
    kb_init(&e, art->a);
    kb_printf(&e, "%s(bm, bit)", c[LC_AND]);
    if (e.oom || !e.p) return kit_fail(art, "window family: out of memory");
    *m = e.p;
    return 0;
}

/* THE NIBBLE TEST (block_span.md §4.1; x86): the truffle membership, then
 * V's all-lanes reduction: every byte of the block is a member iff no lane
 * is zero. B is 32 or 16 (an xmm stream inside the w32 region, §4.4). No
 * setup lines and no extra arguments. */
static int vs_nib_b(mf_sink *o, mf_art *art, unsigned lv, unsigned b, const char *blk,
                    const uint8_t bm[32], const char **setup, const char **args)
{
    const char *c[LC_NOP] = { 0 };
    if (kit_level_ops(art, lv, b, &vs_nib_ops, c) ||
        kit_level_cells(art, lv, b, nib_lanes, sizeof nib_lanes / sizeof nib_lanes[0], c))
        return -1;
    const char *m = NULL;
    vs_head(o, "always_inline", blk, "p", NULL, NULL);
    if (vs_nib_member(o, art, c, b, bm, "    ", "p", &m)) return -1;
    vs_all_lanes(o, c, m, VS_LANE_NONZERO);
    *setup = "";
    *args = "";
    return 0;
}

/* window.h: the ops the bitmap membership and its tables' setup
 * (vs_tbl_member, vs_tbl_setup) spell, published for the walk form (r424
 * EMIT-1); V's bitmap test adds its all-lanes reduction's MINV. */
static const unsigned tbl_ops[] = { LC_TYPE, LC_TYPE2, LC_LOAD, LC_SET1, LC_AND, LC_SHR, LC_TBL2,
                                    LC_TBL1, LC_TST };
const kit_ops vs_tbl_ops = { tbl_ops, sizeof tbl_ops / sizeof tbl_ops[0] };
static const unsigned tbl_lanes[] = { LC_MINV };

/* THE BITMAP MEMBERSHIP (H5's membership writer, the bitmap algorithm;
 * neon_v.md §3.1-§3.3): the block's load `x` from `p`, the bitmap's byte for
 * x >> 3 through the 32-entry table lookup of `tn` (`y`) and the bit 1 <<
 * (x & 7) through the 16-entry one of `bn` (`z`); a lane is a member iff
 * TST(y, z) is all ones, the expression written into `*m`. `x >> 3` is
 * always in 0..31, so the lookup's out-of-range zeroing never fires, for
 * every set. The lines at indent `ind`, the load at `addr` (V's `p`; the
 * walk form's block address). 0, or -1 out of memory (recorded). */
int vs_tbl_member(mf_sink *o, mf_art *art, const char *const *c, const char *tn,
                  const char *bn, const char *ind, const char *addr, const char **m)
{
    const char *v = c[LC_TYPE], *ld = c[LC_LOAD];
    kit_out(o, "%sconst %s x = %s(%s);\n", ind, v, ld, addr);
    kit_out(o, "%sconst %s y = %s(%s, %s(x, 3));\n", ind, v, c[LC_TBL2], tn, c[LC_SHR]);
    kit_out(o, "%sconst %s z = %s(%s, %s(x, %s(7)));\n", ind, v, c[LC_TBL1], bn, c[LC_AND],
            c[LC_SET1]);
    kb e;
    kb_init(&e, art->a);
    kb_printf(&e, "%s(y, z)", c[LC_TST]);
    if (e.oom || !e.p) return kit_fail(art, "window family: out of memory");
    *m = e.p;
    return 0;
}

/* THE BITMAP TABLES' SETUP LINES (H5: one writer for V and the walk form):
 * the set's bitmap `bm` as `static const unsigned char <mn>[32]` (INDEX
 * order, loaded, never a vector literal: neon_v.md §3.6), the bit table
 * `bb`, and their loads `t` (TYPE2) and `b` (TYPE), into `t_`. `mn` is V's
 * `m`, or the walk form's own name where its block mask is `m`. */
void vs_tbl_setup(kb *t_, const char *const *c, const char *mn, const uint8_t bm[32])
{
    const char *v = c[LC_TYPE], *v2 = c[LC_TYPE2], *ld = c[LC_LOAD];
    kb_printf(t_, "    static const unsigned char %s[32] = { ", mn);
    for (unsigned i = 0; i < 32; i++) kb_printf(t_, "%s%u", i ? ", " : "", (unsigned)bm[i]);
    kb_printf(t_, " };\n    static const unsigned char bb[16] = { ");
    for (unsigned i = 0; i < 16; i++) kb_printf(t_, "%s%u", i ? ", " : "", 1u << (i & 7));
    kb_printf(t_, " };\n    const %s t = { { %s(%s), %s(%s + 16) } };\n", v2, ld, mn, ld, mn);
    kb_printf(t_, "    const %s b = %s(bb);\n", v, ld);
}

/* THE BITMAP TEST (neon_v.md §3.1-§3.3; arm64): the set's 256-bit bitmap
 * `m` (bit x & 7 of byte x >> 3, written in INDEX order and loaded, never a
 * vector literal: §3.6) and the bit table `bb`, then the bitmap membership
 * and V's all-lanes reduction: every byte of the block is a member iff the
 * minimum over the lanes is 255. B is the level's vw (16). The two tables
 * are loaded ONCE per span call (the setup lines, in the span function) and
 * passed to the block helper (its two trailing arguments `t`, `b`), so the
 * loop keeps them in registers (§3.3). */
static int vs_tbl_b(mf_sink *o, mf_art *art, unsigned lv, unsigned b, const char *blk,
                    const uint8_t bm[32], const char **setup, const char **args)
{
    const char *c[LC_NOP] = { 0 };
    if (kit_level_ops(art, lv, b, &vs_tbl_ops, c) ||
        kit_level_cells(art, lv, b, tbl_lanes, sizeof tbl_lanes / sizeof tbl_lanes[0], c))
        return -1;
    const char *v = c[LC_TYPE], *v2 = c[LC_TYPE2];
    /* the helper's two trailing parameters and the calls' two trailing arguments: one pair,
     * written from the same names (tn, bn) */
    const char *tn = "t", *bn = "b";
    kb tail, call;
    kb_init(&tail, art->a);
    kb_init(&call, art->a);
    kb_printf(&tail, ", %s %s, %s %s", v2, tn, v, bn);
    kb_printf(&call, ", %s, %s", tn, bn);
    if (tail.oom || !tail.p || call.oom || !call.p) return kit_fail(art, "window family: out of memory");
    const char *m = NULL;
    vs_head(o, "always_inline", blk, "p", NULL, tail.p);
    if (vs_tbl_member(o, art, c, tn, bn, "    ", "p", &m)) return -1;
    vs_all_lanes(o, c, m, VS_LANE_ONES);
    kb t;
    kb_init(&t, art->a);
    vs_tbl_setup(&t, c, "m", bm);
    if (t.oom || !t.p) return kit_fail(art, "window family: out of memory");
    *setup = t.p;
    *args = call.p;
    return 0;
}

/* THE V LEVEL TABLE (neon_v.md §4.2; walk_vector.md §3.2 H2): at which
 * level a V stretch's block renders. Its rows are V's rows of the ONE (form,
 * level) table (formlevels.def: `span-vector-w32`, `span-vector-q16`, their
 * level, deny and contract), in V's order (`v_rows`), walked by the kit's
 * one first-match walk, kit_walk (deny, gate, then the art admits the row's
 * level), so a deny's trace is the walk's. Each row's block writer, whose
 * signature is V's own (it writes its own head and returns `setup` and
 * `args`), is `vs_writer[FLV_...]`. No row: the stretch keeps its wrapper and
 * the selector calls `__body`. Read only by vs_level_of, vs_span_fn and
 * wf_span_v_define (D204 add. 1); no level is named elsewhere in this file. */
static const vs_block_writer vs_writer[MF_NFORMLV] = {
    [FLV_V_W32] = vs_nib_b,
    [FLV_V_Q16] = vs_tbl_b,
};
static const unsigned v_rows[] = { FLV_V_W32, FLV_V_Q16 };
#define VS_NLV (sizeof v_rows / sizeof v_rows[0])

/* kit.h: V's level rows' contracts (formlevels.def's ct cells), V's span
 * rows' own shape (window.h WF_SERVES_SPAN), table `wfV`. */
const gate_contract wf_v_w32_ct = { "wfV", "span-vector-w32", NU(use_nothing), { WF_SERVES_SPAN } };
const gate_contract wf_v_q16_ct = { "wfV", "span-vector-q16", NU(use_nothing), { WF_SERVES_SPAN } };

/* The V level table's accessors (kit_table): row i's contract, its
 * predicate (the art, the walk's input, admits the row's level) and its deny
 * (the row's options.def name, or NULL). */
static const gate_contract *vlv_ct(size_t i)
{
    return mf_formlv[v_rows[i]].ct;
}

static int vlv_holds(size_t i, const void *x)
{
    const mf_art *art = x;
    return art->levels >> mf_formlv[v_rows[i]].level & 1;
}

static const char *vlv_opt(size_t i)
{
    return mf_formlv[v_rows[i]].opt;
}

static const kit_table v_level_table = { "wfV", VS_NLV, vlv_ct, NULL, NULL, vlv_holds, vlv_opt };

/* The V level table's searcher: kit_walk over its rows at define, the gate
 * reading the site, its trace under the site's handle; the chosen row, or
 * NULL. */
static const mf_formdecl *vs_level_of(const wf_rc *rc)
{
    gate_in in = { .s = rc->site, .art = rc->art };
    gate_tctx tc = { rc->art, "wfV", rc->handle, MF_PH_DEFINE, &in, 1, 0, 0, NULL };
    gate_verdict why = { 0, 0 };
    size_t i = kit_walk(&v_level_table, 0, &in, MF_PH_DEFINE, rc->art->denies, rc->art, &tc,
                        &why);
    return i < VS_NLV ? &mf_formlv[v_rows[i]] : NULL;
}

/* The set of stretch `st` as a 256-bit bitmap (bit x of bm[x >> 3]), from
 * which every block writer computes its own tables. */
static void vs_set_bitmap(const struct wf_plan *w, const struct wf_stretch *st, uint8_t bm[32])
{
    memset(bm, 0, 32);
    for (unsigned x = 0; x < 256; x++)
        if (kit_pos_in(w->set[st->i], x)) bm[x >> 3] |= (uint8_t)(1u << (x & 7));
}

/* V's SPAN FUNCTION at level row `row` for stretch `st` (block_span.md
 * §4.1), one writer for every level: the block helper `<fn>_b` by the row's
 * writer, then `<fn>` = `<p>_mf<h>_vs<j>__<stamp>`, which tests the
 * stretch's K bytes S[C + LO] .. S[C + LO + K - 1] by blocks of B = `b`,
 * the last block flush with the stretch's end. Inside the caller's bracket.
 * READS exactly the stretch's bytes (§4.2: every trip reads [p + i, p + i +
 * B) with i + B < K, the last [p + K - B, p + K), K >= B), which the hoisted
 * bound placed inside the subject. So K >= 16 is a SAFETY precondition:
 * below it no block fits, and the renderer refuses (a kit_fail, never a
 * decline). `<fn>`'s name, or NULL recorded on the art. */
static const char *vs_span_fn(mf_sink *o, wf_rc *rc, const struct wf_stretch *st,
                              const mf_formdecl *row, const char *stamp, unsigned b)
{
    mf_art *art = rc->art;
    const unsigned k = st->k;
    if (k < WF_VBLK_MIN) {
        kit_fail(art, "window family: a vector span of %u positions (%u at least)", k,
                 (unsigned)WF_VBLK_MIN);
        return NULL;
    }
    uint8_t bm[32];
    vs_set_bitmap(rc->w, st, bm);
    const char *fn = vs_name(rc, st, stamp, 0), *blk = vs_name(rc, st, stamp, 1);
    if (!fn || !blk) return NULL;
    kb base;
    kb_init(&base, art->a);
    kb_printf(&base, "%s + %s", rc->S, rc->C);
    kb at;
    kb_init(&at, art->a);
    wf_at(&at, base.p ? base.p : "", rc->w->off[st->i]);
    if (base.oom || at.oom || !at.p) {
        kit_fail(art, "window family: out of memory");
        return NULL;
    }
    const char *setup, *args;
    if (vs_writer[row - mf_formlv](o, art, row->level, b, blk, bm, &setup, &args)) return NULL;
    vs_head(o, "always_inline", fn, rc->S, rc->C, NULL);
    if (*setup) kit_out(o, "%s", setup);
    kit_out(o, "    const unsigned char *p = %s;\n    size_t i = 0;\n", at.p);
    kit_out(o, "    for (; i + %u < %u; i += %u) if (!%s(p + i%s)) return 0;\n", b, k, b, blk, args);
    kit_out(o, "    return %s(p + (%u - %u)%s);\n}\n", blk, k, b, args);
    return fn;
}

/* One V level's text context: the stretch, its row, stamp and block width,
 * and `top`, where the text hands back the span function's name. */
typedef struct { wf_rc *rc; const struct wf_stretch *st; const mf_formdecl *row;
                 const char *stamp; unsigned b; const char *top; } vs_blk;
/* The level's text inside kit_level_block: the span function, its name kept in `top`. */
static int vs_blk_text(void *ctx, mf_sink *o)
{
    vs_blk *c = ctx;
    c->top = vs_span_fn(o, c->rc, c->st, c->row, c->stamp, c->b);
    return c->top ? 0 : -1;
}

/* V's file-scope text for the site's V stretch `st` (block_span.md §5):
 * `<p>_mf<h>_vs<j>__body`, whose value is the stretch's text in its T-head
 * form (wf_span_h at st->h); where the V level table gives a row and the
 * sink offers the bracket, the row's level block, bracketed whole, its
 * header a fact on the art (the kit's one level-block writer,
 * kit_level_block), B the level's vw where K >= vw, else WF_VBLK_MIN; then
 * the selector `<p>_mf<h>_vs<j>`, ONE call (to `__<stamp>` where the block
 * is written, else to `__body`) by the kit-wide selector writer, whose call
 * line it brackets, and the site's
 * MEMFN_FORMS token `span-vector@<stamp>`. Every function is always_inline:
 * the wrapper is code organization in source (D201 add. 2); `__body` is also
 * `unused`, so its head is the same line at every layer (C18 (c)). The
 * parameters keep the walk's own names, so the body's text is the walk's,
 * unchanged. A sink with no bracket gets the body alone (ofsskip's
 * prefix_holds: a host that cannot count guarded bytes gets no level). */
int wf_span_v_define(wf_rc *rc, const struct wf_stretch *st, mf_sink *out)
{
    mf_art *art = rc->art;
    const char *fn = vs_name(rc, st, NULL, 0), *body = vs_name(rc, st, "body", 0);
    kb t;
    kb_init(&t, art->a);
    if (!fn || !body || wf_span_h(rc, &t, st)) return -1;
    if (t.oom || !t.p) return kit_fail(art, "window family: out of memory");
    vs_head(out, "always_inline, unused", body, rc->S, rc->C, NULL);
    kit_out(out, "    return %s;\n}\n\n", t.p);
    const mf_formdecl *row = vs_level_of(rc);
    const char *top = NULL, *stamp = NULL;
    if (row && out->simd_open && out->simd_close) {
        const mf_level *L = kit_level(row->level);
        const unsigned b = st->k >= L->vw ? L->vw : WF_VBLK_MIN;
        stamp = L->stamp;
        vs_blk c = { rc, st, row, stamp, b, NULL };
        if (kit_level_block(out, &art->includes, row->level, vs_blk_text, &c)) return -1;
        top = c.top;
    }
    /* no row: `top` is NULL and kit_selector reads no level */
    if (kit_selector(fn, body, top, row ? (int)row->level : -1, vs_sel_head, vs_sel_call, rc, out))
        return -1;
    if (top) kit_note_form(&art->forms, row->form, &row->level, 1);
    return 0;
}
