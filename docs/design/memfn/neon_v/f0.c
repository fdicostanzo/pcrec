/* neonvd2 MEAS-2 re-run: per-call probe with BOTH arms built the same way.
 * Build:  gcc-16 -O2 -march=armv8-a -DARM_INL=1 -DHARN=1 -o f0_i1 f0.c     (both arms always_inline, rev-1 harness)
 *         gcc-16 -O2 -march=armv8-a -DARM_INL=0 -DHARN=1 -o f0_n1 f0.c     (both arms noinline)
 *         HARN=2: the r209 critic's harness shape (asm "r"(c) with a "memory" clobber)
 * Run:    ./f0_xx REGIME   (pass | uniform | fail0 | random)
 * Arms:   scalar = pcrec's own __body text (bodies_hex.h hex_31 / hex_1000, extracted by extract.py)
 *         neon1  = neon_v.md rev 1 §3.3 text (tables loaded inside __<s>_b)
 *         neon2  = neon_v.md rev 2 §3.3 text (SOUND-1: the two table vectors hoisted into __<s>)
 *         kern   = rev 1's bench kernel (kern.h bm_ok, non-static bit table), for comparison with run1.tsv
 * Output: set K arm median_ns min_ns  (median of 7 x 20 ms) */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include "kern.h"
#include "tables.h"
#include "bodies_hex.h"

#if ARM_INL
#define ARM static inline __attribute__((always_inline))
#else
#define ARM static __attribute__((noinline))
#endif

/* rev 1 §3.3 */
static inline __attribute__((always_inline)) int r1_b(const unsigned char *p)
{
    static const unsigned char m[32] = { 0, 0, 0, 0, 0, 0, 255, 3, 0, 0, 0, 0, 126, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0 };
    static const unsigned char b[16] = { 1, 2, 4, 8, 16, 32, 64, 128, 1, 2, 4, 8, 16, 32, 64, 128 };
    const uint8x16_t x = vld1q_u8(p);
    const uint8x16x2_t t = { { vld1q_u8(m), vld1q_u8(m + 16) } };
    const uint8x16_t y = vqtbl2q_u8(t, vshrq_n_u8(x, 3));
    const uint8x16_t z = vqtbl1q_u8(vld1q_u8(b), vandq_u8(x, vdupq_n_u8(7)));
    return vminvq_u8(vtstq_u8(y, z)) == 255;
}
#define R1(K) static inline __attribute__((always_inline)) int r1_##K(const unsigned char *s, size_t c) { \
    const unsigned char *p = s + c; size_t i = 0; \
    for (; i + 16 < K; i += 16) if (!r1_b(p + i)) return 0; \
    return r1_b(p + (K - 16)); }
R1(31) R1(1000)

/* rev 2 §3.3 (SOUND-1 hoist) */
static inline __attribute__((always_inline)) int r2_b(const unsigned char *p, uint8x16x2_t t, uint8x16_t b)
{
    const uint8x16_t x = vld1q_u8(p);
    const uint8x16_t y = vqtbl2q_u8(t, vshrq_n_u8(x, 3));
    const uint8x16_t z = vqtbl1q_u8(b, vandq_u8(x, vdupq_n_u8(7)));
    return vminvq_u8(vtstq_u8(y, z)) == 255;
}
#define R2(K) static inline __attribute__((always_inline)) int r2_##K(const unsigned char *s, size_t c) { \
    static const unsigned char m[32] = { 0, 0, 0, 0, 0, 0, 255, 3, 0, 0, 0, 0, 126, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0 }; \
    static const unsigned char bb[16] = { 1, 2, 4, 8, 16, 32, 64, 128, 1, 2, 4, 8, 16, 32, 64, 128 }; \
    const uint8x16x2_t t = { { vld1q_u8(m), vld1q_u8(m + 16) } }; const uint8x16_t b = vld1q_u8(bb); \
    const unsigned char *p = s + c; size_t i = 0; \
    for (; i + 16 < K; i += 16) if (!r2_b(p + i, t, b)) return 0; \
    return r2_b(p + (K - 16), t, b); }
R2(31) R2(1000)

