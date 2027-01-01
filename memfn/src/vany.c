/* SPDX-License-Identifier: 0BSD
 * Provenance: original pcrec-memory-functions text; no third-party source
 *   (memfn/PROVENANCE.md). The block loop and the overlapped final block
 *   follow vrun.c's (pcrec's own, D145 addendum 1); the compare-each-byte-
 *   and-OR idea is the textbook one (Rust memchr's memchr2/memchr3 among
 *   others: an idea, no text taken). The vector operations are the
 *   compiler's documented intrinsics, named, not copied.
 *
 * memfn/src/vany.c — A STANDALONE SIMD-LAYER KERNEL: "find the first
 * position in [pos, n) whose byte is any of K arbitrary bytes", K 2..3
 * (lane simdset, Frank's go to the kit 2026-10-29, step 2; it generalizes
 * plan row [MEMFN-PAIRSIMD], the arbitrary-pair two-compares-and-OR form,
 * which is the K = 2 case). K1's F2 (`mf_ref_find_any2/3`) states what it
 * answers.
 *
 * NOT ROUTED. No mf_site row, no fn_rows[]/fd_rows[] entry, no options.def
 * row (its level rows in formlevels.def, `vany-w16`/`vany-w32`, name no deny
 * and no contract, and it walks them itself, by `vany_rows`): no pcrec site
 * can reach it, so no pcrec byte moves and no deny exists (a deny only where
 * a caller can be slower). Its one entry is the
 * stand-alone product's `mf_kernel_find_any` (memfn.h), which the kit's G2
 * family `memfn/tests/run_g2_any.py` and, later, the measurement script
 * call. How a priced choice later offers it is an open question
 * (docs/dev/lanes/simdset_report.md), not decided by this file.
 *
 * THE KERNEL (walk_vector.md §3.2 H1, R-64 U3): this file's level writer
 * is THE set-find kernel, `kit_kern_level` (kit.h), with its EQ-OR
 * membership (`kit_eqor_*`); the walk form's level bodies (window_find.c)
 * are the same kernel at the site's names, offset and head attributes, with
 * the membership its row chooses. vany's entry stays NOT ROUTED and renders
 * the kernel at d = 0 with its own names, byte for byte as before (the
 * render diff, memfn/tests/run_g2_render.sh, holds it).
 *
 * THE TEXT, in the seam's shape (ofsskip.c, D155) so a later routing can
 * reuse it: `<fn>__body`, the scalar byte loop; one helper `<fn>__<stamp>`
 * per row of its own the caller's TARGET admits (unit U2: no CPU `#if`; the text is
 * right inside that target's region), ascending, each falling through to
 * the next lower rendered helper (else `__body`) on a span too short for
 * one block; then the selector `<fn>`, ONE call to the top rendered helper,
 * else to the body. The helpers' headers are FACTS (the caller's
 * `includes`, written at file scope ahead of the region; review 2026-11-08
 * r5 X-1), never text here; every level-dependent byte is inside the sink's
 * brackets, so a sink without them is refused where a level renders (r5
 * SEAM-5: memfn.h's contract, no unbracketed guarded text). Every function is
 * `static inline size_t f(const unsigned char *subject, size_t n, size_t pos)`
 * and returns the least i in [pos, n) with subject[i] a member, else n.
 *
 * THE FORM, per level of register width VW: broadcast each DISTINCT member
 * once; per block, one unaligned load, one compare-equal per member, ORed,
 * one movemask; the lowest set lane is the answer. Blocks ascend from pos;
 * past the last whole block, ONE overlapped final block at n - VW. Its
 * lanes below the first unscanned position need no mask: they lie inside
 * the last whole block, which held no member (DERIVED, below).
 *
 * OVER-READ / BOUNDARY ARGUMENT (every function reads only [pos, n)):
 *   - The body reads subject[i] for pos <= i < n only.
 *   - A helper's entry test sends `pos >= n` and `n - pos < VW` to the
 *     fall-through, so below it n - pos >= VW and at least one whole block
 *     runs.
 *   - A whole block at i is taken while n - i >= VW (i <= n holds
 *     throughout, so the subtraction cannot wrap): it reads [i, i + VW),
 *     inside [pos, n) since i >= pos.
 *   - The loop exits with 0 <= n - i < VW. If i == n nothing is left. Else
 *     the final block reads [f, n), f = n - VW; f >= pos by the entry test.
 *     The previous whole block was [i - VW, i), and f >= i - VW, so the
 *     final block's lanes below i (j < i - f) lie in that block, which held
 *     no member: its lowest set lane is >= i, so it needs no mask.
 *   - Nothing is read at or past n, nothing below pos, on any path; the
 *     tail is never a partial vector load and there is no scalar tail loop
 *     at a level (spans shorter than VW go to the next level down).
 *   - Held by G2 (run_g2_any.py): guard pages at s + n and below s + pos,
 *     every length 0..2 VW + 9, every alignment, and plants that move each
 *     bound by one byte must FAULT.
 *
 * D149, every constant of the form:
 *   VW         DERIVED: the level's register width (levels.def).
 *   the entry cut-over (n - pos < VW -> the next level down)  DERIVED as a
 *              correctness bound: the smallest span one block reads. Whether
 *              the next level down or the body is faster somewhat above VW
 *              is UNMEASURED DEFAULT: no other cut-over is written.
 *   the loop   UNMEASURED DEFAULT: 1x (one block per iteration), unaligned
 *              loads from pos with no alignment prologue. A 2x/4x unroll
 *              (Rust memchr reads 4 vectors per iteration on long spans) and
 *              an aligned main loop are variants for the measurement card's
 *              first run, not built.
 *   K          CHOSEN shape bound (VANY_MAX_K 3): the charter's 2..3. A K
 *              past 3 is the set-find's territory (the finder),
 *              where a compare per member stops being the obvious form.
 *   duplicates DERIVED: a repeated member is compared once (OR is
 *              idempotent), so `bytes` {a, a} renders a one-compare kernel.
 */
