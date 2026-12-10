/* every byte value at every lane, 260 sets (empty, full, [^\n], single bytes, 256 random): bm_ok and nib_ok
 * against direct membership. Prints the count of (set, byte, lane) cells checked and mismatches. */
#include <stdio.h>
#include <stdlib.h>
#include "kern.h"
int main(void)
{
    long cells = 0, bad = 0; srand(7);
    for (int sid = 0; sid < 260; sid++) {
        unsigned char in[256];
        for (int x = 0; x < 256; x++)
            in[x] = sid == 0 ? 0 : sid == 1 ? 1 : sid == 2 ? x != '\n' : sid == 3 ? x == 200 : (rand() & 1);
        unsigned char bm[32] = {0}, nb[32] = {0};
        for (int x = 0; x < 256; x++) if (in[x]) { bm[x >> 3] |= 1 << (x & 7); if (x >> 4 < 8) nb[x & 15] |= 1 << (x >> 4); else nb[16 + (x & 15)] |= 1 << ((x >> 4) - 8); }
        uint8x16x2_t B = {{vld1q_u8(bm), vld1q_u8(bm + 16)}}, N = {{vld1q_u8(nb), vld1q_u8(nb + 16)}};
        int fill = -1; for (int x = 0; x < 256; x++) if (in[x]) { fill = x; break; }
        for (int x = 0; x < 256; x++) for (int l = 0; l < 16; l++) {
            unsigned char blk[16]; for (int j = 0; j < 16; j++) blk[j] = fill < 0 ? (unsigned char)x : (unsigned char)fill;
            blk[l] = (unsigned char)x;
            int want = in[x] && (fill >= 0);
            uint8x16_t b = bm_ok(blk, B), n = nib_ok(blk, N);
            int gb = ALL_MINV(b), gs = ALL_SHRN(b), gn = ALL_MINV(n);
            cells++; if (gb != want || gs != want || gn != want) bad++;
        }
    }
    printf("cells %ld mismatches %ld\n", cells, bad);
    return bad != 0;
}
