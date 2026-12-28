/* r66why driver: N artifacts of ONE pattern (arms.h: the list A(prefix) ..).
 *   x count             stdin: text paths. One line an arm: answer hash equal to the first arm's, matches, instructions of one pass
 *   x time ROUND REPS NS    medians of REPS samples an arm, the arms' order turning; columns: round text arm bad cycles instructions misses ns (one pass)
 *   x pmc HEX,HEX,..    raw user-mode events, four at a time with cycles: text arm event count-a-pass
 * a pass = find-all over the whole text, one PREFIX_search a match. */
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
#include "ta.h"
typedef int F(const unsigned char *, size_t, size_t, ptrdiff_t (*)[2]);
#define A(x) extern F x##_search;
#include "arms.h"
#undef A
#define A(x) { #x, x##_search },
static const struct { const char *n; F *f; } T[] = {
#include "arms.h"
};
#undef A
enum { N = sizeof T / sizeof *T };
static unsigned char *s; static size_t n; static long mt; static int rc;
static __attribute__((noinline)) unsigned long pass(F *f)
{
    static ptrdiff_t c[TA_NCAPS + 1][2]; unsigned long h = 1469598103934665603ul; mt = 0; rc = 0;
    for (size_t pos = 0; pos <= n;) {
        int g = f(s, n, pos, c); if (g <= 0) { rc = g; break; }
        mt++; for (int k = 0; k < TA_NCAPS; k++) { h = (h ^ (unsigned long)c[k][0]) * 1099511628211ul; h = (h ^ (unsigned long)c[k][1]) * 1099511628211ul; }
        pos = c[0][1] > c[0][0] ? (size_t)c[0][1] : ta_next_pos(s, n, (size_t)c[0][0]);
    }
    return h;
}
static int pe(uint32_t ty, uint64_t c, int g)
{
    struct perf_event_attr a = { 0 }; a.type = ty; a.size = sizeof a; a.config = c; a.disabled = g < 0; a.exclude_kernel = 1; a.exclude_hv = 1;
    a.read_format = PERF_FORMAT_TOTAL_TIME_ENABLED | PERF_FORMAT_TOTAL_TIME_RUNNING; int f = (int)syscall(SYS_perf_event_open, &a, 0, -1, g, 0); if (f < 0) { perror("perf_event_open"); exit(7); } return f;
}
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return (double)t.tv_sec * 1e9 + (double)t.tv_nsec; }
static int cmp(const void *a, const void *b) { double x = *(const double *)a, y = *(const double *)b; return (x > y) - (x < y); }
static double med(double *v, int k) { qsort(v, (size_t)k, sizeof *v, cmp); return k & 1 ? v[k / 2] : (v[k / 2 - 1] + v[k / 2]) / 2; }
static int fd[8], nf;
static int sample(int j, long k, unsigned long want, double *o)
{
    int bad = 0; uint64_t x[3]; ioctl(fd[0], PERF_EVENT_IOC_RESET, PERF_IOC_FLAG_GROUP); double z = now(); ioctl(fd[0], PERF_EVENT_IOC_ENABLE, PERF_IOC_FLAG_GROUP);
    for (long i = 0; i < k; i++) bad |= pass(T[j].f) != want;
    ioctl(fd[0], PERF_EVENT_IOC_DISABLE, PERF_IOC_FLAG_GROUP); z = now() - z;
    for (int q = 0; q < nf; q++) { if (read(fd[q], x, 24) != 24) exit(6); if (x[1] != x[2]) bad |= 2; o[q] = (double)x[0] / (double)k; }
    o[nf] = z / (double)k; return bad;
}
int main(int ac, char **v)
{
    char path[4096]; int timing = ac > 4 && !strcmp(v[1], "time"), pmc = ac > 2 && !strcmp(v[1], "pmc");
    fd[0] = pe(PERF_TYPE_HARDWARE, PERF_COUNT_HW_CPU_CYCLES, -1); nf = 1;
    if (!pmc) { fd[1] = pe(PERF_TYPE_HARDWARE, PERF_COUNT_HW_INSTRUCTIONS, fd[0]); fd[2] = pe(PERF_TYPE_HARDWARE, PERF_COUNT_HW_BRANCH_MISSES, fd[0]); nf = 3; }
    while (scanf(" %4095s", path) == 1) {
        FILE *f = fopen(path, "rb"); if (!f) return 8; fseek(f, 0, SEEK_END); n = (size_t)ftell(f); rewind(f); s = malloc(n + 1); if (fread(s, 1, n, f) != n) return 9; fclose(f);
        const char *nm = strrchr(path, '/') + 1; double o[8]; unsigned long w = pass(T[0].f);
        if (pmc) {
            char l[1000]; strcpy(l, v[2]); char *p = strtok(l, ",");
            while (p) {
                char *e[4]; int m = 0; while (p && m < 4) { e[m++] = p; p = strtok(NULL, ","); }
                for (int q = 0; q < m; q++) fd[nf++] = pe(PERF_TYPE_RAW, strtoul(e[q], NULL, 16), fd[0]);
                for (int j = 0; j < N; j++) { sample(j, 20, w, o); int b = sample(j, 40, w, o); for (int q = 0; q <= m; q++) printf("%s\t%s\t%s\t%d\t%.1f\n", nm, T[j].n, q ? e[q - 1] : "cycles", b, o[q]); }
                while (nf > 1) close(fd[--nf]);
            }
        } else if (!timing) {
            for (int j = 0; j < N; j++) { int ok = pass(T[j].f) == w; long m = mt; sample(j, 1, w, o); printf("%s\t%s\t%s\t%d\t%ld\t%.0f\n", nm, T[j].n, ok ? "same" : "WRONG", rc, m, o[1]); }
        } else {
            int reps = atoi(v[3]), off = atoi(v[2]); double ns = atof(v[4]); long k[N]; int bad[N]; static double S[N][4][64];
            for (int j = 0; j < N; j++) { bad[j] = 0; double z = now(); for (int i = 0; i < 3; i++) pass(T[j].f); z = (now() - z) / 3; k[j] = z >= ns ? 1 : (long)(ns / z) + 1; }
            for (int q = 0; q < reps; q++) for (int a = 0; a < N; a++) {
                int j = ((q & 1 ? N - 1 - a : a) + q * 3 + off) % N; pass(T[j].f); bad[j] |= sample(j, k[j], w, o); for (int c = 0; c < 4; c++) S[j][c][q] = o[c];
            }
            for (int j = 0; j < N; j++) printf("%s\t%s\t%s\t%d\t%.1f\t%.1f\t%.2f\t%.1f\n", v[2], nm, T[j].n, bad[j], med(S[j][0], reps), med(S[j][1], reps), med(S[j][2], reps), med(S[j][3], reps));
        }
        fflush(stdout); free(s);
    }
    return 0;
}
