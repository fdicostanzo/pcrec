/* cj.h -- arm 4 of R-52 (B + SIMD verify, NEON), three variants, over classscan.h.
 *
 * DIRECTIONAL EVIDENCE for docs/design/memfn/class_jump.md §8 (Mac M1 Max; D144 add. 1).
 * Not built by make. Includes ../classscan/classscan.h (copied beside it by the scripts), so
 * CS_K, CS_IN, CS_TAB and the NEON block helpers (cs_ok16, cs_failmask) are classscan's own.
 *
 * Every version: the LEFTMOST start i >= pos with i + K <= n and s[i, i+K) all in the class,
 * else n (classscan.md §3.1's contract). K < 16 runs cs_B (a 16-byte block cannot sit inside
 * a window of K < 16 positions).
 *
 *   cs_B4   B's byte probe of s[p+K-1] (a miss jumps K, as B). On a hit:
 *           BACK    the window [lo, e) by 16-byte blocks from e down (the last block clamped
 *                   to start at p), the RIGHTMOST failing lane by clz (C2's block);
 *           FORWARD on a back failure at x: the candidate r = x+1, [r, e] known members;
 *                   confirm [e+1, r+K) by 16-byte blocks, the LAST block clamped to end at
 *                   r+K (it starts at r+K-16 >= r), the HIGHEST failing lane of the first
 *                   failing block; a failure at m excludes every start in [p, m]: p = m+1.
 *   cs_B4b  the BACK walk by blocks only; on a failure, B's own resume (p = x+1, g = e+1,
 *           then the next probe).
 *   cs_B4f  B's scalar back walk; on a failure, the FORWARD confirm by blocks.
 *
 * Proof sketch (class_jump.md §2.4 has it in full): BACK reads [bs, bs+16) with
 * p <= bs and bs+16 <= hi <= e+1 = p+K, so inside the window; lanes >= hi-bs were read
 * good, lanes below lo-bs are in [p, lo), members by (G): so the highest failing lane is the
 * rightmost miss in [lo, e). FORWARD: r <= last checked first, so end = r+K <= n; every
 * block is inside [e+1, end) or the clamped [end-16, end) with end-16 >= r: inside [r, n).
 * Lanes below f-(end-16) in the clamped block are in [r, f), known members, so a failing
 * lane is a miss in [f, end); any miss m there excludes [r, m].
 */
#ifndef CJ_H
#define CJ_H
#if defined(__x86_64__)
/* x86: arm 4 at AVX2 (cs_B4, cs_B4b (rev 2), cs_B4h and the compositions), cj_avx2.h */
#include "cj_avx2.h"
#else
#include "classscan.h"

#define CJ_LANE_HI(m) ((63u - (unsigned)__builtin_clzll(m)) >> 2)
#define CJ_LANE_LO(m) ((unsigned)__builtin_ctzll(m) >> 2)

/* the rightmost miss in [lo, e) (s[e] a member, [p, lo) members), or (size_t)-1 */
CS_INL size_t cj_back(const unsigned char *s, size_t p, size_t lo, size_t e, uint8x16x2_t t, uint8x16_t b)
{
    size_t hi = e;                        /* [hi, e] in class */
    while (hi > lo) {
        const size_t bs = hi >= p + 16 ? hi - 16 : p;
        const uint64_t m = cs_failmask(s + bs, t, b);
        if (m) return bs + CJ_LANE_HI(m);
        hi = bs;
    }
    return (size_t)-1;
}
/* a miss in [f, end) ([r, f) members, end - 16 >= r): the RIGHTMOST failing lane of the FIRST
 * failing block, or (size_t)-1. Any miss m in [r, end) excludes every start in [r, m] (each
 * such window [j, j+K) has j+K-1 >= r+K-1 >= m), so the highest lane is the larger sound
 * jump (the lowest is sound too, and slower: an equivalent mutant, oracle.sh) */
CS_INL size_t cj_fwd(const unsigned char *s, size_t f, size_t end, uint8x16x2_t t, uint8x16_t b)
{
    while (f + 16 <= end) {
        const uint64_t m = cs_failmask(s + f, t, b);
        if (m) return f + CJ_LANE_HI(m);
        f += 16;
    }
    if (f < end) {
        const size_t bs = end - 16;
        const uint64_t m = cs_failmask(s + bs, t, b);
        if (m) return bs + CJ_LANE_HI(m);
    }
    return (size_t)-1;
}

CS_INL size_t cs_B4(const unsigned char *s, size_t n, size_t pos)
{
    const size_t K = (size_t)(CS_K);
    if (K < 16) return cs_B(s, n, pos);
    if (n < K) return n;
    const size_t last = n - K;
    const uint8x16x2_t t = { { vld1q_u8(CS_TAB), vld1q_u8(CS_TAB + 16) } };
    const uint8x16_t b = vld1q_u8(cs_bits);
    size_t p = pos, g = pos;
    while (p <= last) {
        const size_t e = p + K - 1;
        if (!CS_IN(s[e])) { p = e + 1; g = p; continue; }
        const size_t lo = g > p ? g : p;
        const size_t x = cj_back(s, p, lo, e, t, b);
        if (x == (size_t)-1) return p;
        const size_t r = x + 1;           /* [r, e] members; starts in [p, x] excluded */
        if (r > last) return n;
        const size_t m = cj_fwd(s, e + 1, r + K, t, b);
        if (m == (size_t)-1) return r;
        p = m + 1;                        /* starts in [r, m] cover m */
        g = p;
    }
    return n;
}

