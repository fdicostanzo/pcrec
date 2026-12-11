/* cjcount.c -- R-6: the work each arm-4 composition does (class_jump.md §2.6), box-independent.
 * cjcount MODE CLASS K: per KiB of subject, the scalar membership loads (B's probe and head walks
 * included) and the block tests of B, cs_C4a (back-first), cs_C4b (forward-first) and cs_C4c
 * (jump back full width), find-all, checking every version's match count agrees. Built at one
 * CJ_HEAD (-DCJ_HEAD=H) and NEON width 16 (the counts at width 32 are the same walks in half the
 * blocks, roughly; the Linux job times W 32). The generators are count.c's (csdrv.c's), verbatim.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static size_t g_K;
static unsigned char g_in[256], g_tab[32];
static long g_sc, g_bk;
#define CS_K g_K
#define CS_IN(x) (g_sc++, g_in[(unsigned char)(x)])
#define CS_TAB g_tab
#define CJ_BLK() (g_bk++)
#include "cj.h"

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
    g_K = (size_t)atol(argv[3]);
    for (size_t i = 0; i < nm; i++) { unsigned char c = (unsigned char)M[i]; g_in[c] = 1; g_tab[c >> 3] |= (unsigned char)(1u << (c & 7)); }
    size_t n = 1 << 20; unsigned char *b = malloc(n); const char *H = "0123456789abcdef"; srand(7);
    const char *e = "the quick brown fox jumps over a lazy dog and feeds cats on a beach, decade bad cafe 12 3 45 ";
    size_t i = 0; long Kl = (long)g_K;
    if (!strcmp(mode, "nmi_short")) { while (i < n) { int g = 1 + rand() % 8; for (int j = 0; j < g && i < n; j++) b[i++] = H[rand() % 16]; if (i < n) b[i++] = 'z'; } }
    else if (!strcmp(mode, "dlog")) { while (i < n) { int g = 1 + rand() % 4; for (int j = 0; j < g && i < n; j++) b[i++] = '0' + rand() % 10; int w = 1 + rand() % 5; for (int j = 0; j < w && i < n; j++) b[i++] = 'a' + rand() % 26; if (i < n) b[i++] = ' '; } }
    else if (!strcmp(mode, "hitdense")) { while (i < n) { long g = Kl + rand() % (Kl + 1); for (long j = 0; j < g && i < n; j++) b[i++] = M[rand() % nm]; if (i < n) b[i++] = ' '; } }
    else if (!strcmp(mode, "nearmiss")) { while (i < n) { for (long j = 0; j < Kl - 1 && i < n; j++) b[i++] = M[rand() % nm]; if (i < n) b[i++] = ' '; } }
    else if (!strcmp(mode, "exactk")) { while (i < n) { for (long j = 0; j < Kl && i < n; j++) b[i++] = M[rand() % nm]; if (i < n) b[i++] = ' '; } }
    else if (!strcmp(mode, "solid")) for (; i < n; i++) b[i] = M[rand() % nm];
    else if (!strcmp(mode, "eng")) for (; i < n; i++) b[i] = e[rand() % strlen(e)];
    else if (!strcmp(mode, "rand")) for (; i < n; i++) b[i] = rand() & 255;
    else return 2;
    size_t (*V[4])(const unsigned char *, size_t, size_t) = { cs_B, cs_C4a, cs_C4b, cs_C4c };
    const char *name[4] = { "B", "4a", "4b", "4c" };
    long m0 = -1;
    printf("%s %s K=%zu head %d; per KiB of subject: scalar loads, blocks (W %d), bytes examined (loads + %d x blocks)\n",
           mode, argv[2], g_K, (int)(CJ_HEAD), (int)(CJ_W), (int)(CJ_W));   /* rev 2: the level's W (32 on x86) */
    for (int v = 0; v < 4; v++) {
        long m = 0; size_t pos = 0; g_sc = g_bk = 0;
        for (;;) { size_t r = V[v](b, n, pos); if (r >= n) break; m++; pos = r + g_K; }
        if (m0 < 0) m0 = m;
        else if (m != m0) { fprintf(stderr, "cjcount: match counts differ (%s)\n", name[v]); return 1; }
        printf("  %-2s matches %6ld  scalar %9.1f  blocks %8.1f  bytes %9.1f\n", name[v], m, g_sc / 1024.0, g_bk / 1024.0,
               (g_sc + (double)(CJ_W) * g_bk) / 1024.0);
    }
    return 0;
}
