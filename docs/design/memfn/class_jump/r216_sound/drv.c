#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
int ro_search(const unsigned char *, size_t, size_t, ptrdiff_t (*)[2]);
int rj_search(const unsigned char *, size_t, size_t, ptrdiff_t (*)[2]);
unsigned long long cnt;
int main(int argc, char **argv)
{
    const char *alpha = argv[1]; size_t na = strlen(alpha);
    int trials = atoi(argv[2]); size_t maxn = (size_t)atoi(argv[3]);
    unsigned seed = 1; long bad = 0, runs = 0; unsigned char s[4096];
    for (int t = 0; t < trials; t++) {
        size_t n = (size_t)(rand_r(&seed) % maxn);
        for (size_t i = 0; i < n; i++) s[i] = (unsigned char)alpha[rand_r(&seed) % na];
        size_t pos = 0;
        for (;;) {   /* find-all on the reference, both compared at every resume */
            ptrdiff_t a[8][2], b[8][2];
            int ra = ro_search(s, n, pos, a), rb = rj_search(s, n, pos, b);
            runs++;
            if (ra != rb || (ra > 0 && (a[0][0] != b[0][0] || a[0][1] != b[0][1]))) {
                if (bad < 3) { printf("MISMATCH n=%zu pos=%zu ref=%d[%td,%td] jump=%d[%td,%td] s=", n, pos, ra, a[0][0], a[0][1], rb, b[0][0], b[0][1]); fwrite(s, 1, n, stdout); printf("\n"); }
                bad++; break;
            }
            if (ra <= 0) break;
            pos = a[0][1] > a[0][0] ? (size_t)a[0][1] : (size_t)a[0][0] + 1;
            if (pos > n) break;
        }
    }
    printf("runs %ld mismatches %ld\n", runs, bad);
    return 0;
}