#include <stdarg.h>
#include <stdio.h>
#include <string.h>

#include "kit.h"

#define VANY_MAX_K 3

/* The level's intrinsic spellings: the only per-level text of the form,
 * levels_c.def's cells (walk_vector.md §3.2 H2 "Spellings", register row 44).
 * Which levels the kernel SERVES is its own declared fact, its rows in
 * formlevels.def (`vany-w16`, `vany-w32`; walk_vector.md §3.2 H2), never
 * derived from whether a spelling exists (neon_v.md §4.7). A level
 * levels.def gains without a vany row is not served: the kernel renders its
 * body and selector there (at armv8-a, whose q16 level has no vany row). A
 * served level missing any spelling is an internal inconsistency, refused,
 * never rendered. */
typedef struct {
    const char *c[LC_NOP];
} vany_ops;

/* kit.h: the ops the EQ-OR membership spells (vany's six, kit_eqor_*),
 * published for every writer that shares it (the walk form's EQ-OR rows). */
static const unsigned eqor_ops[] = { LC_TYPE, LC_SET1, LC_LOAD, LC_OR, LC_CMPEQ, LC_MOVEMASK };
const kit_ops kit_eqor_ops = { eqor_ops, sizeof eqor_ops / sizeof eqor_ops[0] };

/* Level `lv`'s spellings of vany's six ops into *v, levels_c.def's cells at
 * the level's own width (kit_level_cells, no art: the kernel has none): 0,
 * or -1 where a cell is missing. Asked once per served level, by the entry's
 * validation; the level text reads what it fetched. */
static int vany_ops_of(unsigned lv, vany_ops *v)
{
    *v = (vany_ops){ { 0 } };
    return kit_level_ops(NULL, lv, kit_level(lv)->vw, &kit_eqor_ops, v->c);
}

/* vany's rows of the ONE (form, level) table, named by index in walker
 * order (ascending; each falls to the previous), as every member names its
 * rows (walk_vector.md §3.2 H2; r391 STRUCT-1): a row formlevels.def gains
 * is walked only once it is named here. */
static const unsigned vany_rows[] = { FLV_VANY_W16, FLV_VANY_W32 };
#define VANY_NROWS (sizeof vany_rows / sizeof vany_rows[0])

/* Writes a refusal into err[0..errn) and returns -1. */
static int vany_refuse(char *err, size_t errn, const char *fmt, ...)
    __attribute__((format(printf, 3, 4)));
static int vany_refuse(char *err, size_t errn, const char *fmt, ...)
{
    if (err && errn) {
        va_list ap;
        va_start(ap, fmt);
        vsnprintf(err, errn, fmt, ap);
        va_end(ap);
    }
    return -1;
}

