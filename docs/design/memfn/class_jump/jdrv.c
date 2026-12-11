/* jdrv.c ALPHA TRIALS MAXN [SEED] -- find-all on the UNMODIFIED artifact (ro_search) and the spliced one
 * (rj_search), compared at EVERY resume position (r216 SOUND's drv.c method), with the subject placed
 * against a PROT_NONE guard page: odd trials END at the guard (s + n = guard), even trials START right after
 * one (s - 1 = guard), so a read past s + n or below s faults. Subjects: random over ALPHA, n < MAXN, plus
 * every 8th trial a run-structured subject (members of ALPHA's first half in runs, so windows PASS and fail
 * near K). Prints `runs R mismatches M`. Directional evidence for class_jump.md rev 2; never built by make. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include <sys/mman.h>
#include <unistd.h>
int ro_search(const unsigned char *, size_t, size_t, ptrdiff_t (*)[2]);
int rj_search(const unsigned char *, size_t, size_t, ptrdiff_t (*)[2]);
static unsigned long long st = 88172645463325252ull;   /* xorshift64: no libc rand(), box-independent */
static unsigned rnd(void) { st ^= st << 13; st ^= st >> 7; st ^= st << 17; return (unsigned)(st >> 11); }
int main(int argc, char **argv)
{
    const char *alpha = argv[1]; size_t na = strlen(alpha);
    int trials = atoi(argv[2]); size_t maxn = (size_t)atoi(argv[3]);
    if (argc > 4) st ^= strtoull(argv[4], 0, 10) * 0x9E3779B97F4A7C15ull;
    size_t pg = (size_t)sysconf(_SC_PAGESIZE), span = ((maxn + pg - 1) / pg + 1) * pg;
    unsigned char *m = mmap(0, span + 2 * pg, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANON, -1, 0);
    if (m == MAP_FAILED) return 2;
    mprotect(m, pg, PROT_NONE);
    mprotect(m + pg + span, pg, PROT_NONE);
    long bad = 0, runs = 0;
    for (int t = 0; t < trials; t++) {
        size_t n = rnd() % maxn;
        unsigned char *s = (t & 1) ? m + pg + span - n : m + pg;
        if (t % 8 == 7) {        /* runs of members (first half of ALPHA) broken by one other letter */
            size_t h = na / 2 ? na / 2 : 1, i = 0;
            while (i < n) { size_t L = rnd() % 48; for (size_t j = 0; j < L && i < n; j++) s[i++] = (unsigned char)alpha[rnd() % h];
                            if (i < n) s[i++] = (unsigned char)alpha[h + rnd() % (na - h)]; }
        } else
            for (size_t i = 0; i < n; i++) s[i] = (unsigned char)alpha[rnd() % na];
        size_t pos = 0;
        for (;;) {
            ptrdiff_t a[8][2], b[8][2];
            int ra = ro_search(s, n, pos, a), rb = rj_search(s, n, pos, b);
            runs++;
            if (ra != rb || (ra > 0 && (a[0][0] != b[0][0] || a[0][1] != b[0][1]))) {
                if (bad < 2) { printf("MISMATCH n=%zu pos=%zu ref=%d[%td,%td] jump=%d[%td,%td] s=", n, pos, ra, a[0][0], a[0][1], rb, b[0][0], b[0][1]); fwrite(s, 1, n, stdout); printf("\n"); }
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
