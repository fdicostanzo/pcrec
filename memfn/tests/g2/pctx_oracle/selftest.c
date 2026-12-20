/* selftest.c -- hand cases + brute-force cross-check of g2_pctx_oracle. */
#include "g2_pctx_oracle.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int fails;
#define EXPECT(name, got, want) do { size_t g_ = (got), w_ = (want); \
    if (g_ != w_) { printf("FAIL %s: got %zu want %zu\n", name, g_, w_); fails++; } } while (0)

static void setclr(uint8_t *s) { memset(s, 0, 32); }
static void setadd(uint8_t *s, uint8_t b) { s[b >> 3] |= (uint8_t)(1u << (b & 7)); }
static void setfull(uint8_t *s) { memset(s, 0xff, 32); }
static void setstr(uint8_t *s, const char *chars) { setclr(s); for (; *chars; chars++) setadd(s, (uint8_t)*chars); }

static void hand(void)
{
    uint8_t cx[3][32];
    g2_pctx_in in;
    /* worked example (?<=abc)z on "xz..abcz": n=8, z at 1 and 7. */
    const uint8_t *s = (const uint8_t *)"xz..abcz";
    setstr(cx[0], "a"); setstr(cx[1], "b"); setstr(cx[2], "c");
    memset(&in, 0, sizeof in);
    in.w = 3; in.ctx = cx; in.lm_byte = 'z';
    /* c=1: 1 < w=3, rejected (c >= w first). c=7: s[6]=c,s[5]=b,s[4]=a hold -> 7. */
    EXPECT("worked-ctx", g2_pctx_oracle(s, 8, &in), 7);
    EXPECT("worked-count", g2_pctx_oracle_count(s, 8, &in), 1);
    /* without context: first z at 1. */
    in.w = 0; in.ctx = NULL;
    EXPECT("worked-noctx", g2_pctx_oracle(s, 8, &in), 1);
    EXPECT("worked-noctx-count", g2_pctx_oracle_count(s, 8, &in), 0);

    /* c < w at the subject start: "zabcz", ctx a b c: z@0 has c<3 (rejected), z@4: s[3]=c s[2]=b s[1]=a -> 4. */
    in.w = 3; in.ctx = cx;
    EXPECT("c-lt-w", g2_pctx_oracle((const uint8_t *)"zabcz", 5, &in), 4);
    /* "zab" w=2 with ctx {a}{b}: z@0 rejected by c<2, no other z -> NOMATCH = n = 3. */
    uint8_t c2[2][32]; setstr(c2[0], "a"); setstr(c2[1], "b");
    in.w = 2; in.ctx = c2;
    EXPECT("c-lt-w-nomatch", g2_pctx_oracle((const uint8_t *)"zab", 3, &in), 3);

    /* full-256 context position states only c >= w: w=2, ctx {full}{full}, "zzz": z@0,z@1 rejected, z@2 ok -> 2. */
    uint8_t cf[2][32]; setfull(cf[0]); setfull(cf[1]);
    in.w = 2; in.ctx = cf;
    EXPECT("full256", g2_pctx_oracle((const uint8_t *)"zzz", 3, &in), 2);
    EXPECT("full256-count", g2_pctx_oracle_count((const uint8_t *)"zzz", 3, &in), 2);

    /* rest-member NOMATCH: landmark z with ctx holds ("abz"), but rest byte 'q' absent from [lo,n). */
    uint8_t ab[2][32]; setstr(ab[0], "a"); setstr(ab[1], "b");
    uint8_t rq = 'q';
    in.w = 2; in.ctx = ab; in.nrest = 1; in.rest = &rq;
    EXPECT("rest-absent", g2_pctx_oracle((const uint8_t *)"abz", 3, &in), 3);
    /* q present -> "abzq": 2. */
    EXPECT("rest-present", g2_pctx_oracle((const uint8_t *)"abzq", 4, &in), 2);
    /* q present only below lo: lo=3, "qabz": [3,4) has no q -> NOMATCH (4); cfloor=3 so z@3 not even... */
    in.lo = 3; in.cfloor = 3;
    EXPECT("rest-below-lo", g2_pctx_oracle((const uint8_t *)"qabz", 4, &in), 4);
    in.nrest = 0; in.rest = NULL;
    /* same site no rest: z@3 >= cfloor 3, ctx b@2 a@1 hold -> 3. Context reads below lo are legal. */
    EXPECT("ctx-below-lo", g2_pctx_oracle((const uint8_t *)"qabz", 4, &in), 3);

    /* cfloor > lo: "abzabz", w=2, lo=0, cfloor=3: z@2 skipped by floor; z@5 ok -> 5. */
    in.lo = 0; in.cfloor = 3;
    EXPECT("cfloor-gt-lo", g2_pctx_oracle((const uint8_t *)"abzabz", 6, &in), 5);
    in.cfloor = 0;
    EXPECT("cfloor-0", g2_pctx_oracle((const uint8_t *)"abzabz", 6, &in), 2);

    /* n = 0: NOMATCH = 0, count 0. */
    EXPECT("n0", g2_pctx_oracle((const uint8_t *)"", 0, &in), 0);
    EXPECT("n0-count", g2_pctx_oracle_count((const uint8_t *)"", 0, &in), 0);

    /* run landmark L=3 sets {x}{y}{z}, ctx w=1 {a}. Subject "xyzxyza..." forms:
     * "xyz" at 0 (c<1 rejected), "axyz" xyz at 4? use "xyzaxyz": xyz@0 rejected c<w; xyz@4, s[3]=a -> 4. */
    uint8_t rs[3][32]; setstr(rs[0], "x"); setstr(rs[1], "y"); setstr(rs[2], "z");
    uint8_t c1[1][32]; setstr(c1[0], "a");
    memset(&in, 0, sizeof in);
    in.w = 1; in.ctx = c1; in.run = 1; in.run_len = 3; in.run_set = rs; in.ver_lo = 0; in.ver_len = 3;
    EXPECT("run-full", g2_pctx_oracle((const uint8_t *)"xyzaxyz", 7, &in), 4);
    EXPECT("run-full-count", g2_pctx_oracle_count((const uint8_t *)"xyzaxyz", 7, &in), 1);
    /* PARTIAL verified extent [1,3) (positions y,z): candidate c has s[c+1]=y,s[c+2]=z, own position 0 NOT tested.
     * "qyzaqyz": c=0 (y@1,z@2) but c<w=1 -> rejected; c=4 (y@5,z@6), s[3]=a -> 4. Without ctx c=0. */
    in.ver_lo = 1; in.ver_len = 2;
    EXPECT("run-partial", g2_pctx_oracle((const uint8_t *)"qyzaqyz", 7, &in), 4);
    /* partial extent, hit in the middle: "bqyzaqyz": c=1 (y,z at 2,3), s[0]=b not a -> rejected; c=5 s[4]=a -> 5?
     * "bqyzaqyz": idx b0 q1 y2 z3 a4 q5 y6 z7; c=5: s[6]=y,s[7]=z, s[4]=a -> 5. */
    EXPECT("run-partial-2", g2_pctx_oracle((const uint8_t *)"bqyzaqyz", 8, &in), 5);
    /* extent that would overrun n: ver [1,3), c=n-2 has c+2=n -> fails; "ayz": c=1 would need s[2],s[3] -> fail; c=0: s[1]=y s[2]=z but c<1. NOMATCH 3. */
    EXPECT("run-overrun", g2_pctx_oracle((const uint8_t *)"ayz", 3, &in), 3);
}

