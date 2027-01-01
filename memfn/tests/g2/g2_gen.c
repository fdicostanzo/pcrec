/* SPDX-License-Identifier: 0BSD
 * Provenance: original pcrec-memory-functions text (G2, lane memfng2).
 *
 * memfn/tests/g2/g2_gen.c — G2's site GENERATOR and the kit's only caller in
 * G2. It
 *   1. generates sites over the vocabulary memfn.h and integration.md §14
 *      accept (G2's own description, g2.h), deterministically from a seed;
 *   2. renders each through the kit (mf_emit, or mf_define + mf_use, or
 *      + mf_call) with a sink and hooks written here per the header;
 *   3. wraps each rendering in a test function and writes batches of them,
 *      with G2's descriptor of each site, as C translation units for the
 *      driver (g2_driver.c), which compares them with G2's own reference
 *      loop (g2_ref.c) and never sees the kit;
 *   4. runs the REFUSAL table: shapes outside the vocabulary, each of which
 *      must come back as a clean error (nonzero, non-empty mf_art_error),
 *      never as code.
 *
 * Usage: g2_gen OUTDIR [--seed N] [--batch N] [--mutate K] [--sites N]
 *   --mutate K   W2 witness. K 1-4 corrupt each site's rendered text at the
 *                first match (1 '<' -> '<=', 2 '>=' -> '>', 3 '+ 1' -> '+ 2',
 *                4 '==' -> '!='); K 5-7 hand the kit a wrong hook (5 lo + 1,
 *                6 n + 1, 7 fl - 1) while the reference keeps the true one.
 *                The descriptor records which sites were mutated.
 * Writes OUTDIR/batch_NNN.c, OUTDIR/g2_all.c, OUTDIR/gen_results.txt.
 */
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "memfn.h"
#include "g2.h"

/* MF_SITE_ABI 13 (R17-b' B2, PR-4): mf_need is RE-NUMBERED with an UNSTATED
 * zero, and every term and read predicate STATES its need. G2's sites were
 * written when 0 meant REQUIRED (their memset/zero-filled terms say
 * REQUIRED that way), so at the kit call a zero need is stated REQUIRED, the
 * meaning those sites were written with; a value G2 sets itself (OPTIONAL,
 * an out-of-enum 5) is passed unchanged, and the one refusal case that
 * tests an UNSTATED need clears `g2_need_fill` for its own call. (Not part
 * of the blinded text: lane fdb2.) */
/* MF_SITE_ABI 14 (R-23): mf_site.body is STATED too (its zero is UNSTATED and
 * refused). G2's sites were written before the field existed, so at the kit
 * call an unstated body is stated ONESHOT, the call mode every entry body of
 * the checked kit has; a value G2 sets itself (PARAM, an out-of-enum 9) is
 * passed unchanged, and the refusal case that tests an UNSTATED body clears
 * `g2_body_fill` for its own call. (Not part of the blinded text: lane r23.) */
static int g2_body_fill = 1;
static int g2_need_fill = 1;
static void g2_need(mf_site *w)
{
    if (g2_body_fill && w->body == MF_BODY_UNSTATED) w->body = MF_BODY_ONESHOT;
    if (!g2_need_fill) return;
    if (w->op != MF_OP_ALL_PRESENT && w->pred.need == MF_NEED_UNSTATED)
        w->pred.need = MF_REQUIRED;
    for (unsigned i = 0; i < w->pred.nterm && i < MF_MAX_TERM; i++)
        if (w->pred.term[i].need == MF_NEED_UNSTATED) w->pred.term[i].need = MF_REQUIRED;
}

/* MF_SITE_ABI 18 (R-26.1/R-26.2, lane r26z1; NOT blinded text): a forward
 * FIND's predicate STATES its class (the renderer interface since MF_SITE_ABI
 * 20, which G2 drives directly), applied at the kit call after every
 * perturbation: a context stop (every term below the candidate) is CONTEXT
 * (a read outside the subject fails its term, G2's reference's reading
 * too); every other one is span 0, BOUNDED. A site stating a class keeps it.
 * (The window facts W0-W2 and R-26's prefix/context facts this once stated
 * left the site at D172 S2 commit 6.) */
static void g2_span0(mf_site *w)
{
    if (w->op != MF_OP_FIND || w->reverse || !w->pred.nterm || w->pred.span_class) return;
    int below = 1;
    for (unsigned i = 0; i < w->pred.nterm && i < MF_MAX_TERM; i++) {
        const mf_term *t = &w->pred.term[i];
        if (t->offset + (t->kind == MF_T_RUN ? (int32_t)t->run_len : 1) > 0) below = 0;
    }
    w->pred.span_class = below ? MF_SPAN_CONTEXT : MF_SPAN_BOUNDED;
}

static mf_site g2_win(const mf_site *s)
{
    mf_site w = *s;
    g2_need(&w);
    g2_span0(&w);
    return w;
}
#define G2W(s) (&(struct { mf_site v; }){ g2_win(s) }.v)

/* ---- deterministic randomness -------------------------------------------- */

static uint64_t rng_state = 0x9e3779b97f4a7c15ULL;
static uint64_t rnd(void)
{
    uint64_t z = (rng_state += 0x9e3779b97f4a7c15ULL);
    z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL;
    z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL;
    return z ^ (z >> 31);
}
static unsigned rn(unsigned n) { return n ? (unsigned)(rnd() % n) : 0; }

/* lane g2x's own stream: what g2x adds to the ORIGINAL families (the base
 * space's on_miss_leaves) draws from here, so the original space's sites are
 * the same sites they were, with only that field added */
static uint64_t rng2_state = 0x5851f42d4c957f2dULL;
static unsigned rn2(unsigned n)
{
    uint64_t z = (rng2_state += 0x9e3779b97f4a7c15ULL);
    z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL;
    z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL;
    z ^= z >> 31;
    return n ? (unsigned)(z % n) : 0;
}

/* ---- a growable text buffer ---------------------------------------------- */

typedef struct { char *p; size_t n, cap; } buf;
static void bput(buf *b, const char *s, size_t k)
{
    if (b->n + k + 1 > b->cap) {
        b->cap = (b->n + k + 1) * 2 + 256;
        b->p = realloc(b->p, b->cap);
        if (!b->p) { perror("realloc"); exit(2); }
    }
    memcpy(b->p + b->n, s, k);
    b->n += k;
    b->p[b->n] = 0;
}
static void bputs(buf *b, const char *s) { bput(b, s, strlen(s)); }
static void bvf(buf *b, const char *fmt, va_list ap)
{
    char tmp[4096];
    va_list aq;
    va_copy(aq, ap);
    int k = vsnprintf(tmp, sizeof tmp, fmt, aq);
    va_end(aq);
    if (k < (int)sizeof tmp) { bput(b, tmp, (size_t)k); return; }
    char *big = malloc((size_t)k + 1);
    vsnprintf(big, (size_t)k + 1, fmt, ap);
    bput(b, big, (size_t)k);
    free(big);
}
static void bf(buf *b, const char *fmt, ...)
{
    va_list ap;
    va_start(ap, fmt);
    bvf(b, fmt, ap);
    va_end(ap);
}
static void bclear(buf *b) { b->n = 0; if (b->p) b->p[0] = 0; }

/* ---- the sink: pcrec's buffer behind the adapter -------------------------- */

typedef struct { buf *b; int cmt_open; int cmt_calls; int stamps; } sinku;

static void sk_puts(void *u, const char *s) { bputs(((sinku *)u)->b, s); }
static void sk_vprintf(void *u, const char *f, va_list ap) { bvf(((sinku *)u)->b, f, ap); }
static int sk_cmt_open(void *u, int tier)
{
    sinku *k = u;
    (void)tier;
    k->cmt_calls++;
    if (!k->cmt_open) return 0;
    bputs(k->b, "/* ");
    return 1;
}
static void sk_cmt_close(void *u) { bputs(((sinku *)u)->b, " */"); }
static void sk_stamp(void *u, const char *name, const char *value)
{
    sinku *k = u;
    k->stamps++;
    bf(k->b, "/* stamp %s = %s */\n", name ? name : "(null)", value ? value : "(null)");
}
/* the BODY of a string literal: the quotes are the kit's (memfn.h, M1b) */
static void sk_cstr(void *u, const uint8_t *bytes, size_t len)
{
    buf *b = ((sinku *)u)->b;
    for (size_t i = 0; i < len; i++) bf(b, "\\%03o", bytes[i]);
}
static void sk_comment_byte(void *u, int *prevp, uint8_t byte, int (*extra)(uint8_t))
{
    buf *b = ((sinku *)u)->b;
    int prev = prevp ? *prevp : -1;
    if (byte < 0x20 || byte >= 0x7f || (extra && extra(byte)) ||
        (byte == '/' && prev == '*') || (byte == '*' && prev == '/'))
        bf(b, "\\x%02x", byte);
    else
        bput(b, (const char *)&byte, 1);
    if (prevp) *prevp = byte;
}
static void sk_legend_byte(void *u, uint8_t byte)
{
    buf *b = ((sinku *)u)->b;
    if (byte >= 0x20 && byte < 0x7f && byte != '*' && byte != '/') bput(b, (const char *)&byte, 1);
    else bf(b, "\\x%02x", byte);
}
static void sk_stamp_int(void *u, const char *name, long long value)
{
    sinku *k = u;
    k->stamps++;
    bf(k->b, "/* stamp %s = %lld */\n", name ? name : "(null)", value);
}
static mf_sink mk_sink(sinku *u)
{
    mf_sink s = { u, sk_puts, sk_vprintf, sk_cmt_open, sk_cmt_close, sk_stamp,
                  sk_cstr, sk_comment_byte, sk_legend_byte, sk_stamp_int };
    return s;
}

/* ---- the arena ------------------------------------------------------------ */

static void *ar_alloc(void *u, size_t n) { (void)u; return calloc(1, n ? n : 1); }
static mf_arena g_arena = { NULL, ar_alloc };

/* Every art G2 begins states its target (unit U2): the portable one unless a
 * caller wants SIMD (g2_gen's odd batches state the host's own): an unstated
 * art is refused at its first define. */
static mf_art *g2_art_begin(mf_arena *a, const char *prefix, uint64_t denies,
                            const mf_measures *ms, const mf_analysis *an)
{
    mf_art *art = mf_art_begin(a, prefix, denies, ms, an);
    if (art && mf_art_target(art, mf_portable_target())) return NULL;
    return art;
}

/* ---- G2's site under construction ---------------------------------------- */

typedef struct {
    g2_site  d;
    g2_pred *preds;
    uint8_t (*rb)[G2_MAXT][64];   /* run bytes per (pred, term)               */
    uint8_t (*mb)[G2_MAXT][64];   /* mask bytes                               */
    uint8_t  floor_null;          /* hooks.floor = NULL (driver uses fl 0)    */
    uint8_t  cmt;                 /* comment gate open                        */
    uint8_t  result_decl;         /* ASSIGN/ON_CAND: kit declares `res`       */
    uint8_t  on_miss_mode;        /* 0 flag, 1 goto, 2 return                 */
    uint8_t  table_ref_on;        /* multi-member SET terms carry table_ref   */
    uint8_t  fn_ref_on;
    uint8_t  plan;                /* plan_hint set                            */
    uint8_t  policy_simd;         /* a SIMD-on variant: no bit since U2 (the
                                     art's target admits SIMD, never the word) */
    uint8_t  inloop, sizelean, deny_overlap;
    uint32_t ppm_seed;
    uint8_t  cell_site;           /* generated as a term cell's focus         */
    /* lane g2x: per-predicate plan_hint / plan_pos / fn_ref, set explicitly
     * by the shape families (else derived from ppm_seed / fn_ref_on) */
    uint8_t  plan_explicit;
    uint8_t  *php;
    uint16_t *ppp;
    uint32_t *fnr;
    /* lane g2u */
    uint8_t  floor_zero;          /* with floor_null: the floor hook is the TEXT
                                     "0" (stated), not NULL                   */
    uint8_t  cursor_null;         /* ADVANCE: cursor NULL (Q-G2-14)           */
    uint64_t pdeny;               /* a queued (PENDING-ENFORCE) site's denies */
    uint32_t site_fnr;            /* ALL_PRESENT FUNC: the site's OWN name id
                                     (memfn.h: always `site.pred.fn_ref`);
                                     0 = derived from the per-pred ids        */
    uint8_t  generic_seed;        /* a semantic variant of the generic-row seed:
                                     its hook styles are hard, as the base
                                     space's are                              */
    uint8_t  note_null;           /* lane g2pf: the note / note_tag hooks are NULL */
    /* lane g2m7 (MISMATCH) */
    char    *mm_text;             /* the `fold` hook text (NULL = none), `@` the operand */
    uint8_t  mm_tab[256];         /* the generated fold map (the identity under NONE) */
    uint8_t  mm_arith;            /* the text spells the map arithmetically, not by table */
    uint8_t  mm_var;              /* the map variant (MMV_*), for the census          */
    /* lane g2m6 (STRIDED ADVANCE, MF_SITE_ABI 8): the site's own choices. The shape
     * itself (W = preds[0].nterm, term i at offset i) lives in the predicate. */
    uint8_t  st_cur;              /* the cursor spelling, ST_CUR_N variants            */
    uint8_t  st_mem;              /* the member hook: 0 absent, 1 pcrec's own read (ignores
                                     the byte_expr it is given), 2 the byte_expr form  */
    uint8_t  st_mvar, st_stvar, st_pkvar;  /* the `more` / `step` / `peek` text variants */
    uint8_t  st_cbc;              /* mf_site.count_by_caller                           */
    uint8_t  st_snull, st_cnull;  /* W = 1 only: `s` / `cursor` UNSTATED               */
    uint8_t  st_spk;              /* the per-position set pattern (census)             */
    uint8_t  st_capk, st_cntk;    /* the cap / counter configuration (census)          */
    uint8_t  st_ind;              /* the indent spelling (ST_IND)                      */
} gsite;

/* lane g2m6: the cursor spellings of the STRIDED family. `hook` is the text of the
 * `cursor` hook; `lv` the lvalue the other pcrec hooks (more, step, peek, the member)
 * spell it as; `decl` what the wrapper declares; `res` how it reads the final value. */
/* the indent pcrec hands the kit: four spellings (a STMT site's text starts every line with it) */
#define ST_IND_N 4
static const char *const ST_IND[ST_IND_N] = { "    ", "", "\t\t", "        " };
#define ST_CUR_N 5
static const struct { const char *hook, *lv, *decl, *res; } ST_CUR[ST_CUR_N] = {
    { "cur",      "cur",       "    size_t cur = lo;\n",                                   "cur" },
    { "(cur)",    "cur",       "    size_t cur = lo;\n",                                   "cur" },
    { "g2c.pos",  "g2c.pos",   "    struct { size_t pos; } g2c = { lo };\n",               "g2c.pos" },
    { "g2cv[0]",  "g2cv[0]",   "    size_t g2cv[2] = { lo, 0 };\n",                        "g2cv[0]" },
    { "*g2cp",    "(*g2cp)",   "    size_t g2c0 = lo; size_t *g2cp = &g2c0;\n",            "g2c0" },
};

static const char *combo_label(int op, int h, int form)
{
    static char lb[64];
    static const char *ops[] = { "FIND", "SKIP", "VERIFY", "ALL" };
    static const char *hs[] = { "RETURN", "ASSIGN", "ON_MISS", "ADVANCE", "ON_CAND", "BOOL" };
    static const char *fs[] = { "EXPR", "STMT", "FUNC" };
    snprintf(lb, sizeof lb, "%s/%s/%s", ops[op], fs[form], hs[h]);
    return lb;
}

/* the (op, handoff, form) combinations the contract assigns (§14.1, the
 * header's handoff comments): RETURN/BOOL are EXPR or FUNC values; ASSIGN,
 * ON_MISS, ADVANCE, ON_CAND are STMT. Op x handoff pairs from §14.3 and the
 * op comments: SKIP returns/advances; VERIFY and ALL answer presence. */
static const struct { int op, h, form; } COMBOS[] = {
    { G2_OP_FIND,   G2_H_RETURN,  G2_FORM_EXPR }, { G2_OP_FIND,   G2_H_RETURN,  G2_FORM_FUNC },
    { G2_OP_FIND,   G2_H_BOOL,    G2_FORM_EXPR }, { G2_OP_FIND,   G2_H_BOOL,    G2_FORM_FUNC },
    { G2_OP_FIND,   G2_H_ASSIGN,  G2_FORM_STMT }, { G2_OP_FIND,   G2_H_ON_MISS, G2_FORM_STMT },
    { G2_OP_FIND,   G2_H_ON_CAND, G2_FORM_STMT },
    { G2_OP_SKIP,   G2_H_RETURN,  G2_FORM_EXPR }, { G2_OP_SKIP,   G2_H_RETURN,  G2_FORM_FUNC },
    { G2_OP_SKIP,   G2_H_ASSIGN,  G2_FORM_STMT }, { G2_OP_SKIP,   G2_H_ADVANCE, G2_FORM_STMT },
    { G2_OP_VERIFY, G2_H_BOOL,    G2_FORM_EXPR }, { G2_OP_VERIFY, G2_H_BOOL,    G2_FORM_FUNC },
    { G2_OP_VERIFY, G2_H_ON_MISS, G2_FORM_STMT },
    { G2_OP_ALL,    G2_H_RETURN,  G2_FORM_EXPR }, { G2_OP_ALL,    G2_H_RETURN,  G2_FORM_FUNC },
    { G2_OP_ALL,    G2_H_BOOL,    G2_FORM_EXPR }, { G2_OP_ALL,    G2_H_BOOL,    G2_FORM_FUNC },
    { G2_OP_ALL,    G2_H_ASSIGN,  G2_FORM_STMT }, { G2_OP_ALL,    G2_H_ON_MISS, G2_FORM_STMT },
};
#define NCOMBO ((int)(sizeof COMBOS / sizeof COMBOS[0]))

/* ---- term generation ------------------------------------------------------ */

static void set_add(uint8_t *set, unsigned b) { set[b >> 3] |= (uint8_t)(1u << (b & 7)); }
static int set_has(const uint8_t *set, unsigned b) { return set[b >> 3] >> (b & 7) & 1; }
static int set_count(const uint8_t *set)
{
    int c = 0;
    for (int b = 0; b < 256; b++) c += set_has(set, (unsigned)b);
    return c;
}

#define NSETKIND 12
static void gen_set(uint8_t *set, int kind)
{
    memset(set, 0, 32);
    switch (kind) {
    case 0: break;                                        /* empty           */
    case 1: set_add(set, rn(256)); break;                 /* singleton       */
    case 2: set_add(set, 0); break;                       /* NUL             */
    case 3: set_add(set, 0x80 + rn(128)); break;          /* high singleton  */
    case 4: { unsigned c = 'a' + rn(26); set_add(set, c); set_add(set, c ^ 0x20); break; }
    case 5: { int k = 2 + (int)rn(4); while (k--) set_add(set, rn(256)); break; }
    case 6: { unsigned a = rn(256), w = 1 + rn(40); for (unsigned b = a; b < 256 && b < a + w; b++) set_add(set, b); break; }
    case 7: for (int b = 0; b < 256; b++) if (rn(2)) set_add(set, (unsigned)b); break;
    case 8: { unsigned x = rn(256); for (int b = 0; b < 256; b++) if ((unsigned)b != x) set_add(set, (unsigned)b); break; }
    case 9: memset(set, 0xFF, 32); break;                 /* full            */
    case 10: for (int b = 0x80; b < 256; b++) set_add(set, (unsigned)b); break;
    default: for (int b = '0'; b <= '9'; b++) set_add(set, (unsigned)b);
             for (int b = 'a'; b <= 'z'; b++) set_add(set, (unsigned)b);
             set_add(set, '_'); break;
    }
}

/* a RUN: free-bit mode fb: -1 mask NULL, 0..2 that many cleared bits per byte,
 * 8 an all-zero mask; unsat 1 leaves a run bit outside the mask (rare) */
static void gen_run(uint8_t *run, uint8_t *mask, uint32_t len, int fb, int unsat)
{
    unsigned alpha = rn(3);
    for (uint32_t j = 0; j < len; j++) {
        switch (alpha) {
        case 0:  run[j] = (uint8_t)('a' + rn(3)); break;   /* near-miss dense  */
        case 1:  run[j] = (uint8_t)rn(256); break;
        default: run[j] = (uint8_t)(rn(2) ? 0x00 : 0x80 + rn(4)); break;
        }
        uint8_t m = 0xFF;
        if (fb == 8) m = 0;
        else for (int k = 0; k < fb; k++) {
            unsigned bit;
            do bit = rn(8); while (!(m >> bit & 1));
            m &= (uint8_t)~(1u << bit);
        }
        mask[j] = m;
        run[j] &= m;
    }
    if (unsat && fb > 0 && fb != 8) {
        uint32_t j = rn(len);
        uint8_t fm = (uint8_t)~mask[j];
        run[j] |= (uint8_t)(fm & (uint8_t)-fm);       /* its lowest free bit */
    }
}

static int noptitems(const gsite *g)
{
    int k = 0;
    for (int p = 0; p < g->d.npred; p++) {
        if (g->preds[p].need == G2_OPT) k++;
        for (int t = 0; t < g->preds[p].nterm; t++) k += g->preds[p].t[t].need == G2_OPT;
    }
    return k;
}

/* one random term: kind, offset in [omin, omax], need */
static void gen_term(gsite *g, int p, int t, int kind, int off, uint32_t len, int fb,
                     int need, int setkind, int unsat)
{
    g2_term *T = &g->preds[p].t[t];
    memset(T, 0, sizeof *T);
    T->kind = (uint8_t)kind;
    T->off = off;
    T->need = (uint8_t)need;
    if (kind == G2_T_SET) {
        gen_set(T->set, setkind);
    } else {
        T->len = len;
        gen_run(g->rb[p][t], g->mb[p][t], len, fb < 0 ? 0 : fb, unsat);
        T->run = g->rb[p][t];
        T->mask = fb < 0 ? NULL : g->mb[p][t];
    }
}

static void alloc_preds(gsite *g, int npred)
{
    g->d.npred = (uint16_t)npred;
    g->preds = calloc((size_t)npred, sizeof *g->preds);
    g->rb = calloc((size_t)npred, sizeof *g->rb);
    g->mb = calloc((size_t)npred, sizeof *g->mb);
    g->php = calloc((size_t)npred, sizeof *g->php);
    g->ppp = calloc((size_t)npred, sizeof *g->ppp);
    g->fnr = calloc((size_t)npred, sizeof *g->fnr);
}

/* the hooks read cur_site (h_member et al.); a freed site must not stay
 * reachable through it, or a later hook call with no site of its own
 * (the refusal controls) reads freed memory */
static gsite *cur_site;
static void free_site(gsite *g) { if (cur_site == g) cur_site = NULL; free(g->preds); free(g->rb); free(g->mb); free(g->php); free(g->ppp); free(g->fnr); }

/* a deep copy (the semantic differential's variants): the terms' run and
 * mask pointers are re-pointed into the copy's own byte arrays */
static void clone_site(gsite *dst, const gsite *src)
{
    int np = src->d.npred;
    *dst = *src;
    dst->preds = malloc((size_t)np * sizeof *dst->preds);
    dst->rb = malloc((size_t)np * sizeof *dst->rb);
    dst->mb = malloc((size_t)np * sizeof *dst->mb);
    dst->php = malloc((size_t)np * sizeof *dst->php);
    dst->ppp = malloc((size_t)np * sizeof *dst->ppp);
    dst->fnr = malloc((size_t)np * sizeof *dst->fnr);
    memcpy(dst->preds, src->preds, (size_t)np * sizeof *dst->preds);
    memcpy(dst->rb, src->rb, (size_t)np * sizeof *dst->rb);
    memcpy(dst->mb, src->mb, (size_t)np * sizeof *dst->mb);
    memcpy(dst->php, src->php, (size_t)np * sizeof *dst->php);
    memcpy(dst->ppp, src->ppp, (size_t)np * sizeof *dst->ppp);
    memcpy(dst->fnr, src->fnr, (size_t)np * sizeof *dst->fnr);
    for (int p = 0; p < np; p++)
        for (int t = 0; t < dst->preds[p].nterm; t++) {
            g2_term *T = &dst->preds[p].t[t];
            if (T->kind != G2_T_RUN) continue;
            T->run = dst->rb[p][t];
            if (T->mask) T->mask = dst->mb[p][t];
        }
}

/* a random predicate of nterm terms, one of which may be pinned (focus) */
static void gen_pred(gsite *g, int p, int nterm, int allow_opt)
{
    g->preds[p].nterm = (uint8_t)nterm;
    g->preds[p].need = G2_REQ;
    /* most predicates lay their terms out without overlap (satisfiable, so
     * hits are common); 1 in 5 of the narrow ones (<= 3 terms) place them
     * at random, so overlapping terms are tested too */
    int laid = rn(5) != 0 || nterm > 3;
    int next = (int)rn(6) - 3;
    for (int t = 0; t < nterm; t++) {
        int kind = rn(2) ? G2_T_SET : G2_T_RUN;
        uint32_t len = rn(6) ? 1 + rn(6) : 1 + rn(33);
        int off = laid ? next : (int)rn(12) - 3;            /* -3..8          */
        next = off + (kind == G2_T_SET ? 1 : (int)len) + (int)rn(3);
        int fb = (int)rn(4) - 1;                            /* NULL,0,1,2     */
        int need = (allow_opt && rn(5) == 0) ? G2_OPT : G2_REQ;
        /* no empty set here (it never holds); the term cells cover it */
        gen_term(g, p, t, kind, off, len, fb, need, 1 + (int)rn(NSETKIND - 1), 0);
    }
}

/* After a focus term is pinned at index ft, lay the predicate's other terms
 * out side by side around it (none overlapping the focus or each other), so
 * the focus cannot make the predicate unsatisfiable by accident: a cell must
 * be able to HOLD. Overlapping terms are the random predicates' business. */
static void clear_focus(gsite *g, int p, int ft)
{
    g2_pred *P = &g->preds[p];
    const g2_term *F = &P->t[ft];
    int fa = F->off, fb = F->off + (F->kind == G2_T_SET ? 1 : (int)F->len);
    int cursor = (int)rn(6) - 3;
    for (int t = 0; t < P->nterm; t++) {
        if (t == ft) continue;
        g2_term *T = &P->t[t];
        int len = T->kind == G2_T_SET ? 1 : (int)T->len;
        if (cursor < fb && cursor + len > fa) cursor = fb + (int)rn(2);
        T->off = cursor;
        cursor += len + (int)rn(3);
    }
}

/* ---- descriptor emission (G2's data, read by the reference) --------------- */

static void emit_bytes(buf *o, const uint8_t *b, size_t n)
{
    for (size_t i = 0; i < n; i++) bf(o, "%s%u", i ? "," : "", b[i]);
}

static void emit_descriptor(buf *o, const gsite *g)
{
    uint32_t id = g->d.id;
    for (int p = 0; p < g->d.npred; p++)
        for (int t = 0; t < g->preds[p].nterm; t++) {
            const g2_term *T = &g->preds[p].t[t];
            if (T->kind != G2_T_RUN) continue;
            bf(o, "static const uint8_t g2r_%u_%d_%d[] = {", id, p, t);
            emit_bytes(o, T->run, T->len);
            bputs(o, "};\n");
            if (T->mask) {
                bf(o, "static const uint8_t g2m_%u_%d_%d[] = {", id, p, t);
                emit_bytes(o, T->mask, T->len);
                bputs(o, "};\n");
            }
        }
    bf(o, "static const g2_pred g2p_%u[] = {\n", id);
    for (int p = 0; p < g->d.npred; p++) {
        const g2_pred *P = &g->preds[p];
        bf(o, " { %u, %u, {", P->nterm, P->need);
        for (int t = 0; t < P->nterm; t++) {
            const g2_term *T = &P->t[t];
            bf(o, "%s{ %u, %u, %d, {", t ? ", " : "", T->kind, T->need, T->off);
            emit_bytes(o, T->set, 32);
            bf(o, "}, %u, ", T->len);
            if (T->kind == G2_T_RUN) {
                bf(o, "g2r_%u_%d_%d, ", id, p, t);
                if (T->mask) bf(o, "g2m_%u_%d_%d }", id, p, t);
                else bputs(o, "NULL }");
            } else bputs(o, "NULL, NULL }");
        }
        bputs(o, "} },\n");
    }
    bputs(o, "};\n");
}

/* ---- member / table hooks -------------------------------------------------- */

/* every SET term gets a 256-byte table named g2tab_<site>_<pred*8+term>; it
 * is pcrec's T4 spelling here (rule 6) and, under table_ref, pcrec's table
 * (rule 7). Built from the term's set bits, the truth both must agree with. */
/* cur_site: the site being rendered (hooks read it); declared above free_site */

/* Hook strings live as long as the run: the contract names no lifetime for a
 * returned string, and the kit may hold one past the next hook call
 * (question Q-G2-7), so G2 never reuses the storage. */
static char *hookstr(void)
{
    char *p = malloc(1024);
    if (!p) { perror("malloc"); exit(2); }
    return p;
}

static const g2_term *term_of(uint32_t idx, uint32_t *p_out)
{
    uint32_t p = idx / MF_MAX_TERM, t = idx % MF_MAX_TERM;
    if (!cur_site || p >= cur_site->d.npred || t >= cur_site->preds[p].nterm) return NULL;
    if (p_out) *p_out = p;
    return &cur_site->preds[p].t[t];
}

static int member_calls_bad;   /* member asked for a term that is not a SET */

static int g_mutate;           /* W2: 1-4 text mutations, 5-7 hook mutations; 9-11 MISMATCH, 12-16 STRIDE */
/* lane g2m6, W2 12-14: the term a mutation forces to hold ALWAYS (12 the last, 13 the
 * first, 14 the middle one of W >= 3), or -1 when this site is not mutated by it. A
 * mutation is only ever counted where it is NOT equivalent: the term's set is not full
 * and every term before it can hold at all (an EMPTY set earlier ends the run first),
 * and the cap does not stop the run before it starts. */
static int st_mut_term(const gsite *g)
{
    if (g->d.fam != G2_FAM_STRIDE || g_mutate < 12 || g_mutate > 14) return -1;
    int W = g->preds[0].nterm;
    int t = g_mutate == 12 ? W - 1 : g_mutate == 13 ? 0 : W / 2;
    if (g_mutate == 14 && W < 3) return -1;
    if (g_mutate == 12 && W < 2) return -1;
    if (set_count(g->preds[0].t[t].set) == 256) return -1;
    /* an EMPTY set anywhere ends every block, so no cursor ever moves and no term can be told */
    for (int j = 0; j < W; j++) if (set_count(g->preds[0].t[j].set) == 0) return -1;
    if (g->d.span_hi != G2_UNBOUNDED && g->d.span_hi <= g->d.count_start) return -1;
    return t;
}
/* W2 15: `more` admits a block one byte short (cursor + W - 1 <= n); 16: the cap one
 * iteration too many. Mutated only where a subject of the generator's lengths can tell. */
static int st_mut15(const gsite *g)
{
    if (g->d.fam != G2_FAM_STRIDE || g_mutate != 15) return 0;
    /* `n - cursor >= W - 1` with the cursor past n wraps to true forever: a mutant that never ends, not a killed one */
    if (g->st_mvar == 1) return 0;
    /* an EMPTY set: its member text is `0` and the read of the byte is dead code; no cursor ever moves */
    for (int j = 0; j < g->preds[0].nterm; j++) if (set_count(g->preds[0].t[j].set) == 0) return 0;
    /* the mutant is seen only where the run reaches a partial last block of W - 1 bytes with the cap not yet
     * reached: after j >= 0 blocks (j >= 1 for an EXCLUDED site: the driver skips a window without a whole block) */
    return !(g->d.span_hi != G2_UNBOUNDED &&
             g->d.span_hi < (uint64_t)g->d.count_start + 1 + (g->d.empty == G2_EMPTY_EXCLUDED));
}
#define ST_REMMAX 130           /* the longest window (n - lo) the strided driver builds */
static int st_mut16(const gsite *g)
{
    if (g->d.fam != G2_FAM_STRIDE || g_mutate != 16) return 0;
    if (g->d.span_hi == G2_UNBOUNDED) return 0;
    for (int j = 0; j < g->preds[0].nterm; j++) if (set_count(g->preds[0].t[j].set) == 0) return 0;
    return (g->d.span_hi + 1) * (uint64_t)g->preds[0].nterm <= ST_REMMAX;
}
/* does the current W2 mutation (12-16) change this strided site non-equivalently? */
static int st_is_mutated(const gsite *g)
{
    if (g->d.fam != G2_FAM_STRIDE) return 0;
    return g_mutate <= 14 ? st_mut_term(g) >= 0 : g_mutate == 15 ? st_mut15(g) : st_mut16(g);
}

static const char *h_member(void *u, uint32_t term, const char *byte_expr)
{
    (void)u;
    char *out = hookstr();
    const g2_term *T = term_of(term, NULL);
    if (!T || T->kind != G2_T_SET) {
        member_calls_bad++;
        snprintf(out, 1024, "G2_BAD_MEMBER_TERM_%u", term);
        return out;
    }
    if (cur_site && cur_site->d.fam == G2_FAM_STRIDE) {
        /* lane g2m6: pcrec's own member text for a strided term ignores the byte
         * expression the kit offers and reads the byte it means, s[cursor + i] (st_mem 1);
         * st_mem 2 uses the offered expression, so the kit must offer the right byte. */
        if (cur_site->st_mem == 1) {
            char *own = hookstr();
            snprintf(own, 1024, "s[%s + %u]", ST_CUR[cur_site->st_cur].lv, term % MF_MAX_TERM);
            byte_expr = own;
        }
        if (st_mut_term(cur_site) == (int)(term % MF_MAX_TERM)) {      /* W2 12-14 */
            snprintf(out, 1024, "1");
            return out;
        }
    }
    int c = set_count(T->set);
    if (c == 1) {
        int b = 0;
        while (!set_has(T->set, (unsigned)b)) b++;
        snprintf(out, 1024, "((unsigned char)(%s) == %d)", byte_expr, b);
    } else if (c == 0) {
        snprintf(out, 1024, "((void)(%s), 0)", byte_expr);
    } else {
        snprintf(out, 1024, "g2tab_%u_%u[(unsigned char)(%s)]", cur_site->d.id, term, byte_expr);
    }
    return out;
}

static const char *h_table_name(void *u, uint32_t ref)
{
    (void)u;
    char *out = hookstr();
    /* ref = 1 + pred*8 + term, minted per site below */
    snprintf(out, 1024, "g2tab_%u_%u", cur_site ? cur_site->d.id : 0, ref - 1);
    return out;
}

static const char *h_fn_name(void *u, uint32_t ref)
{
    (void)u;
    char *out = hookstr();
    snprintf(out, 1024, "g2f_%u_%u", cur_site ? cur_site->d.id : 0, ref);
    return out;
}

static void h_note(void *u, mf_sink *c, uint32_t part)
{
    (void)u;
    char t[64];
    /* memfn.h: `note` writes pcrec's FACT COMMENT, so it must be a comment
       (at file scope since M1b, when run-bearing FUNC sites render). §14.2:
       notes are NONESSENTIAL "and the sink gates them": like pcrec's own
       note, it writes only through an OPEN comment gate (lane g2u; G2's
       hook wrote unconditionally, so a closed gate still carried it) */
    if (!c->cmt_open || !c->cmt_open(c->u, MF_CMT_NONESSENTIAL)) return;
    snprintf(t, sizeof t, "g2 note for part %u", part);
    c->puts(c->u, t);
    if (c->cmt_close) c->cmt_close(c->u);
    c->puts(c->u, "\n");
}
static const char *h_note_tag(void *u, uint32_t part) { (void)u; (void)part; return "[G2]"; }

/* on_cand: duplicable, no label/return/goto; ends in one token (rule 4) */
static void h_on_cand(void *u, mf_sink *c, const char *cand)
{
    (void)u;
    char t[512];
    const gsite *g = cur_site;
    switch (g->d.tok) {
    case 0:
        snprintf(t, sizeof t, "g2_touch(s, (%s), %u, o); if (g2_acc(o, (%s))) " MF_TOK_ACCEPT,
                 cand, g->d.reach, cand);
        break;
    case 1:
        snprintf(t, sizeof t, "g2_touch(s, (%s), %u, o); " MF_TOK_ACCEPT, cand, g->d.reach);
        break;
    default:
        snprintf(t, sizeof t, "g2_touch(s, (%s), %u, o); " MF_TOK_REJECT, cand, g->d.reach);
        break;
    }
    c->puts(c->u, t);
}

/* ---- G2 enums -> the kit's enums (the ONE mapping point) ------------------ */

static mf_form to_mf_form(int f) { return f == G2_FORM_EXPR ? MF_FORM_EXPR : f == G2_FORM_STMT ? MF_FORM_STMT : MF_FORM_FUNC; }
static mf_op to_mf_op(int o)
{
    return o == G2_OP_FIND ? MF_OP_FIND : o == G2_OP_SKIP ? MF_OP_SKIP
         : o == G2_OP_VERIFY ? MF_OP_VERIFY : o == G2_OP_MISM ? MF_OP_MISMATCH : MF_OP_ALL_PRESENT;
}
static mf_handoff to_mf_h(int h)
{
    switch (h) {
    case G2_H_RETURN:  return MF_H_RETURN;
    case G2_H_ASSIGN:  return MF_H_ASSIGN;
    case G2_H_ON_MISS: return MF_H_ON_MISS;
    case G2_H_ADVANCE: return MF_H_ADVANCE;
    case G2_H_ON_CAND: return MF_H_ON_CAND;
    case G2_H_ON_DIFF: return MF_H_ON_DIFF;
    default:           return MF_H_BOOL;
    }
}
static mf_empty to_mf_empty(int e)
{
    return e == G2_EMPTY_MISS ? MF_EMPTY_MISS : e == G2_EMPTY_NOP ? MF_EMPTY_NOP
         : e == G2_EMPTY_AT_N ? MF_EMPTY_AT_N : MF_EMPTY_EXCLUDED;
}
static mf_need to_mf_need(int n) { return n == G2_REQ ? MF_REQUIRED : MF_OPTIONAL; }

static uint32_t tk_bits(const gsite *g)
{
    uint32_t b = 0;
    for (int p = 0; p < g->d.npred; p++)
        for (int t = 0; t < g->preds[p].nterm; t++)
            b |= g->preds[p].t[t].kind == G2_T_SET ? MF_TK_SET
               : g->preds[p].t[t].kind == G2_T_REF ? MF_TK_REF : MF_TK_RUN;
    return b;
}

