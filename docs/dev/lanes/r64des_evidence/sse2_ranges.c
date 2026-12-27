/* r64des throwaway prototype: the SSE2-only (target x86-64, level w16, no
 * pshufb) exact block test for a stop set that is a union of R ranges:
 * lane in [a, b]  <=>  min_epu8(x - a, b - a) == x - a  (unsigned x - a <= b - a).
 * Checked for every byte value in every lane over 200,000 random unions of
 * 1..4 ranges and every single range. Build: clang -arch x86_64 -O2 (Rosetta). */
#include <emmintrin.h>
#include <stdio.h>
#include <string.h>
int main(void)
{
    unsigned seed = 64, bad = 0, sets = 0;
    unsigned char lane[256]; for (int i = 0; i < 256; i++) lane[i] = (unsigned char)i;
    for (int it = 0; it < 200000 + 256 * 256; it++) {
        int R, a[4], b[4];
        if (it >= 200000) { int k = it - 200000; R = 1; a[0] = k >> 8; b[0] = k & 255; if (b[0] < a[0]) continue; }
        else { R = 1 + (int)((seed = seed * 1103515245u + 12345u) >> 30);
               for (int r = 0; r < R; r++) { int x = (seed = seed * 1103515245u + 12345u) >> 24, y = (seed = seed * 1103515245u + 12345u) >> 24;
                   a[r] = x < y ? x : y; b[r] = x < y ? y : x; } }
        sets++;
        for (int blk = 0; blk < 256; blk += 16) {
            __m128i x = _mm_loadu_si128((const __m128i *)(lane + blk)), m = _mm_setzero_si128();
            for (int r = 0; r < R; r++) {
                __m128i d = _mm_sub_epi8(x, _mm_set1_epi8((char)a[r]));
                m = _mm_or_si128(m, _mm_cmpeq_epi8(_mm_min_epu8(d, _mm_set1_epi8((char)(b[r] - a[r]))), d));
            }
            unsigned mm = (unsigned)_mm_movemask_epi8(m);
            for (int l = 0; l < 16; l++) {
                int v = blk + l, want = 0;
                for (int r = 0; r < R; r++) want |= v >= a[r] && v <= b[r];
                bad += ((mm >> l) & 1) != (unsigned)want;
            }
        }
    }
    printf("sse2-ranges sets %u lane mismatches %u\n", sets, bad);
    return bad != 0;
}
