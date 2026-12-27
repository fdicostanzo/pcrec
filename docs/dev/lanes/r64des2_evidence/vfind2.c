/* r64des2 throwaway prototype (design evidence, never kit text): the vector
 * set-find in VANY.C'S LOOP SHAPE (walk_vector.md rev 1 §4.3), checked
 * against the scalar walk, with PLANT SWITCHES (r390 F21, F22).
 *
 *   f(s, n, pos): the least i in [pos, n) with s[i] a member, else n; reads
 *   only [pos, n).
 *   shape: if (pos >= n || n - pos < VW) return body(s, n, pos);
 *          whole blocks while n - i >= VW; if (i == n) return n;
 *          ONE overlapped final block at n - VW, UNMASKED (its lanes below i
 *          lie in the last whole block, which held no member).
 *
 * Levels: NEON q16 bitmap (aarch64, native); x86 w16 SSE2 RANGES (<= 4
 * ranges) and x86 w16 SSSE3 truffle (run under Rosetta: `clang -arch x86_64
 * -O2 -mssse3`). The w32 (AVX2) loop cannot run under Rosetta: unchecked
 * here, G2's at U4 on the amd64 cloud (r390 F21, F23).
 *
 * Harness (r390 F21, the D27 recommendation's two-sided guard): the subject
 * lies in an mmap'd region with a PROT_NONE page directly BEFORE its first
 * byte and directly AFTER its last, so a read below s or at/after s + n
 * faults; and every byte BELOW the entry pos is overwritten with a MEMBER
 * (the poison), so a lane read below pos that reaches the answer is a wrong
 * answer. Every (set, text, n 0..3*VW+1, pos 0..n+1) cell.
 *
 * PLANT=k (one at a time, each must FAIL: wrong answers or a fault):
 *   1  entry test `n - pos < VW` weakened to `n - pos < VW - 1` (the ONE
 *      guard: the final block then starts below pos; r390 F22's single
 *      guard, planted alone)
 *   2  whole-block bound `n - i >= VW` -> `n - i >= VW - 1` (reads past n)
 *   3  first lane by highest set lane (clz) instead of lowest (ctz)
 *   4  q16 bit `1 << (x & 7)` -> `1 << (x >> 5)` / ranges: one range dropped
 *      / truffle: the 0x80 flip dropped
 * Build: gcc-16 -O2 vfind2.c [-DPLANT=k]   (arm64)
 *        clang -arch x86_64 -O2 -mssse3 vfind2.c [-DPLANT=k]  (Rosetta) */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <unistd.h>
#if defined(__aarch64__)
#include <arm_neon.h>
#elif defined(__x86_64__)
#include <immintrin.h>
#endif
#ifndef PLANT
#define PLANT 0
#endif
#define VW 16
#define ENTRY_W (PLANT == 1 ? VW - 1 : VW)
#define BLOCK_W (PLANT == 2 ? VW - 1 : VW)

static uint8_t bm[32];
static int member(unsigned x) { return bm[x >> 3] >> (x & 7) & 1; }
static size_t body(const unsigned char *s, size_t n, size_t pos)
{
    for (size_t i = pos; i < n; i++) if (member(s[i])) return i;
    return n;
}
static unsigned first_lane64(uint64_t m, unsigned per)
{
    return PLANT == 3 ? (unsigned)(63 - __builtin_clzll(m)) / per : (unsigned)__builtin_ctzll(m) / per;
}

