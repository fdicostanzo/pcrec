/* capnight: the arms of ONE pattern (arms.h: the list X(prefix) ..), timed through one loop and one call site a caller.
 *   x check FLAGS PATTERNHEX EVERY  NAME KIND FILE ...    every group of every arm against libpcre2, and every caller's sum
 *   x time  FLAGS PATTERNHEX SEED ROUNDS NS  NAME KIND FILE ...   lines: NAME matches arm ns cycles (one unit; the median of ROUNDS)
 * FLAGS: i caseless, 8 utf8, u ucp, - none. A unit of work, by KIND:
 *   s  one search from 0            m  one match-here (_match_caps) at 0
 *   b  find-all by _next_n, 16 at a time, the ends
 *   n  find-all by _next, the caller reads the end           e  find-all by _search, the caller reads the end
 *   r  the same, the caller reads every group (r66why's caller)
 *   c  find-all by _search, start and end copied into a record (the copying loop)
 *   l  the same, but a match is copied after the next search has ended (one behind)
 * EVERY 1: also a search from every start of every text. */
#define _GNU_SOURCE
#define PCRE2_CODE_UNIT_WIDTH 8
#include <pcre2.h>
#include <linux/perf_event.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/ioctl.h>
#include <sys/syscall.h>
#include <time.h>
#include <unistd.h>
#include "ta.h"
typedef ptrdiff_t sp[2];
typedef int S(const unsigned char *, size_t, size_t, sp *);
typedef int N(rx_iter *, sp *);
typedef size_t B(rx_iter *, sp *, size_t);
typedef ptrdiff_t M(const rx_ctx *, sp *);
#define X(a) extern S a##_search; extern N a##_next; extern B a##_next_n; extern M a##_match_caps;
#include "arms.h"
#undef X
#define X(a) { #a, a##_search, a##_next, a##_match_caps, a##_next_n },
static const struct { const char *n; S *s; N *x; M *m; B *b; } A[] = {
#include "arms.h"
};
#undef X
enum { NA = sizeof A / sizeof *A, NC = TA_NCAPS, RING = 4096 };
static struct { ptrdiff_t s, e; } out[RING];
#define UNIT __attribute__((noinline, aligned(64))) static long
#ifdef UTF8
static size_t on(const unsigned char *s, size_t n, size_t p) { while (p < n && (s[p] & 0xC0) == 0x80) p++; return p; }
#else
#define on(s, n, p) (p)
#endif
#define STEP(c) ((c)[0][1] > (c)[0][0] ? (size_t)(c)[0][1] : on(s, n, (size_t)(c)[0][0] + 1))
UNIT u_s(int a, const unsigned char *s, size_t n, long k) { S *f = A[a].s; long h = 0; sp o[NC]; while (k--) if (f(s, n, 0, o) > 0) h += o[0][1] + 1; return h; }
UNIT u_m(int a, const unsigned char *s, size_t n, long k) { M *f = A[a].m; long h = 0; sp o[NC]; rx_ctx x = { 0 }; x.subject = s; x.len = n; while (k--) if (f(&x, o) >= 0) h += o[0][1] + 1; return h; }
UNIT u_n(int a, const unsigned char *s, size_t n, long k) { N *f = A[a].x; long h = 0; sp o[NC]; while (k--) { rx_iter it = rx_iter_init(s, n); while (f(&it, o) > 0) h += o[0][1] + 1; } return h; }
UNIT u_b(int a, const unsigned char *s, size_t n, long k) { B *f = A[a].b; long h = 0; sp o[16 * NC]; size_t g; while (k--) { rx_iter it = rx_iter_init(s, n); while ((g = f(&it, o, 16))) for (size_t i = 0; i < g; i++) h += o[i * NC][1] + 1; } return h; }
UNIT u_e(int a, const unsigned char *s, size_t n, long k) { S *f = A[a].s; long h = 0; sp o[NC]; while (k--) for (size_t p = 0; p <= n && f(s, n, p, o) > 0; p = STEP(o)) h += o[0][1] + 1; return h; }
UNIT u_r(int a, const unsigned char *s, size_t n, long k) { S *f = A[a].s; long h = 0; sp o[NC]; while (k--) for (size_t p = 0; p <= n && f(s, n, p, o) > 0; p = STEP(o)) for (int g = 0; g < NC; g++) h += o[g][0] + 3 * o[g][1]; return h; }
UNIT u_c(int a, const unsigned char *s, size_t n, long k)
{
    S *f = A[a].s; long t = 0; sp o[NC];
    while (k--) for (size_t p = 0; p <= n && f(s, n, p, o) > 0; p = STEP(o)) { out[t & (RING - 1)].s = o[0][0]; out[t & (RING - 1)].e = o[0][1]; t++; }
    return t + (t ? out[(t - 1) & (RING - 1)].e : 0);
}
UNIT u_l(int a, const unsigned char *s, size_t n, long k)
{
    S *f = A[a].s; long t = 0; sp b[2][NC];
    while (k--) {
        long z = t;
        for (size_t p = 0; p <= n && f(s, n, p, b[t & 1]) > 0;) {
            sp *c = b[t & 1];
            if (t > z) { sp *q = b[(t - 1) & 1]; out[(t - 1) & (RING - 1)].s = q[0][0]; out[(t - 1) & (RING - 1)].e = q[0][1]; }
            t++; p = STEP(c);
        }
        if (t > z) { sp *q = b[(t - 1) & 1]; out[(t - 1) & (RING - 1)].s = q[0][0]; out[(t - 1) & (RING - 1)].e = q[0][1]; }
    }
    return t + (t ? out[(t - 1) & (RING - 1)].e : 0);
}
static long unit(char kind, int a, const unsigned char *s, size_t n, long k)
{
    switch (kind) { case 's': return u_s(a, s, n, k); case 'm': return u_m(a, s, n, k); case 'n': return u_n(a, s, n, k);
        case 'e': return u_e(a, s, n, k); case 'c': return u_c(a, s, n, k); case 'l': return u_l(a, s, n, k); case 'r': return u_r(a, s, n, k); case 'b': return u_b(a, s, n, k); }
    exit(12);
}
static pcre2_code *re; static pcre2_match_data *md; static PCRE2_SIZE *ov; static uint32_t ng; static int utf;
static int ask(const unsigned char *s, size_t n, size_t p, uint32_t opt)
{
    int r = pcre2_match(re, s, n, p, opt, md, NULL);
    if (r < 0 && r != PCRE2_ERROR_NOMATCH) { printf("BAD libpcre2 gives up: %d\n", r); exit(4); }
    return r > 0;
}
static void same(int a, const char *t, const char *what, size_t p, int want, long got, sp *o)
{
    if ((got > 0) != want || got < 0) { printf("BAD %s %s %s at %zu: %ld, libpcre2 %d\n", A[a].n, t, what, p, got, want); exit(3); }
    if (want) for (uint32_t g = 0; g <= ng; g++) if (o[g][0] != (ptrdiff_t)ov[2 * g] || o[g][1] != (ptrdiff_t)ov[2 * g + 1]) {
        printf("BAD %s %s %s at %zu: group %u is %td..%td, libpcre2 %td..%td\n", A[a].n, t, what, p, g, o[g][0], o[g][1], (ptrdiff_t)ov[2 * g], (ptrdiff_t)ov[2 * g + 1]); exit(3); }
}
static size_t after(const unsigned char *s, size_t n, size_t p) { p++; while (utf && p < n && (s[p] & 0xC0) == 0x80) p++; return p; }
static long check(const char *t, char kind, const unsigned char *s, size_t n, int every)
{
    sp o[NC]; long m = 0, calls = 0; if (ng + 1 != NC) { printf("BAD group count %u, artifact %d\n", ng + 1, NC); exit(3); }
    for (size_t p = 0; p <= n && every; p = after(s, n, p)) { int w = ask(s, n, p, 0); for (int a = 0; a < NA; a++) same(a, t, "search", p, w, A[a].s(s, n, p, o), o); calls++; }
    int w = ask(s, n, 0, 0); for (int a = 0; a < NA; a++) same(a, t, "search", 0, w, A[a].s(s, n, 0, o), o);
    w = ask(s, n, 0, PCRE2_ANCHORED);
    for (int a = 0; a < NA; a++) { rx_ctx x = { 0 }; x.subject = s; x.len = n; ptrdiff_t r = A[a].m(&x, o); if (r < -1) { printf("BAD %s %s match-here gives up: %td\n", A[a].n, t, r); exit(3); } same(a, t, "match-here", 0, w, r >= 0, o); }
    /* the loop over _search: the start goes on from the end, one byte on after an empty match */
    if (strchr("eclr", kind)) for (size_t p = 0; p <= n; m++) {
        w = ask(s, n, p, 0); for (int a = 0; a < NA; a++) same(a, t, "search", p, w, A[a].s(s, n, p, o), o);
        if (!w) break;
        p = ov[1] > ov[0] ? ov[1] : after(s, n, ov[0]);
    }
    /* _next: after an empty match, a match here that is not empty, else one character on */
    if (kind == 'n' || kind == 'b') {
        static sp many[NA][16][NC]; size_t at[NA] = { 0 }, have[NA] = { 0 };
        rx_iter it[NA], ib[NA]; for (int a = 0; a < NA; a++) it[a] = ib[a] = rx_iter_init(s, n);
        for (size_t p = 0; ; m++) {
            int e = m && ov[1] == ov[0];
            if (e) { p = ov[1]; w = ask(s, n, p, PCRE2_NOTEMPTY_ATSTART | PCRE2_ANCHORED); if (!w) { p = after(s, n, p); w = p <= n && ask(s, n, p, 0); } }
            else { if (m) p = ov[1]; w = ask(s, n, p, 0); }
            for (int a = 0; a < NA; a++) { int r = A[a].x(&it[a], o); if (!r && it[a].rc < 0) { printf("BAD %s %s _next gives up: %d\n", A[a].n, t, (int)it[a].rc); exit(3); } same(a, t, "_next", p, w, r, o); }
            if (w && kind == 'b') for (int a = 0; a < NA; a++) {   /* the same match from _next_n */
                if (at[a] == have[a]) { have[a] = A[a].b(&ib[a], many[a][0], 16); at[a] = 0; }
                if (at[a] >= have[a]) { printf("BAD %s %s _next_n ends early\n", A[a].n, t); exit(3); }
                same(a, t, "_next_n", p, 1, 1, many[a][0] + NC * at[a]++);
            }
            if (!w) { for (int a = 0; a < NA && kind == 'b'; a++) if (at[a] != have[a] || A[a].b(&ib[a], many[a][0], 16)) { printf("BAD %s %s _next_n goes on\n", A[a].n, t); exit(3); } break; }
        }
    }
    if (kind == 's') m = ask(s, n, 0, 0);
    if (kind == 'm') m = ask(s, n, 0, PCRE2_ANCHORED);
    long h = unit(kind, 0, s, n, 3); for (int a = 1; a < NA; a++) if (unit(kind, a, s, n, 3) != h) { printf("BAD %s %s: the caller's sum differs\n", A[a].n, t); exit(3); }
    return m;
}
static int fd;
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return (double)t.tv_sec * 1e9 + (double)t.tv_nsec; }
static volatile long sink;
static double once(char k, int a, const unsigned char *s, size_t n, long r, double *cy)
{
    long long c0 = 0, c1 = 0; if (read(fd, &c0, 8) != 8) exit(6);
    double t = now(); sink += unit(k, a, s, n, r); t = now() - t;
    if (read(fd, &c1, 8) != 8) exit(6);
    *cy = (double)(c1 - c0) / (double)r; return t / (double)r;
}
static int cmp(const void *a, const void *b) { double x = *(const double *)a, y = *(const double *)b; return (x > y) - (x < y); }
static double med(double *v, int k) { qsort(v, (size_t)k, sizeof *v, cmp); return k & 1 ? v[k / 2] : (v[k / 2 - 1] + v[k / 2]) / 2; }
int main(int ac, char **v)
{
    int chk = ac > 4 && !strcmp(v[1], "check"), i = chk ? 5 : 7; if (!chk && (ac < 8 || strcmp(v[1], "time"))) return 2;
    unsigned char pat[8192]; size_t pn = strlen(v[3]) / 2; if (pn > sizeof pat) return 2;
    for (size_t k = 0; k < pn; k++) { unsigned b; sscanf(v[3] + 2 * k, "%2x", &b); pat[k] = (unsigned char)b; }
    if (chk) {
        int er; PCRE2_SIZE eo; utf = strchr(v[2], '8') != NULL;
        uint32_t op = (strchr(v[2], 'i') ? PCRE2_CASELESS : 0) | (utf ? PCRE2_UTF : 0) | (strchr(v[2], 'u') ? PCRE2_UCP : 0);
        if (!(re = pcre2_compile(pat, pn, op, &er, &eo, NULL))) { printf("BAD libpcre2 refuses the pattern: %d\n", er); return 5; }
        md = pcre2_match_data_create_from_pattern(re, NULL); ov = pcre2_get_ovector_pointer(md); pcre2_pattern_info(re, PCRE2_INFO_CAPTURECOUNT, &ng);
    } else {
        struct perf_event_attr a = { 0 }; a.size = sizeof a; a.type = PERF_TYPE_HARDWARE; a.config = PERF_COUNT_HW_CPU_CYCLES; a.exclude_kernel = 1; a.exclude_hv = 1;
        if ((fd = (int)syscall(SYS_perf_event_open, &a, 0, -1, -1, 0)) < 0) { perror("perf_event_open"); return 7; }
    }
    for (; i + 2 < ac; i += 3) {
        static unsigned char buf[1 << 17]; FILE *f = fopen(v[i + 2], "rb"); if (!f) return 8; size_t n = fread(buf, 1, sizeof buf, f); fclose(f);
        unsigned char *s = malloc(n + 1); memcpy(s, buf, n); char k = *v[i + 1];
        if (chk) printf("%s %ld; ", v[i], check(v[i], k, s, n, atoi(v[4])));
        else {
            int seed = atoi(v[4]), R = atoi(v[5]); double T = atof(v[6]), z; long rp[NA]; static double ns[NA][99], cy[NA][99]; if (R > 99) return 2;
            for (int a = 0; a < NA; a++) for (rp[a] = 1;;) { double t = once(k, a, s, n, rp[a], &z) * (double)rp[a]; if (t >= T * .8) break; rp[a] = t < T / 10 ? rp[a] * 8 : (long)((double)rp[a] * T / t) + 1; }
            for (int r = 0; r < R; r++) for (int j = 0; j < NA; j++) { int a = ((r & 1 ? NA - 1 - j : j) + r / 2 + seed) % NA; ns[a][r] = once(k, a, s, n, rp[a], &cy[a][r]); }
            long m = 0; { sp o[NC]; if (strchr("eclr", k)) for (size_t p = 0; p <= n && A[0].s(s, n, p, o) > 0; p = STEP(o)) m++; else if (k == 'n' || k == 'b') { rx_iter it = rx_iter_init(s, n); while (A[0].x(&it, o) > 0) m++; } else m = 1; }
            for (int a = 0; a < NA; a++) printf("%s\t%ld\t%s\t%.3f\t%.3f\n", v[i], m, A[a].n, med(ns[a], R), med(cy[a], R));
        }
        fflush(stdout); free(s);
    }
    return 0;
}
