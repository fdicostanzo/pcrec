/* lane capu4d3: genrun.py's driver, capdesign4_evidence/ans4.c without its long texts: split artifacts against libpcre2 on every
 * text up to 3 characters of the row's alphabet and 60 random ones, and the walks through the pattern, every start: search, search_in with 1-entry buffers, match-here,
 * find-all. A search below -1 is GIVEUP; a match-here that gives up is counted. */
#define PCRE2_CODE_UNIT_WIDTH 8
#include <pcre2.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "tab.h"
typedef int (*SI)(const unsigned char *, size_t, size_t, ptrdiff_t (*)[2], const void *);
static const struct { int id; const char *pat; size_t plen; unsigned opt; int utf, nc;
  int (*search)(const unsigned char *, size_t, size_t, ptrdiff_t (*)[2]); SI search_in;
  ptrdiff_t (*mcaps)(const rx_ctx *, ptrdiff_t (*)[2]); int (*next)(rx_iter *, ptrdiff_t (*)[2]); const char *const *al, *const *walk; } P[] = { ROWS };
#define NP (int)(sizeof P / sizeof *P)
#define BIG 64
#ifndef SHOW
#define SHOW 2
#endif
static long quiet, texts, cells, matches, bad, giveup, heregive, skipped;
static int cur;
static pcre2_match_data *md;
static pcre2_match_context *mc;
static PCRE2_SIZE *ov;
static pcre2_code *re;
static unsigned char *fb, *tb;
static ptrdiff_t c[64][2];
static int pm(const unsigned char *s, size_t n, size_t p, unsigned o) { return pcre2_match(re, s, n, p, PCRE2_NO_UTF_CHECK | o, md, mc); }

static void chk(int i, const char *w, const unsigned char *s, size_t n, size_t p, int rc, int prc)
{
    int ok = (rc > 0) == (prc > 0) && rc >= -1;
    cells++;
    matches += prc > 0;
    if (ok && prc > 0)
        for (int g = 0; g < P[i].nc; g++) {
            ptrdiff_t a = g < prc ? (ptrdiff_t)ov[2 * g] : -1, b = g < prc ? (ptrdiff_t)ov[2 * g + 1] : -1;
            if (c[g][0] != a || c[g][1] != b) ok = 0;
        }
    if (ok) return;
    if (rc < -1) giveup++; else bad++;
    if (cur++ >= SHOW) return;
    printf("%s\t%d\t%s\t%s\tn=%zu pos=%zu rc=%d pcre2=%d", rc < -1 ? "GIVEUP" : "BAD", P[i].id, P[i].pat, w, n, p, rc, prc);
    if (rc > 0) printf(" got %td,%td", c[0][0], c[0][1]);
    if (prc > 0) printf(" want %zu,%zu", ov[0], ov[1]);
    printf(" text=");
    for (size_t k = 0; k < n && k < 24; k++) printf(s[k] > 32 && s[k] < 127 ? "%c" : "\\x%02x", s[k]);
    puts("");
}

static int inbuf(int i, const unsigned char *s, size_t n, size_t p, size_t k)
{
    struct { void *frames; size_t nframes; void *trail; size_t ntrail; } b;   /* every <prefix>_buffers */
    memset(&b, 0, sizeof b);
    b.nframes = b.ntrail = k;
    b.frames = fb;
    b.trail = tb;
    memset(c, 0x55, sizeof c);
    return P[i].search_in(s, n, p, c, &b);
}

static void findall(int i, const unsigned char *s, size_t n, int steps)
{
    rx_iter it = rx_iter_init(s, n);
    size_t off = 0;
    unsigned o = 0;
    for (int k = 0; k < steps; k++) {
        int prc;
        for (;;) {
            prc = off > n ? -1 : pm(s, n, off, o);
            if (prc == -1 && o) {
                o = 0;
                off++;
                if (P[i].utf) while (off < n && (s[off] & 0xC0) == 0x80) off++;
                if (off <= n) continue;
            }
            break;
        }
        if (prc < -1) { skipped++; return; }
        memset(c, 0x55, sizeof c);
        long b0 = bad + giveup;
        int rc = P[i].next(&it, c);
        chk(i, "next", s, n, off, rc == 0 && it.rc < -1 ? it.rc : rc, prc);   /* the iterator says a give-up in its rc field */
        if (prc <= 0 || bad + giveup != b0) return;
        off = ov[1];
        o = ov[0] == ov[1] ? PCRE2_NOTEMPTY_ATSTART | PCRE2_ANCHORED : 0;
    }
}

