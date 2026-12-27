/* r64des throwaway prototype (design evidence, never kit text): the vector
 * FIND of the window search's byte loop, against B-walk's own semantics.
 *
 *   B-walk:  while (C + d < N && !member(S[C + d])) C++;
 *   vector:  C = vf(S, N, C + d) - d   where vf returns the least q' >= q
 *            with q' < N and member(S[q']), else max(q, N); reads only [q, N).
 *
 * Shape under test (walk_vector.md §4): optional scalar lead-in of L bytes,
 * whole 16-byte blocks while q + 16 <= N, then ONE overlapped final block at
 * N - 16 when N - 16 >= q0 (the call's entry; lanes below the next untested
 * byte masked off), else the scalar tail (the __body walk). Families:
 * NEON (bitmap tbl, the kit's vs_tbl_b, + shrn first-lane), x86 SSSE3/AVX2
 * (truffle, the kit's vs_nib_b, + movemask/ctz; built with clang -arch x86_64
 * and run under Rosetta). Checks every (set, text, n, q, d, L) cell against
 * the scalar loop. No timing (r64des is a design lane).
 * Build: gcc-16 -O2 vfind_proto.c (arm64)  |  clang -arch x86_64 -O2 -mavx2 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#if defined(__aarch64__)
#include <arm_neon.h>
#elif defined(__x86_64__)
#include <immintrin.h>
#endif

static uint8_t bm[32];                  /* the stop set, bit x&7 of bm[x>>3] */
static int member(unsigned x) { return bm[x >> 3] >> (x & 7) & 1; }

static size_t ref(const unsigned char *s, size_t n, size_t q)
{
    while (q < n && !member(s[q])) q++;
    return q;
}

#if defined(__aarch64__)
static size_t vf(const unsigned char *s, size_t n, size_t q, int lead)
{
    for (int i = 0; i < lead && q < n; i++, q++) if (member(s[q])) return q;
    const size_t q0 = q;
    static const unsigned char bb[16] = { 1, 2, 4, 8, 16, 32, 64, 128, 1, 2, 4, 8, 16, 32, 64, 128 };
    const uint8x16x2_t t = { { vld1q_u8(bm), vld1q_u8(bm + 16) } };
    const uint8x16_t b = vld1q_u8(bb);
#define BLK(p) ({ const uint8x16_t x = vld1q_u8(p); \
        const uint8x16_t y = vqtbl2q_u8(t, vshrq_n_u8(x, 3)); \
        const uint8x16_t z = vqtbl1q_u8(b, vandq_u8(x, vdupq_n_u8(7))); \
        vget_lane_u64(vreinterpret_u64_u8(vshrn_n_u16(vreinterpretq_u16_u8(vtstq_u8(y, z)), 4)), 0); })
    for (; q + 16 <= n; q += 16) {
        uint64_t m = BLK(s + q);
        if (m) return q + (size_t)(__builtin_ctzll(m) >> 2);
    }
    if (q < n && n >= 16 && n - 16 >= q0) {         /* overlapped final block */
        size_t f = n - 16;
        uint64_t m = BLK(s + f) >> ((q - f) * 4);   /* lanes below q off: q - f in 1..15 */
        return m ? q + (size_t)(__builtin_ctzll(m) >> 2) : n;
    }
    return ref(s, n, q);                            /* the scalar tail */
}
#elif defined(__x86_64__)
static uint8_t lo_t[16], hi_t[16];
static void truffle_tables(void)
{
    memset(lo_t, 0, 16); memset(hi_t, 0, 16);
    for (unsigned x = 0; x < 256; x++)
        if (member(x)) {
            if (x >> 4 < 8) lo_t[x & 15] |= (uint8_t)(1u << (x >> 4));
            else            hi_t[x & 15] |= (uint8_t)(1u << ((x >> 4) - 8));
        }
}
__attribute__((target("ssse3")))
static unsigned blk16(const unsigned char *p)
{
    const __m128i x = _mm_loadu_si128((const __m128i *)p);
    const __m128i b0 = _mm_shuffle_epi8(_mm_loadu_si128((const __m128i *)lo_t), x);
    const __m128i b1 = _mm_shuffle_epi8(_mm_loadu_si128((const __m128i *)hi_t), _mm_xor_si128(x, _mm_set1_epi8(-128)));
    const __m128i hn = _mm_and_si128(_mm_srli_epi16(x, 4), _mm_set1_epi8(15));
    const __m128i bit = _mm_shuffle_epi8(_mm_set_epi8(-128, 64, 32, 16, 8, 4, 2, 1, -128, 64, 32, 16, 8, 4, 2, 1), hn);
    return ~(unsigned)_mm_movemask_epi8(_mm_cmpeq_epi8(_mm_and_si128(_mm_or_si128(b0, b1), bit), _mm_setzero_si128())) & 0xffffu;
}
static size_t vf(const unsigned char *s, size_t n, size_t q, int lead)
{
    for (int i = 0; i < lead && q < n; i++, q++) if (member(s[q])) return q;
    const size_t q0 = q;
    for (; q + 16 <= n; q += 16) {
        unsigned m = blk16(s + q);
        if (m) return q + (size_t)__builtin_ctz(m);
    }
    if (q < n && n >= 16 && n - 16 >= q0) {
        size_t f = n - 16;
        unsigned m = blk16(s + f) >> (q - f);
        return m ? q + (size_t)__builtin_ctz(m) : n;
    }
    return ref(s, n, q);
}
#endif

