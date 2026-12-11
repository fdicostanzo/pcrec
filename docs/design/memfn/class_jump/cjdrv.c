/* cjdrv.c -- classscan/csdrv.c plus two PASS-DOMINATED regimes (class_jump.md §3.1, §4.3).
 * GENERATED from csdrv.c by hand-copy with ONLY the two mode lines below added; every other line is
 * csdrv.c's (diff them). DIRECTIONAL evidence; not built by make.
 *   exactk: runs of exactly K class members, each followed by one ' ' (a match per K+1 bytes:
 *           every match's verify PASSES in full; job 711's hit-dense shape, memfn/docs/journal.md
 *           2026-11-20 20:35)
 *   solid:  every byte a class member (a match per K bytes, back to back)
 */
/* csdrv.c -- the classscan whole-search timing driver (NON-BINDING study; classscan.md §Timings).
 *
 * usage: t_ARM MODE CLASS K       CLASS: d | h | w (the members hitdense/nearmiss draw from)
 * Links one artifact's rx_search. FIND-ALL over a 1 MiB subject: pos = 0; while a match,
 * pos = its end. Where a regime holds no match this is neon_v's drv.c (one find-first call).
 * Subjects rand, eng, dlog, nmi_short are drv.c's generators byte for byte (srand(7));
 * hitdense: runs of K + rand()%(K+1) class members, each followed by one ' ';
 * nearmiss: runs of exactly K-1 class members, each followed by one ' ' (no match).
 * Timing: each repetition loops the whole find-all until >= 50 ms; 7 repetitions; prints the
 * median ns/B with min and max, and the match count (equal across arms: a cross-check).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <stdint.h>
#include <stddef.h>
extern int rx_search(const unsigned char *, size_t, size_t, ptrdiff_t (*)[2]);
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec * 1e9 + t.tv_nsec; }
static const char *members(char c)
{
    if (c == 'd') return "0123456789";
    if (c == 'h') return "0123456789abcdef";
    return "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ_abcdefghijklmnopqrstuvwxyz";
}
int main(int argc, char **argv)
{
    if (argc < 4) return 2;
    const char *mode = argv[1]; const char *M = members(argv[2][0]); size_t nm = strlen(M);
    long K = atol(argv[3]);
    size_t n = 1 << 20; unsigned char *b = malloc(n); const char *H = "0123456789abcdef"; srand(7);
    const char *e = "the quick brown fox jumps over a lazy dog and feeds cats on a beach, decade bad cafe 12 3 45 ";
    size_t i = 0;
    if (!strcmp(mode, "nmi_short")) { while (i < n) { int g = 1 + rand() % 8; for (int j = 0; j < g && i < n; j++) b[i++] = H[rand() % 16]; if (i < n) b[i++] = 'z'; } }
    else if (!strcmp(mode, "dlog")) { while (i < n) { int g = 1 + rand() % 4; for (int j = 0; j < g && i < n; j++) b[i++] = '0' + rand() % 10; int w = 1 + rand() % 5; for (int j = 0; j < w && i < n; j++) b[i++] = 'a' + rand() % 26; if (i < n) b[i++] = ' '; } }
    else if (!strcmp(mode, "hitdense")) { while (i < n) { long g = K + rand() % (K + 1); for (long j = 0; j < g && i < n; j++) b[i++] = M[rand() % nm]; if (i < n) b[i++] = ' '; } }
    else if (!strcmp(mode, "nearmiss")) { while (i < n) { for (long j = 0; j < K - 1 && i < n; j++) b[i++] = M[rand() % nm]; if (i < n) b[i++] = ' '; } }
    else if (!strcmp(mode, "exactk")) { while (i < n) { for (long j = 0; j < K && i < n; j++) b[i++] = M[rand() % nm]; if (i < n) b[i++] = ' '; } }
    else if (!strcmp(mode, "solid")) for (; i < n; i++) b[i] = M[rand() % nm];
    else if (!strcmp(mode, "eng")) for (; i < n; i++) b[i] = e[rand() % strlen(e)];
    else if (!strcmp(mode, "rand")) for (; i < n; i++) b[i] = rand() & 255;
    else { fprintf(stderr, "mode?\n"); return 2; }
    ptrdiff_t cs[1][2]; double r[7]; long hits = 0;
    for (int q = 0; q < 7; q++) {
        double t0 = now(); long it = 0;
        do {
            size_t pos = 0; long h = 0;
            while (pos <= n && rx_search(b, n, pos, cs)) { h++; pos = (size_t)cs[0][1]; }
            hits = h; it++;
        } while (now() - t0 < 5e7);
        r[q] = (now() - t0) / it / n;
    }
    for (int a = 0; a < 7; a++) for (int c = a + 1; c < 7; c++) if (r[c] < r[a]) { double x = r[a]; r[a] = r[c]; r[c] = x; }
    printf("%-10s %.6f ns/B (min %.6f max %.6f) matches %ld\n", mode, r[3], r[0], r[6], hits);
    return 0;
}
