/* SPDX-License-Identifier: 0BSD
 * Provenance: original pcrec-memory-functions text (G2's window family, lane
 *   wsc1, D172 S2 commit 1).
 *
 * memfn/tests/g2/g2_win_gen.c — G2'S WINDOW FAMILY, THE GENERATOR (the only
 * file of the family that calls the kit). It GENERATES window sites
 * (docs/design/memfn/window_site.md rev 3.2 §1: spans with random starts,
 * negative ones included, sets, cores and verify facts; one or two
 * alternatives with their ENTRY; table offers; the floor, SUBJECT or an
 * expression; byte-rates NONE, skewed or tie-heavy), and for each:
 *   asks the kit's PHASE 1 (mf_wdecide) on a plain art (the family is every
 *   art's since S2 commit 6), and copies the reply;
 *   renders PHASE 2 (mf_emit) in one of the frames Table E serves (FUNC/
 *   RETURN, STMT/ASSIGN into a variable or in place into `lo`, STMT/ON_MISS),
 *   with each empty outcome and on_miss shape the frame allows;
 *   writes OUT/g2w_sites.c: every definition, a uniform wrapper per site
 *   (g2_win.h g2w_fn) and the site table: the facts AS GENERATED, the rate,
 *   the frame and the kit's reply. The driver (g2_win_run.c) holds the reply
 *   to the reference's decision and every answer to the facts.
 * A site the kit refuses is a failure (the floor serves every frame of the
 * family but a stated `moved`, which G2 never states, and a REPORT site),
 * except a REPORT site E-find cannot render (D172 S3: a frame other than
 * STMT/ASSIGN, or no stop by G2's own decision), which MUST be refused and
 * is then rendered as a DFA_SCAN site. The CONTROLS: a plain art decides and
 * renders; E-find renders a REPORT site and its deny `no-window-search` refuses
 * it (and sends any other site to the floor); D-hors's deny `no-window-skip`
 * removes its skip table.
 *
 *   g2_win_gen SEED NSITES OUTDIR   (env G2W_S3_SITES: the dense sites, 400;
 *                                    G2W_C1_SITES: the caseless sites, 300;
 *                                    G2W_R2_SITES: the two-byte sites, 300;
 *                                    the span forms' streams: G2W_RC_SITES,
 *                                    G2W_ST_SITES, G2W_WR_SITES; the walk-table
 *                                    sites, G2W_WT_SITES, 400; G2W_SPAN_HEAD=N
 *                                    the lever on every art; G2W_FORMS_ONLY=1
 *                                    those streams and the long rows alone)
 */
#include <stdarg.h>
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "memfn.h"
#include "g2_win.h"

/* positions per span G2 states: r45_reply's 128, or the kit's span bound
 * where that is less (32 before the [COVER-CAP] stage 2 raise). DERIVED, so a
 * tree carrying the raise runs the promised value with no edit (lane
 * formsfixb ruling R1); printed in the runtime record (`g2_win_gen: twins`). */
#define G2W_MAXPOS  (MF_WSPAN_POS < 128 ? MF_WSPAN_POS : 128)

/* The twins held to the kit's own bounds (g2_win.h; review r35 F12): a twin
 * past its bound would state what the kit refuses. */
_Static_assert(G2W_MAXPOS <= MF_WSPAN_POS, "G2W_MAXPOS is past the kit's span (MF_WSPAN_POS)");
_Static_assert(G2W_REACH <= MF_WREACH, "G2W_REACH is past the kit's reach (MF_WREACH)");
_Static_assert(G2W_LO == -MF_MAX_BACK, "G2W_LO is not the kit's least offset (-MF_MAX_BACK)");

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
    char tmp[4096];
    va_list ap2;
    va_copy(ap2, ap);
    int k = vsnprintf(tmp, sizeof tmp, fmt, ap2);
    va_end(ap2);
    if (k < 0) return;
    if ((size_t)k < sizeof tmp) { bput(b, tmp, (size_t)k); return; }
    char *big = malloc((size_t)k + 1);
    vsnprintf(big, (size_t)k + 1, fmt, ap);
    bput(b, big, (size_t)k);
    free(big);
}

static void bprintf(buf *b, const char *fmt, ...) __attribute__((format(printf, 2, 3)));
static void bprintf(buf *b, const char *fmt, ...)
{
    va_list ap;
    va_start(ap, fmt);
    bvprintf(b, fmt, ap);
    va_end(ap);
}

static void sk_puts(void *u, const char *s) { bputs(u, s); }
static void sk_vprintf(void *u, const char *fmt, va_list ap) { bvprintf(u, fmt, ap); }
static int  sk_cmt_open(void *u, int tier) { (void)u; (void)tier; return 0; }
static void sk_cmt_close(void *u) { (void)u; }
/* a C string literal's body: every byte as a three-digit octal escape */
static void sk_cstr(void *u, const uint8_t *bytes, size_t len)
{
    for (size_t i = 0; i < len; i++) bprintf(u, "\\%03o", bytes[i]);
}

static mf_sink mk_sink(buf *b)
{
    mf_sink s;
    memset(&s, 0, sizeof s);
    s.u = b;
    s.puts = sk_puts;
    s.vprintf = sk_vprintf;
    s.cmt_open = sk_cmt_open;
    s.cmt_close = sk_cmt_close;
    s.cstr = sk_cstr;
    return s;
}

static void *ar_alloc(void *u, size_t n) { (void)u; return calloc(1, n ? n : 1); }
static mf_arena g_arena = { NULL, ar_alloc };

/* The reply/class lists (MF_SITE_ABI 30): G2's OWN storage, one slot per
 * ask kind so a reply's lists outlive the next ask, each sized by the kit's
 * own minimum (mf_rows_need). */
enum { RW_NONE, RW_FRAMED, RW_CTL, RW_ASK, RW_N };
static mf_rows g_rw_slot[RW_N];
static mf_rows *rows_for(const mf_site *s, int slot)
{
    mf_rows *r = &g_rw_slot[slot];
    free(r->proof); free(r->plan); free(r->plan_term); free(r->plan_test);
    memset(r, 0, sizeof *r);
    uint32_t pc = 0, nc = 0;
    if (mf_rows_need(s, &pc, &nc)) { pc = 0; nc = MF_WPLAN_MAX; }
    r->proof_cap = pc;
    r->plan_cap = nc;
    r->proof = calloc(pc + 1, sizeof *r->proof);
    r->plan = calloc(nc + 1, sizeof *r->plan);
    r->plan_term = calloc(nc + 1, sizeof *r->plan_term);
    r->plan_test = calloc(nc + 1, sizeof *r->plan_test);
    if (!r->proof || !r->plan || !r->plan_term || !r->plan_test) { perror("calloc"); exit(2); }
    return r;
}
/* Two replies' members below offset `n` agree: by-value bytes with the list
 * pointers set aside, and each counted list over nplan (r45_reply.md §5 (a)). */
static int wreply_same_n(const mf_wreply *a, const mf_wreply *b, size_t n)
{
    mf_wreply x = *a, y = *b;
    x.plan = y.plan = NULL; x.plan_term = y.plan_term = NULL; x.plan_test = y.plan_test = NULL;
    if (memcmp(&x, &y, n) || a->nplan != b->nplan) return 0;
    for (int i = 0; i < a->nplan; i++)
        if (a->plan[i] != b->plan[i] || a->plan_term[i] != b->plan_term[i]) return 0;
    if (n > offsetof(mf_wreply, plan_test))
        for (int i = 0; i < a->nplan; i++)
            if (!a->plan_test || !b->plan_test || a->plan_test[i] != b->plan_test[i]) return 0;
    return 1;
}
/* Two classes agree: by-value bytes with the proof pointer aside, and the
 * proof rows over proof_n. */
static int class_same(const mf_class *a, const mf_class *b)
{
    mf_class x = *a, y = *b;
    x.proof = y.proof = NULL;
    if (memcmp(&x, &y, sizeof x)) return 0;
    return !a->proof_n || !memcmp(a->proof, b->proof, a->proof_n * sizeof *a->proof);
}

/* Every art G2 begins states its target (unit U2): the portable one unless a
 * caller wants SIMD (g2_gen's odd batches state the host's own): an unstated
 * art is refused at its first define. */
/* R-45: the lever every art takes (`span-head=N`, from G2W_SPAN_HEAD), or
 * empty */
static char g_span_lever[32];

static mf_art *g2_art_begin(mf_arena *a, const char *prefix, uint64_t denies,
                            const mf_measures *ms, const mf_analysis *an)
{
    mf_art *art = mf_art_begin(a, prefix, denies, ms, an);
    if (art && mf_art_target(art, mf_portable_target())) return NULL;
    if (art && g_span_lever[0] && mf_lever(art, g_span_lever)) return NULL;
    return art;
}

/* ---- G2's facts while it builds them (g2_win.h's types are the read-only
 * view the reference and the driver take) --------------------------------------- */

typedef struct {
    int      start, len, verify, core_lo, core_len;
    uint8_t  set[G2W_MAXPOS][32];
    uint32_t table[G2W_MAXPOS];
} gspan;
typedef struct { int entry, nspan; gspan span[G2W_MAXSPAN]; } galt;
typedef struct { int nalt; galt alt[2]; int wfloor, floor_is_lo, dense, assign; } gfacts;

/* The read-only view of `f` in `x`, its spans in `v`. */
static void view(const gfacts *f, g2w_site *x, g2w_span (*v)[G2W_MAXSPAN])
{
    x->nalt = f->nalt;
    x->wfloor = f->wfloor;
    x->floor_is_lo = f->floor_is_lo;
    for (int ai = 0; ai < f->nalt; ai++) {
        const galt *a = &f->alt[ai];
        for (int i = 0; i < a->nspan; i++) {
            const gspan *g = &a->span[i];
            g2w_span *w = &v[ai][i];
            w->start = g->start; w->len = g->len; w->verify = g->verify;
            w->core_lo = g->core_len ? g->core_lo : 0; w->core_len = g->core_len;
            w->set = g->set;
            w->table = g->table;
        }
        x->alt[ai].entry = a->entry;
        x->alt[ai].nspan = a->nspan;
        x->alt[ai].span = v[ai];
    }
}

/* ---- the random stream -------------------------------------------------------- */

/* THE STREAMS. The S2 population (NSITES sites) draws from `rng`; D172
 * S3's DENSE sites, appended after it (G2W_S3_SITES of them), draw from a
 * stream of their own, so every site the space generated before S3 is
 * generated unchanged (S2's floors were measured on it). */
static unsigned long long rng, rng3 = 0xD172535ull, rng4 = 0xC1CA5E1E55ull,
                          rng5 = 0x2B1A1250ull, rng6 = 0x40B5EB1ull, rng7 = 0x3822E3ull,
                          rng8 = 0x5A45F0125ull, rng9 = 0x57AD1E35ull, rng10 = 0x3E9A12BEull,
                          rng11 = 0x62B7AB1Eull;
static unsigned long long *rngp = &rng;
static int s3_dense;                    /* generating S3's dense sites */
/* THE CASELESS SITES (code review r1 C1/C13, after the dense ones, from a
 * stream of their own): REPORT windows whose positions are mostly two-member
 * cubes (a caseless literal's shape, a high-byte cube among them), so that
 * Table B's PAIR decides their stop and E-find renders it two ways, B-fn
 * (the offset-skip function) and B-pair (the loop's two streams, where a
 * context item keeps the plan from being the function's predicate). */
static int c1_caseless;
static const uint8_t CUBES[][2] = { { 'A', 'a' }, { '0', '1' }, { 0xC4, 0xE4 } };
#define NCUBES (sizeof CUBES / sizeof CUBES[0])
/* THE TWO-BYTE SITES (code review r2 R2-1, after the caseless ones, from a
 * stream of their own): REPORT windows with one position holding ANY two
 * bytes (rarely a one-bit cube), the others one of three bytes drawn with
 * them, and sometimes an item after the window holding two bytes (a
 * lookahead's `[Qq]`), so that Table B's widened PAIR decides their stop and
 * B-pair renders it. The bytes are the driver's subject alphabet's, so a
 * dropped stream deletes matches. */
static int r2_two;
/* THE BELOW-WINDOW SITES (the S3 final review's CHECK-2, after the two-byte
 * ones, from a stream of their own): a dense REPORT window with a dense
 * two-position verify-YES core item just before it, sparser than the window,
 * so the stop (the least mass) lies in a window wholly below the candidate:
 * the population of D-hors's `whi >= 0` scope (no D-hors there; the census
 * below holds it). */
static int h2_below;
/* THE IN-RUN SITES (span_runs_sheet.md §5 K38-2 PLAN (e), EMIT-3 of code
 * review 2026-11-10 r2 k382a; after the below-window ones, from a stream of
 * their own): one NONE alternative, a verify-YES run R beside one-position
 * SET spans, three in four on an art carrying the lever run-tie-left, so the
 * in-run stop's two branches are reached: a set candidate competing with R's
 * stop (`set`: outside R, one member, cheaper than R's cubes, or several,
 * dearer), and a position of R the meet narrows (`meet`: R all cubes, one
 * narrowed to a member, so the run decision over the meet differs from one
 * over R's own sets). */
static int k3_inrun;
/* THE REPEATED-CLASS SITES (R-45 r45_reply rev 6 §3 "Answers, controlled by
 * G2"; after the in-run ones, from a stream of their own): a REPORT window
 * whose positions carry ONE multi-member set (three or four of the subject
 * alphabet's bytes, the span forms' kind 2) over a stretch of h - 1 .. h + 3
 * positions for a finite grid head h (RC_HEADS, the cards' grid less 0),
 * stated as consecutive spans of RC_CHUNK positions (a loop runs across span
 * boundaries), one in four with a lone position of another set inside or
 * after it, so the stretch straddles every finite grid head. One in three
 * is MIXED (review r35 F16): a second WIDE class takes the stretch from
 * h + 1 or h + 2 on, so at head h a loop meets the boundary of two sets.
 * Under the lever G2W_SPAN_HEAD=N every art renders H(N), and the loops are
 * counted per family (K35). */
static int rc_rep;
static const int RC_HEADS[] = { 1, 2, 4, 8, 16, 24, 32, 64 };
#define NRC_HEADS (sizeof RC_HEADS / sizeof RC_HEADS[0])
enum { RC_CHUNK = 32 };     /* stated span length: a loop crosses span boundaries */
/* THE STRADDLE SITES (r45_reply rev 6 §3, "The other families"; review r35
 * F12/F13; after the repeated-class ones, from a stream of their own): every
 * family's own facts (gen_facts), each alternative given a one-class stretch
 * from offset 0..2 to h + 1 .. h + 4 for a finite grid head h, family and
 * head taken in turn, so that every (family, head) pair has sites whose text
 * loops past the head (the counted line, K35). */
static int st_rep;
/* THE WIDE REPORT SITES (r45_reply rev 6 §3: FAM_REPORT draws k in
 * 1 .. 128, its G2W_MAXPOS; review r35 F12; from a stream of their own, so
 * the REPORT sites before them keep their draws): REPORT windows of a random
 * stretch of up to WR_MAXK positions, stated as spans of G2W_MAXPOS (the
 * kit's span bound until its raise, g2_win.h). */
static int wr_rep;
static int g_wr_k;                       /* the stretch the wide REPORT site drew */
static long wr_rendered, wr_past64;      /* the wide REPORT stream's own population (K35, r36 G9) */
enum { WR_MAXK = 128 };     /* r45_reply's G2W_MAXPOS: stated as spans of G2W_MAXPOS */
/* The stretch the site's generator stated (g2_win.h g2w_site.st_*), and
 * whether it is mixed; reset per site. */
static int g_st_lo, g_st_mid, g_st_end, g_mixed;
static const uint8_t TWOB[] = { 'a', 'b', 'c', '0', '1', '\n', 'x', 0xC4 };
/* THE WALK-TABLE SITES (R-62, walk_table.md "Tests";
 * after the wide REPORT ones, from a stream of their own): windows whose stop
 * set is one of several byte ranges, drawn by the number of compares its
 * test WRITES (G2's own count, wt_cmps: 1 a range of one byte or at an edge,
 * 2 any other), 2 to 13 and mostly around the row's floor; the stop at
 * offset 0, above 0 behind untested positions, or below 0 (behind a
 * lookbehind); one in four with the stop's set offered as a table, one in
 * eight on an art whose site denies `byte-table`. The driver's short
 * subjects put a stop on the last byte and have none at all. */
