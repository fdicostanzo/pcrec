/* SPDX-License-Identifier: 0BSD
 * Provenance: original pcrec-memory-functions text (G2's landmark-context
 *   family "pctx", R-55 unit LC-1b, lane lc1b).
 *
 * memfn/tests/g2/g2_pctx_gen.c -- G2'S LANDMARK-CONTEXT FAMILY, THE GENERATOR
 * (the only file of the family that calls the kit; docs/design/memfn/
 * landctx_design.md "G2 tests and sabotage rows": THE GENERATED SPACE, THE
 * MEMBER-LANDMARK SITE, THE PC2 IDENTITY GATE, THE COMMENTS-OPEN RENDER, THE
 * FIREWALL, THE REACH COUNTERS' SOURCE). A SEPARATE stream with its OWN seed
 * constant: g2_pres_gen.c's hash-pinned site stream is untouched.
 *
 * It GENERATES widened presence sites in the statement form of MF_SITE_ABI 31
 * (a member's context: w OPTIONAL one-position terms at offsets -w..-1 before
 * its own term; the run's: w span indexes before position 0), asks the kit
 * (mf_ask), LAYS THE PARTS OUT from the REPLIES as g2_pres_gen.c does (the
 * HEAD = the verified order-0 non-run entry; the derived run part where the
 * run is tested; the verified rest members ascending), defines the site and
 * renders its entry and re-entry uses. Site kinds (its own rng):
 *   member   THE MEMBER-LANDMARK SITE: ASSIGN, ret_pred 0 on the head's byte
 *            part, the run ABSENT or stated and DECLINED (untested), 1-3
 *            members, every one widened with a DISTINCT context, the head (the
 *            kit's pick, rates drawn) often not entry 0;
 *   run      a run landmark: the run tested, ret_pred the derived run part, 0-2
 *            members widened too; THE BODY AXIS: fn-memchr at scan offset k = 0
 *            and k >= 1, fn-pair (a caseless run), fn-every-pos (a REQUIRED run
 *            with no findable position), and fn-mfind under the `mfind` lever;
 *   onmiss   an ON_MISS site whose entries are widened (never asked);
 *   w0       a landmark site whose LANDMARK states no context (w = 0) while
 *            other entries may (never asked; every PCTX record why=role).
 *   A run-landmark site with an ODD id states the caller's deny `no-lone-byte`
 *   (R-58), an even one does not. The PRES row PL tests a needed byte in front
 *   of a tested run, so the run part is no longer the site's only predicate
 *   and vrun, which serves a one-predicate site only, leaves it: the odd sites
 *   keep the older rows' shapes (P2, P3, the SIMD rung), the even ones have
 *   PL's. The id decides, so no draw moved. The odd ones state `no-pair-price`
 *   too (R-60): the price takes a single byte for a pair at the scan position,
 *   and two sites left the SIMD rung with it.
 * w 1..8; per-position sets one member / a cube / wide / all 256; ctx_exact
 * random (moves no byte); omin 0 or negative on runs.
 *
 * Per site, in FRESH arts (same prefix, the same fn_name hook; r254 FIXIND-3):
 *   THE TWIN: the site with every context REMOVED (w = 0): its definition,
 *     uses and helpers, equal-or-not to the widened site's (the join holds
 *     the flag to "expected PC2"); its links, run reply and form must equal
 *     the widened site's (a firewall check, FAIL lines here);
 *   THE COMMENTS-OPEN RENDER (every widened run-landmark site): the widened
 *     site and its twin defined through a sink whose cmt_open writes the opener and
 *     answers 1; records whether the two define texts are equal and whether
 *     the widened comment is the twin's with exactly the PC1 clauses inserted
 *     (W the STATED w; TEXT FACTS), classified by run_comment's branch;
 *   THE FIREWALL CONTROL: mf_ask's class and mf_pres_ports' picks identical
 *     with no context, with the stated context, and with every ctx_exact mark
 *     flipped (exact equality, FAIL lines otherwise).
 * Under env G2PC_G2SITE (the TRACE kit's run) `G2SITE id=N art=A` is printed
 * on stderr right after the ANSWER define, A the answer art's trace id (the
 * count of arts begun, which is the trace build's own numbering); the join
 * credits a record to site N only if it names art A.
 *
 * Writes OUT/g2c_sites.c (the kit's text, the entry/re-entry wrappers and
 * the g2c_sites table, g2_pctx.h) and OUT/g2c_stated.tsv (one line per site:
 * its STATED facts, the twin/comment flags and the answer art, for the join).
 *
 *   g2_pctx_gen SEED NSITES OUTDIR TARGET LEVER ON_MISS_LEAVES DENY
 *     LEVER 0|1 (1: every art under the test-only lever `mfind`)
 *     DENY  0 | pres-ctx (every site opts no-pres-ctx) | pab (no-precheck-assign-byte)
 */
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "memfn.h"
#include "g2_pctx.h"

_Static_assert(G2C_MAXBACK == MF_MAX_BACK, "g2_pctx.h restates MF_MAX_BACK");

#define MAXRUN 10

/* ---- text ------------------------------------------------------------------- */

typedef struct { char *p; size_t len, cap; } buf;

static void bput(buf *b, const char *s, size_t n)
{
    if (b->len + n + 1 > b->cap) {
        b->cap = (b->len + n + 1) * 2;
        b->p = realloc(b->p, b->cap);
        if (!b->p) { perror("realloc"); exit(2); }
    }
    memcpy(b->p + b->len, s, n);
    b->len += n;
    b->p[b->len] = 0;
}
static void bputs(buf *b, const char *s) { bput(b, s, strlen(s)); }
static void bvprintf(buf *b, const char *fmt, va_list ap)
{
    char tmp[16384];
    int k = vsnprintf(tmp, sizeof tmp, fmt, ap);
    if (k < 0 || (size_t)k >= sizeof tmp) { fprintf(stderr, "g2c: line too long\n"); exit(2); }
    bput(b, tmp, (size_t)k);
}
static void bprintf(buf *b, const char *fmt, ...) __attribute__((format(printf, 2, 3)));
static void bprintf(buf *b, const char *fmt, ...)
{
    va_list ap;
    va_start(ap, fmt);
    bvprintf(b, fmt, ap);
    va_end(ap);
}
static const char *bstr(const buf *b) { return b->p ? b->p : ""; }
static int beq(const buf *a, const buf *b) { return !strcmp(bstr(a), bstr(b)); }

