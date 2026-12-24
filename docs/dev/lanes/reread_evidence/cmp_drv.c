/* cmp_drv.c -- an artifact against itself with the scan memory: same matches? how many instructions?
 *   cmp_drv find PREFIX_HEX UNIT_HEX SUFFIX_HEX N...    find-all; per N: matches, instructions before, after
 *   cmp_drv file PATH                              the same over a file's bytes
 *   cmp_drv fuzz ALPHA_HEX COUNT SEED                   random texts (runs of short words), every span compared
 * MEM_PER_CALL=1 empties the memory at each call (what a plain search entry could hold). rc 1 on a difference. */
#include <linux/perf_event.h>
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/syscall.h>
#include <unistd.h>
#include "scanmem.h"
typedef int F(const unsigned char *, size_t, size_t, ptrdiff_t (*)[2]);
extern F rx_search, o_rx_search;
extern size_t o_rx_next_pos(const unsigned char *, size_t, size_t);
static int fd, percall;
static long long ins(void) { long long v = 0; if (read(fd, &v, 8) != 8) v = 0; return v; }
static size_t unhex(const char *h, unsigned char *o)
{ if (*h == '-') return 0; size_t n = strlen(h) / 2; for (size_t i = 0; i < n; i++) { unsigned v; sscanf(h + 2 * i, "%2x", &v); o[i] = (unsigned char)v; } return n; }
static long long all(F *f, const unsigned char *s, size_t n, unsigned long long *h, long *m)
{
    static ptrdiff_t c[4096][2]; size_t pos = 0; int g = 0; *h = 1469598103934665603ull; *m = 0;
    long long i0 = ins();
    SM_RESET();
    while (pos <= n) {
        if (percall) { SM_RESET(); }
        g = f(s, n, pos, c); if (g <= 0) break;
        ++*m; *h = (*h ^ (unsigned long long)c[0][0]) * 1099511628211ull; *h = (*h ^ (unsigned long long)c[0][1]) * 1099511628211ull;
        pos = c[0][1] > c[0][0] ? (size_t)c[0][1] : o_rx_next_pos(s, n, (size_t)c[0][0]);
    }
    *h ^= (unsigned)g;
    return ins() - i0;
}
static int one(const unsigned char *s, size_t n, int show)
{
    unsigned long long a, b; long m, k; all(rx_search, s, n, &b, &k);   /* warm */
    long long x = all(o_rx_search, s, n, &a, &m), y = all(rx_search, s, n, &b, &k);
    if (show) printf("n %zu matches %ld before %lld after %lld%s\n", n, m, x, y, a == b ? "" : " DIFFERENT");
    return a != b;
}
int main(int c, char **v)
{
    struct perf_event_attr a; memset(&a, 0, sizeof a);
    a.type = PERF_TYPE_HARDWARE; a.size = sizeof a; a.config = PERF_COUNT_HW_INSTRUCTIONS; a.exclude_kernel = 1; a.exclude_hv = 1;
    fd = (int)syscall(SYS_perf_event_open, &a, 0, -1, -1, 0);
    percall = getenv("MEM_PER_CALL") != 0;
    static unsigned char p[9000], u[9000], x[9000]; int bad = 0;
    if (!strcmp(v[1], "find")) {
        size_t np = unhex(v[2], p), nu = unhex(v[3], u), ns = unhex(v[4], x);
        for (int k = 5; k < c; k++) {
            size_t r = strtoul(v[k], 0, 10) / nu, n = np + r * nu + ns; unsigned char *s = malloc(n + 1);
            memcpy(s, p, np); for (size_t i = 0; i < r; i++) memcpy(s + np + i * nu, u, nu); memcpy(s + np + r * nu, x, ns);
            bad |= one(s, n, 1); free(s);
        }
    } else if (!strcmp(v[1], "file")) {
        FILE *f = fopen(v[2], "rb"); static unsigned char s[1 << 22]; size_t n = fread(s, 1, sizeof s, f); bad = one(s, n, 1);
    } else {
        size_t na = unhex(v[2], p); long cnt = atol(v[3]), dif = 0; srand((unsigned)atol(v[4]));
        static unsigned char s[8192];
        for (long i = 0; i < cnt; i++) {
            size_t n = 0, lim = (size_t)(rand() % 3000);
            while (n < lim) { unsigned char w[6]; int l = 1 + rand() % 6, r = 1 + rand() % (rand() % 4 ? 4 : 300); for (int k = 0; k < l; k++) w[k] = p[(size_t)rand() % na];
                for (; r-- && n + 6 < lim + 6; ) for (int k = 0; k < l; k++) s[n++] = w[k]; }
            unsigned char *e = malloc(n); memcpy(e, s, n); dif += one(e, n, 0); free(e);
        }
        printf("fuzz %ld texts, %ld different\n", cnt, dif); bad = dif != 0;
    }
    return bad;
}