static int wt_rep;
static int g_wt_deny;                   /* this site states --memfn=no-byte-table */
enum { WT_FLOOR = 6 };                  /* the row's floor: main's verdict LAND AT 6 (R-62) */
#define NTWOB (sizeof TWOB / sizeof TWOB[0])
static unsigned rnd(unsigned n)
{
    unsigned long long r = *rngp;
    r ^= r << 13; r ^= r >> 7; r ^= r << 17;
    *rngp = r;
    return n ? (unsigned)(r % n) : 0;
}

/* G2's byte alphabet: two one-bit cubes ('a'/'A', '0'/'1') and others. */
static const uint8_t ALPHA[] = { 'a', 'A', 'b', 'c', '0', '1', '\n', 'x' };
#define NALPHA (sizeof ALPHA)

static void set_add(uint8_t s[32], int b) { s[b >> 3] |= (uint8_t)(1u << (b & 7)); }

/* The compares a set's membership test WRITES, counted by G2 from the set
 * alone (never by the kit): over its maximal byte ranges, 1 a range of one
 * byte or at an edge, 2 any other; 0 the empty and the full set. */
static int wt_cmps(const uint8_t s[32])
{
    int n = 0;
    for (int lo = 0; lo < 256; lo++) {
        if (!(s[lo >> 3] >> (lo & 7) & 1)) continue;
        int hi = lo;
        while (hi + 1 < 256 && s[(hi + 1) >> 3] >> ((hi + 1) & 7) & 1) hi++;
        if (lo == 0 && hi == 255) return 0;
        n += lo == hi || lo == 0 || hi == 255 ? 1 : 2;
        lo = hi;
    }
    return n;
}

/* A walk-table stop set of exactly `k` written compares, from units no two
 * of which touch: one-byte ranges (six of the driver's subject alphabet among
 * them), inner ranges (one holding its 0xE4) and the two edges; one in ten
 * with k == 2 the complement of one byte (`[^x]`). Never 'z', the driver's
 * byte no set holds. */
static void wt_set(uint8_t s[32], int k)
{
    static const struct { int lo, hi; } U[] = {
        { '\n', '\n' }, { '#', '#' }, { '0', '0' }, { 'A', 'A' }, { '_', '_' }, { 'a', 'a' },
        { 'x', 'x' }, { 0xC4, 0xC4 }, { '2', '5' }, { 0x80, 0x8F }, { 0xE0, 0xE4 }, { 0, 5 },
        { 0xF8, 0xFF },
    };
    enum { NU = sizeof U / sizeof U[0] };
    memset(s, 0, 32);
    if (k == 2 && rnd(10) == 0) {
        memset(s, 0xFF, 32);
        s['x' >> 3] &= (uint8_t)~(1u << ('x' & 7));
        return;
    }
    int ord[NU], left = k;
    for (int i = 0; i < NU; i++) ord[i] = i;
    for (int i = NU - 1; i > 0; i--) { int j = (int)rnd((unsigned)i + 1), t = ord[i]; ord[i] = ord[j]; ord[j] = t; }
    for (int i = 0; i < NU && left > 0; i++) {
        int lo = U[ord[i]].lo, hi = U[ord[i]].hi;
        int c = lo == hi || lo == 0 || hi == 255 ? 1 : 2;
        if (c > left) continue;
        for (int b = lo; b <= hi; b++) set_add(s, b);
        left -= c;
    }
}

/* A random position set: one member mostly, a cube, a few members, full,
 * rarely empty. *tabled: worth a table offer (two or more members). */
static void rand_set(uint8_t s[32], int one_only, int *tabled)
{
    memset(s, 0, 32);
    *tabled = 0;
    unsigned k = one_only ? 0 : rnd(100);
    if (k < 60) { set_add(s, ALPHA[rnd(NALPHA)]); return; }
    if (k < 75) { if (rnd(2)) { set_add(s, 'a'); set_add(s, 'A'); } else { set_add(s, '0'); set_add(s, '1'); } return; }
    if (k < 92) {
        unsigned m = 2 + rnd(3);
        for (unsigned i = 0; i < m; i++) set_add(s, ALPHA[rnd(NALPHA)]);
        *tabled = 1;
        return;
    }
    if (k < 98) { memset(s, 0xFF, 32); return; }
    /* empty: an empty meet's own case */
}

static void rand_span(gspan *sp, int start, int len, int verify, int one_only)
{
    memset(sp, 0, sizeof *sp);
    sp->start = start;
    sp->len = len;
    sp->verify = verify;
    unsigned c = rnd(10);
    if (c < 6) { sp->core_lo = 0; sp->core_len = len; }            /* all core */
    else if (c < 8) { sp->core_lo = 0; sp->core_len = 0; }         /* empty    */
    else {
        sp->core_lo = (int)rnd((unsigned)len);
        sp->core_len = 1 + (int)rnd((unsigned)(len - sp->core_lo));
    }
    for (int j = 0; j < len; j++) {
        int t;
        rand_set(sp->set[j], one_only, &t);
        if (t && rnd(2)) sp->table[j] = 1 + (uint32_t)j + 100u * (uint32_t)rnd(3);
    }
}

/* A walk-table site's alternative (THE WALK-TABLE SITES): the stop's set
 * (wt_set) at offset 0 (a lone position: `[A-Za-z0-9]`'s shape), above 0
 * after 1 or 2 full positions, or below 0 (start -1 or -2, before a full
 * position at 0: not REPORT there, as the below-window sites), one in four
 * with a second position of another wide set after it; written compares
 * drawn from 2..13, half of them 5, 6 or 7. */
static void wt_alt(gfacts *x, galt *a)
{
    static const int K[] = { 2, 3, 4, 5, 5, 5, 6, 6, 6, 7, 7, 7, 8, 9, 10, 13 };
    int k = K[rnd(sizeof K / sizeof K[0])], v = (int)rnd(8);
    int d = v < 4 ? 0 : v < 6 ? 1 + (int)rnd(2) : -1 - (int)rnd(2);
    gspan *sp = &a->span[a->nspan++];
    memset(sp, 0, sizeof *sp);
    sp->start = d < 0 ? d : 0;
    sp->len = d < 0 ? 1 - d : d + 1;
    sp->verify = G2W_YES;
    sp->core_lo = 0;
    sp->core_len = sp->len;
    int js = d < 0 ? 0 : d;                 /* the stop's position in the span */
    for (int j = 0; j < sp->len; j++)
        if (j == js) wt_set(sp->set[j], k);
        else memset(sp->set[j], 0xFF, 32);
    if (rnd(4) == 0) sp->table[js] = 1;
    if (d >= 0 && rnd(4) == 0) {            /* a second wide position after it */
        gspan *it = &a->span[a->nspan++];
        memset(it, 0, sizeof *it);
        it->start = sp->len;
        it->len = 1;
        it->verify = G2W_YES;
        it->core_lo = 0;
        it->core_len = 1;
        wt_set(it->set[0], 2 + (int)rnd(10));
    }
    x->assign = d >= 0;
    x->wfloor = d < 0 && rnd(3) == 0 ? G2W_F_EXPR : G2W_F_SUBJECT;
}

/* A run span (R): exact or cube positions, verify NO, core all. */
static void run_span(gspan *sp, int start, int len, int first_byte)
{
    memset(sp, 0, sizeof *sp);
    sp->start = start;
    sp->len = len;
    sp->verify = G2W_NO;
    sp->core_lo = 0;
    sp->core_len = len;
    for (int j = 0; j < len; j++) {
        if (j == 0 && first_byte >= 0) { set_add(sp->set[j], first_byte); continue; }
        if (rnd(5) == 0) { set_add(sp->set[j], 'a'); set_add(sp->set[j], 'A'); }
        else set_add(sp->set[j], ALPHA[rnd(NALPHA)]);
    }
}

static int one_member(const uint8_t s[32])
{
    int k = -1, n = 0;
    for (int b = 0; b < 256; b++) if (s[b >> 3] >> (b & 7) & 1) { k = b; n++; }
    return n == 1 ? k : -1;
}

/* ---- the families ------------------------------------------------------------- */

enum { FAM_PARKED, FAM_PAIR, FAM_MASS, FAM_MLINE, FAM_PART, FAM_REPORT, FAM_RANDOM, FAM_N };
static const char *const fam_name[FAM_N] = { "parked", "pair", "mass", "mline", "part",
                                              "report", "random" };

/* The PF shape's PARKED alternative: {0: k0} YES core [0] (bounded: {1: any}
 * in the same span, core [0, 2)), and R in it only under the pin fact (an
 * exact position at 0 equal to k0's one byte). */
static void parked_alt(galt *a, int *k0b)
{
    memset(a, 0, sizeof *a);
    a->entry = G2W_E_PARKED;
    gspan *sp = &a->span[a->nspan++];
    int bounded = rnd(3) == 0;
    rand_span(sp, 0, bounded ? 2 : 1, G2W_YES, rnd(3) != 0);
    sp->core_lo = 0;
    sp->core_len = sp->len;
    if (!sp->set[0][0] && one_member(sp->set[0]) < 0 && rnd(2)) set_add(sp->set[0], 'b');
    if (rnd(4) == 0) {      /* k0 of several bytes, its table offered (the walk) */
        memset(sp->set[0], 0, 32);
        set_add(sp->set[0], 'a'); set_add(sp->set[0], 'b'); set_add(sp->set[0], 'x');
        sp->table[0] = 1;
    }
    if (bounded) memset(sp->set[1], 0xFF, 32);
    *k0b = one_member(sp->set[0]);
    if (*k0b >= 0 && rnd(2)) run_span(&a->span[a->nspan++], 0, 2 + (int)rnd(5), *k0b);
}

/* The RESEED alternative: {0: F0}, one span per walked offset ascending
 * (§1.1's walk-index listing), and R. */
static void reseed_alt(galt *a)
{
    memset(a, 0, sizeof *a);
    a->entry = G2W_E_RESEED;
    gspan *f0 = &a->span[a->nspan++];
    rand_span(f0, 0, 1, G2W_YES, rnd(2));
    f0->core_lo = 0;
    f0->core_len = 1;
    int nw = 1 + (int)rnd(6), off = 0;
    for (int i = 0; i < nw && a->nspan < G2W_MAXSPAN - 1; i++) {
        off += 1 + (int)rnd(3);
        gspan *w = &a->span[a->nspan++];
        rand_span(w, off, 1, G2W_NO, rnd(4) != 0);
        w->core_lo = 0;
        w->core_len = rnd(12) ? 1 : 0;          /* rarely a non-core walked offset */
    }
    if (rnd(2)) run_span(&a->span[a->nspan++], (int)rnd(4), 2 + (int)rnd(6), -1);
}

/* An in-run site's alternative (k3_inrun, above). */
static void inrun_alt(galt *a)
{
    memset(a, 0, sizeof *a);
    a->entry = G2W_E_NONE;
    gspan *r = &a->span[a->nspan++];
    int len = 3 + (int)rnd(5), meetw = (int)rnd(2);
    r->start = (int)rnd(4);
    r->len = len;
    r->verify = G2W_YES;
    r->core_lo = 0;
    r->core_len = len;
    for (int j = 0; j < len; j++) {
        if (meetw || rnd(3)) {
            const uint8_t *c = CUBES[rnd(2)];   /* 'A'/'a', '0'/'1': one-bit cubes */
            set_add(r->set[j], c[0]);
            set_add(r->set[j], c[1]);
        } else {
            set_add(r->set[j], ALPHA[rnd(NALPHA)]);
        }
    }
    if (meetw) {            /* narrow one inner position to one of its members */
        int j = 1 + (int)rnd((unsigned)(len - 2));
        gspan *q = &a->span[a->nspan++];
        q->start = r->start + j;
        q->len = 1;
        q->verify = G2W_YES;
        q->core_lo = 0;
        q->core_len = 1;
        int m[2], k = 0;
        for (int b = 0; b < 256 && k < 2; b++) if (r->set[j][b >> 3] >> (b & 7) & 1) m[k++] = b;
        set_add(q->set[0], m[rnd(2)]);
    }
    if (!meetw || rnd(3) == 0) {    /* a set candidate outside R, below or above */
        gspan *q = &a->span[a->nspan++];
        q->start = rnd(2) ? r->start - 1 - (int)rnd(3) : r->start + len + (int)rnd(3);
        q->len = 1;
        q->verify = G2W_YES;
        q->core_lo = 0;
        q->core_len = 1;
        if (rnd(2)) set_add(q->set[0], ALPHA[rnd(NALPHA)]);
        else for (unsigned m = 2 + rnd(2), i = 0; i < m; i++) set_add(q->set[0], TWOB[rnd(NTWOB)]);
    }
}

/* A WIDE class (the span forms' kind 2): three or four distinct bytes of
 * the subject alphabet, other than `not` where given. */
static void wide_class(uint8_t cls[32], const uint8_t *not)
{
    do {
        memset(cls, 0, 32);
        for (unsigned m = 3 + rnd(2), i = 0; i < m;) {
            int b = ALPHA[rnd(NALPHA)];
            if (!(cls[b >> 3] >> (b & 7) & 1)) { set_add(cls, b); i++; }
        }
    } while (not && !memcmp(cls, not, 32));
}

/* Appends to `a` the stretch [lo, end) of verify-YES core positions, class
 * `ca` below `mid` and `cb` from it, as spans of RC_CHUNK positions, and
 * records it (g_st_*). */
static void stretch(galt *a, int lo, int mid, int end, const uint8_t ca[32], const uint8_t cb[32])
{
    for (int start = lo; start < end && a->nspan < G2W_MAXSPAN - 1;) {
        gspan *sp = &a->span[a->nspan++];
        memset(sp, 0, sizeof *sp);
        sp->start = start;
        sp->len = end - start > RC_CHUNK ? RC_CHUNK : end - start;
        sp->verify = G2W_YES;
        sp->core_lo = 0;
        sp->core_len = sp->len;
        for (int j = 0; j < sp->len; j++) memcpy(sp->set[j], start + j < mid ? ca : cb, 32);
        start += sp->len;
    }
    g_st_lo = lo;
    g_st_mid = mid;
    g_st_end = end;
}

/* A repeated-class site's alternative (rc_rep, above). */
static void rc_alt(galt *a)
{
    int h = RC_HEADS[rnd(NRC_HEADS)];
    uint8_t ca[32], cb[32];
    wide_class(ca, NULL);
    int k;
    if (rnd(3) == 0) {      /* MIXED: a second class from h + 1 or h + 2 */
        wide_class(cb, ca);
        int mid = h + 1 + (int)rnd(2);
        k = mid + 2 + (int)rnd(3);
        stretch(a, 0, mid, k, ca, cb);
        g_mixed = 1;
    } else {
        k = h - 1 + (int)rnd(5);
        if (k < 2) k = 2;
        stretch(a, 0, k, k, ca, ca);
    }
    if (rnd(4) == 0) {      /* a lone position of another set, inside or just after */
        gspan *q = &a->span[a->nspan++];
        memset(q, 0, sizeof *q);
        q->start = (int)rnd((unsigned)k + 1);
        q->len = 1;
        q->verify = G2W_YES;
        q->core_lo = 0;
        q->core_len = 1;
        set_add(q->set[0], ALPHA[rnd(NALPHA)]);
    }
}

/* A straddle site's stretch (st_rep, above) for head `h`, on every
 * alternative of `x` (one class, so whichever the decision takes loops). */
static void straddle(gfacts *x, int h)
{
    uint8_t ca[32];
    wide_class(ca, NULL);
    int lo = (int)rnd((unsigned)(h < 3 ? h : 3)), end = h + 1 + (int)rnd(4);
    for (int ai = 0; ai < x->nalt; ai++) stretch(&x->alt[ai], lo, end, end, ca, ca);
}

