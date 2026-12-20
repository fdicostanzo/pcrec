/* spansdes3: rev 2's admitted form TEXTS (LIBC forward; V1 sign and V1
 * not-in-one, both directions) run against fmg2's D27 forms oracle stream
 * (memfn/tests/g2/forms_oracle, stdin). Each record whose X a form admits is
 * run through that form; every read goes through a window checker against the
 * record's exact readable window [ok_lo, ok_hi); the result is compared with
 * the record's `exp`. -DPLANT=k selects a negative control (must FAIL):
 *   1 reverse store without the + 1        2 32-bit clz on the 64-bit word
 *   3 LIBC with no entry guard             4 forward bound n (end_back ignored)
 * Prints per-form counts and a last-line VERDICT. */
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#ifndef PLANT
#define PLANT 0
#endif

static uint8_t subj[8192];
static size_t m_len, ok_lo, ok_hi;
static unsigned long long bad_read;
static int rd_bad;

static uint8_t RD(size_t i)
{
    if (i < ok_lo || i >= ok_hi) { rd_bad = 1; return i < sizeof subj ? subj[i] : 0; }
    return subj[i];
}
/* the word load: vrun.c's idiom (memcpy, then the folded bswap), through the checker */
static uint64_t LDW(size_t i)
{
    uint8_t b[8];
    for (int k = 0; k < 8; k++) b[k] = RD(i + (size_t)k);
    uint64_t w;
    memcpy(&w, b, 8);
    if (__BYTE_ORDER__ != __ORDER_LITTLE_ENDIAN__) w = __builtin_bswap64(w);
    return w;
}
#define ONES 0x0101010101010101ULL
#define HIGH 0x8080808080808080ULL

/* LIBC forward: if (c + eb < n) { q = memchr(s + c, e, n - eb - c); c = q ? q - s : n - eb; } */
static size_t f_libc(size_t n, size_t eb, size_t c, int e)
{
#if PLANT == 3
    if (1) {
#elif PLANT == 4
    if (c < n) { eb = 0;
#else
    if (c + eb < n) {
#endif
        size_t len = n - eb - c;
        for (size_t i = 0; i < len && !rd_bad; i++) if (RD(c + i) == (uint8_t)e) return c + i;
        return n - eb;
    }
    return c;
}

/* V1, one shot. kind 0: X = [0x80,0xff] (m = w & HIGH); 1: X = [0x00,0x7f]
 * (m = ~w & HIGH); 2: X = not x (d = w ^ x * ONES). */
static int in_x(int kind, int x, uint8_t b)
{
    return kind == 0 ? b >= 0x80 : kind == 1 ? b < 0x80 : b != (uint8_t)x;
}
static uint64_t mask_of(int kind, int x, uint64_t w)
{
    return kind == 0 ? (w & HIGH) : kind == 1 ? (~w & HIGH) : (w ^ ((uint64_t)(uint8_t)x * ONES));
}
static size_t f_v1_fwd(int kind, int x, size_t n, size_t eb, size_t c)
{
    if (c + eb < n) {
        size_t N = n - eb;
        while (N - c >= 8) {
            uint64_t m = mask_of(kind, x, LDW(c));
            if (m) return c + ((size_t)__builtin_ctzll(m) >> 3);
            c += 8;
        }
        while (c < N && !in_x(kind, x, RD(c))) c++;
    }
    return c;
}
static size_t f_v1_rev(int kind, int x, size_t floor, size_t c)
{
    if (c > floor) {
        while (c - floor >= 8) {
            uint64_t m = mask_of(kind, x, LDW(c - 8));
#if PLANT == 1
            if (m) return c - 8 + ((size_t)(63 - __builtin_clzll(m)) >> 3);
#elif PLANT == 2
            if (m) return c - 8 + ((size_t)(31 - __builtin_clz((unsigned)m)) >> 3) + 1;
#else
            if (m) return c - 8 + ((size_t)(63 - __builtin_clzll(m)) >> 3) + 1;
#endif
            c -= 8;
        }
        while (c > floor && !in_x(kind, x, RD(c - 1))) c--;
    }
    return c;
}

static int hexv(int ch) { return ch <= '9' ? ch - '0' : (ch | 32) - 'a' + 10; }

int main(void)
{
    static uint8_t sets[4096][32];
    static char line[1 << 15];
    unsigned long long n_libc = 0, n_sign = 0, n_not = 0, fail = 0, cases = 0;
    while (fgets(line, sizeof line, stdin)) {
        if (line[0] == 'S') {
            unsigned id; char name[64], fl; char hex[80];
            if (sscanf(line, "S %u %63s %c %79s", &id, name, &fl, hex) != 4 || id >= 4096) continue;
            for (int k = 0; k < 32; k++) sets[id][k] = (uint8_t)(hexv(hex[2 * k]) << 4 | hexv(hex[2 * k + 1]));
        } else if (line[0] == 'U') {
            char *p = line + 2;
            m_len = strtoull(p, &p, 10);
            while (*p == ' ') p++;
            if (*p != '-') for (size_t i = 0; i < m_len; i++) subj[i] = (uint8_t)(hexv(p[2 * i]) << 4 | hexv(p[2 * i + 1]));
        } else if (line[0] == 'C') {
            char dir; unsigned set; size_t fl, n, eb, c, exp; char axis[16];
            if (sscanf(line, "C %c %u %zu %zu %zu %zu %zu %zu %zu %15s", &dir, &set, &fl, &n, &eb, &c,
                       &ok_lo, &ok_hi, &exp, axis) != 10) continue;
            cases++;
            const uint8_t *X = sets[set];
            int cnt = 0, first = -1, notx = -1;
            for (int b = 0; b < 256; b++) if (X[b >> 3] >> (b & 7) & 1) { cnt++; if (first < 0) first = b; } else notx = b;
            int sign = -1;
            if (cnt == 128) {
                int hi = 1, lo = 1;
                for (int b = 0; b < 256; b++) { int in = X[b >> 3] >> (b & 7) & 1; if (in != (b >= 0x80)) hi = 0; if (in != (b < 0x80)) lo = 0; }
                sign = hi ? 0 : lo ? 1 : -1;
            }
            size_t got;
            #define CHECK(cnt_) do { cnt_++; if (got != exp || rd_bad) { fail++; if (fail <= 5) fprintf(stderr, "FAIL %s got %zu exp %zu rd_bad %d: %s", #cnt_, got, exp, rd_bad, line); } } while (0)
            if (dir == 'F' && cnt == 1) { rd_bad = 0; got = f_libc(n, eb, c, first); CHECK(n_libc); }
            if (sign >= 0) {
                rd_bad = 0;
                got = dir == 'F' ? f_v1_fwd(sign, 0, n, eb, c) : f_v1_rev(sign, 0, fl, c);
                CHECK(n_sign);
            }
            if (cnt == 255) {
                rd_bad = 0;
                got = dir == 'F' ? f_v1_fwd(2, notx, n, eb, c) : f_v1_rev(2, notx, fl, c);
                CHECK(n_not);
            }
        }
    }
    printf("plant=%d cases=%llu libc_fwd=%llu v1_sign=%llu v1_notin=%llu failures=%llu\n",
           PLANT, cases, n_libc, n_sign, n_not, fail);
    printf("VERDICT: %s\n", fail ? "FAIL" : "PASS");
    return fail ? 1 : 0;
}
