/* jitsteps: the arms of one pattern (arms.h: X(prefix) ..) and PCRE2's JIT, checked and timed by ONE program.
 *   x check FLAGS PATTERNHEX EVERY  NAME FILE ..          every group of every arm against the libpcre2 interpreter (EVERY 1: from every start)
 *   x time  FLAGS PATTERNHEX SEED ROUNDS NS  NAME FILE .. NAME matches arm ns cycles instructions jumps wrong : one unit, the round with the fewest cycles
 * A unit: find all matches by _search and add up the ends (a text of one record: one call that matches, one that does not only if bytes are left;
 * a NAME beginning with 1: one search from 0). FLAGS: m multiline, - none. */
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
typedef ptrdiff_t sp[2];
typedef int S(const unsigned char *, size_t, size_t, sp *);
#define X(a) extern S a##_search;
#include "arms.h"
#undef X
static pcre2_code *re, *rn; static pcre2_match_data *md, *mj, *mn; static pcre2_match_context *mc; static uint32_t ng; static int all;
static __attribute__((noinline)) int ji_search(const unsigned char *s, size_t n, size_t f, sp *o)
{   /* the JIT leaves its groups in its own vector, where a caller reads them; only the check copies them all */
    int r = pcre2_jit_match(re, s, n, f, 0, mj, mc);
    if (r < 0) return r == PCRE2_ERROR_NOMATCH ? 0 : -9;
    PCRE2_SIZE *v = pcre2_get_ovector_pointer(mj); o[0][0] = (ptrdiff_t)v[0]; o[0][1] = (ptrdiff_t)v[1];
    if (all) for (uint32_t g = 1; g <= ng; g++) for (int e = 0; e < 2; e++) o[g][e] = (int)g < r ? (ptrdiff_t)v[2 * g + e] : -1;
    return 1;
}
static __attribute__((noinline)) int jn_search(const unsigned char *s, size_t n, size_t f, sp *o)
{   /* the pattern compiled with no groups */
    int r = pcre2_jit_match(rn, s, n, f, 0, mn, mc);
    if (r < 0) return r == PCRE2_ERROR_NOMATCH ? 0 : -9;
    PCRE2_SIZE *v = pcre2_get_ovector_pointer(mn); o[0][0] = (ptrdiff_t)v[0]; o[0][1] = (ptrdiff_t)v[1]; return 1;
}
#define X(a) { #a, a##_search },
static const struct { const char *n; S *s; } A[] = {
#include "arms.h"
    { "ji", ji_search }, { "jn", jn_search } };
