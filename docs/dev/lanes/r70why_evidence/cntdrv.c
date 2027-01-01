/* r70why cntdrv.c: the walk's OWN counts on the night's texts (no clock). Linked with an instrumented tn.c (cnt.py):
 * rxw_e entries to the walk line, rxw_w bytes it walks, rxw_h[k] entries that walk k bytes (16 = 16 or more), rxw_c calls.
 *   cnt NAME KIND FILE ...   KIND s one search, e find-all, h find-all in 8..40-byte pieces (the night driver's units)
 * prints: NAME calls entries walked h0 h1 h2 h3 h4..7 h8+ (one pass of the unit) */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include "tn.h"
extern unsigned long rxw_e, rxw_w, rxw_h[17], rxw_c;
typedef ptrdiff_t sp[2];
#ifdef UTF8
static size_t on(const unsigned char *s, size_t n, size_t p) { while (p < n && (s[p] & 0xC0) == 0x80) p++; return p; }
#else
#define on(s, n, p) (p)
#endif
#define STEP(c) ((c)[0][1] > (c)[0][0] ? (size_t)(c)[0][1] : on(s, n, (size_t)(c)[0][0] + 1))
#define PIECE(i) (on(t, z, b + 8 + (size_t)(i) * 7 % 33) - b)
static long S_(const unsigned char *s, size_t n, size_t p, sp *o) { rxw_c++; return tn_search(s, n, p, o); }
int main(int c, char **v)
{
    for (int i = 1; i + 2 < c; i += 3) {
        FILE *f = fopen(v[i + 2], "rb"); if (!f) return 2; static unsigned char buf[1 << 19]; size_t z = fread(buf, 1, sizeof buf, f); fclose(f);
        unsigned char *t = malloc(z ? z : 1); memcpy(t, buf, z); sp o[TN_NCAPS]; char k = v[i + 1][0];
        rxw_e = rxw_w = rxw_c = 0; memset(rxw_h, 0, sizeof rxw_h);
        if (k == 's') { const unsigned char *s = t; size_t n = z; S_(s, n, 0, o); }
        else if (k == 'e') { const unsigned char *s = t; size_t n = z; for (size_t p = 0; p <= n && S_(s, n, p, o) > 0; p = STEP(o)) ; }
        else for (size_t b = 0, j = 0, n; b + 44 <= z; b += n, j++) { const unsigned char *s = t + b; n = PIECE(j); for (size_t p = 0; p <= n && S_(s, n, p, o) > 0; p = STEP(o)) ; }
        unsigned long h4 = 0, h8 = 0; for (int q = 4; q < 8; q++) h4 += rxw_h[q]; for (int q = 8; q < 17; q++) h8 += rxw_h[q];
        printf("%s\t%zu\t%lu\t%lu\t%lu\t%lu\t%lu\t%lu\t%lu\t%lu\t%lu\n", v[i], z, rxw_c, rxw_e, rxw_w, rxw_h[0], rxw_h[1], rxw_h[2], rxw_h[3], h4, h8);
        free(t);
    }
    return 0;
}