/* kit.h: THE KIT'S size_t FUNCTION HEAD and its opening brace. */
void kit_fn_head(mf_sink *o, const char *attrs, const char *name, const char *suffix,
                 const char *s, const char *n, const char *pos)
{
    if (attrs && *attrs)
        kit_out(o, "static inline __attribute__((%s)) size_t %s%s(const unsigned char *%s, "
                   "size_t %s, size_t %s)\n{\n", attrs, name, suffix, s, n, pos);
    else
        kit_out(o, "static inline size_t %s%s(const unsigned char *%s, size_t %s, size_t %s)\n"
                   "{\n", name, suffix, s, n, pos);
}

/* The head every function vany renders shares, `<fn><suffix>` over its own
 * names (no attribute). */
static void vany_head(mf_sink *o, const char *fn, const char *suffix)
{
    kit_fn_head(o, "", fn, suffix, "subject", "n", "pos");
}

/* The scalar body: the plain byte loop over [pos, n), one test per member. */
static void vany_body(mf_sink *o, const char *fn, const uint8_t *m, unsigned k)
{
    vany_head(o, fn, "__body");
    o->puts(o->u, "    for (size_t i = pos; i < n; i++)\n"
                  "        if (");
    for (unsigned j = 0; j < k; j++)
        kit_out(o, "%ssubject[i] == %u", j ? " || " : "", m[j]);
    o->puts(o->u, ") return i;\n"
                  "    return n;\n"
                  "}\n\n");
}

/* One block's member mask at `addr` (C text): `(MTYPE)MOVEMASK(OR(EQ(x,
 * v0), EQ(x, v1)...))` over the block's load `x`, MTYPE the row's mask
 * type (formlevels.def's mask columns, walk_vector.md §3.2 H1/H2). The
 * kernel's EQ-OR membership writer: vany's, and the walk form's at a set of
 * at most three members (walk_vector.md §4.2). */
void kit_eqor_mask(mf_sink *o, const kit_eqor *e, const char *ind, const char *addr)
{
    const char *const *c = e->c;
    kit_out(o, "%sconst %s x = %s((const %s *)(%s));\n"
               "%s%s m = (%s)%s(",
            ind, c[LC_TYPE], c[LC_LOAD], c[LC_TYPE], addr, ind, e->mtype, e->mtype,
            c[LC_MOVEMASK]);
    for (unsigned j = 0; j + 1 < e->k; j++) kit_out(o, "%s(", c[LC_OR]);
    for (unsigned j = 0; j < e->k; j++)
        kit_out(o, "%s%s(x, v%u)%s", j ? ", " : "", c[LC_CMPEQ], j, j ? ")" : "");
    o->puts(o->u, ");\n");
}

/* The EQ-OR membership's setup line: each distinct member broadcast once,
 * `    const T v0 = SET1((char)m0), v1 = ..;`. */
void kit_eqor_setup(mf_sink *o, const kit_eqor *e)
{
    kit_out(o, "    const %s ", e->c[LC_TYPE]);
    for (unsigned j = 0; j < e->k; j++)
        kit_out(o, "%sv%u = %s((char)%u)", j ? ", " : "", j, e->c[LC_SET1], e->m[j]);
    o->puts(o->u, ";\n");
}

/* The first member lane of mask `m`: `(size_t)CTZ(m)`, or `((size_t)CTZ(m)
 * >> SHIFT)` where the row's lanes are wider than one mask bit. */
static void kern_lane(kb *b, const mf_formdecl *row)
{
    if (row->shift) kb_printf(b, "((size_t)%s(m) >> %u)", row->ctz, row->shift);
    else            kb_printf(b, "(size_t)%s(m)", row->ctz);
}

/* The kernel's own scratch (it has no art): a bump pool on the writer's
 * stack for the few position texts it composes (each < 256 bytes). */
typedef struct { char *p; size_t left; } kern_pool;
static void *kern_alloc(void *u, size_t n)
{
    kern_pool *q = u;
    if (n > q->left) return NULL;
    void *r = q->p;
    q->p += n;
    q->left -= n;
    return r;
}

/* kit.h: one level's helper, UNBRACKETED (kit_level_block's text, so the
 * bracket, the header bit and the blank line are that writer's; the walk
 * form's fit test counts it into a counting sink; ctx a const kit_kern *): the entry test, the setup,
 * the block loop and the final block (the module comment's THE FORM), in
 * position terms q = pos + d and returning p - d (kit.h kit_kern). No guard
 * (unit U2): the level is rendered only where the target admits it, and the
 * host's region supplies its ISA. At d = 0 every `+ d` / `- d` is dropped
 * (wf_at), so vany's text is the kernel at its own names. */
