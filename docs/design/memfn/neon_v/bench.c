/* NEON V probe: scalar H64 body (pcrec's emitted text) vs NEON block forms.
 * usage: bench REGIME  (pass | fail0 | uniform)   prints set K variant ns/call (median, min of 7) */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include "kern.h"
#include "tables.h"
#include "bodies_hex.h"
#include "bodies_word.h"

#define OK_BM(p, T) bm_ok(p, (uint8x16x2_t){{vld1q_u8(T##_bm), vld1q_u8(T##_bm + 16)}})
#define OK_NB(p, T) nib_ok(p, (uint8x16x2_t){{vld1q_u8(T##_nb), vld1q_u8(T##_nb + 16)}})

/* one block of B bytes: AND of B/16 lane masks, one reduction */
#define BLK(OK, T, RED, p, B) ({ uint8x16_t m_ = OK(p, T); \
    if ((B) >= 32) m_ = vandq_u8(m_, OK((p) + 16, T)); \
    if ((B) >= 64) { m_ = vandq_u8(m_, OK((p) + 32, T)); m_ = vandq_u8(m_, OK((p) + 48, T)); } \
    RED(m_); })

#define VF(name, OK, RED, BMAX) \
static inline __attribute__((always_inline)) int name##_hex(const unsigned char *s, size_t c, unsigned K) { \
    const unsigned char *p = s + c; unsigned B = K >= 64 && BMAX >= 64 ? 64 : K >= 32 && BMAX >= 32 ? 32 : 16; \
    size_t i = 0; \
    if (B == 64) { for (; i + 64 < K; i += 64) if (!BLK(OK, hex, RED, p + i, 64)) return 0; return BLK(OK, hex, RED, p + K - 64, 64); } \
    if (B == 32) { for (; i + 32 < K; i += 32) if (!BLK(OK, hex, RED, p + i, 32)) return 0; return BLK(OK, hex, RED, p + K - 32, 32); } \
    for (; i + 16 < K; i += 16) if (!BLK(OK, hex, RED, p + i, 16)) return 0; return BLK(OK, hex, RED, p + K - 16, 16); } \
static inline __attribute__((always_inline)) int name##_word(const unsigned char *s, size_t c, unsigned K) { \
    const unsigned char *p = s + c; unsigned B = K >= 64 && BMAX >= 64 ? 64 : K >= 32 && BMAX >= 32 ? 32 : 16; \
    size_t i = 0; \
    if (B == 64) { for (; i + 64 < K; i += 64) if (!BLK(OK, word, RED, p + i, 64)) return 0; return BLK(OK, word, RED, p + K - 64, 64); } \
    if (B == 32) { for (; i + 32 < K; i += 32) if (!BLK(OK, word, RED, p + i, 32)) return 0; return BLK(OK, word, RED, p + K - 32, 32); } \
    for (; i + 16 < K; i += 16) if (!BLK(OK, word, RED, p + i, 16)) return 0; return BLK(OK, word, RED, p + K - 16, 16); }

VF(bm16m, OK_BM, ALL_MINV, 16)
VF(bm16s, OK_BM, ALL_SHRN, 16)
VF(nb16m, OK_NB, ALL_MINV, 16)
VF(bm32m, OK_BM, ALL_MINV, 32)
VF(bm32s, OK_BM, ALL_SHRN, 32)
VF(bm64m, OK_BM, ALL_MINV, 64)

#define NPOS 4096
static unsigned char *buf;

static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC_RAW, &t); return t.tv_sec * 1e9 + t.tv_nsec; }
static int cmpd(const void *a, const void *b) { double x = *(const double *)a, y = *(const double *)b; return x < y ? -1 : x > y; }

#define RUN(label, set, K, CALL) do { \
    double r[7]; long sink = 0; \
    for (int rep = 0; rep < 7; rep++) { long it = 0; double t0 = now(), t1; \
        do { for (size_t c = 0; c < NPOS; c++) { __asm__ volatile("" : "+r"(c)); sink += CALL; } it += NPOS; t1 = now(); } while (t1 - t0 < 2e7); \
        r[rep] = (t1 - t0) / it; } \
    qsort(r, 7, sizeof r[0], cmpd); \
    printf("%s\t%u\t%s\t%.3f\t%.3f\t%ld\n", #set, K, label, r[3], r[0], sink & 1); } while (0)

#define CHECK(set, K, CALL) do { for (size_t c = 0; c < NPOS; c++) if ((CALL) != set##_##K(buf, c)) { printf("MISMATCH %s K=%u c=%zu %s\n", #set, K, c, #CALL); exit(1); } } while (0)

#define ALL(set, K) do { \
    CHECK(set, K, bm16m_##set(buf, c, K)); CHECK(set, K, bm16s_##set(buf, c, K)); CHECK(set, K, nb16m_##set(buf, c, K)); \
    CHECK(set, K, bm32m_##set(buf, c, K)); CHECK(set, K, bm32s_##set(buf, c, K)); CHECK(set, K, bm64m_##set(buf, c, K)); \
    if (!checkonly) { \
    RUN("scalar", set, K, set##_##K(buf, c)); \
    RUN("bm16-minv", set, K, bm16m_##set(buf, c, K)); RUN("bm16-shrn", set, K, bm16s_##set(buf, c, K)); \
    RUN("nib16-minv", set, K, nb16m_##set(buf, c, K)); RUN("bm32-minv", set, K, bm32m_##set(buf, c, K)); \
    RUN("bm32-shrn", set, K, bm32s_##set(buf, c, K)); RUN("bm64-minv", set, K, bm64m_##set(buf, c, K)); } } while (0)

static void fill(const char *regime, const unsigned char *in, unsigned K)
{
    unsigned char mem[256]; int nm = 0, out = 0;
    for (int x = 0; x < 256; x++) if (in[x]) mem[nm++] = (unsigned char)x; else if (!out) out = x ? x : 1;
    srand(42);
    for (size_t i = 0; i < NPOS + 2048; i++) buf[i] = mem[rand() % nm];
    if (!strcmp(regime, "fail0")) for (size_t i = 0; i < NPOS + 2048; i++) buf[i] = (unsigned char)out;
    if (!strcmp(regime, "uniform")) for (size_t i = 0; i < NPOS + 2048; i += K) buf[i] = (unsigned char)out;
    if (!strcmp(regime, "random")) for (size_t i = 0; i < NPOS + 2048; i++) buf[i] = (unsigned char)(rand() & 255);
}

int main(int argc, char **argv)
{
    const char *rg = argc > 1 ? argv[1] : "pass";
    int checkonly = argc > 2 && !strcmp(argv[2], "check");
    buf = malloc(NPOS + 2048);
#define SET(set, K) fill(rg, set##_in, K); ALL(set, K)
    SET(hex, 16); SET(hex, 24); SET(hex, 31); SET(hex, 32); SET(hex, 64); SET(hex, 256); SET(hex, 1000);
    SET(word, 31); SET(word, 256);
    if (checkonly) printf("check %s: all variants agree with the scalar body at every position\n", rg);
    return 0;
}