static void to_mf_pred(const gsite *g, int p, mf_pred *mp)
{
    const g2_pred *P = &g->preds[p];
    memset(mp, 0, sizeof *mp);
    mp->nterm = P->nterm;
    mp->need = to_mf_need(P->need);
    mp->plan_hint = MF_NO_PRED;
    if (g->plan_explicit) {
        mp->plan_hint = g->php[p];
        mp->plan_pos = g->ppp[p];
    } else if (g->plan && P->nterm) {
        int t = (int)((g->ppm_seed + (uint32_t)p) % P->nterm);
        mp->plan_hint = (uint8_t)t;
        if (P->t[t].kind == G2_T_RUN) mp->plan_pos = (uint16_t)((g->ppm_seed >> 4) % P->t[t].len);
    }
    mp->fn_ref = g->plan_explicit ? g->fnr[p] : g->fn_ref_on ? (uint32_t)(p + 1) : 0;
    for (int t = 0; t < P->nterm; t++) {
        const g2_term *T = &P->t[t];
        mf_term *m = &mp->term[t];
        m->kind = T->kind == G2_T_SET ? MF_T_SET : T->kind == G2_T_REF ? MF_T_REF : MF_T_RUN;
        m->offset = T->off;
        m->need = to_mf_need(T->need);
        memcpy(m->set, T->set, 32);
        m->table_ref = (T->kind == G2_T_SET && g->table_ref_on && set_count(T->set) > 1)
                     ? (uint32_t)(1 + p * MF_MAX_TERM + t) : 0;
        m->run = T->run;
        m->mask = T->mask;
        m->run_len = T->len;
        /* lane g2m6, W2 12-14: the forced-true term holds for the kit's own test too */
        if (st_mut_term(g) == t) { memset(m->set, 0xFF, 32); m->table_ref = 0; }
        uint32_t a = (g->ppm_seed * 2654435761u + (uint32_t)t) % (MF_PPM_FULL + 1);
        uint32_t b = (g->ppm_seed * 40503u + (uint32_t)t * 7u) % (MF_PPM_FULL + 1);
        m->ppm_lo = a < b ? a : b;
        m->ppm_hi = a < b ? b : a;
    }
}

/* ---- the text pieces G2 hands over as hooks -------------------------------- */


static const char *miss_text(int mode)
{
    switch (mode) {
    case 0:  return "n";
    case 1:  return "((size_t)-1)";
    case 2:  return "n + 5";              /* unparenthesized on purpose      */
    case 3:  return "n - 1";
    case 4:  return MF_MISS_N;            /* the token: never text (memfn.h) */
    default: return NULL;                 /* 5 NULL (unstated); 6 is the `n`
                                             hook's text, set in fill_hooks */
    }
}

/* lane g2m6: the hooks of a STRIDED ADVANCE site (memfn.h, the ADVANCE hooks). W is
 * the predicate's width; the cursor is spelled four ways; `more`, `step` and `peek`
 * each in four texts, two of them outside the lexical classes CONJ / EXPR_STMT /
 * POSTFIX (so only a row that parenthesizes and braces serves them). `more` is
 * pcrec's `cursor + W <= bound`: the W bytes [cursor, cursor + W) are readable. */
static void fill_stride_hooks(gsite *g, mf_hooks *h)
{
    int W = g->preds[0].nterm, v = g->st_cur;
    const char *lv = ST_CUR[v].lv;
    char *more = hookstr(), *step = hookstr(), *peek = hookstr();
    int mw = g_mutate == 15 && st_mut15(g) ? W - 1 : W;          /* W2 15: a block one byte short is "readable" */
    switch (g->st_mvar) {
    case 0:  snprintf(more, 1024, "%s + %d <= n", lv, mw); break;
    case 1:  snprintf(more, 1024, "n - %s >= %d", lv, mw); break;
    case 2:  snprintf(more, 1024, "(%s + %d <= n)", lv, mw); break;
    case 3:  snprintf(more, 1024, "G2_EV(%s + %d <= n)", lv, mw); break;
    default: snprintf(more, 1024, "%s + %d <= n || 0", lv, mw); break;       /* a top-level `||`: pasted raw into `a && more && b` it changes the meaning */
    }
    switch (g->st_stvar) {
    case 0:  snprintf(step, 1024, "%s += %d;", lv, W); break;
    case 1:  snprintf(step, 1024, "%s += %d", lv, W); break;
    case 2:  snprintf(step, 1024, "%s = %s + %d;", lv, lv, W); break;
    case 3:  snprintf(step, 1024, "{ %s += %d; }", lv, W); break;
    default: snprintf(step, 1024, "%s += %d, (void)0;", lv, W); break;       /* a top-level comma */
    }
    switch (g->st_pkvar) {
    case 0:  snprintf(peek, 1024, "s[%s]", lv); break;
    case 1:  snprintf(peek, 1024, "(s[%s])", lv); break;
    case 2:  snprintf(peek, 1024, "*(s + %s)", lv); break;
    case 3:  snprintf(peek, 1024, "G2_EV(s[%s])", lv); break;
    default: snprintf(peek, 1024, "s[%s] | 0", lv); break;                     /* not a postfix expression: an operand of `&` or `==` needs it parenthesized */
    }
    h->more = more;
    h->step = step;
    h->peek = peek;
    h->cursor = (W == 1 && g->st_cnull) ? NULL : ST_CUR[v].hook;
    if (W == 1 && g->st_snull) h->s = NULL;
    h->member = g->st_mem ? h_member : NULL;
    h->indent = ST_IND[g->st_ind % ST_IND_N];
}

static void fill_hooks(gsite *g, mf_hooks *h, char *onmiss, size_t onmiss_n)
{
    memset(h, 0, sizeof *h);
    static const char *S[3] = { "s", "G2_EV(s)", "0 ? s : s" };
    static const char *N[3] = { "n", "G2_EV(n)", "0 ? n : n" };
    static const char *L[3] = { "lo", "G2_EV(lo)", "0 ? lo : lo" };
    static const char *F[3] = { "fl", "G2_EV(fl)", "0 ? fl : fl" };
    int st = g->d.hook_style;
    h->s = S[st];
    h->n = N[st];
    h->lo = L[st];
    h->floor = g->floor_null ? (g->floor_zero ? "0" : NULL) : F[st];
    if (g->d.floor_lo) h->floor = L[st];     /* lane g2m4: the SAME text as lo */
    h->result = "res";
    h->result_decl = g->result_decl ? "size_t " : NULL;
    h->miss = miss_text(g->d.miss_mode);
    switch (g->on_miss_mode) {
    case 0:  snprintf(onmiss, onmiss_n, "missed = 1;"); break;
    case 1:
    case 5:  snprintf(onmiss, onmiss_n, "goto g2m_%u;", g->d.id); break;   /* 5: the label reports no result */
    case 4:  snprintf(onmiss, onmiss_n, "break;"); break;   /* lane g2m4: LOOP_EXIT (Q-R7-3), exactly `break;`: the
                                                              wrapper runs the site inside a loop the DRIVER owns */
    case 3:  /* leaves, and reads no result (lane g2pf: PF cell 1's `return 0;` too): §15.5's composite writes its
                result only on the returned predicate's line, so another
                predicate's miss reaches on_miss with `result` unwritten
                (and, under result_decl, undeclared) */
        snprintf(onmiss, onmiss_n, "{ o->missed = 1; return 0; }");
        break;
    default:
        if (g->d.handoff == G2_H_ON_MISS)
            snprintf(onmiss, onmiss_n, "{ o->missed = 1; return 0; }");
        else if (g->d.inplace)      /* the result IS lo: report lo (lane g2pf) */
            snprintf(onmiss, onmiss_n, "{ o->res = lo; o->missed = 1; return 0; }");
        else
            snprintf(onmiss, onmiss_n, "{ o->res = res; o->missed = 1; return 0; }");
        break;
    }
    h->on_miss = g->d.noonmiss ? NULL : onmiss;
    if (g->d.inplace) h->result = "lo";      /* the SAME text as the lo hook (style 0) */
    /* W2 hook mutations: the rendered code then searches the wrong range
     * (lo + 1), reads past the read limit (n + 1), or below the floor
     * (fl - 1), while the reference keeps the true values */
    if (g_mutate == 5) h->lo = "lo + 1";
    if (g_mutate == 6) h->n = "n + 1";
    if (g_mutate == 7 && !g->floor_null) h->floor = "(fl ? fl - 1 : 0)";
    /* miss_mode 6 is EXACTLY the `n` hook's text (§15.1's `miss` = `n`) */
    if (g->d.miss_mode == 6) h->miss = h->n;
    h->cursor = g->cursor_null ? NULL : "cur";
    if (g->d.reverse) {
        h->step = "cur--;";
        h->more = "cur > fl";
        h->peek = "s[cur - 1]";
    } else {
        h->step = "cur++;";
        h->more = g->d.end_back ? "cur + 1 < n" : "cur < n";
        h->peek = "s[cur]";
    }
    h->count = g->d.has_count ? "g2_cnt" : NULL;
    h->count_start = (long)g->d.count_start;
    h->on_cand = g->d.handoff == G2_H_ON_CAND ? h_on_cand : NULL;
    h->on_cand_reach = g->d.reach;
    h->member = h_member;
    h->table_name = h_table_name;
    h->fn_name = h_fn_name;
    h->note = g->note_null ? NULL : h_note;
    h->note_tag = g->note_null ? NULL : h_note_tag;
    h->indent = "    ";
    h->comment_tier = g->cmt ? 2 : 0;
    h->u = g;
    if (g->d.op == G2_OP_MISM) {
        /* lane g2m7: the run-time operand is two globals the driver sets before each call
         * (side-effect-free expressions, rule 1); `result` is an lvalue the wrapper owns,
         * and on_miss READS it (ON_DIFF writes k first) into o->cnt, which the driver compares */
        static const char *R[3] = { "g2_mm_ref", "G2_EV(g2_mm_ref)", "0 ? g2_mm_ref : g2_mm_ref" };
        static const char *RL[3] = { "g2_mm_reflen", "G2_EV(g2_mm_reflen)", "0 ? g2_mm_reflen : g2_mm_reflen" };
        h->ref = R[st];
        h->reflen = RL[st];
        h->fold = g->mm_text;
        h->result = g->d.mm_res == 1 ? "o->res" : "res";
        h->result_decl = NULL;
        h->miss = NULL;
        h->floor = NULL;
        if (g->d.mm_goto) snprintf(onmiss, onmiss_n, "goto g2m_%u;", g->d.id);
        else snprintf(onmiss, onmiss_n, "{ o->cnt = (unsigned long)(%s); o->missed = 1; return 0; }", h->result);
        h->on_miss = onmiss;
        if (g_mutate == 9) h->reflen = "g2_mm_reflen + 1";          /* W2 9: one byte of ref too many */
        if (g_mutate == 10) h->ref = "(const unsigned char *)s";    /* W2 10: the wrong operand */
        if (g_mutate == 11 && g->mm_text) h->fold = g->d.mm_shape ? ";" : "(@)";   /* W2 11: the fold is gone */
    }
    if (g->d.fam == G2_FAM_STRIDE) fill_stride_hooks(g, h);
}

static void fill_site(gsite *g, mf_site *s, mf_pred *pa)
{
    memset(s, 0, sizeof *s);
    s->abi = MF_SITE_ABI;
    s->form = to_mf_form(g->d.form);
    s->op = to_mf_op(g->d.op);
    s->handoff = to_mf_h(g->d.handoff);
    s->reverse = g->d.reverse;
    s->empty = to_mf_empty(g->d.empty);
    s->end_back = g->d.end_back;
    if (g->d.op == G2_OP_ALL) {
        for (int p = 0; p < g->d.npred; p++) to_mf_pred(g, p, &pa[p]);
        s->npred = g->d.npred;
        s->preds = pa;
        s->pred.plan_hint = MF_NO_PRED;
        /* memfn.h: a FUNC site's own name is ALWAYS site.pred.fn_ref (K-1);
         * on ALL_PRESENT nothing else of `pred` is read */
        if (g->d.form == G2_FORM_FUNC) {
            int any = 0;
            for (int p = 0; p < g->d.npred; p++) any |= pa[p].fn_ref != 0;
            s->pred.fn_ref = g->site_fnr ? g->site_fnr : any ? 40 + g->d.id % 9 : 0;
        }
    } else {
        to_mf_pred(g, 0, &s->pred);
    }
    s->ret_pred = g->d.ret_pred;
    s->guard_by_caller = g->d.gbc;
    s->use = g->d.use == G2_USE_DISCARD ? MF_USE_DISCARD : MF_USE_POSITION;
    s->span_lo = g->d.span_lo;
    s->span_hi = g->d.span_hi == G2_UNBOUNDED ? MF_SPAN_UNBOUNDED : g->d.span_hi;
    uint32_t a = g->ppm_seed % (MF_PPM_FULL + 1), b = (g->ppm_seed >> 7) % (MF_PPM_FULL + 1);
    s->cand_ppm_lo = a < b ? a : b;
    s->cand_ppm_hi = a < b ? b : a;
    s->policy = (g->inloop ? MF_P_INLOOP : 0)
              | (g->sizelean ? MF_P_SIZE_LEANING : 0);
    s->denies = g->deny_overlap ? MF_D_RUN_OVERLAP : 0;
    s->on_miss_leaves = g->d.leaves;
    s->opts = (g->ppm_seed & 1) ? "" : NULL;
    s->fold_kind = g->d.mm_fold == G2_FOLD_ASCII ? MF_FOLD_ASCII : g->d.mm_fold == G2_FOLD_UCP ? MF_FOLD_UCP : MF_FOLD_NONE;
    s->count_by_caller = g->st_cbc;
    if (st_mut16(g)) s->span_hi = g->d.span_hi + 1;          /* W2 16: the cap one iteration too many */
    /* R-71 (lane r71), R-72 (lane r72): THE ROTATED WALK'S THREE TEXTS. A PF cell-3 site (pf_walk's table
       walk, end_back 0, FIND / STMT / ASSIGN) states the hit stream on every odd id; of those, by id, one in
       three FORCES `walk-rotated` (the rotated line alone), one DENIES it (the plain line alone, the text
       before R-70) and one leaves it unset (R-72's default: both loops in the file-scope macro's two #if arms), so the
       answer run covers every text (under this run's compiler, the #if arm it reads). No draw: every family's
       sites are the sites they were. render_site counts all three (WALKROT, run_g2.sh holds them). */
    if (g->d.pfcell == 3 && !g->d.end_back && g->d.op == G2_OP_FIND && g->d.form == G2_FORM_STMT &&
        g->d.handoff == G2_H_ASSIGN && g->d.id % 2) {
        s->hit_stream = 1;
        if (g->d.id / 2 % 3 == 1) s->opts = "walk-rotated";
        else if (g->d.id / 2 % 3 == 2) s->opts = "no-walk-rotated";
    }
}

/* ---- W2: textual mutation of the rendered text ---------------------------- */
static int mutate(buf *b)
{
    static const char *from[] = { "", " < ", " >= ", "+ 1", "== " };
    static const char *to[]   = { "", " <= ", " > ", "+ 2", "!= " };
    if (!g_mutate || g_mutate > 4 || !b->p) return 0;
    char *at = strstr(b->p, from[g_mutate]);
    if (!at) return 0;
    buf nb = { 0 };
    bput(&nb, b->p, (size_t)(at - b->p));
    bputs(&nb, to[g_mutate]);
    bputs(&nb, at + strlen(from[g_mutate]));
    free(b->p);
    *b = nb;
    return 1;
}

/* ---- results ---------------------------------------------------------------- */

static FILE *g_res;
static long n_ofs_scoped, n_ofs_rendered;   /* the two-sided pin's census (R-38 Part D) */
static long n_rot_forced, n_rot_unset, n_rot_denied, n_rot_bad;   /* R-71, R-72: the rotated walk's texts (WALKROT) */
static int g_batch_tag;     /* lane g2pf: the PF cell the batch being filled holds (0 = none) */
static long n_render_ok, n_render_fail, n_refusal_pass, n_refusal_fail,
            n_vocab_pass, n_vocab_fail, n_api_pass, n_api_fail;
static long st_nonid_rendered, st_nonid_refused;   /* lane g2m6: strided sites with non-identifier s / cursor text */

/* G2_STRICT_HOOKS=1: every PENDING-ENFORCE case is a hard check (the
 * enforcement step's acceptance test). Otherwise its outcome is counted in
 * the bucket and is never a failure. */
static int g_strict;
static long n_strict_pass, n_strict_fail;
/* the bucket, by class: refused naming the field / refused not naming it /
 * rendered (then compiled and run in pending-only batches) */
static long pend_refused_named[G2_NPEND], pend_refused_unnamed[G2_NPEND], pend_rendered[G2_NPEND];

/* lane g2x, the K35 witness: per shape family, the sites the kit RENDERED
 * and the conforming sites it REFUSED (a failure). Plus the form ids the kit
 * reported (opaque, mf_result.form_id: counted, never parsed or judged). */
static long fam_rendered[G2_NFAM], fam_refused[G2_NFAM];
#define NFORMS 32
static char form_ids[NFORMS][48];
static long fam_form[G2_NFAM][NFORMS], pend_form[NFORMS], loopx_form[NFORMS];
static int form_index(const char *id)
{
    int k;
    for (k = 0; k < NFORMS && form_ids[k][0]; k++)
        if (!strncmp(form_ids[k], id[0] ? id : "(empty)", sizeof form_ids[k])) return k;
    if (k == NFORMS) return NFORMS - 1;                    /* overflow bucket */
    snprintf(form_ids[k], sizeof form_ids[k], "%.47s", id[0] ? id : "(empty)");
    return k;
}

/* does a refusal's text NAME field f: the kit spells a field `f` (backquoted);
 * a bare word with non-identifier characters on both sides also counts */
