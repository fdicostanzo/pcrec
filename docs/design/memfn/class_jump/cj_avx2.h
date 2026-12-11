/* cj_avx2.h -- arm 4 of R-52 at x86 AVX2 (class_jump.md §2.4): cs_B4 and cs_B4h of cj.h with the
 * block test of the kit's x86 V (memfn/src/window_vform.c vs_w32_block: the nibble-table test, then
 * movemask of cmpeq) returning its 32-lane FAIL MASK (bit i set iff byte i is NOT in the class)
 * instead of a bool. The same algorithm, proofs and resume rules as cj.h, at block width 32.
 *
 * DIRECTIONAL evidence (the Linux job linux_job.sh times it); not built by make. Included by cj.h
 * on x86_64. Needs cs_scalar.h (cs_A and cs_B cut VERBATIM from ../classscan/classscan.h by
 * linux_job.sh / oracle_x86.sh: classscan.h itself includes <arm_neon.h>).
 *
 * K < 32 runs cs_B: a 32-byte block cannot sit inside a window of fewer positions (the kit's V
 * drops to a 16-byte SSSE3 block for 16 <= K < 32, window_vform.c; NOT built here, a named gap).
 *
 * The nibble tables: CJX_LO and CJX_HI (32 bytes each, the 16-entry table twice) where the includer
 * defines them (the timed splices: constants, as the kit emits them); else built from CS_TAB on each
 * call (the oracle test, whose class changes between cases: correctness only, never timed).
 */
#ifndef CJ_AVX2_H
#define CJ_AVX2_H
#include <immintrin.h>
#include "cs_scalar.h"

#ifndef CJ_HEAD
#define CJ_HEAD 2
#endif

typedef struct { __m256i lo, hi, bit; } cjx_t;

CS_INL cjx_t cjx_tables(void)
{
    cjx_t t;
#if defined(CJX_LO) && defined(CJX_HI)
    t.lo = _mm256_loadu_si256((const __m256i *)(CJX_LO));
    t.hi = _mm256_loadu_si256((const __m256i *)(CJX_HI));
#else
    unsigned char lo[32] = { 0 }, hi[32] = { 0 };
    for (unsigned x = 0; x < 256; x++)
        if ((CS_TAB)[x >> 3] >> (x & 7) & 1) {
            if (x < 128) lo[x & 15] |= (unsigned char)(1u << (x >> 4));
            else         hi[x & 15] |= (unsigned char)(1u << ((x >> 4) - 8));
        }
    for (unsigned i = 0; i < 16; i++) { lo[16 + i] = lo[i]; hi[16 + i] = hi[i]; }
    t.lo = _mm256_loadu_si256((const __m256i *)lo);
    t.hi = _mm256_loadu_si256((const __m256i *)hi);
#endif
    t.bit = _mm256_set_epi8(-128, 64, 32, 16, 8, 4, 2, 1, -128, 64, 32, 16, 8, 4, 2, 1,
                            -128, 64, 32, 16, 8, 4, 2, 1, -128, 64, 32, 16, 8, 4, 2, 1);
    return t;
}
/* window_vform.c's block test, its mask kept: bit i set iff p[i] is NOT in the class */
CS_INL uint32_t cjx_failmask(const unsigned char *p, const cjx_t *t)
{
    const __m256i x = _mm256_loadu_si256((const __m256i *)p);
    const __m256i b0 = _mm256_shuffle_epi8(t->lo, x);
    const __m256i b1 = _mm256_shuffle_epi8(t->hi, _mm256_xor_si256(x, _mm256_set1_epi8(-128)));
    const __m256i bm = _mm256_or_si256(b0, b1);
    const __m256i hn = _mm256_and_si256(_mm256_srli_epi16(x, 4), _mm256_set1_epi8(15));
    const __m256i bit = _mm256_shuffle_epi8(t->bit, hn);
    return (uint32_t)_mm256_movemask_epi8(_mm256_cmpeq_epi8(_mm256_and_si256(bm, bit), _mm256_setzero_si256()));
}
#define CJX_HI_LANE(m) (31u - (unsigned)__builtin_clz(m))

