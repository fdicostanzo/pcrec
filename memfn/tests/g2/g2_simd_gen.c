/* SPDX-License-Identifier: 0BSD
 * Provenance: original pcrec-memory-functions text (G2's SIMD family, lane
 *   r13, R-13).
 *
 * memfn/tests/g2/g2_simd_gen.c — G2's SIMD FAMILY, the GENERATOR (R4e'
 * batch 1; integration.md §R4.9.7 "G2, the kit's own"). It generates the
 * batch-1 site space (a FUNC whose predicate is ONE RUN term, the offset-skip
 * site FIND / FUNC / RETURN), renders each site through the kit in an art
 * whose stated target is TARGET (mf_art_target, unit U2) with a sink that
 * OFFERS the bracket ops, and writes:
 *   OUT/g2v_sites.c   TARGET's family guard, the headers the renderings'
 *                     mf_includes name (mf_include_c, at file scope), then
 *                     its region around every
 *                     rendered definition and a one-call wrapper per site
 *                     (`mf_call`'s text), the kit's text between the markers
 *                     `G2V KIT TEXT BEGIN`/`END` (G2 acts as the host, as
 *                     pcrec's U3 does), and the site table the driver reads:
 *                     the RUN term as G2 GENERATED it (bytes, mask, offset),
 *                     never anything the kit computed;
 *   OUT/g2v_meta.tsv  per site: id, class, L, offset, plan_pos, the levels
 *                     the stamp names (MEMFN_FORMS' token for the FUNC, or
 *                     `none`), and the guarded bytes ONE rendering writes at
 *                     pcrec's longest FUNC name (a second render into a
 *                     counting sink, never compiled); for a positive site
 *                     also each row's bytes rendered ALONE (the other row
 *                     denied), the measurement each row's bound rests on;
 *                     then the ranking's mode, its STATED entries (rank_pos
 *                     below rank_n, `-` for none), the malformed copy's
 *                     verdict (`refused`/`accepted`, `-` untested), the
 *                     count of rate ties among the stated entries and the
 *                     run's GENERATED masks (hex, one byte per position:
 *                     the runner derives the verify's positions from them)
 *                     and whether the site states MF_D_RUN_OVERLAP (1/0:
 *                     the runner's padded-verify expectation reads it).
 * The space: run length 2..32 (every length, weighted short), term offset
 * 0..3, per-position masks (exact, a letter's case bit, another one-bit
 * cube, all four mixed), the scanned position a two-member cube; and its
 * negative controls, each of which must render NO guarded text: the scanned
 * position exact (`fn-memchr`, the OVER test), a span proven shorter than the
 * reach (REACH), the portable target (-fno-memfn-simd: its art states the
 * portable target whatever TARGET is), each row's own deny,
 * two terms (APPLIES), a run longer than VRUN_MAX_RUN, and a sink without
 * the bracket ops; and `deny-trim` (R-14), a positive site rendered under
 * `no-vrun-trim`, whose verify is the whole run, and `deny-pad` (R-14
 * follow-up), one rendered under `no-vrun-pad`, whose main path verifies by
 * the run compare's words. The classes go in the meta
 * file; the runner holds each to its expectation.
 * THE RANKING (D157, `mf_pred.rank_*`): every site states one, GENERATED
 * here in one of RM_N modes (none, one entry that is the scanned position,
 * one that is not, a whole permutation led by the scanned position as
 * pcrec states it, a whole permutation led by any position, the second
 * entry at the run's first or last position, a partial ranking), its rates
 * ascending with TIES in about a third, and the entries PAST rank_n filled
 * with positions a reader of them would choose (so reading past rank_n
 * shows in the text). The meta file carries the stated entries; the
 * runner derives the filter positions the kit's rule (memfn/src/vrun.c's
 * SECOND FILTER POSITION) gives from them and holds the rendered loads to
 * it. One site in five also states a MALFORMED ranking in a copy (rank_n
 * past the run, a position outside it, a position twice, rank_n past
 * MF_RANK_MAX), which mf_define must refuse.
 *
 *   g2_simd_gen SEED NSITES OUTDIR TARGET     (TARGET a kit target token)
 */
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "memfn.h"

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
 * perturbation: a context stop (every term below the candidate) is CONTEXT;
 * every other one is span 0, BOUNDED. A site stating a class keeps it. (The
 * window facts W0-W2 and R-26's prefix/context facts this once stated left
 * the site at D172 S2 commit 6.) */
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