/* the family's sink: every comment gate CLOSED (g2_pres_gen.c's) */
static void sk_puts(void *u, const char *s) { bputs(u, s); }
static void sk_vprintf(void *u, const char *fmt, va_list ap) { bvprintf(u, fmt, ap); }
static int  sk_cmt_open(void *u, int tier) { (void)u; (void)tier; return 0; }
static void sk_cmt_close(void *u) { (void)u; }
static void sk_cstr(void *u, const uint8_t *bytes, size_t len)
{
    for (size_t i = 0; i < len; i++) bprintf(u, "\\%03o", bytes[i]);
}
static void sk_open(void *u, int level) { (void)u; (void)level; }
static void sk_close(void *u) { (void)u; }
static mf_sink mk_sink(buf *b)
{
    mf_sink s;
    memset(&s, 0, sizeof s);
    s.u = b;
    s.puts = sk_puts; s.vprintf = sk_vprintf; s.cmt_open = sk_cmt_open; s.cmt_close = sk_cmt_close;
    s.cstr = sk_cstr; s.simd_open = sk_open; s.simd_close = sk_close;
    return s;
}

/* THE COMMENTS-OPEN SINK (r253 CHECKS-3): cmt_open writes the opener and
   answers OPEN; the comment's bytes are also kept apart (`cmt`) */
typedef struct { buf all, cmt; int in; } cbuf;
static void ck_put(cbuf *c, const char *s) { bputs(&c->all, s); if (c->in) bputs(&c->cmt, s); }
static void ck_puts(void *u, const char *s) { ck_put(u, s); }
static void ck_vprintf(void *u, const char *fmt, va_list ap)
{
    buf t = { 0 };
    bvprintf(&t, fmt, ap);
    ck_put(u, bstr(&t));
    free(t.p);
}
static int ck_cmt_open(void *u, int tier) { (void)tier; cbuf *c = u; c->in = 1; ck_put(c, "/*"); return 1; }
static void ck_cmt_close(void *u) { cbuf *c = u; ck_put(c, " */\n"); c->in = 0; }
static void ck_cstr(void *u, const uint8_t *bytes, size_t len)
{
    char t[8];
    for (size_t i = 0; i < len; i++) { snprintf(t, sizeof t, "\\%03o", bytes[i]); ck_put(u, t); }
}
static mf_sink mk_csink(cbuf *c)
{
    mf_sink s;
    memset(&s, 0, sizeof s);
    s.u = c;
    s.puts = ck_puts; s.vprintf = ck_vprintf; s.cmt_open = ck_cmt_open; s.cmt_close = ck_cmt_close;
    s.cstr = ck_cstr; s.simd_open = sk_open; s.simd_close = sk_close;
    return s;
}

static void *ar_alloc(void *u, size_t n) { (void)u; return calloc(1, n ? n : 1); }
static mf_arena g_arena = { NULL, ar_alloc };

/* ---- the family's OWN random stream (never g2_pres_gen.c's) ------------------- */

static unsigned long long g_rng;
static unsigned rnd(unsigned n)
{
    g_rng = g_rng * 6364136223846793005ull + 1442695040888963407ull;
    return n ? (unsigned)((g_rng >> 33) % n) : 0;
}

static void set_add(uint8_t s[32], unsigned b) { s[b >> 3] |= (uint8_t)(1u << (b & 7)); }
static int set_has(const uint8_t s[32], unsigned b) { return s[b >> 3] >> (b & 7) & 1; }
static unsigned set_count(const uint8_t s[32])
{
    unsigned k = 0;
    for (unsigned i = 0; i < 32; i++) k += (unsigned)__builtin_popcount(s[i]);
    return k;
}
static int set_first(const uint8_t s[32])
{
    for (unsigned b = 0; b < 256; b++) if (set_has(s, b)) return (int)b;
    return -1;
}

/* ---- a generated site ------------------------------------------------------------ */

enum { K_MEMBER, K_RUN, K_ONMISS, K_W0 };
static const char *const kind_name[] = { "member", "run", "onmiss", "w0" };
enum { B_NONE, B_MEMCHR0, B_MEMCHRK, B_MIXED, B_PAIR, B_EVERY, B_DECLINED };

typedef struct {
    int      id, kind, lmrun;           /* lmrun: the landmark is the run (run, or onmiss/w0 drawn so) */
    int      body, required, rates;
    unsigned L;                         /* 0: no run stated */
    uint8_t  rset[MAXRUN][32];
    unsigned nm;
    uint8_t  mem[3];                    /* stated in DESCENDING byte order (req_pres_spans' shape) */
    int32_t  omin;
    int      kdraw;
    uint32_t rate[256];
    unsigned w[4];                      /* per STATED entry: members 0..nm-1, the run nm */
    uint8_t  ctx[4][MF_MAX_BACK][32];   /* ctx[e][j]: offset j - w */
    uint8_t  exact[4];
    char     name[40];
} csite;

static const mf_target *g_target;
static int g_lever, g_oml = 1, g_g2site, g_fails;
static const char *g_deny = "0";
static const char *g_tag;
static unsigned g_arts;                 /* arts begun: the trace build's art= numbering */
static uint32_t g_inc;

static void fail(int id, const char *what, const char *why)
{
    g_fails++;
    fprintf(stdout, "FAIL g2c %s site %d: %s%s%s\n", g_tag, id, what, why ? ": " : "", why ? why : "");
}

static mf_art *art_of(const char *prefix, const mf_analysis *an)
{
    mf_art *art = mf_art_begin(&g_arena, prefix, 0, NULL, an);
    g_arts++;
    if (!art || mf_art_target(art, g_target)) return NULL;
    if (g_lever && mf_lever(art, "mfind")) return NULL;
    return art;
}

static const char *fn_name_hook(void *u, uint32_t fn_ref)
{
    csite *g = u;
    return fn_ref == 1 ? g->name : "g2c_badref";
}

/* a context position: one member, a two-member cube, a wide set, or all 256 */
static long g_shape[4];
static void ctx_pos(uint8_t s[32])
{
    memset(s, 0, 32);
    unsigned r = rnd(20), sh = r < 7 ? 0 : r < 12 ? 1 : r < 18 ? 2 : 3;
    unsigned b = rnd(3) ? 'a' + rnd(26) : rnd(256);
    g_shape[sh]++;
    switch (sh) {
    case 0: set_add(s, b); break;
    case 1: set_add(s, b); set_add(s, b ^ (1u << rnd(8))); break;
    case 2: for (unsigned n = 3 + rnd(60); set_count(s) < n;) set_add(s, rnd(3) ? 'a' + rnd(26) : rnd(256)); break;
    default: memset(s, 0xFF, 32); break;
    }
}

