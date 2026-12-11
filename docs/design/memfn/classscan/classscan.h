/* classscan.h -- the class-run scan, versions A, B, C, C2 and the REFERENCE arm.
 *
 * NON-BINDING STUDY SOURCE (docs/design/memfn/classscan.md). Not built by make.
 *
 * Every version answers the same question: the LEFTMOST start i >= pos with
 * i + K <= n and every byte of s[i, i+K) in the class; n when there is none.
 * Precondition: pos <= n (pcrec's rx__search returns before the scan when
 * search_from > subject_length). K >= 1.
 *
 * The includer defines, before including:
 *   CS_K        the run length K (a constant at the timed sites, a variable in
 *               the oracle test: the SAME text is tested and timed)
 *   CS_IN(x)    1 iff byte x (an unsigned char lvalue/expr) is in the class
 *   CS_TAB      a const unsigned char[32]: bit (x & 7) of byte (x >> 3) set iff
 *               x is in the class (the NEON bitmap of neon_v.md §3.1)
 * NEON versions (C, C2, REF) need <arm_neon.h> (aarch64).
 */
#ifndef CLASSSCAN_H
#define CLASSSCAN_H
#include <stddef.h>
#include <stdint.h>
#include <arm_neon.h>

#define CS_INL static inline __attribute__((always_inline, unused))

static const unsigned char cs_bits[16] = { 1, 2, 4, 8, 16, 32, 64, 128, 1, 2, 4, 8, 16, 32, 64, 128 };

/* neon_v.md §3.1: per-lane membership of 16 bytes, 0xff = in class */
CS_INL uint8x16_t cs_ok16(const unsigned char *p, uint8x16x2_t t, uint8x16_t b)
{
    const uint8x16_t x = vld1q_u8(p);
    const uint8x16_t y = vqtbl2q_u8(t, vshrq_n_u8(x, 3));
    const uint8x16_t z = vqtbl1q_u8(b, vandq_u8(x, vdupq_n_u8(7)));
    return vtstq_u8(y, z);
}
/* all 16 bytes at p in the class (uminv, §3.2) */
CS_INL int cs_blk(const unsigned char *p, uint8x16x2_t t, uint8x16_t b)
{
    return vminvq_u8(cs_ok16(p, t, b)) == 255;
}
/* 4 bits per lane, lane i at bits [4i, 4i+4): nonzero iff lane i is NOT in the class */
CS_INL uint64_t cs_failmask(const unsigned char *p, uint8x16x2_t t, uint8x16_t b)
{
    const uint8x16_t bad = vmvnq_u8(cs_ok16(p, t, b));
    return vget_lane_u64(vreinterpret_u64_u8(vshrn_n_u16(vreinterpretq_u16_u8(bad), 4)), 0);
}

/* ---- A: today's shape. Skip to an in-class byte, verify the K-1 after it, step 1. ----
 * The text of pcrec's skip-loop scan site (dig_on.c rx__search) with the verify as a loop. */
CS_INL size_t cs_A(const unsigned char *s, size_t n, size_t pos)
{
    size_t c = pos;
    for (;;) {
        while (c < n && !CS_IN(s[c])) c++;
        if (!(c + ((size_t)(CS_K) - 1) < n)) break;
        size_t j = 1;
        while (j < (size_t)(CS_K) && CS_IN(s[c + j])) j++;
        if (j == (size_t)(CS_K)) return c;
        c++;
    }
    return n;
}

/* ---- B: the scalar jump. Test the window's LAST byte; a miss jumps K; a hit walks
 * backwards to the last miss in the window and restarts just past it.
 * g: [p, g) is known in class (from the previous window), so the walk stops there. */
CS_INL size_t cs_B(const unsigned char *s, size_t n, size_t pos)
{
    const size_t K = (size_t)(CS_K);
    if (n < K) return n;
    const size_t last = n - K;            /* the last admissible start */
    size_t p = pos, g = pos;
    while (p <= last) {
        const size_t e = p + K - 1;       /* window [p, e] */
        if (!CS_IN(s[e])) { p = e + 1; g = p; continue; }
        const size_t lo = g > p ? g : p;
        size_t q = e;                     /* [q, e] in class */
        while (q > lo && CS_IN(s[q - 1])) q--;
        if (q == lo) return p;            /* [p, lo) known, [lo, e] read: all in class */
        g = e + 1;                        /* s[q-1] misses: restart at q, [q, e] known */
        p = q;
    }
    return n;
}

