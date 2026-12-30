/* onewriter: one pattern's arms (arms.h: X(prefix) ..), checked and timed by one program.
 *   x res   FILE                 for each subject of FILE (4-byte length, bytes)*: the end of the match from 0, or -1 (arm 0)
 *   x check FILE                 every arm against arm 0 from every start of every subject (the first 300)
 *   x time SEED ROUNDS NS  KIND FILE ..    KIND arm cycles instructions wrong ns   a unit (one call from 0; kind T: find-all on each subject) */
#define _GNU_SOURCE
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
typedef ptrdiff_t sp[2]; typedef int F(const unsigned char *, size_t, size_t, sp *);
#define X(a) extern F a##_search;
#include "arms.h"
#undef X
#define X(a) { #a, a##_search },
static const struct { const char *n; F *f; } A[] = {
#include "arms.h"
};
#undef X
enum { NA = sizeof A / sizeof *A, NC = 128, MAXS = 2048, NE = 3 };
static unsigned char *S[MAXS]; static size_t N[MAXS]; static int ns;
static void load(const char *fn)
{
    FILE *f = fopen(fn, "rb"); uint32_t k; ns = 0; if (!f) exit(8);
    while (ns < MAXS && fread(&k, 4, 1, f) == 1) { S[ns] = malloc(k + 1); N[ns] = k; if (fread(S[ns], 1, k, f) != k) exit(8); ns++; }
    fclose(f);
}
static __attribute__((noinline, aligned(64))) long one_of(F *f, long k) { long h = 0; sp o[NC]; int i = 0; while (k--) { if (f(S[i], N[i], 0, o) > 0) h += o[0][1] + 1; if (++i == ns) i = 0; } return h; }
static __attribute__((noinline, aligned(64))) long all_of(F *f, long k)
{ long h = 0; sp o[NC]; while (k--) for (int i = 0; i < ns; i++) for (size_t p = 0; p <= N[i] && f(S[i], N[i], p, o) > 0; p = (size_t)o[0][1] + (o[0][1] == o[0][0])) h += o[0][1] + 1; return h; }
static int fd[NE]; static volatile long sink;
static void once(int all, F *f, long r, double *v)
{
    uint64_t x[1 + NE], y[1 + NE]; struct timespec a, b; clock_gettime(CLOCK_MONOTONIC, &a); if (read(fd[0], x, sizeof x) != sizeof x) exit(6);
    sink += (all ? all_of : one_of)(f, r); if (read(fd[0], y, sizeof y) != sizeof y) exit(6); clock_gettime(CLOCK_MONOTONIC, &b);
    for (int i = 0; i < NE; i++) v[i] = (double)(y[1 + i] - x[1 + i]) / (double)r;
    v[NE] = ((double)(b.tv_sec - a.tv_sec) * 1e9 + (double)(b.tv_nsec - a.tv_nsec)) / (double)r;
}
int main(int ac, char **v)
{
    sp o[NC], q[NC];
    if (!strcmp(v[1], "res")) { load(v[2]); for (int i = 0; i < ns; i++) printf("%td\n", A[0].f(S[i], N[i], 0, o) > 0 ? o[0][1] : (ptrdiff_t)-1); return 0; }
    if (!strcmp(v[1], "check")) {
        long c = 0; load(v[2]);
        for (int i = 0; i < ns; i++) for (size_t p = 0; p <= N[i] && p < 300; p++) {
            int r = A[0].f(S[i], N[i], p, o);
            for (int a = 1; a < NA; a++, c++) { int z = A[a].f(S[i], N[i], p, q); if (z != r || (r > 0 && memcmp(o[0], q[0], sizeof *o))) { printf("BAD %s subject %d start %zu: %d %td..%td, today %d %td..%td\n", A[a].n, i, p, z, q[0][0], q[0][1], r, o[0][0], o[0][1]); return 3; } } }
        printf("%ld\n", c); return 0;
    }
    const uint64_t cfg[NE] = { PERF_COUNT_HW_CPU_CYCLES, PERF_COUNT_HW_INSTRUCTIONS, PERF_COUNT_HW_BRANCH_MISSES };
    for (int i = 0; i < NE; i++) { struct perf_event_attr a = { 0 }; a.size = sizeof a; a.type = PERF_TYPE_HARDWARE; a.config = cfg[i]; a.exclude_kernel = 1; a.exclude_hv = 1; a.read_format = PERF_FORMAT_GROUP;
        if ((fd[i] = (int)syscall(SYS_perf_event_open, &a, 0, -1, i ? fd[0] : -1, 0)) < 0) { perror("perf_event_open"); return 7; } }
    int seed = atoi(v[2]), R = atoi(v[3]); double T = atof(v[4]);
    for (int i = 5; i + 1 < ac; i += 2) {
        int all = v[i][0] == 'T'; double z[NE + 1], best[NA][NE + 1]; long rp[NA]; load(v[i + 1]);
        for (int a = 0; a < NA; a++) for (best[a][0] = 1e300, rp[a] = ns;;) { once(all, A[a].f, rp[a], z); double t = z[NE] * (double)rp[a]; if (t >= T * .7) break; rp[a] = t < T / 10 ? rp[a] * 8 : (long)((double)rp[a] * T / t) + 1; if (!all) rp[a] = (rp[a] + ns - 1) / ns * ns; }
        for (int r = 0; r < R; r++) for (int j = 0; j < NA; j++) { int a = ((r & 1 ? NA - 1 - j : j) + r / 2 + seed) % NA; once(all, A[a].f, rp[a], z); if (z[0] < best[a][0]) memcpy(best[a], z, sizeof z); }
        for (int a = 0; a < NA; a++) printf("%s\t%s\t%.2f\t%.2f\t%.3f\t%.2f\n", v[i], A[a].n, best[a][0], best[a][1], best[a][2], best[a][3]);
    }
    return 0;
}