static void here(int i, const char *w, const unsigned char *s, size_t n, size_t p, int isl)
{
    int prc = pm(s, n, p, PCRE2_ANCHORED);
    if (prc < -1) { skipped++; return; }
    rx_ctx x;
    memset(&x, 0, sizeof x);
    x.subject = s;
    x.len = n;
    x.pos = p;
    memset(c, 0x55, sizeof c);
    ptrdiff_t l = P[i].mcaps(&x, c);
    if (isl && l < -1) heregive++;
    else chk(i, w, s, n, p, l >= 0 ? 1 : (int)l, prc);
}

static void shrt(int i, const unsigned char *s, size_t n)
{
    texts++;
    for (size_t p = 0; p <= n; p++) {
        if (P[i].utf && p < n && (s[p] & 0xC0) == 0x80) continue;
        int prc = pm(s, n, p, 0);
        if (prc < -1) { skipped++; return; }
        memset(c, 0x55, sizeof c);
        chk(i, "search", s, n, p, P[i].search(s, n, p, c), prc);
        chk(i, "search_in", s, n, p, inbuf(i, s, n, p, 1), prc);
        here(i, "match_caps", s, n, p, 1);
    }
    findall(i, s, n, 200);
}

int main(int ac, char **av)
{
    int depth = ac > 1 ? atoi(av[1]) : 3;
    static unsigned char b[1024];
    srand(7);
    md = pcre2_match_data_create(64, 0);
    mc = pcre2_match_context_create(0);
    ov = pcre2_get_ovector_pointer(md);
    pcre2_jit_stack_assign(mc, 0, pcre2_jit_stack_create(1 << 20, 256 << 20, 0));
    pcre2_set_match_limit(mc, 3000000);
    fb = malloc((size_t)BIG * 64);
    tb = malloc((size_t)BIG * 64);
    for (int i = 0; i < NP; i++) {
        int e, na = 0;
        PCRE2_SIZE eo;
        const char *const *A = P[i].al;
        long m0 = matches;
        cur = 0;
        re = pcre2_compile((PCRE2_SPTR)P[i].pat, P[i].plen, P[i].opt, &e, &eo, 0);
        if (!re) { printf("NOCOMP\t%d\t%s\t%d\n", P[i].id, P[i].pat, e); continue; }
        pcre2_jit_compile(re, PCRE2_JIT_COMPLETE);
        while (A[na]) na++;
        for (int D = 0; D <= depth; D++) {
            long tot = 1;
            for (int k = 0; k < D; k++) tot *= na;
            for (long t = 0; t < tot; t++) {
                size_t n = 0;
                long v = t;
                for (int k = 0; k < D; k++) { const char *u = A[v % na]; v /= na; size_t z = strlen(u); memcpy(b + n, u, z); n += z; }
                shrt(i, b, n);
            }
        }
        for (int w = 0; P[i].walk[w]; w++) {
            const char *u = P[i].walk[w];
            const size_t z = strlen(u);
            memcpy(b, u, z);
            memcpy(b + z, u, z);
            shrt(i, b, z);
            shrt(i, b, 2 * z);
            for (int k = 0; k < na; k++) {
                const size_t y = strlen(A[k]);
                memcpy(b, A[k], y);
                memcpy(b + y, u, z);
                memcpy(b + y + z, A[k], y);
                shrt(i, b, 2 * y + z);
                shrt(i, b + y, z + y);
            }
        }
        for (int t = 0; t < 60; t++) {
            size_t n = 0;
            int D = depth + 1 + rand() % 10;
            for (int k = 0; k < D; k++) { const char *u = A[rand() % na]; size_t z = strlen(u); memcpy(b + n, u, z); n += z; }
            shrt(i, b, n);
        }
        quiet += matches == m0;
        pcre2_code_free(re);
    }
    printf("SUM\tpatterns %d\ttexts %ld\tcalls %ld\tmatches %ld\twrong %ld\tsearch-give-ups %ld\there-give-ups %ld\tskipped %ld\tnever-matched %ld\n",
        (int)NP, texts, cells, matches, bad, giveup, heregive, skipped, quiet);
}