static void gen_facts(int fam, gfacts *x)
{
    memset(x, 0, sizeof *x);
    x->nalt = 1;
    x->wfloor = rnd(2) ? G2W_F_SUBJECT : G2W_F_UNSTATED;
    if (k3_inrun) {
        inrun_alt(&x->alt[0]);
        fam = -1;
    }
    switch (fam) {
    case -1:
        break;
    case FAM_PARKED: {
        int k0;
        parked_alt(&x->alt[0], &k0);
        break;
    }
    case FAM_PAIR: {
        int k0;
        x->nalt = 2;
        int pk = (int)rnd(2);           /* the alternatives are UNORDERED */
        parked_alt(&x->alt[pk], &k0);
        reseed_alt(&x->alt[1 - pk]);
        break;
    }
    case FAM_MASS: {
        galt *a = &x->alt[0];
        a->entry = G2W_E_NONE;
        a->nspan = 1 + (int)rnd(3);
        for (int i = 0; i < a->nspan; i++)
            rand_span(&a->span[i], (int)rnd(10) - 3, 1 + (int)rnd(6),
                      rnd(3) ? G2W_YES : G2W_NO, 0);
        if (rnd(4) == 0) x->wfloor = G2W_F_EXPR;
        break;
    }
    case FAM_MLINE: {
        galt *a = &x->alt[0];
        a->entry = G2W_E_NONE;
        a->nspan = 1;
        gspan *sp = &a->span[0];
        sp->start = -1;
        sp->len = 1;
        sp->verify = G2W_YES;
        sp->core_lo = 0;
        sp->core_len = 1;
        set_add(sp->set[0], '\n');
        x->wfloor = G2W_F_EXPR;
        x->floor_is_lo = 1;
        break;
    }
    case FAM_PART: {
        galt *a = &x->alt[0];
        a->entry = G2W_E_NONE;
        a->nspan = 1;
        if (rnd(2)) run_span(&a->span[0], (int)rnd(3), 1 + (int)rnd(8), -1);
        else rand_span(&a->span[0], (int)rnd(3), 1, G2W_YES, 0);
        a->span[0].verify = rnd(3) ? G2W_YES : G2W_NO;
        break;
    }
    case FAM_REPORT: {
        galt *a = &x->alt[0];
        a->entry = G2W_E_NONE;
        if (rc_rep) {
            rc_alt(a);
            break;
        }
        if (wt_rep) {
            wt_alt(x, a);
            break;
        }
        int k = c1_caseless ? 2 + (int)rnd(7) : r2_two ? 1 + (int)rnd(8)
              : wr_rep ? 1 + (int)rnd(WR_MAXK) : 1 + (int)rnd(5);
        g_wr_k = k;
        for (int start = 0; start < k; start += G2W_MAXPOS) {   /* one span but on the wide sites */
            gspan *sp = &a->span[a->nspan++];
            rand_span(sp, start, k - start > G2W_MAXPOS ? G2W_MAXPOS : k - start, G2W_YES, 0);
            sp->core_lo = 0;
            sp->core_len = sp->len;
        }
        if (c1_caseless) {  /* every position a cube, or (mixed) three in four */
            x->assign = 1;
            int mixed = (int)rnd(2);
            for (int j = 0; j < k; j++) {
                memset(a->span[0].set[j], 0, 32);
                const uint8_t *c = CUBES[rnd(NCUBES)];
                set_add(a->span[0].set[j], c[0]);
                if (!mixed || rnd(4)) set_add(a->span[0].set[j], c[1]);
                a->span[0].table[j] = 0;
            }
        }
        uint8_t tw[3];
        if (r2_two) {       /* one position two bytes; the rest all three, or
                               (one in six) one of them, so the pair is
                               mostly the rarest position: PAIR's stop */
            x->assign = 1;
            tw[0] = TWOB[rnd(NTWOB)];
            do tw[1] = TWOB[rnd(NTWOB)]; while (tw[1] == tw[0]);
            do tw[2] = TWOB[rnd(NTWOB)]; while (tw[2] == tw[0] || tw[2] == tw[1]);
            int jp = (int)rnd((unsigned)k);
            for (int j = 0; j < k; j++) {
                memset(a->span[0].set[j], 0, 32);
                if (j == jp) {
                    set_add(a->span[0].set[j], tw[0]);
                    set_add(a->span[0].set[j], tw[1]);
                } else if (rnd(6) == 0) {
                    set_add(a->span[0].set[j], tw[rnd(3)]);
                } else {
                    for (int q = 0; q < 3; q++) set_add(a->span[0].set[j], tw[q]);
                }
                a->span[0].table[j] = 0;
            }
        }
        if (h2_below) {     /* five distinct alphabet bytes a position; not REPORT
                               (E-find cannot find a set stop below the
                               candidate, so a REPORT site there is refused):
                               E-find's frames reach Table D, the rest the floor */
            x->dense = 1;
            for (int j = 0; j < k; j++) {
                memset(a->span[0].set[j], 0, 32);
                for (unsigned q = rnd(NALPHA), m = 0; m < 5; m++)
                    set_add(a->span[0].set[j], ALPHA[(q + m) % NALPHA]);
                a->span[0].table[j] = 0;
            }
            gspan *it = &a->span[a->nspan++];   /* three distinct a position */
            memset(it, 0, sizeof *it);
            it->start = -2;
            it->len = 2;
            it->verify = G2W_YES;
            it->core_lo = 0;
            it->core_len = 2;
            for (int j = 0; j < 2; j++)
                for (unsigned q = rnd(NALPHA), m = 0; m < 3; m++)
                    set_add(it->set[j], ALPHA[(q + m) % NALPHA]);
            x->wfloor = rnd(3) == 0 ? G2W_F_EXPR : G2W_F_SUBJECT;
            break;
        }
        if (s3_dense) {     /* D172 S3: a DENSE window (every position three to
                               five draws of the alphabet, under the tie-heavy
                               rate: D-hors's population, window_site.md §2.5) */
            x->dense = 1;
            x->assign = 1;
            for (int j = 0; j < k; j++) {
                memset(a->span[0].set[j], 0, 32);
                unsigned m = 3 + rnd(3);
                for (unsigned q = 0; q < m; q++) set_add(a->span[0].set[j], ALPHA[rnd(NALPHA)]);
                a->span[0].table[j] = 0;
            }
        }
        /* the caseless sites state an item less often (with none, the plan
           can be the offset-skip function's predicate: B-fn) */
        if (c1_caseless ? rnd(4) == 0 : rnd(2) != 0) {  /* an item before span 0:
                                                            FAILS (core) or SATISFIES */
            int w = 1 + (int)rnd(2);
            rand_span(&a->span[a->nspan], -w, w, rnd(3) ? G2W_YES : G2W_NO, 1);
            gspan *it = &a->span[a->nspan++];
            it->core_lo = 0;
            it->core_len = rnd(2) ? w : 0;
        }
        if (c1_caseless ? rnd(4) == 0 : rnd(2) != 0) {  /* one after it */
            rand_span(&a->span[a->nspan], k, 1, rnd(3) ? G2W_YES : G2W_NO, 0);
            gspan *it = &a->span[a->nspan++];
            it->core_lo = 0;
            it->core_len = rnd(2);
            if (r2_two && rnd(2)) {     /* a lookahead's two bytes */
                memset(it->set[0], 0, 32);
                set_add(it->set[0], tw[0]);
                set_add(it->set[0], tw[2]);
                it->table[0] = 0;
            }
        }
        if (rnd(c1_caseless ? 6 : 3) == 0) x->wfloor = G2W_F_EXPR;
        break;
    }
    default: {
        x->nalt = rnd(4) ? 1 : 2;
        for (int ai = 0; ai < x->nalt; ai++) {
            galt *a = &x->alt[ai];
            a->entry = x->nalt == 2 ? (ai == 0 ? G2W_E_PARKED : G2W_E_RESEED)
                                    : (int)(1 + rnd(3));
            a->nspan = 1 + (int)rnd(4);
            for (int i = 0; i < a->nspan; i++)
                rand_span(&a->span[i], (int)rnd(14) - 5, 1 + (int)rnd(5),
                          rnd(2) ? G2W_YES : G2W_NO, 0);
        }
        if (rnd(3) == 0) x->wfloor = G2W_F_EXPR;
        break;
    }
    }
    for (int ai = 0; ai < x->nalt; ai++)
        for (int i = 0; i < x->alt[ai].nspan; i++)
            if (x->alt[ai].span[i].start < 0 && x->wfloor == G2W_F_UNSTATED)
                x->wfloor = G2W_F_SUBJECT;
}

/* 1 iff span `g` is the run R BY ROLE (R-38 Part D, part_d.md §2.2; F-8's
 * shape rule retired for R): two or more positions stated verify NO, any
 * sets. */
static int g_run_role(const gspan *g)
{
    return g->len >= 2 && g->verify == G2W_NO;
}

/* 1 iff span `g` is a verify-YES span the kit compares whole: two or more
 * positions stated verify YES, each one member or a one-bit cube (G2's own
 * reading, written from part_d.md §2.2). */
static int g_pinned_yes(const gspan *g)
{
    if (g->len < 2 || g->verify != G2W_YES) return 0;
    for (int j = 0; j < g->len; j++) {
        int m[3], k = 0;
        for (int b = 0; b < 256 && k < 3; b++)
            if (g->set[j][b >> 3] >> (b & 7) & 1) m[k++] = b;
        if (!(k == 1 || (k == 2 && __builtin_popcount((unsigned)(m[0] ^ m[1])) == 1))) return 0;
    }
    return 1;
}

/* R is UNIQUE per alternative, and so is the verify-YES span compared whole
 * (part_d.md §2.2; wf_check): 1 iff some alternative of `x` states two of
 * either. fix (§5.1 D2, [r1pd F22]): every verify-NO multi-position span
 * after an alternative's first becomes verify YES; then every spelled
 * verify-YES one after the first gets a three-member position 0 (today's
 * fix), so the statement states one of each. */
static int two_runs(gfacts *x, int fix)
{
    int any = 0;
    for (int ai = 0; ai < x->nalt; ai++) {
        int n = 0, y = 0;
        for (int i = 0; i < x->alt[ai].nspan; i++) {
            gspan *g = &x->alt[ai].span[i];
            if (!g_run_role(g)) continue;
            if (n++ && fix) g->verify = G2W_YES;
        }
        for (int i = 0; i < x->alt[ai].nspan; i++) {
            gspan *g = &x->alt[ai].span[i];
            if (!g_pinned_yes(g)) continue;
            if (y++ && fix) { set_add(g->set[0], 'b'); set_add(g->set[0], 'c'); set_add(g->set[0], 'x'); }
        }
        if (n > 1 || y > 1) any = 1;
    }
    return any;
}

/* ---- G2's facts as the kit's statement ------------------------------------------ */

static void to_kit(const gfacts *x, mf_site *s, mf_walt *alts, mf_wspan (*spans)[G2W_MAXSPAN])
{
    for (int ai = 0; ai < x->nalt; ai++) {
        const galt *a = &x->alt[ai];
        for (int i = 0; i < a->nspan; i++) {
            const gspan *g = &a->span[i];
            mf_wspan *w = &spans[ai][i];
            memset(w, 0, sizeof *w);
            w->start = g->start;
            w->len = (uint16_t)g->len;
            w->verify = g->verify == G2W_YES ? MF_VERIFY_YES : MF_VERIFY_NO;
            w->core = MF_CORE_STATED;
            w->core_lo = (uint16_t)g->core_lo;
            w->core_len = (uint16_t)g->core_len;
            if (!w->core_len) w->core_lo = 0;
            w->set = (const uint8_t (*)[32])g->set;     /* G2's own facts: the lists */
            w->table_ref = g->table;
        }
        alts[ai].entry = a->entry == G2W_E_PARKED ? MF_ENTRY_PARKED
                       : a->entry == G2W_E_RESEED ? MF_ENTRY_RESEED : MF_ENTRY_NONE;
        alts[ai].nspan = (uint8_t)a->nspan;
        alts[ai].spans = spans[ai];
    }
    s->nalt = (uint8_t)x->nalt;
    s->alts = alts;
    s->wfloor = x->wfloor == G2W_F_EXPR ? MF_WFLOOR_EXPR
              : x->wfloor == G2W_F_SUBJECT ? MF_WFLOOR_SUBJECT : MF_WFLOOR_UNSTATED;
}

/* An alternative's empty range: its largest verify-YES core offset >= 0, -1. */
static int hy_of(const galt *a)
{
    int hy = -1;
    for (int i = 0; i < a->nspan; i++) {
        const gspan *g = &a->span[i];
        if (g->verify != G2W_YES) continue;
        for (int j = g->core_lo; j < g->core_lo + g->core_len; j++)
            if (g->start + j >= 0 && g->start + j > hy) hy = g->start + j;
    }
    return hy;
}

/* ---- the hooks ------------------------------------------------------------------- */

/* The names the hooks hand out, each kept for the site's whole render (the
 * kit may hold one across later hook calls): a ring of HNAMES, more than a
 * site of WR_MAXK offered positions asks (a ring of 8 handed a wide site's
 * function the name of its ninth table, review r35 F12's wide sites). */
enum { HNAMES = 512 };
typedef struct { int id; char names[HNAMES][48]; int nn; } hctx;

static const char *h_fn_name(void *u, uint32_t ref)
{
    hctx *h = u;
    (void)ref;
    char *p = h->names[h->nn++ % HNAMES];
    snprintf(p, 48, "g2w_f%d", h->id);
    return p;
}

static const char *h_table_name(void *u, uint32_t ref)
{
    hctx *h = u;
    char *p = h->names[h->nn++ % HNAMES];
    snprintf(p, 48, "g2w_t%d_%u", h->id, ref);
    return p;
}

/* ---- main ------------------------------------------------------------------------ */

static long fails, refused_ok, rendered, asked_ok, two_run_refused;
/* D172 S3: E-find's reach by its text's parts (K35), and the REPORT sites
   E-find cannot render, each refused */
static long ef_n, ef_libc, ef_walk, ef_hors, ef_run, ef_below, ef_report, report_refused;
static long ef_pair, ef_fn;     /* Table B's PAIR: in the loop (B-pair), the function (B-fn) */
static long ef_hwin;            /* the stop's verify-YES core window wholly below the candidate */

static void fail(int id, const char *what, const char *detail)
{
    fails++;
    if (fails <= 3000) printf("FAIL: site %d: %s: %s\n", id, what, detail ? detail : "");
}

/* ---- the frame part's classes (plan_frame.md 3.0b) ------------------------------- */

/* THE (frame_row, stream) CELLS, the text classes and the table_name
 * population, each counted (K35: the floors are run_g2_win.sh's). */
static const char *const fr_names[4] = { "E-func", "E-stmt", "E-find", "E-generic" };
static const char *const st_names[4] = { "none", "restart", "mask", "shift" };
static const char *const se_names[6] = { "", "LIBC", "LIBC_BACK", "WALK", "PAIR", "HORS" };
static long fcell[4][4];
static long fc_fn, fc_pair, fc_hors, fc_libc, fc_walk, fc_method;
static long tn_table, tn_own, tn_noffer, tn_meet, tn_term, tn_below, tn_stop_own, tn_stop_run, af_walk, af_other;
/* THE WALK-TABLE CENSUS (R-62): E-find walk sites by G2's count of the
 * stop's written compares (13: 13 or more) and whether B-walk-table's table
 * was rendered; those kept off it by an offer or the deny; the walk-table
 * stream's sites whose stop lies below the candidate, by the route the kit
 * gave them (walk, any other E-find search, another frame). */
static long wt_fire[14], wt_keep[14], wt_offered, wt_denied, wt_neg_walk, wt_neg_other, wt_neg_frame;
static mf_finder_listing g_rows;

/* The ref G2 offered at offset `off` of alternative `alt` that the text may
   take there (0: none): a covering span's offer whose own set is the set
   G2's decision `d` tests at `off` (its tset). Where spans overlap, the
   tested set is their meet, which an offering span's set need not equal:
   that offer is withheld (counted, `tn_meet`) and the position is OWN */
static uint32_t offer_of(const g2w_site *x, const g2w_dec *d, int alt, int off, long *withheld)
{
    const g2w_alt *a = &x->alt[alt];
    const uint8_t *ts = NULL;
    for (int k = 0; k < d->ntest; k++)
        if (d->toff[k] == off) ts = d->tset[k];
    for (int i = 0; i < a->nspan; i++) {
        const g2w_span *g = &a->span[i];
        if (off < g->start || off >= g->start + g->len || !g->table[off - g->start]) continue;
        if (ts && !memcmp(g->set[off - g->start], ts, 32)) return g->table[off - g->start];
        if (withheld) (*withheld)++;
    }
    return 0;
}

static uint32_t offer_at(const g2w_site *x, const g2w_dec *d, int alt, int off)
{
    return offer_of(x, d, alt, off, &tn_meet);
}

/* The walk macro's define line in the file-scope text (R-64 U2',
   walk_vector.md rev 4.1 §0.7 item 6: `#define <UP>_MF<h>_WV(S, N, C) T`):
   the FIRST such line, from `#define` to its newline (at U3 an ON artifact
   holds a second, the redefinition, r414 N1), NULL where none is written;
   its length in *len. A token search over it is bounded to that one line,
   so a later file-scope function's loop is never counted as the walk's
   (r411 CHECKS-6). */
static const char *wv_body(const char *ft, size_t *len)
{
    for (const char *p = strstr(ft, "#define "); p; p = strstr(p + 1, "\n#define ")) {
        const char *l = *p == '\n' ? p + 1 : p;
        const char *e = strchr(l, '\n');
        size_t n = e ? (size_t)(e - l) : strlen(l);
        const char *w = strstr(l, "_WV(");
        const char *m = strstr(l, "_MF");
        if (w && (size_t)(w - l) < n && m && m < w) {
            *len = n;
            return l;
        }
    }
    *len = 0;
    return NULL;
}

