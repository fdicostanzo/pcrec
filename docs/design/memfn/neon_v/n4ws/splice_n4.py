"""n4: splice neon_v.md rev 2.1 §3.3's text (K 31) into a pcrec V-body artifact. usage: splice_n4.py IN OUT LO MASKIDX=VAL,..."""
import sys
src, out, lo, masks = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
t = open(src).read()
m = [0] * 32
for kv in masks.split(","):
    k, v = kv.split("="); m[int(k)] = int(v)
txt = '''#include <arm_neon.h>
static inline __attribute__((always_inline)) int rx_mf1_vs0__q16_b(const unsigned char *p, uint8x16x2_t t, uint8x16_t b)
{
    const uint8x16_t x = vld1q_u8(p);
    const uint8x16_t y = vqtbl2q_u8(t, vshrq_n_u8(x, 3));
    const uint8x16_t z = vqtbl1q_u8(b, vandq_u8(x, vdupq_n_u8(7)));
    return vminvq_u8(vtstq_u8(y, z)) == 255;
}
static inline __attribute__((always_inline)) int rx_mf1_vs0__q16(const unsigned char *rx_mf1_s, size_t rx_mf1_c)
{
    static const unsigned char m[32] = { %s };
    static const unsigned char bb[16] = { 1, 2, 4, 8, 16, 32, 64, 128, 1, 2, 4, 8, 16, 32, 64, 128 };
    const uint8x16x2_t t = { { vld1q_u8(m), vld1q_u8(m + 16) } };
    const uint8x16_t b = vld1q_u8(bb);
    const unsigned char *p = rx_mf1_s + rx_mf1_c + %s;
    size_t i = 0;
    for (; i + 16 < 31; i += 16) if (!rx_mf1_vs0__q16_b(p + i, t, b)) return 0;
    return rx_mf1_vs0__q16_b(p + (31 - 16), t, b);
}
''' % (",".join(map(str, m)), lo)
sel = 'static inline __attribute__((always_inline)) int rx_mf1_vs0(const unsigned char *rx_mf1_s, size_t rx_mf1_c)'
assert t.count(sel) == 1 and t.count('    return rx_mf1_vs0__body(rx_mf1_s, rx_mf1_c);') == 1
t = t.replace(sel, txt + sel).replace('    return rx_mf1_vs0__body(rx_mf1_s, rx_mf1_c);', '    return rx_mf1_vs0__q16(rx_mf1_s, rx_mf1_c);')
open(out, 'w').write(t)
