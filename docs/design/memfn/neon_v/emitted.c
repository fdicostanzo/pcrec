#include <arm_neon.h>
#include <stddef.h>
static inline __attribute__((always_inline)) int rx_mf1_vs0__q16_b(const unsigned char *p)
{
    static const unsigned char m[32] = { 0, 0, 0, 0, 0, 0, 255, 3, 0, 0, 0, 0, 126, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0 };
    static const unsigned char b[16] = { 1, 2, 4, 8, 16, 32, 64, 128, 1, 2, 4, 8, 16, 32, 64, 128 };
    const uint8x16_t x = vld1q_u8(p);
    const uint8x16x2_t t = { { vld1q_u8(m), vld1q_u8(m + 16) } };
    const uint8x16_t y = vqtbl2q_u8(t, vshrq_n_u8(x, 3));
    const uint8x16_t z = vqtbl1q_u8(vld1q_u8(b), vandq_u8(x, vdupq_n_u8(7)));
    return vminvq_u8(vtstq_u8(y, z)) == 255;
}
static inline __attribute__((always_inline)) int rx_mf1_vs0__q16(const unsigned char *rx_mf1_s, size_t rx_mf1_c)
{
    const unsigned char *p = rx_mf1_s + rx_mf1_c;
    size_t i = 0;
    for (; i + 16 < 31; i += 16) if (!rx_mf1_vs0__q16_b(p + i)) return 0;
    return rx_mf1_vs0__q16_b(p + (31 - 16));
}
int v31(const unsigned char *s, size_t c) { return rx_mf1_vs0__q16(s, c); }