/* Whether `needle` occurs in the n bytes at p. */
static int span_has(const char *p, size_t n, const char *needle)
{
    size_t k = strlen(needle);
    for (size_t i = 0; p && k <= n && i <= n - k; i++)
        if (!memcmp(p + i, needle, k)) return 1;
    return 0;
}

static int marker_read(int id, uint32_t ref, const char *t, const char *ft)
{
    char nm[48];
    snprintf(nm, sizeof nm, "g2w_t%d_%u[", id, ref);
    return ref && (strstr(t, nm) || strstr(ft, nm));
}

/* Site `id`'s framed reply `w` against its rendered text and mf_result. */
static void frame_classes(int id, const g2w_site *x, const g2w_dec *d, const mf_wreply *w,
                          const mf_result *res, const char *t, const char *ft)
{
    char m[160];
    int fr = -1, efind = !strcmp(res->form_id, "window-search");
    for (int i = 0; i < 4; i++) if (!strcmp(w->frame_row, fr_names[i])) fr = i;
    if (!w->framed || fr < 0) { fail(id, "frame row", "not one of T-FRAME's four rows, or not framed"); return; }
    if (w->stream > MF_WSTREAM_SHIFT || w->search > MF_WSEARCH_HORS || w->fused < MF_WFUSED_NO ||
        w->fused > MF_WFUSED_ARM) { fail(id, "frame part", "a member outside its enum"); return; }
    fcell[fr][w->stream]++;
    /* the impossible cells (R26, R24): MASK anywhere; SHIFT off E-find; E-generic
       only RESTART; E-func and E-stmt RESTART or NONE; NONE iff ARM */
    if (w->stream == MF_WSTREAM_MASK) fail(id, "cell", "stream MASK (no frame renders it)");
    if (w->stream == MF_WSTREAM_SHIFT && fr != 2) fail(id, "cell", "stream SHIFT off E-find");
    if (fr == 3 && w->stream != MF_WSTREAM_RESTART) fail(id, "cell", "E-generic not RESTART");
    if (fr < 2 && w->stream != MF_WSTREAM_RESTART && w->stream != MF_WSTREAM_NONE)
        fail(id, "cell", "E-func/E-stmt neither RESTART nor NONE");
    if ((w->stream == MF_WSTREAM_NONE) != (w->fused == MF_WFUSED_ARM))
        fail(id, "cell", "stream NONE is not exactly fused ARM");
    /* the id resolution (Goal 5), exact emptiness: method names T-FIND's FIND
       row whose pick IS search; empty iff no row decides (E-generic, E-func,
       ARM, a walked composer arm) */
    if (w->method[0]) {
        size_t k = 0;
        while (k < g_rows.n && (strcmp(g_rows.rows[k].slot, "FIND") ||
                                strcmp(g_rows.rows[k].id, w->method))) k++;
        if (k == g_rows.n) {
            snprintf(m, sizeof m, "method `%s` names no FIND row", w->method);
            fail(id, "reply id", m);
        } else if (strcmp(g_rows.rows[k].pick, se_names[w->search])) {
            snprintf(m, sizeof m, "method `%s` picks %s, search is %s", w->method,
                     g_rows.rows[k].pick, se_names[w->search]);
            fail(id, "reply id", m);
        } else fc_method++;
    }
    if (!w->method[0] != (fr == 0 || fr == 3 || w->fused == MF_WFUSED_ARM ||
                          (fr == 1 && w->search == MF_WSEARCH_NONE)))
        fail(id, "reply id", "method's emptiness is not exactly the rows no T-FIND row decides");
    if (fr == 3 && w->search != MF_WSEARCH_NONE) fail(id, "reply id", "E-generic states a search");
    /* T-FRAME against the form: E-find iff window-search, E-generic iff wf-floor */
    if ((fr == 2) != efind || (fr == 3) != !strcmp(res->form_id, "wf-floor")) {
        snprintf(m, sizeof m, "frame_row %s on form %s", w->frame_row, res->form_id);
        fail(id, "form class", m);
    }
    if (!efind) return;
    /* the text classes per E-find site (§2.3's observable meanings) */
    int fn = strstr(ft, "_ofsskip__body(") != NULL;
    int pair = strstr(t, "_ha < ") || strstr(ft, "ha < pos");
    int hors = strstr(ft, "_sh[256]") != NULL;
    int libc = !pair && !hors && strstr(t, "memchr(") != NULL;
    int walk = !pair && !hors && !libc;
    int libcs = w->search == MF_WSEARCH_LIBC || w->search == MF_WSEARCH_LIBC_BACK;
    fc_fn += fn; fc_pair += pair; fc_hors += hors; fc_libc += libc; fc_walk += walk;
    if (fn != (w->fused == MF_WFUSED_FN)) fail(id, "text class", "fused FN is not exactly a call of _ofsskip");
    if (pair != (w->search == MF_WSEARCH_PAIR) || hors != (w->search == MF_WSEARCH_HORS) ||
        libc != libcs || walk != (w->search == MF_WSEARCH_WALK)) {
        snprintf(m, sizeof m, "search %s (method %s) on a %s text", se_names[w->search], w->method,
                 pair ? "two-memchr" : hors ? "_sh[256]" : libc ? "one-memchr" : "walk");
        fail(id, "text class", m);
    }
    if (hors != (w->stream == MF_WSTREAM_SHIFT)) fail(id, "text class", "stream SHIFT is not exactly _sh[256]");
    /* B-walk-table (R-62): its 256-byte table and its own cursor, exactly
       where the walk's stop (the reference's) has no offer, G2's count of its
       written compares is WT_FLOOR or more, and the site does not deny
       `byte-table`; the table's bytes are the stop's set */
    {
        long wl;
        const char *tb = strstr(ft, "_st[256] = {");
        /* the own cursor sits in the statement, or (R-64 U2') in the walk
           macro's define line at file scope, which the statement names */
        size_t wvl;
        const char *wvb = wv_body(ft, &wvl);
        int tab = tb != NULL, cur = strstr(t, "_k = ") || span_has(wvb, wvl, "_k = ");
        int k = d->has_stop ? wt_cmps(d->stop_set) : 0;
        int offered = d->has_stop && offer_of(x, d, w->alt, d->stop, &wl) != 0;
        int want = walk && d->has_stop && !offered && k >= WT_FLOOR && !g_wt_deny;
        if (tab != cur) fail(id, "walk table", "the table without its own cursor, or the cursor without it");
        if (tab != want) {
            snprintf(m, sizeof m, "walk %d, %d written compares, offer %d, deny %d: table %s", walk, k,
                     offered, g_wt_deny, tab ? "rendered" : "not rendered");
            fail(id, "walk table", m);
        }
        if (tab) {
            tb += strlen("_st[256] = {");
            for (int b = 0; b < 256; b++) {
                char *e;
                long v = strtol(tb, &e, 10);
                if (e == tb || v != (d->stop_set[b >> 3] >> (b & 7) & 1)) {
                    snprintf(m, sizeof m, "byte %d: the table's entry is not the stop's set", b);
                    fail(id, "walk table", m);
                    break;
                }
                tb = e + (*e == ',');
            }
        }
        if (walk && d->has_stop) {
            int kb = k > 13 ? 13 : k;
            if (tab) wt_fire[kb]++;
            else if (offered && k >= WT_FLOOR) wt_offered++;
            else if (g_wt_deny && k >= WT_FLOOR) wt_denied++;
            else wt_keep[kb]++;
        }
    }
    /* no file-scope walk macro reads an offered table, whatever the
       position (r411 SLOT-1, kept for walk_vector.md §0.5's layer-free
       reason: under a vector level the step is a file-scope function; at
       U2' a macro expands in scope, so a compile cannot see this) */
    {
        size_t wvl;
        const char *wvb = wv_body(ft, &wvl);
        char nm[48];
        snprintf(nm, sizeof nm, "g2w_t%d_", id);
        if (span_has(wvb, wvl, nm)) fail(id, "walk macro", "its body at file scope reads an offered table");
    }
    /* THE table_name POPULATION (R2): by OFFSET, through the ref G2 offered
       there; OWN never reads a marker; TABLE is read where the text member-
       tests the position (a plan position whose compare term is its own: a
       term shared by several positions is one byte compare, which reads no
       table; the stop: B-walk's find). A fused row's check is its own:
       plan_test and stop_test are NONE there (plan_frame.md §4.1) */
    int composed = w->fused == MF_WFUSED_NO, maxtab = -1000;
    for (int i = 0; i < w->nplan; i++) {
        uint32_t ref = offer_at(x, d, w->alt, w->plan[i]);
        int rd = marker_read(id, ref, t, ft), alone = 1;
        for (int k = 0; k < w->nplan; k++)
            if (k != i && w->plan_term[k] == w->plan_term[i]) alone = 0;
        /* a plan position that IS the stop, inside a run compare: B-walk's
           find reads the stop's marker (stop_test, checked below), the
           compare reads none, so that read is not the position's (d27fix
           F4: plan_tests answers the stop by C-table alone; counted) */
        if (rd && !alone && composed && w->plan_test[i] == MF_WTEST_OWN && w->has_stop &&
            w->plan[i] == w->stop && w->search == MF_WSEARCH_WALK && w->stop_test == MF_WTEST_TABLE) {
            rd = 0;
            tn_stop_run++;
        }
        if (!composed) {
            if (w->plan_test[i]) { fail(id, "table_name", "plan_test stated on a fused row"); break; }
            continue;
        }
        if (!ref) tn_noffer++;
        if (ref && !alone) tn_term++;
        /* d27fix F4 (the reply follows the text): a position E-find tests
           inside a run compare answers OWN; a shared term is only a
           candidate compare, so there either answer, and the marker check
           below holds which */
        if (w->plan_test[i] != (ref ? MF_WTEST_TABLE : MF_WTEST_OWN) &&
            !(!alone && w->plan_test[i] == MF_WTEST_OWN)) {
            snprintf(m, sizeof m, "plan[%d] (offset %d, offer %u): plan_test %u (fused %u search %u)", i, w->plan[i], ref,
                     w->plan_test[i], w->fused, w->search);
            fail(id, "table_name", m);
        } else if (rd ? w->plan_test[i] != MF_WTEST_TABLE : w->plan_test[i] == MF_WTEST_TABLE && alone) {
            snprintf(m, sizeof m, "plan[%d] (offset %d): plan_test %s, the marker %sread", i,
                     w->plan[i], ref ? "TABLE" : "OWN", rd ? "" : "not ");
            fail(id, "table_name", m);
        }
        if (w->plan_test[i] == MF_WTEST_TABLE) { tn_table++; if (w->plan[i] > maxtab) maxtab = w->plan[i]; }
        else tn_own++;
    }
    /* "plan_test past nplan" retired: a counted list has no past (MF_SITE_ABI 30) */
    if (!w->has_stop) {
        if (w->stop_test) fail(id, "table_name", "stop_test without a stop");
        return;
    }
    if (!composed) {
        if (w->stop_test) fail(id, "table_name", "stop_test stated on a fused row");
        return;
    }
    uint32_t sref = offer_at(x, d, w->alt, w->stop);
    int srd = marker_read(id, sref, t, ft);
    tn_below += w->stop < maxtab;
    if (w->stop_test != (sref ? MF_WTEST_TABLE : MF_WTEST_OWN)) {
        snprintf(m, sizeof m, "the stop (offset %d, offer %u): stop_test %u", w->stop, sref, w->stop_test);
        fail(id, "table_name", m);
    } else if (w->stop_test == MF_WTEST_OWN) {
        tn_stop_own++;
        if (srd) fail(id, "table_name", "stop_test OWN, the stop's marker read");
    } else if (w->search == MF_WSEARCH_WALK && !srd) {
        fail(id, "table_name", "B-walk's stop_test TABLE, the stop's marker not read");
    }
    if (srd && w->stop_test == MF_WTEST_TABLE) {
        if (w->search == MF_WSEARCH_WALK) {
            /* the scope rule (r411 SLOT-1): a host may declare its offered
               table inside the matcher (pcrec does), so a walk over one is
               read in the statement, never hoisted into a file-scope
               step (walk-fn declines an offered stop); counted by af_walk,
               whose floor run_g2_win.sh holds */
            if (!marker_read(id, sref, t, ""))
                fail(id, "walk macro", "B-walk's offered stop table is read only at file scope");
            af_walk++;
        } else {
            int inplan = 0;
            for (int i = 0; i < w->nplan; i++) inplan |= w->plan[i] == w->stop;
            af_other++;
            printf("g2_win_gen: stop marker read off B-walk: site %d search %s fused %u stop %d "
                   "in plan %d\n", id, se_names[w->search], w->fused, w->stop, inplan);
        }
    }
}

/* ---- THE S3 CONTROLS (D172 S3; window_site.md §5.2's deny rows) ------------------ */

/* Renders a fixed window site of kind `kind` in frame `form`/`handoff` under
 * `opts`, the tie-heavy rate when `dense` (every alphabet byte 60,000 ppm);
 * span 0 is `k` positions of `members` each, verify YES, its core the first
 * `kc` (a non-core position is one no legacy row expresses). 0 and the form
 * id and text in *form / *text, or -1 (refused). */
static int ctl_render(int kind, int form, int handoff, const char *opts, int k, int kc,
                      const char *members, int dense, const char **form_id, buf *text)
{
    static mf_wspan sp;
    static uint8_t sp_set[G2W_MAXPOS][32];
    static uint32_t sp_tab[G2W_MAXPOS];
    static mf_walt al;
    static uint32_t rate[256];
    memset(&sp, 0, sizeof sp);
    memset(sp_set, 0, sizeof sp_set);
    sp.set = (const uint8_t (*)[32])sp_set;
    sp.table_ref = sp_tab;
    sp.start = 0;
    sp.len = (uint16_t)k;
    sp.verify = MF_VERIFY_YES;
    sp.core = MF_CORE_STATED;
    sp.core_lo = 0;
    sp.core_len = (uint16_t)kc;
    for (int j = 0; j < k; j++)
        for (const char *m = members; *m; m++) set_add(sp_set[j], (unsigned char)*m);
    memset(&al, 0, sizeof al);
    al.entry = MF_ENTRY_NONE;
    al.nspan = 1;
    al.spans = &sp;
    for (int b = 0; b < 256; b++) rate[b] = 50;
    for (unsigned i = 0; i < NALPHA; i++) rate[ALPHA[i]] = 60000;
    mf_akind kd;
    memset(&kd, 0, sizeof kd);
    kd.tag = "byte-rate";
    kd.version = 1;
    kd.present = MF_KIND_PRESENT;
    kd.digest = 1;
    kd.payload = rate;
    mf_analysis an = { MF_ANALYSIS_LIST_V, 1, &kd };
    mf_site s;
    memset(&s, 0, sizeof s);
    s.abi = MF_SITE_ABI;
    s.form = (uint8_t)form;
    s.op = MF_OP_FIND;
    s.handoff = (uint8_t)handoff;
    s.empty = MF_EMPTY_MISS;
    s.use = MF_USE_POSITION;
    s.body = MF_BODY_ONESHOT;
    s.site_kind = (uint8_t)kind;
    s.span_hi = MF_SPAN_UNBOUNDED;
    s.policy = 0;
    s.opts = opts;
    s.ret_pred = MF_NO_PRED;
    s.pred.fn_ref = 1;
    s.nalt = 1;
    s.alts = &al;
    s.wfloor = MF_WFLOOR_SUBJECT;
    mf_art *art = g2_art_begin(&g_arena, "g2c", 0, NULL, dense ? &an : NULL);
    hctx hc = { 9999, { { 0 } }, 0 };
    mf_hooks h;
    memset(&h, 0, sizeof h);
    h.s = "s"; h.n = "n"; h.lo = "lo"; h.result = "r"; h.miss = "((size_t)-1)";
    h.fn_name = h_fn_name; h.u = &hc;
    buf b2 = { 0 };
    mf_sink sb = mk_sink(text), sf = mk_sink(&b2);
    mf_result res;
    mf_class c;
    int rc = mf_emit(art, &s, &h, &sb, &sf, &res);
    mf_art *aq = g2_art_begin(&g_arena, "g2c", 0, NULL, dense ? &an : NULL);
    int qc = mf_ask(aq, &s, &h, &c, rows_for(&s, RW_ASK));
    if (b2.p) bputs(text, b2.p);
    free(b2.p);
    if (!rc != !qc) return -2;          /* the query and the define disagree */
    if (rc) return -1;
    static char fid[sizeof res.form_id];
    snprintf(fid, sizeof fid, "%s", res.form_id);
    *form_id = fid;
    return 0;
}

