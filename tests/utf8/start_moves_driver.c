/* tests/utf8/start_moves_driver.c -- the driver of start_moves.py ([K242],
 * [K245]): one pattern, three artifacts (g_ the default guard, l_ the aligning
 * one, o_ no guard), asked over every short text from every position. The
 * artifacts are included, so every function here sees the shipped bytes.
 *
 * argv[1] the pattern, argv[2] its libpcre2 options (hex), argv[3] the token
 * list ("61 c3a9 a9 ...", hex), argv[4] the longest text in tokens, argv[5]
 * the filler token, argv[6] flags: `g` the pattern reads \G (R2 and R4's
 * first half do not hold there), `s` the search is the character-stepped form.
 *
 * THE RULES (match_api.md 9.2, 9.3, 9.5). B(p): p is the subject's end or its
 * byte is not 0x80..0xBF, computed here and never read off an artifact.
 *   R1 a reported start is at or after the caller's position and is B, except
 *      the caller's own position under -fno-startpos-guard
 *   R2 a search reports the first B position at or after the caller's that the
 *      match-here entry matches at, and that entry's end
 *   R3 the default guard refuses a non-B position above 0; align answers as
 *      the search from the next B position; no guard answers as the default at
 *      a B position
 *   R4 under no guard, from inside a character: a match at that position, or
 *      the default's answer from the next B position; on the character-stepped
 *      form, which reads the cut character as stray bytes (9.2 p7), the answer
 *      over the same text with that character's lead byte replaced by 0xFF
 *   R5 the iterator's spans keep R1 and never step back
 *   R6 on well-formed text from a B position: libpcre2's search, and for the
 *      iterator its global loop
 *      (not asked in a -DNO_ORACLE build, on a box with no libpcre2)
 * Prints one FAIL line per rule and pattern (the first witness) and one
 * COUNT line. */
#ifndef NO_ORACLE
#define PCRE2_CODE_UNIT_WIDTH 8
#include <pcre2.h>
#endif
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "g.c"
#include "l.c"
#include "o.c"

#define MAXN 160
#define MAXCAP 64

typedef struct { ptrdiff_t rc, s, e; } Ans;

static long n_calls, n_ill, n_wf, n_mid, n_hits, n_oracle;
static long failed[8];
static const char *pattern;
static int gstart, stepped;
#ifndef NO_ORACLE
static pcre2_code *re;
static pcre2_match_data *md;
#endif

static int is_start(const unsigned char *t, size_t n, size_t p)
{ return p >= n || t[p] < 0x80 || t[p] > 0xBF; }

/* RFC 3629, written out apart from the artifacts' decoder. */
static int well_formed(const unsigned char *t, size_t n)
{
    size_t i = 0;
    while (i < n) {
        unsigned b = t[i], lo = 0x80, hi = 0xBF;
        int k;
        if (b < 0x80) { i++; continue; }
        if (b >= 0xC2 && b <= 0xDF) k = 1;
        else if (b >= 0xE0 && b <= 0xEF) { k = 2; if (b == 0xE0) lo = 0xA0; if (b == 0xED) hi = 0x9F; }
        else if (b >= 0xF0 && b <= 0xF4) { k = 3; if (b == 0xF0) lo = 0x90; if (b == 0xF4) hi = 0x8F; }
        else return 0;
        if (i + 1 >= n || t[i + 1] < lo || t[i + 1] > hi) return 0;
        for (int j = 2; j <= k; j++)
            if (i + j >= n || t[i + j] < 0x80 || t[i + j] > 0xBF) return 0;
        i += (size_t)k + 1;
    }
    return 1;
}

static void fail(int rule, const char *arm, const unsigned char *t, size_t n,
                 size_t from, Ans got, Ans want)
{
    if (failed[rule]++) return;
    printf("FAIL\tR%d\t%s\t%s\tfrom=%zu\ttext=", rule, arm, pattern, from);
    for (size_t i = 0; i < n; i++) printf("%02x", t[i]);
    printf("\tgot=%td(%td,%td)\twant=%td(%td,%td)\n", got.rc, got.s, got.e,
           want.rc, want.s, want.e);
}

static int same(Ans a, Ans b)
{ return a.rc == b.rc && (a.rc != 1 || (a.s == b.s && a.e == b.e)); }

typedef int SearchFn(const unsigned char *, size_t, size_t, ptrdiff_t (*)[2]);
static Ans ask(SearchFn *fn, const unsigned char *t, size_t n, size_t from)
{
    ptrdiff_t c[MAXCAP][2];
    Ans a = { fn(t, n, from, c), -1, -1 };
    if (a.rc == 1) { a.s = c[0][0]; a.e = c[0][1]; n_hits++; }
    n_calls++;
    return a;
}

