/* wordcause: what the processor counts a byte.  pmu FILE ROUNDS EVENT..  (raw event numbers, hex, four at a time beside cycles); arms.h as drv.c's. Prints: arm, cycles, each event, a byte */
#define _GNU_SOURCE
#include <linux/perf_event.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/syscall.h>
#include <unistd.h>
typedef ptrdiff_t sp[2]; typedef int F(const unsigned char *, size_t, size_t, sp *);
#define X(a) extern F a##_search;
#include "arms.h"
#undef X
#define X(a) { #a, a##_search },
static const struct { const char *n; F *f; } A[] = {
#include "arms.h"
};
enum { NA = sizeof A / sizeof *A };
static unsigned char *S[65536]; static size_t N[65536], all; static int ns; static volatile long sink;
static int ev(uint64_t c, int type, int lead)
{
    struct perf_event_attr a = { 0 }; a.size = sizeof a; a.type = type; a.config = c; a.exclude_kernel = a.exclude_hv = 1; a.read_format = PERF_FORMAT_GROUP;
    int fd = (int)syscall(SYS_perf_event_open, &a, 0, -1, lead, 0); if (fd < 0) { perror("perf_event_open"); exit(7); } return fd;
}
static __attribute__((noinline, aligned(64))) void pass(F *f) { sp o[300]; for (int i = 0; i < ns; i++) if (f(S[i], N[i], 0, o) > 0) sink += o[0][1]; }
int main(int ac, char **v)
{
    FILE *f = fopen(v[1], "rb"); uint32_t k; while (fread(&k, 4, 1, f) == 1) { S[ns] = malloc(k); if (fread(S[ns], 1, k, f) != k) return 8; N[ns++] = k; all += k; }
    int rounds = atoi(v[2]), ne = ac - 3; static double best[NA][64], cyc[NA];
    for (int g = 0; g < ne; g += 4) {
        int n = ne - g < 4 ? ne - g : 4, lead = ev(PERF_COUNT_HW_CPU_CYCLES, PERF_TYPE_HARDWARE, -1), fds[4]; uint64_t x[7], y[7]; double low[NA]; for (int a = 0; a < NA; a++) low[a] = 1e300;
        for (int i = 0; i < n; i++) fds[i] = ev(strtoull(v[3 + g + i], 0, 16), PERF_TYPE_RAW, lead);
        for (int r = 0; r < rounds; r++) for (int a = 0; a < NA; a++) {
            pass(A[a].f); if (read(lead, x, sizeof x) < 0) return 6; pass(A[a].f); if (read(lead, y, sizeof y) < 0) return 6;
            double c = (double)(y[1] - x[1]); if (c < low[a]) { low[a] = c; cyc[a] = c / (double)all; for (int i = 0; i < n; i++) best[a][g + i] = (double)(y[2 + i] - x[2 + i]) / (double)all; }
        }
        for (int i = 0; i < n; i++) close(fds[i]); close(lead);
    }
    for (int a = 0; a < NA; a++) { printf("%s\t%.3f", A[a].n, cyc[a]); for (int i = 0; i < ne; i++) printf("\t%.4f", best[a][i]); puts(""); }
    return 0;
}
