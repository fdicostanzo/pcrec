/* emitcheck.c -- the emitted matcher's own answers, in `walk answers` format. Built with -DART="x.c" (one artifact) or
 * -DK=n -DART1=.. (k row artifacts: the line holds iff every emitted row matcher takes all of it). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#ifdef ART
#include ART
#else
#define STR(x) #x
#define rx_ctx pcrec_ctx_any
#endif
int main(int c, char **v) {
    (void)c; FILE *f = fopen(v[1], "rb"); unsigned nl; if (!f || fread(&nl, 4, 1, f) != 1) return 2;
    unsigned *len = malloc(4ul * nl); if (fread(len, 4, nl, f) != nl) return 2;
    for (unsigned l = 0; l < nl; l++) { unsigned char *b = malloc(len[l] + 1); if (fread(b, 1, len[l], f) != len[l]) return 2;
#ifdef WHOLE
        rx_ctx x; memset(&x, 0, sizeof x); x.subject = b; x.len = len[l]; x.pos = 0; printf("%u 0 %td\n", l, rx_match(&x));
#else
        size_t n = len[l], pos = 0;
        for (;;) { size_t st = pos; ptrdiff_t s[1][2]; long last = -1; if (rx_search(b, n, st, s) == 1) last = s[0][1];
            printf("%u %zu %ld\n", l, st, last); if (last < 0 || pos >= n) break; pos = (size_t)last > st ? (size_t)last : st + 1; if (pos >= n && (size_t)last >= n) break; }
#endif
        free(b); }
    return 0; }