#undef X
enum { NA = sizeof A / sizeof *A, NC = 64, NE = 4 };
static __attribute__((noinline, aligned(64))) long all_of(S *f, const unsigned char *s, size_t n, long k)
{ long h = 0; sp o[NC]; while (k--) for (size_t p = 0; p <= n && f(s, n, p, o) > 0; p = (size_t)o[0][1] + (o[0][1] == o[0][0])) h += o[0][1] + 1; return h; }
static __attribute__((noinline, aligned(64))) long one_of(S *f, const unsigned char *s, size_t n, long k)
{ long h = 0; sp o[NC]; while (k--) if (f(s, n, 0, o) > 0) h += o[0][1] + 1; return h; }
static long check(const char *t, const unsigned char *s, size_t n, int every)
{
    PCRE2_SIZE *v = pcre2_get_ovector_pointer(md); long m = 0; int adv = 0;
    for (size_t p = 0; p <= n; ) {
        int r = pcre2_match(re, s, n, p, PCRE2_NO_JIT, md, NULL); if (r < 0 && r != PCRE2_ERROR_NOMATCH) { printf("BAD libpcre2 gives up %d\n", r); exit(4); }
        for (int a = 0; a < NA; a++) {
            sp o[NC]; int q = A[a].s(s, n, p, o); if ((q > 0) != (r > 0) || q < 0) { printf("BAD %s %s at %zu: %d, libpcre2 %d\n", A[a].n, t, p, q, r); exit(3); }
            uint32_t top = !strcmp(A[a].n, "Znc") || !strcmp(A[a].n, "Zc0") || !strcmp(A[a].n, "Zss") || !strcmp(A[a].n, "jn") ? 0 : ng;
            if (r > 0) for (uint32_t g = 0; g <= top; g++) if (o[g][0] != (ptrdiff_t)v[2 * g] || o[g][1] != (ptrdiff_t)v[2 * g + 1]) {
                printf("BAD %s %s at %zu group %u: %td..%td, libpcre2 %td..%td\n", A[a].n, t, p, g, o[g][0], o[g][1], (ptrdiff_t)v[2 * g], (ptrdiff_t)v[2 * g + 1]); exit(3); }
        }
        m += r > 0; adv++;
        if (every) p++; else if (r <= 0) break; else p = v[1] + (v[1] == v[0]);
    }
    return every ? adv : m;
}
static int fd[NE];
static void counters(void)
{
    const uint64_t cfg[NE] = { PERF_COUNT_HW_CPU_CYCLES, PERF_COUNT_HW_INSTRUCTIONS, 0xc4, PERF_COUNT_HW_BRANCH_MISSES };
    for (int i = 0; i < NE; i++) { struct perf_event_attr a = { 0 }; a.size = sizeof a; a.type = i == 2 ? PERF_TYPE_RAW : PERF_TYPE_HARDWARE; a.config = cfg[i]; a.exclude_kernel = 1; a.exclude_hv = 1; a.read_format = PERF_FORMAT_GROUP;
        if ((fd[i] = (int)syscall(SYS_perf_event_open, &a, 0, -1, i ? fd[0] : -1, 0)) < 0) { perror("perf_event_open"); exit(7); } }
}
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return (double)t.tv_sec * 1e9 + (double)t.tv_nsec; }
static volatile long sink;
static void once(int one, int a, const unsigned char *s, size_t n, long r, double *v)
{
    uint64_t x[1 + NE], y[1 + NE]; if (read(fd[0], x, sizeof x) != sizeof x) exit(6);
    double t = now(); sink += (one ? one_of : all_of)(A[a].s, s, n, r); t = now() - t;
    if (read(fd[0], y, sizeof y) != sizeof y) exit(6);
    v[0] = t / (double)r; for (int i = 0; i < NE; i++) v[1 + i] = (double)(y[1 + i] - x[1 + i]) / (double)r;
}
int main(int ac, char **v)
{
    int chk = !strcmp(v[1], "check"), i = chk ? 5 : 7; unsigned char pat[8192]; size_t pn = strlen(v[3]) / 2;
    for (size_t k = 0; k < pn; k++) { unsigned b; sscanf(v[3] + 2 * k, "%2x", &b); pat[k] = (unsigned char)b; }
    int er; PCRE2_SIZE eo; if (!(re = pcre2_compile(pat, pn, strchr(v[2], 'm') ? PCRE2_MULTILINE : 0, &er, &eo, NULL)) || pcre2_jit_compile(re, PCRE2_JIT_COMPLETE)) { printf("BAD compile\n"); return 5; }
    if (!(rn = pcre2_compile(pat, pn, (strchr(v[2], 'm') ? PCRE2_MULTILINE : 0) | PCRE2_NO_AUTO_CAPTURE, &er, &eo, NULL)) || pcre2_jit_compile(rn, PCRE2_JIT_COMPLETE)) return 5;
    mn = pcre2_match_data_create_from_pattern(rn, NULL);
    md = pcre2_match_data_create_from_pattern(re, NULL); mj = pcre2_match_data_create_from_pattern(re, NULL); mc = pcre2_match_context_create(NULL);
    pcre2_jit_stack_assign(mc, NULL, pcre2_jit_stack_create(65536, 8 << 20, NULL)); pcre2_pattern_info(re, PCRE2_INFO_CAPTURECOUNT, &ng); all = chk;
    if (!chk) counters();
    for (; i + 1 < ac; i += 2) {
        static unsigned char buf[1 << 20]; FILE *f = fopen(v[i + 1], "rb"); if (!f) return 8; size_t n = fread(buf, 1, sizeof buf, f); fclose(f);
        unsigned char *s = malloc(n + 1); memcpy(s, buf, n); int one = *v[i] == '1';
        if (chk) printf("%s %ld; ", v[i], check(v[i], s, n, atoi(v[4])));
        else {
            int seed = atoi(v[4]), R = atoi(v[5]); double T = atof(v[6]), z[1 + NE], best[NA][1 + NE]; long rp[NA];
            for (int a = 0; a < NA; a++) for (best[a][1] = 1e300, rp[a] = 1;;) { once(one, a, s, n, rp[a], z); double t = z[0] * (double)rp[a]; if (t >= T * .8) break; rp[a] = t < T / 10 ? rp[a] * 8 : (long)((double)rp[a] * T / t) + 1; }
            for (int r = 0; r < R; r++) for (int j = 0; j < NA; j++) { int a = ((r & 1 ? NA - 1 - j : j) + r / 2 + seed) % NA; once(one, a, s, n, rp[a], z); if (z[1] < best[a][1]) memcpy(best[a], z, sizeof z); }
            long m = 0; { sp o[NC]; for (size_t p = 0; p <= n && A[0].s(s, n, p, o) > 0; p = (size_t)o[0][1] + (o[0][1] == o[0][0])) { m++; if (one) break; } }
            for (int a = 0; a < NA; a++) { printf("%s\t%ld\t%zu\t%s", v[i], m, n, A[a].n); for (int q = 0; q < 1 + NE; q++) printf("\t%.3f", best[a][q]); puts(""); }
        }
        fflush(stdout); free(s);
    }
    return 0;
}