static int idch(int c) { return (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || (c >= '0' && c <= '9') || c == '_'; }
static int names_field(const char *msg, const char *f)
{
    if (!msg || !f) return 0;
    char q[64];
    snprintf(q, sizeof q, "`%s`", f);
    if (strstr(msg, q)) return 1;
    size_t k = strlen(f);
    for (const char *p = msg; (p = strstr(p, f)) != NULL; p++)
        if ((p == msg || !idch((unsigned char)p[-1])) && !idch((unsigned char)p[k])) return 1;
    return 0;
}
/* ---- lane g2pf: which edges a PF variant states (integration.md 15.7 [R4g]) ----
 *
 * The base cells 2-4 state: no floor, no note, no result_decl, no on_miss, a
 * miss that is the range's END (n's text, MF_MISS_N, or the text `n - 1` for
 * end_back 1), and (cells 3/4) a result that IS lo. A variant that states
 * anything else is an EDGE: the kit renders it (and it answers as the
 * reference) or refuses it naming the field (row contracts R1/R2). The mask
 * has bit G2_PFE_x per edge the site states; computed from G2's own fields. */
static unsigned pf_edge_mask(const gsite *g)
{
    const g2_site *d = &g->d;
    unsigned m = 0;
    int ok;
    if (!d->pfcell || d->tabbad) return 0;
    /* a result_decl is an edge of EVERY cell: the shape's result is pcrec's own
     * declared variable (cell 1 included: the row mf_define selects need not
     * serve a declaration, and mf_use then refuses naming it) */
    if (g->result_decl) m |= 1u << G2_PFE_DECL;
    if (d->pfcell == 1 && d->miss_mode == 5) m |= 1u << G2_PFE_MISS;
    if (d->pfcell < 2) return m;
    switch (d->miss_mode) {
    case 5:  ok = 1; break;                                   /* unstated: its own class */
    case 6:  ok = !d->end_back; break;                        /* the n hook's text       */
    case 4:  ok = !d->end_back; break;                        /* MF_MISS_N = n           */
    case 0:  ok = !d->end_back && d->hook_style == 0; break;  /* "n"                     */
    case 3:  ok = d->end_back && d->hook_style == 0; break;   /* "n - 1"                 */
    default: ok = 0; break;
    }
    if (!ok) m |= 1u << G2_PFE_MISS;
    if (d->pfcell >= 3 && !d->inplace) m |= 1u << G2_PFE_RESULT;
    if (!g->floor_null || g->floor_zero) m |= 1u << G2_PFE_FLOOR;
    if (!g->note_null) m |= 1u << G2_PFE_NOTE;
    if (!d->noonmiss) m |= 1u << G2_PFE_ONMISS;
    return m;
}
static int pf_edge_first(const gsite *g)
{
    if (g->d.tabbad) return G2_PFE_TABBAD;
    unsigned m = pf_edge_mask(g);
    for (int e = 1; e < G2_NPFE; e++) if (m >> e & 1) return e;
    return 0;
}
/* does a refusal's text name a field of an edge the site states (or, with
 * non-identifier hook text, one of the hooks F1 names) */
static int pf_edge_named(const gsite *g, const char *msg)
{
    unsigned m = pf_edge_mask(g);
    if ((m >> G2_PFE_MISS & 1) && names_field(msg, "miss")) return 1;
    if ((m >> G2_PFE_RESULT & 1) && names_field(msg, "result")) return 1;
    if ((m >> G2_PFE_FLOOR & 1) && names_field(msg, "floor")) return 1;
    if ((m >> G2_PFE_NOTE & 1) && (names_field(msg, "note") || names_field(msg, "note_tag"))) return 1;
    if ((m >> G2_PFE_DECL & 1) && names_field(msg, "result_decl")) return 1;
    if ((m >> G2_PFE_ONMISS & 1) && names_field(msg, "on_miss")) return 1;
    if (g->d.hook_style && (names_field(msg, "s") || names_field(msg, "n") || names_field(msg, "lo") ||
                            names_field(msg, "floor"))) return 1;
    return 0;
}
/* per edge: cases, rendered, refused naming, refused not naming; and the
 * table-disagrees edge (rendered / refused: no field is asserted) */
static long pfe_rendered[G2_NPFE], pfe_named[G2_NPFE], pfe_unnamed[G2_NPFE];

/* the field(s) a PENDING class's refusal must name */
static int pend_named(int pend, const char *msg)
{
    if (pend == G2_PEND_HOOK)
        return names_field(msg, "s") || names_field(msg, "n") || names_field(msg, "lo") || names_field(msg, "floor");
    if (pend == G2_PEND_MISS) return names_field(msg, "miss");
    if (pend == G2_PEND_LOOPX) return names_field(msg, "on_miss");     /* Q-R7-3: refused naming `on_miss` */
    if (pend == G2_PEND_EDGE) return cur_site && pf_edge_named(cur_site, msg);
    if (pend == G2_PEND_FNREF) {
        /* mf_define names define-time fields; on a RETURN/ASSIGN site whose
         * `miss` is ALSO unstated, `miss` may be a use-time field: either
         * name serves (memfn.h, the row contracts) */
        if (names_field(msg, "fn_ref")) return 1;
        return cur_site && cur_site->d.miss_mode == 5 &&
               (cur_site->d.handoff == G2_H_RETURN || cur_site->d.handoff == G2_H_ASSIGN) &&
               names_field(msg, "miss");
    }
    return 0;
}

/* render a site in a SCRATCH art (mf_art's error is sticky); the text is
 * "BODY:" body "FILE:" file-scope text. 0, or nonzero with the error in err */
static int render_text(const mf_site *s, const mf_hooks *h, int cmt, buf *out, char *err, size_t errn)
{
    mf_art *a = g2_art_begin(&g_arena, "g2x", s->denies, NULL, NULL);
    buf b = { 0 }, f = { 0 };
    sinku ub = { &b, cmt, 0, 0 }, uf = { &f, cmt, 0, 0 };
    mf_sink sb = mk_sink(&ub), sf = mk_sink(&uf);
    mf_result r;
    memset(&r, 0, sizeof r);
    int rc = a ? mf_emit(a, G2W(s), h, &sb, &sf, &r) : 1;
    if (rc) snprintf(err, errn, "%s", a && mf_art_error(a) ? mf_art_error(a) : "(no text)");
    else {
        bclear(out);
        bputs(out, "BODY:");
        if (b.p) bputs(out, b.p);
        bputs(out, "FILE:");
        if (f.p) bputs(out, f.p);
    }
    free(b.p); free(f.p);
    return rc;
}

/* G2pf2: the define + use entry path, in a SCRATCH art (the art's error is
 * sticky). Returns 0, or the stage that refused: 1 mf_define, 2 mf_use,
 * 3 mf_call; the error text in err. The two entry paths differ BY CONTRACT
 * (memfn.h ROW CONTRACTS): mf_emit holds the use hooks at selection time;
 * mf_define selects with the define hooks and mf_use REFUSES a use the chosen
 * form does not serve, naming the field, with no re-selection. */
static int render_via(const mf_site *s, const mf_hooks *h, int via, int cmt, char *err, size_t errn)
{
    mf_art *a = g2_art_begin(&g_arena, "g2v", s->denies, NULL, NULL);
    buf b = { 0 }, f = { 0 }, b2 = { 0 };
    sinku ub = { &b, cmt, 0, 0 }, uf = { &f, cmt, 0, 0 }, ub2 = { &b2, cmt, 0, 0 };
    mf_sink sb = mk_sink(&ub), sf = mk_sink(&uf), sb2 = mk_sink(&ub2);
    mf_result r;
    uint32_t handle = 0;
    int stage = 0;
    memset(&r, 0, sizeof r);
    if (!a) { stage = 1; snprintf(err, errn, "(no art)"); }
    else if (mf_define(a, G2W(s), h, &sf, &handle)) stage = 1;
    else if (mf_use(a, handle, h, &sb, &r)) stage = 2;
    else if (via == 2 && mf_call(a, handle, h, &sb2)) stage = 3;
    if (stage && a) snprintf(err, errn, "%s", mf_art_error(a) ? mf_art_error(a) : "(no text)");
    free(b.p); free(f.p); free(b2.p);
    return stage;
}
/* the USE-TIME refusal population (G2pf2): the define+use path refused at
 * mf_use / mf_call a site the one-call path rendered, naming a field. Lawful;
 * the site is then judged on the one-call path (answer-equal). */
static long n_userefuse, n_userefuse_unnamed, n_userefuse_by[6];
static const char *const UR_FIELDS[6] = { "on_miss", "result_decl", "miss", "floor", "note", "other" };
static int userefuse_field(const char *msg)
{
    static const char *const known[] = { "on_miss", "result_decl", "miss", "floor", "note", "note_tag", "result",
                                         "cursor", "count", "on_cand", "peek", "more", "step", "table_ref", "member" };
    for (size_t k = 0; k < sizeof known / sizeof known[0]; k++)
        if (names_field(msg, known[k])) {
            for (int j = 0; j < 5; j++) if (!strcmp(UR_FIELDS[j], known[k])) return j;
            return 5;
        }
    return -1;
}

/* ---- the POISON differential (g2u item 6) ------------------------------------
 *
 * For each generated site, every field the CONTRACT says that site's form,
 * op or handoff does not use is set to junk. The rendering must be byte-
 * identical to the clean rendering, or the kit must refuse. The "does not
 * use" sets are read from memfn.h and integration.md only (G2U_REPORT.md's
 * table cites the clause per field); a difference is bisected to the field. */
enum {
    PZ_RESULT, PZ_RESULT_DECL, PZ_MISS, PZ_ON_MISS, PZ_CURSOR, PZ_STEP, PZ_MORE, PZ_PEEK,
    PZ_COUNT, PZ_COUNT_START, PZ_ON_CAND, PZ_ON_CAND_REACH, PZ_FN_NAME, PZ_TABLE_NAME,
    PZ_MEMBER, PZ_NOTE, PZ_NOTE_TAG, PZ_INDENT, PZ_RET_PRED, PZ_PREDS, PZ_PRED,
    PZ_RUN_ON_SET, PZ_SET_ON_RUN, PZ_TABREF_ON_RUN, PZ_PLAN_POS, PZ_CURSOR_NULL, NPZ
};
static const char *const PZ_NAMES[NPZ] = {
    "result", "result_decl", "miss", "on_miss", "cursor", "step", "more", "peek",
    "count", "count_start", "on_cand", "on_cand_reach", "fn_name", "table_name",
    "member", "note", "note_tag", "indent", "ret_pred", "npred+preds", "pred",
    "run/mask/run_len-on-SET", "set-on-RUN", "table_ref-on-RUN", "plan_pos", "cursor=NULL",
};
static long pz_sites[NPZ], pz_fail[NPZ], pz_total, pz_identical, pz_refused, pz_differ, pz_unstable;

static const uint8_t pz_bytes[64] = {
    0xA5, 0x5A, 0xC3, 0x3C, 0x96, 0x69, 0xF0, 0x0F, 0xA5, 0x5A, 0xC3, 0x3C, 0x96, 0x69, 0xF0, 0x0F,
    0xA5, 0x5A, 0xC3, 0x3C, 0x96, 0x69, 0xF0, 0x0F, 0xA5, 0x5A, 0xC3, 0x3C, 0x96, 0x69, 0xF0, 0x0F,
};
static mf_pred pz_junk_pred[2];
static void pz_init(void)
{
    for (int i = 0; i < 2; i++) {
        mf_pred *p = &pz_junk_pred[i];
        memset(p, 0, sizeof *p);
        p->nterm = 2;
        p->term[0].kind = MF_T_SET;
        p->term[0].offset = 3;
        memset(p->term[0].set, 0xA5, 32);
        p->term[0].ppm_hi = MF_PPM_FULL;
        p->term[1].kind = MF_T_RUN;
        p->term[1].offset = 9;
        p->term[1].run = pz_bytes;
        p->term[1].run_len = 5;
        p->term[1].ppm_hi = MF_PPM_FULL;
        p->plan_hint = 1;
        p->plan_pos = 2;
        p->fn_ref = 77;
    }
}
static const char *pz_member(void *u, uint32_t t, const char *b) { (void)u; (void)t; (void)b; return "G2_POISON_member"; }
static const char *pz_table_name(void *u, uint32_t r) { (void)u; (void)r; return "G2_POISON_table_name"; }
static const char *pz_fn_name(void *u, uint32_t r) { (void)u; (void)r; return "G2_POISON_fn_name"; }
static const char *pz_note_tag(void *u, uint32_t p) { (void)u; (void)p; return "G2_POISON_note_tag"; }
static void pz_note(void *u, mf_sink *c, uint32_t p)
{
    (void)u; (void)p;
    if (!c->cmt_open || !c->cmt_open(c->u, MF_CMT_NONESSENTIAL)) return;   /* as pcrec's: gated */
    c->puts(c->u, "G2_POISON_note");
    if (c->cmt_close) c->cmt_close(c->u);
}
static void pz_on_cand(void *u, mf_sink *c, const char *cand)
{
    (void)u; (void)cand;
    c->puts(c->u, "G2_POISON_on_cand(); " MF_TOK_ACCEPT);
}

static int pred_has_kind(const mf_pred *p, mf_term_kind k)
{
    for (int t = 0; t < p->nterm && t < MF_MAX_TERM; t++) if (p->term[t].kind == k) return 1;
    return 0;
}

/* the fields the contract says this site does not use (one bit per PZ_*) */
static uint32_t pz_applicable(const gsite *g, const mf_site *s)
{
    const g2_site *d = &g->d;
    uint32_t m = 0;
    int np = d->op == G2_OP_ALL ? s->npred : 1;
    const mf_pred *P = d->op == G2_OP_ALL ? s->preds : &s->pred;
    int any_set = 0, any_run = 0, any_fn = 0, any_tab = 0, any_pp = 0;
    for (int p = 0; p < np; p++) {
        any_set |= pred_has_kind(&P[p], MF_T_SET);
        any_run |= pred_has_kind(&P[p], MF_T_RUN);
        any_fn |= P[p].fn_ref != 0;
        for (int t = 0; t < P[p].nterm; t++) any_tab |= P[p].term[t].table_ref != 0;
        if (P[p].plan_hint == MF_NO_PRED ||
            (P[p].plan_hint < P[p].nterm && P[p].term[P[p].plan_hint].kind == MF_T_SET)) any_pp = 1;
    }
    int h = d->handoff, f = d->form;
    if (f != G2_FORM_STMT || h == G2_H_ON_MISS || h == G2_H_ADVANCE || h == G2_H_BOOL) m |= 1u << PZ_RESULT;
    if (h != G2_H_ASSIGN && h != G2_H_ON_CAND) m |= 1u << PZ_RESULT_DECL;
    if (h == G2_H_BOOL || h == G2_H_ON_MISS || h == G2_H_ADVANCE) m |= 1u << PZ_MISS;
    if (f != G2_FORM_STMT || h == G2_H_ADVANCE) m |= 1u << PZ_ON_MISS;
    if (h != G2_H_ADVANCE)
        m |= 1u << PZ_STEP | 1u << PZ_MORE | 1u << PZ_PEEK | 1u << PZ_COUNT | 1u << PZ_COUNT_START;
    /* lane g2m6: at W > 1 a strided ADVANCE's kit-owned reads are s[cursor + i] (Q-R10-4),
     * so `cursor` is USED there; at W = 1 it is still never used (Q-G2-14). A cap with no
     * counter named gives the kit a counter of its own, which starts at count_start */
    int strided = d->fam == G2_FAM_STRIDE && g->preds[0].nterm > 1;
    if (!strided) m |= 1u << PZ_CURSOR;         /* Q-G2-14: never used, ADVANCE included */
    if (h == G2_H_ADVANCE && !d->has_count && !(d->fam == G2_FAM_STRIDE && d->span_hi != G2_UNBOUNDED))
        m |= 1u << PZ_COUNT_START;
    if (h == G2_H_ADVANCE && !g->cursor_null && !strided) m |= 1u << PZ_CURSOR_NULL;
    if (h != G2_H_ON_CAND) m |= 1u << PZ_ON_CAND | 1u << PZ_ON_CAND_REACH;
    /* fn_ref 0 = none (memfn.h): an EXPR/STMT site with no fn_ref asks no
     * name. A FUNC site with none still needs one; whether a form may hand
     * the unstated id to pcrec's hook is the row contracts' (PENDING) */
    if (!any_fn && f != G2_FORM_FUNC) m |= 1u << PZ_FN_NAME;
    if (!any_tab) m |= 1u << PZ_TABLE_NAME;
    if (!any_set) m |= 1u << PZ_MEMBER;
    /* an UNSTATED (NULL) note hook is not poisonable: stating it is a different
     * site (lane g2pf's stated-note edge), which the row contracts may serve
     * through another row */
    if (!g->cmt && !g->note_null) m |= 1u << PZ_NOTE | 1u << PZ_NOTE_TAG;
    if (f == G2_FORM_EXPR) m |= 1u << PZ_INDENT;
    if (d->op != G2_OP_ALL) m |= 1u << PZ_RET_PRED | 1u << PZ_PREDS;
    else m |= 1u << PZ_PRED;
    if (any_set) m |= 1u << PZ_RUN_ON_SET;
    if (any_run) m |= 1u << PZ_SET_ON_RUN | 1u << PZ_TABREF_ON_RUN;
    if (any_pp) m |= 1u << PZ_PLAN_POS;
    return m;
}

static void pz_terms(mf_pred *P, int np, uint32_t m)
{
    for (int p = 0; p < np; p++) {
        if ((m >> PZ_PLAN_POS & 1) && (P[p].plan_hint == MF_NO_PRED ||
            (P[p].plan_hint < P[p].nterm && P[p].term[P[p].plan_hint].kind == MF_T_SET)))
            P[p].plan_pos = 7;
        for (int t = 0; t < P[p].nterm; t++) {
            mf_term *T = &P[p].term[t];
            if (T->kind == MF_T_SET && (m >> PZ_RUN_ON_SET & 1)) {
                T->run = pz_bytes; T->mask = pz_bytes + 8; T->run_len = 5;
            }
            if (T->kind == MF_T_RUN && (m >> PZ_SET_ON_RUN & 1)) memset(T->set, 0xA5, 32);
            if (T->kind == MF_T_RUN && (m >> PZ_TABREF_ON_RUN & 1)) T->table_ref = 99;
        }
    }
}

/* apply the poison set m to copies of the site and hooks */
static void pz_apply(uint32_t m, const gsite *g, mf_site *s, mf_pred *pa, mf_hooks *h)
{
    if (g->d.op == G2_OP_ALL) pz_terms(pa, s->npred, m);
    else pz_terms(&s->pred, 1, m);
    if (m >> PZ_RESULT & 1)        h->result = "G2_POISON_result";
    if (m >> PZ_RESULT_DECL & 1)   h->result_decl = "G2_POISON_result_decl ";
    if (m >> PZ_MISS & 1)          h->miss = "G2_POISON_miss";
    if (m >> PZ_ON_MISS & 1)       h->on_miss = "G2_POISON_on_miss();";
    if (m >> PZ_CURSOR & 1)        h->cursor = "G2_POISON_cursor";
    if (m >> PZ_CURSOR_NULL & 1)   h->cursor = NULL;
    if (m >> PZ_STEP & 1)          h->step = "G2_POISON_step();";
    if (m >> PZ_MORE & 1)          h->more = "G2_POISON_more";
    if (m >> PZ_PEEK & 1)          h->peek = "G2_POISON_peek";
    if (m >> PZ_COUNT & 1)         h->count = "G2_POISON_count";
    if (m >> PZ_COUNT_START & 1)   h->count_start = 12345;
    if (m >> PZ_ON_CAND & 1)       h->on_cand = pz_on_cand;
    if (m >> PZ_ON_CAND_REACH & 1) h->on_cand_reach = 4321;
    if (m >> PZ_FN_NAME & 1)       h->fn_name = pz_fn_name;
    if (m >> PZ_TABLE_NAME & 1)    h->table_name = pz_table_name;
    if (m >> PZ_MEMBER & 1)        h->member = pz_member;
    if (m >> PZ_NOTE & 1)          h->note = pz_note;
    if (m >> PZ_NOTE_TAG & 1)      h->note_tag = pz_note_tag;
    if (m >> PZ_INDENT & 1)        h->indent = "G2_POISON_indent";
    if (m >> PZ_RET_PRED & 1)      s->ret_pred = 2;
    if (m >> PZ_PREDS & 1)         { s->npred = 2; s->preds = pz_junk_pred; }
    if (m >> PZ_PRED & 1) {
        /* memfn.h (K-1): on a FUNC site pred.fn_ref is USED (its name), so it
         * is never poisoned there; every other member of pred is unused */
        uint32_t keep = s->pred.fn_ref;
        s->pred = pz_junk_pred[0];
        if (g->d.form == G2_FORM_FUNC) s->pred.fn_ref = keep;
    }
}

/* render under poison set m: 0 identical, 1 refused, 2 different */
static int pz_try(uint32_t m, const gsite *g, const mf_site *site, const mf_pred *pa,
                  const mf_hooks *h, const buf *clean, buf *out, char *err, size_t errn)
{
    mf_site ps = *site;
    mf_hooks ph = *h;
    mf_pred *pa2 = NULL;
    if (g->d.op == G2_OP_ALL) {
        pa2 = malloc((size_t)site->npred * sizeof *pa2);
        memcpy(pa2, pa, (size_t)site->npred * sizeof *pa2);
        ps.preds = pa2;
    }
    pz_apply(m, g, &ps, pa2, &ph);
    int rc = render_text(&ps, &ph, g->cmt, out, err, errn);
    free(pa2);
    if (rc) return 1;
    return strcmp(out->p ? out->p : "", clean->p ? clean->p : "") ? 2 : 0;
}

static void pz_show_diff(const buf *a, const buf *b)
{
    const char *x = a->p ? a->p : "", *y = b->p ? b->p : "";
    size_t i = 0;
    while (x[i] && x[i] == y[i]) i++;
    size_t s0 = i > 40 ? i - 40 : 0;
    fprintf(g_res, "  clean:    ...%.100s\n  poisoned: ...%.100s\n", x + s0, y + s0);
}

static long n_poison_pass, n_poison_fail, n_sitefn_checked;

static void poison_site(const gsite *g, const mf_site *site, const mf_pred *pa,
                        const mf_hooks *h, const buf *clean)
{
    uint32_t app = pz_applicable(g, site);
    if (!app) return;
    buf c2 = { 0 }, out = { 0 };
    char err[512];
    /* the control: a second clean rendering in a fresh art must be the
     * same bytes, or no difference below could be laid at a field's door */
    if (render_text(site, h, g->cmt, &c2, err, sizeof err) || strcmp(c2.p ? c2.p : "", clean->p ? clean->p : "")) {
        pz_unstable++;
        fprintf(g_res, "INFO poison-control site %u %s: two clean renderings differ; site not poisoned\n",
                g->d.id, g->d.label);
        free(c2.p);
        return;
    }
    free(c2.p);
    pz_total++;
    for (int k = 0; k < NPZ; k++) if (app >> k & 1) pz_sites[k]++;
    uint32_t combined = app & ~(1u << PZ_CURSOR_NULL);
    int r = pz_try(combined, g, site, pa, h, clean, &out, err, sizeof err);
    int bad = 0;
    if (r == 1) pz_refused++;
    else if (r == 0) pz_identical++;
    else {
        /* bisect: which field alone moves the text */
        int found = 0;
        for (int k = 0; k < NPZ; k++) {
            if (!(combined >> k & 1)) continue;
            buf o1 = { 0 };
            if (pz_try(1u << k, g, site, pa, h, clean, &o1, err, sizeof err) == 2) {
                pz_fail[k]++;
                found++;
                fprintf(g_res, "FAIL poison site %u %s fam=%s: field `%s` (the contract says this site does not use it) moved the rendered text\n",
                        g->d.id, g->d.label, g2_fam_name(g->d.fam), PZ_NAMES[k]);
                pz_show_diff(clean, &o1);
            }
            free(o1.p);
        }
        if (!found) {
            fprintf(g_res, "FAIL poison site %u %s fam=%s: the poisoned fields together moved the text, none alone\n",
                    g->d.id, g->d.label, g2_fam_name(g->d.fam));
            pz_show_diff(clean, &out);
        }
        pz_differ++;
        bad = 1;
    }
    /* (class fn_ref-unstated is no longer a poison check: a FUNC site that
     * states no fn_ref is queued as that class by pend_class and must be
     * refused naming `fn_ref` (R1); every hard FUNC site states one) */
    if (app >> PZ_CURSOR_NULL & 1) {
        buf o1 = { 0 };
        if (pz_try(1u << PZ_CURSOR_NULL, g, site, pa, h, clean, &o1, err, sizeof err) == 2) {
            pz_fail[PZ_CURSOR_NULL]++;
            bad = 1;
            fprintf(g_res, "FAIL poison site %u %s: cursor NULL (Q-G2-14: accepted, unused) moved the rendered text\n",
                    g->d.id, g->d.label);
            pz_show_diff(clean, &o1);
        }
        free(o1.p);
    }
    if (bad) n_poison_fail++; else n_poison_pass++;
    free(out.p);
}

/* ---- render one site into the batch ---------------------------------------- */

typedef struct {
    buf tables, desc, defs, fns, reg;
    int nsite, npend;
} batchbuf;

static void emit_tables(buf *o, const gsite *g)
{
    for (int p = 0; p < g->d.npred; p++)
        for (int t = 0; t < g->preds[p].nterm; t++) {
            const g2_term *T = &g->preds[p].t[t];
            if (T->kind != G2_T_SET) continue;
            bf(o, "static const unsigned char g2tab_%u_%d[256] = {", g->d.id, p * MF_MAX_TERM + t);
            for (int b = 0; b < 256; b++) {
                int v = set_has(T->set, (unsigned)b);
                /* lane g2pf: a table that DISAGREES with the set bits (a caller
                 * defect): a few bytes flipped each way */
                if (g->d.tabbad && (b % 7 == 3 || b == 'a' || b == 0)) v = !v;
                bf(o, "%s%d", b ? "," : "", v);
            }
            bputs(o, "};\n");
        }
}

/* lane g2m4, Q-R7-3 LOOP_EXIT: `on_miss` is exactly `break;`, which leaves
 * pcrec's own loop. G2 plays that loop: the rendered site runs INSIDE a
 * `for (;;)` this wrapper owns, and falls through to `g2_fell = 1; break;`
 * only when the site did NOT execute its on_miss. A `break;` the kit's text
 * pasted inside a loop or switch of its own leaves THAT one instead, the
 * statements after it run, and `g2_fell` reads 1 on a miss: the reference
 * (missed expected) then fails the call. The loop is the wrapper's, never
 * the kit's text. */
static void wrap_loopx(buf *o, const char *body)
{
    bputs(o, "    int g2_fell = 0;\n    for (;;) {   /* the driver's loop: the kit's `break;` must leave THIS one */\n");
    bputs(o, body);
    bputs(o, "\n        g2_fell = 1;\n        break;\n    }\n    missed = !g2_fell;\n");
}

static void wrap(buf *o, const gsite *g, const char *fname, const char *body)
{
    const g2_site *d = &g->d;
    bf(o, "static int %s(const unsigned char *s, size_t n, size_t lo, size_t fl, struct g2_out *o)\n{\n", fname);
    bputs(o, "    (void)s; (void)n; (void)lo; (void)fl; (void)o;\n");
    switch (d->handoff) {
    case G2_H_RETURN:
        bf(o, "    o->res = (size_t)(%s);\n    return 0;\n}\n\n", body);
        return;
    case G2_H_BOOL:
        bf(o, "    o->res = (%s) ? 1 : 0;\n    return 0;\n}\n\n", body);
        return;
    case G2_H_ADVANCE:
        if (d->fam == G2_FAM_STRIDE) {
            /* lane g2m6: the cursor is spelled per site (ST_CUR); a caller-owned counter
             * (count_by_caller) is declared HERE, before the kit's text, as pcrec's is */
            bputs(o, ST_CUR[g->st_cur].decl);
            if (g->st_cbc) bf(o, "    unsigned long g2_cnt = %luUL;\n", d->count_start);
            bputs(o, body);
            bf(o, "\n    o->res = %s;\n", ST_CUR[g->st_cur].res);
            if (d->has_count) bputs(o, "    o->cnt = g2_cnt;\n");
            bputs(o, "    return 0;\n}\n\n");
            return;
        }
        bputs(o, "    size_t cur = lo;\n");
        bputs(o, body);
        bputs(o, "\n    o->res = cur;\n");
        if (d->has_count) bputs(o, "    o->cnt = g2_cnt;\n");
        bputs(o, "    return 0;\n}\n\n");
        return;
    case G2_H_ON_MISS:
        bputs(o, "    int missed = 0;\n");
        if (d->loopx) wrap_loopx(o, body); else bputs(o, body);
        bputs(o, "\n    o->missed = missed;\n    return 0;\n");
        if (g->on_miss_mode == 1) bf(o, "g2m_%u:\n    o->missed = 1;\n    return 0;\n", d->id);
        bputs(o, "}\n\n");
        return;
    case G2_H_ON_DIFF:
        /* lane g2m7: the site is a statement inside this function. `result` is `res` (a local
         * the wrapper declares: size_t, or ptrdiff_t) or `o->res`; on a difference the kit writes
         * k to it and then runs on_miss, which reads it into o->cnt and leaves. On EQUAL on_miss
         * does not run and the result holds no promised value: the wrapper never reports it. */
        bputs(o, "    int missed = 0;\n");
        if (d->mm_res == 0) bputs(o, "    size_t res = G2_SENT;\n");
        else if (d->mm_res == 2) bputs(o, "    ptrdiff_t res = (ptrdiff_t)-77;\n");
        else bputs(o, "    o->res = G2_SENT;\n");
        bputs(o, body);
        bputs(o, "\n    o->missed = missed;\n    return 0;\n");
        if (d->mm_goto)
            bf(o, "g2m_%u:\n    o->cnt = (unsigned long)(%s);\n    o->missed = 1;\n    return 0;\n", d->id,
               d->mm_res == 1 ? "o->res" : "res");
        bputs(o, "}\n\n");
        return;
    default: /* ASSIGN, ON_CAND */
        bputs(o, "    int missed = 0;\n");
        if (!g->result_decl && !d->inplace) bputs(o, "    size_t res = G2_SENT;\n");
        if (d->loopx) {
            /* LOOP_EXIT: the result is reported only on the fall-through (a hit); on a
             * miss (the break) it stays the sentinel, as on_miss_leaves 1 leaves it
             * UNSPECIFIED (memfn.h) */
            wrap_loopx(o, body);
            bputs(o, "\n    if (!missed) o->res = res;\n    o->missed = missed;\n    return 0;\n");
        } else {
            bputs(o, body);
            bputs(o, d->inplace ? "\n    o->res = lo; o->missed = missed;\n    return 0;\n"
                                : "\n    o->res = res; o->missed = missed;\n    return 0;\n");
        }
        if (g->on_miss_mode == 1 || g->on_miss_mode == 5)
            bf(o, "g2m_%u:\n    %s o->missed = 1;\n    return 0;\n", d->id,
               g->on_miss_mode == 5 ? "" : d->inplace ? "o->res = lo;" : "o->res = res;");
        bputs(o, "}\n\n");
        return;
    }
}

/* ---- lane g2m7: MF_OP_MISMATCH (MF_SITE_ABI 7, R-8) -----------------------------
 *
 * The site: a span compare of the subject from `lo` against a RUN-TIME reference
 * ref[0..reflen), returning k (a prefix count) as `result` before `on_miss` on a
 * difference. G2 GENERATES the fold map (the contract promises only
 * map(a) == map(b)): the identity, the ASCII lower / upper / per-pair random
 * representative, and a bijection applied after a representative (NON-idempotent),
 * for ASCII and for a Latin-1 relation (UCP). Each map is spelled in BOTH text
 * shapes (FOLD_EXPR, FOLD_STMT). The reference (g2_ref.c) uses the generated
 * table `mm_tab`; the kit's text is either that same table or an arithmetic
 * spelling that mm_chk (run by the driver over all 256 bytes) holds to the table. */

/* the byte relation a fold_kind states (memfn.h mf_fold): ASCII, the 52 letters
 * A-Z <-> a-z; UCP, those and the Latin-1 pairs 0xC0-0xDE <-> 0xE0-0xFE except the
 * multiplication / division signs 0xD7 / 0xF7 */
static int mm_partner(int kind, int b)
{
    if (kind == G2_FOLD_NONE) return -1;
    if (b >= 'A' && b <= 'Z') return b + 32;
    if (b >= 'a' && b <= 'z') return b - 32;
    if (kind == G2_FOLD_UCP) {
        if (b >= 0xC0 && b <= 0xDE && b != 0xD7) return b + 32;
        if (b >= 0xE0 && b <= 0xFE && b != 0xF7) return b - 32;
    }
    return -1;
}
enum { MMV_ID, MMV_LOWER, MMV_UPPER, MMV_RAND, MMV_PERM_LOWER, MMV_PERM_RAND, MMV_N };
static const char *const MMV_NAMES[MMV_N] = { "identity", "lower", "upper", "random-rep", "perm-after-lower", "perm-after-rep" };
static long mm_var_sites[MMV_N], mm_nonidem_sites, mm_kind_sites[3], mm_shape_sites[2], mm_res_sites[3], mm_goto_sites,
            mm_arith_sites, mm_style_sites[3], mm_sp_sites[4];

/* a map of variant `var` for fold kind `kind`: map[b] is the folded byte */
static void mm_build(uint8_t map[256], int kind, int var)
{
    uint8_t coin[256], perm[256];
    for (int b = 0; b < 256; b++) { coin[b] = (uint8_t)rn(2); perm[b] = (uint8_t)b; }
    int tries = 0;
    for (;;) {
        for (int i = 255; i > 0; i--) { int j = (int)rn((unsigned)i + 1); uint8_t t = perm[i]; perm[i] = perm[j]; perm[j] = t; }
        for (int b = 0; b < 256; b++) {
            int q = mm_partner(kind, b);
            int hi = q > b ? q : b, lo2 = q > b ? b : q;      /* the lower-case member is the larger byte */
            int rep;
            if (q < 0) rep = b;
            else if (var == MMV_UPPER) rep = lo2;
            else if (var == MMV_RAND || var == MMV_PERM_RAND) rep = coin[lo2] ? lo2 : hi;
            else rep = hi;
            map[b] = (var == MMV_PERM_LOWER || var == MMV_PERM_RAND) ? perm[rep] : (uint8_t)rep;
        }
        if (var != MMV_PERM_LOWER && var != MMV_PERM_RAND) return;
        int idem = 1;                                          /* a permutation map must NOT be idempotent */
        for (int b = 0; b < 256; b++) idem &= map[map[b]] == map[b];
        if (!idem || ++tries > 50) return;
    }
}
static int mm_idempotent(const uint8_t *map)
{
    for (int b = 0; b < 256; b++) if (map[map[b]] != map[b]) return 0;
    return 1;
}

/* `@` -> `with`, except a `@` inside a character literal ('@' is not an operand) */
static char *mm_subst(const char *t, const char *with)
{
    size_t wl = strlen(with), n = strlen(t);
    char *o = malloc(n * (wl + 1) + 1), *q = o;
    for (size_t i = 0; i < n; i++) {
        if (t[i] == '@' && !(i > 0 && t[i - 1] == '\'' && t[i + 1] == '\'')) { memcpy(q, with, wl); q += wl; }
        else *q++ = t[i];
    }
    *q = 0;
    return o;
}

/* the fold hook text of site g: table lookups (sp 0 plain, 2 other punctuation,
 * 3 with a literal '@' that must be left alone) or, for the lower / upper maps, an
 * arithmetic spelling (sp 1) */
static void mm_spell(gsite *g, int kind, int shape, int var, int sp)
{
    char t[512];
    unsigned id = g->d.id;
    int ucp = kind == G2_FOLD_UCP;
    g->mm_arith = 0;
    if (kind == G2_FOLD_NONE) { g->mm_text = NULL; return; }
    if (sp == 1 && (var == MMV_LOWER || var == MMV_UPPER)) {
        g->mm_arith = 1;
        int lowr = var == MMV_LOWER;
        if (!shape) {
            if (lowr) snprintf(t, sizeof t, ucp ? "(((@) - 'A' < 26u || ((@) - 0xC0 < 31u && (@) != 0xD7)) ? (@) + 32 : (@))"
                                                : "((@) - 'A' < 26u ? (@) + 32 : (@))");
            else snprintf(t, sizeof t, ucp ? "(((@) - 'a' < 26u || ((@) - 0xE0 < 31u && (@) != 0xF7)) ? (@) - 32 : (@))"
                                           : "((@) - 'a' < 26u ? (@) - 32 : (@))");
        } else {
            if (lowr) snprintf(t, sizeof t, ucp ? "if ((@) - 'A' < 26u || ((@) - 0xC0 < 31u && (@) != 0xD7)) (@) += 32;"
                                                : "if ((@) - 'A' < 26u) (@) += 32;");
            else snprintf(t, sizeof t, ucp ? "if ((@) - 'a' < 26u || ((@) - 0xE0 < 31u && (@) != 0xF7)) (@) -= 32;"
                                           : "if ((@) - 'a' < 26u) (@) -= 32;");
        }
    } else if (!shape) {
        switch (sp) {
        case 2:  snprintf(t, sizeof t, "(g2mm_%u[(@) & 255])", id); break;
        case 3:  snprintf(t, sizeof t, "(g2mm_%u[(unsigned char)(@)] + ('@' - 64))", id); break;
        default: snprintf(t, sizeof t, "g2mm_%u[(unsigned char)(@)]", id); break;
        }
    } else {
        switch (sp) {
        case 2:  snprintf(t, sizeof t, "{ unsigned g2c_ = (@); (@) = g2mm_%u[g2c_]; }", id); break;
        case 3:  snprintf(t, sizeof t, "{ (@) = g2mm_%u[(@)]; if ('@' != 64) (@) = 0; }", id); break;
        default: snprintf(t, sizeof t, "@ = g2mm_%u[@];", id); break;
        }
    }
    g->mm_text = strdup(t);
}

/* the generated table, and mm_chk: the very hook text run over all 256 bytes must
 * produce the table (the text is held to G2's map, not the other way round) */
static void mm_emit_tables(buf *tab, buf *fns, const gsite *g)
{
    unsigned id = g->d.id;
    bf(tab, "static const uint8_t g2mm_%u[256] = {", id);
    emit_bytes(tab, g->mm_tab, 256);
    bputs(tab, "};\n");
    bf(fns, "static int g2mmchk_%u(void)\n{\n    for (unsigned b = 0; b < 256; b++) {\n        unsigned char x = (unsigned char)b;\n", id);
    if (!g->mm_text) bputs(fns, "        unsigned r = x;\n");
    else {
        char *sub = mm_subst(g->mm_text, "x");
        if (!g->d.mm_shape) bf(fns, "        unsigned r = (unsigned char)(%s);\n", sub);
        else bf(fns, "        %s\n        unsigned r = x;\n", sub);
        free(sub);
    }
    bf(fns, "        if (r != g2mm_%u[b]) return (int)b + 1;\n    }\n    return 0;\n}\n\n", id);
}

/* the poison differential for the one thing the header says a REF term does not
 * carry: set / run / mask / run_len / table_ref are NOT read, so the rendering
 * with junk in them must be byte-identical (or the kit must refuse) */
static long mm_pz_total, mm_pz_same, mm_pz_refused, mm_pz_differ, mm_pz_unstable;
static void mm_poison(const mf_site *site, const mf_hooks *h, int cmt, const buf *clean)
{
    mf_site s2 = *site;
    mf_term *T = &s2.pred.term[0];
    for (int i = 0; i < 32; i++) T->set[i] = pz_bytes[i];
    T->table_ref = 77;
    T->run = pz_bytes;
    T->mask = pz_bytes + 8;
    T->run_len = 32;
    buf again = { 0 }, junk = { 0 };
    char err[512];
    mm_pz_total++;
    if (render_text(site, h, cmt, &again, err, sizeof err) || strcmp(again.p ? again.p : "", clean->p ? clean->p : "")) mm_pz_unstable++;
    if (render_text(&s2, h, cmt, &junk, err, sizeof err)) {
        mm_pz_refused++;
        fprintf(g_res, "MMPOISON refused site: %s\n", err);
    } else if (strcmp(junk.p ? junk.p : "", clean->p ? clean->p : "")) {
        mm_pz_differ++;
        fprintf(g_res, "FAIL poison: a MISMATCH site's rendering moved with junk in its REF term's set/run/mask/run_len/table_ref\n");
        n_poison_fail++;
    } else {
        mm_pz_same++;
        n_poison_pass++;
    }
    free(again.p); free(junk.p);
}

/* The batch art's MF_D_* denies (RULED Q-M1b-1: the kit refuses a site whose
 * denies differ from its art's), so a batch's sites all carry them. */
static uint64_t g_batch_denies;

/* lane g2m4 (Q-R7-1): is this a READS-BELOW FIND (memfn.h, MF_OP_FIND): FIND,
 * not ON_CAND, whose every term reads below its candidate (offset + len <= 0;
 * a SET term's len is 1)? The generator's own statement of the rule (it uses
 * it for the miss value and the span facts of such a site; the reference's
 * range is g2_ref.c's, a separate statement of it). */
static int gen_reads_below(const gsite *g)
{
    if (g->d.op != G2_OP_FIND || g->d.handoff == G2_H_ON_CAND || g->d.npred != 1 || !g->preds[0].nterm) return 0;
    for (int t = 0; t < g->preds[0].nterm; t++) {
        const g2_term *T = &g->preds[0].t[t];
        if (T->off + (T->kind == G2_T_SET ? 1 : (int)T->len) > 0) return 0;
    }
    return 1;
}

static void render(mf_art *art, gsite *g, batchbuf *B)
{
    cur_site = g;
    g->deny_overlap = g_batch_denies != 0;
    /* lane g2m4: the contract facts of a site read-bounded by its reads (Q-R7-1).
     * (1) `miss` must be a value no hit can take (memfn.h), and `n` is a hit
     * here (c may reach n), as is `n - 1` with end_back 1 when E = -1...:
     * the n-valued modes become -1 / n + 5, deterministically by id. (2) No
     * span fact: a span bounds hi - lo, and this range's hi is not n - end_back. */
    if (gen_reads_below(g)) {
        int m = g->d.miss_mode;
        if (m == 0 || m == 3 || m == 4 || m == 6) g->d.miss_mode = (uint8_t)(1 + (g->d.id & 1));
        g->d.span_lo = 0;
        g->d.span_hi = G2_UNBOUNDED;
    }
    /* LOOP_EXIT sites: the result is declared by the wrapper (outside the driver's
     * loop), never by the kit's text inside it */
    if (g->d.loopx) g->result_decl = 0;
    /* G2pf2 (contract amendment, memfn.h): with on_miss_leaves 1 on ASSIGN,
     * `result` is UNSPECIFIED on a miss and on_miss must not read it: every
     * such site takes an on_miss text that reads no result (goto 5, return 3) */
    if (g->d.leaves && g->d.handoff == G2_H_ASSIGN && !g->d.noonmiss) {
        if (g->on_miss_mode == 1) g->on_miss_mode = 5;
        else if (g->on_miss_mode == 2) g->on_miss_mode = 3;
    }
    int pend = g->d.pend;
    mf_site site;
    mf_pred *pa = g->d.op == G2_OP_ALL ? calloc(g->d.npred, sizeof *pa) : NULL;
    fill_site(g, &site, pa);
    mf_hooks h;
    char onmiss[128];
    fill_hooks(g, &h, onmiss, sizeof onmiss);

    if (!mf_vocab_has(site.op, site.handoff, tk_bits(g))) {
        n_vocab_fail++;
        fprintf(g_res, "FAIL vocab site %u %s: mf_vocab_has says no for a contract combination\n",
                g->d.id, g->d.label);
    } else n_vocab_pass++;

    /* trial render in a scratch artifact: mf_art's error is sticky (a refusal
     * fails the artifact, as pcrec's compile fails), so a contract site the
     * kit refuses is recorded and kept out of the batch's artifact. Its text
     * is the poison differential's clean side. */
    buf clean = { 0 };
    char err[512];
    int trc = render_text(&site, &h, g->cmt, &clean, err, sizeof err);
    if (pend) {
        /* PENDING-ENFORCE: the outcome is recorded in the bucket. Strict: a
         * refusal must name the field; a `miss`-unstated site must not render
         * at all (a form that renders it USES an unstated value) */
        if (trc) {
            int named = pend_named(pend, err);
            if (named) pend_refused_named[pend]++; else pend_refused_unnamed[pend]++;
            if (pend == G2_PEND_EDGE) { if (named) pfe_named[g->d.pfedge]++; else pfe_unnamed[g->d.pfedge]++; }
            fprintf(g_res, "PENDING %s site %u %s fam=%s v=%s: refused (%s the field): %s\n",
                    g2_pend_name(pend), g->d.id, g->d.label, g2_fam_name(g->d.fam),
                    g2_v_name(g->d.vfield), named ? "naming" : "NOT naming", err);
            if (g->d.fam == G2_FAM_STRIDE) {
                /* lane g2m6 (the brief, item 4): non-identifier `s` / `cursor` texts MUST work, since
                 * the generic row parenthesizes: a refusal here is a failure, whatever it names */
                st_nonid_refused++;
                n_render_fail++;
                fprintf(g_res, "FAIL render site %u %s fam=stride (W=%d, s style %u, cursor spelling %u): the kit REFUSED a strided ADVANCE whose s/cursor text is not a bare identifier (the generic row parenthesizes): %s\n",
                        g->d.id, g->d.label, g->preds[0].nterm, g->d.hook_style, g->st_cur, err);
            }
            if (g_strict) {
                if (named) n_strict_pass++;
                else { n_strict_fail++; fprintf(g_res, "FAIL strict site %u: refusal does not name the field\n", g->d.id); }
            }
            free(clean.p); free(pa);
            return;
        }
        pend_rendered[pend]++;
        if (g->d.fam == G2_FAM_STRIDE) st_nonid_rendered++;
        if (pend == G2_PEND_EDGE) pfe_rendered[g->d.pfedge]++;
        fprintf(g_res, "PENDING %s site %u %s fam=%s v=%s: rendered\n", g2_pend_name(pend), g->d.id,
                g->d.label, g2_fam_name(g->d.fam), g2_v_name(g->d.vfield));
        if (g_strict && (pend == G2_PEND_MISS || pend == G2_PEND_FNREF)) {
            n_strict_fail++;
            fprintf(g_res, "FAIL strict site %u %s: rendered with %s UNSTATED (a form used a value the caller did not state)\n",
                    g->d.id, g->d.label, pend == G2_PEND_FNREF ? "`fn_ref`" : "`miss`");
        }
    } else if (trc && g->d.tabbad) {
        /* lane g2pf: a table that disagrees with the set is a caller defect;
         * the kit cannot see the table (it gets a NAME), so a refusal is as
         * lawful as a rendering. No field is asserted. */
        pfe_unnamed[G2_PFE_TABBAD]++;
        fprintf(g_res, "PFEDGE table-disagrees site %u %s: refused (lawful, nothing asserted): %s\n",
                g->d.id, g->d.label, err);
        free(clean.p); free(pa);
        return;
    } else if (trc) {
        n_render_fail++;
        fam_refused[g->d.fam]++;
        fprintf(g_res, "FAIL render site %u %s fam=%s v=%s empty=%u rev=%u eb=%u: kit refused a contract site: %s\n",
                g->d.id, g->d.label, g2_fam_name(g->d.fam), g2_v_name(g->d.vfield),
                g->d.empty, g->d.reverse, g->d.end_back, err);
        free(clean.p); free(pa);
        return;
    }
    if (!pend && !g_mutate && g->d.op != G2_OP_MISM) poison_site(g, &site, pa, &h, &clean);
    if (!pend && !g_mutate && g->d.op == G2_OP_MISM) mm_poison(&site, &h, g->cmt, &clean);
    free(clean.p);

    /* G2pf2: judge the define+use path by ITS contract. The trial (mf_emit)
     * rendered the site; the separate path may lawfully refuse AT USE naming
     * the field a use-time hook states. That refusal is counted, and the site
     * is then run on the one-call path, so each path's promise is checked. A
     * refusal at mf_define, or one naming no field, is a failure. */
    if (g->d.via != 0) {
        char verr[512];
        int stg = render_via(&site, &h, g->d.via, g->cmt, verr, sizeof verr);
        if (stg >= 2) {
            int uf_ = userefuse_field(verr);
            if (uf_ >= 0) {
                n_userefuse++; n_userefuse_by[uf_]++;
                fprintf(g_res, "USEREFUSE site %u %s fam=%s stage=%s field=%s: %s\n", g->d.id, g->d.label,
                        g2_fam_name(g->d.fam), stg == 2 ? "use" : "call", UR_FIELDS[uf_], verr);
                g->d.via = 0;
            } else {
                n_userefuse_unnamed++;
                n_render_fail++; fam_refused[g->d.fam]++;
                fprintf(g_res, "FAIL render site %u %s: define+use refused at use NOT naming a field: %s\n",
                        g->d.id, g->d.label, verr);
                free(pa);
                return;
            }
        } else if (stg == 1) {
            n_render_fail++; fam_refused[g->d.fam]++;
            fprintf(g_res, "FAIL render site %u %s: mf_define refused a site mf_emit rendered: %s\n",
                    g->d.id, g->d.label, verr);
            free(pa);
            return;
        }
    }

    buf body = { 0 }, body2 = { 0 }, file = { 0 };
    sinku ub = { &body, g->cmt, 0, 0 }, ub2 = { &body2, g->cmt, 0, 0 }, uf = { &file, g->cmt, 0, 0 };
    mf_sink sb = mk_sink(&ub), sb2 = mk_sink(&ub2), sf = mk_sink(&uf);
    mf_result res;
    memset(&res, 0, sizeof res);
    int rc;
    member_calls_bad = 0;
    if (g->d.via == 0) {
        rc = mf_emit(art, G2W(&site), &h, &sb, &sf, &res);
    } else {
        uint32_t handle = 0;
        rc = mf_define(art, G2W(&site), &h, &sf, &handle);
        if (!rc) rc = mf_use(art, handle, &h, &sb, &res);
        if (!rc && g->d.via == 2) rc = mf_call(art, handle, &h, &sb2);
    }
    free(pa);
    if (rc) {
        n_render_fail++;
        fam_refused[g->d.fam]++;
        fprintf(g_res, "FAIL render site %u %s: kit refused a contract site: %s\n",
                g->d.id, g->d.label, mf_art_error(art) ? mf_art_error(art) : "(no text)");
        free(body.p); free(body2.p); free(file.p);
        return;
    }
    if (member_calls_bad) {
        fprintf(g_res, "FAIL member site %u %s: member() asked for a non-SET term %d time(s)\n",
                g->d.id, g->d.label, member_calls_bad);
        n_render_fail++;
    } else if (!pend) n_render_ok++;
    /* the semantic differential for the ruled K-1 behaviour (memfn.h: a FUNC
     * site's own name is `site.pred.fn_ref`): every `g2f_<id>_` name in the
     * rendering must be fn_name(site.pred.fn_ref), and it must appear */
    if (g->d.fam == G2_FAM_SEM && g->d.vfield == G2_V_SITEFN && !pend) {
        char want[64], pre[48];
        snprintf(pre, sizeof pre, "g2f_%u_", g->d.id);
        snprintf(want, sizeof want, "g2f_%u_%u", g->d.id, site.pred.fn_ref);
        const buf *srcs[3] = { &body, &file, &body2 };
        int seen = 0, wrong = 0;
        for (int k = 0; k < 3; k++) {
            const char *q = srcs[k]->p;
            while (q && (q = strstr(q, pre)) != NULL) {
                size_t wl = strlen(want);
                if (!strncmp(q, want, wl) && !(q[wl] >= '0' && q[wl] <= '9')) seen++; else wrong++;
                q += strlen(pre);
            }
        }
        if (!seen || wrong) {
            n_render_fail++;
            fprintf(g_res, "FAIL sitefn site %u %s: site.pred.fn_ref=%u, expected the name `%s` (seen %d, other names %d)\n",
                    g->d.id, g->d.label, site.pred.fn_ref, want, seen, wrong);
        }
        n_sitefn_checked++;
    }
    /* R-71, R-72: a hit-stream pf_walk site renders the rotated line (the guard hinted taken, the test again
       at the back edge) ALONE where `walk-rotated` is forced, the plain `while` alone where it is denied (no
       macro in either), and where it is unset (the default) the one use of the walk macro `<UP>_MF<h>_PFWALK`
       in the body, the macro at file scope: the #if, the rotated arm, the #else, the plain arm and the #endif,
       in that order, each arm's text whole (review r454 F1 and F7). No body holds an #if in any state. */
    if (site.hit_stream && !strcmp(res.form_id, "pf_walk")) {
        static const char *const arms[] = {
            "#if defined(__GNUC__) && !defined(__clang__)\n#define ",
            "_PFWALK(S, N, LO, T) if (__builtin_expect(LO < N && !T[S[LO]], 1)) do LO++; while (LO < N && !T[S[LO]]);\n"
            "#else\n#define ",
            "_PFWALK(S, N, LO, T) while (LO < N && !T[S[LO]]) LO++;\n#endif\n",
        };
        const char *b = body.p ? body.p : "", *fs = file.p ? file.p : "", *q = fs;
        int rot = strstr(b, "if (__builtin_expect(") && strstr(b, "++; while (");
        int plain = strstr(b, "while (") && !strstr(b, "do ");
        int use = strstr(b, "_PFWALK(") != NULL, inbody = strstr(b, "#if") != NULL;
        for (size_t k = 0; q && k < sizeof arms / sizeof arms[0]; k++) q = strstr(q, arms[k]);
        int blk = q != NULL, mac = use || strstr(fs, "_PFWALK(") != NULL;
        int state = !site.opts ? 0 : !strcmp(site.opts, "walk-rotated") ? 1 : !strcmp(site.opts, "no-walk-rotated") ? -1 : 0;
        int ok = !inbody && (state > 0 ? rot && !mac : state < 0 ? plain && !rot && !mac : !rot && use && blk);
        if (!ok) {
            n_rot_bad++;
            fprintf(g_res, "FAIL walkrot site %u %s: walk-rotated %s, the body's walk %s rotated, its use of the "
                    "macro %s, the file-scope macro's block %s, an #if in the body %s\n",
                    g->d.id, g->d.label, state > 0 ? "forced" : state < 0 ? "denied" : "unset",
                    rot ? "is" : "is not", use ? "present" : "absent", blk ? "whole" : "not whole",
                    inbody ? "present" : "absent");
        } else if (state > 0) n_rot_forced++;
        else if (state < 0) n_rot_denied++;
        else n_rot_unset++;
    }
    int fid = form_index(res.form_id);
    /* R-38 Part D's TWO-SIDED PIN ([r2pd P12]): ofsskip admits a tableless
       multi-member SET term, or no scan, ONLY on the derived run part (its
       SCOPE, ofs_fn_applies `derived`); this family's own sites are never
       derived parts, so the count of its sites ofsskip renders with such a
       predicate is EXACTLY 0 while the scope stands (run_g2.sh pins it) */
    if (!strcmp(res.form_id, "ofsskip")) {
        int scoped = site.pred.plan_hint == MF_NO_PRED;
        for (unsigned t = 0; t < site.pred.nterm; t++) {
            const mf_term *T = &site.pred.term[t];
            unsigned c = 0;
            for (unsigned x = 0; x < 32; x++) c += (unsigned)__builtin_popcount(T->set[x]);
            if (T->kind == MF_T_SET && !T->table_ref && c > 1) scoped = 1;
        }
        n_ofs_scoped += scoped;
        n_ofs_rendered++;
    }
    /* Q-R7-3: the generic row serves NO LOOP_EXIT site (its loops are its own
     * business); rendering one through it is a contract failure whatever the
     * answers say */
    if (pend == G2_PEND_LOOPX && !strcmp(res.form_id, "generic")) {
        n_strict_fail++;
        fprintf(g_res, "FAIL strict site %u %s: LOOP_EXIT (on_miss `break;`) rendered by the GENERIC row, which serves none (Q-R7-3)\n",
                g->d.id, g->d.label);
    }
    if (pend == G2_PEND_LOOPX) loopx_form[fid]++;
    if (g->d.tabbad) pfe_rendered[G2_PFE_TABBAD]++;
    if (pend) pend_form[fid]++;
    else { fam_rendered[g->d.fam]++; fam_form[g->d.fam][fid]++; }
    g->d.fid = (uint8_t)fid;

    int mut = 0;
    mut |= mutate(&body);
    mut |= mutate(&file);
    if (g->d.via == 2) mutate(&body2);
    if (g_mutate >= 5 && g_mutate <= 7) mut = !(g_mutate == 7 && g->floor_null) && g->d.fam != G2_FAM_STRIDE;   /* a strided ADVANCE reads neither lo, n nor floor: equivalent */
    /* lane g2m7, W2 9-11 (MISMATCH sites only): a wrong `reflen` (+1), a wrong `ref`, a vanished fold */
    if (g_mutate >= 9 && g_mutate <= 11) mut = g->d.op == G2_OP_MISM && (g_mutate != 11 || g->mm_text);
    /* lane g2m6, W2 12-16 (strided sites only): 12-14 a term that always holds (the last, the first,
     * the middle one), 15 `more` admits a block one byte short, 16 the cap one iteration too many.
     * Only where the mutant is NOT equivalent (st_mut_term / st_mut15 / st_mut16) */
    if (g_mutate >= 12) mut = st_is_mutated(g);
    /* W2 mutation 8 (lane g2m4): the kit's text for a LOOP_EXIT site is wrapped in a
     * loop of ITS OWN, as a row that opened a loop around its on_miss would: the
     * `break;` then leaves that inner loop and the driver's loop never sees it.
     * The check must catch every such site */
    if (g_mutate == 8) {
        mut = 0;
        if (g->d.loopx && body.p) {
            buf nb = { 0 };
            bputs(&nb, "        for (;;) {\n");
            bputs(&nb, body.p);
            bputs(&nb, "\n        break;\n        }\n");
            free(body.p);
            body = nb;
            mut = 1;
        }
    }
    if (g->d.tabbad) mut = 0;       /* its answer is undefined: no witness judges it */
    g->d.mutated = (uint8_t)mut;

    emit_tables(&B->tables, g);
    emit_descriptor(&B->desc, g);
    if (g->d.op == G2_OP_MISM) mm_emit_tables(&B->tables, &B->fns, g);
    if (file.n) { bputs(&B->defs, file.p); bputs(&B->defs, "\n"); }
    char fname[64];
    snprintf(fname, sizeof fname, "g2t_%u", g->d.id);
    wrap(&B->fns, g, fname, body.p ? body.p : "");
    if (g->d.via == 2) {
        snprintf(fname, sizeof fname, "g2t2_%u", g->d.id);
        wrap(&B->fns, g, fname, body2.p ? body2.p : "");
    }
    const g2_site *d = &g->d;
    bf(&B->reg, "    { %u, %u,%u,%u,%u,%u,%u,%u, %u, %u, %u, g2p_%u, %u, %luUL, %lluULL, %lluULL, %u, %u, %u, %u, %u, %u, %u, \"%s\", g2t_%u, ",
       d->id, d->form, d->op, d->handoff, d->reverse, d->empty, d->end_back, d->use,
       d->gbc, d->ret_pred, d->npred, d->id, d->has_count, d->count_start,
       (unsigned long long)d->span_lo, (unsigned long long)d->span_hi, d->reach, d->tok,
       d->acc_mod, d->miss_mode, d->hook_style, d->mutated, d->via, d->label, d->id);
    if (d->via == 2) bf(&B->reg, "g2t2_%u, ", d->id);
    else bputs(&B->reg, "NULL, ");
    bf(&B->reg, "%u, %u, %u, %u, %u, %u, %u, %u, %u, %u, %u, %u, %u, %u, %u, %u", g->floor_null, d->fam, d->leaves, d->pend,
       d->vfield, d->vclass, d->fid, g->on_miss_mode == 3 || g->on_miss_mode == 5, d->pfcell, d->pfedge, d->inplace,
       d->noonmiss, d->lo_over, d->tabbad, d->floor_lo, d->loopx);
    if (d->op == G2_OP_MISM) bf(&B->reg, ", %u, %u, %u, %u, g2mm_%u, g2mmchk_%u },\n", d->mm_fold, d->mm_shape, d->mm_res, d->mm_goto, d->id, d->id);
    else if (d->fam == G2_FAM_STRIDE)
        bf(&B->reg, ", .st_cbc = %u, .st_mem = %u, .st_cur = %u, .st_snull = %u, .st_cnull = %u, .st_cntk = %u, .st_capk = %u, .st_spk = %u },\n",
           g->st_cbc, g->st_mem, g->st_cur, g->st_snull, g->st_cnull, g->st_cntk, g->st_capk, g->st_spk);
    else bputs(&B->reg, " },\n");
    B->nsite++;
    B->npend += d->pend != 0;
    free(body.p); free(body2.p); free(file.p);
}

/* ---- site plans ------------------------------------------------------------ */

static uint32_t next_id = 1;

static void base_site(gsite *g, int ci)
{
    memset(g, 0, sizeof *g);
    g->d.id = next_id++;
    g->d.op = (uint8_t)COMBOS[ci].op;
    g->d.handoff = (uint8_t)COMBOS[ci].h;
    g->d.form = (uint8_t)COMBOS[ci].form;
    g->d.ret_pred = 0xFF;
    g->d.span_lo = 0;
    g->d.span_hi = G2_UNBOUNDED;
    g->d.use = G2_USE_POSITION;
    g->ppm_seed = (uint32_t)rnd();
    g->d.hook_style = (uint8_t)(rn(6) == 0 ? 1 + rn(2) : 0);
    g->floor_null = rn(6) == 0;
    g->cmt = rn(17) == 0;
    g->table_ref_on = rn(2);
    g->fn_ref_on = rn(3) != 0;
    /* a FUNC site states its fn_ref by default (an unstated one is refused,
     * R1); a 1-in-16 explicit fn_ref-0 SAMPLE (from ppm_seed, no new RNG draw)
     * is class fn_ref-unstated's population */
    if (g->d.form == G2_FORM_FUNC) g->fn_ref_on = g->ppm_seed % 16 != 0;
    g->plan = rn(2);
    g->policy_simd = rn(4) == 0;
    g->inloop = rn(2);
    g->sizelean = rn(5) == 0;
    g->deny_overlap = rn(3) == 0;
    (void)rn(2);    /* the retired `consumer`'s draw (MF_SITE_ABI 20), kept so the
                       generated space does not move */
    g->on_miss_mode = (uint8_t)rn(3);
    g->d.via = (uint8_t)(g->d.form == G2_FORM_FUNC ? rn(3) : rn(2));
}

/* the empty outcomes a form can take: EXPR/FUNC carry a VALUE, so NOP (nothing
 * written) has no reading there (question Q-G2-3); ADVANCE has no miss value
 * or miss statement, so MISS has none (Q-G2-4). */
static int pick_empty(const gsite *g, unsigned r)
{
    if (g->d.form != G2_FORM_STMT) return r % 2 ? G2_EMPTY_EXCLUDED : G2_EMPTY_MISS;
    if (g->d.handoff == G2_H_ADVANCE) return r % 2 ? G2_EMPTY_EXCLUDED : G2_EMPTY_NOP;
    return (int)(r % 3);
}

static void finish_site(gsite *g, unsigned r)
{
    g2_site *d = &g->d;
    d->empty = (uint8_t)pick_empty(g, r);
    /* the term-cell sites keep to MISS/EXCLUDED, so that a refusal of one
     * empty outcome (reported on its own) cannot take term cells with it;
     * the combo grid reaches NOP */
    if (g->cell_site && d->empty == G2_EMPTY_NOP) d->empty = G2_EMPTY_MISS;
    /* NOP and a kit-declared result cannot both hold ("nothing written") */
    if (d->handoff == G2_H_ASSIGN || d->handoff == G2_H_ON_CAND)
        g->result_decl = d->empty != G2_EMPTY_NOP && rn(2);
    if (d->op == G2_OP_FIND || d->op == G2_OP_ALL) {
        if ((d->handoff == G2_H_RETURN || d->handoff == G2_H_ASSIGN) && rn(4) == 0)
            d->use = G2_USE_DISCARD;
    }
    d->miss_mode = (uint8_t)rn(d->end_back ? 4 : 3);
    /* the MF_MISS_N token states what mode 0 states as the text "n": every
     * second mode-0 site, by id, so the random stream (and so every other
     * site) is the one G2 had before the token */
    if (d->miss_mode == 0 && d->id % 2 == 0) d->miss_mode = 4;
    if (d->handoff == G2_H_ON_CAND) {
        d->reach = rn(4) ? rn(5) : rn(40);
        d->tok = (uint8_t)rn(3);
        static const uint32_t mods[] = { 0, 1, 3, 5, 11 };
        d->acc_mod = mods[rn(5)];
    }
    /* a TRUE span fact: [span_lo, span_hi] bounds hi - lo for every call
     * the driver makes (it skips instances outside); ADVANCE's span_hi is
     * its cap instead (§14.3) */
    if (d->handoff != G2_H_ADVANCE && d->op != G2_OP_VERIFY && rn(5) == 0) {
        /* at least the predicates' reach, or no candidate in the last
         * span_hi positions could ever hold (an all-miss site) */
        int reach = 1, total = 0;
        for (int p = 0; p < d->npred; p++) {
            int lo_off = 0, hi_end = 1;
            for (int t = 0; t < g->preds[p].nterm; t++) {
                const g2_term *T = &g->preds[p].t[t];
                int e = T->off + (T->kind == G2_T_SET ? 1 : (int)T->len);
                if (e > hi_end) hi_end = e;
                if (T->off < lo_off) lo_off = T->off;
            }
            if (hi_end > reach) reach = hi_end;
            total += hi_end - lo_off;
        }
        /* ALL_PRESENT: every predicate must fit in the span at once;
         * ON_CAND: a candidate is visited only if cand + reach <= n */
        if (d->op == G2_OP_ALL) reach = total;
        if (d->handoff == G2_H_ON_CAND && (int)d->reach > reach) reach = (int)d->reach;
        d->span_hi = (uint64_t)reach + rn(24);
        if (d->empty == G2_EMPTY_EXCLUDED && rn(2)) d->span_lo = 1;
    }
    if (d->empty == G2_EMPTY_EXCLUDED && d->span_lo == 0 && rn(3) == 0) d->span_lo = 1;
    d->label = strdup(combo_label(d->op, d->handoff, d->form));
    /* lane g2x: on_miss_leaves (memfn.h, RULED Q-G2-18) at BOTH values on
     * the original space's ON_MISS/ASSIGN sites, drawn from g2x's stream.
     * 1 only where G2's on_miss text does leave (goto, return). An
     * ALL_PRESENT ASSIGN that leaves takes the on_miss that reads no result
     * (§15.5: only the returned predicate's line writes it) */
    if ((d->handoff == G2_H_ON_MISS || d->handoff == G2_H_ASSIGN) && g->on_miss_mode != 0 && rn2(2)) {
        d->leaves = 1;
        if (d->op == G2_OP_ALL && d->handoff == G2_H_ASSIGN) g->on_miss_mode = 3;
    }
}

/* a site of combo ci whose preds are generated by the caller */
static void plan_skip(gsite *g, unsigned r)
{
    alloc_preds(g, 1);
    g->preds[0].nterm = 1;
    g->preds[0].need = G2_REQ;
    gen_term(g, 0, 0, G2_T_SET, 0, 0, -1, G2_REQ, (int)(r % NSETKIND), 0);
    if (g->d.handoff == G2_H_ADVANCE) {
        g->d.reverse = (uint8_t)rn(2);
        g->d.end_back = g->d.reverse ? 0 : (uint8_t)rn(2);
        g->d.has_count = (uint8_t)rn(2);
        if (g->d.has_count) {
            g->d.count_start = rn(2);
            g->d.span_hi = rn(3) ? g->d.count_start + rn(24) : G2_UNBOUNDED;
            if (g->d.span_hi != G2_UNBOUNDED && g->d.span_hi < g->d.count_start)
                g->d.span_hi = g->d.count_start;
        }
    } else {
        g->d.reverse = (uint8_t)rn(2);
        g->d.end_back = (uint8_t)rn(2);
    }
}

static void plan_all(gsite *g, int npred)
{
    alloc_preds(g, npred);
    for (int p = 0; p < npred; p++) {
        int nt = 1 + (int)rn(3);
        gen_pred(g, p, nt, 1);
        if (npred > 1 && rn(4) == 0) g->preds[p].need = G2_OPT;
    }
    if (g->d.handoff == G2_H_RETURN || g->d.handoff == G2_H_ASSIGN) {
        int rp = (int)rn((unsigned)npred);
        g->d.ret_pred = (uint8_t)rp;
        g->preds[rp].need = G2_REQ;
    }
    g->d.end_back = (uint8_t)rn(2);
    /* cap the OPTIONAL items (2^G2_MAXOPT candidate subsets) */
    for (int p = npred - 1; p >= 0 && noptitems(g) > G2_MAXOPT; p--) {
        g->preds[p].need = G2_REQ;
        for (int t = 0; t < g->preds[p].nterm; t++) g->preds[p].t[t].need = G2_REQ;
    }
}

static void cap_opt(gsite *g)
{
    for (int t = g->preds[0].nterm - 1; t >= 0 && noptitems(g) > G2_MAXOPT; t--)
        g->preds[0].t[t].need = G2_REQ;
}

/* ---- the refusal table ------------------------------------------------------ */

/* field: the hook or field the refusal must NAME (the row contract: "if no
 * form can serve a site, the kit REFUSES and names the field"); NULL where
 * the contract states no such naming. Naming is SCHEDULED with the row
 * contracts' enforcement, so an unnamed refusal is PENDING-ENFORCE (class
 * refusal-unnamed), a hard failure only under G2_STRICT_HOOKS=1.
 * pend: G2_PEND_MISS for a shape whose refusal is itself the scheduled
 * enforcement (today a form may still render it). */
static void refuse_case_x(const char *name, mf_site *s, mf_hooks *h, const char *field, int pend)
{
    mf_art *art = g2_art_begin(&g_arena, "g2r", 0, NULL, NULL);
    buf body = { 0 }, file = { 0 };
    sinku ub = { &body, 0, 0, 0 }, uf = { &file, 0, 0, 0 };
    mf_sink sb = mk_sink(&ub), sf = mk_sink(&uf);
    mf_result res;
    memset(&res, 0, sizeof res);
    int rc = mf_emit(art, G2W(s), h, &sb, &sf, &res);
    g2_need_fill = 1;
    g2_body_fill = 1;
    const char *err = rc ? mf_art_error(art) : NULL;
    if (pend == G2_PEND_LOOPX && !rc) {
        /* Q-R7-3: only the GENERIC row is known (by the contract) to serve no LOOP_EXIT;
         * any other row may lawfully render this shape (its text is answer-checked in the
         * family's sites, not here) */
        int gen = !strcmp(res.form_id, "generic");
        pend_rendered[pend]++;
        fprintf(g_res, "PENDING %s refusal %s: the kit RENDERED it (form %s)%s\n", g2_pend_name(pend), name,
                res.form_id[0] ? res.form_id : "?", gen ? ": the GENERIC row, which serves no LOOP_EXIT (Q-R7-3)" : " (a non-generic row: lawful)");
        if (g_strict) {
            if (gen) { n_strict_fail++; fprintf(g_res, "FAIL strict refusal %s: LOOP_EXIT rendered by the generic row\n", name); }
            else n_strict_pass++;
        }
    } else if (pend && !rc) {
        pend_rendered[pend]++;
        fprintf(g_res, "PENDING %s refusal %s: the kit RENDERED it (form %s); the enforcement refuses it naming `%s`\n",
                g2_pend_name(pend), name, res.form_id, field ? field : "?");
        if (g_strict) { n_strict_fail++; fprintf(g_res, "FAIL strict refusal %s: rendered\n", name); }
    } else if (rc && err && *err) {
        n_refusal_pass++;
        int named = field ? names_field(err, field) : -1;
        fprintf(g_res, "PASS refusal %s: \"%s\"%s%s\n", name, err,
                (body.n || file.n) ? " (note: text written before the refusal)" : "",
                named == 1 ? " [names the field]" : named == 0 ? " [does NOT name the field: PENDING refusal-unnamed]" : "");
        if (named == 1) {
            pend_refused_named[pend ? pend : G2_PEND_NAME]++;
            if (g_strict) n_strict_pass++;
        } else if (named == 0) {
            pend_refused_unnamed[pend ? pend : G2_PEND_NAME]++;
            if (g_strict) { n_strict_fail++; fprintf(g_res, "FAIL strict refusal %s: the text does not name `%s`\n", name, field); }
        }
    } else {
        n_refusal_fail++;
        fprintf(g_res, "FAIL refusal %s: rc=%d err=%s; the kit returned %s\n", name, rc,
                err ? (*err ? err : "(empty)") : "(null)",
                rc ? "an error with no text" : "CODE for a shape outside the vocabulary");
        if (!rc && body.p) fprintf(g_res, "  rendered: %.300s\n", body.p);
    }
    free(body.p); free(file.p);
}
static void refuse_case(const char *name, mf_site *s, mf_hooks *h, int use_api)
{
    (void)use_api;
    refuse_case_x(name, s, h, NULL, 0);
}

static void api_result(int pass, const char *fmt, ...)
{
    va_list ap;
    va_start(ap, fmt);
    if (pass) n_api_pass++; else n_api_fail++;
    fputs(pass ? "PASS api " : "FAIL api ", g_res);
    vfprintf(g_res, fmt, ap);
    fputc('\n', g_res);
    va_end(ap);
}

static void refusal_table(void)
{
    static const uint8_t run4[] = "abcd";
    mf_site s0;
    mf_hooks h0;
    gsite g;
    char onmiss[128];
    memset(&g, 0, sizeof g);
    g.d.id = 999999;
    g.d.handoff = G2_H_RETURN;
    alloc_preds(&g, 1);
    g.preds[0].nterm = 1;
    gen_term(&g, 0, 0, G2_T_SET, 0, 0, -1, G2_REQ, 1, 0);
    cur_site = &g;
    fill_hooks(&g, &h0, onmiss, sizeof onmiss);

    /* a valid EXPR/FIND/RETURN baseline the cases perturb */
    memset(&s0, 0, sizeof s0);
    s0.abi = MF_SITE_ABI;
    s0.form = MF_FORM_EXPR;
    s0.op = MF_OP_FIND;
    s0.handoff = MF_H_RETURN;
    s0.empty = MF_EMPTY_MISS;
    s0.pred.nterm = 1;
    s0.pred.plan_hint = MF_NO_PRED;
    s0.pred.term[0].kind = MF_T_SET;
    s0.pred.term[0].set['a' >> 3] = 1u << ('a' & 7);
    s0.pred.term[0].ppm_hi = MF_PPM_FULL;
    s0.ret_pred = MF_NO_PRED;
    s0.span_hi = MF_SPAN_UNBOUNDED;
    s0.cand_ppm_hi = MF_PPM_FULL;
    s0.policy = 0;

    /* control: the baseline itself must render (else every case below
     * "passes" for the wrong reason) */
    {
        mf_art *art = g2_art_begin(&g_arena, "g2c", 0, NULL, NULL);
        buf body = { 0 }, file = { 0 };
        sinku ub = { &body, 0, 0, 0 }, uf = { &file, 0, 0, 0 };
        mf_sink sb = mk_sink(&ub), sf = mk_sink(&uf);
        mf_result res;
        int rc = mf_emit(art, G2W(&s0), &h0, &sb, &sf, &res);
        if (rc || !body.n) {
            n_refusal_fail++;
            fprintf(g_res, "FAIL refusal-control: the baseline site does not render (rc=%d)\n", rc);
        } else {
            n_refusal_pass++;
            fprintf(g_res, "PASS refusal-control: the unperturbed baseline renders\n");
        }
        free(body.p); free(file.p);
    }

#define CASE(name, stmt) do { mf_site s = s0; mf_hooks h = h0; stmt; refuse_case(name, &s, &h, 0); } while (0)
    CASE("abi-mismatch",            s.abi = MF_SITE_ABI + 1);
    CASE("form-out-of-enum",        s.form = (mf_form)7);
    CASE("op-out-of-enum",          s.op = (mf_op)9);
    CASE("handoff-out-of-enum",     s.handoff = (mf_handoff)9);
    CASE("empty-out-of-enum",       s.empty = (mf_empty)9);
    CASE("term-kind-out-of-enum",   s.pred.term[0].kind = (mf_term_kind)5);
    CASE("need-out-of-enum",        s.pred.term[0].need = (mf_need)5);
    CASE("site-kind-out-of-enum",   s.site_kind = 9);   /* MF_SITE_ABI 13, PR-3 (lane fdb2) */
    /* MF_SITE_ABI 32, R-70 (lane r70): the range case is a FIND/STMT/ASSIGN site, so only the range check can
     * refuse it (on s0's EXPR/RETURN the frame check would refuse it too, and S6035 went unseen); its control:
     * the same site with a hit stream of 1 renders */
    {
        mf_site s = s0; mf_hooks h = h0;
        s.form = MF_FORM_STMT; s.handoff = MF_H_ASSIGN; s.hit_stream = 1;
        mf_art *art = g2_art_begin(&g_arena, "g2c", 0, NULL, NULL);
        buf body = { 0 }, file = { 0 };
        sinku ub = { &body, 0, 0, 0 }, uf = { &file, 0, 0, 0 };
        mf_sink sb = mk_sink(&ub), sf = mk_sink(&uf);
        mf_result res;
        int rc = mf_emit(art, G2W(&s), &h, &sb, &sf, &res);
        if (rc || !body.n) {
            n_refusal_fail++;
            fprintf(g_res, "FAIL refusal-control hit-stream: a FIND/STMT/ASSIGN site with hit_stream 1 does not render (rc=%d)\n", rc);
        } else {
            n_refusal_pass++;
            fprintf(g_res, "PASS refusal-control hit-stream: a FIND/STMT/ASSIGN site with hit_stream 1 renders\n");
        }
        free(body.p); free(file.p);
    }
    CASE("hit-stream-not-0-or-1",   (s.form = MF_FORM_STMT, s.handoff = MF_H_ASSIGN, s.hit_stream = 2));
    CASE("hit-stream-off-stmt",     s.hit_stream = 1);  /* EXPR/RETURN: the fact is a FIND/STMT/ASSIGN site's */
    CASE("body-out-of-enum",        s.body = 9);        /* MF_SITE_ABI 14, R-23 (lane r23) */
    CASE("body-unstated",           (g2_body_fill = 0, s.body = MF_BODY_UNSTATED));
    CASE("body-param-reserved",     s.body = MF_BODY_PARAM);
    CASE("need-unstated",           (g2_need_fill = 0, s.pred.need = MF_REQUIRED,
                                     s.pred.term[0].need = MF_NEED_UNSTATED));
    CASE("pred-need-unstated",      (g2_need_fill = 0, s.pred.term[0].need = MF_REQUIRED,
                                     s.pred.need = MF_NEED_UNSTATED));
    CASE("nterm-over-max",          s.pred.nterm = MF_MAX_TERM + 1);
    CASE("offset-below-max-back",   s.pred.term[0].offset = -MF_MAX_BACK - 1);
    CASE("end-back-2",              s.end_back = 2);
    CASE("STMT-with-RETURN",        s.form = MF_FORM_STMT);
    CASE("EXPR-with-ASSIGN",        s.handoff = MF_H_ASSIGN);
    CASE("EXPR-with-ON_MISS",       s.handoff = MF_H_ON_MISS);
    CASE("EXPR-with-ADVANCE",       s.handoff = MF_H_ADVANCE);
    CASE("EXPR-with-ON_CAND",       s.handoff = MF_H_ON_CAND);
    CASE("FUNC-with-ASSIGN",        (s.form = MF_FORM_FUNC, s.handoff = MF_H_ASSIGN));
    CASE("STMT-with-BOOL",          (s.form = MF_FORM_STMT, s.handoff = MF_H_BOOL));
    CASE("FIND-ADVANCE",            (s.form = MF_FORM_STMT, s.handoff = MF_H_ADVANCE));
    CASE("SKIP-run-term",           (s.op = MF_OP_SKIP, s.pred.term[0].kind = MF_T_RUN,
                                     s.pred.term[0].run = run4, s.pred.term[0].run_len = 4));
    CASE("SKIP-two-terms",          (s.op = MF_OP_SKIP, s.pred.nterm = 2, s.pred.term[1] = s.pred.term[0]));
    CASE("SKIP-ON_MISS",            (s.op = MF_OP_SKIP, s.form = MF_FORM_STMT, s.handoff = MF_H_ON_MISS));
    CASE("VERIFY-RETURN",           s.op = MF_OP_VERIFY);
    CASE("VERIFY-ADVANCE",          (s.op = MF_OP_VERIFY, s.form = MF_FORM_STMT, s.handoff = MF_H_ADVANCE));
    CASE("run-term-null-run",       (s.pred.term[0].kind = MF_T_RUN, s.pred.term[0].run = NULL,
                                     s.pred.term[0].run_len = 3));
    CASE("denies-not-the-art's",    s.denies = MF_D_RUN_OVERLAP);
    /* lane g2m4 (MF_SITE_ABI 6, Q-R7-2): MF_EMPTY_AT_N is the last enumerator; the one
     * past it is out of the enum */
    CASE("empty-out-of-enum-past-AT_N", s.empty = (mf_empty)(MF_EMPTY_AT_N + 1));
    /* Q-R7-2: AT_N is refused on ADVANCE (it has no miss), as MISS is */
    CASE("ADVANCE-empty-AT_N",      (s.op = MF_OP_SKIP, s.form = MF_FORM_STMT, s.handoff = MF_H_ADVANCE,
                                     s.empty = MF_EMPTY_AT_N));
    {
        static mf_pred two[2];
        two[0] = s0.pred;
        two[1] = s0.pred;
        CASE("ALL-npred-with-null-preds",(s.op = MF_OP_ALL_PRESENT, s.handoff = MF_H_BOOL, s.npred = 2, s.preds = NULL));
        CASE("ALL-RETURN-no-ret_pred",  (s.op = MF_OP_ALL_PRESENT, s.npred = 2, s.preds = two));
        CASE("ALL-ret_pred-out-of-range",(s.op = MF_OP_ALL_PRESENT, s.npred = 2, s.preds = two, s.ret_pred = 2));
        CASE("ALL-ASSIGN-no-ret_pred",  (s.op = MF_OP_ALL_PRESENT, s.form = MF_FORM_STMT, s.handoff = MF_H_ASSIGN,
                                         s.npred = 2, s.preds = two));
        CASE("ALL-ON_MISS-with-ret_pred",(s.op = MF_OP_ALL_PRESENT, s.form = MF_FORM_STMT, s.handoff = MF_H_ON_MISS,
                                         s.npred = 2, s.preds = two, s.ret_pred = 0));
        CASE("ALL-ADVANCE",             (s.op = MF_OP_ALL_PRESENT, s.form = MF_FORM_STMT, s.handoff = MF_H_ADVANCE,
                                         s.npred = 2, s.preds = two));
        CASE("ALL-pred-nterm-over-max", (two[1].nterm = MF_MAX_TERM + 1, s.op = MF_OP_ALL_PRESENT,
                                         s.handoff = MF_H_BOOL, s.npred = 2, s.preds = two));
        two[1].nterm = 1;
        CASE("ALL-pred-offset-below-max-back", (two[1].term[0].offset = -MF_MAX_BACK - 1, s.op = MF_OP_ALL_PRESENT,
                                         s.handoff = MF_H_BOOL, s.npred = 2, s.preds = two));
        two[1].term[0].offset = 0;
    }
    /* hooks a handoff needs, missing */
    CASE("ON_MISS-without-on_miss", (s.form = MF_FORM_STMT, s.handoff = MF_H_ON_MISS, h.on_miss = NULL));
    CASE("ASSIGN-without-result",   (s.form = MF_FORM_STMT, s.handoff = MF_H_ASSIGN, h.result = NULL));
    CASE("ON_CAND-without-on_cand", (s.form = MF_FORM_STMT, s.handoff = MF_H_ON_CAND, h.on_cand = NULL));
    CASE("RETURN-without-miss",     h.miss = NULL);
    CASE("RETURN-MISS_N-without-n", h.miss = MF_MISS_N; h.n = NULL);
    CASE("no-subject-hook",         h.s = NULL);
    CASE("no-read-limit-hook",      h.n = NULL);
#undef CASE
    /* lane g2u (item 5): every refusal memfn.h / §14 names has a case. The
     * missing-hook cases also assert that the text NAMES the hook (the row
     * contract; PENDING-ENFORCE refusal-unnamed where it does not) */
#define NCASE(name, field, stmt) do { mf_site s = s0; mf_hooks h = h0; stmt; refuse_case_x(name, &s, &h, field, 0); } while (0)
#define PCASE(name, field, stmt) do { mf_site s = s0; mf_hooks h = h0; stmt; refuse_case_x(name, &s, &h, field, G2_PEND_MISS); } while (0)
    NCASE("named: ON_MISS-without-on_miss", "on_miss", (s.form = MF_FORM_STMT, s.handoff = MF_H_ON_MISS, h.on_miss = NULL));
    NCASE("named: ASSIGN-without-result",   "result",  (s.form = MF_FORM_STMT, s.handoff = MF_H_ASSIGN, h.result = NULL));
    NCASE("named: ASSIGN-without-miss",     "miss",    (s.form = MF_FORM_STMT, s.handoff = MF_H_ASSIGN, h.miss = NULL));
    NCASE("named: ON_CAND-without-on_cand", "on_cand", (s.form = MF_FORM_STMT, s.handoff = MF_H_ON_CAND, h.on_cand = NULL));
    NCASE("named: RETURN-without-miss",     "miss",    h.miss = NULL);
    NCASE("named: RETURN-MISS_N-without-n", "n",       (h.miss = MF_MISS_N, h.n = NULL));
    NCASE("named: no-subject-hook",         "s",       h.s = NULL);
    NCASE("named: no-read-limit-hook",      "n",       h.n = NULL);
    NCASE("named: no-search-start-hook",    "lo",      h.lo = NULL);
    /* ADVANCE requires more, peek and step (Q-G2-14) */
    NCASE("named: ADVANCE-without-more",    "more",    (s.op = MF_OP_SKIP, s.form = MF_FORM_STMT, s.handoff = MF_H_ADVANCE,
                                                        s.empty = MF_EMPTY_NOP, h.more = NULL));
    NCASE("named: ADVANCE-without-peek",    "peek",    (s.op = MF_OP_SKIP, s.form = MF_FORM_STMT, s.handoff = MF_H_ADVANCE,
                                                        s.empty = MF_EMPTY_NOP, h.peek = NULL));
    NCASE("named: ADVANCE-without-step",    "step",    (s.op = MF_OP_SKIP, s.form = MF_FORM_STMT, s.handoff = MF_H_ADVANCE,
                                                        s.empty = MF_EMPTY_NOP, h.step = NULL));
    /* the shapes §R4.7.1 item 3 lists as refused, G2 had no case for
     * (memfnfix report: "UNTESTED by G2") */
    NCASE("nterm-0",                        NULL,      s.pred.nterm = 0);
    NCASE("run_len-0",                      NULL,      (s.pred.term[0].kind = MF_T_RUN, s.pred.term[0].run = run4,
                                                        s.pred.term[0].run_len = 0));
    NCASE("SKIP-offset-1",                  NULL,      (s.op = MF_OP_SKIP, s.pred.term[0].offset = 1));
    NCASE("SKIP-offset-minus-1",            NULL,      (s.op = MF_OP_SKIP, s.pred.term[0].offset = -1));
    NCASE("ADVANCE-empty-MISS",             NULL,      (s.op = MF_OP_SKIP, s.form = MF_FORM_STMT, s.handoff = MF_H_ADVANCE,
                                                        s.empty = MF_EMPTY_MISS));
    NCASE("EXPR-empty-NOP",                 NULL,      s.empty = MF_EMPTY_NOP);
    NCASE("FUNC-empty-NOP",                 NULL,      (s.form = MF_FORM_FUNC, s.empty = MF_EMPTY_NOP));
    NCASE("gbc-on-FIND",                    NULL,      s.guard_by_caller = 1);
    NCASE("gbc-on-STMT-VERIFY",             NULL,      (s.op = MF_OP_VERIFY, s.form = MF_FORM_STMT, s.handoff = MF_H_ON_MISS,
                                                        s.guard_by_caller = 1));
    NCASE("gbc-on-FUNC-VERIFY",             NULL,      (s.op = MF_OP_VERIFY, s.form = MF_FORM_FUNC, s.handoff = MF_H_BOOL,
                                                        s.guard_by_caller = 1));
    NCASE("gbc-negative-offset",            NULL,      (s.op = MF_OP_VERIFY, s.handoff = MF_H_BOOL, s.guard_by_caller = 1,
                                                        s.empty = MF_EMPTY_EXCLUDED, s.pred.term[0].offset = -1));
    NCASE("on_miss_leaves-2",               NULL,      (s.form = MF_FORM_STMT, s.handoff = MF_H_ON_MISS, s.on_miss_leaves = 2));
    NCASE("on_miss_leaves-minus-1",         NULL,      (s.form = MF_FORM_STMT, s.handoff = MF_H_ON_MISS, s.on_miss_leaves = -1));
    NCASE("on_miss_leaves-on-RETURN",       NULL,      s.on_miss_leaves = 1);
    NCASE("on_miss_leaves-on-ON_CAND",      NULL,      (s.form = MF_FORM_STMT, s.handoff = MF_H_ON_CAND, s.on_miss_leaves = 1));
    NCASE("use-out-of-enum",                NULL,      s.use = 7);
    NCASE("pred-need-out-of-enum",          NULL,      s.pred.need = (mf_need)5);
    {
        static mf_pred two2[2];
        two2[0] = s0.pred;
        two2[1] = s0.pred;
        NCASE("ALL-reverse",                NULL,      (s.op = MF_OP_ALL_PRESENT, s.handoff = MF_H_BOOL, s.npred = 2,
                                                        s.preds = two2, s.reverse = 1));
    }
    /* lane g2m4 (Q-R7-3 LOOP_EXIT): `on_miss` exactly `break;`. The generic row serves
     * none, so a site whose only candidate rows are generic is REFUSED naming `on_miss`;
     * a site another row serves may render (it then must not be the generic row, and
     * its text is answer-checked by the families, inside a loop G2 owns). These shapes
     * are the ones G2's families render ONLY through the generic row without the
     * `break;` (onebyte FIND/ON_MISS, stmt FIND/ASSIGN over multi-term and run
     * predicates, SKIP/ASSIGN, VERIFY/ON_MISS, a width-2 ALL_PRESENT gate). */
#define LCASE(name, stmt) do { mf_site s = s0; mf_hooks h = h0; stmt; h.on_miss = "break;"; s.on_miss_leaves = 1; \
                               refuse_case_x(name, &s, &h, "on_miss", G2_PEND_LOOPX); } while (0)
    LCASE("loop-exit: FIND/ON_MISS one SET at 0",   (s.form = MF_FORM_STMT, s.handoff = MF_H_ON_MISS));
    LCASE("loop-exit: SKIP/ASSIGN",                 (s.op = MF_OP_SKIP, s.form = MF_FORM_STMT, s.handoff = MF_H_ASSIGN));
    LCASE("loop-exit: VERIFY/ON_MISS",              (s.op = MF_OP_VERIFY, s.form = MF_FORM_STMT, s.handoff = MF_H_ON_MISS));
    LCASE("loop-exit: FIND/ASSIGN two SET terms",   (s.form = MF_FORM_STMT, s.handoff = MF_H_ASSIGN, s.pred.nterm = 2,
                                                     s.pred.term[1] = s.pred.term[0], s.pred.term[1].offset = 1));
    LCASE("loop-exit: FIND/ASSIGN a 4-byte RUN",    (s.form = MF_FORM_STMT, s.handoff = MF_H_ASSIGN,
                                                     s.pred.term[0].kind = MF_T_RUN, s.pred.term[0].run = run4,
                                                     s.pred.term[0].run_len = 4));
    LCASE("loop-exit: FIND/ASSIGN reverse",         (s.form = MF_FORM_STMT, s.handoff = MF_H_ASSIGN, s.reverse = 1));
    LCASE("loop-exit: FIND/ASSIGN end_back 1",      (s.form = MF_FORM_STMT, s.handoff = MF_H_ASSIGN, s.end_back = 1));
#undef LCASE

    /* `miss` UNSTATED on an offset-skip-shaped FUNC/FIND/RETURN site (one
     * RUN term, plan_hint, fn_ref, no floor): memfn.h "NULL leaves it
     * UNSTATED (R1: a row that needs it declines)". Every form of a RETURN
     * needs a miss value, so the enforcement refuses naming `miss`; today a
     * specialised form may still render it (lane g2x's N1) */
    {
        static const uint8_t user[] = "user";
        PCASE("pending: FUNC-RETURN-ofs-shape-miss-NULL", "miss",
              (s.form = MF_FORM_FUNC, s.pred.term[0].kind = MF_T_RUN, s.pred.term[0].run = user,
               s.pred.term[0].run_len = 4, s.pred.plan_hint = 0, s.pred.plan_pos = 3, s.pred.fn_ref = 1,
               h.floor = NULL, h.miss = NULL));
        PCASE("pending: FUNC-RETURN-ofs-shape-miss-NULL-DISCARD", "miss",
              (s.form = MF_FORM_FUNC, s.pred.term[0].kind = MF_T_RUN, s.pred.term[0].run = user,
               s.pred.term[0].run_len = 4, s.pred.plan_hint = 0, s.pred.plan_pos = 0, s.pred.fn_ref = 1,
               s.use = MF_USE_DISCARD, h.floor = NULL, h.miss = NULL));
    }
#undef NCASE
#undef PCASE

    /* the art's error is STICKY (memfn.h): after a refusal, a valid site on
     * the same art fails with the first error's text */
    {
        mf_art *art = g2_art_begin(&g_arena, "g2s", 0, NULL, NULL);
        buf body = { 0 }, file = { 0 };
        sinku ub = { &body, 0, 0, 0 }, uf = { &file, 0, 0, 0 };
        mf_sink sb = mk_sink(&ub), sf = mk_sink(&uf);
        mf_result res;
        mf_site bad = s0;
        bad.empty = (mf_empty)9;
        int rc1 = mf_emit(art, G2W(&bad), &h0, &sb, &sf, &res);
        char first[512];
        snprintf(first, sizeof first, "%s", mf_art_error(art) ? mf_art_error(art) : "");
        int rc2 = mf_emit(art, G2W(&s0), &h0, &sb, &sf, &res);
        const char *e2 = mf_art_error(art) ? mf_art_error(art) : "";
        api_result(rc1 && rc2 && first[0] && !strcmp(first, e2),
                   "sticky-error: refusal rc=%d, then a valid site rc=%d, error \"%s\" then \"%s\"", rc1, rc2, first, e2);
        free(body.p); free(file.p);
    }
    /* mf_art_note_libc: a non-identifier name is refused loudly; a noted name
     * reaches MEMFN_LIBC, once (idempotent), sorted */
    {
        mf_art *art = g2_art_begin(&g_arena, "g2n", 0, NULL, NULL);
        int rc = mf_art_note_libc(art, "mem chr");
        api_result(rc && mf_art_error(art) && *mf_art_error(art),
                   "note_libc(\"mem chr\") refused: rc=%d \"%s\"", rc, mf_art_error(art) ? mf_art_error(art) : "");
        mf_art *a2 = g2_art_begin(&g_arena, "g2n", 0, NULL, NULL);
        int r1 = mf_art_note_libc(a2, "strlen"), r2 = mf_art_note_libc(a2, "memchr"), r3 = mf_art_note_libc(a2, "strlen");
        buf st = { 0 };
        sinku us = { &st, 0, 0, 0 };
        mf_sink ss = mk_sink(&us);
        int r4 = mf_stamps(a2, &ss);
        api_result(!r1 && !r2 && !r3 && !r4 && st.p && strstr(st.p, "MEMFN_LIBC = memchr,strlen */"),
                   "note_libc(strlen, memchr, strlen) stamps MEMFN_LIBC \"memchr,strlen\": rc %d%d%d%d, stamps: %s",
                   r1, r2, r3, r4, st.p ? st.p : "(none)");
        free(st.p);
    }
    /* F2 (fixed in the kit): the libc record lists the libc calls the kit's
     * OWN text makes (§R4.3.3 [rev4.7]: "a delegated site's libc use is
     * recorded by the kit through mf_art"). Lane g2x's minimal reproducer,
     * plus the batch-level nm -u control in run_g2.sh */
    {
        static const uint8_t user[] = "user";
        mf_site s = s0;
        mf_hooks h = h0;
        s.form = MF_FORM_FUNC;
        s.pred.term[0].kind = MF_T_RUN;
        s.pred.term[0].run = user;
        s.pred.term[0].run_len = 4;
        s.pred.plan_hint = 0;
        s.pred.plan_pos = 3;
        s.pred.fn_ref = 1;
        h.floor = NULL;
        h.miss = "n";
        mf_art *art = g2_art_begin(&g_arena, "g2f", 0, NULL, NULL);
        buf body = { 0 }, file = { 0 }, st = { 0 };
        sinku ub = { &body, 0, 0, 0 }, uf = { &file, 0, 0, 0 }, us = { &st, 0, 0, 0 };
        mf_sink sb = mk_sink(&ub), sf = mk_sink(&uf), ss = mk_sink(&us);
        mf_result res;
        int rc = mf_emit(art, G2W(&s), &h, &sb, &sf, &res);
        int rs = rc ? 1 : mf_stamps(art, &ss);
        int calls_chr = (body.p && strstr(body.p, "memchr(")) || (file.p && strstr(file.p, "memchr("));
        int calls_cmp = (body.p && strstr(body.p, "memcmp(")) || (file.p && strstr(file.p, "memcmp("));
        const char *lib = st.p ? strstr(st.p, "MEMFN_LIBC = ") : NULL;
        int ok = !rc && !rs && lib && (!calls_chr || strstr(lib, "memchr")) && (!calls_cmp || strstr(lib, "memcmp"))
                 && (calls_chr || calls_cmp ? !strstr(lib, "= none") : 1);
        api_result(ok, "F2 libc record: ofs-shaped site form %s, text calls memchr %d memcmp %d, stamp \"%.60s\"",
                   rc ? "(refused)" : res.form_id, calls_chr, calls_cmp, lib ? lib : "(none)");
        free(body.p); free(file.p); free(st.p);
    }

    /* the define/use lifecycle (§14.0 item 1) */
    {
        mf_art *art = g2_art_begin(&g_arena, "g2l", 0, NULL, NULL);
        buf file = { 0 };
        sinku uf = { &file, 0, 0, 0 };
        mf_sink sf = mk_sink(&uf);
        uint32_t handle = 0;
        int rc = mf_define(art, G2W(&s0), &h0, &sf, &handle);
        int rc_end = mf_art_end(art, NULL);
        if (!rc && rc_end && mf_art_error(art) && *mf_art_error(art)) {
            n_api_pass++;
            fprintf(g_res, "PASS api defined-never-used fails at mf_art_end: \"%s\"\n", mf_art_error(art));
        } else {
            n_api_fail++;
            fprintf(g_res, "FAIL api defined-never-used: define rc=%d, art_end rc=%d\n", rc, rc_end);
        }
        free(file.p);
    }
    {
        mf_art *art = g2_art_begin(&g_arena, "g2l", 0, NULL, NULL);
        buf body = { 0 };
        sinku ub = { &body, 0, 0, 0 };
        mf_sink sb = mk_sink(&ub);
        mf_result res;
        int rc = mf_use(art, 4242, &h0, &sb, &res);
        if (rc && mf_art_error(art) && *mf_art_error(art)) {
            n_api_pass++;
            fprintf(g_res, "PASS api use-of-undefined-handle refused: \"%s\"\n", mf_art_error(art));
        } else {
            n_api_fail++;
            fprintf(g_res, "FAIL api use-of-undefined-handle: rc=%d\n", rc);
        }
        free(body.p);
    }
    {
        mf_art *art = g2_art_begin(&g_arena, "g2l", 0, NULL, NULL);
        int rc = mf_art_end(art, NULL);
        if (!rc) { n_api_pass++; fprintf(g_res, "PASS api empty-artifact ends clean\n"); }
        else { n_api_fail++; fprintf(g_res, "FAIL api empty-artifact: art_end rc=%d %s\n", rc, mf_art_error(art)); }
    }
    /* a measurement set's noise (MF_SITE_ABI 24, memfn.h mf_measure): every
     * row STATES its noise, so a zero-initialized row (UNSTATED) is refused
     * at mf_art_begin, as are a MEASURED noise outside 0..MF_MEASURE_MAX and
     * an UNMEASURED row with a non-zero noise; MEASURED 0 and UNMEASURED 0
     * are accepted (a measured noise may round to 0) */
    {
        struct { const char *name; mf_measure row; int ok; } nc[] = {
            { "zero-initialized (UNSTATED)", { "kit.g2.a", 5, "ratio", "-", 0, 0 }, 0 },
            { "MEASURED -1", { "kit.g2.a", 5, "ratio", "-", MF_NOISE_MEASURED, -1 }, 0 },
            { "MEASURED past MF_MEASURE_MAX", { "kit.g2.a", 5, "ratio", "-", MF_NOISE_MEASURED,
                                                MF_MEASURE_MAX + 1 }, 0 },
            { "UNMEASURED with noise 7", { "kit.g2.a", 5, "ratio", "-", MF_NOISE_UNMEASURED, 7 }, 0 },
            { "state 3 (no such state)", { "kit.g2.a", 5, "ratio", "-", 3, 0 }, 0 },
            { "MEASURED 0", { "kit.g2.a", 5, "ratio", "-", MF_NOISE_MEASURED, 0 }, 1 },
            { "MEASURED MF_MEASURE_MAX", { "kit.g2.a", 5, "ratio", "-", MF_NOISE_MEASURED,
                                           MF_MEASURE_MAX }, 1 },
            { "UNMEASURED 0", { "kit.g2.a", 5, "ratio", "-", MF_NOISE_UNMEASURED, 0 }, 1 },
        };
        for (size_t i = 0; i < sizeof nc / sizeof nc[0]; i++) {
            mf_measures ms = { "g2-set", 1, "0000000000000000", "idk", "synthetic", 0, 1, &nc[i].row };
            mf_art *art = g2_art_begin(&g_arena, "g2m", 0, &ms, NULL);
            const char *e = mf_art_error(art);
            int refused = e && *e;
            api_result(refused != nc[i].ok, "measure noise %s: %s (\"%s\")", nc[i].name,
                       nc[i].ok ? "accepted expected" : "refusal expected", e ? e : "");
        }
    }
    /* an analysis object's kinds (SEAM-2): every kind STATES its presence, so
     * a zero-initialized mf_akind (UNSTATED) and a state 3 are refused at
     * mf_art_begin; PRESENT and ABSENT are accepted */
    {
        static const uint32_t rates[256] = { 1 };
        struct { const char *name; mf_akind k; int ok; } ac[] = {
            { "zero-initialized (UNSTATED)", { "byte-rate", 1, 0, 0, NULL }, 0 },
            { "state 3 (no such state)", { "byte-rate", 1, 3, 0, NULL }, 0 },
            { "ABSENT", { "byte-rate", 1, MF_KIND_ABSENT, 0, NULL }, 1 },
            { "PRESENT", { "byte-rate", 1, MF_KIND_PRESENT, 1, rates }, 1 },
        };
        for (size_t i = 0; i < sizeof ac / sizeof ac[0]; i++) {
            mf_analysis an = { MF_ANALYSIS_LIST_V, 1, &ac[i].k };
            mf_art *art = g2_art_begin(&g_arena, "g2k", 0, NULL, &an);
            const char *e = mf_art_error(art);
            int refused = e && *e;
            api_result(refused != ac[i].ok, "analysis kind %s: %s (\"%s\")", ac[i].name,
                       ac[i].ok ? "accepted expected" : "refusal expected", e ? e : "");
        }
    }
    /* the option registry: empty at R4a; NULL and "" valid; unknown names refused */
    {
        size_t n = 99;
        const mf_option *op = mf_options(&n);
        (void)op;
        char err[256];
        struct { const char *s; int ok; } oc[] = {
            { NULL, 1 }, { "", 1 }, { "no-g2-not-a-row", 0 }, { "g2-not-a-row", 0 },
        };
        for (size_t i = 0; i < sizeof oc / sizeof oc[0]; i++) {
            err[0] = 0;
            int rc = mf_opts_check(oc[i].s, err, sizeof err);
            int pass = oc[i].ok ? rc == 0 : (rc == -1 && err[0]);
            if (pass) n_api_pass++; else n_api_fail++;
            fprintf(g_res, "%s api opts_check(%s) rc=%d err=\"%s\"\n", pass ? "PASS" : "FAIL",
                    oc[i].s ? oc[i].s : "NULL", rc, err);
        }
        /* every registry row's own spellings must be accepted: no-NAME for
         * all, bare NAME for PAIR rows (vacuous while the registry is empty;
         * the row count is reported so that emptiness is visible) */
        for (size_t i = 0; i < n; i++) {
            char sp[160];
            snprintf(sp, sizeof sp, "no-%s", op[i].name);
            int rc = mf_opts_check(sp, err, sizeof err);
            if (rc == 0) n_api_pass++; else { n_api_fail++; fprintf(g_res, "FAIL api opts_check(%s) refused a registry row\n", sp); }
        }
        fprintf(g_res, "INFO option registry rows: %zu\n", n);
    }
    /* the kit's own declared vocabulary, held against it: every (op,
     * handoff, term kinds) mf_vocab_has() says it does NOT render must be
     * refused in every form, never rendered */
    {
        static const uint8_t runx[] = "xy";
        static mf_pred vp[2];
        for (int op = 0; op < 4; op++)
            for (int hh = 0; hh < 6; hh++)
                for (uint32_t tk = 1; tk < 4; tk++) {
                    if (mf_vocab_has(to_mf_op(op), to_mf_h(hh), tk)) continue;
                    for (int f = 0; f < 3; f++) {
                        mf_site s = s0;
                        mf_hooks h = h0;
                        s.op = to_mf_op(op);
                        s.handoff = to_mf_h(hh);
                        s.form = to_mf_form(f);
                        s.pred.nterm = 0;
                        if (tk & MF_TK_SET) s.pred.term[s.pred.nterm++] = s0.pred.term[0];
                        if (tk & MF_TK_RUN) {
                            mf_term *t = &s.pred.term[s.pred.nterm++];
                            memset(t, 0, sizeof *t);
                            t->kind = MF_T_RUN;
                            t->run = runx;
                            t->run_len = 2;
                            t->ppm_hi = MF_PPM_FULL;
                        }
                        if (op == G2_OP_ALL) {
                            vp[0] = s.pred;
                            vp[1] = s.pred;
                            s.npred = 2;
                            s.preds = vp;
                            if (hh == G2_H_RETURN || hh == G2_H_ASSIGN) s.ret_pred = 0;
                        }
                        h.on_cand = h_on_cand;
                        char name[96];
                        snprintf(name, sizeof name, "vocab-absent %s tk=%u",
                                 combo_label(op, hh, f), tk);
                        refuse_case(name, &s, &h, 0);
                    }
                }
    }
    free_site(&g);
}