#ifndef NO_ORACLE
static Ans oracle(const unsigned char *t, size_t n, size_t from, uint32_t opt)
{
    int rc = pcre2_match(re, t, n, from, opt | PCRE2_NO_UTF_CHECK, md, NULL);
    Ans a = { rc > 0, -1, -1 };
    if (rc < 0 && rc != PCRE2_ERROR_NOMATCH) a.rc = rc;
    if (rc > 0) {
        PCRE2_SIZE *ov = pcre2_get_ovector_pointer(md);
        a.s = (ptrdiff_t)ov[0]; a.e = (ptrdiff_t)ov[1];
    }
    n_oracle++;
    return a;
}
#endif

static void one_text(const unsigned char *t, size_t n)
{
    static const Ans none = { 0, -1, -1 };
    Ans g[MAXN + 1];
    ptrdiff_t here[MAXN + 1];
    const int wf = well_formed(t, n);
    size_t p;
    if (wf) n_wf++; else n_ill++;

    for (p = 0; p <= n; p++) {
        rx_ctx cx;
        memset(&cx, 0, sizeof cx);
        cx.subject = t; cx.len = n; cx.pos = p;
        here[p] = is_start(t, n, p) ? g_match(&cx) : -1;
        g[p] = ask(g_search, t, n, p);
    }
    for (p = 0; p <= n; p++) {
        const int b = is_start(t, n, p);
        size_t q = p;
        Ans a = g[p], l = ask(l_search, t, n, p), o = ask(o_search, t, n, p);
        while (!is_start(t, n, q)) q++;
        if (!b && p > 0) {
            Ans w = { PCREC_ERR_STARTPOS, -1, -1 };
            n_mid++;
            if (!same(a, w)) fail(3, "guarded", t, n, p, a, w);
            if (!same(l, g[q])) fail(3, "align", t, n, p, l, g[q]);
            if (o.rc != 0 && o.rc != 1) fail(3, "none", t, n, p, o, none);
            {   /* the iterator told to begin here */
                rx_iter it = rx_iter_init(t, n);
                ptrdiff_t c[MAXCAP][2], prev = (ptrdiff_t)p;
                rx_iter_at(&it, p);
                while (o_next(&it, c) == 1) {
                    Ans i = { 1, c[0][0], c[0][1] };
                    n_calls++;
                    if (i.s < prev || (i.s != (ptrdiff_t)p && !is_start(t, n, (size_t)i.s))) {
                        fail(5, "none", t, n, p, i, none);
                        break;
                    }
                    prev = i.e;
                }
            }
            if (o.rc == 1 && (o.s < (ptrdiff_t)p ||
                              (o.s != (ptrdiff_t)p && !is_start(t, n, (size_t)o.s))))
                fail(1, "none", t, n, p, o, none);
            /* the character that holds `p`, if one does: its lead byte */
            size_t lead = p, len = 0;
            while (lead > 0 && !is_start(t, n, lead)) lead--;
            for (size_t k = 2; k <= 4 && lead + k <= n; k++)
                if (t[lead] >= 0xC0 && well_formed(t + lead, k)) { len = k; break; }
            if (stepped && lead + len > p) {
                unsigned char cut[MAXN];
                memcpy(cut, t, n);
                cut[lead] = 0xFF;
                Ans w4 = ask(o_search, cut, n, p);
                if (!same(o, w4)) fail(4, "none", t, n, p, o, w4);
            } else if (!gstart && !(o.rc == 1 && o.s == (ptrdiff_t)p) && !same(o, g[q]))
                fail(4, "none", t, n, p, o, g[q]);
            continue;
        }
        if (a.rc != 0 && a.rc != 1) { fail(3, "guarded", t, n, p, a, none); continue; }
        if (a.rc == 1 && (a.s < (ptrdiff_t)p || !is_start(t, n, (size_t)a.s)))
            fail(1, "guarded", t, n, p, a, none);
        if (!same(l, a)) fail(3, "align", t, n, p, l, a);
        if (!same(o, a)) fail(3, "none", t, n, p, o, a);
        if (!gstart) {
            Ans w = none;
            for (size_t k = q; k <= n; k++)
                if (here[k] >= 0) { w.rc = 1; w.s = (ptrdiff_t)k; w.e = w.s + here[k]; break; }
            if (!same(a, w)) fail(2, "guarded", t, n, p, a, w);
        }
#ifndef NO_ORACLE
        if (wf) {
            Ans w = oracle(t, n, p, 0);
            if (!same(a, w)) fail(6, "search", t, n, p, a, w);
        }
#endif
    }

    /* the iterator from 0, beside libpcre2's documented global loop */
    {
        rx_iter it = rx_iter_init(t, n);
        ptrdiff_t c[MAXCAP][2];
        ptrdiff_t prev = 0;
        int rc;
#ifndef NO_ORACLE
        size_t at = 0;
        int empty = 0;
#endif
        while ((rc = g_next(&it, c)) == 1) {
            Ans a = { 1, c[0][0], c[0][1] };
            n_calls++;
            if (a.s < prev || !is_start(t, n, (size_t)a.s)) {
                fail(5, "next", t, n, (size_t)prev, a, none);
                break;
            }
            prev = a.e;
#ifndef NO_ORACLE
            if (!wf) continue;
            Ans w = none;
            for (;;) {
                w = oracle(t, n, at, empty ? PCRE2_NOTEMPTY_ATSTART | PCRE2_ANCHORED : 0);
                if (w.rc == 1 || !empty) break;
                if (at >= n) break;
                empty = 0;
                do at++; while (!is_start(t, n, at));
            }
            if (!same(a, w)) { fail(6, "next", t, n, at, a, w); break; }
            at = (size_t)w.e;
            empty = w.s == w.e;
#endif
        }
#ifndef NO_ORACLE
        if (rc == 0 && wf) {
            /* and libpcre2 has no further match either */
            Ans w = oracle(t, n, at, empty ? PCRE2_NOTEMPTY_ATSTART | PCRE2_ANCHORED : 0);
            if (w.rc == 0 && empty && at < n) {
                do at++; while (!is_start(t, n, at));
                w = oracle(t, n, at, 0);
            }
            if (w.rc == 1) fail(6, "next-end", t, n, at, none, w);
        }
#endif
        if (rc < 0) fail(5, "next", t, n, 0, (Ans){ rc, -1, -1 }, none);
    }
}

