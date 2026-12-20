/* spansdes2 splice driver: every search_from of every subject through rx_search; prints a hash of every answer
 * (rc, span) and the count. Subjects: mode 0 (view sites) every string of length <= 8 over {a,b,x,\n,c} plus 20,000
 * random strings of length 0..400 over {a,b,x,\n,c,' '} with long runs; mode 1 (priming) 4,000 subjects of x-runs
 * (lengths 0..700, the priming bound 300 and its neighbours over-weighted) mixed with c, y, a.
 * build: gcc-16 -O2 -Dmain=rx_emitted_main ARTIFACT.c drv.c ; run: ./a.out MODE */
#undef main  /* the artifact is built with -Dmain=rx_emitted_main; this file owns main */
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int rx_search(const unsigned char *subject, size_t subject_length, size_t search_from, ptrdiff_t (*caps)[2]);
static uint64_t H = 1469598103934665603ull, N;
static void mix(uint64_t v) { H = (H ^ v) * 1099511628211ull; }
static void run(const unsigned char *s, size_t len)
{
    unsigned char *b = malloc(len ? len : 1);
    memcpy(b, s, len);
    for (size_t f = 0; f <= len; f++) {
        ptrdiff_t caps[64][2] = { { 0 } };
        int rc = rx_search(b, len, f, caps);
        mix((uint64_t)rc); mix((uint64_t)caps[0][0]); mix((uint64_t)caps[0][1]); N++;
    }
    free(b);
}
static uint64_t r = 88172645463325252ull;
static unsigned rnd(void) { r ^= r << 13; r ^= r >> 7; r ^= r << 17; return (unsigned)r; }
int main(int argc, char **argv)
{
    int mode = argc > 1 ? atoi(argv[1]) : 0;
    static unsigned char s[4096];
    if (mode == 0) {
        const unsigned char A[] = { 'a', 'b', 'x', '\n', 'c' };
        for (int len = 0; len <= 8; len++) {
            unsigned long tot = 1;
            for (int i = 0; i < len; i++) tot *= 5;
            for (unsigned long code = 0; code < tot; code++) {
                unsigned long k = code;
                for (int i = 0; i < len; i++) { s[i] = A[k % 5]; k /= 5; }
                run(s, (size_t)len);
            }
        }
        const unsigned char B[] = { 'a', 'b', 'x', '\n', 'c', ' ' };
        for (int i = 0; i < 20000; i++) {
            size_t len = rnd() % 401, p = 0;
            while (p < len) {
                unsigned char ch = B[rnd() % 6];
                size_t run_ = rnd() % 4 ? 1 : rnd() % 200;
                while (run_-- && p < len) s[p++] = ch;
            }
            run(s, len);
        }
    } else {
        const size_t X[] = { 0, 1, 7, 8, 9, 63, 64, 65, 290, 298, 299, 300, 301, 302, 310, 600, 700 };
        for (int i = 0; i < 4000; i++) {
            size_t p = 0, len = 0;
            int blocks = 1 + rnd() % 4;
            for (int bl = 0; bl < blocks; bl++) {
                size_t nx = rnd() % 3 ? X[rnd() % (sizeof X / sizeof X[0])] : rnd() % 701;
                for (size_t j = 0; j < nx && p < 3800; j++) s[p++] = 'x';
                const unsigned char T[] = { 'c', 'y', 'a', 'c' };
                int nt = 1 + rnd() % 5;
                for (int j = 0; j < nt && p < 3800; j++) s[p++] = T[rnd() % 4];
            }
            len = p;
            run(s, len);
        }
    }
    printf("answers=%llu hash=%016llx\n", (unsigned long long)N, (unsigned long long)H);
    return 0;
}
