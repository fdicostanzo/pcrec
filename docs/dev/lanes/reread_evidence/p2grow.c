/* p2grow.c -- libpcre2's instructions for one find-all (match, depth and heap limits off), per length.
 *   p2grow PATTERN_HEX UNIT_HEX SUFFIX_HEX N...   prints for each N: interp all, interp dearest call, jit all, jit call */
#define PCRE2_CODE_UNIT_WIDTH 8
#include <linux/perf_event.h>
#include <pcre2.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/syscall.h>
#include <unistd.h>
static int fd;
static long long ins(void) { long long v = 0; if (read(fd, &v, 8) != 8) v = 0; return v; }
static size_t unhex(const char *h, unsigned char *o)
{ if (*h == '-') return 0; size_t n = strlen(h) / 2; for (size_t i = 0; i < n; i++) { unsigned v; sscanf(h + 2 * i, "%2x", &v); o[i] = (unsigned char)v; } return n; }
int main(int c, char **v)
{
    static unsigned char p[1 << 20], u[9000], x[9000];
    struct perf_event_attr a; memset(&a, 0, sizeof a);
    a.type = PERF_TYPE_HARDWARE; a.size = sizeof a; a.config = PERF_COUNT_HW_INSTRUCTIONS; a.exclude_kernel = 1; a.exclude_hv = 1;
    fd = (int)syscall(SYS_perf_event_open, &a, 0, -1, -1, 0);
    size_t np = unhex(v[1], p), nu = unhex(v[2], u), ns = unhex(v[3], x);
    int e; PCRE2_SIZE eo;
    pcre2_code *re = pcre2_compile(p, np, 0, &e, &eo, 0);
    if (!re) { printf("nocompile %d\n", e); return 1; }
    int jit = pcre2_jit_compile(re, PCRE2_JIT_COMPLETE) == 0;
    pcre2_match_context *mc = pcre2_match_context_create(0);
    pcre2_set_match_limit(mc, 0xffffffffu); pcre2_set_depth_limit(mc, 0xffffffffu); pcre2_set_heap_limit(mc, 2000000);
    pcre2_jit_stack_assign(mc, 0, pcre2_jit_stack_create(65536, 256 << 20, 0));
    pcre2_match_data *md = pcre2_match_data_create_from_pattern(re, 0);
    PCRE2_SIZE *ov = pcre2_get_ovector_pointer(md);
    for (int k = 4; k < c; k++) {
        size_t N = strtoul(v[k], 0, 10), reps = N / nu, n = reps * nu + ns;
        unsigned char *s = malloc(n + 1);
        for (size_t i = 0; i < reps; i++) memcpy(s + i * nu, u, nu);
        memcpy(s + reps * nu, x, ns);
        for (int j = 0; j < 2; j++) {
            long long all = 0, top = 0; size_t pos = 0; int r = 0; uint32_t o = j ? 0 : PCRE2_NO_JIT, z = 0;
            if (j && !jit) { printf(" - -"); continue; }
            while (pos <= n) {
                long long i0 = ins();
                r = pcre2_match(re, s, n, pos, o | z, md, mc);
                long long d = ins() - i0; all += d; if (d > top) top = d;
                if (r < 0) { if (z && r == PCRE2_ERROR_NOMATCH) { z = 0; pos++; continue; } break; }
                z = ov[1] == ov[0] ? PCRE2_NOTEMPTY_ATSTART | PCRE2_ANCHORED : 0; pos = ov[1];
            }
            printf(" %lld %lld", all, top);
            if (r != PCRE2_ERROR_NOMATCH && pos <= n) printf("(rc%d)", r);
        }
        printf(" |"); free(s);
    }
    printf("\n"); return 0;
}