CS_INL size_t cs_B4b(const unsigned char *s, size_t n, size_t pos)
{
    const size_t K = (size_t)(CS_K);
    if (K < 16) return cs_B(s, n, pos);
    if (n < K) return n;
    const size_t last = n - K;
    const uint8x16x2_t t = { { vld1q_u8(CS_TAB), vld1q_u8(CS_TAB + 16) } };
    const uint8x16_t b = vld1q_u8(cs_bits);
    size_t p = pos, g = pos;
    while (p <= last) {
        const size_t e = p + K - 1;
        if (!CS_IN(s[e])) { p = e + 1; g = p; continue; }
        const size_t lo = g > p ? g : p;
        const size_t x = cj_back(s, p, lo, e, t, b);
        if (x == (size_t)-1) return p;
        g = e + 1;
        p = x + 1;
    }
    return n;
}

CS_INL size_t cs_B4f(const unsigned char *s, size_t n, size_t pos)
{
    const size_t K = (size_t)(CS_K);
    if (K < 16) return cs_B(s, n, pos);
    if (n < K) return n;
    const size_t last = n - K;
    const uint8x16x2_t t = { { vld1q_u8(CS_TAB), vld1q_u8(CS_TAB + 16) } };
    const uint8x16_t b = vld1q_u8(cs_bits);
    size_t p = pos, g = pos;
    while (p <= last) {
        const size_t e = p + K - 1;
        if (!CS_IN(s[e])) { p = e + 1; g = p; continue; }
        const size_t lo = g > p ? g : p;
        size_t q = e;
        while (q > lo && CS_IN(s[q - 1])) q--;
        if (q == lo) return p;
        const size_t r = q;               /* s[q-1] misses */
        if (r > last) return n;
        const size_t m = cj_fwd(s, e + 1, r + K, t, b);
        if (m == (size_t)-1) return r;
        p = m + 1;
        g = p;
    }
    return n;
}
/* ---- cs_B4h: arm 4 with a SCALAR HEAD (class_jump.md §4.3): on a probe hit, B's own back walk
 * for at most CJ_HEAD bytes (never below lo); a miss there resumes as B (p = q, g = e+1); a head
 * that passes hands [lo, e-CJ_HEAD] to the SIMD back walk, then B4's forward confirm. The head
 * is the span-form table's inline head H(h) applied to the jump (window_span.c). CJ_HEAD is the
 * includer's (default 2: UNMEASURED DEFAULT, a probe value). ---- */
#ifndef CJ_HEAD
#define CJ_HEAD 2
#endif
CS_INL size_t cs_B4h(const unsigned char *s, size_t n, size_t pos)
{
    const size_t K = (size_t)(CS_K);
    if (K < 16) return cs_B(s, n, pos);
    if (n < K) return n;
    const size_t last = n - K;
    const uint8x16x2_t t = { { vld1q_u8(CS_TAB), vld1q_u8(CS_TAB + 16) } };
    const uint8x16_t b = vld1q_u8(cs_bits);
    size_t p = pos, g = pos;
    while (p <= last) {
        const size_t e = p + K - 1;
        if (!CS_IN(s[e])) { p = e + 1; g = p; continue; }
        const size_t lo = g > p ? g : p;
        size_t q = e;                     /* [q, e] in class */
        const size_t hl = e - lo > (size_t)(CJ_HEAD) ? e - (size_t)(CJ_HEAD) : lo;
        while (q > hl && CS_IN(s[q - 1])) q--;
        if (q > hl) { g = e + 1; p = q; continue; }   /* s[q-1] misses: B's resume */
        if (q == lo) return p;
        const size_t x = cj_back(s, p, lo, q, t, b);  /* [q, e] known: the walk below q */
        if (x == (size_t)-1) return p;
        const size_t r = x + 1;
        if (r > last) return n;
        const size_t m = cj_fwd(s, e + 1, r + K, t, b);
        if (m == (size_t)-1) return r;
        p = m + 1;
        g = p;
    }
    return n;
}
/* ---- R-6's three compositions (cj_comp.h) at NEON width 16 ---- */
typedef struct { uint8x16x2_t t; uint8x16_t b; } cj_t;
CS_INL cj_t cj_tinit(void)
{
    cj_t T = { { { vld1q_u8(CS_TAB), vld1q_u8(CS_TAB + 16) } }, vld1q_u8(cs_bits) };
    return T;
}
#define CJ_W 16
#define CJ_TINIT() cj_tinit()
#define CJ_FAIL(p, T) cs_failmask((p), (T)->t, (T)->b)
#define CJ_HI(m) CJ_LANE_HI(m)
#define CJ_LO(m) CJ_LANE_LO(m)
#define CJ_ABOVE(m, k) ((m) & ~((1ull << (4u * (unsigned)(k))) - 1u))
#include "cj_comp.h"
#endif   /* !__x86_64__ */
#endif
