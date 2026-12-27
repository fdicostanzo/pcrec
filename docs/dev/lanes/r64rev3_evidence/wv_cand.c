/* r64rev3 throwaway prototype (design evidence, never kit text): walk_vector.md
 * rev 3 §3.4.4's q16 level body in CANDIDATE terms, with V's lane-membership
 * test (window_vform.c vs_tbl_b: y = vqtbl2q_u8(t, x >> 3), the bit by the
 * 16-byte table `bb` through vqtbl1q_u8(bb, x & 7), vtstq_u8) instead of rev
 * 2's variable shift (r395 R8/R9), and the FIRST-lane reduction (vshrn by 4,
 * a 64-bit mask, ctz >> 2), checked against the OFF loop
 *     while (C + d < N && !member(S[C + d])) C++; return C;
 * The level body (rev 3 §3.4.4):
 *     if (C + d >= N || N - (C + d) < VW) return body(S, N, C);
 *     i = C + d; whole blocks while N - i >= VW: hit at p returns p - d;
 *     if (i == N) return N - d;
 *     one unmasked final block at N - VW; hit p returns p - d, else N - d.
 * Cells: d in {-3, -1, 0, 1, 2, 3, 9}; N 0..49; C from max(0, -d) (RAISE) to
 * N (search_from = N is admitted by every artifact's `search_from >
 * subject_length` test, r395 R1); 120 sets x 8 densities; texts drawn at the
 * set's density.
 * LAYOUT (argv[1]): U = a PROT_NONE page directly AFTER the subject's last
 * byte; L = one directly BEFORE its first byte; P = U plus the POISON (every
 * byte of S below C + d a member; the OFF value never reads them).
 * PLANT (argv[2]), one at a time:
 *   0     none (the base)
 *   1     the entry test's FIRST clause `C + d >= N ||` dropped (r395 R1)
 *   50    the second clause `< VW` -> `< VW - 1` (S5650)
 *   51    whole-block bound `N - i >= VW` -> `>= VW - 1` (S5651)
 *   54    the bit index `x & 7` -> `x >> 5` (S5654, on V's bb lookup)
 *   55    first lane by the highest set lane (S5655)
 *   59    `- d` dropped from a block hit's return (S5659)
 * Prints one line: layout, plant, cells, mismatches, and the cells at
 * (d > 0, C + d > N) and (N - q = VW - 1) as reach counts. A read past a
 * guard page ends the process with SIGBUS/SIGSEGV (rc 138/139).
 * Build: gcc-16 -O2 -Wall -Wextra wv_cand.c -o wv_cand   (arm64 only) */
#include <arm_neon.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <unistd.h>

#define VW 16
static int PLANT;
static uint8_t bm[32];
static const uint8_t bbits[16] = { 1, 2, 4, 8, 16, 32, 64, 128, 1, 2, 4, 8, 16, 32, 64, 128 };

static int member(unsigned x) { return bm[x >> 3] >> (x & 7) & 1; }

static size_t off(const unsigned char *s, size_t n, size_t c, long d)
{
    while ((size_t)((long)c + d) < n && !member(s[(long)c + d])) c++;
    return c;
}

static uint64_t blk(const unsigned char *p, uint8x16x2_t t, uint8x16_t bb)
{
    const uint8x16_t x = vld1q_u8(p);
    const uint8x16_t y = vqtbl2q_u8(t, vshrq_n_u8(x, 3));
    const uint8x16_t ix = PLANT == 54 ? vshrq_n_u8(x, 5) : vandq_u8(x, vdupq_n_u8(7));
    const uint8x16_t z = vqtbl1q_u8(bb, ix);
    return vget_lane_u64(vreinterpret_u64_u8(vshrn_n_u16(vreinterpretq_u16_u8(vtstq_u8(y, z)), 4)), 0);
}

static size_t lane(uint64_t m)
{
    return PLANT == 55 ? (size_t)(63 - __builtin_clzll(m)) >> 2 : (size_t)__builtin_ctzll(m) >> 2;
}