/* ---- main --------------------------------------------------------------------- */

static void flush_batch(const char *outdir, int bi, mf_art *art, batchbuf *B, FILE *all)
{
    buf helpers = { 0 }, stamps = { 0 };
    sinku uh = { &helpers, 0, 0, 0 }, us = { &stamps, 0, 0, 0 };
    mf_sink sh = mk_sink(&uh), ss = mk_sink(&us);
    if (mf_flush_helpers(art, &sh)) {
        n_api_fail++;
        fprintf(g_res, "FAIL api batch %d mf_flush_helpers: %s\n", bi, mf_art_error(art));
    } else n_api_pass++;
    uint32_t inc = mf_includes(art);
    if (mf_stamps(art, &ss)) {
        n_api_fail++;
        fprintf(g_res, "FAIL api batch %d mf_stamps: %s\n", bi, mf_art_error(art));
    } else n_api_pass++;
    if (mf_art_end(art, NULL)) {
        n_api_fail++;
        fprintf(g_res, "FAIL api batch %d mf_art_end: %s\n", bi, mf_art_error(art));
    } else n_api_pass++;

    char path[1024];
    snprintf(path, sizeof path, "%s/batch_%03d.c", outdir, bi);
    FILE *f = fopen(path, "w");
    if (!f) { perror(path); exit(2); }
    fprintf(f, "/* generated by g2_gen: batch %d, %d sites, pending %d */\n", bi, B->nsite, B->npend);
    fputs("#include <stddef.h>\n#include <stdint.h>\n", f);
    /* every header the art's text needs, by the kit's spelling, at file
       scope (an odd batch's levels' among them; no region here: its target
       is the host's default, whose needs are its family's baseline) */
    for (uint32_t bit = 1; bit; bit <<= 1) {
        if (!(inc & bit)) continue;
        const char *line = mf_include_c(bit);
        if (!line) {
            n_api_fail++;
            fprintf(g_res, "FAIL api batch %d mf_includes: bit 0x%x has no spelling\n", bi,
                    (unsigned)bit);
        } else fputs(line, f);
    }
    fputs("#include \"g2.h\"\n\n", f);
    if (stamps.p) fputs(stamps.p, f);
    if (B->tables.p) fputs(B->tables.p, f);
    if (B->desc.p) fputs(B->desc.p, f);
    if (helpers.p) fputs(helpers.p, f);
    if (B->defs.p) fputs(B->defs.p, f);
    if (B->fns.p) fputs(B->fns.p, f);
    fprintf(f, "const g2_site g2_batch_%03d[] = {\n%s    { 0 }\n};\n", bi, B->reg.p ? B->reg.p : "");
    fprintf(f, "const size_t g2_batch_%03d_n = %d;\n", bi, B->nsite);
    fclose(f);
    if (g_batch_tag) fprintf(g_res, "PFBATCH batch_%03d cell=%d\n", bi, g_batch_tag);
    fprintf(all, "extern const g2_site g2_batch_%03d[]; extern const size_t g2_batch_%03d_n;\n", bi, bi);
    free(helpers.p); free(stamps.p);
    bclear(&B->tables); bclear(&B->desc); bclear(&B->defs); bclear(&B->fns); bclear(&B->reg);
    B->nsite = 0;
    B->npend = 0;
}