/* THE LEVER'S STRICT VALUE PARSE (review r36 G10), mf_lever's own (the CLI's rows are
 * tests/compound/run_shell_checks.sh section (4)): `span-head=N` is plain decimal digits, 0..MF_SPAN_HEAD_MAX;
 * a sign, a space, an empty value, a trailing byte and one past the top are refused. */
static long lever_ok, lever_n;          /* counted APART (r37 H6): the call's deletion reads 0 of 8 */
static void lever_controls(long *ok)
{
    static const struct { const char *name; int refused; } c[] = {
        { "span-head=-0", 1 }, { "span-head=+8", 1 }, { "span-head= 8", 1 }, { "span-head=4096", 1 },
        { "span-head=", 1 }, { "span-head=8x", 1 }, { "span-head=08", 0 }, { "span-head=4095", 0 },
    };
    lever_n = (long)(sizeof c / sizeof c[0]);
    for (unsigned i = 0; i < sizeof c / sizeof c[0]; i++) {
        mf_art *art = mf_art_begin(&g_arena, "g2wl", 0, NULL, NULL);
        if (!art || mf_art_target(art, mf_portable_target())) { fail(-1, "lever control", "no art"); continue; }
        int rc = mf_lever(art, c[i].name);
        if (!!rc != c[i].refused) fail(-1, "lever control", c[i].name);
        else { (*ok)++; lever_ok++; }
    }
}

static void s3_controls(long *ok)
{
    const char *fid = "";
    buf t = { 0 };
    int rc = ctl_render(MF_SK_REPORT, MF_FORM_STMT, MF_H_ASSIGN, NULL, 4, 4, "a", 0, &fid, &t);
    if (rc || strcmp(fid, "window-search")) fail(-1, "control", "E-find does not render a REPORT site");
    else (*ok)++;
    free(t.p); t = (buf){ 0 };
    rc = ctl_render(MF_SK_REPORT, MF_FORM_STMT, MF_H_ASSIGN, "no-window-search", 4, 4, "a", 0, &fid, &t);
    if (rc != -1) fail(-1, "control", "no-window-search: a REPORT site rendered (or ask and define disagree)");
    else (*ok)++;
    free(t.p); t = (buf){ 0 };
    rc = ctl_render(MF_SK_REPORT, MF_FORM_FUNC, MF_H_RETURN, NULL, 4, 4, "a", 0, &fid, &t);
    if (rc != -1) fail(-1, "control", "a REPORT site in the FUNC frame rendered (the floor took it)");
    else (*ok)++;
    free(t.p); t = (buf){ 0 };
    rc = ctl_render(MF_SK_DFA_SCAN, MF_FORM_STMT, MF_H_ASSIGN, NULL, 3, 2, "ab0", 1, &fid, &t);
    if (rc || strcmp(fid, "window-search")) fail(-1, "control", "E-find does not render a DFA_SCAN site no legacy row serves");
    else (*ok)++;
    free(t.p); t = (buf){ 0 };
    rc = ctl_render(MF_SK_DFA_SCAN, MF_FORM_STMT, MF_H_ASSIGN, "no-window-search", 3, 2, "ab0", 1, &fid, &t);
    if (rc || strcmp(fid, "wf-floor")) fail(-1, "control", "no-window-search: a DFA_SCAN site not on the floor");
    else (*ok)++;
    free(t.p); t = (buf){ 0 };
    rc = ctl_render(MF_SK_REPORT, MF_FORM_STMT, MF_H_ASSIGN, NULL, 3, 3, "ab0", 1, &fid, &t);
    if (rc || !t.p || !strstr(t.p, "_sh[")) fail(-1, "control", "a dense window renders no D-hors table");
    else (*ok)++;
    free(t.p); t = (buf){ 0 };
    rc = ctl_render(MF_SK_REPORT, MF_FORM_STMT, MF_H_ASSIGN, "no-window-skip", 3, 3, "ab0", 1, &fid, &t);
    if (rc || !t.p || strstr(t.p, "_sh[")) fail(-1, "control", "no-window-skip: the D-hors table stays");
    else (*ok)++;
    free(t.p);
}

static void emit_set(buf *b, const uint8_t s[32])
{
    bputs(b, "{");
    for (int i = 0; i < 32; i++) bprintf(b, "%s%u", i ? "," : "", s[i]);
    bputs(b, "}");
}

/* ---- THE SPAN FORMS' LOOPS (R-45 r45_reply rev 6 §3 "The forms"; review r35
 * F14, F16, F17) ------------------------------------------------------------------ */

enum { MAXLOOP = 96 };
static int g_head = -1;                 /* the pass's lever head; -1 the default */
/* The SHIPPED head, a G2 LITERAL (review r36 G1; never read from window.c): the default
 * pass's loops are pinned (exactly, and none below it) at this head, so a wrong shipped
 * constant is red here. */
enum { G2W_SHIPPED_HEAD = 64 };
static int pin_head(void) { return g_head < 0 ? G2W_SHIPPED_HEAD : g_head; }
static long pin_sites, pin_loops, mixed_sites, mixed_looped, legit_loops;

/* The loops text `t` renders (wf_loop's `size_t <J> = LO; for (; <J> < END;`):
 * appends their [lo, end) to lo[]/end[] from *n (at most MAXLOOP); 0, or -1
 * where a loop head does not read so (the text's shape moved: a FAIL). */
static int parse_loops(const char *t, int *lo, int *end, int *n)
{
    for (const char *p = t; (p = strstr(p, "_j = "));) {
        int a, b, used = 0;
        if (sscanf(p, "_j = %d; for (; %n", &a, &used) != 1 || !used) return -1;
        const char *q = strstr(p + used, "_j < ");
        if (!q || sscanf(q, "_j < %d;", &b) != 1) return -1;
        if (*n < MAXLOOP) { lo[*n] = a; end[*n] = b; }
        ++*n;
        p = q;
    }
    return 0;
}

static int count_of(const char *t, const char *w)
{
    int k = 0;
    for (const char *p = t; (p = strstr(p, w)); p += strlen(w)) k++;
    return k;
}

/* G2's own reading of kind 2 (r45_reply §3 "The forms"): a set no run
 * compare (kind 1, one member or a one-bit cube) can take: three or more
 * members, two that are no cube, or none (an empty meet: its loop, like its
 * lone test, never holds). */
static int wide_set(const uint8_t s[32])
{
    int m[3], k = 0;
    for (int b = 0; b < 256 && k < 3; b++) if (s[b >> 3] >> (b & 7) & 1) m[k++] = b;
    return k != 1 && !(k == 2 && __builtin_popcount((unsigned)(m[0] ^ m[1])) == 1);
}

/* One tested entry as the forms read it. */
typedef struct { int off, core; const uint8_t *set; uint32_t offer; } ent;

/* THE LOOPS THE TEXT MUST RENDER at head `h` over entries e[0..n) (ascending
 * offsets; the entry at offset `skip` excluded, INT32_MIN: none): every
 * maximal stretch of two or more entries at consecutive offsets, each at or
 * past h, core, WIDE, one set and one offer, is ONE loop; anything else is a
 * lone test. Writes [lo, end) pairs; their count. */
static int expect_loops(const ent *e, int n, int skip, int h, int *lo, int *end)
{
    int m = 0;
    for (int i = 0; i < n;) {
        if (e[i].off < h || e[i].off == skip || !e[i].core || !wide_set(e[i].set)) { i++; continue; }
        int j = i + 1;
        while (j < n && e[j].off != skip && e[j].off == e[j - 1].off + 1 && e[j].core &&
               !memcmp(e[j].set, e[i].set, 32) && e[j].offer == e[i].offer)
            j++;
        if (j - i >= 2 && m < MAXLOOP) { lo[m] = e[i].off; end[m] = e[j - 1].off + 1; m++; }
        i = j - i >= 2 ? j : i + 1;
    }
    return m;
}

static void sort_pairs(int *lo, int *end, int n)
{
    for (int i = 1; i < n; i++)
        for (int j = i; j > 0 && lo[j - 1] > lo[j]; j--) {
            int t = lo[j]; lo[j] = lo[j - 1]; lo[j - 1] = t;
            t = end[j]; end[j] = end[j - 1]; end[j - 1] = t;
        }
}

/* Site `id`'s loops against G2's own reading. Every loop: at or past the
 * head (where the pass names one), over consecutive TESTED entries (G2's
 * decision `d`: the plan and the stop) that are core and carry one WIDE set
 * and one offer (`ok`: a loop over anything else tests a byte against the
 * wrong set, S3277's class). Where `pin` (the form's skipped entry is known:
 * `skip`), the loops are EXACTLY G2's expectation, start and end (F14, F17:
 * a loop starting late, ending short or missing is red at the text). */
static void loops_check(int id, const g2w_site *x, const g2w_dec *d, const char *t, const char *ft,
                        int h, int pin, int skip)
{
    int lo[MAXLOOP], end[MAXLOOP], n = 0;
    char m[200];
    if (parse_loops(t, lo, end, &n) || parse_loops(ft, lo, end, &n) || n > MAXLOOP) {
        fail(id, "span loop", "a loop's head does not read `<J> = LO; for (; <J> < END;`");
        return;
    }
    if (n != count_of(t, "_j == ") + count_of(ft, "_j == ")) {
        fail(id, "span loop", "the loop heads and their tails `<J> == END` disagree");
        return;
    }
    static ent e[G2W_NOFF + 1];
    int ne = 0;
    for (int k = 0; k < d->ntest; k++) {
        int tested = d->has_stop && d->toff[k] == d->stop;
        for (int i = 0; i < d->nplan && !tested; i++) tested = d->plan[i] == d->toff[k];
        if (!tested) continue;      /* a bound-only position: C-bound's, never an entry */
        e[ne++] = (ent){ d->toff[k], d->tcore[k], d->tset[k], offer_of(x, d, d->alt, d->toff[k], NULL) };
    }
    sort_pairs(lo, end, n);
    for (int l = 0; l < n; l++) {
        if (h >= 0 && lo[l] < h) {
            snprintf(m, sizeof m, "a loop from offset %d, below the head %d", lo[l], h);
            fail(id, "span loop", m);
            return;
        }
        int i = 0;
        while (i < ne && e[i].off != lo[l]) i++;
        int ok = end[l] - lo[l] >= 2 && i + (end[l] - lo[l]) <= ne;
        for (int j = i; ok && j < i + (end[l] - lo[l]); j++)
            ok = e[j].off == lo[l] + (j - i) && e[j].core && wide_set(e[j].set) &&
                 !memcmp(e[j].set, e[i].set, 32) && e[j].offer == e[i].offer;
        if (!ok) {
            snprintf(m, sizeof m, "the loop [%d, %d) is not one WIDE core set over tested entries", lo[l], end[l]);
            fail(id, "span loop", m);
            return;
        }
        legit_loops++;
    }
    if (!pin || h < 0) return;
    int xlo[MAXLOOP], xend[MAXLOOP];
    int xn = expect_loops(e, ne, skip, h, xlo, xend);
    int same = xn == n;
    for (int l = 0; same && l < n; l++) same = xlo[l] == lo[l] && xend[l] == end[l];
    if (!same) {
        int w = snprintf(m, sizeof m, "head %d: loops", h);
        for (int l = 0; l < n && w < 120; l++) w += snprintf(m + w, sizeof m - (size_t)w, " [%d,%d)", lo[l], end[l]);
        w += snprintf(m + w, sizeof m - (size_t)w, "; G2's");
        for (int l = 0; l < xn && w < 180; l++) w += snprintf(m + w, sizeof m - (size_t)w, " [%d,%d)", xlo[l], xend[l]);
        fail(id, "span loop pin", m);
        return;
    }
    pin_sites += xn > 0;
    pin_loops += xn;
}

/* ---- THE LONG ROWS (r45_reply rev 6 §3 "Long cases"; review r35 F12, F15) ------- */

/* k = 500 and the longest stretch one alternative states (g2_win.h: 1024
 * here, 4095 from MF_WSPAN_POS's raise): a fixed handful each, not part of
 * the random space. Each in two site kinds (a
 * REPORT site, E-find's, and a DFA_SCAN one), one class or two (mixed from
 * k / 2 + 1), and, in the default pass, three option states: the shipped
 * head, the DENY `no-span-loop` (I: no loop anywhere, the deny's witness at
 * a width past 64, F15) and the FORCE `span-loop` (L); in a head pass, the
 * pass's head. */
static const int LONG_K[] = { 500, G2W_MAXSPAN * G2W_MAXPOS < 4095 ? G2W_MAXSPAN * G2W_MAXPOS : 4095 };
static const char *const LONG_A = "abc", *const LONG_B = "01x\n";
static long long_rendered, long_deny, long_looped, long_pinned, long_pinned_def, long_pinned_force;

static void long_rows(buf *defs, buf *ld, long *nl)
{
    static uint8_t lset[MF_WREACH][32];
    _Static_assert(G2W_MAXSPAN <= MF_WMAX_SPAN, "G2W_MAXSPAN is past the kit's MF_WMAX_SPAN");
    static uint32_t ltab[MF_WREACH];
    static mf_wspan lsp[G2W_MAXSPAN];
    static const char *const stn[3] = { "head", "deny", "force" };
    int nstates = g_head < 0 ? 3 : 1;
    for (unsigned ki = 0; ki < sizeof LONG_K / sizeof LONG_K[0]; ki++)
        for (int rep = 0; rep < 2; rep++)
            for (int mixed = 0; mixed < 2; mixed++)
                for (int st = 0; st < nstates; st++) {
                    int k = LONG_K[ki], mid = mixed ? k / 2 + 1 : k, id = 900000 + (int)*nl;
                    uint8_t a[32] = { 0 }, b[32] = { 0 };
                    for (const char *c = LONG_A; *c; c++) set_add(a, (unsigned char)*c);
                    for (const char *c = LONG_B; *c; c++) set_add(b, (unsigned char)*c);
                    memset(lset, 0, sizeof lset);
                    for (int j = 0; j < k; j++) memcpy(lset[j], j < mid ? a : b, 32);
                    mf_walt al;
                    memset(&al, 0, sizeof al);
                    al.entry = MF_ENTRY_NONE;
                    for (int start = 0; start < k; start += G2W_MAXPOS) {
                        mf_wspan *w = &lsp[al.nspan++];
                        memset(w, 0, sizeof *w);
                        w->start = start;
                        w->len = (uint16_t)(k - start > G2W_MAXPOS ? G2W_MAXPOS : k - start);
                        w->verify = MF_VERIFY_YES;
                        w->core = MF_CORE_STATED;
                        w->core_lo = 0;
                        w->core_len = w->len;
                        w->set = (const uint8_t (*)[32])lset[start];
                        w->table_ref = ltab + start;
                    }
                    al.spans = lsp;
                    mf_site s;
                    memset(&s, 0, sizeof s);
                    s.abi = MF_SITE_ABI;
                    s.form = MF_FORM_STMT;
                    s.op = MF_OP_FIND;
                    s.handoff = MF_H_ASSIGN;
                    s.empty = MF_EMPTY_MISS;
                    s.use = MF_USE_POSITION;
                    s.body = MF_BODY_ONESHOT;
                    s.site_kind = rep ? MF_SK_REPORT : MF_SK_DFA_SCAN;
                    s.span_hi = MF_SPAN_UNBOUNDED;
                    s.opts = st == 1 ? "no-span-loop" : st == 2 ? "span-loop" : NULL;
                    s.pred.fn_ref = 1;
                    s.nalt = 1;
                    s.alts = &al;
                    s.wfloor = MF_WFLOOR_SUBJECT;
                    char pfx[24];
                    snprintf(pfx, sizeof pfx, "g2l%d", (int)*nl);
                    mf_art *art = g2_art_begin(&g_arena, pfx, 0, NULL, NULL);
                    mf_wreply r;
                    if (!art || mf_wdecide(art, &s, NULL, MF_WCALL_NONE, &r, rows_for(&s, RW_NONE))) {
                        fail(id, "long row: mf_wdecide refused", art ? mf_art_error(art) : NULL);
                        continue;
                    }
                    hctx hc = { id, { { 0 } }, 0 };
                    mf_hooks h;
                    memset(&h, 0, sizeof h);
                    h.s = "s"; h.n = "n"; h.lo = "lo"; h.result = "r"; h.miss = "((size_t)-1)";
                    h.indent = "    ";
                    h.fn_name = h_fn_name; h.table_name = h_table_name; h.u = &hc;
                    buf body = { 0 }, file = { 0 };
                    mf_sink sb = mk_sink(&body), sf = mk_sink(&file);
                    mf_result res;
                    memset(&res, 0, sizeof res);
                    if (mf_emit(art, &s, &h, &sb, &sf, &res) || mf_art_end(art, NULL)) {
                        fail(id, "long row: render refused", mf_art_error(art));
                        free(body.p); free(file.p);
                        continue;
                    }
                    long_rendered++;
                    const char *t = body.p ? body.p : "", *ft = file.p ? file.p : "";
                    int lo[MAXLOOP], end[MAXLOOP], n = 0;
                    if (parse_loops(t, lo, end, &n) || parse_loops(ft, lo, end, &n) || n > MAXLOOP)
                        fail(id, "long row", "a loop's head does not read `<J> = LO; for (; <J> < END;`");
                    int hh = st == 2 ? 0 : st == 1 ? -1 : g_head;
                    int hp = st == 2 ? 0 : st == 1 ? -1 : pin_head();   /* the checks' head: the shipped literal by default */
                    if (st == 1) {
                        if (n) fail(id, "long row", "the deny `no-span-loop` renders a loop (I has none)");
                        else long_deny++;
                    } else if (!n) {
                        fail(id, "long row", "no loop past the head on a stretch of 500 or more positions");
                    } else {
                        long_looped++;
                        sort_pairs(lo, end, n);
                        if (hp >= 0 && lo[0] < hp) fail(id, "long row", "a loop below the head");
                        /* the exact pin: entries 0..k-1, the stop skipped
                           where C-stop dropped it from the plan (E-find) */
                        int skip = INT32_MIN, inplan = 0;
                        for (int i = 0; i < (int)r.nplan; i++) inplan |= r.plan[i] == r.stop;
                        if (r.has_stop && !inplan && !strcmp(res.form_id, "window-search")) skip = r.stop;
                        if (hp >= 0 && !strstr(ft, "_sh[256]") && !strstr(ft, "_ofsskip__body(")) {
                            static ent e[MF_WREACH];
                            for (int j = 0; j < k; j++) e[j] = (ent){ j, 1, lset[j], 0 };
                            int xlo[MAXLOOP], xend[MAXLOOP];
                            int xn = expect_loops(e, k, skip, hp, xlo, xend);
                            int same = xn == n;
                            for (int l = 0; same && l < n; l++) same = xlo[l] == lo[l] && xend[l] == end[l];
                            char m[160];
                            snprintf(m, sizeof m, "k %d mid %d head %d (%s): first loop [%d,%d), G2's [%d,%d), %d vs %d loops",
                                     k, mid, hp, res.form_id, lo[0], end[0], xn ? xlo[0] : -1, xn ? xend[0] : -1, n, xn);
                            if (!same) fail(id, "long row pin", m);
                            else { long_pinned++; long_pinned_def += st == 0; long_pinned_force += st == 2; }
                        }
                    }
                    bputs(defs, ft);
                    bprintf(defs, "static size_t g2wl_call%ld(const unsigned char *s, size_t n, size_t lo, "
                                  "size_t fl, int *wrote, int *missed)\n{\n    (void)fl; (void)s; (void)n;\n"
                                  "    *missed = 0;\n    size_t r = G2W_UNWRITTEN;\n%s    *wrote = r != G2W_UNWRITTEN;\n"
                                  "    return r;\n}\n\n", *nl, t);
                    bprintf(ld, "    { \"long%d-%s-%s-%s\", %d, %d, %d, %d, %d, %d, ", k, rep ? "report" : "scan",
                            mixed ? "mixed" : "one", stn[st], k, mid, hh, st, rep, r.has_stop ? r.stop : -1);
                    emit_set(ld, a);
                    bputs(ld, ", ");
                    emit_set(ld, b);
                    bprintf(ld, ", g2wl_call%ld },\n", *nl);
                    ++*nl;
                    free(body.p);
                    free(file.p);
                }
}

