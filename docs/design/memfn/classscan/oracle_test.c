/* oracle_test.c -- differential test of classscan.h's versions against python3 `re`
 * (NON-BINDING study; docs/design/memfn/classscan.md §Correctness).
 *
 * usage: oracle_test CASES.bin
 * Every case is run twice per version, once with the subject's LAST byte against a
 * PROT_NONE guard page and once with its FIRST byte just after one, so any read past
 * either end faults. CS_HEAP=1 instead runs each case on an exact-size malloc copy, for an
 * AddressSanitizer build (Apple clang -fsanitize=address). Exit 0 iff every version agrees with the oracle on every case.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <sys/mman.h>
#include <unistd.h>

static size_t g_K;
static unsigned char g_tab[32];
static unsigned char g_in[256];
#define CS_K g_K
#define CS_IN(x) (g_in[(unsigned char)(x)])
#define CS_TAB g_tab
#include "classscan.h"

/* the class members, stated here independently of the oracle's re text */
static int member(int cid, int b)
{
    switch (cid) {
    case 0: return b >= '0' && b <= '9';
    case 1: return (b >= '0' && b <= '9') || (b >= 'a' && b <= 'f');
    case 2: return (b >= '0' && b <= '9') || (b >= 'A' && b <= 'Z') || (b >= 'a' && b <= 'z') || b == '_';
    case 3: return b == 0x80;
    case 4: return b != 0;
    default: return 0;
    }
}

typedef size_t (*fn)(const unsigned char *, size_t, size_t);
static size_t vA(const unsigned char *s, size_t n, size_t p) { return cs_A(s, n, p); }
static size_t vB(const unsigned char *s, size_t n, size_t p) { return cs_B(s, n, p); }
static size_t vC(const unsigned char *s, size_t n, size_t p) { return cs_C(s, n, p); }
static size_t vC2(const unsigned char *s, size_t n, size_t p) { return cs_C2(s, n, p); }
static size_t vR(const unsigned char *s, size_t n, size_t p) { return cs_REF(s, n, p); }
static const struct { const char *name; fn f; } V[] = {
    { "A", vA }, { "B", vB }, { "C", vC }, { "C2", vC2 }, { "REF", vR },
};
#define NV (sizeof V / sizeof V[0])

int main(int argc, char **argv)
{
    if (argc < 2) return 2;
    const int heap = getenv("CS_HEAP") != NULL;
    FILE *f = fopen(argv[1], "rb");
    if (!f) { perror(argv[1]); return 2; }
    const size_t pg = (size_t)getpagesize();
    const size_t span = 4 * 4096 + 2 * pg;   /* n <= 3K+~60 <= 3060 < 4 pages */
    size_t reg = ((span + pg - 1) / pg + 2) * pg;
    unsigned char *m = mmap(NULL, reg, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANON, -1, 0);
    if (m == MAP_FAILED) return 2;
    /* layout: [guard][data ... ][guard] */
    unsigned char *lo_guard = m, *hi_guard = m + reg - pg;
    if (mprotect(lo_guard, pg, PROT_NONE) || mprotect(hi_guard, pg, PROT_NONE)) return 2;
    unsigned char *buf = malloc(1 << 16);
    long cases = 0, runs = 0, bad = 0;
    long per_k_min = 1L << 30;
    int lastcid = -1;
    for (;;) {
        unsigned char h[17];
        if (fread(h, 1, 17, f) != 17) break;
        int cid = h[0];
        uint32_t K, n, pos, exp;
        memcpy(&K, h + 1, 4); memcpy(&n, h + 5, 4); memcpy(&pos, h + 9, 4); memcpy(&exp, h + 13, 4);
        if (n > (1 << 16) || fread(buf, 1, n, f) != n) { fprintf(stderr, "bad record\n"); return 2; }
        if (n + 0 > reg - 2 * pg) { fprintf(stderr, "case too long %u\n", n); return 2; }
        if (cid != lastcid) {
            memset(g_tab, 0, 32);
            for (int b = 0; b < 256; b++) { g_in[b] = (unsigned char)member(cid, b); if (g_in[b]) g_tab[b >> 3] |= (unsigned char)(1u << (b & 7)); }
            lastcid = cid;
        }
        g_K = K;
        unsigned char *tail = hi_guard - n, *head = lo_guard + pg;
        unsigned char *hb = NULL;
        if (heap) {   /* the ASan layout: one exact-size heap copy (redzones both sides) */
            hb = malloc(n ? n : 1); memcpy(hb, buf, n); tail = head = hb;
        } else { memcpy(tail, buf, n); memcpy(head, buf, n); }
        for (size_t v = 0; v < NV; v++) {
            size_t a = V[v].f(tail, n, pos), b = V[v].f(head, n, pos);
            runs += 2;
            if (a != exp || b != exp) {
                if (bad < 10) {
                    fprintf(stderr, "MISMATCH %s class %d K %u n %u pos %u: expected %u, tail %zu head %zu\n  bytes:",
                            V[v].name, cid, K, n, pos, exp, a, b);
                    for (uint32_t i = 0; i < n && i < 200; i++) fprintf(stderr, " %02x", buf[i]);
                    fprintf(stderr, "\n");
                }
                bad++;
            }
        }
        free(hb);
        cases++;
        (void)per_k_min;
    }
    printf("oracle_test: cases %ld, version runs %ld (versions A B C C2 REF x 2 %s), mismatches %ld\n",
           cases, runs, heap ? "heap copies" : "guard layouts", bad);
    return bad ? 1 : 0;
}