/* cj.h's cj_back at block 32: the rightmost miss in [lo, e), or (size_t)-1 */
CS_INL size_t cjx_back(const unsigned char *s, size_t p, size_t lo, size_t e, const cjx_t *t)
{
    size_t hi = e;
    while (hi > lo) {
        const size_t bs = hi >= p + 32 ? hi - 32 : p;
        const uint32_t m = cjx_failmask(s + bs, t);
        if (m) return bs + CJX_HI_LANE(m);
        hi = bs;
    }
    return (size_t)-1;
}
/* cj.h's cj_fwd at block 32: the highest failing lane of the first failing block in [f, end) */
CS_INL size_t cjx_fwd(const unsigned char *s, size_t f, size_t end, const cjx_t *t)
{
    while (f + 32 <= end) {
        const uint32_t m = cjx_failmask(s + f, t);
        if (m) return f + CJX_HI_LANE(m);
        f += 32;
    }
    if (f < end) {
        const size_t bs = end - 32;
        const uint32_t m = cjx_failmask(s + bs, t);
        if (m) return bs + CJX_HI_LANE(m);
    }
    return (size_t)-1;
}

CS_INL size_t cs_B4(const unsigned char *s, size_t n, size_t pos)
{
    const size_t K = (size_t)(CS_K);
    if (K < 32) return cs_B(s, n, pos);
    if (n < K) return n;
    const size_t last = n - K;
    const cjx_t t = cjx_tables();
    size_t p = pos, g = pos;
    while (p <= last) {
        const size_t e = p + K - 1;
        if (!CS_IN(s[e])) { p = e + 1; g = p; continue; }
        const size_t lo = g > p ? g : p;
        const size_t x = cjx_back(s, p, lo, e, &t);
        if (x == (size_t)-1) return p;
        const size_t r = x + 1;
        if (r > last) return n;
        const size_t m = cjx_fwd(s, e + 1, r + K, &t);
        if (m == (size_t)-1) return r;
        p = m + 1;
        g = p;
    }
    return n;
}

/* cs_B4b at AVX2 (rev 2, [r216 F7]): the BACK step alone (cj.h's cs_B4b at block 32): the arm decide.py's F reads on
 * Zen 4 (F = B4b - B per probe hit); rev 1's AVX2 header lacked it, so L0 could not re-derive F from the back step */
CS_INL size_t cs_B4b(const unsigned char *s, size_t n, size_t pos)
{
    const size_t K = (size_t)(CS_K);
    if (K < 32) return cs_B(s, n, pos);
    if (n < K) return n;
    const size_t last = n - K;
    const cjx_t t = cjx_tables();
    size_t p = pos, g = pos;
    while (p <= last) {
        const size_t e = p + K - 1;
        if (!CS_IN(s[e])) { p = e + 1; g = p; continue; }
        const size_t lo = g > p ? g : p;
        const size_t x = cjx_back(s, p, lo, e, &t);
        if (x == (size_t)-1) return p;
        g = e + 1;
        p = x + 1;
    }
    return n;
}

CS_INL size_t cs_B4h(const unsigned char *s, size_t n, size_t pos)
{
    const size_t K = (size_t)(CS_K);
    if (K < 32) return cs_B(s, n, pos);
    if (n < K) return n;
    const size_t last = n - K;
    const cjx_t t = cjx_tables();
    size_t p = pos, g = pos;
    while (p <= last) {
        const size_t e = p + K - 1;
        if (!CS_IN(s[e])) { p = e + 1; g = p; continue; }
        const size_t lo = g > p ? g : p;
        size_t q = e;
        const size_t hl = e - lo > (size_t)(CJ_HEAD) ? e - (size_t)(CJ_HEAD) : lo;
        while (q > hl && CS_IN(s[q - 1])) q--;
        if (q > hl) { g = e + 1; p = q; continue; }
        if (q == lo) return p;
        const size_t x = cjx_back(s, p, lo, q, &t);
        if (x == (size_t)-1) return p;
        const size_t r = x + 1;
        if (r > last) return n;
        const size_t m = cjx_fwd(s, e + 1, r + K, &t);
        if (m == (size_t)-1) return r;
        p = m + 1;
        g = p;
    }
    return n;
}

/* ---- R-6's three compositions (cj_comp.h) at AVX2 width 32 ---- */
typedef cjx_t cj_t;
#define CJ_W 32
#define CJ_TINIT() cjx_tables()
#define CJ_FAIL(p, T) ((uint64_t)cjx_failmask((p), (T)))
#define CJ_HI(m) (63u - (unsigned)__builtin_clzll(m))
#define CJ_LO(m) ((unsigned)__builtin_ctzll(m))
#define CJ_ABOVE(m, k) ((m) & ~((1ull << (unsigned)(k)) - 1u))
#include "cj_comp.h"
#endif
