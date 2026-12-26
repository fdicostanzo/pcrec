/* two_drv.c -- two artifacts of ONE pattern (today's o_rx_*, the prototype's rx_*): same answers? how many instructions?
 *   two_drv file PATH        a find-all over a file, then ONE search call from 0 over the same bytes
 *   two_drv find P U S N     a find-all over P U*N S (hex)
 *   two_drv match UNIT N     one <prefix>_match at position 1 of UNIT repeated to N bytes
 *   two_drv fuzz ALPHA COUNT SEED   random texts: every find-all span, a search from every start, a match at every position
 * `file` also prints the code each find-all ended on: 0 no further match, below 0 the search gave up (-3: its step limit).
 * rc 1 on a difference. */
#include <linux/perf_event.h>
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/syscall.h>
#include <unistd.h>
typedef int F(const unsigned char *, size_t, size_t, ptrdiff_t (*)[2]);
#include "rx.h"
typedef ptrdiff_t M(const rx_ctx *);
#define AT(f, s, n, p) f(&(rx_ctx){ .subject = (s), .len = (n), .pos = (p) })
extern F o_rx_search;
extern M o_rx_match;
extern size_t o_rx_next_pos(const unsigned char *, size_t, size_t);
static int fd;
static long long ins(void) { long long v = 0; if (read(fd, &v, 8) != 8) v = 0; return v; }
static size_t unhex(const char *h, unsigned char *o)
{ if (*h == '-') return 0; size_t n = strlen(h) / 2; for (size_t i = 0; i < n; i++) { unsigned v; sscanf(h + 2 * i, "%2x", &v); o[i] = (unsigned char)v; } return n; }
static int ended;   /* what the last find-all's last call returned */
static ptrdiff_t c[4096][2], c2[4096][2];
static long long all(F *f, const unsigned char *s, size_t n, unsigned long long *h, long *m)
{
    size_t pos = 0; int g = 0; *h = 1469598103934665603ull; *m = 0; long long i0 = ins();
    while (pos <= n) {
        g = f(s, n, pos, c); if (g <= 0) break;
        ++*m; *h = (*h ^ (unsigned long long)c[0][0]) * 1099511628211ull; *h = (*h ^ (unsigned long long)c[0][1]) * 1099511628211ull;
        pos = c[0][1] > c[0][0] ? (size_t)c[0][1] : o_rx_next_pos(s, n, (size_t)c[0][0]);
    }
    *h ^= (unsigned)g; ended = g; return ins() - i0;
}
static int one(const unsigned char *s, size_t n, const char *tag)
{
    unsigned long long a, b; long m, k; all(rx_search, s, n, &b, &k); all(o_rx_search, s, n, &a, &m);
    long long x = all(o_rx_search, s, n, &a, &m); int g = ended; long long y = all(rx_search, s, n, &b, &k);
    if (tag) printf("%s n %zu matches %ld before %lld after %lld%s\n", tag, n, m, x, y, a == b ? "" : " DIFFERENT");
    if (tag) printf("ended before %d after %d\n", g, ended);
    return a != b;
}
int main(int ac, char **v)
{
    struct perf_event_attr a; memset(&a, 0, sizeof a); (void)ac;
    a.type = PERF_TYPE_HARDWARE; a.size = sizeof a; a.config = PERF_COUNT_HW_INSTRUCTIONS; a.exclude_kernel = 1; a.exclude_hv = 1;
    fd = (int)syscall(SYS_perf_event_open, &a, 0, -1, -1, 0);
    static unsigned char p[9000], u[9000], x[9000]; int bad = 0;
    if (!strcmp(v[1], "file")) {
        FILE *f = fopen(v[2], "rb"); static unsigned char s[1 << 22]; size_t n = fread(s, 1, sizeof s, f); bad = one(s, n, "all");
        o_rx_search(s, n, 0, c); long long i = ins(); int g = o_rx_search(s, n, 0, c); long long j = ins();
        rx_search(s, n, 0, c2); long long k = ins(); int h = rx_search(s, n, 0, c2); long long l = ins();
        printf("call before %lld after %lld\n", j - i, l - k); bad |= g != h;
    } else if (!strcmp(v[1], "find")) {
        size_t np = unhex(v[2], p), nu = unhex(v[3], u), ns = unhex(v[4], x), r = strtoul(v[5], 0, 10) / nu, n = np + r * nu + ns;
        unsigned char *s = malloc(n + 1); memcpy(s, p, np); for (size_t i = 0; i < r; i++) memcpy(s + np + i * nu, u, nu); memcpy(s + np + r * nu, x, ns);
        bad = one(s, n, "all"); free(s);
    } else if (!strcmp(v[1], "match")) {
        size_t nu = unhex(v[2], u), n = strtoul(v[3], 0, 10); unsigned char *s = malloc(n + nu); for (size_t i = 0; i < n; i += nu) memcpy(s + i, u, nu);
        AT(o_rx_match, s, n, 1); long long i = ins(); ptrdiff_t g = AT(o_rx_match, s, n, 1); long long j = ins();
        AT(rx_match, s, n, 1); long long k = ins(); ptrdiff_t h = AT(rx_match, s, n, 1); long long l = ins();
        printf("match n %zu before %lld after %lld\n", n, j - i, l - k); bad = g != h;
    } else {
        size_t na = unhex(v[2], p); long cnt = atol(v[3]), dif = 0, q = 0; srand((unsigned)atol(v[4]));
        static unsigned char s[8192];
        for (long i = 0; i < cnt; i++) {
            size_t n = 0, lim = (size_t)(rand() % (i % 4 ? 24 : 1500));
            while (n < lim) { unsigned char w[6]; int l = 1 + rand() % 6, r = 1 + rand() % (rand() % 4 ? 4 : 300); for (int k = 0; k < l; k++) w[k] = p[(size_t)rand() % na];
                for (; r-- && n + 6 < lim + 6; ) for (int k = 0; k < l; k++) s[n++] = w[k]; }
            unsigned char *e = malloc(n + 1); memcpy(e, s, n); int d = one(e, n, 0);
            if (n < 64) for (size_t at = 0; at <= n; at++) {
                int g = o_rx_search(e, n, at, c), h = rx_search(e, n, at, c2); q += 2;
                d |= g != h || (g > 0 && (c[0][0] != c2[0][0] || c[0][1] != c2[0][1]));
                d |= AT(o_rx_match, e, n, at) != AT(rx_match, e, n, at);
            }
            dif += d; free(e);
        }
        printf("fuzz %ld texts, %ld questions, %ld different\n", cnt, q, dif); bad = dif != 0;
    }
    return bad;
}