/* ---- second formulation: constraint list over signed offsets, boolean tables ---- */
typedef struct { int off; unsigned char ok[256]; } cons;

static void expand(unsigned char *t, const uint8_t *set) { for (int b = 0; b < 256; b++) t[b] = (set[b >> 3] >> (b & 7)) & 1; }

static size_t alt(const uint8_t *s, size_t n, const g2_pctx_in *in, int countmode)
{
    cons cs[32]; int nc = 0;
    for (unsigned i = 0; i < in->w; i++) { cs[nc].off = -(int)(in->w - i); expand(cs[nc].ok, in->ctx[i]); nc++; }
    int ownstart = nc;
    if (!in->run) { cs[nc].off = 0; memset(cs[nc].ok, 0, 256); cs[nc].ok[in->lm_byte] = 1; nc++; }
    else for (unsigned j = in->ver_lo; j < in->ver_lo + in->ver_len; j++) { cs[nc].off = (int)j; expand(cs[nc].ok, in->run_set[j]); nc++; }
    /* gate on rest members: tally presence through a histogram of [lo,n) */
    int hist[256] = {0};
    for (size_t p = in->lo; p < n; p++) hist[s[p]]++;
    int gate = 1;
    for (unsigned k = 0; k < in->nrest; k++) if (!hist[in->rest[k]]) gate = 0;
    size_t first = n, cnt = 0;
    for (size_t c = n; c-- > in->cfloor; ) {   /* descending; remember the least */
        int ctxok = 1, ownok = 1;
        for (int i = 0; i < nc; i++) {
            long p = (long)c + cs[i].off;
            int h = (p >= 0 && (size_t)p < n) && cs[i].ok[s[p]];
            if (i < ownstart) ctxok &= h; else ownok &= h;
        }
        if (ownok && ctxok) first = c;
        if (ownok && !ctxok) cnt++;
    }
    if (countmode) return cnt;
    return gate ? first : n;
}

