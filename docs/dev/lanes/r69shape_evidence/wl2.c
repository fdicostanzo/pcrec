/* r69shape probe (DIRECTIONAL, gcc-16 16.2 arm64 -O2 -S): the mend's gcc-arm WL loop at d = 0, hand-reduced from the
   emitted RX_MF1_WL (c0000's shape). ONE change between the two compiles: the window test TEST(c), -DTRIV gives `1` (what
   RX_MF1_WT is, `(1)`, at 270 of the 606's 280 w = d = 0 rows), else a real byte test. The bound `c + W < n` is the
   mend's stop-path test. run_rt: subject and length are runtime values (rx_search as a user calls it, and as both the
   draw's .so and --emit-main's main (argv[1], strlen) call it); run_k64: a constant length seen through inlining. */
#include <stddef.h>
#ifndef W
#define W 0
#endif
#ifdef TRIV
#define TEST(s, c) (1)
#else
#define TEST(s, c) (s[c] != 81 && s[(c) + W] != 'q')
#endif
#define STOP(x) ((x) >= 80 && (x) <= 82)
static inline __attribute__((always_inline)) size_t wl(const unsigned char *s, size_t n, size_t c)
{
    int f = 0;
    const unsigned char *p = s + c, *l = s + n;
    for (; p < l; p++) {
        if (__builtin_expect(!STOP(*p), 1)) continue;
        c = (size_t)(p - s);
        if (!(c + W < n)) break;            /* the mend's stop-path bound */
        if (TEST(s, c)) { f = 1; break; }
    }
    return f ? c : n;
}
size_t run_rt(const unsigned char *s, size_t n, size_t c) { return wl(s, n, c); }
size_t run_k64(const unsigned char *s) { return wl(s, 64, 0); }