int kit_kern_text(void *ctx, mf_sink *o)
{
    const kit_kern *k = ctx;
    const mf_level *l = kit_level(k->row->level);
    char pool[2048];
    kern_pool q = { pool, sizeof pool };
    mf_arena a = { &q, kern_alloc };
    kb at, atp, base, hit, last, lhit, miss;
    kb_init(&at, &a);
    kb_init(&atp, &a);
    kb_init(&base, &a);
    kb_init(&hit, &a);
    kb_init(&last, &a);
    kb_init(&lhit, &a);
    kb_init(&miss, &a);
    wf_at(&at, k->pos, k->d);                       /* q = pos + d */
    if (k->d) kb_printf(&atp, "(%s)", at.p ? at.p : "");
    else      kb_puts(&atp, at.p ? at.p : "");
    kb_puts(&base, "i + ");
    kern_lane(&base, k->row);
    wf_at(&hit, base.p ? base.p : "", -k->d);       /* a block hit, as p - d */
    kb_printf(&last, "%s - %u + ", k->n, l->vw);
    kern_lane(&last, k->row);
    wf_at(&lhit, last.p ? last.p : "", -k->d);      /* the final block's hit */
    wf_at(&miss, k->n, -k->d);                      /* no member: n - d */
    if (at.oom || atp.oom || base.oom || hit.oom || last.oom || lhit.oom || miss.oom ||
        !hit.p || !lhit.p || !miss.p)
        return -1;
    char suffix[40];
    snprintf(suffix, sizeof suffix, "__%s", l->stamp);
    kit_fn_head(o, k->attrs, k->fn, suffix, k->s, k->n, k->pos);
    kit_out(o, "    if (%s >= %s || %s - %s < %u) return %s(%s, %s, %s);\n", at.p, k->n, k->n,
            atp.p, l->vw, k->fall, k->s, k->n, k->pos);
    if (k->setup && k->setup(k->ctx, o)) return -1;
    char addr[512];
    kit_out(o, "    size_t i = %s;\n"
               "    for (; %s - i >= %u; i += %u) {\n", at.p, k->n, l->vw, l->vw);
    snprintf(addr, sizeof addr, "%s + i", k->s);
    if (k->mask(k->ctx, o, "        ", addr)) return -1;
    kit_out(o, "        if (m) return %s;\n"
               "    }\n"
               "    if (i == %s) return %s;\n"
               "    {\n", hit.p, k->n, miss.p);
    snprintf(addr, sizeof addr, "%s + (%s - %u)", k->s, k->n, l->vw);
    if (k->mask(k->ctx, o, "        ", addr)) return -1;
    kit_out(o, "        if (m) return %s;\n"
               "    }\n"
               "    return %s;\n"
               "}\n", lhit.p, miss.p);
    return 0;
}

/* kit.h: THE SET-FIND KERNEL, one level's helper, bracketed whole by the
 * kit's one level-block writer, its header bit ORed into *includes. 0, or
 * -1 (a writer failed or the kernel's scratch ran out). */
int kit_kern_level(mf_sink *o, uint32_t *includes, const kit_kern *k)
{
    return kit_level_block(o, includes, k->row->level, kit_kern_text, (void *)k);
}

/* vany's membership callbacks over its EQ-OR context. */
static int vany_setup_cb(const void *ctx, mf_sink *o)
{
    kit_eqor_setup(o, ctx);
    return 0;
}

static int vany_mask_cb(const void *ctx, mf_sink *o, const char *ind, const char *addr)
{
    kit_eqor_mask(o, ctx, ind, addr);
    return 0;
}

/* One row's block (its level's): the kernel at d = 0 over vany's own names
 * and head, its EQ-OR membership over the distinct members. 0, or -1. */
static int vany_level(mf_sink *o, const char *fn, const mf_formdecl *row, const char *fall,
                      const uint8_t *m, unsigned k, const vany_ops *v, uint32_t *includes)
{
    kit_eqor e = { v->c, row->mtype, m, k };
    kit_kern kk = { fn, "", "subject", "n", "pos", fall, 0, row, vany_setup_cb, vany_mask_cb,
                    &e };
    return kit_kern_level(o, includes, &kk);
}

