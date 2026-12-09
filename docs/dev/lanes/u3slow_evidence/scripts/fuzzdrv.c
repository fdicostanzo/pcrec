/* records separated by '\0' in one file; prints every find-all span per record (answer comparison only) */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
int main(int argc, char **argv) {
    FILE *f = fopen(argv[1], "rb"); fseek(f, 0, SEEK_END); long l = ftell(f); fseek(f, 0, SEEK_SET);
    unsigned char *b = malloc(l + 1); if (fread(b, 1, l, f) != (size_t)l) return 2; fclose(f);
    ptrdiff_t caps[RX_NCAPS][2]; long rec = 0;
    for (long i = 0; i < l; rec++) {
        long j = i; while (j < l && b[j]) j++;
        const unsigned char *s = b + i; size_t n = j - i; size_t pos = 0;
        printf("%ld:", rec);
        for (int k = 0; k < 10000; k++) { int r = rx_search(s, n, pos, caps); if (r <= 0) { if (r < 0) printf(" E%d", r); break; }
            printf(" %ld-%ld", (long)caps[0][0], (long)caps[0][1]);
            size_t st = caps[0][0], e = caps[0][1]; pos = e > st ? e : st + 1; if (pos > n) break; }
        printf("\n"); i = j + 1;
    }
    return 0;
}
