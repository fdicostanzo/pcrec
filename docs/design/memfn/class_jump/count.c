/* count.c -- per-probe work of A, B0 (D-hors) and B in classscan's regimes (class_jump.md §3.1).
 *
 * DIRECTIONAL evidence; not built by make. Counts, not clocks: the counts are box-independent.
 * usage: count MODE CLASS K     (MODE, CLASS as cjdrv.c: csdrv.c's generators byte for byte, plus exactk, solid)
 * Find-all over 1 MiB as csdrv does (pos = match end). Per version: byte LOADS (probe + skip +
 * verify reads), PROBES (B0/B: window-end reads; A: skip-loop stops), VERIFY bytes, the
 * failed verifies and the mean advance after one (adv/fail), dependent table loads
 * (B0's sh[b]), matches. The versions are classscan.h's A and B and splice.py's B0 transplant
 * (probe c+K-1; a non-member shifts K, a member verifies c..c+K-2 front to back, then shifts
 * sh[member] = 1), each instrumented by counters only.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>

static unsigned char in[256];
static size_t K;
static struct { long loads, probes, vbytes, fails, fadv, dep, matches; } c[3];
/* R-5: B's back-walk distance per probe hit: d = bytes the walk reads (the miss included; a proved window:
 * its unremembered span). hist[i]: d in (2^(i-1), 2^i], hist[0]: d = 0 (nothing left to walk). */
static long hist[12], hits, proved, dsum;

static size_t vA(const unsigned char *s, size_t n, size_t pos)
{
    size_t p = pos;
    for (;;) {
        while (p < n && (c[0].loads++, !in[s[p]])) p++;
        if (!(p + K - 1 < n)) break;
        c[0].probes++;
        size_t j = 1;
        while (j < K && (c[0].loads++, c[0].vbytes++, in[s[p + j]])) j++;
        if (j == K) return p;
        c[0].fails++; c[0].fadv += 1;
        p++;
    }
    return n;
}
static size_t vB0(const unsigned char *s, size_t n, size_t pos)
{
    size_t p = pos;
    for (;;) {
        if (!(p + K - 1 < n)) break;
        unsigned char b = s[p + K - 1];
        c[1].loads++; c[1].probes++;
        size_t sh = in[b] ? 1 : K;
        if (!in[b]) { c[1].dep++; p += sh; continue; }
        size_t j = 0;
        while (j < K - 1 && (c[1].loads++, c[1].vbytes++, in[s[p + j]])) j++;
        if (j == K - 1) return p;
        c[1].fails++; c[1].dep++; c[1].fadv += (long)sh;
        p += sh;
    }
    return n;
}
static size_t vB(const unsigned char *s, size_t n, size_t pos)
{
    if (n < K) return n;
    const size_t last = n - K;
    size_t p = pos, g = pos;
    while (p <= last) {
        const size_t e = p + K - 1;
        c[2].loads++; c[2].probes++;
        if (!in[s[e]]) { p = e + 1; g = p; continue; }
        const size_t lo = g > p ? g : p;
        size_t q = e;
        while (q > lo && (c[2].loads++, c[2].vbytes++, in[s[q - 1]])) q--;
        {   const long d = q == lo ? (long)(e - lo) : (long)(e - q + 1);
            int bk = 0; while (bk < 11 && (1L << bk) < d) bk++;
            if (d) bk++; if (bk > 11) bk = 11;
            hist[bk]++; hits++; dsum += d; if (q == lo) proved++; }
        if (q == lo) return p;
        c[2].fails++; c[2].fadv += (long)(q - p);
        g = e + 1;
        p = q;
    }
    return n;
}