static uint64_t rng = 88172645463325252ull;
static unsigned rnd(unsigned m) { rng ^= rng << 13; rng ^= rng >> 7; rng ^= rng << 17; return (unsigned)(rng % m); }

static void randset(uint8_t *set, unsigned alpha)
{
    setclr(set);
    unsigned k = rnd(5);                   /* 0 = full, else subset (never empty) */
    if (k == 0) { for (unsigned a = 0; a < alpha; a++) setadd(set, (uint8_t)('a' + a)); setadd(set, 'z'); return; }
    do { for (unsigned a = 0; a < alpha; a++) if (rnd(2)) setadd(set, (uint8_t)('a' + a)); } while (!memcmp(set, (uint8_t[32]){0}, 32));
}

static void brute(void)
{
    size_t cases = 0, hits = 0, ctxdiff = 0, nomatch = 0, partial = 0, minwit = (size_t)-1, minwit_nz = (size_t)-1, rejects = 0;
    uint8_t cx[3][32], rs[4][32], rest[2];
    for (long it = 0; it < 400000; it++) {
        unsigned alpha = 2 + rnd(2);
        g2_pctx_in in; memset(&in, 0, sizeof in);
        in.w = rnd(4);
        for (unsigned i = 0; i < in.w; i++) randset(cx[i], alpha);
        in.ctx = cx;
        in.run = rnd(2);
        if (in.run) {
            in.run_len = 2 + rnd(3);
            for (unsigned j = 0; j < in.run_len; j++) randset(rs[j], alpha);
            in.run_set = rs;
            in.ver_lo = rnd(in.run_len); in.ver_len = rnd(in.run_len - in.ver_lo + 1);
            if (in.ver_len < in.run_len) partial++;
        } else in.lm_byte = (uint8_t)('a' + rnd(alpha));
        in.nrest = rnd(3);
        for (unsigned k = 0; k < in.nrest; k++) rest[k] = (uint8_t)('a' + rnd(alpha));
        in.rest = rest;
        size_t n = rnd(13);
        uint8_t s[16];
        for (size_t i = 0; i < n; i++) s[i] = (uint8_t)('a' + rnd(alpha));
        in.lo = n ? rnd((unsigned)n + 1) : 0;
        in.cfloor = in.lo + (rnd(3) == 0 ? rnd(3) : 0);
        if (rnd(4) == 0) in.cfloor = rnd(14);       /* includes cfloor > n */
        size_t a = g2_pctx_oracle(s, n, &in), b = alt(s, n, &in, 0);
        size_t ca = g2_pctx_oracle_count(s, n, &in), cb = alt(s, n, &in, 1);
        cases++;
        if (a != b || ca != cb) {
            if (fails < 10) printf("MISMATCH it=%ld n=%zu w=%u run=%d got %zu/%zu alt %zu/%zu\n", it, n, in.w, in.run, a, ca, b, cb);
            fails++; continue;
        }
        if (a < n) hits++; else nomatch++;
        if (ca) { rejects++; if (n < minwit) minwit = n; }
        if (in.w) {
            g2_pctx_in nc = in; nc.w = 0;
            size_t u = g2_pctx_oracle(s, n, &nc);
            if (u != a) { ctxdiff++; if (n < minwit_nz) minwit_nz = n; }
        } else {
            /* w=0 equals today's answer: the same input, ctx pointer irrelevant */
            g2_pctx_in nc = in; nc.ctx = NULL;
            EXPECT("w0-is-today", g2_pctx_oracle(s, n, &nc), a);
        }
    }
    printf("brute: %zu cases, %zu match / %zu nomatch, %zu partial-extent runs, %zu with context-rejected hits (min n %zu), "
           "%zu where context changes the answer (min witness length %zu)\n",
           cases, hits, nomatch, partial, rejects, minwit, ctxdiff, minwit_nz);
    if (!ctxdiff) { printf("FAIL: context never changed an answer\n"); fails++; }
}

int main(void)
{
    hand();
    printf("hand cases done, fails so far %d\n", fails);
    brute();
    printf(fails ? "SELFTEST FAIL (%d)\n" : "SELFTEST OK (%d)\n", fails);
    return fails != 0;
}