int main(int argc, char **argv)
{
    if (argc != 4) { fprintf(stderr, "usage: g2_win_gen SEED NSITES OUTDIR\n"); return 2; }
    /* stdout LINE-BUFFERED (lane r62fix): against the MF_TRACE kit this log
       is written by two streams, our printf (a FILE: fully buffered when it
       is a file, 4096 bytes) and the kit's MFTRACE lines (stderr, unbuffered;
       the REACH block at exit, from an atexit handler, before stdio's final
       flush). A buffer boundary inside a line then splices the MFTRACE lines
       into it, and the runner's line-anchored greps lose both halves: the
       cloud's traced default pass lost `g2_win_gen: loops` this way (run
       52125244713, Linux; the boundary moves with every byte printed before
       it, so the Mac did not show it). Whole lines cannot be spliced. */
    setvbuf(stdout, NULL, _IOLBF, 0);
    rng = strtoull(argv[1], NULL, 10) * 2654435761ull + 0x9E3779B97F4A7C15ull;
    int nsites = atoi(argv[2]);
    mf_finder_rows(&g_rows);
    const char *s3n = getenv("G2W_S3_SITES");
    int n3 = s3n ? atoi(s3n) : 400;
    const char *c1n = getenv("G2W_C1_SITES");
    int n4 = c1n ? atoi(c1n) : 300;
    const char *r2n = getenv("G2W_R2_SITES");
    int n5 = r2n ? atoi(r2n) : 300;
    const char *h2n = getenv("G2W_H2_SITES");
    int n6 = h2n ? atoi(h2n) : 100;
    const char *k3n = getenv("G2W_K3_SITES");
    int n7 = k3n ? atoi(k3n) : 200;
    const char *rcn = getenv("G2W_RC_SITES");
    int n8 = rcn ? atoi(rcn) : 150;
    const char *stn = getenv("G2W_ST_SITES");
    int n9 = stn ? atoi(stn) : 448;     /* ~7 per (family, head) pair, the pairs   */
                                        /* the floors hold (224 left 2 at head 64) */
    const char *wrn = getenv("G2W_WR_SITES");
    int n10 = wrn ? atoi(wrn) : 60;
    const char *wtn = getenv("G2W_WT_SITES");
    int n11 = wtn ? atoi(wtn) : 400;
    const char *shn = getenv("G2W_SPAN_HEAD");
    if (shn && *shn) {
        snprintf(g_span_lever, sizeof g_span_lever, "span-head=%s", shn);
        g_head = atoi(shn);
    }
    /* the head passes (run_g2_win.sh): the span forms' streams and the long
       rows alone, the S2..K3 populations (which state no stretch) left out */
    const char *fo = getenv("G2W_FORMS_ONLY");
    if (fo && *fo == '1') nsites = n3 = n4 = n5 = n6 = n7 = n11 = 0;
    const int base8 = nsites + n3 + n4 + n5 + n6 + n7, ntotal = base8 + n8 + n9 + n10 + n11;
    long loops[FAM_N + 1] = { 0 };      /* sites whose text loops, per family (+ the repeated-class) */
    long k3_lever = 0;
    long k3_rendered = 0, k3_agree = 0, k3_filt = 0;   /* in-run sites rendered; library stop == reference's; the in-run filter decides */
    buf defs = { 0 }, table = { 0 }, data = { 0 };
    long famn[FAM_N] = { 0 }, frames[4] = { 0 };

    /* THE CONTROL (S2 commit 6: the family is every art's): a window site on
       an art that previews nothing is decided, and a site stating only spans
       renders there */
    {
        gfacts x;
        gen_facts(FAM_PARKED, &x);
        mf_site s;
        memset(&s, 0, sizeof s);
        mf_walt alts[2];
        static mf_wspan spans[2][G2W_MAXSPAN];
        to_kit(&x, &s, alts, spans);
        s.abi = MF_SITE_ABI;
        s.form = MF_FORM_STMT; s.op = MF_OP_FIND; s.handoff = MF_H_ASSIGN;
        s.empty = MF_EMPTY_MISS; s.body = MF_BODY_ONESHOT;
        mf_art *art = g2_art_begin(&g_arena, "g2w", 0, NULL, NULL);
        mf_wreply r;
        if (mf_wdecide(art, &s, NULL, MF_WCALL_NONE, &r, rows_for(&s, RW_CTL)))
            fail(-1, "control", "mf_wdecide refused on a plain art");
        else refused_ok++;
        buf b1 = { 0 }, b2 = { 0 };
        mf_sink sb = mk_sink(&b1), sf = mk_sink(&b2);
        mf_hooks h;
        memset(&h, 0, sizeof h);
        h.s = "s"; h.n = "n"; h.lo = "lo"; h.result = "r"; h.miss = "((size_t)-1)";
        mf_result res;
        if (mf_emit(art, &s, &h, &sb, &sf, &res))
            fail(-1, "control", mf_art_error(art));
        else refused_ok++;
        if (strcmp(res.form_id, "") == 0) fail(-1, "control", "a spans-only site named no form");
        else refused_ok++;
        /* R-55 LC-1a (landctx_design.md rev 3.1 "The statement"): a window
           site's host `pred` never reaches site_check, so window_check.c's
           wf_old_fields is the third clear site of the presence facts: a
           window site stating `ctx_exact`, `omin` or `member_order` is
           REFUSED by that rule (the error names it). Review r256 F3 adds the
           rest of the family the window route never reads: a `preds[]`
           entry's `ctx_exact` or `span_class` PRESENCE (and, ruling R1, its
           `omin` and `member_order`), and the site-level
           presence statement (`npspan`/`pspans`, `head_max`, `pres_proof`),
           each refused by ITS OWN rule */
        enum { NWCTX = 10 };
        for (int v = 0; v < NWCTX; v++) {
            static const char *const nm[NWCTX] = {
                "ctx_exact", "omin", "member_order", "preds[].ctx_exact", "preds[].span_class",
                "pspans", "head_max", "pres_proof", "preds[].omin", "preds[].member_order" };
            static const char *const want[NWCTX] = {
                "a window site states a presence fact", "a window site states a presence fact",
                "a window site states a presence fact",
                "a window site's `preds[]` entry states a presence fact",
                "a window site's `preds[]` entry states a presence fact",
                "a window site states presence spans", "a window site states `head_max`",
                "a window site states `pres_proof`",
                "a window site's `preds[]` entry states a presence fact",
                "a window site's `preds[]` entry states a presence fact" };
            static mf_pred wp, wps;
            mf_site sv = s;
            memset(&wp, 0, sizeof wp);
            memset(&wps, 0, sizeof wps);
            if (v == 0) sv.pred.ctx_exact = 1;
            else if (v == 1) sv.pred.omin = 1;
            else if (v == 2) sv.pred.member_order = 1;
            else if (v == 3 || v == 4 || v == 8 || v == 9) {
                if (v == 3) wp.ctx_exact = 1;
                else if (v == 4) wp.span_class = MF_SPAN_PRESENCE;
                else if (v == 8) wp.omin = 1;
                else wp.member_order = 1;
                sv.npred = 1;
                sv.preds = &wp;
            } else if (v == 5) {
                wps.span_class = MF_SPAN_PRESENCE;
                sv.npspan = 1;
                sv.pspans = &wps;
            } else if (v == 6) sv.head_max = 7;
            else sv.pres_proof.stated = 1;
            mf_art *av = g2_art_begin(&g_arena, "g2w", 0, NULL, NULL);
            buf v1 = { 0 }, v2 = { 0 };
            mf_sink vb = mk_sink(&v1), vf = mk_sink(&v2);
            int rc = mf_emit(av, &sv, &h, &vb, &vf, &res);
            const char *err = rc ? mf_art_error(av) : NULL;
            if (!err || !strstr(err, want[v])) {
                fail(-1, "LC-1a: a window site stating a presence fact not refused by wf_old_fields", nm[v]);
            } else {
                refused_ok++;
                printf("G2WCTX refused %s: \"%s\"\n", nm[v], err);
            }
            free(v1.p); free(v2.p);
        }
        /* R-70 / review r444 CODE-1: every pcrec FIND is a WINDOW site, so its hit-stream refusal is wf_check's OWN
           kit_stream_check call (window_check.c; mf_define skips site_check when the family routes), which g2_gen's
           windowless refusal table never reaches. The site above is FIND/STMT/ASSIGN: hit_stream 1 renders (the
           control), 2 is refused by the range rule and 1 on the STMT/ON_MISS frame by the frame rule, each by ITS OWN
           message. run_g2_win.sh holds the three lines by equality; S6072 plants the call's removal. */
        {
            static const struct { const char *nm; unsigned v; int onmiss; const char *want; } hs[3] = {
                { "control", 1, 0, NULL },
                { "range", 2, 0, "`hit_stream` is not 0 or 1" },
                { "frame", 1, 1, "`hit_stream` (the hit stream, R-70) is for a FIND / STMT / ASSIGN site only" } };
            for (int v = 0; v < 3; v++) {
                mf_site sv = s;
                sv.hit_stream = hs[v].v;
                if (hs[v].onmiss) sv.handoff = MF_H_ON_MISS;
                mf_art *av = g2_art_begin(&g_arena, "g2w", 0, NULL, NULL);
                buf v1 = { 0 }, v2 = { 0 };
                mf_sink vb = mk_sink(&v1), vf = mk_sink(&v2);
                int rc = mf_emit(av, &sv, &h, &vb, &vf, &res);
                const char *err = rc ? mf_art_error(av) : NULL;
                if (!hs[v].want) {
                    if (rc || !v1.len) fail(-1, "R-70: a window FIND/STMT/ASSIGN site with hit_stream 1 does not render", err);
                    else { refused_ok++; printf("G2WSTREAM control: a window FIND/STMT/ASSIGN site with hit_stream 1 renders\n"); }
                } else if (!err || !strstr(err, hs[v].want)) {
                    fail(-1, "R-70: a window site's bad hit_stream not refused by wf_check's kit_stream_check", hs[v].nm);
                } else {
                    refused_ok++;
                    printf("G2WSTREAM refused %s: \"%s\"\n", hs[v].nm, err);
                }
                free(v1.p); free(v2.p);
            }
        }
        s3_controls(&refused_ok);
        lever_controls(&refused_ok);
    }

    bputs(&defs, "#include <stddef.h>\n#include <stdint.h>\n#include <string.h>\n"
                 "#include \"g2_win.h\"\n#define G2W_UNWRITTEN ((size_t)-2)\n\n");
    for (int id = 0; id < ntotal; id++) {
        if (id == nsites) {             /* D172 S3's dense sites: their own stream */
            rngp = &rng3;
            s3_dense = 1;
        }
        if (id == nsites + n3) {        /* the caseless sites: theirs */
            rngp = &rng4;
            s3_dense = 0;
            c1_caseless = 1;
        }
        if (id == nsites + n3 + n4) {   /* the two-byte sites: theirs */
            rngp = &rng5;
            c1_caseless = 0;
            r2_two = 1;
        }
        if (id == nsites + n3 + n4 + n5) {  /* the below-window sites: theirs */
            rngp = &rng6;
            r2_two = 0;
            h2_below = 1;
        }
        if (id == nsites + n3 + n4 + n5 + n6) {  /* the in-run sites: theirs */
            rngp = &rng7;
            h2_below = 0;
            k3_inrun = 1;
        }
        if (id == base8) {              /* the repeated-class sites: theirs */
            rngp = &rng8;
            k3_inrun = 0;
            rc_rep = 1;
        }
        if (id == base8 + n8) {         /* the straddle sites: theirs */
            rngp = &rng9;
            rc_rep = 0;
            st_rep = 1;
        }
        if (id == base8 + n8 + n9) {    /* the wide REPORT sites: theirs */
            rngp = &rng10;
            st_rep = 0;
            wr_rep = 1;
        }
        if (id == base8 + n8 + n9 + n10) {  /* the walk-table sites: theirs */
            rngp = &rng11;
            wr_rep = 0;
            wt_rep = 1;
        }
        int sti = id - base8 - n8;      /* a straddle site's family, then head, in turn */
        int fam = st_rep ? sti % FAM_N
                : k3_inrun ? FAM_MASS : s3_dense || c1_caseless || r2_two || h2_below || rc_rep || wr_rep || wt_rep ? FAM_REPORT
                : id < FAM_N * 4 ? id % FAM_N : (int)rnd(FAM_N);
        gfacts gf;
        g_st_lo = g_st_mid = g_st_end = g_mixed = 0;
        gen_facts(fam, &gf);
        if (st_rep) straddle(&gf, RC_HEADS[(sti / FAM_N) % (int)NRC_HEADS]);
        mixed_sites += g_mixed;
        if (!k3_inrun) famn[fam]++;
        /* TWO SPANS OF R'S SHAPE in one alternative are REFUSED (F-8 ruling;
           wf_check): count it on a preview art, then state one R */
        if (two_runs(&gf, 0)) {
            mf_site t;
            memset(&t, 0, sizeof t);
            mf_walt talts[2];
            static mf_wspan tspans[2][G2W_MAXSPAN];
            to_kit(&gf, &t, talts, tspans);
            t.abi = MF_SITE_ABI;
            t.op = MF_OP_FIND;
            mf_art *ar = g2_art_begin(&g_arena, "g2w", 0, NULL, NULL);
            mf_wreply tr;
            if (!mf_wdecide(ar, &t, NULL, MF_WCALL_NONE, &tr, rows_for(&t, RW_CTL)))
                fail(id, "two runs", "an alternative stating two R spans or two whole-compared verify-YES spans was decided");
            else { refused_ok++; two_run_refused++; }
            two_runs(&gf, 1);
        }
        /* every offer its own id within the site (one table per id) */
        for (int ai = 0, k = 0; ai < gf.nalt; ai++)
            for (int i = 0; i < gf.alt[ai].nspan; i++)
                for (int j = 0; j < gf.alt[ai].span[i].len; j++)
                    if (gf.alt[ai].span[i].table[j]) gf.alt[ai].span[i].table[j] = (uint32_t)++k;
        g2w_site x;
        memset(&x, 0, sizeof x);
        static g2w_span views[2][G2W_MAXSPAN];
        view(&gf, &x, views);
        static uint32_t rate[256];
        /* the rate: NONE, skewed, or tie-heavy (every alphabet byte equal) */
        x.rate_kind = (int)rnd(3);
        if (gf.dense) x.rate_kind = 2;
        if (k3_inrun) {
            x.rate_kind = rnd(4) ? (int)rnd(2) * 2 : 1;     /* mostly NONE or the ties */
            x.run_left = rnd(4) != 0;
            k3_lever += x.run_left;
        }
        if (x.rate_kind == 1) {
            for (int b = 0; b < 256; b++) rate[b] = 1 + rnd(40);
            for (unsigned i = 0; i < NALPHA; i++) rate[ALPHA[i]] = 1000 + rnd(120000);
        } else if (x.rate_kind == 2) {
            for (int b = 0; b < 256; b++) rate[b] = 50;
            for (unsigned i = 0; i < NALPHA; i++) rate[ALPHA[i]] = 60000;
        }
        x.rate = x.rate_kind ? rate : NULL;
        mf_akind kind;
        memset(&kind, 0, sizeof kind);
        kind.tag = "byte-rate";
        kind.version = 1;
        kind.present = MF_KIND_PRESENT;
        kind.digest = 1;
        kind.payload = rate;
        mf_analysis an = { MF_ANALYSIS_LIST_V, 1, &kind };

        mf_site s;
        memset(&s, 0, sizeof s);
        mf_walt alts[2];
        static mf_wspan spans[2][G2W_MAXSPAN];
        to_kit(&gf, &s, alts, spans);
        s.abi = MF_SITE_ABI;
        s.op = MF_OP_FIND;
        s.body = MF_BODY_ONESHOT;
        static const uint8_t kinds[] = { MF_SK_DFA_SCAN, MF_SK_DFA_HAT, MF_SK_HYB_PF,
                                         MF_SK_VM_ATTEMPT, MF_SK_DFA_ATTEMPT, MF_SK_REPORT };
        s.site_kind = fam == FAM_MLINE ? MF_SK_DFA_ATTEMPT : kinds[rnd(fam == FAM_REPORT ? 6 : 5)];
        /* the below-window sites are never REPORT: E-find finds no set stop below the
           candidate, so one would be refused (their population is Table D's scope) */
        if (h2_below && s.site_kind == MF_SK_REPORT) s.site_kind = MF_SK_DFA_SCAN;
        /* the walk-table sites with the stop below the candidate likewise */
        if (wt_rep && !gf.assign && s.site_kind == MF_SK_REPORT) s.site_kind = MF_SK_DFA_SCAN;
        s.span_hi = MF_SPAN_UNBOUNDED;
        s.policy = 0;
        s.pred.fn_ref = 1;
        g_wt_deny = wt_rep && rnd(8) == 0;
        s.opts = g_wt_deny ? "no-byte-table" : NULL;

        char pfx[24];
        snprintf(pfx, sizeof pfx, "g2w%d", id);
        mf_art *art = g2_art_begin(&g_arena, pfx, 0, NULL,
                                   x.rate_kind ? &an : NULL);
        if (art && x.run_left && mf_lever(art, "run-tie-left")) { fail(id, "mf_lever", mf_art_error(art)); continue; }
        mf_wreply r;
        if (mf_wdecide(art, &s, NULL, MF_WCALL_NONE, &r, rows_for(&s, RW_NONE))) { fail(id, "mf_wdecide refused", art ? mf_art_error(art) : NULL); continue; }
        /* the reply, field by field */
        x.reply.alt = r.alt; x.reply.reseed = r.reseed; x.reply.has_stop = r.has_stop;
        x.reply.stop = r.stop; memcpy(x.reply.stop_set, r.stop_set, 32);
        x.reply.nplan = r.nplan;
        for (int i = 0; i < r.nplan; i++) { x.reply.plan[i] = r.plan[i]; x.reply.plan_term[i] = r.plan_term[i]; }
        x.reply.pinned = r.pinned; x.reply.run_stated = r.run_stated;
        x.reply.run_member = r.run_member; x.reply.run_lo = r.run_lo; x.reply.run_len = r.run_len;
        memcpy(x.reply.path, r.path, sizeof x.reply.path);

        /* the frame; a miss of n only where every hit lies below n (a tested
           core position at an offset >= 0, by G2's own decision) */
        g2w_dec ref;
        g2w_decide(&x, x.rate, &ref);
        int below_n = 0, below_n1 = 0;    /* every hit < n; every hit < n - 1 */
        for (int k = 0; k < ref.ntest; k++) {
            if (ref.tcore[k] && ref.toff[k] >= 0) below_n = 1;
            if (ref.tcore[k] && ref.toff[k] >= 1) below_n1 = 1;
        }
        int fr = fam == FAM_MLINE ? G2W_FR_ASSIGN : (int)rnd(4);
        if (fr == G2W_FR_ASSIGN_LO && !below_n) fr = G2W_FR_ASSIGN;
        x.frame = fr;
        frames[fr]++;
        x.miss_n = fr == G2W_FR_ASSIGN_LO ? 1 : below_n ? (int)rnd(2) : 0;
        if (below_n1 && fr != G2W_FR_FUNC && rnd(2)) x.miss_n = 2;   /* a bounded end */
        int onm = (int)rnd(3);          /* 0 none, 1 braced, 2 goto (leaves) */
        if (fr == G2W_FR_ONMISS && onm == 0) onm = 1;
        if (fam == FAM_MLINE) onm = 2;
        x.empty = fr == G2W_FR_FUNC ? G2W_EMPTY_MISS
                : fam == FAM_MLINE ? G2W_EMPTY_AT_N : (int)rnd(4);
        if (fr == G2W_FR_ASSIGN_LO) {
            /* pf_walk refuses AT USE a NOP site stating an on_miss its
               applicability admits (pffind.c pf_walk_use; reported, wsc1
               finding F-4): the in-place frame states none under NOP */
            if (onm == 1) onm = 0;
            x.empty = onm == 2 ? G2W_EMPTY_MISS : G2W_EMPTY_NOP;
        }
        s.form = fr == G2W_FR_FUNC ? MF_FORM_FUNC : MF_FORM_STMT;
        s.handoff = fr == G2W_FR_FUNC ? MF_H_RETURN : fr == G2W_FR_ONMISS ? MF_H_ON_MISS
                                                                           : MF_H_ASSIGN;
        s.empty = x.empty == G2W_EMPTY_MISS ? MF_EMPTY_MISS : x.empty == G2W_EMPTY_NOP
                ? MF_EMPTY_NOP : x.empty == G2W_EMPTY_EXCLUDED ? MF_EMPTY_EXCLUDED : MF_EMPTY_AT_N;
        s.on_miss_leaves = fr != G2W_FR_FUNC && onm == 2;
        s.use = MF_USE_POSITION;
        /* D172 S3: a dense window is a REPORT site in an ASSIGN frame, the
           shape D-hors renders (E-find; the legacy rows serve a whole-core
           window of any other kind) */
        if (gf.assign) {
            s.site_kind = MF_SK_REPORT;
            frames[fr]--;
            fr = rnd(2) && below_n ? G2W_FR_ASSIGN_LO : G2W_FR_ASSIGN;
            frames[fr]++;
            x.frame = fr;
            x.miss_n = fr == G2W_FR_ASSIGN_LO ? 1 : below_n ? (int)rnd(2) : 0;
            onm = (int)rnd(3);
            x.empty = (int)rnd(4);
            if (fr == G2W_FR_ASSIGN_LO) {
                if (onm == 1) onm = 0;
                x.empty = onm == 2 ? G2W_EMPTY_MISS : G2W_EMPTY_NOP;
            }
            s.form = MF_FORM_STMT;
            s.handoff = MF_H_ASSIGN;
            s.empty = x.empty == G2W_EMPTY_MISS ? MF_EMPTY_MISS : x.empty == G2W_EMPTY_NOP
                    ? MF_EMPTY_NOP : x.empty == G2W_EMPTY_EXCLUDED ? MF_EMPTY_EXCLUDED : MF_EMPTY_AT_N;
            s.on_miss_leaves = onm == 2;
        }

        /* NOP over two alternatives whose empty ranges differ is REFUSED
           (wf_check): count it, then render the site under MISS */
        if (x.nalt == 2 && x.empty == G2W_EMPTY_NOP && hy_of(&gf.alt[0]) != hy_of(&gf.alt[1])) {
            mf_site t = s;
            mf_hooks th;
            memset(&th, 0, sizeof th);
            th.s = "s"; th.n = "n"; th.lo = "lo"; th.result = "r"; th.miss = "((size_t)-1)";
            buf b1 = { 0 }, b2 = { 0 };
            mf_sink s1 = mk_sink(&b1), s2 = mk_sink(&b2);
            mf_art *ar = g2_art_begin(&g_arena, "g2w", 0, NULL, NULL);
            mf_result rr;
            if (!mf_emit(ar, &t, &th, &s1, &s2, &rr) || !strstr(mf_art_error(ar), "NOP"))
                fail(id, "NOP refusal", "two alternatives disagreeing on the empty range rendered");
            else refused_ok++;
            x.empty = G2W_EMPTY_MISS;
            s.empty = MF_EMPTY_MISS;
        }
        /* D172 S3: a REPORT site E-find cannot render (a frame other than
           STMT/ASSIGN, or no stop by G2's OWN decision) is REFUSED, the floor
           serving no REPORT site; it is then rendered as a DFA_SCAN site */
        if (s.site_kind == MF_SK_REPORT &&
            !((fr == G2W_FR_ASSIGN || fr == G2W_FR_ASSIGN_LO) && ref.has_stop)) {
            mf_hooks th;
            memset(&th, 0, sizeof th);
            th.s = "s"; th.n = "n"; th.lo = "lo"; th.result = "r"; th.miss = "((size_t)-1)";
            th.on_miss = fr == G2W_FR_ONMISS ? "{ }" : NULL;
            hctx th_c = { id, { { 0 } }, 0 };
            th.fn_name = h_fn_name; th.table_name = h_table_name; th.u = &th_c;
            buf b1 = { 0 }, b2 = { 0 };
            mf_sink s1 = mk_sink(&b1), s2 = mk_sink(&b2);
            mf_art *ar = g2_art_begin(&g_arena, "g2w", 0, NULL,
                                      x.rate_kind ? &an : NULL);
            mf_result rr;
            if (!mf_emit(ar, &s, &th, &s1, &s2, &rr))
                fail(id, "REPORT refusal", "a REPORT site E-find cannot render was rendered");
            else report_refused++;
            free(b1.p);
            free(b2.p);
            s.site_kind = MF_SK_DFA_SCAN;
        }
        hctx hc = { id, { { 0 } }, 0 };
        char miss_lbl[48], onmiss[96], fname[48];
        snprintf(miss_lbl, sizeof miss_lbl, "g2w_m%d", id);
        if (onm == 2) snprintf(onmiss, sizeof onmiss, "goto %s;", miss_lbl);
        else snprintf(onmiss, sizeof onmiss, "{ *missed = 1; }");
        snprintf(fname, sizeof fname, "g2w_f%d", id);
        mf_hooks h;
        memset(&h, 0, sizeof h);
        h.s = "s";
        h.n = "n";
        h.lo = "lo";
        h.floor = x.wfloor == G2W_F_EXPR ? (x.floor_is_lo ? "lo" : "fl") : NULL;
        h.result = fr == G2W_FR_ASSIGN_LO ? "lo" : "r";
        h.miss = x.miss_n == 1 ? MF_MISS_N : x.miss_n == 2 ? "n - 1" : "((size_t)-1)";
        h.on_miss = fr == G2W_FR_FUNC || (onm == 0) ? NULL : onmiss;
        h.indent = "    ";
        h.fn_name = h_fn_name;
        h.table_name = h_table_name;
        h.u = &hc;

        /* plan_frame.md 3.0b: the FRAMED ask in the frame the site is
           rendered in (EMIT: mf_emit's walk), before the render; its decision
           group is the NONE ask's (§2.3, R27) */
        mf_wreply fw;
        if (mf_wdecide(art, &s, &h, MF_WCALL_EMIT, &fw, rows_for(&s, RW_FRAMED))) {
            fail(id, "the framed ask refused", mf_art_error(art));
            continue;
        }
        if (!wreply_same_n(&r, &fw, offsetof(mf_wreply, framed)))
            fail(id, "framed ask", "the decision group differs from the NONE ask's");
        buf body = { 0 }, file = { 0 };
        mf_sink sb = mk_sink(&body), sf = mk_sink(&file);
        mf_result res;
        memset(&res, 0, sizeof res);
        if (mf_emit(art, &s, &h, &sb, &sf, &res) || mf_art_end(art, NULL)) {
            fail(id, "render refused", mf_art_error(art));
            continue;
        }
        frame_classes(id, &x, &ref, &fw, &res, body.p ? body.p : "", file.p ? file.p : "");
        if (wt_rep && ref.has_stop && ref.stop < 0) {
            if (strcmp(res.form_id, "window-search")) wt_neg_frame++;
            else if (fw.search == MF_WSEARCH_WALK) wt_neg_walk++;
            else wt_neg_other++;
        }
        x.reply.framed = fw.framed;
        memcpy(x.reply.frame_row, fw.frame_row, sizeof x.reply.frame_row);
        memcpy(x.reply.method, fw.method, sizeof x.reply.method);
        x.reply.search = fw.search; x.reply.stream = fw.stream; x.reply.fused = fw.fused;
        for (int i = 0; i < fw.nplan; i++) x.reply.plan_test[i] = fw.plan_test[i];
        x.reply.stop_test = fw.stop_test;
        mf_class asked;
        mf_result def;
        rendered++;
        if (k3_inrun) {
            k3_rendered++;
            k3_filt += ref.inrun_filt;
            k3_agree += r.has_stop == ref.has_stop && (!r.has_stop || r.stop == ref.stop);
        }
        if (!strcmp(res.form_id, "window-search")) {
            const char *t = body.p ? body.p : "";
            const char *ft = file.p ? file.p : "";
            ef_n++;
            ef_libc += strstr(t, "memchr(") != NULL;
            ef_hors += strstr(ft, "_sh[256]") != NULL;
            /* the walk: since R-64 U2' its loop is the walk macro's body
               at file scope (`#define <UP>_MF<h>_WV(..) T`), the statement
               its use */
            {
                size_t wvl;
                const char *wvb = wv_body(ft, &wvl);
                ef_walk += span_has(wvb, wvl, "while (") || strstr(t, "while (");
            }
            ef_run += strstr(t, "memcmp(") || strstr(t, "_w2(") || strstr(t, "_w4(") ||
                      strstr(t, "_w8(") || strstr(t, " & 0x") || strstr(t, ") & ");
            ef_below += ref.has_stop && ref.stop < 0;
            ef_report += s.site_kind == MF_SK_REPORT;
            ef_pair += strstr(t, "_ha < ") != NULL;
            ef_fn += strstr(ft, "_ofsskip__body(") != NULL;
            /* B-fn renders the FIND slot's pick, PAIR: the function's BODY is
               fn-pair's two streams (window.c b_fn_holds) */
            if (strstr(ft, "_ofsskip__body(") && !strstr(ft, "ha < pos"))
                fail(id, "B-fn", "the offset-skip function renders one stream under PAIR");
        }
        /* D-hors's scope (window_site.md §2.5): its window, the stop's
           verify-YES core span of two positions or more, reaches the candidate
           (whi >= 0). G2's own reading of the facts, not the kit's: every site
           whose window lies wholly below is counted, and none may render a skip
           table */
        {
            int hi = 0, found = 0;
            const galt *ca = &gf.alt[ref.alt];
            for (int i = 0; ref.has_stop && i < ca->nspan && !found; i++) {
                const gspan *g = &ca->span[i];
                int lo0 = g->start + g->core_lo;
                if (g->verify != G2W_YES || g->core_len < 2) continue;
                if (ref.stop < lo0 || ref.stop >= lo0 + g->core_len) continue;
                found = 1;
                hi = lo0 + g->core_len - 1;
            }
            if (found && hi < 0) {
                ef_hwin++;
                if (file.p && strstr(file.p, "_sh[256]"))
                    fail(id, "D-hors scope", "a skip table over a window wholly below the candidate");
            }
        }
        x.pair = strstr(body.p ? body.p : "", "_ha < ") || strstr(file.p ? file.p : "", "ha < pos");
        /* a span form's loop (window.c wf_loop: `<J> == <end>; })`), counted
           per family, the repeated-class sites apart (K35) */
        if (strstr(body.p ? body.p : "", "_j == ") || strstr(file.p ? file.p : "", "_j == ")) {
            loops[rc_rep ? FAM_N : fam]++;
            mixed_looped += g_mixed;
        }
        if (wr_rep) { wr_rendered++; wr_past64 += g_wr_k > G2W_SHIPPED_HEAD; }
        /* the loops against G2's own reading; pinned exactly where the
           form's skipped entry is known (E-find: the stop C-stop dropped from
           the plan; the floor: none; D-hors's probe and B-fn's function are
           not read, their loops held by the reading alone) */
        {
            const char *t = body.p ? body.p : "", *ft = file.p ? file.p : "";
            int efind = !strcmp(res.form_id, "window-search"), floor_ = !strcmp(res.form_id, "wf-floor");
            int inplan = 0;
            for (int i = 0; i < ref.nplan; i++) inplan |= ref.plan[i] == ref.stop;
            int pin = (efind || floor_) && !strstr(ft, "_sh[256]") && !strstr(ft, "_ofsskip__body(");
            int skip = efind && ref.has_stop && !inplan ? ref.stop : INT32_MIN;
            loops_check(id, &x, &ref, t, ft, pin_head(), pin, skip);
        }
        /* the define-time query agrees with a define over the SAME phases
           (§4.5 rule 2: mf_ask answers mf_define's selection, MF_PH_DEFINE;
           mf_emit's also reads the use hooks, so it may choose otherwise) */
        memset(&def, 0, sizeof def);
        if (mf_defined(art, res.handle, &def)) fail(id, "mf_defined", mf_art_error(art));
        {
            mf_art *aq = g2_art_begin(&g_arena, pfx, 0, NULL,
                                      x.rate_kind ? &an : NULL);
            mf_art *ad = g2_art_begin(&g_arena, pfx, 0, NULL,
                                      x.rate_kind ? &an : NULL);
            if (x.run_left) { mf_lever(aq, "run-tie-left"); mf_lever(ad, "run-tie-left"); }
            buf b3 = { 0 };
            mf_sink s3 = mk_sink(&b3);
            uint32_t hd;
            mf_result dd;
            if (mf_define(ad, &s, &h, &s3, &hd) || mf_defined(ad, hd, &dd)) {
                fail(id, "mf_define", mf_art_error(ad));
            } else if (mf_ask(aq, &s, &h, &asked, rows_for(&s, RW_ASK)) || !class_same(&asked, &dd.cls)) {
                fail(id, "mf_ask", "the query's class differs from the define's");
            } else {
                asked_ok++;
            }
            free(b3.p);
        }

        /* the tables pcrec would emit for every offer the text reads. At a
           STMT site they are declared INSIDE the site's holding function, as
           pcrec declares its offered tables inside the matcher (`static const
           unsigned char rx_ofs_k0[256]`), so file-scope kit text that names
           one does not compile (r411 SLOT-1, R-1's witness: a walk function
           hoisted over an offered stop table is an undeclared identifier
           here; at U2' the walk is a macro, which expands in scope, so this
           compile witness reds only under a vector level, U3's G2 legs,
           walk_vector.md §0.5). A FUNC site's function is the kit's, at file scope, and
           reads them there, as before. */
        buf tdecl = { 0 };
        int tlocal = s.form == MF_FORM_STMT;
        for (int ai = 0; ai < x.nalt; ai++)
            for (int i = 0; i < x.alt[ai].nspan; i++)
                for (int j = 0; j < x.alt[ai].span[i].len; j++) {
                    uint32_t t = x.alt[ai].span[i].table[j];
                    if (!t) continue;
                    char nm[48];
                    snprintf(nm, sizeof nm, "g2w_t%d_%u[", id, t);
                    if (!strstr(body.p ? body.p : "", nm) && !strstr(file.p ? file.p : "", nm))
                        continue;
                    nm[strlen(nm) - 1] = 0;
                    buf *tb = tlocal ? &tdecl : &defs;
                    bprintf(tb, "%sstatic const unsigned char %s[256] = {", tlocal ? "    " : "", nm);
                    for (int b = 0; b < 256; b++)
                        bprintf(tb, "%s%d", b ? "," : "",
                                x.alt[ai].span[i].set[j][b >> 3] >> (b & 7) & 1);
                    bputs(tb, "};\n");
                }
        if (file.p) bputs(&defs, file.p);
        bprintf(&defs, "static size_t g2w_call%d(const unsigned char *s, size_t n, size_t lo, "
                       "size_t fl, int *wrote, int *missed)\n{\n%s    (void)fl; (void)s; (void)n;\n"
                       "    *missed = 0;\n", id, tdecl.p ? tdecl.p : "");
        free(tdecl.p);
        switch (fr) {
        case G2W_FR_FUNC:
            bprintf(&defs, "    *wrote = 1;\n    return %s;\n}\n", body.p ? body.p : "0");
            break;
        case G2W_FR_ASSIGN:
            bprintf(&defs, "    size_t r = G2W_UNWRITTEN;\n%s    *wrote = r != G2W_UNWRITTEN;\n"
                           "    return r;\n", body.p ? body.p : "");
            if (onm == 2)
                bprintf(&defs, "%s:\n    *missed = 1;\n    *wrote = r != G2W_UNWRITTEN;\n"
                               "    return r;\n", miss_lbl);
            bputs(&defs, "}\n");
            break;
        case G2W_FR_ASSIGN_LO:
            bprintf(&defs, "    *wrote = 1;\n%s    return lo;\n", body.p ? body.p : "");
            if (onm == 2) bprintf(&defs, "%s:\n    *missed = 1;\n    return lo;\n", miss_lbl);
            bputs(&defs, "}\n");
            break;
        default:
            bprintf(&defs, "    *wrote = 0;\n%s    return 0;\n", body.p ? body.p : "");
            if (onm == 2) bprintf(&defs, "%s:\n    *missed = 1;\n    return 0;\n", miss_lbl);
            bputs(&defs, "}\n");
            break;
        }
        bputs(&defs, "\n");
        (void)fname;

        /* the site table's row: the facts AS GENERATED (each span's sets and
           offers, each alternative's spans, as their own arrays), the frame,
           the rate and the reply */
        for (int ai = 0; ai < gf.nalt; ai++) {
            const galt *a = &gf.alt[ai];
            for (int i = 0; i < a->nspan; i++) {
                const gspan *g = &a->span[i];
                bprintf(&defs, "static const uint8_t g2w_s%d_%d_%d[][32] = {", id, ai, i);
                for (int j = 0; j < g->len; j++) { if (j) bputs(&defs, ","); emit_set(&defs, g->set[j]); }
                bprintf(&defs, "};\nstatic const uint32_t g2w_o%d_%d_%d[] = {", id, ai, i);
                for (int j = 0; j < g->len; j++) bprintf(&defs, "%s%u", j ? "," : "", g->table[j]);
                bputs(&defs, "};\n");
            }
            bprintf(&defs, "static const g2w_span g2w_p%d_%d[] = {\n", id, ai);
            for (int i = 0; i < a->nspan; i++) {
                const gspan *g = &a->span[i];
                bprintf(&defs, "    { %d, %d, %d, %d, %d, g2w_s%d_%d_%d, g2w_o%d_%d_%d },\n",
                        g->start, g->len, g->verify, g->core_len ? g->core_lo : 0, g->core_len,
                        id, ai, i, id, ai, i);
            }
            bputs(&defs, "};\n");
        }
        bprintf(&defs, "static const uint8_t g2w_pv%d[%u][32] = {", id, def.cls.proof_n ? def.cls.proof_n : 1u);
        for (uint32_t k = 0; k < def.cls.proof_n; k++) { if (k) bputs(&defs, ","); emit_set(&defs, def.cls.proof[k]); }
        if (!def.cls.proof_n) bputs(&defs, "{0}");
        bputs(&defs, "};\n");
        if (x.rate_kind) {
            bprintf(&defs, "static const uint32_t g2w_r%d[256] = {", id);
            for (int b = 0; b < 256; b++) bprintf(&defs, "%s%u", b ? "," : "", rate[b]);
            bputs(&defs, "};\n");
        }
        bprintf(&data, "    { \"%s#%d\", %d, {", k3_inrun ? "inrun" : wt_rep ? "wtable" : fam_name[fam], id,
                x.nalt);
        for (int ai = 0; ai < x.nalt; ai++)
            bprintf(&data, "%s{ %d, %d, g2w_p%d_%d }", ai ? "," : "", x.alt[ai].entry,
                    x.alt[ai].nspan, id, ai);
        bprintf(&data, "}, %d, %d, %d, %d, %d, %d, %d, ", x.wfloor, x.floor_is_lo, x.frame,
                x.empty, x.miss_n, fr == G2W_FR_FUNC ? 0 : onm, x.rate_kind);
        if (x.rate_kind) bprintf(&data, "g2w_r%d", id);
        else bputs(&data, "NULL");
        bprintf(&data, ", { %d, %d, %d, %d, ", r.alt, r.reseed, r.has_stop, r.stop);
        emit_set(&data, r.stop_set);
        bprintf(&data, ", %d, {", r.nplan);
        for (int i = 0; i < r.nplan; i++) bprintf(&data, "%s%d", i ? "," : "", r.plan[i]);
        if (!r.nplan) bputs(&data, "0");
        bputs(&data, "}, {");
        for (int i = 0; i < r.nplan; i++) bprintf(&data, "%s%d", i ? "," : "", r.plan_term[i]);
        if (!r.nplan) bputs(&data, "0");
        bprintf(&data, "}, %d, %d, %d, %d, %d, \"%s\", %d, \"%s\", \"%s\", %d, %d, %d, {",
                r.pinned, r.run_stated, r.run_member, r.run_lo, r.run_len, r.path,
                x.reply.framed, x.reply.frame_row, x.reply.method, x.reply.search,
                x.reply.stream, x.reply.fused);
        for (int i = 0; i < r.nplan; i++) bprintf(&data, "%s%d", i ? "," : "", x.reply.plan_test[i]);
        if (!r.nplan) bputs(&data, "0");
        bprintf(&data, "}, %d }, %u, g2w_pv%d, \"%s\", \"%s\", %d, %d, %d, %d, %d, %d },\n", x.reply.stop_test,
                def.cls.proof_n, id, res.form_id, res.row, x.pair, x.run_left, g_head, g_st_lo, g_st_mid, g_st_end);
        bprintf(&table, "    g2w_call%d,\n", id);
        free(body.p);
        free(file.p);
    }
    buf ldata = { 0 };
    long nlong = 0;
    long_rows(&defs, &ldata, &nlong);
    char path[4096];
    snprintf(path, sizeof path, "%s/g2w_sites.c", argv[3]);
    FILE *f = fopen(path, "w");
    if (!f) { perror(path); return 2; }
    fputs(defs.p, f);
    fprintf(f, "const g2w_site g2w_sites[] = {\n%s};\n", data.p ? data.p : "");
    fprintf(f, "const g2w_fn g2w_fns[] = {\n%s};\n", table.p ? table.p : "");
    fprintf(f, "const unsigned g2w_nsites = %ld;\n", rendered);
    fprintf(f, "const g2w_long_site g2w_longs[] = {\n%s    { NULL, 0, 0, 0, 0, 0, 0, { 0 }, { 0 }, NULL }\n};\n",
            ldata.p ? ldata.p : "");
    fprintf(f, "const unsigned g2w_nlong = %ld;\n", nlong);
    fclose(f);
    printf("g2_win_gen: %ld sites rendered of %d (S3 dense %d, caseless %d, two-byte %d, "
           "below-window %d, in-run %d, %ld of them under run-tie-left); in-run rendered %ld, "
           "filter-decisive %ld, stop agreeing with the reference %ld; families:", rendered,
           ntotal, n3, n4, n5, n6, n7, k3_lever, k3_rendered, k3_filt, k3_agree);
    for (int i = 0; i < FAM_N; i++) printf(" %s=%ld", fam_name[i], famn[i]);
    printf("; frames: func=%ld assign=%ld assign_lo=%ld onmiss=%ld; controls refused %ld; "
           "queries agreeing %ld; two runs refused %ld\n", frames[0], frames[1], frames[2],
           frames[3], refused_ok, asked_ok, two_run_refused);
    printf("g2_win_gen: e-find %ld: libc %ld walk %ld hors %ld run %ld below %ld report %ld "
           "pair %ld fn %ld hwin %ld; report refused %ld\n", ef_n, ef_libc, ef_walk, ef_hors, ef_run,
           ef_below, ef_report, ef_pair, ef_fn, ef_hwin, report_refused);
    printf("g2_win_gen: cells");
    for (int i = 0; i < 4; i++)
        for (int j = 0; j < 4; j++) printf(" %s/%s %ld", fr_names[i], st_names[j], fcell[i][j]);
    printf("\n");
    printf("g2_win_gen: classes fn %ld pair %ld hors %ld libc %ld walk %ld method %ld; table_name "
           "table %ld own %ld noffer %ld meet %ld term %ld below %ld stop_own %ld af_walk %ld af_other %ld stop_run %ld\n", fc_fn,
           fc_pair, fc_hors, fc_libc, fc_walk, fc_method, tn_table, tn_own, tn_noffer, tn_meet, tn_term, tn_below,
           tn_stop_own, af_walk, af_other, tn_stop_run);
    printf("g2_win_gen: walk-table");
    for (int k = 0; k < 14; k++)
        if (wt_fire[k] || wt_keep[k]) printf(" c%d %ld/%ld", k, wt_fire[k], wt_keep[k]);
    long wf = 0, wk = 0, wk5 = 0;
    for (int k = 0; k < 14; k++) { wf += wt_fire[k]; wk += k >= WT_FLOOR ? wt_keep[k] : 0; }
    for (int k = 3; k < WT_FLOOR; k++) wk5 += wt_keep[k];
    printf("; fired %ld kept_below %ld kept_above %ld offered %ld denied %ld neg_walk %ld neg_other %ld "
           "neg_frame %ld\n", wf, wk5, wk, wt_offered, wt_denied, wt_neg_walk, wt_neg_other, wt_neg_frame);
    printf("g2_win_gen: twins maxpos=%d long=%d,%d reach=%d (MF_WSPAN_POS %d, MF_WMAX_SPAN %d)\n",
           (int)G2W_MAXPOS, LONG_K[0], LONG_K[1], G2W_REACH, (int)MF_WSPAN_POS, (int)MF_WMAX_SPAN);
    printf("g2_win_gen: loops head=%s", g_span_lever[0] ? g_span_lever + 10 : "default");
    for (int i = 0; i < FAM_N; i++) printf(" %s=%ld", fam_name[i], loops[i]);
    printf(" repeated=%ld (of %d repeated-class sites) mixed=%ld (of %ld mixed sites)\n", loops[FAM_N], n8,
           mixed_looped, mixed_sites);
    printf("g2_win_gen: span loops legit=%ld pinned_sites=%ld pinned_loops=%ld; long rendered=%ld looped=%ld "
           "deny_witness=%ld pinned=%ld pinned_def=%ld pinned_force=%ld\n", legit_loops, pin_sites, pin_loops, long_rendered,
           long_looped, long_deny, long_pinned, long_pinned_def, long_pinned_force);
    printf("g2_win_gen: lever controls ok=%ld of %ld\n", lever_ok, lever_n);
    printf("g2_win_gen: wide-report rendered=%ld past64=%ld\n", wr_rendered, wr_past64);
    printf("g2_win_gen failures: %ld\n", fails);
    return fails ? 1 : 0;
}
