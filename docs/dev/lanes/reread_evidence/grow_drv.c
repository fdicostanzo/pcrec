/* grow_drv.c -- counts what a find-all READS, at two lengths, for many texts in one process.
 * The artifact (prefix rx) is built -O0 -fsanitize=kernel-address with calls for every load, so each
 * subject load arrives here (the instrument of tests/compound/loads_drv.c; memchr & co. interposed).
 *   grow_drv N1 N2 LOADCAP MSCAP   stdin: lines "PREFIX_HEX UNIT_HEX SUFFIX_HEX" ("-" = empty)
 * stdout per line: T1 T2 C1 C2 I1 I2 J1 J2 m2 r2 -- T: loads of the whole find-all, C: loads of its dearest
 * call, I/J the same in instructions, m2 matches, r2 last return (-99: stopped at a cap; T is then a floor; after 4 such texts it ends). */
#include <linux/perf_event.h>
#include <setjmp.h>
#include <signal.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/syscall.h>
#include <sys/time.h>
#include <unistd.h>
extern int rx_search(const unsigned char *, size_t, size_t, ptrdiff_t (*)[2]);
extern size_t rx_next_pos(const unsigned char *, size_t, size_t);
#undef memchr
#undef memrchr
#undef memcmp
static const unsigned char *lo, *hi;
static unsigned long long T, cap;
static sigjmp_buf jb;
static void touch(const unsigned char *p, size_t sz)
{
    if (p + sz <= lo || p >= hi || !sz) return;
    const unsigned char *a = p < lo ? lo : p, *b = p + sz > hi ? hi : p + sz;
    T += (unsigned long long)(b - a);
    if (T > cap) siglongjmp(jb, 1);
}
#define H(sz) void __asan_load##sz##_noabort(uintptr_t a) { touch((const unsigned char *)a, sz); } \
    void __asan_store##sz##_noabort(uintptr_t a) { (void)a; }
H(1) H(2) H(4) H(8) H(16)
void __asan_loadN_noabort(uintptr_t a, size_t s) { touch((const unsigned char *)a, s); }
void __asan_storeN_noabort(uintptr_t a, size_t s) { (void)a; (void)s; }
void __asan_handle_no_return(void) {}
void *memchr(const void *s, int c, size_t n)
{ const unsigned char *p = s; for (size_t i = 0; i < n; i++) { touch(p + i, 1); if (p[i] == (unsigned char)c) return (void *)(p + i); } return NULL; }
void *memrchr(const void *s, int c, size_t n)
{ const unsigned char *p = s; for (size_t i = n; i-- > 0;) { touch(p + i, 1); if (p[i] == (unsigned char)c) return (void *)(p + i); } return NULL; }
int memcmp(const void *a, const void *b, size_t n)
{ const unsigned char *p = a, *q = b; for (size_t i = 0; i < n; i++) { touch(p + i, 1); touch(q + i, 1); if (p[i] != q[i]) return p[i] - q[i]; } return 0; }

static int fd;
static long long ins(void) { long long v = 0; if (read(fd, &v, 8) != 8) v = 0; return v; }
static void onalrm(int s) { (void)s; siglongjmp(jb, 1); }
static size_t unhex(const char *h, unsigned char *o)
{ if (*h == '-') return 0; size_t n = strlen(h) / 2; for (size_t i = 0; i < n; i++) { unsigned v; sscanf(h + 2 * i, "%2x", &v); o[i] = (unsigned char)v; } return n; }

typedef struct { unsigned long long t, c; long long i, j, m; int r; } R;
static R run(const unsigned char *s, size_t n, long ms)
{
    static ptrdiff_t caps[4096][2];
    static volatile R r;
    static volatile size_t pos;
    memset((void *)&r, 0, sizeof r); pos = 0; lo = s; hi = s + n; T = 0;
    struct itimerval it = { {0, 0}, { ms / 1000, (ms % 1000) * 1000 } }, z = { {0, 0}, {0, 0} };
    static volatile unsigned long long t0; static volatile long long i0, ib;
    ib = ins(); t0 = 0; i0 = ib;
    if (sigsetjmp(jb, 1)) { setitimer(ITIMER_REAL, &z, 0); r.r = -99; r.t = T; r.i = ins() - ib;
        if (T - t0 > r.c) r.c = T - t0; if (ins() - i0 > r.j) r.j = ins() - i0; return *(R *)&r; }
    setitimer(ITIMER_REAL, &it, 0);
    while (pos <= n) {
        t0 = T; i0 = ins();
        int g = rx_search(s, n, pos, caps);
        long long di = ins() - i0;
        if (T - t0 > r.c) r.c = T - t0;
        if (di > r.j) r.j = di;
        r.r = g;
        if (g <= 0) break;
        r.m++;
        size_t a = (size_t)caps[0][0], e = (size_t)caps[0][1], p = e > a ? rx_next_pos(s, n, e - 1) : rx_next_pos(s, n, e);
        pos = p > pos ? p : pos + 1;
    }
    setitimer(ITIMER_REAL, &z, 0);
    r.t = T; r.i = ins() - ib;
    return *(R *)&r;
}
int main(int c, char **v)
{
    if (c != 5) return 2;
    struct perf_event_attr a; memset(&a, 0, sizeof a);
    a.type = PERF_TYPE_HARDWARE; a.size = sizeof a; a.config = PERF_COUNT_HW_INSTRUCTIONS; a.exclude_kernel = 1; a.exclude_hv = 1;
    fd = (int)syscall(SYS_perf_event_open, &a, 0, -1, -1, 0);
    signal(SIGALRM, onalrm);
    cap = strtoull(v[3], 0, 10); long ms = atol(v[4]);
    int stopped = 0;
    static char ph[9000], uh[9000], sh[9000]; static unsigned char p[4500], u[4500], x[4500];
    while (scanf("%8999s %8999s %8999s", ph, uh, sh) == 3) {
        size_t np = unhex(ph, p), nu = unhex(uh, u), ns = unhex(sh, x); R r[2];
        for (int k = 0; k < 2; k++) {
            size_t N = strtoul(v[1 + k], 0, 10), reps = nu ? N / nu : 0, n = np + reps * nu + ns;
            unsigned char *s = malloc(n + 1);
            memcpy(s, p, np); for (size_t i = 0; i < reps; i++) memcpy(s + np + i * nu, u, nu); memcpy(s + np + reps * nu, x, ns);
            r[k] = run(s, n, ms); free(s);
        }
        printf("%llu %llu %llu %llu %lld %lld %lld %lld %lld %d\n", r[0].t, r[1].t, r[0].c, r[1].c, r[0].i, r[1].i, r[0].j, r[1].j, r[1].m, r[1].r);
        fflush(stdout);
        if (r[1].r == -99 && ++stopped >= 4) break;   /* a pattern that runs away on everything */
    }
    return 0;
}
