/* artcheck.c -- the TIMED artifacts against the oracle cases (NON-BINDING study;
 * classscan.md §Correctness). Links one artifact's rx_search.
 * usage: artcheck CASES.bin CLASSID K    (oracle_gen.py's class ids: 0 \d, 1 [0-9a-f], 2 \w)
 * Every case with that class and K runs with the subject against a trailing guard page and
 * after a leading one; answer = rx_search's capture start, or n on no match. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <stddef.h>
#include <sys/mman.h>
#include <unistd.h>
extern int rx_search(const unsigned char *, size_t, size_t, ptrdiff_t (*)[2]);
int main(int argc, char **argv)
{
    if (argc < 4) return 2;
    FILE *f = fopen(argv[1], "rb");
    if (!f) return 2;
    int want = atoi(argv[2]); uint32_t wantK = (uint32_t)atoi(argv[3]);
    size_t pg = (size_t)getpagesize(), reg = 8 * pg;
    unsigned char *m = mmap(NULL, reg, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANON, -1, 0);
    if (m == MAP_FAILED || mprotect(m, pg, PROT_NONE) || mprotect(m + reg - pg, pg, PROT_NONE)) return 2;
    unsigned char *buf = malloc(1 << 16);
    long cases = 0, bad = 0;
    for (;;) {
        unsigned char h[17];
        if (fread(h, 1, 17, f) != 17) break;
        uint32_t K, n, pos, exp;
        memcpy(&K, h + 1, 4); memcpy(&n, h + 5, 4); memcpy(&pos, h + 9, 4); memcpy(&exp, h + 13, 4);
        if (fread(buf, 1, n, f) != n) return 2;
        if (h[0] != want || K != wantK) continue;
        unsigned char *lay[2] = { m + reg - pg - n, m + pg };
        for (int l = 0; l < 2; l++) {
            memcpy(lay[l], buf, n);
            ptrdiff_t cs[1][2];
            size_t r = rx_search(lay[l], n, pos, cs) ? (size_t)cs[0][0] : n;
            if (r != exp) { if (bad < 5) fprintf(stderr, "MISMATCH K %u n %u pos %u exp %u got %zu\n", K, n, pos, exp, r); bad++; }
        }
        cases++;
    }
    printf("artcheck class %d K %u: cases %ld x 2 layouts, mismatches %ld\n", want, wantK, cases, bad);
    return bad ? 1 : 0;
}
