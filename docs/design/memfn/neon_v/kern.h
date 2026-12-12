/* NEON V candidate block tests: return 1 iff all 16 (or 32) bytes at p are in the set. */
#include <arm_neon.h>
#include <stdint.h>
#include <stddef.h>
/* (B) bitmap form: 32-byte bitmap, byte index x>>3 via tbl2, bit 1<<(x&7) via tbl1 */
static inline __attribute__((always_inline)) uint8x16_t bm_ok(const unsigned char *p, uint8x16x2_t bm)
{
    const uint8x16_t x = vld1q_u8(p);
    const uint8x16_t by = vqtbl2q_u8(bm, vshrq_n_u8(x, 3));
    const uint8_t bt[16] = {1,2,4,8,16,32,64,128,1,2,4,8,16,32,64,128};
    const uint8x16_t bit = vqtbl1q_u8(vld1q_u8(bt), vandq_u8(x, vdupq_n_u8(7)));
    return vtstq_u8(by, bit);
}
/* (N) nibble form, x86's tables: idx = lo nibble | (bit7 -> bit4) into {lo_t,hi_t}; bit = 1<<(hn&7) */
static inline __attribute__((always_inline)) uint8x16_t nib_ok(const unsigned char *p, uint8x16x2_t lh)
{
    const uint8x16_t x = vld1q_u8(p);
    const uint8x16_t idx = vorrq_u8(vandq_u8(x, vdupq_n_u8(15)), vandq_u8(vshrq_n_u8(x, 3), vdupq_n_u8(16)));
    const uint8x16_t row = vqtbl2q_u8(lh, idx);
    const uint8_t bt[16] = {1,2,4,8,16,32,64,128,1,2,4,8,16,32,64,128};
    const uint8x16_t bit = vqtbl1q_u8(vld1q_u8(bt), vshrq_n_u8(x, 4));
    return vtstq_u8(row, bit);
}
/* reductions: all lanes 0xFF ? */
#define ALL_MINV(v)  (vminvq_u8(v) == 0xFF)
#define ALL_SHRN(v)  (vget_lane_u64(vreinterpret_u64_u8(vshrn_n_u16(vreinterpretq_u16_u8(v), 4)), 0) == ~0ull)