/* a token longer than its `cap` bytes is refused: written on, it would run into
 * the next one and the texts asked would not be the ones named */
static size_t unhex(const char *h, size_t hn, unsigned char *out, size_t cap)
{
    if (hn / 2 > cap) {
        fprintf(stderr, "start_moves_driver: token %s is longer than %zu bytes\n", h, cap);
        exit(2);
    }
    for (size_t i = 0; i + 1 < hn; i += 2) {
        char b[3] = { h[i], h[i + 1], 0 };
        out[i / 2] = (unsigned char)strtoul(b, NULL, 16);
    }
    return hn / 2;
}

int main(int argc, char **argv)
{
    unsigned char tok[16][8], fill[8];
    size_t tl[16], fl;
    int nt = 0;
    if (argc != 7) return 2;
    pattern = argv[1];
    for (char *s = strtok(argv[3], " "); s && nt < 16; s = strtok(NULL, " "), nt++)
        tl[nt] = unhex(s, strlen(s), tok[nt], sizeof tok[nt]);
    const int longest = atoi(argv[4]);
    fl = unhex(argv[5], strlen(argv[5]), fill, sizeof fill);
    gstart = strchr(argv[6], 'g') != NULL;
    stepped = strchr(argv[6], 's') != NULL;
    if (G_NCAPS > MAXCAP) return 2;
#ifndef NO_ORACLE
    int err;
    PCRE2_SIZE eo;
    re = pcre2_compile((PCRE2_SPTR)pattern, PCRE2_ZERO_TERMINATED,
                       (uint32_t)strtoul(argv[2], NULL, 16), &err, &eo, NULL);
    if (!re) { printf("ORACLE\t%s\t%d\n", pattern, err); return 2; }
    md = pcre2_match_data_create_from_pattern(re, NULL);
#endif

    /* every text of up to `longest` tokens; those of up to two again with 20
     * fillers before, after and on both sides, for the vector and word paths */
    for (int len = 0; len <= longest; len++) {
        long total = 1;
        for (int i = 0; i < len; i++) total *= nt;
        for (long v = 0; v < total; v++) {
            unsigned char core[64], t[MAXN];
            size_t cn = 0;
            long x = v;
            for (int i = 0; i < len; i++, x /= nt) {
                memcpy(core + cn, tok[x % nt], tl[x % nt]);
                cn += tl[x % nt];
            }
            one_text(core, cn);
            if (len > 2) continue;
            for (int side = 1; side <= 3; side++) {
                size_t m = 0;
                if (side & 1) for (int i = 0; i < 20; i++, m += fl) memcpy(t + m, fill, fl);
                memcpy(t + m, core, cn); m += cn;
                if (side & 2) for (int i = 0; i < 20; i++, m += fl) memcpy(t + m, fill, fl);
                one_text(t, m);
            }
        }
    }
    printf("COUNT\t%s\tcalls=%ld\till=%ld\twf=%ld\tmid=%ld\thits=%ld\toracle=%ld\tbad=",
           pattern, n_calls, n_ill, n_wf, n_mid, n_hits, n_oracle);
    for (int r = 1; r <= 6; r++) printf("%ld%s", failed[r], r < 6 ? "," : "\n");
#ifndef NO_ORACLE
    pcre2_match_data_free(md);
    pcre2_code_free(re);
#endif
    return 0;
}