static void draw_ctx(csite *g, unsigned e)
{
    for (;;) {
        g->w[e] = 1 + rnd(MF_MAX_BACK);
        for (unsigned j = 0; j < g->w[e]; j++) ctx_pos(g->ctx[e][j]);
        g->exact[e] = (uint8_t)rnd(1u << g->w[e]);
        int dup = 0;                    /* DISTINCT contexts per entry */
        for (unsigned f = 0; f < e && !dup; f++)
            dup = g->w[f] == g->w[e] && !memcmp(g->ctx[f], g->ctx[e], g->w[e] * 32u);
        if (!dup) return;
    }
}

static void wide_set(uint8_t s[32])
{
    memset(s, 0, 32);
    for (unsigned n = 3 + rnd(20); set_count(s) < n;) set_add(s, rnd(2) ? 'a' + rnd(26) : rnd(256));
}

/* the run AS STATED, by its BODY draw */
static void gen_run(csite *g)
{
    memset(g->rset, 0, sizeof g->rset);
    unsigned na = 2 + rnd(5), alpha[6];
    for (unsigned i = 0; i < na; i++) alpha[i] = rnd(4) ? 'a' + rnd(26) : '0' + rnd(10);
    switch (g->body) {
    case B_EVERY:
    case B_DECLINED:
        g->L = 2 + rnd(4);
        for (unsigned j = 0; j < g->L; j++) wide_set(g->rset[j]);
        break;
    case B_PAIR:
        g->L = 2 + rnd(7);
        for (unsigned j = 0; j < g->L; j++) {
            unsigned b = 'a' + rnd(26);
            set_add(g->rset[j], b); set_add(g->rset[j], b & 0xDF);
        }
        break;
    default:
        g->L = 2 + rnd(8);
        for (unsigned j = 0; j < g->L; j++) set_add(g->rset[j], alpha[rnd(na)]);
        if (g->body == B_MEMCHR0) {     /* position 0's byte its own, so the rates can make it the scan */
            memset(g->rset[0], 0, 32);
            set_add(g->rset[0], '0' + rnd(10));
            for (unsigned j = 1; j < g->L; j++)
                if (set_has(g->rset[j], (unsigned)set_first(g->rset[0]))) { memset(g->rset[j], 0, 32); set_add(g->rset[j], 'z'); }
        }
        if (g->body == B_MIXED) wide_set(g->rset[1 + rnd(g->L - 1)]);
        break;
    }
}

static void gen_rates(csite *g)
{
    for (unsigned b = 0; b < 256; b++) g->rate[b] = 0;
    if (g->rates == 0) return;
    if (g->body == B_MEMCHR0) {         /* position 0's byte the rarest: the scan at k = 0 */
        for (unsigned b = 0; b < 256; b++) g->rate[b] = 3800;
        for (unsigned j = 0; j < g->L; j++)
            for (unsigned b = 0; b < 256; b++) if (set_has(g->rset[j], b)) g->rate[b] = 9000 + rnd(1000);
        g->rate[set_first(g->rset[0])] = 3;
        for (unsigned i = 0; i < g->nm; i++) g->rate[g->mem[i]] = 50000;
        return;
    }
    for (unsigned b = 0; b < 256; b++) g->rate[b] = rnd(2000);
    for (unsigned j = 0; j < g->L; j++)
        for (unsigned b = 0; b < 256; b++) if (set_has(g->rset[j], b)) g->rate[b] = rnd(200000);
    for (unsigned i = 0; i < g->nm; i++) g->rate[g->mem[i]] = rnd(200000);
}

/* ---- the statement -------------------------------------------------------------- */

/* two slots, so the widened statement and its twin live side by side */
static mf_pred g_ps[2][4];
static mf_walt g_ra[2];
static mf_wspan g_rw[2];
static uint8_t g_rws[2][MF_MAX_BACK + MAXRUN][32];
static uint32_t g_rwt[2][MF_MAX_BACK + MAXRUN];

/* the pspans of `g` into slot `k`: with its contexts (withctx), every
   ctx_exact mark flipped (flip); returns npspan */
static unsigned state(const csite *g, int k, int withctx, int flip)
{
    mf_need need = g->required ? MF_REQUIRED : MF_OPTIONAL;
    mf_pred *ps = g_ps[k];
    memset(ps, 0, sizeof g_ps[k]);
    unsigned e = 0;
    for (; e < g->nm; e++) {
        unsigned w = withctx ? g->w[e] : 0;
        for (unsigned j = 0; j < w; j++) {
            mf_term *t = &ps[e].term[j];
            t->kind = MF_T_SET;
            t->offset = (int32_t)j - (int32_t)w;
            t->need = MF_OPTIONAL;
            t->ppm_hi = MF_PPM_FULL;
            memcpy(t->set, g->ctx[e][j], 32);
        }
        mf_term *t = &ps[e].term[w];
        t->kind = MF_T_SET;
        t->need = need;
        set_add(t->set, g->mem[e]);
        t->ppm_hi = MF_PPM_FULL;
        ps[e].nterm = (uint8_t)(w + 1);
        ps[e].member_order = e == g->nm - 1 ? (uint16_t)g->nm : (uint16_t)MF_ORDER_UNKNOWN;
        if (w) ps[e].ctx_exact = (uint8_t)(flip ? ~g->exact[e] & ((1u << w) - 1u) : g->exact[e]);
    }
    if (g->L) {
        unsigned w = withctx ? g->w[e] : 0;
        mf_wspan *rw = &g_rw[k];
        memset(rw, 0, sizeof *rw);
        memset(g_rws[k], 0, sizeof g_rws[k]);
        memset(g_rwt[k], 0, sizeof g_rwt[k]);
        for (unsigned j = 0; j < w; j++) memcpy(g_rws[k][j], g->ctx[e][j], 32);
        for (unsigned j = 0; j < g->L; j++) memcpy(g_rws[k][w + j], g->rset[j], 32);
        rw->start = -(int32_t)w;
        rw->len = (uint16_t)(g->L + w);
        rw->set = (const uint8_t (*)[32])g_rws[k];
        rw->table_ref = g_rwt[k];
        rw->verify = MF_VERIFY_NO;
        rw->core = MF_CORE_STATED;
        rw->core_lo = 0;
        rw->core_len = rw->len;
        g_ra[k] = (mf_walt){ MF_ENTRY_NONE, 1, rw };
        ps[e].nalt = 1;
        ps[e].alts = &g_ra[k];
        ps[e].wfloor = MF_WFLOOR_SUBJECT;
        ps[e].omin = g->omin;
        if (w) ps[e].ctx_exact = (uint8_t)(flip ? ~g->exact[e] & ((1u << w) - 1u) : g->exact[e]);
        e++;
    }
    for (unsigned i = 0; i < e; i++) {
        ps[i].need = need;
        ps[i].plan_hint = MF_NO_PRED;
        ps[i].span_class = MF_SPAN_PRESENCE;
    }
    return e;
}

