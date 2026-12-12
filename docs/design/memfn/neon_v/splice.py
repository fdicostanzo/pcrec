"""neon_v.md rev 2 whole-search arms at the \\d{32} scan site (MEAS-1, SOUND-1).

usage: python3 -I splice.py DIR
Reads DIR/dig_neon.c (the r209 measurement critic's splice of rev 1's §3.3 text into the
armv8-a SIMD-on artifact of \\d{32}, dig_on.c) and writes three arms beside it:
  dig_neon2.c   rev 2's §3.3 text: the two table vectors hoisted into __<s> (SOUND-1)
  dig_neonpre.c dig_neon2 plus the contingent scalar first-byte pre-test (§6.3), a bitmap test of p[0]
  dig_neonni.c  dig_neon2 with __<s> out of line (noinline), a layout control
Only the V helper text changes; every other byte of the artifact is dig_neon.c's.
"""
import sys

d = sys.argv[1]
t = open(d + '/dig_neon.c').read()
start = t.index('static inline __attribute__((always_inline)) int rx_mf1_vs0__q_b')
stop = t.index('static inline __attribute__((always_inline)) int rx_mf1_vs0(')
HOIST = '''static inline __attribute__((always_inline)) int rx_mf1_vs0__q_b(const unsigned char *p, uint8x16x2_t t, uint8x16_t b)
{
    const uint8x16_t x = vld1q_u8(p);
    const uint8x16_t y = vqtbl2q_u8(t, vshrq_n_u8(x, 3));
    const uint8x16_t z = vqtbl1q_u8(b, vandq_u8(x, vdupq_n_u8(7)));
    return vminvq_u8(vtstq_u8(y, z)) == 255;
}
ATTR int rx_mf1_vs0__q(const unsigned char *rx_mf1_s, size_t rx_mf1_c)
{
    static const unsigned char m[32] = { 0,0,0,0,0,0,255,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0 };
    static const unsigned char bb[16] = { 1, 2, 4, 8, 16, 32, 64, 128, 1, 2, 4, 8, 16, 32, 64, 128 };
    const unsigned char *p = rx_mf1_s + rx_mf1_c + 1;
    PRETEST
    const uint8x16x2_t t = { { vld1q_u8(m), vld1q_u8(m + 16) } };
    const uint8x16_t b = vld1q_u8(bb);
    size_t i = 0;
    for (; i + 16 < 31; i += 16) if (!rx_mf1_vs0__q_b(p + i, t, b)) return 0;
    return rx_mf1_vs0__q_b(p + (31 - 16), t, b);
}
'''
INL = 'static inline __attribute__((always_inline))'
arms = {
    'dig_neon2.c': HOIST.replace('ATTR', INL).replace('PRETEST', ''),
    'dig_neonpre.c': HOIST.replace('ATTR', INL).replace(
        'PRETEST', 'if (!((m[p[0] >> 3] >> (p[0] & 7)) & 1)) return 0;'),
    'dig_neonni.c': HOIST.replace('ATTR', 'static __attribute__((noinline))').replace('PRETEST', ''),
}
for name, text in arms.items():
    open(d + '/' + name, 'w').write(t[:start] + text.replace('    \n', '') + t[stop:])
    print('wrote', name)
