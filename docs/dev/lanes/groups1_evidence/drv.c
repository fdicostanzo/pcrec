#define _GNU_SOURCE
#define PCRE2_CODE_UNIT_WIDTH 8
#include <pcre2.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include <time.h>
#include "today.h"
#include "dfa.h"
#include "nc.h"
#include "again.h"
#define MG 64
#define K 5
static pcre2_code *re; static pcre2_match_data *md; static pcre2_match_context *mc; static uint32_t ng;
typedef ptrdiff_t sp[2];
static int jit(const unsigned char *s, size_t n, size_t f, sp *o)
{
    int r = pcre2_jit_match(re, s, n, f, 0, md, mc);
    if (r < 0) return r == PCRE2_ERROR_NOMATCH ? 0 : -9;
    PCRE2_SIZE *v = pcre2_get_ovector_pointer(md);
    o[0][0] = (ptrdiff_t)v[0]; o[0][1] = (ptrdiff_t)v[1];
    return 1;
}
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec * 1e9 + t.tv_nsec; }
static volatile long sink;
/* one unit of work: every match of the text (one call where the text holds no match) */
#define UNIT(NAME, CALL) static long NAME(const unsigned char *s, size_t n, long reps) { long h = 0; sp o[MG]; for (long k = 0; k < reps; k++) { size_t f = 0; for (;;) { int r = CALL(s, n, f, o); if (r <= 0) break; h += o[0][1] + 1; f = (size_t)o[0][1] + (o[0][1] == o[0][0]); if (f > n) break; } } return h; }
UNIT(u_today, today_search) UNIT(u_dfa, dfa_search) UNIT(u_nc, nc_search) UNIT(u_jit, jit) UNIT(u_again, again_search)
static long (*const U[K])(const unsigned char *, size_t, long) = { u_today, u_dfa, u_nc, u_jit, u_again };
static int check(const unsigned char *s, size_t n, const char *t)
{
    size_t f = 0; int c = 0;
    for (;;) {
        sp a[MG], b[MG], x[MG], j[MG];
        int w = today_search(s, n, f, a), q = dfa_search(s, n, f, b), z = nc_search(s, n, f, x), r = jit(s, n, f, j);
        if ((q > 0) != (r > 0) || (w > 0) != (r > 0) || (z > 0) != (r > 0) || q < 0 || w < 0 || z < 0 || r < 0) { printf("BAD %s rc today %d dfa %d nc %d jit %d\n", t, w, q, z, r); exit(3); }
        if (r <= 0) return c;
        c++;
        PCRE2_SIZE *v = pcre2_get_ovector_pointer(md);
        for (uint32_t g = 0; g <= ng; g++) for (int e = 0; e < 2; e++)
            if (a[g][e] != (ptrdiff_t)v[2 * g + e] || b[g][e] != (ptrdiff_t)v[2 * g + e]) { printf("BAD %s group %u\n", t, g); exit(3); }
        if (x[0][0] != (ptrdiff_t)v[0] || x[0][1] != (ptrdiff_t)v[1]) { printf("BAD %s nc\n", t); exit(3); }
        f = v[1] + (v[1] == v[0]);
        if (f > n) return c;
    }
}
int main(int c, char **v)
{   /* pattern rounds textname file ... */
    int er; PCRE2_SIZE eo;
    re = pcre2_compile((PCRE2_SPTR)v[1], PCRE2_ZERO_TERMINATED, 0, &er, &eo, 0);
    if (!re) return 4;
    if (pcre2_jit_compile(re, PCRE2_JIT_COMPLETE)) return 5;
    md = pcre2_match_data_create_from_pattern(re, 0); mc = pcre2_match_context_create(0);
    pcre2_jit_stack_assign(mc, 0, pcre2_jit_stack_create(65536, 8 << 20, 0));
    pcre2_pattern_info(re, PCRE2_INFO_CAPTURECOUNT, &ng);
    const int R = atoi(v[2]);
    for (int i = 3; i + 1 < c; i += 2) {
        static unsigned char buf[9000];
        FILE *F = fopen(v[i + 1], "rb"); size_t n = fread(buf, 1, 8999, F); fclose(F);
        unsigned char *s = malloc(n + 1); memcpy(s, buf, n);
        const int m = check(s, n, v[i]);
        long rp[K];
        for (int a = 0; a < K; a++) for (rp[a] = 1;;) {
            double t = now(); sink += U[a](s, n, rp[a]); t = now() - t;
            if (t > 400e3 || !R) break;
            rp[a] = t < 40e3 ? rp[a] * 8 : (long)(rp[a] * 450e3 / t) + 1;
        }
        for (int r = 0; r < R; r++) for (int k = 0; k < K; k++) {
            int a = (k + r) % K; double t = now(); sink += U[a](s, n, rp[a]); t = now() - t;
            printf("%s\t%d\t%d\t%.3f\n", v[i], m, a, t / rp[a]);
        }
        if (!R) printf("%s ok matches %d\n", v[i], m);
        free(s);
    }
    return 0;
}