/* ---- text buffers --------------------------------------------------------- */

typedef struct { char *p; size_t len, cap; long guarded; int open; } tb;

static void tb_put(tb *b, const char *s, size_t n)
{
    if (b->len + n + 1 > b->cap) {
        b->cap = (b->len + n + 1) * 2;
        b->p = realloc(b->p, b->cap);
        if (!b->p) { perror("realloc"); exit(2); }
    }
    memcpy(b->p + b->len, s, n);
    b->len += n;
    b->p[b->len] = 0;
    if (b->open) b->guarded += (long)n;
}

static void sk_puts(void *u, const char *s) { tb_put(u, s, strlen(s)); }
static void sk_vprintf(void *u, const char *fmt, va_list ap)
{
    char tmp[8192];
    int n = vsnprintf(tmp, sizeof tmp, fmt, ap);
    if (n < 0 || (size_t)n >= sizeof tmp) { fprintf(stderr, "g2v: line too long\n"); exit(2); }
    tb_put(u, tmp, (size_t)n);
}
static int sk_cmt_open(void *u, int tier) { (void)u; (void)tier; return 0; }
static void sk_cstr(void *u, const uint8_t *b, size_t n)
{
    for (size_t i = 0; i < n; i++) {
        char e[8];
        if (b[i] == '"' || b[i] == '\\' || b[i] == '?') snprintf(e, sizeof e, "\\%c", b[i]);
        else if (b[i] >= 0x20 && b[i] < 0x7F) snprintf(e, sizeof e, "%c", b[i]);
        else snprintf(e, sizeof e, "\\%03o", b[i]);
        sk_puts(u, e);
    }
}
static int g_nest_err;
static void sk_open(void *u, int level)
{
    tb *b = u;
    (void)level;
    if (b->open || (b->len && b->p[b->len - 1] != '\n')) g_nest_err++;
    b->open = 1;
}
static void sk_close(void *u)
{
    tb *b = u;
    if (!b->open || (b->len && b->p[b->len - 1] != '\n')) g_nest_err++;
    b->open = 0;
}
static void sk_stamp_int(void *u, const char *name, long long v)
{
    (void)u; (void)name; (void)v;
}

static mf_sink sink_of(tb *b, int brackets)
{
    mf_sink s = { .u = b, .puts = sk_puts, .vprintf = sk_vprintf,
                  .cmt_open = sk_cmt_open, .cstr = sk_cstr };
    if (brackets) { s.simd_open = sk_open; s.simd_close = sk_close; }
    return s;
}

static void *ar_alloc(void *u, size_t n) { (void)u; return calloc(1, n ? n : 1); }
static mf_arena g_arena = { NULL, ar_alloc };

/* ---- the generated space -------------------------------------------------- */

static unsigned long long g_rng;
static unsigned rnd(unsigned n)
{
    g_rng = g_rng * 6364136223846793005ull + 1442695040888963407ull;
    return n ? (unsigned)((g_rng >> 33) % n) : 0;
}

/* site classes: POS renders SIMD; every other class must render none */
enum { C_POS, C_EXACT, C_SHORT, C_PORTABLE, C_DENY16, C_DENY32, C_TWO, C_LONG,
       C_NOBRK, C_DENYKB, C_DENYTRIM, C_DENYPAD, C_NCLASS };
static const char *const class_name[C_NCLASS] = {
    "pos", "neg-exact", "neg-short", "neg-portable", "deny-w16", "deny-w32",
    "neg-two", "neg-long", "neg-nobrackets", "deny-kb", "deny-trim", "deny-pad" };

