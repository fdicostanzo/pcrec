/* walkerc: onewriter2's drv.c, which also asks every arm from 1, 2 and 3 bytes beyond the end (0, nothing written), over texts with no byte behind them. One pattern's arms (arms.h: X(prefix) ..), checked and timed by one program. GROUPS is defined by the build: pairs to compare.
 *   x res   FILE                 for each subject of FILE (4-byte length, bytes)*: the end of the match from 0, or -1 (arm 0)
 *   x check FILE MAXSTART OPTS PATTERN   every arm against arm 0 from every start of every subject, all groups; and arm 0 against libpcre2 (OPTS: u i p, or -: not asked)
 *                                prints: calls an arm, matches, calls libpcre2 answered, of these today's text differs
 *   x time SEED ROUNDS NS  KIND FILE ..    KIND arm cycles instructions wrong ns   a unit (one call from 0; kind T: find-all on each subject) */
#define _GNU_SOURCE
#define PCRE2_CODE_UNIT_WIDTH 8
#include <linux/perf_event.h>
#include <pcre2.h>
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
const char *__asan_default_options(void); const char *__asan_default_options(void) { return "detect_leaks=0"; }   /* the texts stay */
enum { NA = sizeof A / sizeof *A, NC = 300, MAXS = 2048, NE = 3 };
static unsigned char *S[MAXS]; static size_t N[MAXS]; static int ns;
static void load(const char *fn)
{
    FILE *f = fopen(fn, "rb"); uint32_t k; ns = 0; if (!f) exit(8);
    while (ns < MAXS && fread(&k, 4, 1, f) == 1) { S[ns] = malloc(k); N[ns] = k; if (k && fread(S[ns], 1, k, f) != k) exit(8); ns++; }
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
static int check(const char *fn, size_t most, const char *opts, const char *pat)
{
    static sp o[NC], q[NC]; long calls = 0, hits = 0, asked = 0, odd = 0; pcre2_code *re = NULL; pcre2_match_data *md = NULL; pcre2_match_context *mc = NULL; int e; PCRE2_SIZE at;
    if (*opts != '-') {
        const uint32_t f = (strchr(opts, 'u') ? PCRE2_UTF : 0) | (strchr(opts, 'i') ? PCRE2_CASELESS : 0) | (strchr(opts, 'p') ? PCRE2_UCP : 0);
        if ((re = pcre2_compile((PCRE2_SPTR)pat, PCRE2_ZERO_TERMINATED, f, &e, &at, NULL))) { md = pcre2_match_data_create_from_pattern(re, NULL); mc = pcre2_match_context_create(NULL); pcre2_set_match_limit(mc, 200000); }
    }
    load(fn);
    for (int i = 0; i < ns; i++) for (size_t p = N[i] + 1; p <= N[i] + 3; p++) { calls++; for (int a = 0; a < NA; a++) {       /* match_api.md 3.1, K290 */
        memset(o, 0x55, sizeof(sp) * (GROUPS)); memset(q, 0x55, sizeof(sp) * (GROUPS)); const int z = A[a].f(S[i], N[i], p, q);
        if (z || memcmp(o, q, sizeof(sp) * (GROUPS))) { printf("BAD %s subject %d of %zu bytes, start %zu, beyond the end: %d %td..%td\n", A[a].n, i, N[i], p, z, q[0][0], q[0][1]); return 3; } } }
    for (int i = 0; i < ns; i++) for (size_t p = 0; p <= N[i] && p < most; p++) {
        memset(o, 0x55, sizeof(sp) * (GROUPS)); const int r = A[0].f(S[i], N[i], p, o); calls++; hits += r > 0;
        for (int a = 1; a < NA; a++) { memset(q, 0x55, sizeof(sp) * (GROUPS)); const int z = A[a].f(S[i], N[i], p, q);
            if (z != r || memcmp(o, q, sizeof(sp) * (GROUPS))) { printf("BAD %s subject %d start %zu: %d %td..%td, today %d %td..%td\n", A[a].n, i, p, z, q[0][0], q[0][1], r, o[0][0], o[0][1]); return 3; } }
        if (!re || r < 0) continue;
        const int z = pcre2_match(re, S[i], N[i], p, 0, md, mc); if (z < 0 && z != PCRE2_ERROR_NOMATCH) continue;
        asked++; bool bad = (z > 0) != (r > 0); const PCRE2_SIZE *v = pcre2_get_ovector_pointer(md); const uint32_t nv = pcre2_get_ovector_count(md);
        for (uint32_t g = 0; !bad && z > 0 && g < (GROUPS) && g < nv; g++) bad = (ptrdiff_t)v[2 * g] != o[g][0] || (ptrdiff_t)v[2 * g + 1] != o[g][1];
        if (bad && !odd++) fprintf(stderr, "ODD subject %d start %zu: libpcre2 %d %zd..%zd, today %d %td..%td\n", i, p, z, z > 0 ? (ssize_t)v[0] : -1, z > 0 ? (ssize_t)v[1] : -1, r, o[0][0], o[0][1]);
    }
    printf("%ld %ld %ld %ld\n", calls, hits, asked, odd); return 0;
}
int main(int ac, char **v)
{
    static sp o[NC];
    if (!strcmp(v[1], "res")) { load(v[2]); for (int i = 0; i < ns; i++) printf("%td\n", A[0].f(S[i], N[i], 0, o) > 0 ? o[0][1] : (ptrdiff_t)-1); return 0; }
    if (!strcmp(v[1], "check")) return check(v[2], (size_t)atol(v[3]), v[4], v[5]);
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
