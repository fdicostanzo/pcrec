#include "kern.h"
#include "tables.h"
int v31(const unsigned char *s, size_t c)
{
    const unsigned char *p = s + c;
    const uint8x16x2_t bm = {{vld1q_u8(hex_bm), vld1q_u8(hex_bm + 16)}};
    size_t i = 0;
    for (; i + 16 < 31; i += 16) if (!ALL_MINV(bm_ok(p + i, bm))) return 0;
    return ALL_MINV(bm_ok(p + (31 - 16), bm));
}
int v1000(const unsigned char *s, size_t c)
{
    const unsigned char *p = s + c;
    const uint8x16x2_t bm = {{vld1q_u8(hex_bm), vld1q_u8(hex_bm + 16)}};
    size_t i = 0;
    for (; i + 16 < 1000; i += 16) if (!ALL_MINV(bm_ok(p + i, bm))) return 0;
    return ALL_MINV(bm_ok(p + (1000 - 16), bm));
}