/* ranking modes (the module comment's THE RANKING) */
enum { RM_NONE, RM_ONE_KA, RM_ONE_OTHER, RM_FULL_KA, RM_FULL_ANY, RM_END, RM_PARTIAL, RM_N };
static const char *const rmode_name[RM_N] = {
    "none", "one-ka", "one-other", "full-ka", "full-any", "end", "partial" };

typedef struct {
    unsigned id, cls, L, off, pp, rmode, rank_n;
    uint16_t rank[MF_RANK_MAX];
    uint32_t ppm[MF_RANK_MAX];
    uint8_t run[40], mask[40];
    mf_site site;
    char name[48];
} vsite;

static const char *fn_name_hook(void *u, uint32_t ref)
{
    (void)ref;
    return ((vsite *)u)->name;
}

/* A two-member cube byte pair for position j: (value, mask) with value's
 * free bit clear: a letter's case bit or another single bit. */
static void cube(uint8_t *v, uint8_t *m)
{
    if (rnd(3)) {
        *v = (uint8_t)('A' + rnd(26));
        *m = 0xDF;
    } else {
        int b = (int)rnd(8);
        *m = (uint8_t)~(1u << b);
        *v = (uint8_t)(rnd(256) & *m);
    }
}

static void gen_run(vsite *v, unsigned L, int scan_exact)
{
    v->L = L;
    v->off = rnd(4) == 0 ? 1 + rnd(3) : 0;
    for (unsigned j = 0; j < L; j++) {
        unsigned k = rnd(8);
        if (k < 3) { v->run[j] = (uint8_t)rnd(256); v->mask[j] = 0xFF; }
        else if (k < 7) cube(&v->run[j], &v->mask[j]);
        else { v->mask[j] = (uint8_t)rnd(256); v->run[j] = (uint8_t)(rnd(256) & v->mask[j]); }
    }
    v->pp = rnd(L);
    if (scan_exact) { v->run[v->pp] = (uint8_t)rnd(256); v->mask[v->pp] = 0xFF; }
    else cube(&v->run[v->pp], &v->mask[v->pp]);
    /* the mask must not be all 0xFF for the term's MASKED class; a fully
       exact run is fine too (vrun sits over fn-pair, which only needs the
       scanned position to be a cube) */
}

/* A position of the run other than `ka` (L >= 2). */
static unsigned other_pos(unsigned L, unsigned ka)
{
    unsigned j = rnd(L - 1);
    return j >= ka ? j + 1 : j;
}

/* The ranking of mode v->rmode (a run of L <= MF_RANK_MAX; a longer run, the
 * neg-long class, states none). Entries past rank_n are filled too, with a
 * permutation's tail whose first entry is not the scanned position. */
static void gen_rank(vsite *v)
{
    unsigned L = v->L, perm[MF_RANK_MAX];
    if (L > MF_RANK_MAX) v->rmode = RM_NONE;
    for (unsigned j = 0; j < L && j < MF_RANK_MAX; j++) perm[j] = j;
    for (unsigned j = L < MF_RANK_MAX ? L : MF_RANK_MAX; j-- > 1;) {
        unsigned k = rnd(j + 1), t = perm[j];
        perm[j] = perm[k];
        perm[k] = t;
    }
    unsigned n = L < MF_RANK_MAX ? L : MF_RANK_MAX;
    /* `lead` first, then the rest of perm in order */
    unsigned lead = v->pp;
    switch (v->rmode) {
    case RM_NONE:      v->rank_n = 0; lead = other_pos(L, v->pp); break;
    case RM_ONE_KA:    v->rank_n = 1; break;
    case RM_ONE_OTHER: v->rank_n = 1; lead = other_pos(L, v->pp); break;
    case RM_FULL_KA:   v->rank_n = n; break;
    case RM_FULL_ANY:  v->rank_n = n; lead = perm[0]; break;
    case RM_END:       v->rank_n = n; break;
    case RM_PARTIAL:   v->rank_n = 2 + rnd(n - 1); break;
    }
    unsigned m = 0;
    v->rank[m++] = (uint16_t)lead;
    if (v->rmode == RM_END) {
        unsigned e = rnd(2) ? 0 : L - 1;
        if (e == v->pp) e = e ? 0 : L - 1;
        v->rank[m++] = (uint16_t)e;
    }
    if (v->rmode == RM_ONE_KA && L > 1) {
        /* past rank_n: a position a reader of it would take as the second */
        v->rank[m++] = (uint16_t)other_pos(L, v->pp);
    }
    for (unsigned j = 0; j < n; j++) {
        int seen = 0;
        for (unsigned k = 0; k < m; k++) seen |= v->rank[k] == perm[j];
        if (!seen) v->rank[m++] = (uint16_t)perm[j];
    }
    uint32_t r = 1 + rnd(1000);
    for (unsigned j = 0; j < n; j++) {
        v->ppm[j] = r;
        if (rnd(3)) r += 1 + rnd(20000);   /* else a tie with the next */
    }
}