#if defined(__aarch64__)
#define LEVEL "q16-bitmap"
static size_t vf(const unsigned char *s, size_t n, size_t pos)
{
    if (pos >= n || n - pos < ENTRY_W) return body(s, n, pos);
    const uint8x16x2_t t = { { vld1q_u8(bm), vld1q_u8(bm + 16) } };
    const uint8x16_t seven = vdupq_n_u8(7), one = vdupq_n_u8(1);
#define BLK(p) ({ const uint8x16_t x = vld1q_u8(p); \
        const uint8x16_t y = vqtbl2q_u8(t, vshrq_n_u8(x, 3)); \
        const uint8x16_t sh = PLANT == 4 ? vshrq_n_u8(x, 5) : vandq_u8(x, seven); \
        const uint8x16_t z = vshlq_u8(one, vreinterpretq_s8_u8(sh)); \
        vget_lane_u64(vreinterpret_u64_u8(vshrn_n_u16(vreinterpretq_u16_u8(vtstq_u8(y, z)), 4)), 0); })
    size_t i = pos;
    for (; n - i >= BLOCK_W; i += VW) {
        uint64_t m = BLK(s + i);
        if (m) return i + first_lane64(m, 4);
    }
    if (i == n) return n;
    uint64_t m = BLK(s + (n - VW));
    return m ? n - VW + first_lane64(m, 4) : n;
}
#elif defined(__x86_64__)
#ifdef TRUFFLE
#define LEVEL "w16-truffle(ssse3)"
static uint8_t lo_t[16], hi_t[16];
static void tables(void)
{
    memset(lo_t, 0, 16); memset(hi_t, 0, 16);
    for (unsigned x = 0; x < 256; x++)
        if (member(x)) {
            if (x >> 4 < 8) lo_t[x & 15] |= (uint8_t)(1u << (x >> 4));
            else            hi_t[x & 15] |= (uint8_t)(1u << ((x >> 4) - 8));
        }
}
static unsigned blk(const unsigned char *p)
{
    const __m128i x = _mm_loadu_si128((const __m128i *)p);
    const __m128i b0 = _mm_shuffle_epi8(_mm_loadu_si128((const __m128i *)lo_t), x);
    const __m128i b1 = _mm_shuffle_epi8(_mm_loadu_si128((const __m128i *)hi_t),
                                        PLANT == 4 ? x : _mm_xor_si128(x, _mm_set1_epi8(-128)));
    const __m128i hn = _mm_and_si128(_mm_srli_epi16(x, 4), _mm_set1_epi8(15));
    const __m128i bit = _mm_shuffle_epi8(_mm_set_epi8(-128, 64, 32, 16, 8, 4, 2, 1, -128, 64, 32, 16, 8, 4, 2, 1), hn);
    return ~(unsigned)_mm_movemask_epi8(_mm_cmpeq_epi8(_mm_and_si128(_mm_or_si128(b0, b1), bit), _mm_setzero_si128())) & 0xffffu;
}
#else
#define LEVEL "w16-ranges(sse2)"
static int nr; static uint8_t ra[8], rb[8];
static void tables(void)
{
    nr = 0;
    for (int x = 0; x < 256; ) {
        if (!member((unsigned)x)) { x++; continue; }
        int a = x; while (x < 256 && member((unsigned)x)) x++;
        if (nr < 8) { ra[nr] = (uint8_t)a; rb[nr] = (uint8_t)(x - 1); }
        nr++;
    }
}
static unsigned blk(const unsigned char *p)
{
    const __m128i x = _mm_loadu_si128((const __m128i *)p);
    __m128i acc = _mm_setzero_si128();
    for (int r = 0; r < nr - (PLANT == 4); r++) {
        const __m128i d = _mm_sub_epi8(x, _mm_set1_epi8((char)ra[r]));
        acc = _mm_or_si128(acc, _mm_cmpeq_epi8(_mm_min_epu8(d, _mm_set1_epi8((char)(rb[r] - ra[r]))), d));
    }
    return (unsigned)_mm_movemask_epi8(acc);
}
#endif
static size_t vf(const unsigned char *s, size_t n, size_t pos)
{
    if (pos >= n || n - pos < ENTRY_W) return body(s, n, pos);
    size_t i = pos;
    for (; n - i >= BLOCK_W; i += VW) {
        unsigned m = blk(s + i);
        if (m) return i + first_lane64(m, 1);
    }
    if (i == n) return n;
    unsigned m = blk(s + (n - VW));
    return m ? n - VW + first_lane64(m, 1) : n;
}
#endif

int main(void)
{
    const size_t pg = (size_t)getpagesize();
    unsigned char *reg = mmap(NULL, 4 * pg, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANON, -1, 0);
    if (reg == MAP_FAILED) return 2;
    mprotect(reg, pg, PROT_NONE);              /* guard BEFORE the subject's first byte */
    mprotect(reg + 3 * pg, pg, PROT_NONE);     /* guard AFTER its last byte */
    unsigned char *top = reg + 3 * pg;         /* subjects end here, or begin at reg + pg */
    static unsigned char text[3 * VW + 2];
    unsigned seed = 2026, sets = 0;
    unsigned long cells = 0, bad = 0;
    for (int set = 0; set < 400; set++) {
        memset(bm, 0, 32);
        int want_ranges = 1 + set % 4;          /* ranges: at most 4 (the w16 row's covers) */
        for (int r = 0; r < want_ranges; r++) {
            seed = seed * 1103515245u + 12345u;
            unsigned a = (seed >> 16) & 255, w = (seed >> 8) % (set % 3 == 0 ? 3 : 40);
            for (unsigned x = a; x <= a + w && x < 256; x++) bm[x >> 3] |= (uint8_t)(1u << (x & 7));
        }
#if defined(__x86_64__)
        tables();
#ifndef TRUFFLE
        if (nr > 4) continue;
#endif
#endif
        int nonzero = 0; for (int k = 0; k < 32; k++) nonzero |= bm[k];
        if (!nonzero || !memchr(bm, 0, 32)) continue;  /* need a member and a non-member byte */
        unsigned char mem = 0, non = 0;
        for (unsigned x = 0; x < 256; x++) { if (member(x)) mem = (unsigned char)x; else non = (unsigned char)x; }
        sets++;
        for (int tx = 0; tx < 12; tx++) {
            unsigned dens = tx * 6;              /* stops per 64: 0 .. 66 */
            for (size_t n = 0; n <= 3 * VW + 1; n++) {
                for (int end = 0; end < 2; end++) {        /* subject at the END guard, or at the START guard */
                    unsigned char *s = end ? top - n : reg + pg;
                    for (size_t pos = 0; pos <= n + 1; pos++) {
                        for (size_t k = 0; k < n; k++) {
                            seed = seed * 1103515245u + 12345u;
                            text[k] = ((seed >> 26) < dens) ? mem : non;
                            if (((seed >> 8) & 7) == 0) text[k] = (unsigned char)(seed >> 16);
                        }
                        for (size_t k = 0; k < pos && k < n; k++) text[k] = mem;   /* the poison below the entry */
                        memcpy(s, text, n);
                        size_t want = pos < n ? body(s, n, pos) : (pos > n ? n : n);
                        size_t got = vf(s, n, pos);
                        cells++;
                        if (got != want && bad++ < 3)
                            printf("BAD set %d n %zu pos %zu end %d: %zu vs %zu\n", set, n, pos, end, got, want);
                    }
                }
            }
        }
    }
    printf("%s plant %d sets %u cells %lu mismatches %lu\n", LEVEL, PLANT, sets, cells, bad);
    return bad != 0;
}