/* rev 1 bench kernel */
#define KN(K) static inline __attribute__((always_inline)) int kn_##K(const unsigned char *s, size_t c) { \
    const unsigned char *p = s + c; const uint8x16x2_t bm = {{vld1q_u8(hex_bm), vld1q_u8(hex_bm + 16)}}; size_t i = 0; \
    for (; i + 16 < K; i += 16) if (!ALL_MINV(bm_ok(p + i, bm))) return 0; \
    return ALL_MINV(bm_ok(p + (K - 16), bm)); }
KN(31) KN(1000)

/* the arms, every one wrapped the SAME way (ARM) */
ARM int a_scalar_31(const unsigned char *s, size_t c) { return hex_31(s, c); }
ARM int a_neon1_31(const unsigned char *s, size_t c) { return r1_31(s, c); }
ARM int a_neon2_31(const unsigned char *s, size_t c) { return r2_31(s, c); }
ARM int a_kern_31(const unsigned char *s, size_t c) { return kn_31(s, c); }
ARM int a_scalar_1000(const unsigned char *s, size_t c) { return hex_1000(s, c); }
ARM int a_neon1_1000(const unsigned char *s, size_t c) { return r1_1000(s, c); }
ARM int a_neon2_1000(const unsigned char *s, size_t c) { return r2_1000(s, c); }
ARM int a_kern_1000(const unsigned char *s, size_t c) { return kn_1000(s, c); }

#define NPOS 4096
static unsigned char *buf;
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC_RAW, &t); return t.tv_sec * 1e9 + t.tv_nsec; }
static int cmpd(const void *a, const void *b) { double x = *(const double *)a, y = *(const double *)b; return x < y ? -1 : x > y; }

#if HARN == 1
#define OPAQUE(c) __asm__ volatile("" : "+r"(c))
#else
#define OPAQUE(c) __asm__ volatile("" :: "r"(c) : "memory")
#endif

#define RUN(K, arm) do { double r[7]; long sink = 0; \
    for (int rep = 0; rep < 7; rep++) { long it = 0; double t0 = now(), t1; \
        do { for (size_t c = 0; c < NPOS; c++) { OPAQUE(c); sink += a_##arm##_##K(buf, c); } it += NPOS; t1 = now(); } while (t1 - t0 < 2e7); \
        r[rep] = (t1 - t0) / it; } \
    qsort(r, 7, sizeof r[0], cmpd); \
    printf("hex\t%d\t%s\t%.3f\t%.3f\t%ld\n", K, #arm, r[3], r[0], sink & 1); } while (0)

#define CHK(K, arm) for (size_t c = 0; c < NPOS; c++) if (a_##arm##_##K(buf, c) != a_scalar_##K(buf, c)) { printf("MISMATCH %s K=%d c=%zu\n", #arm, K, c); return 1; }

static void fill(const char *rg, unsigned K)
{
    const char *H = "0123456789abcdef";
    srand(42);
    for (size_t i = 0; i < NPOS + 2048; i++) buf[i] = (unsigned char)H[rand() % 16];
    if (!strcmp(rg, "fail0")) memset(buf, 1, NPOS + 2048);  /* rev 1's fill: the first non-member byte, 0x01 */
    if (!strcmp(rg, "uniform")) for (size_t i = 0; i < NPOS + 2048; i += K) buf[i] = 1;
    if (!strcmp(rg, "random")) for (size_t i = 0; i < NPOS + 2048; i++) buf[i] = (unsigned char)(rand() & 255);
}

int main(int argc, char **argv)
{
    const char *rg = argc > 1 ? argv[1] : "pass";
    buf = malloc(NPOS + 2048);
    fill(rg, 31);
    CHK(31, neon1) CHK(31, neon2) CHK(31, kern)
    RUN(31, scalar); RUN(31, neon1); RUN(31, neon2); RUN(31, kern);
    fill(rg, 1000);
    CHK(1000, neon1) CHK(1000, neon2) CHK(1000, kern)
    RUN(1000, scalar); RUN(1000, neon1); RUN(1000, neon2); RUN(1000, kern);
    return 0;
}