int main(void)
{
    static const struct { const char *name; int lo[6], hi[6]; } fixed[] = {
        { "[0-9]", { 48 }, { 57 } }, { "[A-Z]", { 65 }, { 90 } }, { "[!.?]", { 33, 46, 63 }, { 33, 46, 63 } },
        { "[0-9A-Za-z]", { 48, 65, 97 }, { 57, 90, 122 } }, { "\\w", { 48, 65, 95, 97 }, { 57, 90, 95, 122 } },
        { "[^a-z ]", { 0, 33, 123 }, { 31, 96, 255 } },
    };
    unsigned seed = 64, cells = 0, bad = 0;
    unsigned char *buf = malloc(4096);
    for (int set = 0; set < 6 + 200; set++) {
        memset(bm, 0, 32);
        if (set < 6) {
            for (int r = 0; r < 6 && (r == 0 || fixed[set].lo[r]); r++)
                for (int x = fixed[set].lo[r]; x <= fixed[set].hi[r]; x++) bm[x >> 3] |= (uint8_t)(1u << (x & 7));
        } else {
            unsigned d = (seed = seed * 1103515245u + 12345u) >> 24;      /* density 0..255 / 256 */
            for (int x = 0; x < 256; x++)
                if (((seed = seed * 1103515245u + 12345u) >> 24) < d) bm[x >> 3] |= (uint8_t)(1u << (x & 7));
        }
#if defined(__x86_64__)
        truffle_tables();
#endif
        for (int text = 0; text < 20; text++) {
            unsigned dens = (seed = seed * 1103515245u + 12345u) >> 26;    /* 0..63: stops per 64 */
            for (int i = 0; i < 4096; i++) {
                seed = seed * 1103515245u + 12345u;
                unsigned want = (seed >> 26) < dens;
                unsigned char c;
                do { seed = seed * 1103515245u + 12345u; c = (unsigned char)(seed >> 20); }
                while (member(c) != want && (seed & 255) != 0);
                buf[i] = c;
            }
            for (size_t n = 0; n <= 80; n++) {
                /* the subject is the LAST n bytes of an allocation guarded by
                   nothing: a read past it would be a read past the caller's bound */
                const unsigned char *s = buf + 4096 - n;
                for (size_t q = 0; q <= n + 1; q++)
                    for (int lead = 0; lead <= 1; lead++) {
                        size_t want = q < n ? ref(s, n, q) : q, got = vf(s, n, q, lead);
                        cells++;
                        if (got != want) { if (bad++ < 5) printf("BAD set %d n %zu q %zu lead %d: %zu vs %zu\n", set, n, q, lead, got, want); }
                    }
            }
        }
    }
    printf("%s cells %u mismatches %u\n",
#if defined(__aarch64__)
           "neon-bitmap",
#else
           "x86-truffle-w16",
#endif
           cells, bad);
    return bad != 0;
}