/* Writes a MALFORMED copy of v's ranking into `p` (kind k of 4); 0 if this
 * run admits none of that kind. */
static int bad_rank(const vsite *v, mf_pred *p, unsigned k)
{
    unsigned L = v->L;
    p->rank_n = (uint8_t)(L < MF_RANK_MAX ? L : MF_RANK_MAX);
    for (unsigned j = 0; j < p->rank_n; j++) p->rank_pos[j] = (uint16_t)j;
    switch (k) {
    case 0: if (L >= MF_RANK_MAX) return 0;
            p->rank_n = (uint8_t)(L + 1); p->rank_pos[L] = 0; return 1;  /* past the run */
    case 1: p->rank_pos[rnd(p->rank_n)] = (uint16_t)(L + rnd(4)); return 1;  /* outside it */
    case 2: p->rank_pos[1] = p->rank_pos[0]; return 1;                     /* twice */
    default: p->rank_n = MF_RANK_MAX + 1; return 1;                        /* > MF_RANK_MAX */
    }
}

static unsigned run_len_of(unsigned i)
{
    static const unsigned small[] = { 2, 3, 4, 5, 6, 7, 8 };
    if (i < 31) return 2 + i;           /* every length 2..32 once */
    return rnd(3) ? small[rnd(7)] : 2 + rnd(31);
}

static void build_site(vsite *v)
{
    mf_site *s = &v->site;
    memset(s, 0, sizeof *s);
    s->abi = MF_SITE_ABI;
    s->form = MF_FORM_FUNC;
    s->op = MF_OP_FIND;
    s->handoff = MF_H_RETURN;
    s->empty = MF_EMPTY_MISS;
    s->ret_pred = MF_NO_PRED;
    s->span_hi = MF_SPAN_UNBOUNDED;
    s->cand_ppm_hi = MF_PPM_FULL;
    s->pred.nterm = 1;
    s->pred.need = MF_REQUIRED;
    s->pred.plan_hint = 0;
    s->pred.plan_pos = (uint16_t)v->pp;
    s->pred.fn_ref = 1;
    s->pred.rank_n = (uint8_t)v->rank_n;
    for (unsigned j = 0; j < MF_RANK_MAX; j++) {
        s->pred.rank_pos[j] = v->rank[j];
        s->pred.rank_ppm[j] = v->ppm[j];
    }
    mf_term *t = &s->pred.term[0];
    t->kind = MF_T_RUN;
    t->offset = (int32_t)v->off;
    t->need = MF_REQUIRED;
    t->run = v->run;
    t->mask = v->mask;
    t->run_len = v->L;
    t->ppm_hi = MF_PPM_FULL;
    if (v->cls == C_TWO) {
        s->pred.nterm = 2;
        mf_term *u = &s->pred.term[1];
        u->kind = MF_T_SET;
        u->offset = (int32_t)(v->off + v->L);
        u->need = MF_REQUIRED;
        u->set[(unsigned)'z' >> 3] = (uint8_t)(1u << ('z' & 7));
        u->ppm_hi = MF_PPM_FULL;
    }
    if (v->id % 7 == 1) s->denies = MF_D_RUN_OVERLAP;   /* the bytes form, 1 in 7 */
    if (v->cls == C_SHORT) s->span_hi = 16 + v->off + v->L - 2;   /* < every reach */
    s->policy = 0;
    s->opts = v->cls == C_DENY16 ? "no-vrun-w16" : v->cls == C_DENY32 ? "no-vrun-w32"
            : v->cls == C_DENYKB ? "no-vrun-kb" : v->cls == C_DENYTRIM ? "no-vrun-trim"
            : v->cls == C_DENYPAD ? "no-vrun-pad" : NULL;
}