/* ---- C: NEON stride blocks (K >= 16; K < 16 is B, see classscan.md §Versions). ----
 * Test the 16-byte block ending the window [p, p+K); a failing block excludes every start
 * in [p, p+K-16], so jump K-15. A passing block extends back (blocks, then bytes, never
 * below p) to the run's start r, then confirms forward to r+K (blocks, then bytes). */
CS_INL size_t cs_C(const unsigned char *s, size_t n, size_t pos)
{
    const size_t K = (size_t)(CS_K);
    if (K < 16) return cs_B(s, n, pos);
    if (n < K) return n;
    const size_t last = n - K;
    const uint8x16x2_t t = { { vld1q_u8(CS_TAB), vld1q_u8(CS_TAB + 16) } };
    const uint8x16_t b = vld1q_u8(cs_bits);
    size_t p = pos;
    while (p <= last) {
        const size_t bk = p + K - 16;     /* [bk, bk+16) is the window's last block */
        if (!cs_blk(s + bk, t, b)) { p = bk + 1; continue; }
        size_t r = bk;
        while (r >= p + 16 && cs_blk(s + r - 16, t, b)) r -= 16;
        while (r > p && CS_IN(s[r - 1])) r--;
        if (r > last) return n;           /* every start in [p, r) is excluded */
        const size_t end = r + K;         /* <= n */
        size_t e = bk + 16;               /* [r, e) in class */
        while (e + 16 <= end && cs_blk(s + e, t, b)) e += 16;
        while (e < end && CS_IN(s[e])) e++;
        if (e == end) return r;
        p = e + 1;                        /* s[e] misses: starts in [r, e] excluded */
    }
    return n;
}

/* ---- C2 (optional): B with NEON lane masks. Blocks backwards from the window end; the
 * LAST failing lane of [p, p+K) is the restart point; [p, g) known as in B. ---- */
CS_INL size_t cs_C2(const unsigned char *s, size_t n, size_t pos)
{
    const size_t K = (size_t)(CS_K);
    if (K < 16) return cs_B(s, n, pos);
    if (n < K) return n;
    const size_t last = n - K;
    const uint8x16x2_t t = { { vld1q_u8(CS_TAB), vld1q_u8(CS_TAB + 16) } };
    const uint8x16_t b = vld1q_u8(cs_bits);
    size_t p = pos, g = pos;
next:
    while (p <= last) {
        const size_t hi = p + K;
        const size_t lo = g > p ? g : p;
        size_t e = hi;                    /* [e, hi) in class */
        while (e > lo) {
            const size_t bs = e >= p + 16 ? e - 16 : p;   /* [bs, bs+16) within [p, hi) */
            const uint64_t m = cs_failmask(s + bs, t, b);
            if (m) {                      /* highest failing lane; lanes >= e - bs are known good */
                const size_t x = bs + ((63u - (unsigned)__builtin_clzll(m)) >> 2);
                g = hi;
                p = x + 1;
                goto next;
            }
            e = bs;
        }
        return p;
    }
    return n;
}

/* ---- REFERENCE (not a version): A's loop with the NEON V verify of [c+1, c+K) inlined,
 * neon_v's `neon2` arm (rev 2 §3.3, tables hoisted). V applies at K-1 >= 16; below that
 * the verify is A's. ---- */
CS_INL int cs_vq(const unsigned char *p, size_t L, uint8x16x2_t t, uint8x16_t b)
{
    size_t i = 0;
    for (; i + 16 < L; i += 16) if (!cs_blk(p + i, t, b)) return 0;
    return cs_blk(p + (L - 16), t, b);
}
CS_INL size_t cs_REF(const unsigned char *s, size_t n, size_t pos)
{
    const size_t K = (size_t)(CS_K);
    if (K - 1 < 16) return cs_A(s, n, pos);
    const uint8x16x2_t t = { { vld1q_u8(CS_TAB), vld1q_u8(CS_TAB + 16) } };
    const uint8x16_t b = vld1q_u8(cs_bits);
    size_t c = pos;
    for (;;) {
        while (c < n && !CS_IN(s[c])) c++;
        if (!(c + (K - 1) < n)) break;
        if (cs_vq(s + c + 1, K - 1, t, b)) return c;
        c++;
    }
    return n;
}
#endif