/* ---- batches ------------------------------------------------------------------- */

static mf_art *g_art;
static batchbuf g_B;
static int g_bi, g_batchsz, g_nsites;
static FILE *g_all;
static const char *g_outdir;
static int64_t g_force_denies = -1;   /* lane g2x: >= 0 pins every batch's denies */

static void open_batch(void)
{
    /* the prefix outlives the art: the kit keeps the pointer (lane g2x's N2:
     * memfn.h names no lifetime for it; Q-G2-7 covers only hook-returned
     * strings), so it is heap-held and never freed */
    char *px = malloc(16);
    if (!px) { perror("malloc"); exit(2); }
    snprintf(px, 16, "g2b%d", g_bi);
    g_batch_denies = g_force_denies >= 0 ? (uint64_t)g_force_denies
                   : g_bi % 3 == 2 ? MF_D_RUN_OVERLAP : 0;
    g_art = mf_art_begin(&g_arena, px, g_batch_denies, NULL, NULL);
    /* an odd batch is SIMD-on: its art states the host's default target
       (unit U2; the portable one on a host with no family row); an even
       batch states the portable target */
    const char *ht = mf_host_defaults();
    if (g_art && mf_art_target(g_art, g_bi & 1 ? mf_target_parse(ht, strlen(ht), NULL, 0)
                                               : mf_portable_target())) {
        fprintf(stderr, "g2: %s\n", mf_art_error(g_art));
        exit(2);
    }
}

/* render g into the current batch; a full batch is flushed and the next one
 * opened (denies: the original rotation, or the forced value) */
static void next_site(gsite *g)
{
    render(g_art, g, &g_B);
    free_site(g);
    g_nsites++;
    if (g_B.nsite >= g_batchsz) {
        flush_batch(g_outdir, g_bi, g_art, &g_B, g_all);
        g_bi++;
        open_batch();
    }
}

/* close the current batch and open one whose art carries exactly `denies`
 * (RULED Q-M1b-1: a site's denies must be its art's) */
static void force_batch(uint64_t denies)
{
    if (g_B.nsite) { flush_batch(g_outdir, g_bi, g_art, &g_B, g_all); g_bi++; }
    else mf_art_end(g_art, NULL);
    g_force_denies = (int64_t)denies;
    open_batch();
}

/* ---- PENDING-ENFORCE: the queue ----------------------------------------------- *
 * A PENDING site renders in a batch of PENDING sites only (grouped by class,
 * family and denies), so a rendering that does not compile (F1) costs its
 * own batch and never a hard site. run_g2.sh reads the batch header's
 * "pending N" to tell the two apart. */
static gsite *pq;
static int npq, cappq;

/* a FUNC site whose own name (site.pred.fn_ref, K-1) is UNSTATED (0): its
 * contract outcome is a refusal naming `fn_ref` (R1). Mirrors fill_site /
 * to_mf_pred exactly (a generator-side fact, not a kit call) */
static int fn_ref_unstated(const gsite *g)
{
    if (g->d.form != G2_FORM_FUNC) return 0;
    int np = g->d.op == G2_OP_ALL ? g->d.npred : 1;
    int any = 0;
    for (int p = 0; p < np; p++)
        any |= (g->plan_explicit ? g->fnr[p] : g->fn_ref_on ? (uint32_t)(p + 1) : 0) != 0;
    if (g->d.op == G2_OP_ALL) return !(g->site_fnr || any);
    return !any;
}

static int pend_class(const gsite *g)
{
    if (fn_ref_unstated(g)) return G2_PEND_FNREF;
    /* an unstated `miss` decides the outcome first: only a refusal naming
     * `miss` serves it, whatever the hook text */
    /* PF cell 1 (a leaving on_miss that reads no result) does not use `miss`: it
     * is a wildcard there, so an unstated one is an EDGE (rendered, or refused
     * naming `miss`), not the miss-unstated class */
    if (g->d.miss_mode == 5 && (g->d.handoff == G2_H_RETURN || g->d.handoff == G2_H_ASSIGN) &&
        !(g->d.pfcell == 1 && g->d.leaves && (g->on_miss_mode == 3 || g->on_miss_mode == 5)) &&
        /* lane g2m4: MLINE (integration.md 15.7 [R-7]) sends NO `miss`: its on_miss leaves
         * and reads no result, so `miss` is a wildcard there, as in PF cell 1 */
        !(g->d.fam == G2_FAM_MLINE && g->d.leaves && g->d.handoff == G2_H_ASSIGN))
        return G2_PEND_MISS;
    if (g->d.loopx) return G2_PEND_LOOPX;     /* Q-R7-3: rendered by a non-generic row, or refused naming on_miss */
    if (pf_edge_mask(g)) return G2_PEND_EDGE;
    if (g->d.fam != G2_FAM_BASE && !g->generic_seed && g->d.hook_style != 0) return G2_PEND_HOOK;
    /* lane g2m6: a strided site's cursor spelled as anything but a bare identifier is the same class */
    if (g->d.fam == G2_FAM_STRIDE && g->st_cur != 0) return G2_PEND_HOOK;
    return G2_PEND_NONE;
}

static void emit_site(gsite *g)
{
    /* lane g2m6, W2 12-16 run only the mutated strided sites: the others need not be rendered or compiled */
    if (g_mutate >= 12 && !st_is_mutated(g)) { free_site(g); return; }
    g->d.pfedge = (uint8_t)(g->d.pfcell ? pf_edge_first(g) : 0);
    g->d.pend = (uint8_t)pend_class(g);
    if (g_mutate >= 12 && g->d.pend) { free_site(g); return; }        /* the witnesses judge the hard population only */
    if (!g->d.pend) { next_site(g); return; }
    g->pdeny = g_batch_denies;
    if (npq == cappq) {
        cappq = cappq ? cappq * 2 : 1024;
        pq = realloc(pq, (size_t)cappq * sizeof *pq);
        if (!pq) { perror("realloc"); exit(2); }
    }
    pq[npq++] = *g;           /* ownership of the site's arrays moves */
}

static void flush_pending(void)
{
    for (int cls = 1; cls < G2_NPEND; cls++)
        for (int fam = 0; fam < G2_NFAM; fam++)
            for (int dn = 0; dn < 2; dn++) {
                int any = 0;
                for (int i = 0; i < npq; i++) {
                    gsite *g = &pq[i];
                    if (g->d.pend != cls || g->d.fam != fam || (g->pdeny != 0) != dn) continue;
                    if (!any) { force_batch(dn ? MF_D_RUN_OVERLAP : 0); any = 1; }
                    next_site(g);
                }
            }
    free(pq);
    pq = NULL;
    npq = cappq = 0;
}

/* ---- lane g2x: the site shapes pcrec sends (integration.md §15) --------------- */

static int ci_of(int op, int h, int form)
{
    for (int c = 0; c < NCOMBO; c++)
        if (COMBOS[c].op == op && COMBOS[c].h == h && COMBOS[c].form == form) return c;
    fprintf(stderr, "g2_gen: no combination %d/%d/%d\n", op, h, form);
    exit(2);
}

/* the hook-text style of the family pass (0 plain identifiers, pcrec's own;
 * 1 counted, 2 a conditional expression: memfn.h's hooks are "side-effect-
 * free C expressions", not identifiers), and its sampling stride */
static int g_fam_style, g_fam_stride = 1, g_fam_ctr;
/* where a finished family site goes: the batch (fam_emit), or the semantic
 * differential's seed capture */
static void fam_emit(gsite *g);
static void (*g_fam_out)(gsite *) = fam_emit;

/* the common frame of a family site: pcrec's facts as §15 lists them. No
 * floor (§15.1-§15.6 name none: the hook is NULL, "0", and the driver passes
 * fl 0), forward, end_back 0, SIMD off (no target stated, unit U2;
 * §R4.3.1), explicit plan/fn_ref per predicate */
static void fam_site(gsite *g, int op, int h, int form, int fam)
{
    base_site(g, ci_of(op, h, form));
    g->d.hook_style = (uint8_t)g_fam_style;
    g->d.fam = (uint8_t)fam;
    g->floor_null = 1;
    g->policy_simd = 0;
    g->plan_explicit = 1;
}

/* a family site into the batch; a style pass keeps every g_fam_stride-th */
static void fam_emit(gsite *g)
{
    if (g_fam_stride > 1 && g_fam_ctr++ % g_fam_stride) { free_site(g); return; }
    /* the style passes test hook TEXT: their `miss` is always stated */
    if (g->d.hook_style && g->d.miss_mode == 5) g->d.miss_mode = 6;
    emit_site(g);
}

/* fix what finish_site drew at random to the family's shape */
static void fam_finish(gsite *g, int empty, int miss_mode)
{
    finish_site(g, 0);
    g2_site *d = &g->d;
    d->reverse = 0;
    d->end_back = 0;
    d->empty = (uint8_t)empty;
    d->miss_mode = (uint8_t)miss_mode;
    if (d->handoff == G2_H_ASSIGN) g->result_decl = empty != G2_EMPTY_NOP && rn(4) != 0;
    if (empty != G2_EMPTY_EXCLUDED) d->span_lo = 0;
    d->leaves = 0;
}

/* on_miss_leaves (memfn.h, Q-G2-18) and an on_miss text that honours it:
 * 1 only with a text that leaves (goto, return; mode 3 also reads no
 * result, for §15.5's composite ASSIGN) */
static void fam_leaves(gsite *g, int leaves)
{
    g2_site *d = &g->d;
    d->leaves = (uint8_t)leaves;
    if (leaves) g->on_miss_mode = (uint8_t)(d->op == G2_OP_ALL && d->handoff == G2_H_ASSIGN ? 3 : 1 + rn(2));
    else if (g->on_miss_mode == 3) g->on_miss_mode = 0;
}

/* a case-folded run (pcrec's req-run-fold, §14.10 bit 44: the run pcrec
 * sends masked): letters as their upper case under mask 0xDF, every other
 * byte exact */
static void gen_run_fold(uint8_t *run, uint8_t *mask, uint32_t len)
{
    for (uint32_t j = 0; j < len; j++) {
        unsigned r = rn(10);
        uint8_t b = r < 7 ? (uint8_t)('a' + rn(26)) : r < 9 ? (uint8_t)('0' + rn(10))
                  : (uint8_t)" @._-"[rn(5)];
        int letter = (b | 0x20) >= 'a' && (b | 0x20) <= 'z';
        mask[j] = letter ? 0xDF : 0xFF;
        run[j] = (uint8_t)(b & mask[j]);
    }
}

/* a RUN term: mode 0 exact (mask NULL), 1 case-folded, 2 random 1-2 free
 * bits per byte, 3 one byte unsatisfiable (Q-G2-13) */
static void fam_run(gsite *g, int p, int t, int off, uint32_t len, int mode, int need)
{
    g2_term *T = &g->preds[p].t[t];
    memset(T, 0, sizeof *T);
    T->kind = G2_T_RUN;
    T->off = off;
    T->need = (uint8_t)need;
    T->len = len;
    if (mode == 1) gen_run_fold(g->rb[p][t], g->mb[p][t], len);
    else gen_run(g->rb[p][t], g->mb[p][t], len, mode == 0 ? 0 : 1 + (int)rn(2), mode == 3);
    T->run = g->rb[p][t];
    T->mask = mode == 0 ? NULL : g->mb[p][t];
}

/* a SET term, mostly pcrec's: a singleton, a case pair, a small set, a
 * range, a word class (gen_set's kinds) */
static void fam_set(gsite *g, int p, int t, int off, int need)
{
    static const int kinds[] = { 1, 1, 1, 2, 3, 4, 4, 5, 6, 11, 7 };
    gen_term(g, p, t, G2_T_SET, off, 0, -1, need, kinds[rn(sizeof kinds / sizeof kinds[0])], 0);
}

/* a predicate of pcrec's OFS/PRE shape (§15.1, §14.6's _Static_assert: up
 * to four SET terms, the k-set's offsets, plus the run term; now and then a
 * second run): offsets 0..~40 in ascending order, laid out without
 * overlap; run lengths 1..48, exact, folded or masked. plan_hint takes
 * every term index and MF_NO_PRED in turn (rot), plan_pos a position
 * inside the run it names (§14.9). A SET term other than the planned one is
 * now and then OPTIONAL (§14.5: prefix_k's verify offsets). */
static void gen_pcrec_pred(gsite *g, int p, unsigned rot)
{
    int nset = (int)rn(5), nrun = (nset == 0 || rn(4)) ? 1 : 0;
    if (nrun && nset < 4 && rn(12) == 0) nrun = 2;
    int nterm = nset + nrun;
    int kinds[G2_MAXT];
    for (int t = 0; t < nterm; t++) kinds[t] = t < nset ? G2_T_SET : G2_T_RUN;
    for (int t = nterm - 1; t > 0; t--) { int k = (int)rn((unsigned)t + 1), x = kinds[t]; kinds[t] = kinds[k]; kinds[k] = x; }
    g2_pred *P = &g->preds[p];
    P->nterm = (uint8_t)nterm;
    P->need = G2_REQ;
    int off = rn(3) ? 0 : (int)rn(12);
    for (int t = 0; t < nterm; t++) {
        if (kinds[t] == G2_T_SET) {
            fam_set(g, p, t, off, G2_REQ);
            off += 1 + (int)(rn(3) ? rn(3) : rn(10));
        } else {
            uint32_t len = rn(3) ? 1 + rn(16) : 1 + rn(48);
            int mode = rn(10) < 6 ? 0 : rn(4) ? 1 : 2;
            fam_run(g, p, t, off, len, mode, G2_REQ);
            off += (int)len + (int)(rn(3) ? rn(3) : rn(8));
        }
    }
    int ph = (int)(rot % (unsigned)(nterm + 1));
    g->php[p] = ph == nterm ? MF_NO_PRED : (uint8_t)ph;
    g->ppp[p] = 0;
    if (ph < nterm && P->t[ph].kind == G2_T_RUN) g->ppp[p] = (uint16_t)rn(P->t[ph].len);
    for (int t = 0; t < nterm; t++)
        if (t != ph && P->t[t].kind == G2_T_SET && rn(6) == 0) P->t[t].need = G2_OPT;
}

/* item 4: the ways a RETURN/ASSIGN site may state `miss`, in rotation: the
 * `n` hook's own text (6), the MF_MISS_N token (4), NULL (5: UNSTATED, a
 * PENDING-ENFORCE case), another value (1, 2) */
static int miss_rot(unsigned k)
{
    static const int m[] = { 6, 4, 6, 5, 1, 4, 6, 2 };
    return m[k % 8];
}

/* §15.1/§15.2: the offset-skip block. FUNC/FIND/RETURN, empty MISS (its
 * loop guard fails: `return n`; now and then EXCLUDED), a fn_ref and the
 * fn_name hook, no floor; use DISCARD or POSITION (§14.5, per instance) */
static void gen_fam_ofs(int count, unsigned *rot)
{
    gsite g;
    for (int k = 0; k < count; k++) {
        fam_site(&g, G2_OP_FIND, G2_H_RETURN, G2_FORM_FUNC, G2_FAM_OFS);
        alloc_preds(&g, 1);
        gen_pcrec_pred(&g, 0, (*rot)++);
        g.fnr[0] = 1;
        g.table_ref_on = rn(4) != 0;
        cap_opt(&g);
        fam_finish(&g, rn(8) ? G2_EMPTY_MISS : G2_EMPTY_EXCLUDED, miss_rot((unsigned)k));
        g_fam_out(&g);
    }
}

/* §15.1 over one RUN term: every length 1..40 at every offset 0..7 (each
 * alignment mod 8), exact and case-folded; random masks at one offset per
 * length; sparse deeper offsets to 40. plan_pos walks the run */
static void gen_fam_ofsrun(unsigned *rot)
{
    gsite g;
    for (uint32_t len = 1; len <= 40; len++)
        for (int off = 0; off <= 8; off++)
            for (int mode = 0; mode <= 2; mode++) {
                if (off == 8 ? mode != 2 : mode == 2) continue;  /* masked: one offset */
                fam_site(&g, G2_OP_FIND, G2_H_RETURN, G2_FORM_FUNC, G2_FAM_OFSRUN);
                alloc_preds(&g, 1);
                g.preds[0].nterm = 1;
                g.preds[0].need = G2_REQ;
                fam_run(&g, 0, 0, off == 8 ? (int)(len % 8) : off, len, mode, G2_REQ);
                g.php[0] = 0;
                g.ppp[0] = (uint16_t)((*rot)++ % len);
                g.fnr[0] = 1;
                fam_finish(&g, G2_EMPTY_MISS, miss_rot(len + (uint32_t)off));
                g_fam_out(&g);
            }
    static const uint32_t lens[] = { 1, 2, 3, 4, 7, 8, 9, 15, 16, 17, 24, 33, 40 };
    static const int offs[] = { 9, 13, 16, 21, 24, 31, 40 };
    for (size_t i = 0; i < sizeof lens / sizeof lens[0]; i++)
        for (size_t j = 0; j < sizeof offs / sizeof offs[0]; j++) {
            fam_site(&g, G2_OP_FIND, G2_H_RETURN, G2_FORM_FUNC, G2_FAM_OFSRUN);
            alloc_preds(&g, 1);
            g.preds[0].nterm = 1;
            g.preds[0].need = G2_REQ;
            fam_run(&g, 0, 0, offs[j], lens[i], (int)((i + j) % 2), G2_REQ);
            g.php[0] = 0;
            g.ppp[0] = (uint16_t)((*rot)++ % lens[i]);
            g.fnr[0] = 1;
            fam_finish(&g, G2_EMPTY_MISS, (i + j) % 2 ? 6 : 4);
            g_fam_out(&g);
        }
}

/* the same predicates as STMT sites (§15.3's ON_MISS line, §15.5's ASSIGN
 * line): on_miss_leaves at both values; empty MISS (pcrec's), now and then
 * NOP or EXCLUDED */
static void stmt_one(int k, unsigned *rot)
{
    gsite g;
    {
        int h = k % 2 ? G2_H_ON_MISS : G2_H_ASSIGN;
        fam_site(&g, G2_OP_FIND, h, G2_FORM_STMT, G2_FAM_STMT);
        alloc_preds(&g, 1);
        gen_pcrec_pred(&g, 0, (*rot)++);
        g.fnr[0] = rn(2);
        g.table_ref_on = rn(4) != 0;
        cap_opt(&g);
        unsigned e = rn(8);
        /* ON_MISS writes no miss value: its `miss` is NULL now and then,
         * a wildcard the site must render without */
        fam_finish(&g, e < 6 ? G2_EMPTY_MISS : e == 6 ? G2_EMPTY_NOP : G2_EMPTY_EXCLUDED,
                   h == G2_H_ASSIGN ? miss_rot((unsigned)k / 2) : (k / 2) % 3 == 1 ? 5 : 4);
        fam_leaves(&g, (k / 2) % 2);
        g_fam_out(&g);
    }
}
static void gen_fam_stmt(int count, unsigned *rot) { for (int k = 0; k < count; k++) stmt_one(k, rot); }
/* one STMT site: ON_MISS (onmiss 1) or ASSIGN, for the semantic seeds */
static void gen_fam_stmt_one(int onmiss, unsigned *rot) { stmt_one(onmiss + 2 * (int)rn(4), rot); }

/* one §15.1 single-RUN site and one §15.6 VMRUN site, for the seeds */
static void gen_fam_ofsrun_one(unsigned *rot)
{
    gsite g;
    uint32_t len = 1 + rn(40);
    fam_site(&g, G2_OP_FIND, G2_H_RETURN, G2_FORM_FUNC, G2_FAM_OFSRUN);
    alloc_preds(&g, 1);
    g.preds[0].nterm = 1;
    g.preds[0].need = G2_REQ;
    fam_run(&g, 0, 0, (int)rn(9), len, (int)rn(3), G2_REQ);
    g.php[0] = 0;
    g.ppp[0] = (uint16_t)((*rot)++ % len);
    g.fnr[0] = 1;
    fam_finish(&g, G2_EMPTY_MISS, 6);
    g_fam_out(&g);
}
static void gen_fam_vmrun_one(unsigned k)
{
    gsite g;
    uint32_t len = 1 + rn(40);
    fam_site(&g, G2_OP_VERIFY, G2_H_BOOL, G2_FORM_EXPR, G2_FAM_VMRUN);
    alloc_preds(&g, 1);
    g.preds[0].nterm = 1;
    g.preds[0].need = G2_REQ;
    fam_run(&g, 0, 0, (int)(k % 9), len, (int)(k % 3), G2_REQ);
    g.php[0] = MF_NO_PRED;
    g.inloop = 1;
    fam_finish(&g, G2_EMPTY_EXCLUDED, 0);
    g.d.gbc = 1;
    g.d.use = G2_USE_DISCARD;
    g_fam_out(&g);
}

/* §15.3: the one-byte pre-check. STMT/FIND/ON_MISS, one SET term at offset
 * 0 (a singleton, now and then a set through table_ref), REQUIRED, or
 * OPTIONAL as set-leads' lead on a DFA-scan route (§14.5); empty MISS, the
 * `<=` arm; on_miss_leaves at both values */
static void gen_fam_onebyte(int count)
{
    gsite g;
    for (int k = 0; k < count; k++) {
        fam_site(&g, G2_OP_FIND, G2_H_ON_MISS, G2_FORM_STMT, G2_FAM_ONEBYTE);
        alloc_preds(&g, 1);
        g.preds[0].nterm = 1;
        g.preds[0].need = G2_REQ;
        static const int kinds[] = { 1, 1, 1, 1, 2, 3, 4, 5 };
        gen_term(&g, 0, 0, G2_T_SET, 0, 0, -1, rn(4) ? G2_REQ : G2_OPT, kinds[rn(8)], 0);
        g.php[0] = rn(2) ? 0 : MF_NO_PRED;
        g.table_ref_on = rn(2);
        unsigned e = rn(6);
        fam_finish(&g, e < 4 ? G2_EMPTY_MISS : e == 4 ? G2_EMPTY_NOP : G2_EMPTY_EXCLUDED, k % 3 == 2 ? 5 : 4);
        fam_leaves(&g, k % 2);
        g_fam_out(&g);
    }
}

/* §15.5: the K82 gate, ONE composite ALL_PRESENT/STMT site. Its dense
 * preds[]: the lead (a singleton SET; the PREDICATE OPTIONAL on a DFA-scan
 * route, REQUIRED on a no-DFA route), the window RUN (REQUIRED, a fn_ref),
 * the whole RUN (REQUIRED, a fn_ref; the window is a piece of it), the set
 * rest (singleton SETs). ASSIGN iff ret_pred names the window (index 0 or
 * 1), else ON_MISS; site-level empty MISS; on_miss_leaves mostly 1 (pcrec's
 * `return 0;`), now and then 0 */
static void gate_one(int k)
{
    gsite g;
    {
        int assign = k % 3 != 2;
        fam_site(&g, G2_OP_ALL, assign ? G2_H_ASSIGN : G2_H_ON_MISS, G2_FORM_STMT, G2_FAM_GATE);
        int lead = rn(3) != 0, whole = rn(2), nrest = rn(2) ? 0 : 1 + (int)rn(8);
        alloc_preds(&g, lead + 1 + whole + nrest);
        int mode = rn(3) ? 0 : 1;
        uint32_t wl = 4 + rn(37), a = 0;
        uint32_t wlen = whole ? 1 + rn(wl < 16 ? wl : 16) : 1 + rn(24);
        int idx = 0, wi;
        if (whole) a = rn(wl - wlen + 1);
        if (lead) {
            g.preds[idx].nterm = 1;
            g.preds[idx].need = rn(2) ? G2_OPT : G2_REQ;
            gen_term(&g, idx, 0, G2_T_SET, 0, 0, -1, G2_REQ, 1, 0);
            g.php[idx] = rn(2) ? 0 : MF_NO_PRED;
            idx++;
        }
        wi = idx;
        g.preds[idx].nterm = 1;
        g.preds[idx].need = G2_REQ;
        fam_run(&g, idx, 0, 0, wlen, mode, G2_REQ);
        g.php[idx] = 0;
        g.ppp[idx] = (uint16_t)rn(wlen);
        g.fnr[idx] = (uint32_t)idx + 1;
        idx++;
        if (whole) {
            g.preds[idx].nterm = 1;
            g.preds[idx].need = G2_REQ;
            fam_run(&g, idx, 0, 0, wl, mode, G2_REQ);
            /* the window is the whole run's [a, a + wlen) */
            memcpy(g.rb[wi][0], g.rb[idx][0] + a, wlen);
            memcpy(g.mb[wi][0], g.mb[idx][0] + a, wlen);
            g.php[idx] = 0;
            g.ppp[idx] = (uint16_t)rn(wl);
            g.fnr[idx] = (uint32_t)idx + 1;
            idx++;
        }
        unsigned b = rn(256);
        for (int r = 0; r < nrest; r++, idx++) {
            g.preds[idx].nterm = 1;
            g.preds[idx].need = G2_REQ;
            gen_term(&g, idx, 0, G2_T_SET, 0, 0, -1, G2_REQ, 0, 0);
            b = (b + 1 + rn(20)) & 255;
            set_add(g.preds[idx].t[0].set, b);
            g.php[idx] = rn(2) ? 0 : MF_NO_PRED;
        }
        g.d.ret_pred = assign ? (uint8_t)wi : 0xFF;
        g.d.use = assign && rn(4) ? G2_USE_POSITION : G2_USE_DISCARD;
        fam_finish(&g, G2_EMPTY_MISS, assign ? miss_rot((unsigned)k) : 4);
        fam_leaves(&g, rn(4) != 0);
        g_fam_out(&g);
    }
}
static void gen_fam_gate(int count) { for (int k = 0; k < count; k++) gate_one(k); }

