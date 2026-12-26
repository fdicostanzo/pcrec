/* carettime driver: three artifacts of ONE pattern: ta (today), tb (the same C under another name: the null arm), nw (the one-pass search).
 *   x count            stdin: "CALL PATH" lines. One line each: arm answers and instructions of ONE pass; stops nothing on a difference, says it
 *   x time ROUND REPS NS   stdin the same. Medians of REPS samples per arm (the order of the arms turns), one untimed pass before each sample
 * CALL: A find-all | S one search from 0 | M one match-here at position 1.
 * count columns: call path bytes matches consumed rc_ta rc_nw same ins_ta ins_nw
 * time columns:  round call path arm flags cycles instructions branch-misses ns     flags: 1 an answer moved, 2 the counters were shared */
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
typedef ptrdiff_t M(const rx_ctx *);
extern F tb_search, nw_search;
extern M tb_match, nw_match;
static const struct { const char *n; F *f; M *m; } T[3] = { { "today", ta_search, ta_match }, { "twin", tb_search, tb_match }, { "new", nw_search, nw_match } };
typedef struct { unsigned long h; long m; int rc; size_t end; } R;
static unsigned char *s; static size_t n;
static __attribute__((noinline)) R pass(int j, char call)
{
    static ptrdiff_t c[TA_NCAPS + 1][2]; R r = { 1469598103934665603ul, 0, 0, 0 };
    if (call == 'M') { rx_ctx x = { .subject = s, .len = n, .pos = 1 }; ptrdiff_t g = T[j].m(&x); r.rc = g < -1 ? (int)g : 0; r.m = g >= 0; r.h ^= (unsigned long)g; r.end = g > 0 ? (size_t)g : 0; return r; }
    for (size_t pos = 0; pos <= n;) {
        int g = T[j].f(s, n, pos, c); if (g <= 0) { r.rc = g; break; }
        r.m++; for (int k = 0; k < TA_NCAPS; k++) { r.h = (r.h ^ (unsigned long)c[k][0]) * 1099511628211ul; r.h = (r.h ^ (unsigned long)c[k][1]) * 1099511628211ul; }
        r.end = (size_t)c[0][1]; if (call == 'S') break;
        pos = c[0][1] > c[0][0] ? (size_t)c[0][1] : ta_next_pos(s, n, (size_t)c[0][0]);
    }
    return r;
}
static int pe(uint64_t c, int g)
{
    struct perf_event_attr a = { 0 }; a.type = PERF_TYPE_HARDWARE; a.size = sizeof a; a.config = c; a.disabled = g < 0; a.exclude_kernel = 1; a.exclude_hv = 1;
    a.read_format = PERF_FORMAT_TOTAL_TIME_ENABLED | PERF_FORMAT_TOTAL_TIME_RUNNING; return (int)syscall(SYS_perf_event_open, &a, 0, -1, g, 0);
}
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return (double)t.tv_sec * 1e9 + (double)t.tv_nsec; }
static int cmp(const void *a, const void *b) { double x = *(const double *)a, y = *(const double *)b; return (x > y) - (x < y); }
static double med(double *v, int k) { qsort(v, (size_t)k, sizeof *v, cmp); return k & 1 ? v[k / 2] : (v[k / 2 - 1] + v[k / 2]) / 2; }
static int fd[3];
static double sample(int j, char call, long k, unsigned long want, double *o)   /* o: cycles, instructions, branch misses of one pass; returns ns */
{
    int bad = 0; uint64_t x[3]; ioctl(fd[0], PERF_EVENT_IOC_RESET, PERF_IOC_FLAG_GROUP); double z = now(); ioctl(fd[0], PERF_EVENT_IOC_ENABLE, PERF_IOC_FLAG_GROUP);
    for (long i = 0; i < k; i++) bad |= pass(j, call).h != want;
    ioctl(fd[0], PERF_EVENT_IOC_DISABLE, PERF_IOC_FLAG_GROUP); z = now() - z;
    for (int q = 0; q < 3; q++) { if (read(fd[q], x, 24) != 24) exit(6); if (x[1] != x[2]) bad |= 2; o[q] = (double)x[0] / (double)k; }
    o[3] = bad; return z / (double)k;
}
int main(int ac, char **v)
{
    char call, path[4096]; int timing = ac > 4 && !strcmp(v[1], "time"), reps = timing ? atoi(v[3]) : 0; double ns = timing ? atof(v[4]) : 0;
    fd[0] = pe(PERF_COUNT_HW_CPU_CYCLES, -1); fd[1] = pe(PERF_COUNT_HW_INSTRUCTIONS, fd[0]); fd[2] = pe(PERF_COUNT_HW_BRANCH_MISSES, fd[0]); if (fd[0] < 0 || fd[1] < 0 || fd[2] < 0) return 7;
    while (scanf(" %c %4095s", &call, path) == 2) {
        FILE *f = fopen(path, "rb"); if (!f) return 8; fseek(f, 0, SEEK_END); n = (size_t)ftell(f); rewind(f); s = malloc(n + 1); if (fread(s, 1, n, f) != n) return 9; fclose(f);
        R r[3]; double o[4]; for (int j = 0; j < 3; j++) r[j] = pass(j, call);
        int same = r[0].h == r[1].h && r[0].h == r[2].h && r[0].rc == r[1].rc && r[0].rc == r[2].rc && r[0].m == r[2].m;
        if (!timing) {
            double i[3]; for (int j = 0; j < 3; j += 2) { sample(j, call, 1, r[j].h, o); i[j] = o[1]; }
            printf("%c\t%s\t%zu\t%ld\t%zu\t%d\t%d\t%d\t%.0f\t%.0f\n", call, path, n, r[0].m, r[0].end, r[0].rc, r[2].rc, same, i[0], i[2]);
        } else {
            long k[3]; int bad[3] = { 0 }; double *S = malloc(sizeof(double) * 12 * (size_t)reps);
            for (int j = 0; j < 3; j++) { double z = now(); pass(j, call); z = now() - z; k[j] = z >= ns ? 1 : (long)(ns / z) + 1; if (k[j] > 4) { z = now(); for (long i = 0; i < k[j]; i++) pass(j, call); z = (now() - z) / (double)k[j]; k[j] = z >= ns ? 1 : (long)(ns / z) + 1; } }
            int full = reps; if (k[0] == 1) { double z = now(); pass(0, call); if (now() - z > 2e7 && reps > 3) reps = 3; }   /* a pass over 20 ms: three samples */
            for (int q = 0; q < reps; q++) for (int a = 0; a < 3; a++) {
                int j = ((q & 1 ? 2 - a : a) + q / 2 + atoi(v[2])) % 3; pass(j, call); double z = sample(j, call, k[j], r[j].h, o); bad[j] |= (int)o[3];
                for (int w = 0; w < 3; w++) S[(j * 4 + w) * reps + q] = o[w]; S[(j * 4 + 3) * reps + q] = z;
            }
            for (int j = 0; j < 3; j++) { double y[4]; for (int w = 0; w < 4; w++) y[w] = med(S + (j * 4 + w) * reps, reps);
                printf("%s\t%c\t%s\t%s\t%d\t%.1f\t%.1f\t%.2f\t%.1f\n", v[2], call, strrchr(path, '/') + 1, T[j].n, bad[j] | !same, y[0], y[1], y[2], y[3]); }
            free(S); reps = full;
        }
        fflush(stdout); free(s);
    }
    return 0;
}
