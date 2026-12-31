/* r68why ans.c: answer check only (no clock). ans SO TEXT.. -> per text: name matches hash, find-all as drv.c's pass(),
   a *.set text expanded exactly as drv.c does. */
#include <dlfcn.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef int (*sfn)(const unsigned char *, size_t, size_t, ptrdiff_t (*)[2]);
static ptrdiff_t c[64][2];
int main(int ac, char **av)
{
    if (ac < 3) return 2;
    void *h = dlopen(av[1], RTLD_NOW);
    if (!h) { fprintf(stderr, "%s\n", dlerror()); return 2; }
    sfn f = (sfn)dlsym(h, "rx_search");
    if (!f) return 2;
    for (int i = 2; i < ac; i++) {
        FILE *q = fopen(av[i], "rb");
        if (!q) return 2;
        fseek(q, 0, SEEK_END); size_t n = (size_t)ftell(q); rewind(q);
        unsigned char *s = malloc(n + 1);
        if (fread(s, 1, n, q) != n) return 2;
        fclose(q);
        if (strstr(av[i], ".set")) {
            size_t a = s[0], m = n - 1 - a; unsigned char *t = malloc(65536); uint64_t x = 88172645463325252ull;
            for (size_t j = 0; j < 65536; j++) { x ^= x << 13; x ^= x >> 7; x ^= x << 17; uint64_t u = x >> 20; t[j] = u & 1 ? s[1 + (u >> 1) % a] : s[1 + a + (u >> 1) % m]; }
            free(s); s = t; n = 65536;
        }
        uint64_t H = 1469598103934665603ull; long M = 0; size_t p = 0;
        while (p <= n && f(s, n, p, c) == 1) {
            H = (H ^ (uint64_t)c[0][0]) * 1099511628211ull; H = (H ^ (uint64_t)c[0][1]) * 1099511628211ull; M++;
            p = c[0][1] > c[0][0] ? (size_t)c[0][1] : (size_t)c[0][0] + 1;
        }
        printf("%s %ld %016llx\n", av[i], M, (unsigned long long)H);
        free(s);
    }
    return 0;
}