/* §15.5 + R-15 (lane r15b): the gate whose ret_pred is its LANDMARK BYTE,
 * [REQ-HANDOFF-L1]'s shape, which gate_one never makes (its ret_pred is
 * always the RUN window). STMT/ALL_PRESENT/ASSIGN, preds[0] ONE singleton SET
 * term at offset 0, REQUIRED term and predicate, ret_pred 0, empty MISS,
 * and now and then later parts the composite admits (a run with a fn_ref,
 * singleton set-rest bytes). Written from the contract (memfn.h's mf_site,
 * integration.md §14.3-§14.5) and r15scope §3.2/§5.2's list, never from the
 * kit's text: the answers are g2_ref's. Half the sites are that shape, its
 * member stepping through all 256 bytes over the two batches; the other half
 * are its boundary NEAR-MISSES, one field off (2, 3, 255 and 256 members;
 * offset 1 and -1; an OPTIONAL term or predicate; ret_pred a later part;
 * end_back 1; empty NOP, EXCLUDED, AT_N; a stated floor; a miss other than
 * n), whose answer must be right through whatever row renders them. Its own
 * random stream and id range (st_enter's idiom), so the sites before and
 * after it are the sites they were. */
#define LM_SITES 256
static uint64_t lm_rng = 0x6c616e646d61726bULL, lm_rng2 = 0x4c414e444d41524bULL;
static uint32_t lm_ids = 2000000;
static unsigned lm_member;                  /* the next hard site's byte */
static long lm_hard, lm_near[16];           /* census, printed as LMSITES */
static void landmark_one(int k)
{
    uint64_t r1 = rng_state, r2 = rng2_state;
    uint32_t id = next_id;
    rng_state = lm_rng; rng2_state = lm_rng2; next_id = lm_ids;
    gsite g;
    int hard = k % 2 == 0, v = (k / 2) % 15;
    int later = hard ? (k / 2) % 4 : 0;     /* 0, 0, a run, a set rest */
    if (later == 1) later = 0;
    int nrest = later == 3 ? 1 + (int)rn(3) : 0;
    int npred = 1 + (later == 2) + nrest + (!hard && v == 8);
    fam_site(&g, G2_OP_ALL, G2_H_ASSIGN, G2_FORM_STMT, G2_FAM_GATE);
    alloc_preds(&g, npred);
    unsigned b = hard ? lm_member++ & 255 : rn(256);
    g.preds[0].nterm = 1;
    g.preds[0].need = G2_REQ;
    gen_term(&g, 0, 0, G2_T_SET, 0, 0, -1, G2_REQ, 0, 0);
    set_add(g.preds[0].t[0].set, b);
    g.php[0] = rn(2) ? 0 : MF_NO_PRED;
    int idx = 1;
    if (later == 2) {                       /* a run part after the landmark */
        uint32_t wlen = 1 + rn(24);
        g.preds[idx].nterm = 1;
        g.preds[idx].need = G2_REQ;
        fam_run(&g, idx, 0, 0, wlen, rn(3) ? 0 : 1, G2_REQ);
        g.php[idx] = 0;
        g.ppp[idx] = (uint16_t)rn(wlen);
        g.fnr[idx] = (uint32_t)idx + 1;
        idx++;
    }
    for (int r = 0; r < nrest; r++, idx++) {   /* the set rest */
        g.preds[idx].nterm = 1;
        g.preds[idx].need = G2_REQ;
        gen_term(&g, idx, 0, G2_T_SET, 0, 0, -1, G2_REQ, 0, 0);
        set_add(g.preds[idx].t[0].set, (b + 1 + rn(255)) & 255);
        g.php[idx] = rn(2) ? 0 : MF_NO_PRED;
    }
    g.d.ret_pred = 0;
    g.d.use = G2_USE_POSITION;
    static const int nmiss[3] = { 4, 6, 0 };   /* n, three ways: the token, the hook's text, "n" */
    fam_finish(&g, G2_EMPTY_MISS, nmiss[rn(3)]);
    fam_leaves(&g, rn(4) != 0);
    if (hard) lm_hard++;
    else {
        lm_near[v]++;
        g2_term *T = &g.preds[0].t[0];
        static const int wide[4] = { 2, 3, 255, 256 };
        switch (v) {
        case 0: case 1: case 2: case 3:     /* more members than one */
            while (set_count(T->set) < wide[v]) set_add(T->set, rn(256));
            break;
        case 4: T->off = 1; break;
        case 5: T->off = -1; break;
        case 6: T->need = G2_OPT; break;
        case 7: g.preds[0].need = G2_OPT; break;
        case 8:                             /* ret_pred a later byte of the rest */
            g.preds[npred - 1].nterm = 1;
            g.preds[npred - 1].need = G2_REQ;
            gen_term(&g, npred - 1, 0, G2_T_SET, 0, 0, -1, G2_REQ, 0, 0);
            set_add(g.preds[npred - 1].t[0].set, (b + 1 + rn(255)) & 255);
            g.d.ret_pred = (uint8_t)(npred - 1);
            break;
        case 9: g.d.end_back = 1; break;
        case 10: g.d.empty = G2_EMPTY_NOP; g.result_decl = 0; break;
        case 11: g.d.empty = G2_EMPTY_EXCLUDED; g.d.span_lo = 1; break;
        case 12: g.d.empty = G2_EMPTY_AT_N; break;
        case 13: g.floor_null = 0; break;   /* a stated floor */
        default: g.d.miss_mode = 1; break;  /* a miss other than n */
        }
    }
    g_fam_out(&g);
    lm_rng = rng_state; lm_rng2 = rng2_state; lm_ids = next_id;
    rng_state = r1; rng2_state = r2; next_id = id;
}
static void gen_fam_landmark(int count) { for (int k = 0; k < count; k++) landmark_one(k); }

/* §15.4: N4's set rest. STMT/ALL_PRESENT/ON_MISS, one singleton SET
 * predicate per member, ascending, ALL REQUIRED; empty EXCLUDED (now and
 * then MISS, the composite's); on_miss_leaves at both values */
static void gen_fam_setrest(int count)
{
    gsite g;
    for (int k = 0; k < count; k++) {
        fam_site(&g, G2_OP_ALL, G2_H_ON_MISS, G2_FORM_STMT, G2_FAM_SETREST);
        int np = 1 + (int)(k % 4 == 0 ? rn(64) : rn(12));
        alloc_preds(&g, np);
        unsigned b = rn(64);
        for (int p = 0; p < np; p++) {
            g.preds[p].nterm = 1;
            g.preds[p].need = G2_REQ;
            gen_term(&g, p, 0, G2_T_SET, 0, 0, -1, G2_REQ, 0, 0);
            set_add(g.preds[p].t[0].set, b & 255);
            b += 1 + rn(3);
            g.php[p] = rn(2) ? 0 : MF_NO_PRED;
        }
        fam_finish(&g, k % 5 ? G2_EMPTY_EXCLUDED : G2_EMPTY_MISS, 4);
        fam_leaves(&g, k % 2);
        g_fam_out(&g);
    }
}

/* §15.6 and §R4.8.1 item 4: the VMRUN site. VERIFY/EXPR/BOOL, one REQUIRED
 * RUN term at the node's depth (0..8: every offset alignment mod 8),
 * guard_by_caller 1, empty EXCLUDED (Q-M1b-5), use DISCARD, policy INLOOP.
 * Every length 1..40 exact at every offset; folded and masked at one
 * offset per length; an unsatisfiable byte (Q-G2-13) now and then. A BOOL
 * writes no miss value: `miss` is NULL (a wildcard) on every third site */
static void gen_fam_vmrun(void)
{
    gsite g;
    for (uint32_t len = 1; len <= 40; len++)
        for (int off = 0; off <= 10; off++) {
            int mode = off <= 8 ? 0 : off == 9 ? 1 : (len % 5 == 3 ? 3 : 2);
            fam_site(&g, G2_OP_VERIFY, G2_H_BOOL, G2_FORM_EXPR, G2_FAM_VMRUN);
            alloc_preds(&g, 1);
            g.preds[0].nterm = 1;
            g.preds[0].need = G2_REQ;
            fam_run(&g, 0, 0, off <= 8 ? off : (int)(len % 9), len, mode, G2_REQ);
            g.php[0] = MF_NO_PRED;
            g.inloop = 1;
            fam_finish(&g, G2_EMPTY_EXCLUDED, (len + (uint32_t)off) % 3 == 0 ? 5 : 0);
            g.d.gbc = 1;
            g.d.use = G2_USE_DISCARD;
            g_fam_out(&g);
        }
}


/* ---- lane g2pf: the PF site shape (integration.md 15.7 [R4g]) ------------------
 *
 * FIND / STMT / ASSIGN over ONE REQUIRED SET term at offset 0, forward, the
 * result the scan position, use POSITION. Four cells:
 *   1  a one-member set, end_back 0, empty EXCLUDED, on_miss_leaves 1 with a
 *      leaving on_miss (goto / return), any miss
 *   2  a one-member set, end_back 1, EXCLUDED, no on_miss, miss the text of
 *      `n - 1`; result = leftmost hit in [lo, n-1), else n - 1
 *   3  a multi-member set through table_ref, empty NOP, end_back 0, result the
 *      SAME text as lo (in place), miss MF_MISS_N or n's text; lo ends at the
 *      leftmost member in [lo, n) else n; nothing written on an empty range
 *      (lo >= n; lo > n is legal, Q-G2-1)
 *   4  as 3 with end_back 1 and miss the text of `n - 1`
 * Everything here draws from a stream and an id range of its own (pf_enter /
 * pf_leave), so the sites of every other family are the sites they were. */
static uint64_t pf_rng = 0x70f1c0de5eed1234ULL, pf_rng2 = 0x1badb002cafef00dULL;
static uint32_t pf_ids = 600000;
typedef struct { uint64_t r1, r2; uint32_t id; } pfsave;
static pfsave pf_enter(void)
{
    pfsave sv = { rng_state, rng2_state, next_id };
    rng_state = pf_rng; rng2_state = pf_rng2; next_id = pf_ids;
    return sv;
}
static void pf_leave(pfsave sv)
{
    pf_rng = rng_state; pf_rng2 = rng2_state; pf_ids = next_id;
    rng_state = sv.r1; rng2_state = sv.r2; next_id = sv.id;
}

static void pf_cell(gsite *g, int cell, unsigned k)
{
    fam_site(g, G2_OP_FIND, G2_H_ASSIGN, G2_FORM_STMT, G2_FAM_PF);
    g->note_null = 1;
    alloc_preds(g, 1);
    g->preds[0].nterm = 1;
    g->preds[0].need = G2_REQ;
    g->fnr[0] = 0;
    g->php[0] = rn(2) ? 0 : MF_NO_PRED;
    g->ppp[0] = 0;
    g->d.pfcell = (uint8_t)cell;
    static const int one[] = { 1, 1, 1, 1, 2, 3 };
    static const int multi[] = { 4, 5, 5, 6, 6, 7, 8, 8, 9, 10, 11, 11 };
    gen_term(g, 0, 0, G2_T_SET, 0, 0, -1, G2_REQ, cell <= 2 ? one[rn(6)] : multi[rn(12)], 0);
    if (cell >= 3) {                       /* multi-member, so table_ref is stated */
        uint8_t *st = g->preds[0].t[0].set;
        for (unsigned b = rn(256); set_count(st) < 2; b = (b + 37) & 255) set_add(st, b);
        g->table_ref_on = 1;
    }
    static const int m1[] = { 0, 4, 6, 1, 2 };
    switch (cell) {
    case 1:
        fam_finish(g, G2_EMPTY_EXCLUDED, m1[k % 5]);
        fam_leaves(g, 1);
        g->on_miss_mode = rn(2) ? 3 : 5;       /* pcrec's `return 0;` / a goto: neither reads the result */
        g->result_decl = 0;
        break;
    case 2:
        fam_finish(g, G2_EMPTY_EXCLUDED, 3);
        g->d.end_back = 1;
        g->d.miss_mode = 3;
        g->result_decl = 0;
        g->d.leaves = 0;
        g->on_miss_mode = 0;
        g->d.noonmiss = 1;
        break;
    default:
        fam_finish(g, G2_EMPTY_NOP, cell == 3 ? (k % 2 ? 4 : 6) : 3);
        g->d.end_back = (uint8_t)(cell == 4);
        g->d.miss_mode = cell == 3 ? (uint8_t)(k % 2 ? 4 : 6) : 3;
        g->d.span_lo = 0;
        g->result_decl = 0;
        g->d.leaves = 0;
        g->on_miss_mode = 0;
        g->d.noonmiss = 1;
        g->d.inplace = 1;
        g->d.lo_over = 1;
        break;
    }
}

/* one EDGE of a cell: the base with ONE thing stated that the cell leaves
 * unstated or in another class. Which edge a site is, is decided from the
 * site (pf_edge_mask), not from here. */
static void pf_edge(gsite *g, int cell, int edge, unsigned k)
{
    pf_cell(g, cell, k);
    switch (edge) {
    case G2_PFE_MISS: {
        static const int e2[] = { 0, 1, 2 }, e3[] = { 1, 2 };
        g->d.miss_mode = (uint8_t)(cell == 3 ? e3[k % 2] : e2[k % 3]);
        break;
    }
    case G2_PFE_RESULT: g->d.inplace = 0; break;          /* result `res`, not lo */
    case G2_PFE_FLOOR:
        if (k % 2) g->floor_null = 0;                      /* floor text `fl` */
        else { g->floor_null = 1; g->floor_zero = 1; }     /* floor text "0"  */
        break;
    case G2_PFE_NOTE: g->note_null = 0; g->cmt = (uint8_t)(k % 3 == 0); break;
    case G2_PFE_DECL:
        if (cell >= 3) { g->d.inplace = 0; g->d.empty = G2_EMPTY_MISS; }
        g->result_decl = 1;
        break;
    case G2_PFE_ONMISS:
        g->d.noonmiss = 0;
        g->d.leaves = (uint8_t)(k % 2);
        g->on_miss_mode = g->d.leaves ? (uint8_t)(1 + rn(2)) : 0;
        break;
    }
}

static void gen_fam_pf(void)
{
    gsite g;
    pfsave sv = pf_enter();
    /* the base cells, each in a batch of its own (MEMFN_LIBC is judged per
     * batch, so per cell) */
    for (int cell = 1; cell <= 4; cell++) {
        force_batch(0);
        g_batch_tag = cell;
        for (unsigned k = 0; k < 60; k++) { pf_cell(&g, cell, k); emit_site(&g); }
    }
    /* the table that disagrees with the set (cells 3 and 4): undefined */
    force_batch(0);
    g_batch_tag = 5;
    for (unsigned k = 0; k < 48; k++) { pf_cell(&g, 3 + (int)(k % 2), k); g.d.tabbad = 1; emit_site(&g); }
    force_batch(0);
    g_batch_tag = 0;
    /* the edges (queued: rendered or refused naming the field) */
    for (unsigned k = 0; k < 12; k++) {
        pf_edge(&g, 2, G2_PFE_MISS, k); emit_site(&g);
        pf_edge(&g, 3, G2_PFE_MISS, k); emit_site(&g);
        pf_edge(&g, 4, G2_PFE_MISS, k); emit_site(&g);
    }
    for (unsigned k = 0; k < 16; k++) {
        pf_edge(&g, 3, G2_PFE_RESULT, k); emit_site(&g);
        pf_edge(&g, 4, G2_PFE_RESULT, k); emit_site(&g);
        for (int cell = 2; cell <= 4; cell++) {
            pf_edge(&g, cell, G2_PFE_FLOOR, k); emit_site(&g);
            pf_edge(&g, cell, G2_PFE_NOTE, k); emit_site(&g);
            pf_edge(&g, cell, G2_PFE_ONMISS, k); emit_site(&g);
        }
        pf_edge(&g, 2, G2_PFE_DECL, k); emit_site(&g);
        pf_edge(&g, 1, G2_PFE_DECL, k); emit_site(&g);
    }
    for (unsigned k = 0; k < 12; k++) {
        pf_edge(&g, 3, G2_PFE_DECL, k); emit_site(&g);
        pf_edge(&g, 4, G2_PFE_DECL, k); emit_site(&g);
    }
    pf_leave(sv);
}

/* ---- lane g2m4: the MLINE shape (integration.md 15.7 [R-7], MF_SITE_ABI 6) ----
 *
 * The site pcrec sends for the `(?m)^` skip (M4): STMT / FIND / ASSIGN, ONE
 * REQUIRED one-byte SET term at offset -1, forward, end_back 0, empty AT_N
 * (lo <= n and a non-NULL subject are proven, Q-R7-2), `floor` the SAME text as
 * `lo`, a LEAVING on_miss (on_miss_leaves 1: goto / return, or exactly
 * `break;` = LOOP_EXIT, Q-R7-3), no `miss`, no result_decl, no note. The
 * range is the READ-BOUNDED one (Q-R7-1): a hit may be the candidate n.
 *
 * Variants (each a counted population): the base cell with a goto / return
 * on_miss (hard: it must render, and answer); the same with `break;`
 * (class loop-exit: rendered by a non-generic row and run inside G2's loop, or
 * refused naming on_miss); and one thing changed each: a stated miss, offset
 * -2, end_back 1, reverse, no floor, a result_decl, a note, on_miss_leaves 0,
 * a multi-member set, a 2-byte run at -2, and the other empty outcomes. They
 * draw from a stream and an id range of their own (ml_enter / ml_leave), so
 * every older family's sites are the sites they were. */
static uint64_t ml_rng = 0x6d6c696e65a11ceULL, ml_rng2 = 0x4d4c494e45badc0dULL;
static uint32_t ml_ids = 700000;
typedef struct { uint64_t r1, r2; uint32_t id; } mlsave;
static mlsave ml_enter(void)
{
    mlsave sv = { rng_state, rng2_state, next_id };
    rng_state = ml_rng; rng2_state = ml_rng2; next_id = ml_ids;
    return sv;
}
static void ml_leave(mlsave sv)
{
    ml_rng = rng_state; ml_rng2 = rng2_state; ml_ids = next_id;
    rng_state = sv.r1; rng2_state = sv.r2; next_id = sv.id;
}
enum { MLV_BASE, MLV_BREAK, MLV_MISS, MLV_MISS_BREAK, MLV_OFF2, MLV_EB1, MLV_REV, MLV_NOFLOOR,
       MLV_DECL, MLV_NOTE, MLV_LEAVES0, MLV_MULTI, MLV_RUN2, MLV_EMPTY, MLV_EMPTY_BREAK, MLV_N };

static void ml_cell(gsite *g, int v, unsigned k)
{
    static const int one[] = { 1, 1, 1, 1, 2, 3 };
    static const int multi[] = { 4, 5, 5, 6, 6, 7, 8, 8, 9, 10, 11, 11 };
    fam_site(g, G2_OP_FIND, G2_H_ASSIGN, G2_FORM_STMT, G2_FAM_MLINE);
    g->note_null = 1;
    alloc_preds(g, 1);
    g->preds[0].nterm = 1;
    g->preds[0].need = G2_REQ;
    g->fnr[0] = 0;
    g->php[0] = rn(2) ? 0 : MF_NO_PRED;
    g->ppp[0] = 0;
    if (v == MLV_RUN2) {
        gen_term(g, 0, 0, G2_T_RUN, -2, 2, (int)(k % 3) - 1, G2_REQ, 0, 0);
        g->ppp[0] = 0;
    } else if (v == MLV_MULTI) {
        gen_term(g, 0, 0, G2_T_SET, -1, 0, -1, G2_REQ, multi[rn(12)], 0);
        uint8_t *st = g->preds[0].t[0].set;
        for (unsigned b = rn(256); set_count(st) < 2; b = (b + 37) & 255) set_add(st, b);
        g->table_ref_on = 1;
    } else {
        gen_term(g, 0, 0, G2_T_SET, v == MLV_OFF2 ? -2 : -1, 0, -1, G2_REQ, one[rn(6)], 0);
    }
    static const int emp[] = { G2_EMPTY_MISS, G2_EMPTY_EXCLUDED, G2_EMPTY_NOP };
    int empty = (v == MLV_EMPTY || v == MLV_EMPTY_BREAK) ? emp[k % 3] : G2_EMPTY_AT_N;
    int brk = v == MLV_BREAK || v == MLV_MISS_BREAK || v == MLV_EMPTY_BREAK;
    int stated = v != MLV_BASE && v != MLV_BREAK;         /* pcrec's own cell states no miss */
    fam_finish(g, empty, stated ? (k % 2 ? 1 : 2) : 5);
    g2_site *d = &g->d;
    d->end_back = (uint8_t)(v == MLV_EB1);
    d->reverse = (uint8_t)(v == MLV_REV);
    d->floor_lo = (uint8_t)(v != MLV_NOFLOOR);
    g->floor_null = v == MLV_NOFLOOR;
    g->floor_zero = 0;
    g->result_decl = v == MLV_DECL;
    g->note_null = v != MLV_NOTE;
    g->cmt = (uint8_t)(v == MLV_NOTE && k % 3 == 0);
    d->span_lo = 0;
    d->span_hi = G2_UNBOUNDED;
    d->use = G2_USE_POSITION;
    d->leaves = (uint8_t)(v != MLV_LEAVES0);
    if (empty == G2_EMPTY_NOP) g->result_decl = 0;
    if (v == MLV_LEAVES0) g->on_miss_mode = 0;              /* the flag text: it falls through, miss is written first */
    else if (brk) { g->on_miss_mode = 4; d->loopx = 1; g->result_decl = 0; }
    else g->on_miss_mode = (uint8_t)(1 + rn(2));            /* goto / return: render() makes both read no result */
}

static void gen_fam_mline(void)
{
    gsite g;
    mlsave sv = ml_enter();
    static const int per[MLV_N] = { 90, 70, 30, 30, 30, 30, 20, 20, 24, 24, 24, 30, 30, 24, 24 };
    for (int pass = 0; pass < 2; pass++) {
        force_batch(pass ? MF_D_RUN_OVERLAP : 0);
        for (int v = 0; v < MLV_N; v++) {
            int cnt = per[v];
            if (pass) { if (v > MLV_BREAK) continue; cnt = 30; }     /* the denies leg: the two cells pcrec sends */
            for (int k = 0; k < cnt; k++) { ml_cell(&g, v, (unsigned)k); emit_site(&g); }
        }
    }
    ml_leave(sv);
}

/* ---- lane g2m7: the MISMATCH family and its refusals ------------------------------
 *
 * Family `mismatch` (own RNG stream and id range 800000, so every older family's
 * sites are the sites they were): STMT / MISMATCH / ON_DIFF, ONE REQUIRED REF term at
 * offset 0, empty NOP, reverse 0, end_back 0, a leaving on_miss (on_miss_leaves 1).
 * The axes: fold_kind NONE / ASCII / UCP; the fold text shape (EXPR / STMT); the map
 * variant (MMV_*) and its spelling; the result lvalue (a local size_t, `o->res`, a
 * local ptrdiff_t); on_miss a returning block or a `goto`; hook text style (0 plain;
 * 1 and 2 are the enforced class hook-nonident); the entry path; the comment gate;
 * and MF_D_RUN_OVERLAP in the second pass. */
static uint64_t mm_rng = 0x6d69736d61746368ULL, mm_rng2 = 0x4d49534d41544348ULL;
static uint32_t mm_ids = 800000;
typedef struct { uint64_t r1, r2; uint32_t id; } mmsave;
static mmsave mm_enter(void)
{
    mmsave sv = { rng_state, rng2_state, next_id };
    rng_state = mm_rng; rng2_state = mm_rng2; next_id = mm_ids;
    return sv;
}
static void mm_leave(mmsave sv)
{
    mm_rng = rng_state; mm_rng2 = rng2_state; mm_ids = next_id;
    rng_state = sv.r1; rng2_state = sv.r2; next_id = sv.id;
}

static void mm_cell(gsite *g, int kind, int shape, int var, int sp, int res, int gt, int style)
{
    base_site(g, 0);                                   /* the random frame: policy, comment gate, entry path... */
    g2_site *d = &g->d;
    d->op = G2_OP_MISM;
    d->handoff = G2_H_ON_DIFF;
    d->form = G2_FORM_STMT;
    d->empty = G2_EMPTY_NOP;
    d->fam = G2_FAM_MISM;
    d->label = strdup("MISMATCH/STMT/ON_DIFF");
    d->leaves = 1;
    d->miss_mode = 5;                                   /* no `miss`: ON_DIFF has none */
    d->ret_pred = 0xFF;
    d->use = G2_USE_POSITION;
    d->via = (uint8_t)rn(2);
    d->hook_style = (uint8_t)style;
    d->span_lo = 0;
    d->span_hi = G2_UNBOUNDED;
    d->mm_fold = (uint8_t)kind;
    d->mm_shape = (uint8_t)shape;
    d->mm_res = (uint8_t)res;
    d->mm_goto = (uint8_t)gt;
    g->floor_null = 1;
    g->floor_zero = 0;
    g->plan_explicit = 1;
    alloc_preds(g, 1);
    g->preds[0].nterm = 1;
    g->preds[0].need = G2_REQ;
    g->preds[0].t[0].kind = G2_T_REF;
    g->preds[0].t[0].need = G2_REQ;
    g->preds[0].t[0].off = 0;
    g->php[0] = MF_NO_PRED;
    g->ppp[0] = 0;
    g->fnr[0] = 0;
    g->result_decl = 0;
    g->mm_var = (uint8_t)var;
    mm_build(g->mm_tab, kind, var);
    mm_spell(g, kind, shape, var, sp);
    mm_var_sites[var]++;
    mm_nonidem_sites += !mm_idempotent(g->mm_tab);
    mm_kind_sites[kind]++;
    if (kind) mm_shape_sites[shape]++;
    mm_res_sites[res]++;
    mm_goto_sites += gt;
    mm_arith_sites += g->mm_arith;
    mm_style_sites[style]++;
    mm_sp_sites[sp]++;
}

static void gen_fam_mismatch(void)
{
    gsite g;
    mmsave sv = mm_enter();
    unsigned k = 0;
    for (int pass = 0; pass < 2; pass++) {
        force_batch(pass ? MF_D_RUN_OVERLAP : 0);
        for (int rep = 0; rep < (pass ? 1 : 2); rep++) {
            int cnt = pass ? 12 : 36;
            for (int i = 0; i < cnt; i++, k++) {                        /* fold_kind NONE: exact */
                int style = (i % 6 == 5) ? 1 + (i / 6) % 2 : 0;
                mm_cell(&g, G2_FOLD_NONE, 0, MMV_ID, 0, i % 3, (i / 3) % 2, style);
                emit_site(&g);
            }
            for (int kind = G2_FOLD_ASCII; kind <= G2_FOLD_UCP; kind++)
                for (int shape = 0; shape < 2; shape++)
                    for (int var = MMV_LOWER; var < MMV_N; var++)
                        for (int sp = 0; sp < 4; sp++) {
                            if (sp == 1 && var != MMV_LOWER && var != MMV_UPPER) continue;   /* arithmetic: lower / upper only */
                            if (pass && (var + sp + shape + rep) % 3) continue;
                            int style = k % 7 == 6 ? 1 + (int)(k / 7) % 2 : 0;
                            mm_cell(&g, kind, shape, var, sp, (int)(k % 3), (int)((k / 3) % 2), style);
                            k++;
                            emit_site(&g);
                        }
        }
    }
    mm_leave(sv);
}

/* the refusals of MISMATCH, each from the header's text. `req`: the field the
 * header names (the text must name it); `soft`: a field the text plausibly
 * names but the header does not (reported, never asserted) */
static long mm_ref_cases, mm_ref_named, mm_ref_soft_yes, mm_ref_soft_no;
static void mm_refuse(const char *name, const mf_site *s, const mf_hooks *h, const char *req, const char *soft)
{
    mf_art *art = g2_art_begin(&g_arena, "g2q", 0, NULL, NULL);
    buf body = { 0 }, file = { 0 };
    sinku ub = { &body, 0, 0, 0 }, uf = { &file, 0, 0, 0 };
    mf_sink sb = mk_sink(&ub), sf = mk_sink(&uf);
    mf_result res;
    memset(&res, 0, sizeof res);
    int rc = mf_emit(art, G2W(s), h, &sb, &sf, &res);
    const char *err = rc ? mf_art_error(art) : NULL;
    mm_ref_cases++;
    if (rc && err && *err) {
        if (req && !names_field(err, req)) {
            n_refusal_fail++;
            fprintf(g_res, "FAIL refusal mm: %s: refused (\"%s\") but the text does not name `%s`\n", name, err, req);
        } else {
            n_refusal_pass++;
            if (req) { mm_ref_named++; n_strict_pass++; }
            int sn = soft ? names_field(err, soft) : -1;
            if (sn == 1) mm_ref_soft_yes++;
            if (sn == 0) mm_ref_soft_no++;
            fprintf(g_res, "PASS refusal mm: %s: \"%s\"%s%s\n", name, err, req ? " [names the field]" : "",
                    sn == 1 ? " [names the soft field]" : sn == 0 ? " [soft field not named]" : "");
        }
    } else {
        n_refusal_fail++;
        fprintf(g_res, "FAIL refusal mm: %s: rc=%d err=%s; the kit returned %s\n", name, rc, err ? (*err ? err : "(empty)") : "(null)",
                rc ? "an error with no text" : "CODE for a shape the header refuses");
        if (!rc && body.p) fprintf(g_res, "  rendered: %.300s\n", body.p);
    }
    free(body.p); free(file.p);
}

static int mm_renders(const mf_site *s, const mf_hooks *h, const char *what)
{
    mf_art *art = g2_art_begin(&g_arena, "g2c", 0, NULL, NULL);
    buf body = { 0 }, file = { 0 };
    sinku ub = { &body, 0, 0, 0 }, uf = { &file, 0, 0, 0 };
    mf_sink sb = mk_sink(&ub), sf = mk_sink(&uf);
    mf_result res;
    memset(&res, 0, sizeof res);
    int rc = mf_emit(art, G2W(s), h, &sb, &sf, &res);
    int ok = !rc && body.n;
    if (ok) { n_refusal_pass++; fprintf(g_res, "PASS refusal-control mm: %s renders (form %s)\n", what, res.form_id); }
    else { n_refusal_fail++; fprintf(g_res, "FAIL refusal-control mm: %s does not render (rc=%d %s)\n", what, rc, rc ? mf_art_error(art) : ""); }
    free(body.p); free(file.p);
    return ok;
}