static mf_rows *ask_rows(const mf_site *s)
{
    static mf_rows r;
    free(r.proof);
    memset(&r, 0, sizeof r);
    uint32_t pc = 0, nc = 0;
    if (mf_rows_need(s, &pc, &nc)) pc = 0;
    r.proof_cap = pc;
    r.proof = calloc(pc + 1, sizeof *r.proof);
    if (!r.proof) { perror("calloc"); exit(2); }
    return &r;
}

/* THE FIREWALL's class compare: every by-value member, the rows over proof_n */
static int class_eq(const mf_class *a, const mf_class *b)
{
    if (a->v != b->v || a->exists != b->exists || a->libc_free != b->libc_free ||
        memcmp(a->proven0, b->proven0, 32) || a->includes != b->includes || a->npres != b->npres ||
        memcmp(a->proven_prev, b->proven_prev, 32) || memcmp(&a->run, &b->run, sizeof a->run) ||
        a->proof_n != b->proof_n || a->pres_lone != b->pres_lone)
        return 0;
    for (unsigned i = 0; i < a->npres; i++)
        if (memcmp(&a->pres[i], &b->pres[i], sizeof a->pres[i]) || a->pres_row[i] != b->pres_row[i] ||
            a->pres_led[i] != b->pres_led[i])
            return 0;
    for (unsigned i = 0; i < a->proof_n; i++)
        if (memcmp(a->proof[i], b->proof[i], 32)) return 0;
    return 1;
}

/* ---- the comments-open render's text facts (TEXT FACTS) ---------------------- */

static const char *branch_of(const char *c)
{
    if (!*c) return "nocmt";
    if (strstr(c, "no position is searched")) return "scanless";
    if (strstr(c, "and a set test at each of positions")) return "nterm";
    if (strstr(c, "MASKED")) return "masked";
    if (strstr(c, "may begin inside")) return "stretch";
    if (strstr(c, "begins inside")) return "whole";
    return "other";
}

/* `src` with `ins` inserted after (after=1) or before the first `at`; 0 if absent */
static int insert_at(buf *out, const char *src, const char *at, int after, const char *ins)
{
    const char *p = strstr(src, at);
    if (!p) return 0;
    size_t cut = (size_t)(p - src) + (after ? strlen(at) : 0);
    out->len = 0;
    bput(out, src, cut);
    bputs(out, ins);
    bputs(out, src + cut);
    return 1;
}

/* the twin's (PC2) comment with exactly the PC1 clauses inserted, W the STATED w */
static int pc1_form(const char *twin, unsigned w, buf *out)
{
    char a[96], b[96];
    buf t = { 0 };
    snprintf(a, sizeof a, " AND its %u-position stated left context holds", w);
    int ok = insert_at(&t, twin, "[pos, n)", 1, a);
    if (ok && !strcmp(branch_of(twin), "scanless")) {
        snprintf(b, sizeof b, ", and a test of the %u context positions below it", w);
        ok = insert_at(out, bstr(&t), ".\n * The search entry answers NOMATCH", 0, b);
    } else if (ok) {
        snprintf(b, sizeof b, " and of the %u context positions", w);
        ok = insert_at(out, bstr(&t), " per hit", 0, b);
    }
    free(t.p);
    return ok;
}

/* ---- one site ------------------------------------------------------------------- */

typedef struct {
    int      rendered, assign, lm, head, tested, has_scan, scan;
    unsigned ver_lo, ver_len, nmem;
    uint8_t  mem[8];
    int      twin_eq;
    const char *branch;
    int      cmt_eq, cmt_pc1ok;
    unsigned art;
} cout;

static long g_n[4], g_skip[4], g_lm_not0, g_twins, g_twin_eq, g_fw, g_cmts, g_k0, g_k1, g_body[7], g_dec,
            g_runabsent, g_negomin,
            g_nolone, g_ledrun;     /* run-landmark sites: denying PL; the others with a member in front of the run */

/* the sites that deny the PRES row PL (this file's header) */
static int no_lone(const csite *g) { return g->kind == K_RUN && (g->id & 1); }

static void site_base(mf_site *s, const csite *g)
{
    memset(s, 0, sizeof *s);
    s->abi = MF_SITE_ABI;
    s->ret_pred = MF_NO_PRED;
    s->span_hi = MF_SPAN_UNBOUNDED;
    s->cand_ppm_hi = MF_PPM_FULL;
    s->pred.plan_hint = MF_NO_PRED;
    s->body = MF_BODY_ONESHOT;
    s->form = MF_FORM_STMT;
    s->op = MF_OP_ALL_PRESENT;
    s->handoff = MF_H_ON_MISS;
    s->empty = MF_EMPTY_MISS;
    s->use = MF_USE_ENTRY;
    s->site_kind = g->required ? MF_SK_VM_ATTEMPT : MF_SK_DFA_SCAN;
    s->on_miss_leaves = (uint8_t)g_oml;
    int nolone = no_lone(g);
    s->opts = !strcmp(g_deny, "pres-ctx") ? (nolone ? "no-pres-ctx,no-lone-byte,no-pair-price" : "no-pres-ctx")
            : !strcmp(g_deny, "pab") ? (nolone ? "no-precheck-assign-byte,no-lone-byte,no-pair-price" : "no-precheck-assign-byte")
            : nolone ? "no-lone-byte,no-pair-price" : NULL;
    s->pres_proof = (mf_pres_proof){ -1, 0, 0, 1 };
}

/* define + entry (+ re-entry) + helpers of `s` in a FRESH art into the four bufs */
static int render_all(csite *g, const mf_site *s, const char *pfx, const mf_analysis *anp, int assign,
                      buf *def, buf *ent, buf *ree, buf *hl, mf_result *dr, const char *what)
{
    mf_art *art = art_of(pfx, anp);
    if (!art) { fail(g->id, what, "the art refused its target or lever"); return -1; }
    mf_hooks h;
    memset(&h, 0, sizeof h);
    h.fn_name = fn_name_hook; h.u = g; h.start = "search_from";
    mf_sink sd = mk_sink(def), se = mk_sink(ent), sr = mk_sink(ree), sh = mk_sink(hl);
    uint32_t hd;
    mf_result res;
    if (mf_define(art, s, &h, &sd, &hd)) { fail(g->id, what, mf_art_error(art)); return -1; }
    if (mf_defined(art, hd, dr)) { fail(g->id, what, mf_art_error(art)); return -1; }
    mf_hooks u;
    memset(&u, 0, sizeof u);
    u.s = "subject"; u.n = "subject_length"; u.lo = "search_from"; u.indent = "    ";
    u.on_miss = "return 0;"; u.fn_name = fn_name_hook; u.u = g;
    if (assign) { u.result = "handoff_position"; u.result_decl = "size_t "; u.miss = MF_MISS_N; }
    if (mf_use(art, hd, &u, &se, &res)) { fail(g->id, what, mf_art_error(art)); return -1; }
    if (assign) {
        mf_hooks r = u;
        r.lo = "posvar"; r.result = "landmark_position"; r.result_decl = NULL;
        if (mf_use(art, hd, &r, &sr, &res)) { fail(g->id, what, mf_art_error(art)); return -1; }
    }
    if (mf_flush_helpers(art, &sh)) { fail(g->id, what, mf_art_error(art)); return -1; }
    if (mf_art_end(art, NULL)) { fail(g->id, what, mf_art_error(art)); return -1; }
    return 0;
}

