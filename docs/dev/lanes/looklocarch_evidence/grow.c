/* grow.c: one rx_search over N bytes of a repeated unit with a tail. usage: m N UNIT TAIL REPS */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "m.h"
int main(int c, char **v)
{
    size_t n = (size_t)atol(v[1]), l = strlen(v[2]), t = strlen(v[3]); long h = 0; int r = atoi(v[4]);
    char *s = malloc(n + 1);
    (void)c;
    for (size_t i = 0; i < n; i++) s[i] = v[2][i % l];
    s[n] = 0; memcpy(s + n - t, v[3], t);
    for (int i = 0; i < r; i++) { ptrdiff_t o[2]; h += rx_search(s, n, 0, (void *)o) > 0; }
    printf("%ld\n", h);
}