/* The target the site's art states: TARGET, or the portable target for the
 * PORTABLE class (-fno-memfn-simd's compile). */
static const mf_target *g_target;
static uint32_t g_inc;   /* the compiled renderings' mf_includes, OR'd */
static const mf_target *art_target_of(const vsite *v)
{
    return v->cls == C_PORTABLE ? mf_portable_target() : g_target;
}

/* 1 iff mf_define accepts site `s` under the name `name` (the hook reads
 * `u`'s name, so `name` is copied there first), in an art of its own. */
static int define_ok(vsite *u, const char *name, const mf_site *s)
{
    char keep[sizeof u->name], want[sizeof u->name];
    snprintf(want, sizeof want, "%s", name);   /* `name` may be u->name itself */
    snprintf(keep, sizeof keep, "%s", u->name);
    snprintf(u->name, sizeof u->name, "%s", want);
    tb bd = { 0 };
    mf_sink sd = sink_of(&bd, 1);
    mf_art *art = mf_art_begin(&g_arena, "g2v_bad", s->denies, NULL, NULL);
    if (mf_art_target(art, art_target_of(u))) return 0;
    mf_hooks h = { 0 };
    h.s = "s"; h.n = "n"; h.lo = "lo"; h.miss = MF_MISS_N;
    h.fn_name = fn_name_hook; h.u = u;
    uint32_t handle = 0;
    int ok = mf_define(art, G2W(s), &h, &sd, &handle) == 0;
    free(bd.p);
    snprintf(u->name, sizeof u->name, "%s", keep);
    return ok;
}

/* MEMFN_FORMS' value, captured from mf_stamps (the kit's own record of
 * what it rendered: read only to hold it to G2's class expectation). */
static void stamp_cap(void *u, const char *name, const char *val)
{
    if (strcmp(name, "MEMFN_FORMS") == 0) snprintf(u, 256, "%s", val);
}

/* Renders site `v` (definition into `def`, its call expression into `call`)
 * in an art of its own at `prefix`; `forms` (256 bytes) gets MEMFN_FORMS. */