static const char *members(char x)
{
    if (x == 'd') return "0123456789";
    if (x == 'h') return "0123456789abcdef";
    return "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ_abcdefghijklmnopqrstuvwxyz";
}
int main(int argc, char **argv)
{
    if (argc < 4) return 2;
    const char *mode = argv[1]; const char *M = members(argv[2][0]); size_t nm = strlen(M);
    K = (size_t)atol(argv[3]);
    for (size_t i = 0; i < nm; i++) in[(unsigned char)M[i]] = 1;
    /* csdrv.c's generators, byte for byte */
    size_t n = 1 << 20; unsigned char *b = malloc(n); const char *H = "0123456789abcdef"; srand(7);
    const char *e = "the quick brown fox jumps over a lazy dog and feeds cats on a beach, decade bad cafe 12 3 45 ";
    size_t i = 0; long Kl = (long)K;
    if (!strcmp(mode, "nmi_short")) { while (i < n) { int g = 1 + rand() % 8; for (int j = 0; j < g && i < n; j++) b[i++] = H[rand() % 16]; if (i < n) b[i++] = 'z'; } }
    else if (!strcmp(mode, "dlog")) { while (i < n) { int g = 1 + rand() % 4; for (int j = 0; j < g && i < n; j++) b[i++] = '0' + rand() % 10; int w = 1 + rand() % 5; for (int j = 0; j < w && i < n; j++) b[i++] = 'a' + rand() % 26; if (i < n) b[i++] = ' '; } }
    else if (!strcmp(mode, "hitdense")) { while (i < n) { long g = Kl + rand() % (Kl + 1); for (long j = 0; j < g && i < n; j++) b[i++] = M[rand() % nm]; if (i < n) b[i++] = ' '; } }
    else if (!strcmp(mode, "nearmiss")) { while (i < n) { for (long j = 0; j < Kl - 1 && i < n; j++) b[i++] = M[rand() % nm]; if (i < n) b[i++] = ' '; } }
    else if (!strcmp(mode, "exactk")) { while (i < n) { for (long j = 0; j < Kl && i < n; j++) b[i++] = M[rand() % nm]; if (i < n) b[i++] = ' '; } }
    else if (!strcmp(mode, "solid")) for (; i < n; i++) b[i] = M[rand() % nm];
    else if (!strcmp(mode, "eng")) for (; i < n; i++) b[i] = e[rand() % strlen(e)];
    else if (!strcmp(mode, "rand")) for (; i < n; i++) b[i] = rand() & 255;
    else return 2;
    size_t (*V[3])(const unsigned char *, size_t, size_t) = { vA, vB0, vB };
    const char *name[3] = { "A", "B0", "B" };
    long m0 = -1;
    for (int v = 0; v < 3; v++) {
        size_t pos = 0;
        for (;;) { size_t r = V[v](b, n, pos); if (r >= n) break; c[v].matches++; pos = r + K; }
        if (m0 < 0) m0 = c[v].matches;
        else if (c[v].matches != m0) { fprintf(stderr, "count: match counts differ\n"); return 1; }
    }
    printf("%s %s K=%zu matches %ld; counts per KiB of subject\n", mode, argv[2], K, m0);
    printf("  %-3s %9s %9s %9s %9s %10s %9s\n", "ver", "loads", "probes", "vbytes", "vfails", "adv/fail", "dep-ld");
    for (int v = 0; v < 3; v++)
        printf("  %-3s %9.1f %9.1f %9.1f %9.1f %10.2f %9.1f\n", name[v], c[v].loads / 1024.0, c[v].probes / 1024.0,
               c[v].vbytes / 1024.0, c[v].fails / 1024.0, c[v].fails ? (double)c[v].fadv / (double)c[v].fails : 0.0,
               c[v].dep / 1024.0);
    printf("  B back walk: hits/KiB %.1f proved %.3f mean d %.2f; P(d<=1) %.3f P(d<=2) %.3f P(d<=4) %.3f P(d<=8) %.3f P(d>16) %.3f\n",
           hits / 1024.0, hits ? (double)proved / hits : 0.0, hits ? (double)dsum / hits : 0.0,
           hits ? (double)(hist[0] + hist[1]) / hits : 0.0, hits ? (double)(hist[0] + hist[1] + hist[2]) / hits : 0.0,
           hits ? (double)(hist[0] + hist[1] + hist[2] + hist[3]) / hits : 0.0,
           hits ? (double)(hist[0] + hist[1] + hist[2] + hist[3] + hist[4]) / hits : 0.0,
           hits ? 1.0 - (double)(hist[0] + hist[1] + hist[2] + hist[3] + hist[4] + hist[5]) / hits : 0.0);
    printf("  B back hist (d=0,1,2,3-4,5-8,..,>512):");
    for (int i = 0; i < 12; i++) printf(" %ld", hist[i]);
    printf("\n");
    return 0;
}