static void mm_refusals(void)
{
    static const uint8_t run4[] = "abcd";
    mf_site s0;
    mf_hooks h0;
    memset(&s0, 0, sizeof s0);
    s0.abi = MF_SITE_ABI;
    s0.form = MF_FORM_STMT;
    s0.op = MF_OP_MISMATCH;
    s0.handoff = MF_H_ON_DIFF;
    s0.empty = MF_EMPTY_NOP;
    s0.pred.nterm = 1;
    s0.pred.plan_hint = MF_NO_PRED;
    s0.pred.term[0].kind = MF_T_REF;
    s0.pred.term[0].need = MF_REQUIRED;
    s0.pred.term[0].ppm_hi = MF_PPM_FULL;
    s0.ret_pred = MF_NO_PRED;
    s0.span_hi = MF_SPAN_UNBOUNDED;
    s0.cand_ppm_hi = MF_PPM_FULL;
    s0.policy = 0;
    s0.on_miss_leaves = 1;
    memset(&h0, 0, sizeof h0);
    h0.s = "s"; h0.n = "n"; h0.lo = "lo"; h0.result = "res";
    h0.on_miss = "{ return 0; }";
    h0.ref = "g2_mm_ref"; h0.reflen = "g2_mm_reflen";
    h0.indent = "    ";
    h0.comment_tier = 0;
    h0.member = h_member; h0.table_name = h_table_name; h0.fn_name = h_fn_name;

    /* controls: the unperturbed baseline, and the caseless baselines, render (else every
     * case below would "pass" for the wrong reason) */
    mm_renders(&s0, &h0, "baseline (NONE, exact)");
    {
        mf_site s = s0; mf_hooks h = h0;
        s.fold_kind = MF_FOLD_ASCII; h.fold = "((@) - 'A' < 26u ? (@) + 32 : (@))";
        mm_renders(&s, &h, "baseline (ASCII, FOLD_EXPR)");
        h.fold = "if ((@) - 'A' < 26u) (@) += 32;";
        mm_renders(&s, &h, "baseline (ASCII, FOLD_STMT)");
        s.fold_kind = MF_FOLD_UCP;
        mm_renders(&s, &h, "baseline (UCP, FOLD_STMT)");
    }
#define MC(name, req, soft, stmt) do { mf_site s = s0; mf_hooks h = h0; stmt; mm_refuse(name, &s, &h, req, soft); } while (0)
    MC("abi + 1",                       NULL,         NULL,        s.abi = MF_SITE_ABI + 1);
    MC("reverse 1",                     "reverse",    NULL,        s.reverse = 1);
    MC("end_back 1",                    "end_back",   NULL,        s.end_back = 1);
    MC("empty MISS",                    "empty",      NULL,        s.empty = MF_EMPTY_MISS);
    MC("empty EXCLUDED",                "empty",      NULL,        s.empty = MF_EMPTY_EXCLUDED);
    MC("empty AT_N",                    "empty",      NULL,        s.empty = MF_EMPTY_AT_N);
    MC("empty out of enum",             "empty",      NULL,        s.empty = (mf_empty)9);
    MC("two REF terms",                 NULL,         "nterm",     (s.pred.nterm = 2, s.pred.term[1] = s.pred.term[0]));
    MC("REF + SET term",                NULL,         "nterm",     (s.pred.nterm = 2, s.pred.term[1] = s.pred.term[0],
                                                                    s.pred.term[1].kind = MF_T_SET, s.pred.term[1].set['a' >> 3] = 1u << ('a' & 7)));
    MC("SET term alone",                NULL,         "kind",      (s.pred.term[0].kind = MF_T_SET, s.pred.term[0].set['a' >> 3] = 1u << ('a' & 7)));
    MC("RUN term alone",                NULL,         "kind",      (s.pred.term[0].kind = MF_T_RUN, s.pred.term[0].run = run4, s.pred.term[0].run_len = 4));
    MC("REF term at offset 1",          NULL,         "offset",    s.pred.term[0].offset = 1);
    MC("REF term at offset -1",         NULL,         "offset",    s.pred.term[0].offset = -1);
    MC("REF term OPTIONAL",             NULL,         "need",      s.pred.term[0].need = MF_OPTIONAL);
    MC("nterm 0",                       NULL,         "nterm",     s.pred.nterm = 0);
    MC("on_miss_leaves 0",              "on_miss_leaves", "on_miss", s.on_miss_leaves = 0);
    MC("on_miss_leaves 2",              "on_miss_leaves", NULL,    s.on_miss_leaves = 2);
    MC("on_miss LOOP_EXIT (break;)",    "on_miss",    NULL,        h.on_miss = "break;");
    MC("on_miss unstated",              "on_miss",    NULL,        h.on_miss = NULL);
    MC("result unstated",               "result",     NULL,        h.result = NULL);
    MC("ref unstated",                  "ref",        NULL,        h.ref = NULL);
    MC("reflen unstated",               "reflen",     NULL,        h.reflen = NULL);
    MC("s unstated",                    "s",          NULL,        h.s = NULL);
    MC("n unstated",                    "n",          NULL,        h.n = NULL);
    MC("lo unstated",                   "lo",         NULL,        h.lo = NULL);
    MC("fold_kind outside its enum (3)","fold_kind",  NULL,        s.fold_kind = 3);
    MC("fold_kind outside its enum (255)","fold_kind",NULL,        s.fold_kind = 255);
    MC("fold stated under NONE",        "fold",       "fold_kind", h.fold = "(@)");
    MC("fold unstated under ASCII",     "fold",       NULL,        s.fold_kind = MF_FOLD_ASCII);
    MC("fold unstated under UCP",       "fold",       NULL,        s.fold_kind = MF_FOLD_UCP);
    MC("fold text with no @ (ASCII)",   "fold",       NULL,        (s.fold_kind = MF_FOLD_ASCII, h.fold = "tolower(x)"));
    MC("fold text with no @ (UCP)",     "fold",       NULL,        (s.fold_kind = MF_FOLD_UCP, h.fold = "g2_fold_byte(c);"));
    MC("fold text with @ only in a literal", "fold",  NULL,        (s.fold_kind = MF_FOLD_ASCII, h.fold = "'@'"));
    MC("count_by_caller on MISMATCH",   "count_by_caller", NULL,   s.count_by_caller = 1);
    MC("guard_by_caller on MISMATCH",   NULL,         "guard_by_caller", s.guard_by_caller = 1);
    MC("EXPR form",                     NULL,         "form",      s.form = MF_FORM_EXPR);
    MC("FUNC form",                     NULL,         "form",      s.form = MF_FORM_FUNC);
    MC("denies not the art's",          NULL,         NULL,        s.denies = MF_D_RUN_OVERLAP);
    /* fold_kind on a site that is not MISMATCH (header: nonzero only on a MISMATCH site, else refused) */
    {
        mf_site f0;
        mf_hooks fh;
        memset(&f0, 0, sizeof f0);
        f0.abi = MF_SITE_ABI;
        f0.form = MF_FORM_EXPR;
        f0.op = MF_OP_FIND;
        f0.handoff = MF_H_RETURN;
        f0.empty = MF_EMPTY_MISS;
        f0.pred.nterm = 1;
        f0.pred.plan_hint = MF_NO_PRED;
        f0.pred.term[0].kind = MF_T_SET;
        f0.pred.term[0].set['a' >> 3] = 1u << ('a' & 7);
        f0.pred.term[0].ppm_hi = MF_PPM_FULL;
        f0.ret_pred = MF_NO_PRED;
        f0.span_hi = MF_SPAN_UNBOUNDED;
        f0.cand_ppm_hi = MF_PPM_FULL;
        f0.policy = 0;
        memset(&fh, 0, sizeof fh);
        fh.s = "s"; fh.n = "n"; fh.lo = "lo"; fh.miss = "n"; fh.result = "res"; fh.on_miss = "{ return 0; }";
        fh.indent = "    ";
        fh.member = h_member; fh.table_name = h_table_name; fh.fn_name = h_fn_name;
        mm_renders(&f0, &fh, "FIND baseline for the non-MISMATCH cases");
        { mf_site s = f0; mf_hooks h = fh; s.fold_kind = MF_FOLD_ASCII; mm_refuse("fold_kind ASCII on FIND/EXPR/RETURN", &s, &h, "fold_kind", NULL); }
        { mf_site s = f0; mf_hooks h = fh; s.fold_kind = MF_FOLD_UCP; h.fold = "(@)"; mm_refuse("fold_kind UCP + fold on FIND/EXPR/RETURN", &s, &h, "fold_kind", NULL); }
        { mf_site s = f0; mf_hooks h = fh; s.fold_kind = 3; mm_refuse("fold_kind 3 on FIND", &s, &h, "fold_kind", NULL); }
        { mf_site s = f0; mf_hooks h = fh; s.op = MF_OP_VERIFY; s.handoff = MF_H_BOOL; s.fold_kind = MF_FOLD_ASCII;
          mm_refuse("fold_kind ASCII on VERIFY/EXPR/BOOL", &s, &h, "fold_kind", NULL); }
        { mf_site s = f0; mf_hooks h = fh; s.form = MF_FORM_STMT; s.handoff = MF_H_ON_MISS; s.fold_kind = MF_FOLD_ASCII;
          mm_refuse("fold_kind ASCII on FIND/STMT/ON_MISS", &s, &h, "fold_kind", NULL); }
        { mf_site s = f0; mf_hooks h = fh; s.op = MF_OP_SKIP; s.form = MF_FORM_STMT; s.handoff = MF_H_ADVANCE; s.empty = MF_EMPTY_NOP;
          h.cursor = "cur"; h.more = "cur < n"; h.peek = "s[cur]"; h.step = "cur++;"; s.fold_kind = MF_FOLD_ASCII;
          mm_refuse("fold_kind ASCII on SKIP/STMT/ADVANCE", &s, &h, "fold_kind", NULL); }
        /* a REF term in every other op (header: MISMATCH only) */
        static const int ops[4] = { MF_OP_FIND, MF_OP_SKIP, MF_OP_VERIFY, MF_OP_ALL_PRESENT };
        static const char *const opn[4] = { "FIND", "SKIP", "VERIFY", "ALL_PRESENT" };
        for (int o = 0; o < 4; o++) {
            static mf_pred two[2];
            mf_site s = f0; mf_hooks h = fh; char nm[96];
            s.op = (mf_op)ops[o];
            s.pred.term[0].kind = MF_T_REF;
            h.ref = "g2_mm_ref"; h.reflen = "g2_mm_reflen";
            if (o == 1) { s.form = MF_FORM_EXPR; }
            if (o == 2) { s.handoff = MF_H_BOOL; }
            if (o == 3) { two[0] = s.pred; two[1] = s.pred; s.npred = 2; s.preds = two; s.handoff = MF_H_BOOL; }
            snprintf(nm, sizeof nm, "REF term in %s", opn[o]);
            mm_refuse(nm, &s, &h, NULL, "kind");
        }
        /* a REF term mixed with a SET term in FIND (a conjunction the vocabulary does not hold) */
        { mf_site s = f0; mf_hooks h = fh; s.pred.nterm = 2; s.pred.term[1] = s.pred.term[0]; s.pred.term[1].kind = MF_T_REF; s.pred.term[1].offset = 1;
          mm_refuse("SET + REF terms in FIND", &s, &h, NULL, "kind"); }
    }
#undef MC
    /* the vocabulary the header declares: MISMATCH / ON_DIFF / REF only. mf_vocab_has agrees
     * for every MISMATCH combination and for every older op with a REF term or ON_DIFF
     * (the older ops' own combinations are judged by main's loop) ... */
    {
        long ok = 0, bad = 0;
        for (int op = 0; op <= G2_OP_MISM; op++)
            for (int hh = 0; hh <= G2_H_ON_DIFF; hh++)
                for (uint32_t tk = 1; tk < 8; tk++) {
                    int newish = op == G2_OP_MISM || (tk & MF_TK_REF) || hh == G2_H_ON_DIFF;
                    if (!newish) continue;
                    int want = op == G2_OP_MISM && hh == G2_H_ON_DIFF && tk == MF_TK_REF;
                    int has = mf_vocab_has(to_mf_op(op), to_mf_h(hh), tk) ? 1 : 0;
                    if (has == want) ok++;
                    else { bad++; fprintf(g_res, "FAIL vocab mm: mf_vocab_has(%d,%d,%u) = %d, the header says %d\n", op, hh, tk, has, want); }
                }
        n_vocab_pass += ok; n_vocab_fail += bad;
        fprintf(g_res, "INFO vocab mm: %ld agree, %ld disagree\n", ok, bad);
    }
    /* ... and every combination it declares absent is refused, in every form */
    {
        static const uint8_t runx[] = "xy";
        long cases = 0;
        for (int op = 0; op <= G2_OP_MISM; op++)
            for (int hh = 0; hh <= G2_H_ON_DIFF; hh++)
                for (uint32_t tk = 1; tk < 8; tk++) {
                    int newish = op == G2_OP_MISM || (tk & MF_TK_REF) || hh == G2_H_ON_DIFF;
                    if (!newish || mf_vocab_has(to_mf_op(op), to_mf_h(hh), tk)) continue;
                    for (int f = 0; f < 3; f++) {
                        mf_site s = s0; mf_hooks h = h0; static mf_pred vp[2]; char name[96];
                        s.op = to_mf_op(op); s.handoff = to_mf_h(hh); s.form = to_mf_form(f);
                        s.pred.nterm = 0;
                        if (tk & MF_TK_SET) { mf_term *t = &s.pred.term[s.pred.nterm++]; memset(t, 0, sizeof *t); t->kind = MF_T_SET; t->set['a' >> 3] = 1u << ('a' & 7); t->ppm_hi = MF_PPM_FULL; }
                        if (tk & MF_TK_RUN) { mf_term *t = &s.pred.term[s.pred.nterm++]; memset(t, 0, sizeof *t); t->kind = MF_T_RUN; t->run = runx; t->run_len = 2; t->ppm_hi = MF_PPM_FULL; }
                        if (tk & MF_TK_REF) { mf_term *t = &s.pred.term[s.pred.nterm++]; memset(t, 0, sizeof *t); t->kind = MF_T_REF; t->ppm_hi = MF_PPM_FULL; }
                        if (op == G2_OP_ALL) { vp[0] = s.pred; vp[1] = s.pred; s.npred = 2; s.preds = vp; if (hh == G2_H_RETURN || hh == G2_H_ASSIGN) s.ret_pred = 0; }
                        h.on_cand = h_on_cand; h.miss = "n"; h.cursor = "cur"; h.more = "cur < n"; h.peek = "s[cur]"; h.step = "cur++;";
                        if (op != G2_OP_MISM) { s.empty = MF_EMPTY_MISS; s.on_miss_leaves = 0; }
                        snprintf(name, sizeof name, "vocab-absent mm op=%d h=%d f=%d tk=%u", op, hh, f, tk);
                        mm_refuse(name, &s, &h, NULL, NULL);
                        cases++;
                    }
                }
        fprintf(g_res, "INFO vocab-absent mm cases: %ld\n", cases);
    }
}

/* ---- the SEMANTIC differential (g2u item 7) ------------------------------------
 *
 * A seed site of a §15 shape (or of the generic row's), cloned once per
 * value class of ONE field, every other field identical, every variant
 * answer-checked against the reference. A form that IGNORES a field it
 * should read answers one class wrong. */
/* ---- lane g2m6: the STRIDED ADVANCE (MF_SITE_ABI 8, R-10 / M6) --------------------
 *
 * integration.md section 15.9 and memfn.h (the ADVANCE hooks, RULED Q-R10-2..5): a
 * STMT / SKIP / ADVANCE site over W in 1..MF_MAX_TERM REQUIRED SET terms, term i at
 * offset i. The cursor advances by W (pcrec's `step`) while `more` (pcrec's
 * `cursor + W <= bound`), the cap (span_hi, ITERATIONS) and EVERY term hold at the
 * cursor; term i tests s[cursor + i]. The counter (kit-owned or, under
 * count_by_caller, the caller's) advances once per iteration.
 *
 * The generated space: W in {1,2,3,7,8,9,16,31,32}; per-position sets singleton, range,
 * sparse, full, EMPTY at one position; the cap 0, 1, around the longest run a window of
 * ST_REMMAX bytes can hold, and unbounded; the counter none / kit-owned / caller-owned
 * (and a cap with no counter named: the kit's own); the member hook absent / pcrec's own
 * read / the byte_expr form; the cursor spelled five ways; `more`, `step`, `peek` in four
 * texts each (two outside the lexical classes); `s` plain or not; W = 1 with `s` and
 * `cursor` unstated. The subjects (the driver's run_stride) are built from the sets. */
static const int ST_W[9] = { 1, 2, 3, 7, 8, 9, 16, 31, 32 };
static uint64_t st_rng = 0x7374726964650a11ULL, st_rng2 = 0x5354524944455453ULL;
static uint32_t st_ids = 1000000;
typedef struct { uint64_t r1, r2; uint32_t id; } stsave;
static stsave st_enter(void)
{
    stsave sv = { rng_state, rng2_state, next_id };
    rng_state = st_rng; rng2_state = st_rng2; next_id = st_ids;
    return sv;
}
static void st_leave(stsave sv)
{
    st_rng = rng_state; st_rng2 = rng2_state; st_ids = next_id;
    rng_state = sv.r1; rng2_state = sv.r2; next_id = sv.id;
}

/* census, printed as STSITES */
static long st_n_sites, st_n_w[9], st_n_spk[8], st_n_mem[3], st_n_cur[ST_CUR_N], st_n_cap[8], st_n_cnt[4],
            st_n_mvar[5], st_n_stvar[5], st_n_pkvar[5], st_n_ind[ST_IND_N], st_n_spanlo, st_n_style[3], st_n_empty[4], st_n_w1[4],
            st_n_emptypos, st_n_cbc, st_n_capnocount;

/* a set of the given kind: 0 singleton, 1 range of 2..60, 2 sparse (3..9 bytes), 3 full,
 * 4 empty, 5 all but one byte */
static void st_set(uint8_t *set, int kind)
{
    memset(set, 0, 32);
    switch (kind) {
    case 0: set_add(set, rn(256)); break;
    case 1: { unsigned a = rn(256), w = 2 + rn(59); for (unsigned b = a; b < 256 && b < a + w; b++) set_add(set, b); break; }
    case 2: { int k = 3 + (int)rn(7); while (k--) set_add(set, rn(256)); break; }
    case 3: memset(set, 0xFF, 32); break;
    case 4: break;
    default: { unsigned x = rn(256); for (int b = 0; b < 256; b++) if ((unsigned)b != x) set_add(set, (unsigned)b); break; }
    }
}

/* the per-position set patterns (spk): 0 singletons, 1 ranges, 2 sparse, 3 all full, 4 mixed
 * (one of the first five kinds per position), 5 one EMPTY position (emp) among mixed
 * non-full ones, 6 singletons with one FULL position (emp) */
static void st_sets(gsite *g, int W, int spk, int emp)
{
    for (int i = 0; i < W; i++) {
        g2_term *T = &g->preds[0].t[i];
        int kind;
        switch (spk) {
        case 0: kind = 0; break;
        case 1: kind = 1; break;
        case 2: kind = 2; break;
        case 3: kind = 3; break;
        case 4: { static const int km[5] = { 0, 1, 2, 3, 5 }; kind = km[rn(5)]; break; }
        case 5: { static const int km[4] = { 0, 1, 2, 5 }; kind = i == emp ? 4 : km[rn(4)]; break; }
        default: kind = i == emp ? 3 : 0; break;
        }
        for (int tries = 0; tries < 12; tries++) {
            st_set(T->set, kind);
            /* neighbours differ, so a kit that tests term i against another position's set is caught */
            if (i == 0 || kind == 3 || kind == 4 || memcmp(T->set, g->preds[0].t[i - 1].set, 32)) break;
        }
        T->kind = G2_T_SET;
        T->need = G2_REQ;
        T->off = i;
    }
}

/* the cap: 0 unbounded; 1 zero; 2 one; 3 a middle value; 4 one under the longest run a window
 * of ST_REMMAX bytes holds (nb = ST_REMMAX / W blocks), 5 that run, 6 one over it; 7 a bounded
 * cap no run reaches */
static uint64_t st_cap(int W, int capk)
{
    int nb = ST_REMMAX / W;
    switch (capk) {
    case 0:  return G2_UNBOUNDED;
    case 1:  return 0;
    case 2:  return 1;
    case 3:  return nb > 3 ? (uint64_t)nb / 2 : 2;
    case 4:  return (uint64_t)(nb ? nb - 1 : 0);
    case 5:  return (uint64_t)nb;
    case 6:  return (uint64_t)nb + 1;
    default: return 100000;
    }
}

/* one strided site. spk/emp the set pattern, capk the cap, cntk the counter (0 none, 1 kit-owned
 * from 0, 2 kit-owned from 1 or 3, 3 caller-owned), mem the member hook, curv the cursor
 * spelling, mvar/stvar/pkvar the hook texts, style the s/n/lo/floor text style, empty the
 * outcome on an empty range (NOP or EXCLUDED), snull/cnull W = 1 only (s / cursor unstated) */
static void st_site(gsite *g, int W, int spk, int emp, int capk, int cntk, int mem, int curv,
                    int mvar, int stvar, int pkvar, int style, int empty, int snull, int cnull)
{
    base_site(g, ci_of(G2_OP_SKIP, G2_H_ADVANCE, G2_FORM_STMT));
    g2_site *d = &g->d;
    d->fam = G2_FAM_STRIDE;
    d->label = strdup("STRIDE/STMT/ADVANCE");
    d->reverse = 0;
    d->end_back = 0;
    d->empty = (uint8_t)empty;
    d->hook_style = (uint8_t)style;
    d->leaves = 0;
    d->miss_mode = 0;
    d->ret_pred = 0xFF;
    d->use = G2_USE_POSITION;
    d->span_lo = 0;
    g->floor_null = rn(3) != 0;
    g->floor_zero = rn(2);
    g->plan_explicit = 1;
    g->result_decl = 0;
    alloc_preds(g, 1);
    g->preds[0].nterm = (uint8_t)W;
    g->preds[0].need = G2_REQ;
    g->php[0] = MF_NO_PRED;
    g->ppp[0] = 0;
    g->fnr[0] = 0;
    st_sets(g, W, spk, emp);
    /* pcrec's plan_hint (the term its model scans) is a fact the field carries on every site; stated on one in three */
    if (rn(3) == 0) g->php[0] = (uint8_t)rn((unsigned)W);
    g->st_ind = (uint8_t)rn(ST_IND_N);
    /* the counter and the cap */
    d->span_hi = st_cap(W, capk);
    d->has_count = cntk != 0;
    d->count_start = cntk == 2 ? (rn(2) ? 1 : 3) : cntk == 3 ? (rn(2) ? 0 : 2) : 0;
    /* an EXCLUDED site's range is proven non-empty: the driver runs it only where a whole block fits, so
     * span_lo = W (the proven bytes) is a true fact there, and is stated on half of them */
    if (empty == G2_EMPTY_EXCLUDED && rn(2)) { d->span_lo = (uint64_t)W; st_n_spanlo++; }
    if (d->span_hi == 0) d->count_start = 0;
    if (d->span_hi != G2_UNBOUNDED && d->span_hi < d->count_start) d->span_hi = d->count_start;
    g->st_cbc = cntk == 3;
    g->st_cur = (uint8_t)curv;
    g->st_mem = (uint8_t)mem;
    g->st_mvar = (uint8_t)mvar;
    g->st_stvar = (uint8_t)stvar;
    g->st_pkvar = (uint8_t)pkvar;
    g->st_snull = (uint8_t)snull;
    g->st_cnull = (uint8_t)cnull;
    g->st_spk = (uint8_t)spk;
    g->st_capk = (uint8_t)capk;
    g->st_cntk = (uint8_t)cntk;
    /* the census */
    st_n_sites++;
    for (int i = 0; i < 9; i++) st_n_w[i] += ST_W[i] == W;
    st_n_spk[spk]++;
    st_n_mem[mem]++;
    st_n_cur[curv]++;
    st_n_cap[capk]++;
    st_n_cnt[cntk]++;
    st_n_mvar[mvar]++;
    st_n_stvar[stvar]++;
    st_n_pkvar[pkvar]++;
    st_n_ind[g->st_ind]++;
    st_n_style[style]++;
    st_n_empty[empty]++;
    st_n_emptypos += spk == 5;
    st_n_cbc += cntk == 3;
    st_n_capnocount += cntk == 0 && capk != 0;
    if (W == 1) st_n_w1[snull * 2 + cnull]++;
}

static void gen_fam_stride(void)
{
    stsave sv = st_enter();
    gsite g;
    for (int pass = 0; pass < 2; pass++) {
        force_batch(pass ? MF_D_RUN_OVERLAP : 0);
        unsigned k = 0, ctr = 0;
        /* the loops draw the SAME sites in both passes; pass 1 (MF_D_RUN_OVERLAP in the art's denies,
         * RULED Q-M1b-1) keeps every third one */
#define STE() do { if (pass && (ctr++ % 3)) free_site(&g); else emit_site(&g); k++; } while (0)
#define STD_(kk) int spk_ = (int)((kk) % 7), emp_ = 0, mem_ = (int)(((kk) / 7) % 3), \
        curv_ = ((kk) % 5 == 0) ? 1 + (int)(((kk) / 5) % 4) : 0, \
        mvar_ = (int)(((kk) / 3) % 5), stvar_ = (int)(((kk) / 5) % 5), pkvar_ = (int)(((kk) / 7) % 5), \
        style_ = ((kk) % 11 == 10) ? 1 + (int)(((kk) / 11) % 2) : 0, empty_ = ((kk) % 3 == 0) ? G2_EMPTY_EXCLUDED : G2_EMPTY_NOP; \
        (void)spk_; (void)emp_; (void)mem_; (void)curv_; (void)mvar_; (void)stvar_; (void)pkvar_; (void)style_; (void)empty_
        for (int wi = 0; wi < 9; wi++) {
            int W = ST_W[wi];
            /* A: the cap x the counter */
            for (int capk = 0; capk < 8; capk++)
                for (int cntk = 0; cntk < 4; cntk++) {
                    STD_(k);
                    emp_ = spk_ >= 5 ? (int)(k % (unsigned)W) : 0;
                    st_site(&g, W, spk_, emp_, capk, cntk, mem_, curv_, mvar_, stvar_, pkvar_, style_, empty_, 0, 0);
                    STE();
                }
            /* B: the per-position set patterns; an EMPTY set at the first, the last and a middle position */
            for (int spk = 0; spk < 7; spk++)
                for (int e = 0; e < (spk >= 5 ? 3 : 1); e++) {
                    STD_(k);
                    int emp = e == 0 ? 0 : e == 1 ? W - 1 : W / 2;
                    st_site(&g, W, spk, emp, (int)(k % 8), (int)((k / 8) % 4), mem_, curv_, mvar_, stvar_, pkvar_, style_, empty_, 0, 0);
                    STE();
                }
            /* C: the member hook x the cursor spelling */
            for (int mem = 0; mem < 3; mem++)
                for (int curv = 0; curv < ST_CUR_N; curv++) {
                    STD_(k);
                    emp_ = spk_ >= 5 ? (int)(k % (unsigned)W) : 0;
                    st_site(&g, W, spk_, emp_, (int)(k % 8), (int)((k / 8) % 4), mem, curv, mvar_, stvar_, pkvar_, 0, empty_, 0, 0);
                    STE();
                }
            /* D: the `more` x `step` texts (peek rotates with them) */
            for (int mvar = 0; mvar < 5; mvar++)
                for (int stvar = 0; stvar < 5; stvar++) {
                    STD_(k);
                    emp_ = spk_ >= 5 ? (int)(k % (unsigned)W) : 0;
                    st_site(&g, W, spk_, emp_, (int)(k % 8), (int)((k / 8) % 4), mem_, 0, mvar, stvar, (mvar + stvar) % 5, 0, empty_, 0, 0);
                    STE();
                }
            /* E: `s` (and n, lo, floor) spelled as expressions, not identifiers */
            for (int style = 1; style <= 2; style++)
                for (int mem = 0; mem < 3; mem++) {
                    STD_(k);
                    emp_ = spk_ >= 5 ? (int)(k % (unsigned)W) : 0;
                    st_site(&g, W, spk_, emp_, (int)(k % 8), (int)((k / 8) % 4), mem, 0, mvar_, stvar_, pkvar_, style, empty_, 0, 0);
                    STE();
                }
            /* F: W = 1 with `s` and `cursor` unstated (neither is required there), each way, per peek text */
            if (W == 1)
                for (int sn = 0; sn < 2; sn++)
                    for (int cn = 0; cn < 2; cn++)
                        for (int mem = 0; mem < 3; mem++)
                            for (int pk = 0; pk < 5; pk++) {
                                STD_(k);
                                emp_ = 0;
                                st_site(&g, 1, spk_, emp_, (int)(k % 8), (int)((k / 8) % 4), mem, 0, mvar_, stvar_, pk, 0, empty_, sn, cn);
                                STE();
                            }
        }
#undef STD_
#undef STE
    }
    st_leave(sv);
}

/* ---- the refusals of the strided ADVANCE, each from the header's text -------------
 * `req`: the field(s) the header names (the text must name one of them; "a|b" = either);
 * `soft`: a field the text plausibly names but the header does not (reported, never
 * asserted). Probes (st_probe) are cases the header leaves open: reported, never judged. */
typedef struct { mf_site s; mf_term spare[48]; } st_big;      /* room for an nterm past MF_MAX_TERM to read */
static long st_ref_cases, st_ref_named, st_ref_soft_yes, st_ref_soft_no, st_ctl_cases, st_probe_rendered, st_probe_refused,
            st_probe_named;
static const char *st_ref_member(void *u, uint32_t term, const char *byte_expr)
{
    (void)u; (void)byte_expr;
    char *out = hookstr();
    snprintf(out, 1024, "(s[cur + %u] == %u)", term % MF_MAX_TERM, 'a' + term % 26);
    return out;
}
static void st_ref_base(st_big *B, mf_hooks *h, int W, int member)
{
    memset(B, 0, sizeof *B);
    mf_site *s = &B->s;
    s->abi = MF_SITE_ABI;
    s->form = MF_FORM_STMT;
    s->op = MF_OP_SKIP;
    s->handoff = MF_H_ADVANCE;
    s->empty = MF_EMPTY_NOP;
    s->span_hi = MF_SPAN_UNBOUNDED;
    s->policy = 0;
    s->pred.nterm = (uint8_t)W;
    s->pred.plan_hint = MF_NO_PRED;
    for (int i = 0; i < W && i < MF_MAX_TERM; i++) {
        mf_term *t = &s->pred.term[i];
        t->kind = MF_T_SET;
        t->offset = i;
        t->need = MF_REQUIRED;
        set_add(t->set, 'a' + (unsigned)i % 26);
        t->ppm_hi = MF_PPM_FULL;
    }
    memset(h, 0, sizeof *h);
    h->s = "s";
    h->n = "n";
    h->lo = "lo";
    h->cursor = "cur";
    char *step = hookstr(), *more = hookstr();
    snprintf(step, 1024, "cur += %d;", W);
    snprintf(more, 1024, "cur + %d <= n", W);
    h->step = step;
    h->more = more;
    h->peek = "s[cur]";
    h->member = member ? st_ref_member : NULL;
    h->table_name = h_table_name;
    h->fn_name = h_fn_name;
    h->indent = "    ";
}
static int st_names_any(const char *err, const char *req)
{
    char buf_[96];
    snprintf(buf_, sizeof buf_, "%s", req);
    for (char *t = strtok(buf_, "|"); t; t = strtok(NULL, "|")) if (names_field(err, t)) return 1;
    return 0;
}
static int st_try(const mf_site *s, const mf_hooks *h, char *err, size_t errn, char *form, size_t formn)
{
    mf_art *art = g2_art_begin(&g_arena, "g2s", 0, NULL, NULL);
    buf body = { 0 }, file = { 0 };
    sinku ub = { &body, 0, 0, 0 }, uf = { &file, 0, 0, 0 };
    mf_sink sb = mk_sink(&ub), sf = mk_sink(&uf);
    mf_result res;
    memset(&res, 0, sizeof res);
    int rc = mf_emit(art, G2W(s), h, &sb, &sf, &res);
    if (rc) snprintf(err, errn, "%s", mf_art_error(art) && *mf_art_error(art) ? mf_art_error(art) : "(empty)");
    else { err[0] = 0; if (form) snprintf(form, formn, "%s", res.form_id); }
    int has_text = body.n > 0;
    free(body.p); free(file.p);
    return rc ? 1 : (has_text ? 0 : 2);        /* 1 refused, 0 rendered, 2 rendered nothing */
}
static void st_refuse(const char *name, const mf_site *s, const mf_hooks *h, const char *req, const char *soft)
{
    char err[512];
    int r = st_try(s, h, err, sizeof err, NULL, 0);
    st_ref_cases++;
    if (r == 1 && err[0] && strcmp(err, "(empty)")) {
        if (req && !st_names_any(err, req)) {
            n_refusal_fail++;
            fprintf(g_res, "FAIL refusal stride: %s: refused (\"%s\") but the text does not name `%s`\n", name, err, req);
        } else {
            n_refusal_pass++;
            if (req) { st_ref_named++; n_strict_pass++; }
            int sn = soft ? names_field(err, soft) : -1;
            if (sn == 1) st_ref_soft_yes++;
            if (sn == 0) st_ref_soft_no++;
            fprintf(g_res, "PASS refusal stride: %s: \"%s\"%s%s\n", name, err, req ? " [names the field]" : "",
                    sn == 1 ? " [names the soft field]" : sn == 0 ? " [soft field not named]" : "");
        }
    } else {
        n_refusal_fail++;
        fprintf(g_res, "FAIL refusal stride: %s: %s for a shape the header refuses\n", name,
                r == 1 ? "refused with no text" : "the kit RENDERED code");
    }
}
static void st_renders(const char *name, const mf_site *s, const mf_hooks *h)
{
    char err[512], form[48] = "?";
    int r = st_try(s, h, err, sizeof err, form, sizeof form);
    st_ctl_cases++;
    if (r == 0) { n_refusal_pass++; fprintf(g_res, "PASS refusal-control stride: %s renders (form %s)\n", name, form); }
    else { n_refusal_fail++; fprintf(g_res, "FAIL refusal-control stride: %s does not render: %s\n", name, r == 1 ? err : "(no text)"); }
}
/* a case the header leaves open: reported, never judged */
static void st_probe(const char *name, const mf_site *s, const mf_hooks *h, const char *field)
{
    char err[512], form[48] = "?";
    int r = st_try(s, h, err, sizeof err, form, sizeof form);
    if (r == 0) { st_probe_rendered++; fprintf(g_res, "INFO probe stride: %s: rendered (form %s)\n", name, form); }
    else { st_probe_refused++; int nm = field && names_field(err, field); st_probe_named += nm;
           fprintf(g_res, "INFO probe stride: %s: refused%s: %s\n", name, nm ? " (naming the field)" : "", err); }
}

static void st_refusals(void)
{
    st_big B;
    mf_hooks h;
    static const int WS[4] = { 2, 3, 9, 32 };
    /* controls: the shapes below render, so no refusal passes for the wrong reason */
    for (int member = 0; member < 2; member++)
        for (int i = 0; i < 4; i++) {
            char nm[96];
            st_ref_base(&B, &h, WS[i], member);
            snprintf(nm, sizeof nm, "W=%d member %s", WS[i], member ? "present" : "absent");
            st_renders(nm, &B.s, &h);
        }
    st_ref_base(&B, &h, 1, 0);
    st_renders("W=1 member absent", &B.s, &h);
    st_ref_base(&B, &h, 3, 1);
    B.s.span_hi = 0;
    st_renders("W=3 span_hi 0 (a cap that stops the loop at once)", &B.s, &h);
    st_ref_base(&B, &h, 3, 1);
    B.s.span_hi = 5; B.s.count_by_caller = 1; h.count = "cnt"; h.count_start = 0;
    st_renders("W=3 caller-owned counter (count_by_caller 1, count named)", &B.s, &h);
    st_ref_base(&B, &h, 3, 1);
    B.s.span_hi = 5; h.count = "cnt"; h.count_start = 2;
    st_renders("W=3 kit-owned counter from 2", &B.s, &h);

    /* 1. reverse at W > 1 */
    for (int i = 0; i < 4; i++) {
        char nm[96];
        st_ref_base(&B, &h, WS[i], i & 1);
        B.s.reverse = 1;
        snprintf(nm, sizeof nm, "reverse 1 at W=%d", WS[i]);
        st_refuse(nm, &B.s, &h, "reverse", NULL);
    }
    st_ref_base(&B, &h, 1, 0);
    B.s.reverse = 1;
    h.step = "cur--;"; h.more = "cur > 0"; h.peek = "s[cur - 1]";
    st_renders("reverse 1 at W=1 (today's reverse ADVANCE)", &B.s, &h);

    /* 2. offsets not 0..W-1, or out of order */
    {
        static const struct { int w; int off[4]; const char *what; } OF[] = {
            { 3, { 1, 2, 3, 0 }, "offsets 1,2,3 (shifted up)" },
            { 3, { 0, 2, 4, 0 }, "offsets 0,2,4 (stride 2)" },
            { 3, { 0, 0, 1, 0 }, "offsets 0,0,1 (a repeat)" },
            { 3, { 1, 0, 2, 0 }, "offsets 1,0,2 (out of order)" },
            { 3, { 0, 1, -1, 0 }, "offsets 0,1,-1" },
            { 3, { -1, 0, 1, 0 }, "offsets -1,0,1 (shifted down)" },
            { 3, { 2, 1, 0, 0 }, "offsets 2,1,0 (reversed)" },
            { 2, { 0, 2, 0, 0 }, "offsets 0,2 (a gap)" },
            { 2, { 1, 0, 0, 0 }, "offsets 1,0 (swapped)" },
            { 2, { 1, 2, 0, 0 }, "offsets 1,2" },
        };
        for (size_t c = 0; c < sizeof OF / sizeof OF[0]; c++)
            for (int member = 0; member < 2; member++) {
                char nm[128];
                st_ref_base(&B, &h, OF[c].w, member);
                for (int i = 0; i < OF[c].w; i++) B.s.pred.term[i].offset = OF[c].off[i];
                snprintf(nm, sizeof nm, "W=%d %s%s", OF[c].w, OF[c].what, member ? " member" : "");
                st_refuse(nm, &B.s, &h, "pred", "offset");
            }
        for (int pass = 0; pass < 3; pass++) {       /* W=32: the last offset past the end, a swap in the middle, a hole */
            char nm[96];
            st_ref_base(&B, &h, 32, pass & 1);
            if (pass == 0) B.s.pred.term[31].offset = 32;
            else if (pass == 1) { B.s.pred.term[10].offset = 11; B.s.pred.term[11].offset = 10; }
            else B.s.pred.term[17].offset = 18;
            snprintf(nm, sizeof nm, "W=32 offsets, case %d", pass);
            st_refuse(nm, &B.s, &h, "pred", "offset");
        }
    }
    /* 3. an OPTIONAL term */
    for (int i = 0; i < 4; i++) {
        char nm[96];
        st_ref_base(&B, &h, WS[i], i & 1);
        B.s.pred.term[i % WS[i]].need = MF_OPTIONAL;
        B.s.pred.term[WS[i] - 1].need = i == 3 ? MF_OPTIONAL : B.s.pred.term[WS[i] - 1].need;
        snprintf(nm, sizeof nm, "OPTIONAL term at W=%d", WS[i]);
        st_refuse(nm, &B.s, &h, "pred", "need");
    }
    /* 4. a non-SET term */
    for (int kind = 0; kind < 2; kind++)
        for (int i = 0; i < 3; i++) {
            char nm[96];
            static const uint8_t run[4] = { 'x', 'y', 'z', 'w' };
            int w = i == 0 ? 2 : i == 1 ? 3 : 32;
            st_ref_base(&B, &h, w, i & 1);
            mf_term *t = &B.s.pred.term[w - 1];
            if (kind == 0) { t->kind = MF_T_RUN; t->run = run; t->run_len = 1; t->mask = NULL; }
            else { t->kind = MF_T_REF; }
            snprintf(nm, sizeof nm, "a %s term at W=%d", kind == 0 ? "RUN" : "REF", w);
            st_refuse(nm, &B.s, &h, "pred", "kind");
        }
    /* 5. nterm past MF_MAX_TERM (the kit must refuse before it reads term[MF_MAX_TERM]) */
    {
        static const int NT[3] = { MF_MAX_TERM + 1, MF_MAX_TERM + 2, 255 };
        for (int i = 0; i < 3; i++) {
            char nm[96];
            st_ref_base(&B, &h, MF_MAX_TERM, i & 1);
            B.s.pred.nterm = (uint8_t)NT[i];
            snprintf(nm, sizeof nm, "nterm %d > MF_MAX_TERM", NT[i]);
            st_refuse(nm, &B.s, &h, "pred|nterm", i == 0 ? "nterm" : NULL);
        }
    }
    /* 6. a non-ADVANCE SKIP with nterm > 1 (Q-G2-9 still holds there) */
    for (int c = 0; c < 4; c++)
        for (int w = 0; w < 3; w++) {
            static const int SW[3] = { 2, 3, 32 };
            char nm[128];
            static const char *const CN[4] = { "SKIP/STMT/ASSIGN", "SKIP/EXPR/RETURN", "SKIP/FUNC/RETURN", "SKIP/STMT/ASSIGN, result_decl" };
            st_ref_base(&B, &h, SW[w], c & 1);
            B.s.handoff = c == 0 || c == 3 ? MF_H_ASSIGN : MF_H_RETURN;
            B.s.form = c == 0 || c == 3 ? MF_FORM_STMT : c == 1 ? MF_FORM_EXPR : MF_FORM_FUNC;
            B.s.empty = c == 0 || c == 3 ? MF_EMPTY_NOP : MF_EMPTY_MISS;
            if (c == 2) B.s.pred.fn_ref = 5;
            h.result = "res"; h.miss = "n"; h.result_decl = c == 3 ? "size_t " : NULL;
            h.floor = NULL;
            snprintf(nm, sizeof nm, "%s with nterm %d", CN[c], SW[w]);
            st_refuse(nm, &B.s, &h, "pred", "nterm");
        }
    /* controls for 6: the same non-ADVANCE shapes with ONE term render */
    for (int c = 0; c < 3; c++) {
        st_ref_base(&B, &h, 1, 0);
        B.s.handoff = c == 0 ? MF_H_ASSIGN : MF_H_RETURN;
        B.s.form = c == 0 ? MF_FORM_STMT : c == 1 ? MF_FORM_EXPR : MF_FORM_FUNC;
        B.s.empty = c == 0 ? MF_EMPTY_NOP : MF_EMPTY_MISS;
        if (c == 2) B.s.pred.fn_ref = 5;
        h.result = "res"; h.miss = "n"; h.result_decl = NULL; h.floor = NULL;
        st_renders(c == 0 ? "SKIP/STMT/ASSIGN, one term" : c == 1 ? "SKIP/EXPR/RETURN, one term" : "SKIP/FUNC/RETURN, one term", &B.s, &h);
    }
    /* 7. the ABI: the contract changed at 8, an older site layout is refused (never hard-coded: MF_SITE_ABI - 1) */
    for (int d = -1; d <= 1; d += 2) {
        char nm[96];
        st_ref_base(&B, &h, 3, 1);
        B.s.abi = (uint32_t)((int)MF_SITE_ABI + d);
        snprintf(nm, sizeof nm, "MF_SITE_ABI %d (the kit is at %d)", (int)MF_SITE_ABI + d, MF_SITE_ABI);
        st_refuse(nm, &B.s, &h, NULL, "abi");
    }
    /* 8. `s` and `cursor` REQUIRED at W > 1, refused naming each when unstated; not required at W = 1 */
    for (int i = 0; i < 4; i++)
        for (int member = 0; member < 2; member++) {
            char nm[128];
            st_ref_base(&B, &h, WS[i], member);
            h.s = NULL;
            snprintf(nm, sizeof nm, "W=%d `s` unstated, member %s", WS[i], member ? "present" : "absent");
            st_refuse(nm, &B.s, &h, "s", NULL);
            st_ref_base(&B, &h, WS[i], member);
            h.cursor = NULL;
            snprintf(nm, sizeof nm, "W=%d `cursor` unstated, member %s", WS[i], member ? "present" : "absent");
            st_refuse(nm, &B.s, &h, "cursor", NULL);
            st_ref_base(&B, &h, WS[i], member);
            h.s = NULL; h.cursor = NULL;
            snprintf(nm, sizeof nm, "W=%d `s` and `cursor` unstated, member %s", WS[i], member ? "present" : "absent");
            st_refuse(nm, &B.s, &h, "s|cursor", NULL);
        }
    for (int member = 0; member < 2; member++) {
        char nm[128];
        st_ref_base(&B, &h, 1, member);
        h.s = NULL; h.cursor = NULL;
        snprintf(nm, sizeof nm, "W=1 `s` and `cursor` unstated, member %s", member ? "present" : "absent");
        st_renders(nm, &B.s, &h);
        st_ref_base(&B, &h, 1, member);
        h.s = NULL;
        snprintf(nm, sizeof nm, "W=1 `s` unstated, member %s", member ? "present" : "absent");
        st_renders(nm, &B.s, &h);
        st_ref_base(&B, &h, 1, member);
        h.cursor = NULL;
        snprintf(nm, sizeof nm, "W=1 `cursor` unstated, member %s", member ? "present" : "absent");
        st_renders(nm, &B.s, &h);
    }
    /* 9. the other ADVANCE hooks: more / step / peek (Q-G2-14) are required at W = 1; at W > 1 `peek` is
     *    not named by the header for the strided case (a probe) */
    for (int member = 0; member < 2; member++) {
        char nm[96];
        st_ref_base(&B, &h, 1, member); h.peek = NULL;
        snprintf(nm, sizeof nm, "W=1 `peek` unstated, member %s", member ? "present" : "absent");
        st_refuse(nm, &B.s, &h, "peek", NULL);
        for (int i = 1; i < 4; i++) {
            st_ref_base(&B, &h, WS[i], member); h.peek = NULL;
            snprintf(nm, sizeof nm, "W=%d `peek` unstated, member %s", WS[i], member ? "present" : "absent");
            st_refuse(nm, &B.s, &h, "peek", NULL);
        }
        for (int i = 0; i < 4; i++) {
            st_ref_base(&B, &h, WS[i], member); h.more = NULL;
            snprintf(nm, sizeof nm, "W=%d `more` unstated, member %s", WS[i], member ? "present" : "absent");
            st_refuse(nm, &B.s, &h, "more", NULL);
            st_ref_base(&B, &h, WS[i], member); h.step = NULL;
            snprintf(nm, sizeof nm, "W=%d `step` unstated, member %s", WS[i], member ? "present" : "absent");
            st_refuse(nm, &B.s, &h, "step", NULL);
        }
    }
    /* 9b. cases the header leaves open (reported, never judged; the report's Q-G2M6 list) */
    for (int i = 0; i < 4; i++) {
        char nm[96];
        st_ref_base(&B, &h, WS[i], 1);
        B.s.pred.need = MF_OPTIONAL;
        snprintf(nm, sizeof nm, "W=%d the whole predicate OPTIONAL", WS[i]);
        st_probe(nm, &B.s, &h, "pred");
        st_ref_base(&B, &h, WS[i], 1);
        B.s.end_back = 1;
        snprintf(nm, sizeof nm, "W=%d end_back 1", WS[i]);
        st_probe(nm, &B.s, &h, "end_back");
    }
    /* 10. count_by_caller names its counter; an empty range is not a miss (Q-G2-4) */
    for (int i = 0; i < 4; i++) {
        char nm[96];
        st_ref_base(&B, &h, WS[i], i & 1);
        B.s.count_by_caller = 1; h.count = NULL;
        snprintf(nm, sizeof nm, "W=%d count_by_caller 1 with `count` unstated", WS[i]);
        st_refuse(nm, &B.s, &h, "count", NULL);
        st_ref_base(&B, &h, WS[i], i & 1);
        B.s.empty = MF_EMPTY_MISS;
        snprintf(nm, sizeof nm, "W=%d empty MISS (ADVANCE has no miss)", WS[i]);
        st_refuse(nm, &B.s, &h, NULL, "empty");
        st_ref_base(&B, &h, WS[i], i & 1);
        B.s.count_by_caller = 2;
        snprintf(nm, sizeof nm, "W=%d count_by_caller 2", WS[i]);
        st_refuse(nm, &B.s, &h, NULL, "count_by_caller");
    }
}

