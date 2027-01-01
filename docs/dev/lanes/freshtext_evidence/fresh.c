/* freshtext: the arms of one pattern (arms.h: X(prefix) ..) over texts that come once a round.  FILE: (4-byte length, bytes)*, at most MAXS; they are laid one behind another in memory.
 *   x res   FILE               the end of the match from 0 of each text, or -1 (arm 0)
 *   x check FILE STARTS        every arm against arm 0 from the first STARTS starts of every text, all groups; prints calls an arm and matches
 *   x time  SEED ROUNDS LEAST  KIND FILE ..     KIND arm cycles instructions wrong ns, a unit (one call from 0; a kind that begins with T: find-all on a text): the cheapest of ROUNDS rounds.
 *           A round is one pass over ALL texts, each arm in turn (so between two calls on a text lie all the others, in every arm); where there are fewer than LEAST texts, as many
 *           passes as make LEAST calls. One pass an arm goes before the first round and is not counted. */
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
enum { NA = sizeof A / sizeof *A, NC = 300, MAXS = 262144, NE = 3 };
static unsigned char *S[MAXS]; static size_t N[MAXS]; static int ns; static volatile long sink; static int fd[NE];
static void load(const char *fn)
{
    FILE *f = fopen(fn, "rb"); uint32_t k; ns = 0; if (!f) exit(8);
    fseek(f, 0, SEEK_END); unsigned char *p = malloc((size_t)ftell(f) + 1); rewind(f);
    while (fread(&k, 4, 1, f) == 1) { if (ns == MAXS || (k && fread(p, 1, k, f) != k)) exit(8); S[ns] = p; N[ns++] = k; p += k; }
    fclose(f);
}
static __attribute__((noinline, aligned(64))) long one_of(F *f) { long h = 0; sp o[NC]; for (int i = 0; i < ns; i++) if (f(S[i], N[i], 0, o) > 0) h += o[0][1] + 1; return h; }
static __attribute__((noinline, aligned(64))) long all_of(F *f)
{ long h = 0; sp o[NC]; for (int i = 0; i < ns; i++) for (size_t p = 0; p <= N[i] && f(S[i], N[i], p, o) > 0; p = (size_t)o[0][1] + (o[0][1] == o[0][0])) h += o[0][1] + 1; return h; }
static void once(int all, F *f, long passes, double *v)
{
    uint64_t x[1 + NE], y[1 + NE]; struct timespec a, b; clock_gettime(CLOCK_MONOTONIC, &a); if (read(fd[0], x, sizeof x) != sizeof x) exit(6);
    for (long r = 0; r < passes; r++) sink += (all ? all_of : one_of)(f);
    if (read(fd[0], y, sizeof y) != sizeof y) exit(6);
    clock_gettime(CLOCK_MONOTONIC, &b); const double u = (double)passes * ns;
    for (int i = 0; i < NE; i++) v[i] = (double)(y[1 + i] - x[1 + i]) / u;
    v[NE] = ((double)(b.tv_sec - a.tv_sec) * 1e9 + (double)(b.tv_nsec - a.tv_nsec)) / u;
}
int main(int ac, char **v)
{
    static sp o[NC], q[NC];
    if (!strcmp(v[1], "res")) { load(v[2]); for (int i = 0; i < ns; i++) printf("%td\n", A[0].f(S[i], N[i], 0, o) > 0 ? o[0][1] : (ptrdiff_t)-1); return 0; }
    if (!strcmp(v[1], "check")) {
        long calls = 0, hits = 0; load(v[2]);
        for (int i = 0; i < ns; i++) for (size_t p = 0; p <= N[i] && p < (size_t)atol(v[3]); p++) {
            memset(o, 0x55, sizeof o); const int r = A[0].f(S[i], N[i], p, o); calls++; hits += r > 0;
            for (int a = 1; a < NA; a++) { memset(q, 0x55, sizeof q); const int z = A[a].f(S[i], N[i], p, q); if (z != r || memcmp(o, q, sizeof o)) { printf("BAD %s text %d start %zu: %d %td..%td, %s %d %td..%td\n", A[a].n, i, p, z, q[0][0], q[0][1], A[0].n, r, o[0][0], o[0][1]); return 3; } }
        }
        printf("%ld %ld\n", calls, hits); return 0;
    }
    const uint64_t cfg[NE] = { PERF_COUNT_HW_CPU_CYCLES, PERF_COUNT_HW_INSTRUCTIONS, PERF_COUNT_HW_BRANCH_MISSES };
    for (int i = 0; i < NE; i++) { struct perf_event_attr a = { 0 }; a.size = sizeof a; a.type = PERF_TYPE_HARDWARE; a.config = cfg[i]; a.exclude_kernel = 1; a.exclude_hv = 1; a.read_format = PERF_FORMAT_GROUP;
        if ((fd[i] = (int)syscall(SYS_perf_event_open, &a, 0, -1, i ? fd[0] : -1, 0)) < 0) { perror("perf_event_open"); return 7; } }
    const int seed = atoi(v[2]), R = atoi(v[3]), least = atoi(v[4]);
    for (int i = 5; i + 1 < ac; i += 2) {
        const int all = v[i][0] == 'T'; double z[NE + 1], best[NA][NE + 1]; load(v[i + 1]); const long passes = all || ns >= least ? 1 : (least + ns - 1) / ns;
        for (int a = 0; a < NA; a++) { best[a][0] = 1e300; once(all, A[a].f, 1, z); }
        for (int r = 0; r < R; r++) for (int j = 0; j < NA; j++) { const int a = ((r & 1 ? NA - 1 - j : j) + r / 2 + seed) % NA; once(all, A[a].f, passes, z); if (z[0] < best[a][0]) memcpy(best[a], z, sizeof z); }
        for (int a = 0; a < NA; a++) printf("%s\t%s\t%.2f\t%.2f\t%.3f\t%.2f\n", v[i], A[a].n, best[a][0], best[a][1], best[a][2], best[a][3]);
    }
    return 0;
}