/* The selector's line writers (kit_selector): its head, and its one call
 * line `    return <callee>(subject, n, pos);` (ctx: the body's name). */
static int vany_sel_head(const void *ctx, const char *name, mf_sink *o)
{
    (void)ctx;
    vany_head(o, name, "");
    return 0;
}

static int vany_sel_call(const void *ctx, const char *callee, mf_sink *o)
{
    (void)ctx;
    kit_out(o, "    return %s(subject, n, pos);\n", callee);
    return 0;
}

/* The selector `<fn>`: ONE call (D155; unit U2), to the top rendered level,
 * else to the body, by the kit-wide selector writer (ARV-6), which brackets
 * the call naming a level (it depends on the target). */
static int vany_selector(mf_sink *o, const char *fn, uint32_t levels)
{
    char body[256], top[256];
    snprintf(body, sizeof body, "%s__body", fn);
    unsigned lv = levels ? 31u - (unsigned)__builtin_clz(levels) : 0;
    if (levels) snprintf(top, sizeof top, "%s__%s", fn, kit_level(lv)->stamp);
    return kit_selector(fn, body, levels ? top : NULL, (int)lv, vany_sel_head, vany_sel_call,
                        body, o);
}

int mf_kernel_find_any(mf_sink *o, const char *fn, const uint8_t *bytes, unsigned k,
                       const mf_target *t, uint32_t *includes, char *err, size_t errn)
{
    if (!t || !mf_target_c_of(t))
        return vany_refuse(err, errn, "find-any: the target is not a row of the kit's table");
    /* the levels it renders: its rows' (formlevels.def) the target admits */
    uint32_t levels = 0;
    const unsigned admitted = kit_target_levels(t);
    for (size_t i = 0; i < VANY_NROWS; i++)
        if (admitted >> mf_formlv[vany_rows[i]].level & 1)
            levels |= 1u << mf_formlv[vany_rows[i]].level;
    if (!o || !o->puts || !o->vprintf)
        return vany_refuse(err, errn, "find-any: the sink needs `puts` and `vprintf`");
    if (levels && (!o->simd_open || !o->simd_close))
        return vany_refuse(err, errn, "find-any: target `%s` admits a level the kernel serves, and the sink "
                           "offers no `simd_open`/`simd_close` to bracket it", t->name);
    if (!includes)
        return vany_refuse(err, errn, "find-any: `includes` is NULL (the headers the text "
                           "needs are reported there)");
    if (!fn || !kit_is_ident(fn) || strlen(fn) > 200)
        return vany_refuse(err, errn, "find-any: `fn` must be a C identifier of at most 200 bytes");
    if (!bytes || k < 2 || k > VANY_MAX_K)
        return vany_refuse(err, errn, "find-any: K must be 2..%d bytes, got %u", VANY_MAX_K, k);
    vany_ops ops[MF_NLEVEL];
    for (unsigned lv = 0; lv < MF_NLEVEL; lv++)
        if (levels & 1u << lv && vany_ops_of(lv, &ops[lv]))
            return vany_refuse(err, errn, "find-any: no form at level %s", kit_level(lv)->stamp);

    uint8_t m[VANY_MAX_K];
    unsigned nm = 0;
    for (unsigned j = 0; j < k; j++) {
        unsigned d = 0;
        while (d < nm && m[d] != bytes[j]) d++;
        if (d == nm) m[nm++] = bytes[j];
    }

    *includes = 0;   /* each rendered level's bit: kit_level_block's report */
    vany_body(o, fn, m, nm);
    char fall[256];
    snprintf(fall, sizeof fall, "%s__body", fn);
    /* its walker, the one noted deviation from kit_walk (walk_vector.md
       §3.2 H2: no site, no art, no hooks to gate): its rows (vany_rows),
       ascending, each falling to the previous */
    for (size_t i = 0; i < VANY_NROWS; i++) {
        const mf_formdecl *row = &mf_formlv[vany_rows[i]];
        const unsigned lv = row->level;
        if (!(levels & 1u << lv)) continue;
        if (vany_level(o, fn, row, fall, m, nm, &ops[lv], includes)) return -1;
        snprintf(fall, sizeof fall, "%s__%s", fn, kit_level(lv)->stamp);
    }
    return vany_selector(o, fn, levels);
}