static size_t lvl(const unsigned char *s, size_t n, size_t c, long d)
{
    const size_t q = (size_t)((long)c + d);
    const size_t entry = PLANT == 50 ? VW - 1 : VW;
    if ((PLANT != 1 && q >= n) || n - q < entry) return off(s, n, c, d);
    const uint8x16x2_t t = { { vld1q_u8(bm), vld1q_u8(bm + 16) } };
    const uint8x16_t bb = vld1q_u8(bbits);
    const size_t bw = PLANT == 51 ? VW - 1 : VW;
    size_t i = q;
    for (; n - i >= bw; i += VW) {
        uint64_t m = blk(s + i, t, bb);
        if (m) return (size_t)((long)(i + lane(m)) - (PLANT == 59 ? 0 : d));
    }
    if (i == n) return (size_t)((long)n - d);
    uint64_t m = blk(s + (n - VW), t, bb);
    return m ? (size_t)((long)(n - VW + lane(m)) - d) : (size_t)((long)n - d);
}

static uint64_t rs = 88172645463325252ull;
static unsigned rnd(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return (unsigned)(rs >> 11); }

int main(int argc, char **argv)
{
    if (argc != 3) { fprintf(stderr, "usage: wv_cand U|L|P PLANT\n"); return 2; }
    const char lay = argv[1][0];
    PLANT = atoi(argv[2]);
    const long pg = sysconf(_SC_PAGESIZE);
    unsigned char *region = mmap(NULL, (size_t)(3 * pg), PROT_READ | PROT_WRITE,
                                 MAP_PRIVATE | MAP_ANON, -1, 0);
    if (region == MAP_FAILED) return 2;
    mprotect(region, (size_t)pg, PROT_NONE);
    mprotect(region + 2 * pg, (size_t)pg, PROT_NONE);
    static const long ds[] = { -3, -1, 0, 1, 2, 3, 9 };
    static const unsigned dens[] = { 0, 2, 8, 32, 64, 128, 192, 250 };
    unsigned long cells = 0, bad = 0, reach_over = 0, reach_vw1 = 0;
    for (unsigned set = 0; set < 120; set++) {
        memset(bm, 0, 32);
        unsigned nr = 1 + rnd() % 4;          /* 1..4 ranges, or a random bitmap */
        if (set % 3 == 2) for (unsigned x = 0; x < 256; x++) { if (rnd() % 5 == 0) bm[x >> 3] |= (uint8_t)(1u << (x & 7)); }
        else for (unsigned r = 0; r < nr; r++) {
            unsigned a = rnd() % 256, w = rnd() % 12;
            for (unsigned x = a; x <= a + w && x < 256; x++) bm[x >> 3] |= (uint8_t)(1u << (x & 7));
        }
        unsigned mem[256], nm = 0, non[256], nn = 0;
        for (unsigned x = 0; x < 256; x++) { if (member(x)) mem[nm++] = x; else non[nn++] = x; }
        if (!nm || !nn) continue;
        for (unsigned di = 0; di < sizeof dens / sizeof dens[0]; di++)
            for (size_t n = 0; n <= 49; n++) {
                unsigned char *s = lay == 'L' ? region + pg : region + 2 * pg - n;
                unsigned char text[64];
                for (size_t j = 0; j < n; j++)
                    text[j] = (unsigned char)(rnd() % 256 < dens[di] ? mem[rnd() % nm] : non[rnd() % nn]);
                for (size_t k = 0; k < sizeof ds / sizeof ds[0]; k++) {
                    const long d = ds[k];
                    for (size_t c = d < 0 ? (size_t)-d : 0; c <= n; c++) {
                        memcpy(s, text, n);
                        const size_t q = (size_t)((long)c + d);
                        if (lay == 'P') for (size_t j = 0; j < q && j < n; j++) s[j] = (unsigned char)mem[j % nm];
                        size_t want = off(s, n, c, d), got = lvl(s, n, c, d);
                        cells++;
                        if (d > 0 && q > n) reach_over++;
                        if (q < n && n - q == VW - 1) reach_vw1++;
                        if (got != want) {
                            if (!bad) fprintf(stderr, "first: n %zu C %zu d %ld got %zu want %zu\n", n, c, d, got, want);
                            bad++;
                        }
                    }
                }
            }
    }
    printf("layout %c plant %d cells %lu mismatches %lu reach(d>0,C+d>N) %lu reach(N-q=VW-1) %lu\n",
           lay, PLANT, cells, bad, reach_over, reach_vw1);
    return bad ? 1 : 0;
}
