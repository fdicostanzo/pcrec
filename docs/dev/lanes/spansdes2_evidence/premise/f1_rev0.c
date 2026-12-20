/* PREMISE TEST F1 (r259 FORMS-2): rev 0's REVERSE exit form, written from rev 0's TEXT:
 *   "8-byte haszero(w ^ e*0x0101..) ... highest by clz on a reverse form"
 * haszero is the classic (v - 0x01..) & ~v & 0x80.. (the text names no exact variant).
 * Plain loop (reverse skip over STAY = complement of EXIT): while (c > end && !EXIT[s[c-1]]) c--;
 * Minimal case: EXIT {'x'}, s[6]='x' s[7]='y', c = 8, end = 0: plain 7, form 8.
 * Then an exhaustive count over every 9-byte subject on {x, x^1, 0x00, 0x80, 0xff}, every (c, end). */
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#define L8 0x0101010101010101ull
#define H8 0x8080808080808080ull
static uint64_t ld(const unsigned char *p) { uint64_t w; memcpy(&w, p, 8);
    if (__BYTE_ORDER__ != __ORDER_LITTLE_ENDIAN__) w = __builtin_bswap64(w); return w; }
static size_t plain(const unsigned char *s, size_t c, size_t end, unsigned char e)
{ while (c > end && s[c - 1] != e) c--; return c; }
static size_t rev0(const unsigned char *s, size_t c, size_t end, unsigned char e)
{
    while (c >= end + 8) {
        uint64_t v = ld(s + c - 8) ^ (e * L8);
        uint64_t hz = (v - L8) & ~v & H8;            /* rev 0's "haszero" */
        if (hz) return c - 8 + (63 - __builtin_clzll(hz)) / 8 + 1;   /* highest flagged byte, by clz */
        c -= 8;
    }
    return plain(s, c, end, e);
}
int main(void)
{
    unsigned char m[9] = "aaaaaaxy";
    printf("minimal: EXIT {'x'}, s=\"aaaaaaxy\", c=8, end=0: plain %zu form %zu\n",
           plain(m, 8, 0, 'x'), rev0(m, 8, 0, 'x'));
    const unsigned char A[5] = { 'x', 'x' ^ 1, 0x00, 0x80, 0xff };
    unsigned char s[9];
    unsigned long long calls = 0, fail = 0;
    for (unsigned long code = 0; code < 1953125ul; code++) {      /* 5^9 */
        unsigned long k = code;
        for (int i = 0; i < 9; i++) { s[i] = A[k % 5]; k /= 5; }
        for (size_t end = 0; end <= 9; end++)
            for (size_t c = end; c <= 9; c++) {
                calls++;
                if (plain(s, c, end, 'x') != rev0(s, c, end, 'x')) fail++;
            }
    }
    printf("exhaustive 9-byte subjects over {x,y,00,80,ff}: %llu calls, %llu failures\n", calls, fail);
    printf("VERDICT: rev 0's reverse haszero+clz form is %s\n", fail ? "WRONG (F1 reproduces)" : "exact (F1 does NOT reproduce)");
    return 0;
}
