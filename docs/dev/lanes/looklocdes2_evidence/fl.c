/* fl.c: one rx_search per line of FILE, R passes (short subjects). Built as fa.c is: -include rx.c */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int main(int c, char **v)
{
    (void)c; FILE *f = fopen(v[1], "rb"); fseek(f, 0, SEEK_END); size_t n = (size_t)ftell(f); rewind(f);
    char *s = malloc(n + 1); if (fread(s, 1, n, f) != n) return 2;
    s[n] = 0; int R = atoi(v[2]); long hit = 0; ptrdiff_t cap[RX_NCAPS][2]; unsigned long h = 0;
    for (int r = 0; r < R; r++)
        for (size_t a = 0; a < n;) { char *e = memchr(s + a, '\n', n - a); size_t z = e ? (size_t)(e - s) : n; int k = rx_search(s + a, z - a, 0, cap); if (k < 0) return 3; if (k) { hit++; h = h * 31 + a + (size_t)cap[0][0]; } a = z + 1; }
    printf("%ld %lu\n", hit, h); return 0;
}