static gsite g_seed;
static int g_seed_have;
static void seed_capture(gsite *g) { g_seed = *g; g_seed_have = 1; }

static void sem_emit(const gsite *seed, int vfield, int vclass, void (*mod)(gsite *, int))
{
    gsite v;
    clone_site(&v, seed);
    v.d.id = next_id++;
    v.d.fam = G2_FAM_SEM;
    v.d.vfield = (uint8_t)vfield;
    v.d.vclass = (uint8_t)vclass;
    if (mod) mod(&v, vclass);
    emit_site(&v);
}

static int sem_has_multiset(const gsite *g)
{
    for (int p = 0; p < g->d.npred; p++)
        for (int t = 0; t < g->preds[p].nterm; t++)
            if (g->preds[p].t[t].kind == G2_T_SET && set_count(g->preds[p].t[t].set) > 1) return 1;
    return 0;
}
static const int SEM_MISS[] = { 0, 4, 6, 1, 2, 5, 3 };
static void m_miss(gsite *g, int c)    { g->d.miss_mode = (uint8_t)SEM_MISS[c]; }
static void m_style(gsite *g, int c)   { g->d.hook_style = (uint8_t)c; }
static void m_floor(gsite *g, int c)   { g->floor_null = c != 0; g->floor_zero = c == 2; }
static void m_leaves(gsite *g, int c)
{
    g->d.leaves = (uint8_t)c;
    g->on_miss_mode = (uint8_t)(g->d.op == G2_OP_ALL && g->d.handoff == G2_H_ASSIGN ? 3
                              : g->d.pfcell == 1 && c ? 3 : 2);
}
static void m_decl(gsite *g, int c)    { g->result_decl = (uint8_t)c; }
static void m_use(gsite *g, int c)     { g->d.use = (uint8_t)(c ? G2_USE_DISCARD : G2_USE_POSITION); }
static void m_tabref(gsite *g, int c)  { g->table_ref_on = (uint8_t)c; }
static const uint32_t SEM_SITEFN[] = { 1, 77, 4000000011u };
static void m_sitefn(gsite *g, int c) { g->site_fnr = SEM_SITEFN[c]; }
static void m_fnref(gsite *g, int c)   { for (int p = 0; p < g->d.npred; p++) g->fnr[p] = c ? (uint32_t)p + 1 : 0; }
static void m_plan(gsite *g, int c)
{
    /* class 0: no plan; class k: plan term k-1 of every predicate that has it */
    for (int p = 0; p < g->d.npred; p++) {
        if (c == 0 || c - 1 >= g->preds[p].nterm) { g->php[p] = MF_NO_PRED; g->ppp[p] = 0; continue; }
        g->php[p] = (uint8_t)(c - 1);
        const g2_term *T = &g->preds[p].t[c - 1];
        g->ppp[p] = T->kind == G2_T_RUN ? (uint16_t)((T->len - 1) / 2) : 0;
    }
}
static void m_need(gsite *g, int c)
{
    /* the first SET term the plan does not name, REQUIRED or OPTIONAL */
    g2_pred *P = &g->preds[0];
    for (int t = 0; t < P->nterm; t++)
        if (P->t[t].kind == G2_T_SET && t != g->php[0]) { P->t[t].need = (uint8_t)(c ? G2_OPT : G2_REQ); return; }
}
static void m_empty(gsite *g, int c)
{
    /* class 3 (lane g2m4): MF_EMPTY_AT_N, whose outcome on an empty scan is MISS's */
    g->d.empty = (uint8_t)(c == 0 ? G2_EMPTY_MISS : c == 1 ? G2_EMPTY_EXCLUDED : c == 2 ? G2_EMPTY_NOP : G2_EMPTY_AT_N);
    if (g->d.empty == G2_EMPTY_NOP) g->result_decl = 0;
    if (g->d.empty != G2_EMPTY_EXCLUDED) g->d.span_lo = 0;
}
static void m_policy(gsite *g, int c)
{
    g->policy_simd = c == 1;
    g->inloop = c == 2;
    g->sizelean = c == 3;
}
static void m_cmt(gsite *g, int c)      { g->cmt = (uint8_t)c; }
static void m_via(gsite *g, int c)      { g->d.via = (uint8_t)c; }

static void sem_group(const gsite *s)
{
    const g2_site *d = &s->d;
    int writes_miss = d->handoff == G2_H_RETURN || d->handoff == G2_H_ASSIGN;
    sem_emit(s, G2_V_SEED, 0, NULL);
    /* miss: every way to state it (item 4); on ON_MISS/BOOL it is unused */
    if (writes_miss || d->handoff == G2_H_ON_MISS || d->handoff == G2_H_BOOL)
        for (int c = 0; c < (int)(sizeof SEM_MISS / sizeof SEM_MISS[0]); c++) {
            if (SEM_MISS[c] == 3 && !d->end_back) continue;          /* n - 1: end_back 1 only */
            sem_emit(s, G2_V_MISS, c, m_miss);
        }
    for (int c = 0; c < 3; c++) sem_emit(s, G2_V_STYLE, c, m_style);
    for (int c = 0; c < 3; c++) sem_emit(s, G2_V_FLOOR, c, m_floor);
    if ((d->handoff == G2_H_ON_MISS || d->handoff == G2_H_ASSIGN) && !d->noonmiss)
        for (int c = 0; c < 2; c++) sem_emit(s, G2_V_LEAVES, c, m_leaves);
    if (d->handoff == G2_H_ASSIGN && d->empty != G2_EMPTY_NOP)
        for (int c = 0; c < 2; c++) sem_emit(s, G2_V_DECL, c, m_decl);
    if (writes_miss && d->op != G2_OP_VERIFY)
        for (int c = 0; c < 2; c++) sem_emit(s, G2_V_USE, c, m_use);
    if (sem_has_multiset(s))
        for (int c = 0; c < 2; c++) sem_emit(s, G2_V_TABREF, c, m_tabref);
    if (s->plan_explicit) {
        for (int c = 0; c < 2; c++) sem_emit(s, G2_V_FNREF, c, m_fnref);
        int maxt = 0;
        for (int p = 0; p < d->npred; p++) if (s->preds[p].nterm > maxt) maxt = s->preds[p].nterm;
        for (int c = 0; c <= maxt && c <= 4; c++) sem_emit(s, G2_V_PLAN, c, m_plan);
    }
    if (d->op != G2_OP_ALL && d->npred == 1) {
        int has = 0;
        for (int t = 0; t < s->preds[0].nterm; t++) has |= s->preds[0].t[t].kind == G2_T_SET && t != s->php[0];
        if (has) for (int c = 0; c < 2; c++) sem_emit(s, G2_V_NEED, c, m_need);
    }
    if (!d->gbc) {
        for (int c = 0; c < 4; c++) {
            if (c == 2 && d->form != G2_FORM_STMT) continue;    /* NOP has no reading on EXPR/FUNC (Q-G2-3) */
            sem_emit(s, G2_V_EMPTY, c, m_empty);
        }
    }
    for (int c = 0; c < 4; c++) sem_emit(s, G2_V_POLICY, c, m_policy);
    for (int c = 0; c < 2; c++) sem_emit(s, G2_V_CMT, c, m_cmt);
    for (int c = 0; c < (d->form == G2_FORM_FUNC ? 3 : 2); c++) sem_emit(s, G2_V_VIA, c, m_via);
    /* memfn.h (K-1): an ALL_PRESENT FUNC site's name is site.pred.fn_ref;
     * vary it across nonzero values, render must follow fn_name(fn_ref) */
    if (d->op == G2_OP_ALL && d->form == G2_FORM_FUNC)
        for (int c = 0; c < 3; c++) sem_emit(s, G2_V_SITEFN, c, m_sitefn);
}

/* a generic-row seed: FIND/EXPR/RETURN over a random conjunction with
 * negative offsets, end_back 1, a stated floor */
static void seed_generic(void)
{
    gsite g;
    base_site(&g, ci_of(G2_OP_FIND, G2_H_RETURN, G2_FORM_EXPR));
    g.d.hook_style = 0;
    g.floor_null = 0;
    alloc_preds(&g, 1);
    gen_pred(&g, 0, 2 + (int)rn(3), 1);
    g.preds[0].t[0].off = -1 - (int)rn(3);
    cap_opt(&g);
    g.plan_explicit = 1;
    g.php[0] = MF_NO_PRED;
    finish_site(&g, 0);
    g.d.end_back = 1;
    g.d.reverse = 0;
    g.d.empty = G2_EMPTY_MISS;
    g.d.miss_mode = 0;
    g.generic_seed = 1;
    seed_capture(&g);
}

/* an ALL_PRESENT FUNC seed (BOOL, or RETURN on odd reps), a stated name */
static void seed_allfunc(int r)
{
    gsite g;
    base_site(&g, ci_of(G2_OP_ALL, r & 1 ? G2_H_RETURN : G2_H_BOOL, G2_FORM_FUNC));
    g.d.hook_style = 0;                  /* a hard seed (plain identifiers) */
    plan_all(&g, 2 + r % 3);
    finish_site(&g, (unsigned)r);
    g.site_fnr = 5;
    seed_capture(&g);
}

static void gen_semantic(int reps)
{
    unsigned rot = 0;
    for (int r = 0; r < reps; r++) {
        for (int shape = 0; shape < 13; shape++) {
            /* shapes 9-12 are lane g2pf's PF cells 1-4, drawn from the PF
             * stream and id range so every older seed is the seed it was */
            pfsave pfsv = { 0, 0, 0 };
            if (shape >= 9) pfsv = pf_enter();
            g_seed_have = 0;
            g_fam_out = seed_capture;
            switch (shape) {
            case 9: case 10: case 11: case 12: {
                gsite pg;
                pf_cell(&pg, shape - 8, (unsigned)r);
                g_fam_out(&pg);
                break;
            }
            case 0: gen_fam_ofs(1, &rot); break;
            case 1: gen_fam_ofsrun_one(&rot); break;
            case 2: gen_fam_stmt_one(0, &rot); break;                                   /* ASSIGN */
            case 3: gen_fam_stmt_one(1, &rot); break;                                   /* ON_MISS */
            case 4: gate_one(r); break;                 /* ASSIGN, ON_MISS every third */
            case 5: gen_fam_vmrun_one(rot++); break;
            case 6: gen_fam_onebyte(1); break;
            case 7: seed_generic(); break;
            default: seed_allfunc(r); break;
            }
            g_fam_out = fam_emit;
            if (!g_seed_have) { if (shape >= 9) pf_leave(pfsv); continue; }
            if (pend_class(&g_seed)) {                 /* the seed itself must be a hard site */
                g_seed.d.miss_mode = g_seed.d.handoff == G2_H_BOOL ? 0 : 6;
            }
            sem_group(&g_seed);
            free_site(&g_seed);
            if (shape >= 9) pf_leave(pfsv);
        }
    }
}

int main(int argc, char **argv)
{
    if (argc < 2) { fprintf(stderr, "usage: g2_gen OUTDIR [--seed N] [--batch N] [--mutate K] [--sites N]\n"); return 2; }
    /* stdout LINE-BUFFERED: against the MF_TRACE kit, stderr's MFTRACE lines
       (the REACH block at exit included) are otherwise spliced into a
       half-flushed stdout line of the same log (lane r62fix; g2_win_gen.c's
       main says how) */
    setvbuf(stdout, NULL, _IOLBF, 0);
    const char *outdir = argv[1];
    uint64_t seed = 20261005;
    int batch = 120, extra = 1200, mm_only = 0, stride_only = 0, gate_only = 0;
    for (int i = 2; i + 1 < argc; i += 2) {
        if (!strcmp(argv[i], "--seed")) seed = strtoull(argv[i + 1], 0, 10);
        else if (!strcmp(argv[i], "--batch")) batch = atoi(argv[i + 1]);
        else if (!strcmp(argv[i], "--mutate")) g_mutate = atoi(argv[i + 1]);
        else if (!strcmp(argv[i], "--sites")) extra = atoi(argv[i + 1]);
        else if (!strcmp(argv[i], "--mm-only")) mm_only = atoi(argv[i + 1]);
        else if (!strcmp(argv[i], "--stride-only")) stride_only = atoi(argv[i + 1]);
        else if (!strcmp(argv[i], "--gate-only")) gate_only = atoi(argv[i + 1]);
        else { fprintf(stderr, "g2_gen: unknown option %s\n", argv[i]); return 2; }
    }
    if (g_mutate >= 9 && g_mutate <= 11) mm_only = 1;     /* lane g2m7: W2 9-11 mutate MISMATCH sites only */
    if (g_mutate >= 12) stride_only = 1;                  /* lane g2m6: W2 12-16 mutate STRIDED sites only */
    rng_state ^= seed * 0x2545F4914F6CDD1DULL;
    st_rng ^= seed * 0xD1B54A32D192ED03ULL;      /* lane g2m6: the strided family draws from a stream of its own, which --seed moves too */
    st_rng2 ^= seed * 0x9E3779B97F4A7C15ULL;
    /* enforcement is in force: strict is the DEFAULT; G2_STRICT_HOOKS=0 is the
     * diagnostic (legacy bucket-only) mode */
    g_strict = !(getenv("G2_STRICT_HOOKS") && !strcmp(getenv("G2_STRICT_HOOKS"), "0"));
    pz_init();
    char path[1024];
    snprintf(path, sizeof path, "%s/gen_results.txt", outdir);
    g_res = fopen(path, "w");
    snprintf(path, sizeof path, "%s/g2_all.c", outdir);
    FILE *all = fopen(path, "w");
    if (!g_res || !all) { perror(outdir); return 2; }
    fputs("#include \"g2.h\"\n", all);

    /* the vocabulary the kit declares, against the contract's combinations:
     * reported, and every declared (op, handoff, kinds) must be one this
     * generator reaches (K35: a declared combination no test reaches is a
     * population nobody counts) */
    for (int op = 0; op < 4 && !mm_only && !stride_only; op++)
        for (int h = 0; h < 6; h++)
            for (uint32_t tk = 1; tk < 4; tk++) {
                int has = mf_vocab_has(to_mf_op(op), to_mf_h(h), tk);
                int ours = 0;
                for (int c = 0; c < NCOMBO; c++)
                    if (COMBOS[c].op == op && COMBOS[c].h == h)
                        ours = !(op == G2_OP_SKIP && tk != MF_TK_SET);
                fprintf(g_res, "INFO vocab %s tk=%u kit=%d g2=%d\n", combo_label(op, h, 0), tk, has, ours);
                if (has && !ours) {
                    n_vocab_fail++;
                    fprintf(g_res, "FAIL vocab-unreached kit declares %s tk=%u, which G2's contract reading does not generate\n",
                            combo_label(op, h, 0), tk);
                }
            }

    if (!mm_only && !stride_only) { refusal_table(); mm_refusals(); }
    if (!mm_only) st_refusals();

    g_outdir = outdir;
    g_all = all;
    g_batchsz = batch;
    open_batch();
    gsite g;
#define NEXT() emit_site(&g)   /* base sites too: an fn_ref-unstated FUNC site is queued as its class */

    /* the non-SKIP combos: their sites carry arbitrary conjunctions */
    int gcombo[NCOMBO], ngc = 0;
    for (int c = 0; c < NCOMBO; c++) if (COMBOS[c].op != G2_OP_SKIP) gcombo[ngc++] = c;

    /* lane r15b: --gate-only 1, the gate family (gate_one and the landmark
     * sites) ALONE, both batches, as section (5) makes it: its section
     * standalone, for a lane whose box budget is not a whole G2 run */
    if (gate_only) {
        for (int dn = 0; dn < 2; dn++) {
            force_batch(dn ? MF_D_RUN_OVERLAP : 0);
            gen_fam_gate(160);
            gen_fam_landmark(LM_SITES);
        }
    }
    if (!mm_only && !stride_only && !gate_only) {
    /* (1) the TERM CELLS, each the focus term of at least one site:
     *     SET: offsets -8..8 x every set kind; RUN: offsets -8..8 x run
     *     lengths 1..33 x masks NULL/0/1/2 free bits (and 8, all-free),
     *     the focus at a rotating index among 1..8 terms */
    unsigned rot = 0;
    for (int off = -8; off <= 8; off++)
        for (int sk = 0; sk < NSETKIND; sk++) {
            int ci = gcombo[rot % ngc];
            base_site(&g, ci);
            g.cell_site = 1; g.fn_ref_on = 1;   /* term cells are reached by sites that state fn_ref */
            int nterm = 1 + (int)(rot % 8);
            if (g.d.op == G2_OP_ALL) {
                plan_all(&g, 1 + (int)rn(3));
                g.preds[0].nterm = (uint8_t)nterm;
                gen_pred(&g, 0, nterm, 1);
                gen_term(&g, 0, (int)(rot % (unsigned)nterm), G2_T_SET, off, 0, -1, G2_REQ, sk, 0);
                clear_focus(&g, 0, (int)(rot % (unsigned)nterm));
                for (int p = 0; p < g.d.npred && noptitems(&g) > G2_MAXOPT; p++)
                    for (int t = 0; t < g.preds[p].nterm; t++) g.preds[p].t[t].need = G2_REQ;
            } else {
                alloc_preds(&g, 1);
                gen_pred(&g, 0, nterm, 1);
                gen_term(&g, 0, (int)(rot % (unsigned)nterm), G2_T_SET, off, 0, -1, G2_REQ, sk, 0);
                clear_focus(&g, 0, (int)(rot % (unsigned)nterm));
                cap_opt(&g);
                g.d.reverse = (uint8_t)(g.d.op == G2_OP_FIND ? rn(2) : 0);
                g.d.end_back = (uint8_t)rn(2);
            }
            finish_site(&g, rot / 3);
            rot++;
            NEXT();
        }
    for (int off = -8; off <= 8; off++)
        for (uint32_t len = 1; len <= 33; len++)
            for (int fb = -1; fb <= 2; fb++) {
                if (off < -3 && len > 3) continue;    /* deep offsets: short runs */
                int ci = gcombo[rot % ngc];
                base_site(&g, ci);
                g.cell_site = 1; g.fn_ref_on = 1;   /* term cells are reached by sites that state fn_ref */
                int nterm = 1 + (int)(rot % 8);
                int unsat = (len % 11 == 5 && fb == 1);
                if (g.d.op == G2_OP_ALL) {
                    plan_all(&g, 1 + (int)rn(3));
                    gen_pred(&g, 0, nterm, 1);
                    gen_term(&g, 0, (int)(rot % (unsigned)nterm), G2_T_RUN, off, len, fb, G2_REQ, 0, unsat);
                    clear_focus(&g, 0, (int)(rot % (unsigned)nterm));
                    for (int p = 0; p < g.d.npred && noptitems(&g) > G2_MAXOPT; p++)
                        for (int t = 0; t < g.preds[p].nterm; t++) g.preds[p].t[t].need = G2_REQ;
                } else {
                    alloc_preds(&g, 1);
                    gen_pred(&g, 0, nterm, 1);
                    gen_term(&g, 0, (int)(rot % (unsigned)nterm), G2_T_RUN, off, len, fb, G2_REQ, 0, unsat);
                    clear_focus(&g, 0, (int)(rot % (unsigned)nterm));
                    cap_opt(&g);
                    g.d.reverse = (uint8_t)(g.d.op == G2_OP_FIND ? rn(2) : 0);
                    g.d.end_back = (uint8_t)rn(2);
                }
                finish_site(&g, rot / 3);
                rot++;
                NEXT();
            }
    /* all-free masks (fb 8) at a few offsets */
    for (int off = -2; off <= 8; off += 2) {
        int ci = gcombo[rot % ngc];
        base_site(&g, ci);
        g.fn_ref_on = 1;
        if (g.d.op == G2_OP_ALL) plan_all(&g, 2);
        else { alloc_preds(&g, 1); gen_pred(&g, 0, 2, 0); g.d.end_back = (uint8_t)rn(2); }
        gen_term(&g, 0, 0, G2_T_RUN, off, 1 + rn(8), 8, G2_REQ, 0, 0);
        clear_focus(&g, 0, 0);
        finish_site(&g, rot++ / 3);
        NEXT();
    }

    /* (2) the COMBO GRID: every combo x every empty outcome x reverse x
     *     end_back, several times, random conjunctions */
    for (int rep = 0; rep < 4; rep++)
        for (int c = 0; c < NCOMBO; c++)
            for (unsigned e = 0; e < 3; e++)
                for (int rev = 0; rev < 2; rev++)
                    for (int eb = 0; eb < 2; eb++) {
                        base_site(&g, c);
                        if (g.d.op == G2_OP_SKIP) {
                            plan_skip(&g, rn(NSETKIND));
                            if (g.d.handoff != G2_H_ADVANCE) { g.d.reverse = (uint8_t)rev; g.d.end_back = (uint8_t)eb; }
                        } else if (g.d.op == G2_OP_ALL) {
                            plan_all(&g, 1 + (int)rn(5));
                            g.d.end_back = (uint8_t)eb;
                        } else {
                            alloc_preds(&g, 1);
                            gen_pred(&g, 0, 1 + (int)rn(8), 1);
                            cap_opt(&g);
                            g.d.reverse = (uint8_t)(g.d.op == G2_OP_FIND ? rev : 0);
                            g.d.end_back = (uint8_t)eb;
                        }
                        finish_site(&g, e);
                        /* the expression-form caller guard: EXPR VERIFY with
                         * non-negative offsets (the driver establishes it) */
                        if (g.d.op == G2_OP_VERIFY && g.d.form == G2_FORM_EXPR && rev) {
                            int ok = 1;
                            for (int t = 0; t < g.preds[0].nterm; t++) ok &= g.preds[0].t[t].off >= 0;
                            g.d.gbc = (uint8_t)ok;
                        }
                        NEXT();
                    }

    /* (3) ALL_PRESENT at width: N4's shape, singleton SET predicates, up to
     *     every byte (npred is uint16_t because of it) */
    static const int widths[] = { 8, 16, 40, 120, 256 };
    for (size_t w = 0; w < sizeof widths / sizeof widths[0]; w++)
        for (int c = 0; c < NCOMBO; c++) {
            if (COMBOS[c].op != G2_OP_ALL) continue;
            base_site(&g, c);
            alloc_preds(&g, widths[w]);
            unsigned b0 = rn(256);
            for (int p = 0; p < widths[w]; p++) {
                g.preds[p].nterm = 1;
                g.preds[p].need = G2_REQ;
                gen_term(&g, p, 0, G2_T_SET, 0, 0, -1, G2_REQ, 0, 0);
                set_add(g.preds[p].t[0].set, (b0 + (unsigned)p) & 255);
            }
            if (g.d.handoff == G2_H_RETURN || g.d.handoff == G2_H_ASSIGN)
                g.d.ret_pred = (uint8_t)rn((unsigned)(widths[w] < 255 ? widths[w] : 255));
            g.d.end_back = 0;
            finish_site(&g, rn(3));
            NEXT();
        }

    /* (4) random fill: everything at once */
    for (int k = 0; k < extra; k++) {
        int c = (int)rn(NCOMBO);
        base_site(&g, c);
        if (g.d.op == G2_OP_SKIP) plan_skip(&g, rn(NSETKIND));
        else if (g.d.op == G2_OP_ALL) plan_all(&g, 1 + (int)rn(6));
        else {
            alloc_preds(&g, 1);
            gen_pred(&g, 0, 1 + (int)rn(8), 1);
            cap_opt(&g);
            g.d.reverse = (uint8_t)(g.d.op == G2_OP_FIND ? rn(2) : 0);
            g.d.end_back = (uint8_t)rn(2);
        }
        finish_site(&g, rn(3));
        NEXT();
    }
    /* (5) lane g2x: the site shapes pcrec sends the kit (§15), densely,
     *     each family once without and once with MF_D_RUN_OVERLAP (every
     *     kit arm that compares a run honours it, §14.10 bit 43) */
    unsigned frot = 0;
    for (int dn = 0; dn < 2; dn++) {
        force_batch(dn ? MF_D_RUN_OVERLAP : 0);
        gen_fam_ofs(240, &frot);
        gen_fam_ofsrun(&frot);
        gen_fam_stmt(200, &frot);
        gen_fam_onebyte(40);
        gen_fam_gate(160);
        gen_fam_landmark(LM_SITES);
        gen_fam_setrest(30);
        gen_fam_vmrun();
    }
    /* (6) lane g2x: the families again with non-identifier hook text (styles
     *     1 and 2), sampled. Every such site is PENDING-ENFORCE (F1): it is
     *     queued and rendered in pending-only batches below */
    for (g_fam_style = 1; g_fam_style <= 2; g_fam_style++) {
        g_fam_stride = 6;
        for (int f = G2_FAM_OFS; f <= G2_FAM_VMRUN; f++) {
            force_batch(f % 2 ? MF_D_RUN_OVERLAP : 0);
            g_fam_ctr = 0;
            switch (f) {
            case G2_FAM_OFS:     gen_fam_ofs(240, &frot); break;
            case G2_FAM_OFSRUN:  gen_fam_ofsrun(&frot); break;
            case G2_FAM_STMT:    gen_fam_stmt(200, &frot); break;
            case G2_FAM_ONEBYTE: gen_fam_onebyte(40); break;
            case G2_FAM_GATE:    gen_fam_gate(160); break;
            case G2_FAM_SETREST: gen_fam_setrest(30); break;
            default:             gen_fam_vmrun(); break;
            }
        }
    }
    g_fam_style = 0;
    g_fam_stride = 1;
    /* (6b) lane g2pf: the PF shape (integration.md 15.7 [R4g]): four cells,
     *      their edges, and the table that disagrees with the set */
    gen_fam_pf();
    /* (6c) lane g2m4: the MLINE shape (integration.md 15.7 [R-7]): the read-bounded
     *      range, MF_EMPTY_AT_N and LOOP_EXIT, in streams of their own */
    gen_fam_mline();
    }   /* !mm_only && !stride_only */
    /* (6d) lane g2m7: the MISMATCH shape (integration.md 15.8 [M7]): the span compare */
    if (!stride_only && !gate_only) gen_fam_mismatch();
    /* (6e) lane g2m6: the STRIDED ADVANCE (integration.md 15.9 [M6]) */
    if (!mm_only && !gate_only) gen_fam_stride();
    if (!mm_only && !stride_only && !gate_only) {
    /* (7) lane g2u: the semantic differential, its groups half without and
     *     half with MF_D_RUN_OVERLAP */
    force_batch(0);
    gen_semantic(3);
    force_batch(MF_D_RUN_OVERLAP);
    gen_semantic(3);
    }   /* !mm_only && !stride_only */
    /* (8) the PENDING-ENFORCE queue, in pending-only batches */
    flush_pending();
    if (g_B.nsite) { flush_batch(outdir, g_bi, g_art, &g_B, all); g_bi++; }
    else mf_art_end(g_art, NULL);
    int bi = g_bi, nsites = g_nsites;

    fprintf(g_res, "OFSSCOPE rendered=%ld scoped=%ld\n", n_ofs_rendered, n_ofs_scoped);
    fprintf(g_res, "WALKROT forced=%ld unset=%ld denied=%ld bad=%ld\n", n_rot_forced, n_rot_unset, n_rot_denied,
            n_rot_bad);
    /* the K35 witnesses (run_g2.sh holds each to a floor): per family, per
     * form id, the PENDING-ENFORCE bucket, the poison differential */
    for (int k = 0; k < NFORMS && form_ids[k][0]; k++) {
        long tot = 0;
        for (int f = 0; f < G2_NFAM; f++) tot += fam_form[f][k];
        fprintf(g_res, "FORMID %d %s rendered=%ld pending_rendered=%ld\n", k, form_ids[k], tot, pend_form[k]);
    }
    for (int f = 0; f < G2_NFAM; f++) {
        fprintf(g_res, "FAMILY %s rendered=%ld refused=%ld forms=", g2_fam_name(f), fam_rendered[f], fam_refused[f]);
        int any = 0;
        for (int k = 0; k < NFORMS && form_ids[k][0]; k++)
            if (fam_form[f][k]) { fprintf(g_res, "%s%s:%ld", any++ ? "," : "", form_ids[k], fam_form[f][k]); }
        fprintf(g_res, "%s\n", any ? "" : "-");
    }
    {
        fprintf(g_res, "LOOPX forms=");
        int any = 0;
        for (int k = 0; k < NFORMS && form_ids[k][0]; k++)
            if (loopx_form[k]) fprintf(g_res, "%s%s:%ld", any++ ? "," : "", form_ids[k], loopx_form[k]);
        fprintf(g_res, "%s\n", any ? "" : "-");
    }
    for (int c = 1; c < G2_NPEND; c++)
        fprintf(g_res, "PENDBUCKET %s rendered=%ld refused_named=%ld refused_unnamed=%ld\n", g2_pend_name(c),
                pend_rendered[c], pend_refused_named[c], pend_refused_unnamed[c]);
    fprintf(g_res, "MMSITES kind none=%ld ascii=%ld ucp=%ld shape expr=%ld stmt=%ld res local=%ld o-res=%ld ptrdiff=%ld goto=%ld arith=%ld "
            "style plain=%ld counted=%ld ternary=%ld nonidem=%ld spelling plain=%ld arith=%ld punct=%ld literal=%ld\n",
            mm_kind_sites[0], mm_kind_sites[1], mm_kind_sites[2], mm_shape_sites[0], mm_shape_sites[1], mm_res_sites[0], mm_res_sites[1],
            mm_res_sites[2], mm_goto_sites, mm_arith_sites, mm_style_sites[0], mm_style_sites[1], mm_style_sites[2], mm_nonidem_sites,
            mm_sp_sites[0], mm_sp_sites[1], mm_sp_sites[2], mm_sp_sites[3]);
    fprintf(g_res, "LMSITES hard=%ld near=", lm_hard);   /* lane r15b: the landmark gate sites */
    for (int i = 0; i < 15; i++) fprintf(g_res, "%s%ld", i ? "," : "", lm_near[i]);
    fprintf(g_res, " members_covered=%u\n", lm_member >= 256 ? 256 : lm_member);
    fprintf(g_res, "STSITES constructed=%ld", st_n_sites);
    for (int i = 0; i < 9; i++) fprintf(g_res, " w%d=%ld", ST_W[i], st_n_w[i]);
    for (int i = 0; i < 7; i++) fprintf(g_res, " spk%d=%ld", i, st_n_spk[i]);
    for (int i = 0; i < 3; i++) fprintf(g_res, " mem%d=%ld", i, st_n_mem[i]);
    for (int i = 0; i < ST_CUR_N; i++) fprintf(g_res, " cur%d=%ld", i, st_n_cur[i]);
    for (int i = 0; i < 8; i++) fprintf(g_res, " cap%d=%ld", i, st_n_cap[i]);
    for (int i = 0; i < 4; i++) fprintf(g_res, " cnt%d=%ld", i, st_n_cnt[i]);
    for (int i = 0; i < 5; i++) fprintf(g_res, " mvar%d=%ld stvar%d=%ld pkvar%d=%ld", i, st_n_mvar[i], i, st_n_stvar[i], i, st_n_pkvar[i]);
    for (int i = 0; i < ST_IND_N; i++) fprintf(g_res, " ind%d=%ld", i, st_n_ind[i]);
    fprintf(g_res, " spanlo=%ld", st_n_spanlo);
    for (int i = 0; i < 3; i++) fprintf(g_res, " style%d=%ld", i, st_n_style[i]);
    fprintf(g_res, " excluded=%ld nop=%ld emptyset=%ld cbc=%ld capnocount=%ld w1-s0c0=%ld w1-s0c1=%ld w1-s1c0=%ld w1-s1c1=%ld\n",
            st_n_empty[G2_EMPTY_EXCLUDED], st_n_empty[G2_EMPTY_NOP], st_n_emptypos, st_n_cbc, st_n_capnocount,
            st_n_w1[0], st_n_w1[1], st_n_w1[2], st_n_w1[3]);
    fprintf(g_res, "STREFUSE cases=%ld named=%ld soft_named=%ld soft_unnamed=%ld controls=%ld probe_rendered=%ld probe_refused=%ld probe_named=%ld\n",
            st_ref_cases, st_ref_named, st_ref_soft_yes, st_ref_soft_no, st_ctl_cases, st_probe_rendered, st_probe_refused, st_probe_named);
    fprintf(g_res, "STNONID rendered=%ld refused=%ld\n", st_nonid_rendered, st_nonid_refused);
    fprintf(g_res, "MMVARS");
    for (int v = 0; v < MMV_N; v++) fprintf(g_res, " %s=%ld", MMV_NAMES[v], mm_var_sites[v]);
    fprintf(g_res, "\nMMREFUSE cases=%ld named=%ld soft_named=%ld soft_unnamed=%ld\n", mm_ref_cases, mm_ref_named, mm_ref_soft_yes, mm_ref_soft_no);
    fprintf(g_res, "MMPOISON sites=%ld identical=%ld refused=%ld differ=%ld control_unstable=%ld\n", mm_pz_total, mm_pz_same, mm_pz_refused, mm_pz_differ, mm_pz_unstable);
    for (int e = 1; e < G2_NPFE; e++)
        fprintf(g_res, "PFEDGE %s cases=%ld rendered=%ld refused_named=%ld refused_unnamed=%ld\n", g2_pfe_name(e),
                pfe_rendered[e] + pfe_named[e] + pfe_unnamed[e], pfe_rendered[e], pfe_named[e], pfe_unnamed[e]);
    fprintf(g_res, "POISON sites=%ld identical=%ld refused=%ld differ=%ld control_unstable=%ld\n",
            pz_total, pz_identical, pz_refused, pz_differ, pz_unstable);
    for (int k = 0; k < NPZ; k++)
        fprintf(g_res, "POISONFIELD %s sites=%ld moved=%ld\n", PZ_NAMES[k], pz_sites[k], pz_fail[k]);

    fputs("const g2_site *const g2_batches[] = {\n", all);
    for (int i = 0; i < bi; i++) fprintf(all, "    g2_batch_%03d,\n", i);
    fputs("};\nconst size_t *const g2_batch_ns[] = {\n", all);
    for (int i = 0; i < bi; i++) fprintf(all, "    &g2_batch_%03d_n,\n", i);
    fprintf(all, "};\nconst size_t g2_nbatches = %d;\n", bi);
    fclose(all);

    fprintf(g_res, "SUMMARY sites_generated=%d batches=%d render_ok=%ld render_fail=%ld "
            "refusal_pass=%ld refusal_fail=%ld vocab_pass=%ld vocab_fail=%ld api_pass=%ld api_fail=%ld "
            "poison_pass=%ld poison_fail=%ld strict_pass=%ld strict_fail=%ld strict=%d\n",
            nsites, bi, n_render_ok, n_render_fail, n_refusal_pass, n_refusal_fail,
            n_vocab_pass, n_vocab_fail, n_api_pass, n_api_fail, n_poison_pass, n_poison_fail,
            n_strict_pass, n_strict_fail, g_strict);
    fprintf(g_res, "SITEFN checked=%ld\n", n_sitefn_checked);
    fprintf(g_res, "USEREFUSE-TOTAL lawful=%ld unnamed=%ld", n_userefuse, n_userefuse_unnamed);
    for (int k = 0; k < 6; k++) fprintf(g_res, " %s=%ld", UR_FIELDS[k], n_userefuse_by[k]);
    fprintf(g_res, "\n");
    fclose(g_res);
    printf("g2_gen: %d sites, %d batches, render fail %ld, refusal fail %ld, vocab fail %ld, api fail %ld\n",
           nsites, bi, n_render_fail, n_refusal_fail, n_vocab_fail, n_api_fail);
    return 0;
}