static int render(vsite *v, const char *prefix, tb *def, tb *call, int brackets,
                  char *forms)
{
    mf_sink sd = sink_of(def, brackets), sc = sink_of(call, 0);
    mf_art *art = mf_art_begin(&g_arena, prefix, v->site.denies, NULL, NULL);
    if (mf_art_target(art, art_target_of(v))) {
        fprintf(stderr, "g2v: site %u: %s\n", v->id, mf_art_error(art));
        return -1;
    }
    mf_hooks h = { 0 };
    h.s = "s"; h.n = "n"; h.lo = "lo"; h.miss = MF_MISS_N;
    h.fn_name = fn_name_hook; h.u = v;
    uint32_t handle = 0;
    if (mf_define(art, G2W(&v->site), &h, &sd, &handle) || mf_call(art, handle, &h, &sc)) {
        fprintf(stderr, "g2v: site %u (%s) refused: %s\n", v->id, class_name[v->cls],
                mf_art_error(art));
        return -1;
    }
    /* the define's own rule (unit U2): an art that states no target is
       refused at its first define, naming the entry; checked once, on the
       first site's first render (the same site the art above accepted) */
    if (v->id == 0 && forms) {
        tb sdef = { 0 };
        mf_sink ss = sink_of(&sdef, brackets);
        mf_art *bare = mf_art_begin(&g_arena, prefix, v->site.denies, NULL, NULL);
        uint32_t lh = 0;
        int refused = bare && mf_define(bare, G2W(&v->site), &h, &ss, &lh) &&
                      mf_art_error(bare) && strstr(mf_art_error(bare), "mf_art_target");
        free(sdef.p);
        if (!refused) {
            fprintf(stderr, "g2v: an art that states no target was not refused at its first "
                    "define, naming mf_art_target\n");
            return -1;
        }
    }
    /* the compiled rendering's headers (mf_includes), which main writes at
       file scope ahead of the region */
    if (forms) g_inc |= mf_includes(art);
    char cap[256] = "";
    mf_sink st = { .u = cap, .stamp = stamp_cap, .stamp_int = sk_stamp_int };
    if (mf_stamps(art, &st) || mf_art_end(art, NULL)) return -1;
    if (forms) snprintf(forms, 256, "%s", cap);
    return 0;
}