/* the comments-open define of `s` in a FRESH art (never ended: one define, no use) */
static int render_cmt(csite *g, const mf_site *s, const char *pfx, const mf_analysis *anp, cbuf *c)
{
    mf_art *art = art_of(pfx, anp);
    if (!art) { fail(g->id, "comments-open render", "the art"); return -1; }
    mf_hooks h;
    memset(&h, 0, sizeof h);
    h.fn_name = fn_name_hook; h.u = g; h.start = "search_from";
    mf_sink sc = mk_csink(c);
    uint32_t hd;
    if (mf_define(art, s, &h, &sc, &hd)) { fail(g->id, "comments-open render", mf_art_error(art)); return -1; }
    return 0;
}

static void one_site(csite *g, buf *fs, cout *o)
{
    memset(o, 0, sizeof *o);
    o->lm = -1;
    mf_akind kd;
    memset(&kd, 0, sizeof kd);
    kd.tag = "byte-rate"; kd.version = 1; kd.present = MF_KIND_PRESENT; kd.digest = 1; kd.payload = g->rate;
    mf_analysis an = { MF_ANALYSIS_LIST_V, 1, &kd };
    const mf_analysis *anp = g->rates ? &an : NULL;
    char pfx[32];
    snprintf(pfx, sizeof pfx, "g2c%d", g->id);
    snprintf(g->name, sizeof g->name, "g2c%d_r1", g->id);

    mf_site s;
    site_base(&s, g);
    s.npspan = (uint16_t)state(g, 0, 1, 0);
    s.pspans = g_ps[0];
    unsigned run = g->L ? g->nm : 4;
    mf_hooks h;
    memset(&h, 0, sizeof h);
    h.fn_name = fn_name_hook; h.u = g; h.start = "search_from";

    mf_art *art = art_of(pfx, anp);
    unsigned answer_art = g_arts;
    if (!art) { fail(g->id, "the art", "refused its target or lever"); return; }
    mf_class c;
    memset(&c, 0, sizeof c);
    if (mf_ask(art, &s, &h, &c, ask_rows(&s))) { fail(g->id, "mf_ask", "refused"); return; }
    int tested = g->L && c.pres[run].verify;
    int head = -1;
    for (unsigned i = 0; i < g->nm; i++)
        if (c.pres[i].verify && c.pres[i].order == 0) head = (int)i;

    /* the kind's preconditions, read off the reply */
    int lmrun = g->kind == K_RUN || ((g->kind == K_ONMISS || g->kind == K_W0) && g->lmrun);
    if ((lmrun && !tested) || (!lmrun && (head < 0 || tested))) {
        g_skip[g->kind]++;
        return;
    }
    int lm = lmrun ? (int)run : head;
    if (g->kind == K_W0) {              /* the LANDMARK unwidened; the reply must not move */
        g->w[lm] = 0;
        s.npspan = (uint16_t)state(g, 0, 1, 0);
        mf_class c2;
        memset(&c2, 0, sizeof c2);
        if (mf_ask(art, &s, &h, &c2, ask_rows(&s)) || !class_eq(&c, &c2)) {
            fail(g->id, "FIREWALL", "the landmark's context removed moves mf_ask's class");
            return;
        }
    }

    /* THE LAYOUT: the head, the derived run part where tested, the rest ascending */
    static mf_pred preds[1 + 1 + 4];
    memset(preds, 0, sizeof preds);
    unsigned np = 0;
    if (head >= 0) {
        mf_need gn = tested ? (g->required ? MF_REQUIRED : MF_OPTIONAL) : MF_REQUIRED;
        o->mem[o->nmem++] = g->mem[head];
        preds[np].nterm = 1;
        preds[np].need = gn;
        preds[np].term[0].kind = MF_T_SET;
        preds[np].term[0].need = gn;
        set_add(preds[np].term[0].set, g->mem[head]);
        preds[np].term[0].ppm_hi = MF_PPM_FULL;
        np++;
    }
    int keepi = -1;
    if (tested) {
        preds[np].fn_ref = 1;
        if (lmrun && g->kind != K_ONMISS) keepi = (int)np;
        np++;
    }
    for (unsigned x = 0; x < 256; x++)
        for (unsigned i = 0; i < g->nm; i++) {
            if (!c.pres[i].verify || c.pres[i].order != 2 || g->mem[i] != x) continue;
            o->mem[o->nmem++] = (uint8_t)x;
            preds[np].nterm = 1;
            preds[np].need = MF_REQUIRED;
            preds[np].term[0].kind = MF_T_SET;
            preds[np].term[0].need = MF_REQUIRED;
            set_add(preds[np].term[0].set, x);
            preds[np].term[0].ppm_hi = MF_PPM_FULL;
            np++;
        }
    if (!lmrun && g->kind != K_ONMISS) keepi = 0;   /* the member landmark: the head's byte part */
    s.npred = (uint16_t)np;
    s.preds = preds;
    s.handoff = keepi >= 0 ? MF_H_ASSIGN : MF_H_ON_MISS;
    s.ret_pred = keepi >= 0 ? (uint8_t)keepi : MF_NO_PRED;
    s.head_max = keepi >= 0 ? (int64_t)(lmrun ? g->omin : 0) + g->kdraw : 0;
    o->assign = keepi >= 0;
    o->lm = g->kind == K_ONMISS ? -1 : lm;
    o->head = head;
    o->tested = tested;

    buf def = { 0 }, ent = { 0 }, ree = { 0 }, hl = { 0 };
    mf_sink sd = mk_sink(&def), se = mk_sink(&ent), sr = mk_sink(&ree), sh = mk_sink(&hl);
    uint32_t handle;
    if (mf_define(art, &s, &h, &sd, &handle)) { fail(g->id, "mf_define", mf_art_error(art)); return; }
    if (g_g2site) fprintf(stderr, "G2SITE id=%d art=%u\n", g->id, answer_art);
    o->art = answer_art;
    mf_result dr;
    if (mf_defined(art, handle, &dr)) { fail(g->id, "mf_defined", mf_art_error(art)); return; }
    if (memcmp(&dr.cls.run, &c.run, sizeof c.run)) { fail(g->id, "the run reply", "mf_defined's differs from mf_ask's"); return; }
    o->has_scan = dr.cls.run.has_scan;
    o->scan = dr.cls.run.scan;
    o->ver_lo = dr.cls.run.ver_lo;
    o->ver_len = dr.cls.run.ver_len;
    mf_hooks u;
    memset(&u, 0, sizeof u);
    u.s = "subject"; u.n = "subject_length"; u.lo = "search_from"; u.indent = "    ";
    u.on_miss = "return 0;"; u.fn_name = fn_name_hook; u.u = g;
    if (o->assign) { u.result = "handoff_position"; u.result_decl = "size_t "; u.miss = MF_MISS_N; }
    mf_result res;
    if (mf_use(art, handle, &u, &se, &res)) { fail(g->id, "mf_use (entry)", mf_art_error(art)); return; }
    if (o->assign) {
        mf_hooks r = u;
        r.lo = "posvar"; r.result = "landmark_position"; r.result_decl = NULL;
        if (mf_use(art, handle, &r, &sr, &res)) { fail(g->id, "mf_use (re-entry)", mf_art_error(art)); return; }
    }
    if (mf_flush_helpers(art, &sh)) { fail(g->id, "mf_flush_helpers", mf_art_error(art)); return; }
    g_inc |= mf_includes(art);
    if (mf_art_end(art, NULL)) { fail(g->id, "mf_art_end", mf_art_error(art)); return; }

    /* THE TWIN (w = 0 on every entry), its own fresh art */
    mf_site t = s;
    t.npspan = (uint16_t)state(g, 1, 0, 0);
    t.pspans = g_ps[1];
    {
        buf d2 = { 0 }, e2 = { 0 }, r2 = { 0 }, h2 = { 0 };
        mf_result tr;
        if (!render_all(g, &t, pfx, anp, o->assign, &d2, &e2, &r2, &h2, &tr, "the twin")) {
            g_twins++;
            o->twin_eq = beq(&def, &d2) && beq(&ent, &e2) && beq(&ree, &r2) && beq(&hl, &h2);
            g_twin_eq += o->twin_eq;
            if (memcmp(&tr.cls.run, &dr.cls.run, sizeof tr.cls.run) || tr.cls.npres != dr.cls.npres ||
                memcmp(tr.cls.pres, dr.cls.pres, dr.cls.npres * sizeof *dr.cls.pres) ||
                strcmp(tr.form_id, dr.form_id))
                fail(g->id, "FIREWALL", "the twin's links, run reply or form differ from the widened site's");
        }
        free(d2.p); free(e2.p); free(r2.p); free(h2.p);
    }

    /* THE COMMENTS-OPEN RENDER: every widened RUN-landmark site and its twin */
    o->branch = "-";
    if (lmrun && g->kind == K_RUN && g->w[lm]) {
        cbuf cw = { 0 }, ct = { 0 };
        if (!render_cmt(g, &s, pfx, anp, &cw) && !render_cmt(g, &t, pfx, anp, &ct)) {
            g_cmts++;
            o->branch = branch_of(bstr(&ct.cmt));
            o->cmt_eq = beq(&cw.all, &ct.all);
            buf want = { 0 };
            o->cmt_pc1ok = *bstr(&ct.cmt) && pc1_form(bstr(&ct.cmt), g->w[lm], &want) && beq(&want, &cw.cmt);
            free(want.p);
        }
        free(cw.all.p); free(cw.cmt.p); free(ct.all.p); free(ct.cmt.p);
    }

    /* THE FIREWALL CONTROL: no context, the stated context, every mark flipped */
    {
        mf_art *fa = art_of(pfx, anp);
        mf_site sf = s;
        sf.npspan = (uint16_t)state(g, 1, 1, 1);
        sf.pspans = g_ps[1];
        mf_class c0, c1, c2;
        mf_pres_picks p0, p1, p2;
        memset(&c0, 0, sizeof c0); memset(&c1, 0, sizeof c1); memset(&c2, 0, sizeof c2);
        memset(&p0, 0, sizeof p0); memset(&p1, 0, sizeof p1); memset(&p2, 0, sizeof p2);
        static mf_rows r0, r1, r2;
        static uint8_t pr0[4096][32], pr1[4096][32], pr2[4096][32];
        r0.proof = pr0; r1.proof = pr1; r2.proof = pr2;
        r0.proof_cap = r1.proof_cap = r2.proof_cap = 4096;
        int a1 = fa ? mf_ask(fa, &s, &h, &c1, &r1) : -9;
        int a2 = fa ? mf_ask(fa, &sf, &h, &c2, &r2) : -9;
        sf.npspan = (uint16_t)state(g, 1, 0, 0);
        int a0 = fa ? mf_ask(fa, &sf, &h, &c0, &r0) : -9;
        int q0 = fa ? mf_pres_ports(fa, &sf, NULL, NULL, &p0) : -9;
        int q1 = fa ? mf_pres_ports(fa, &s, NULL, NULL, &p1) : -9;
        sf.npspan = (uint16_t)state(g, 1, 1, 1);
        int q2 = fa ? mf_pres_ports(fa, &sf, NULL, NULL, &p2) : -9;
        g_fw++;
        if (a0 || a1 || a2 || !class_eq(&c0, &c1) || !class_eq(&c0, &c2))
            fail(g->id, "FIREWALL", "mf_ask's class moves with the stated context or its exact marks");
        if (q0 != q1 || q0 != q2 || memcmp(&p0, &p1, sizeof p0) || memcmp(&p0, &p2, sizeof p0))
            fail(g->id, "FIREWALL", "mf_pres_ports' picks move with the stated context or its exact marks");
        if (fa) mf_art_end(fa, NULL);
        state(g, 1, 0, 0);
    }

    /* the census */
    g_n[g->kind]++;
    g_lm_not0 += !lmrun && g->kind == K_MEMBER && head > 0;
    if (lmrun && g->kind == K_RUN) {
        g_body[g->body]++;
        if (o->has_scan) { if (o->scan == 0) g_k0++; else g_k1++; }
        g_negomin += g->omin < 0;
        g_nolone += no_lone(g);
        g_ledrun += !no_lone(g) && head >= 0;
    }
    g_dec += g->kind == K_MEMBER && g->L;
    g_runabsent += g->kind == K_MEMBER && !g->L;

    /* the file scope */
    bprintf(fs, "/* ---- site %d (%s, %s) ---- */\n", g->id, g_tag, kind_name[g->kind]);
    bputs(fs, bstr(&def));
    bputs(fs, bstr(&hl));
    bprintf(fs, "int g2c_entry_%d(const unsigned char *subject, size_t subject_length, "
                "size_t search_from, size_t *out)\n{\n%s    *out = %s;\n    return 1;\n}\n",
            g->id, bstr(&ent), o->assign ? "handoff_position" : "search_from");
    if (o->assign)
        bprintf(fs, "int g2c_reentry_%d(const unsigned char *subject, size_t subject_length, "
                    "size_t posvar, size_t *out)\n{\n    size_t landmark_position;\n%s"
                    "    *out = landmark_position;\n    return 1;\n}\n", g->id, bstr(&ree));
    free(def.p); free(ent.p); free(ree.p); free(hl.p);
    o->rendered = 1;
}