int main(int argc, char **argv)
{
    if (argc != 5) { fprintf(stderr, "usage: g2_simd_gen SEED NSITES OUTDIR TARGET\n"); return 2; }
    char terr[256];
    g_target = mf_target_parse(argv[4], strlen(argv[4]), terr, sizeof terr);
    if (!g_target) { fprintf(stderr, "g2_simd_gen: %s\n", terr); return 2; }
    {
        /* the entry's refusals (unit U2): a copy of a row is no row, NULL is
           none, a second DIFFERENT row is refused and the same one accepted */
        mf_target copy = *g_target;
        const mf_target *other = g_target == mf_portable_target()
                               ? mf_target_parse("x86-64", 6, NULL, 0) : mf_portable_target();
        mf_art *a1 = mf_art_begin(&g_arena, "g2v_t", 0, NULL, NULL);
        mf_art *a2 = mf_art_begin(&g_arena, "g2v_t", 0, NULL, NULL);
        mf_art *a3 = mf_art_begin(&g_arena, "g2v_t", 0, NULL, NULL);
        if (!mf_art_target(a1, &copy) || !mf_art_target(a2, NULL) ||
            mf_art_target(a3, g_target) || mf_art_target(a3, g_target) ||
            !mf_art_target(a3, other) || !mf_art_error(a1) || !mf_art_error(a3)) {
            fprintf(stderr, "g2_simd_gen: mf_art_target's refusals do not hold\n");
            return 1;
        }
    }
    g_rng = strtoull(argv[1], NULL, 10) * 2654435761u + 1;
    unsigned nsites = (unsigned)atoi(argv[2]);
    char path[4096];
    snprintf(path, sizeof path, "%s/g2v_sites.c", argv[3]);
    FILE *c = fopen(path, "w");
    snprintf(path, sizeof path, "%s/g2v_meta.tsv", argv[3]);
    FILE *m = fopen(path, "w");
    if (!c || !m) { perror("fopen"); return 2; }
    fputs("/* generated by memfn/tests/g2/g2_simd_gen.c: do not edit */\n"
          "#include <stddef.h>\n#include <stdint.h>\n#include <string.h>\n"
          "#include \"g2_simd.h\"\n\n", c);
    if (g_target->family) fputs(mf_family_c_of(g_target->family)->guard, c);
    fputs("# id\tclass\tL\toff\tplan_pos\tforms\tguarded_bytes\tw16_alone\tw32_alone"
          "\trmode\trank\tbadrank\tties\tmask\toverlap\n", m);
    vsite *v = calloc(nsites, sizeof *v);
    tb all = { 0 };
    int fails = 0;
    for (unsigned i = 0; i < nsites; i++) {
        v[i].id = i;
        /* the first 64 and 9 in every 20 after are positive; the 10th is
           deny-pad (R-14 follow-up: a positive site whose main path verifies
           by the run compare's words), the 11th deny-trim (R-14: a positive
           site whose verify is the whole run), and the other 9 in 20 cycle
           through the other classes, one each */
        unsigned k = i % 20;
        v[i].cls = i < 64 || k < 9 ? C_POS : k == 9 ? C_DENYPAD : k == 10 ? C_DENYTRIM
                 : C_EXACT + (k - 11);
        gen_run(&v[i], v[i].cls == C_LONG ? 33 + rnd(8) : run_len_of(i), v[i].cls == C_EXACT);
        if (i == 0) {
            /* THE WORST CASE for guarded_max: the longest run the rows take
               (32), the largest offset, every position masked with a value
               and a mask that both escape (`\ooo`, the cstr form's widest) */
            v[i].L = 32;
            v[i].off = 3;
            for (unsigned j = 0; j < 32; j++) { v[i].run[j] = 0x01; v[i].mask[j] = 0x7F; }
            v[i].pp = 31;
        }
        if (i == 0 || i == 1) v[i].rmode = RM_FULL_KA;   /* a masked KB: the widest */
        else v[i].rmode = rnd(RM_N);
        if (i == 1) {
            /* ... and under the run-overlap denial (pcrec-harness `--harness=no-run-overlap`; MF_D_RUN_OVERLAP), where a
               masked run is compared byte by byte (runcmp.c `bytes`), the
               longer text: three-digit masks and values everywhere */
            v[i].L = 32;
            v[i].off = 3;
            for (unsigned j = 0; j < 32; j++) { v[i].run[j] = 0xFE; v[i].mask[j] = 0xFE; }
            v[i].pp = 31;
        }
        gen_rank(&v[i]);
        build_site(&v[i]);
        /* one site in five: a malformed copy of its ranking must be refused,
           and the same copy with its ranking WELL-FORMED (the control) must
           be accepted, so a refusal for any other reason reads as such */
        const char *badrank = "-";
        if (i % 5 == 3) {
            vsite b = v[i];
            snprintf(b.name, sizeof b.name, "g2v_bad%u", i);
            if (bad_rank(&b, &b.site.pred, (i / 5) % 4))
                badrank = !define_ok(&v[i], b.name, &v[i].site) ? "control-refused"
                        : define_ok(&b, b.name, &b.site) ? "accepted" : "refused";
        }
        /* render 1: compiled (unique names) */
        snprintf(v[i].name, sizeof v[i].name, "g2v_f%u", i);
        char pre[32];
        snprintf(pre, sizeof pre, "g2v_p%u", i);
        tb def = { 0 }, call = { 0 };
        char forms[256];
        if (render(&v[i], pre, &def, &call, v[i].cls != C_NOBRK, forms)) {
            fails++;
            continue;
        }
        tb_put(&all, def.p, def.len);
        char w[512];
        snprintf(w, sizeof w,
                 "static size_t g2v_c%u(const unsigned char *s, size_t n, size_t lo)\n"
                 "{\n    return %s;\n}\n\n", i, call.p);
        tb_put(&all, w, strlen(w));
        /* render 2: measured, at pcrec's placeholder prefix (2 bytes) and its
           longest FUNC name (`<p>_reqrun_whole`, integration.md §R4.9.2.5) */
        snprintf(v[i].name, sizeof v[i].name, "%s", "\x01q_reqrun_whole");
        tb mdef = { 0 }, mcall = { 0 };
        if (render(&v[i], "\x01q", &mdef, &mcall, v[i].cls != C_NOBRK, NULL)) {
            fails++;
            continue;
        }
        /* renders 3 to 6: each row ALONE (the other denied), measured the
           same way: a row's own bound covers its block, its arm and the
           selector's #else/#endif (-1: the site's class already denies).
           Each is the largest over the verify's arms, trimmed or the whole
           run's (`no-vrun-trim`), padded or not (`no-vrun-pad`): the bound
           holds whichever arm a caller picks */
        long alone[2] = { -1, -1 };
        static const char *const deny_other[2][4] = {
            { "no-vrun-w32", "no-vrun-w32,no-vrun-trim", "no-vrun-w32,no-vrun-pad",
              "no-vrun-w32,no-vrun-trim,no-vrun-pad" },
            { "no-vrun-w16", "no-vrun-w16,no-vrun-trim", "no-vrun-w16,no-vrun-pad",
              "no-vrun-w16,no-vrun-trim,no-vrun-pad" } };
        for (int r = 0; r < 2 && !v[i].site.opts && v[i].cls == C_POS; r++) {
            for (int t = 0; t < 4; t++) {
                tb adef = { 0 }, acall = { 0 };
                v[i].site.opts = deny_other[r][t];
                if (render(&v[i], "\x01q", &adef, &acall, 1, NULL)) fails++;
                else if (adef.guarded > alone[r]) alone[r] = adef.guarded;
                v[i].site.opts = NULL;
                free(adef.p); free(acall.p);
            }
        }
        fprintf(m, "%u\t%s\t%u\t%u\t%u\t%s\t%ld\t%ld\t%ld\t%s\t", i, class_name[v[i].cls],
                v[i].L, v[i].off, v[i].pp, forms, mdef.guarded, alone[0], alone[1],
                rmode_name[v[i].rmode]);
        for (unsigned j = 0; j < v[i].rank_n; j++) fprintf(m, "%s%u", j ? "," : "", v[i].rank[j]);
        unsigned ties = 0;   /* adjacent stated entries of equal rate */
        for (unsigned j = 1; j < v[i].rank_n; j++) ties += v[i].ppm[j] == v[i].ppm[j - 1];
        fprintf(m, "%s\t%s\t%u\t", v[i].rank_n ? "" : "-", badrank, ties);
        for (unsigned j = 0; j < v[i].L; j++) fprintf(m, "%02x", v[i].mask[j]);
        fprintf(m, "\t%d\n", !!(v[i].site.denies & MF_D_RUN_OVERLAP));
        free(def.p); free(call.p); free(mdef.p); free(mcall.p);
    }
    /* the headers the kit's text needs, at file scope ahead of the region
       (review 2026-11-08 r5 X-1), then the region around the kit's text */
    for (uint32_t bit = 1; bit; bit <<= 1) {
        if (!(g_inc & bit)) continue;
        const char *line = mf_include_c(bit);
        if (!line) { fprintf(stderr, "g2v: include bit 0x%x has no spelling\n", (unsigned)bit); fails++; }
        else fputs(line, c);
    }
    fputs(mf_target_c_of(g_target)->region_open, c);
    fputs("/* G2V KIT TEXT BEGIN */\n", c);
    fputs(all.p ? all.p : "", c);
    fputs("/* G2V KIT TEXT END */\n", c);
    fputs(mf_target_c_of(g_target)->region_close, c);
    fputs("const g2v_site g2v_sites[] = {\n", c);
    for (unsigned i = 0; i < nsites; i++) {
        fprintf(c, "    { %u, %u, %u, %u, g2v_c%u, {", i, v[i].cls, v[i].L, v[i].off, i);
        for (unsigned j = 0; j < v[i].L; j++) fprintf(c, "%s%u", j ? "," : "", v[i].run[j]);
        fputs("}, {", c);
        for (unsigned j = 0; j < v[i].L; j++) fprintf(c, "%s%u", j ? "," : "", v[i].mask[j]);
        fprintf(c, "}, %u },\n", v[i].cls == C_TWO ? 1u : 0u);
    }
    fprintf(c, "};\nconst unsigned g2v_nsites = %u;\n", nsites);
    fclose(c);
    fclose(m);
    if (g_nest_err) { fprintf(stderr, "g2v: %d bracket(s) opened/closed mid-line or nested\n", g_nest_err); fails++; }
    return fails ? 1 : 0;
}