/* ---- the draws -------------------------------------------------------------------- */

static void draw_site(csite *g, int id)
{
    memset(g, 0, sizeof *g);
    g->id = id;
    unsigned r = rnd(100);
    g->kind = r < 30 ? K_MEMBER : r < 75 ? K_RUN : r < 85 ? K_ONMISS : K_W0;   /* PLANT-SITE kinds */
    g->lmrun = g->kind == K_RUN || (g->kind != K_MEMBER && rnd(2));
    if (g->lmrun) {
        unsigned b = rnd(14);
        g->body = b < 3 ? B_MEMCHR0 : b < 7 ? B_MEMCHRK : b < 8 ? B_MIXED : b < 11 ? B_PAIR : B_EVERY;   /* PLANT-SITE body */
        g->required = g->body == B_EVERY || g->body == B_MIXED ? 1 : (int)rnd(2);
        g->nm = rnd(3);
        g->omin = rnd(2) ? 0 : -(int32_t)(1 + rnd(12));
    } else {
        g->body = rnd(4) ? B_NONE : B_DECLINED;
        g->required = g->body == B_DECLINED ? 0 : rnd(5) != 0;
        g->nm = 1 + rnd(3);
        g->omin = g->body == B_DECLINED && rnd(2) ? -(int32_t)(1 + rnd(12)) : 0;
    }
    if (g->body != B_NONE) gen_run(g);
    for (unsigned m = 0; m < g->nm; m++)
        for (;;) {
            unsigned b = rnd(2) ? 'A' + rnd(26) : rnd(256);
            if (g->L && rnd(3) == 0) b = (unsigned)set_first(g->rset[rnd(g->L)]);
            int dup = 0;
            for (unsigned k = 0; k < m; k++) dup |= g->mem[k] == b;
            if (!dup) { g->mem[m] = (uint8_t)b; break; }
        }
    for (unsigned a = 0; a < g->nm; a++)    /* DESCENDING byte order */
        for (unsigned b = a + 1; b < g->nm; b++)
            if (g->mem[b] > g->mem[a]) { uint8_t t = g->mem[a]; g->mem[a] = g->mem[b]; g->mem[b] = t; }
    g->rates = g->body == B_MEMCHR0 ? 1 : g->body == B_MEMCHRK ? (int)rnd(2) : rnd(3) != 0;
    gen_rates(g);
    g->kdraw = (int)rnd(6);
    unsigned ne = g->nm + (g->L ? 1u : 0u);
    for (unsigned e = 0; e < ne; e++)
        if (g->kind != K_RUN || e == g->nm || rnd(4)) draw_ctx(g, e);    /* the landmark always; others mostly */
    if (g->kind == K_MEMBER)
        for (unsigned e = 0; e < g->nm; e++) if (!g->w[e]) draw_ctx(g, e);
}

int main(int argc, char **argv)
{
    /* stdout LINE-BUFFERED: against the MF_TRACE kit, stderr's MFTRACE lines
       (the REACH block at exit included) are otherwise spliced into a
       half-flushed stdout line of the same log (lane r62fix; g2_win_gen.c's
       main says how) */
    setvbuf(stdout, NULL, _IOLBF, 0);
    if (argc != 8) {
        fprintf(stderr, "usage: g2_pctx_gen SEED NSITES OUTDIR TARGET LEVER ON_MISS_LEAVES DENY\n");
        return 2;
    }
    g_rng = strtoull(argv[1], NULL, 10) * 0x9E3779B97F4A7C15ull + 0x7063747867656eull;
    int nsites = atoi(argv[2]);
    char err[200];
    g_target = mf_target_parse(argv[4], strlen(argv[4]), err, sizeof err);
    if (!g_target) { fprintf(stderr, "g2c: target %s: %s\n", argv[4], err); return 2; }
    {   /* the runner's runnability input: the target's family and this host's (kit listings) */
        const mf_family *hf = mf_host_family();
        printf("G2CHOST target=%s target_family=%s host_family=%s\n", argv[4],
               g_target->family ? g_target->family->name : "-", hf ? hf->name : "-");
    }
    g_lever = atoi(argv[5]);
    g_oml = atoi(argv[6]);
    g_deny = argv[7];
    if (strcmp(g_deny, "0") && strcmp(g_deny, "pres-ctx") && strcmp(g_deny, "pab")) {
        fprintf(stderr, "g2c: DENY is 0, pres-ctx or pab\n");
        return 2;
    }
    g_g2site = getenv("G2PC_G2SITE") != NULL;
    char tag[96];
    snprintf(tag, sizeof tag, "%s.%s.oml%d.deny-%s", argv[4], g_lever ? "mfind" : "default", g_oml, g_deny);
    g_tag = tag;

    csite *gs = calloc((size_t)nsites, sizeof *gs);
    cout *os = calloc((size_t)nsites, sizeof *os);
    buf fs = { 0 };
    for (int i = 0; i < nsites; i++) {
        draw_site(&gs[i], i);
        one_site(&gs[i], &fs, &os[i]);
    }

    char path[4096];
    snprintf(path, sizeof path, "%s/g2c_stated.tsv", argv[3]);
    FILE *st = fopen(path, "w");
    if (!st) { perror(path); return 2; }
    fprintf(st, "#id\tkind\tlmkind\tlm\tw_lm\twidths\tdeny\toml\tlever\thas_scan\tscan\ttwin_eq\tbranch\tcmt_eq\tcmt_pc1ok\tlm_not0\tart\n");
    for (int i = 0; i < nsites; i++) {
        const csite *g = &gs[i];
        const cout *o = &os[i];
        if (!o->rendered) continue;
        unsigned ne = g->nm + (g->L ? 1u : 0u);
        char wl[64] = "";
        for (unsigned e = 0; e < ne; e++) snprintf(wl + strlen(wl), sizeof wl - strlen(wl), "%s%u", e ? "," : "", g->w[e]);
        int lmrun = g->kind == K_RUN || ((g->kind == K_ONMISS || g->kind == K_W0) && g->lmrun);
        int lm = lmrun ? (int)g->nm : o->head;
        fprintf(st, "%d\t%s\t%s\t%d\t%u\t%s\t%s\t%d\t%d\t%d\t%d\t%d\t%s\t%d\t%d\t%d\t%u\n", g->id, kind_name[g->kind],
                lmrun ? "run" : "member", lm, lm >= 0 ? g->w[lm] : 0, wl, g_deny, g_oml, g_lever,
                o->has_scan, o->scan, o->twin_eq, o->branch, o->cmt_eq, o->cmt_pc1ok,
                g->kind == K_MEMBER && o->head > 0, o->art);
    }
    fclose(st);

    snprintf(path, sizeof path, "%s/g2c_sites.c", argv[3]);
    FILE *c = fopen(path, "w");
    if (!c) { perror(path); return 2; }
    fputs("/* generated by memfn/tests/g2/g2_pctx_gen.c: do not edit */\n"
          "#include <stddef.h>\n#include <stdint.h>\n#include <string.h>\n"
          "#include \"g2_pctx.h\"\n\n", c);
    if (g_target->family) fputs(mf_family_c_of(g_target->family)->guard, c);
    for (uint32_t bit = 1; bit; bit <<= 1) {
        if (!(g_inc & bit)) continue;
        const char *line = mf_include_c(bit);
        if (!line) { fprintf(stderr, "g2c: include bit 0x%x has no spelling\n", (unsigned)bit); g_fails++; }
        else fputs(line, c);
    }
    fputs(mf_target_c_of(g_target)->region_open, c);
    fputs(bstr(&fs), c);
    fputs(mf_target_c_of(g_target)->region_close, c);
    for (int i = 0; i < nsites; i++) {
        if (!os[i].rendered) continue;
        fprintf(c, "int g2c_entry_%d(const unsigned char *, size_t, size_t, size_t *);\n", i);
        if (os[i].assign) fprintf(c, "int g2c_reentry_%d(const unsigned char *, size_t, size_t, size_t *);\n", i);
    }
    for (int i = 0; i < nsites; i++)
        if (os[i].rendered && os[i].assign && gs[i].L && os[i].lm == (int)gs[i].nm) {
            fprintf(c, "static const uint8_t g2c_run_%d[%u][32] = {", i, gs[i].L);
            for (unsigned j = 0; j < gs[i].L; j++) {
                fputs(j ? ", {" : "{", c);
                for (unsigned x = 0; x < 32; x++) fprintf(c, "%s%u", x ? "," : "", gs[i].rset[j][x]);
                fputc('}', c);
            }
            fputs("};\n", c);
        }
    fputs("const g2c_site g2c_sites[] = {\n", c);
    int n = 0;
    for (int i = 0; i < nsites; i++) {
        const csite *g = &gs[i];
        const cout *o = &os[i];
        if (!o->rendered || !o->assign) continue;      /* the driver runs the ASSIGN sites */
        int lmrun = o->lm == (int)g->nm && g->L;
        unsigned w = g->w[o->lm];
        n++;
        fprintf(c, "  { %d, \"%s\", %d, %d, %u, {", i, g_tag, lmrun ? 1 : 0, o->lm, w);
        for (unsigned j = 0; j < w; j++) {
            fputs(j ? ", {" : "{", c);
            for (unsigned x = 0; x < 32; x++) fprintf(c, "%s%u", x ? "," : "", g->ctx[o->lm][j][x]);
            fputc('}', c);
        }
        if (!w) fputs("{0}", c);
        fprintf(c, "}, %u, %u, ", lmrun ? 0u : g->mem[o->lm], lmrun ? g->L : 0u);
        if (lmrun) fprintf(c, "g2c_run_%d", i); else fputs("NULL", c);
        fprintf(c, ", %u, %u, %d, %d, %d, ", o->ver_lo, o->ver_len, o->has_scan, o->scan, (int)(lmrun ? g->omin : 0));
        /* the verified members other than the landmark, each with a byte outside its own -1 context */
        unsigned nr = 0;
        uint8_t rb[8];
        int rf[8];
        for (unsigned k = 0; k < o->nmem; k++) {
            if (!lmrun && o->mem[k] == g->mem[o->lm]) continue;
            unsigned e = 0;
            while (e < g->nm && g->mem[e] != o->mem[k]) e++;
            int f = -1;
            if (e < g->nm && g->w[e])
                for (unsigned b = 0; b < 256 && f < 0; b++) if (!set_has(g->ctx[e][g->w[e] - 1], b)) f = (int)b;
            rb[nr] = o->mem[k]; rf[nr] = f; nr++;
        }
        fprintf(c, "%u, {", nr);
        for (unsigned k = 0; k < nr; k++) fprintf(c, "%s%u", k ? "," : "", rb[k]);
        if (!nr) fputs("0", c);
        fputs("}, {", c);
        for (unsigned k = 0; k < nr; k++) fprintf(c, "%s%d", k ? "," : "", rf[k]);
        if (!nr) fputs("0", c);
        fprintf(c, "}, g2c_entry_%d, g2c_reentry_%d },\n", i, i);
    }
    fprintf(c, "};\nconst int g2c_nsites = %d;\n", n);
    fclose(c);

    printf("G2CGEN %s sites=%d member=%ld run=%ld onmiss=%ld w0=%ld skip_member=%ld skip_run=%ld skip_onmiss=%ld "
           "skip_w0=%ld lm_not0=%ld member_runabsent=%ld member_declined=%ld twins=%ld twin_eq=%ld firewall=%ld "
           "cmt_renders=%ld k0=%ld k1=%ld run_negomin=%ld run_nolone=%ld run_led=%ld draw_memchr0=%ld draw_memchrk=%ld draw_mixed=%ld "
           "draw_pair=%ld draw_every=%ld ctx_one=%ld ctx_cube=%ld ctx_wide=%ld ctx_all=%ld\n",
           tag, nsites, g_n[K_MEMBER], g_n[K_RUN], g_n[K_ONMISS], g_n[K_W0], g_skip[K_MEMBER], g_skip[K_RUN],
           g_skip[K_ONMISS], g_skip[K_W0], g_lm_not0, g_runabsent, g_dec, g_twins, g_twin_eq, g_fw, g_cmts,
           g_k0, g_k1, g_negomin, g_nolone, g_ledrun, g_body[B_MEMCHR0], g_body[B_MEMCHRK], g_body[B_MIXED], g_body[B_PAIR],
           g_body[B_EVERY], g_shape[0], g_shape[1], g_shape[2], g_shape[3]);
    printf("g2_pctx_gen failures: %d\n", g_fails);
    return g_fails ? 1 : 0;
}
