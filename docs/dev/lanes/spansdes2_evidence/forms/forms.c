/* spansdes2 FORMS PROTOTYPE (spans_design.md rev 1, "The forms"): every form written from the rev 1 TEXT, run
 * against the plain loop EXHAUSTIVELY over a borrow-triggering alphabet (each member, member ^ 1, 0x00, 0x80, 0xff),
 * in BOTH directions, with the cursor past the bound at entry (c = end + 1 forward, c = floor - 1 reverse), and over
 * structured subjects of lengths 10..600. Every byte the form reads goes through a checker of the stated window
 * (forward [c, n - end_back), reverse [floor, c)); a read outside it is counted as a failure (OOB).
 *
 * THE BOUND (rev 1): forward, `more` holds at c iff c + end_back < n (n, end_back: the existing `n` hook and the
 * existing `end_back` field, PcrecFind's spelling); reverse, iff c > floor (the existing `floor` hook). Every form
 * opens with that exit; `n - end_back` is formed only inside it (no wrap).
 *
 * ADMITTED forms (rev 1's rows): LIBC (D1, forward, |EXIT| 1), PAIR (forward, |EXIT| 2; ofs_pair_text's leapfrog,
 * one shot), WORD (sign EXIT, sign STAY, not-in-one-byte STAY; both directions).
 * RECORDED, NOT ADMITTED (prototyped so their exact tests are on record): reverse EXIT |EXIT| <= 3 by the exact zero
 * test; not-in-STAY |STAY| 2..3 by the exact non-zero test.
 * NEGATIVE CONTROLS (rev 0's text; the harness must FAIL them): reverse EXIT by classic haszero + clz (F1);
 * not-in-STAY by haszero-complement, forward and reverse (F2).
 *
 * The reference loops index the subject directly (no shared helper with the forms).
 * build: gcc-16 -O2 -o forms forms.c ; run: ./forms (prints one line per form and set, then the VERDICT line) */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define L8 0x0101010101010101ull
#define H8 0x8080808080808080ull
#define M7 0x7f7f7f7f7f7f7f7full

/* ---- the read-window checker (the forms read only through these) -------------------------------------------- */
static size_t g_lo, g_hi;
static unsigned long long g_oob;
static unsigned char RD(const unsigned char *s, size_t i)
{
    if (i < g_lo || i >= g_hi) g_oob++;
    return s[i];
}
static uint64_t LD(const unsigned char *s, size_t i)       /* vrun.c's idiom: memcpy, folded bswap (D155) */
{
    if (i < g_lo || i + 8 > g_hi) g_oob++;
    uint64_t w;
    memcpy(&w, s + i, 8);
    if (__BYTE_ORDER__ != __ORDER_LITTLE_ENDIAN__) w = __builtin_bswap64(w);
    return w;
}
static const void *MEMCHR(const unsigned char *s, size_t at, int ch, size_t len)
{
    if (len > ((size_t)1 << 32)) { g_oob++; return NULL; }   /* a wrapped length: never call it */
    if (len && (at < g_lo || at + len > g_hi)) g_oob++;
    return memchr(s + at, ch, len);
}
static uint64_t zero_exact(uint64_t v)   { return ~(((v & M7) + M7) | v) & H8; }   /* vrun.c:574's test */
static uint64_t nonzero_exact(uint64_t v) { return (((v & M7) + M7) | v) & H8; }
static uint64_t haszero_classic(uint64_t v) { return (v - L8) & ~v & H8; }          /* rev 0's (borrow) */

/* ---- a set under test ---------------------------------------------------------------------------------------- */
typedef struct {
    const char *name;
    int k;                    /* members listed (EXIT members for EXIT forms, STAY members for STAY forms) */
    unsigned char mem[3];
    int kind;                 /* 0: the listed bytes are EXIT; 1: the listed bytes are STAY;
                                 2: EXIT = [0x80, 0xff]; 3: STAY = [0x80, 0xff] */
} set_t;
static unsigned char g_stay[256];             /* the reference's table, built from the set's definition */
static const set_t *g_set;
static void build_stay(const set_t *t)
{
    for (int b = 0; b < 256; b++) {
        int listed = 0;
        for (int i = 0; i < t->k; i++) listed |= t->mem[i] == b;
        g_stay[b] = t->kind == 0 ? !listed : t->kind == 1 ? listed : t->kind == 2 ? b < 0x80 : b >= 0x80;
    }
    g_set = t;
}
static int stay_of(unsigned char b)          /* the forms' own byte predicate (tails), from the set's text */
{
    const set_t *t = g_set;
    if (t->kind == 2) return !(b & 0x80);
    if (t->kind == 3) return !!(b & 0x80);
    int listed = 0;
    for (int i = 0; i < t->k; i++) listed |= t->mem[i] == b;
    return t->kind == 0 ? !listed : listed;
}

/* ---- the plain loops (the reference: `while (more && member) step;`) ------------------------------------------ */
static size_t plain_fwd(const unsigned char *s, size_t c, size_t n, int eb)
{
    while (c + (size_t)eb < n && g_stay[s[c]]) c++;
    return c;
}
static size_t plain_rev(const unsigned char *s, size_t c, size_t fl)
{
    while (c > fl && g_stay[s[c - 1]]) c--;
    return c;
}

/* ---- ADMITTED: LIBC (row D1 on an ADVANCE site), forward, |EXIT| 1 ------------------------------------------- */
static size_t f_libc(const unsigned char *s, size_t c, size_t n, int eb)
{
    if (c + (size_t)eb < n) {
        const void *q_ = MEMCHR(s, c, g_set->mem[0], n - (size_t)eb - c);
        c = q_ ? (size_t)((const unsigned char *)q_ - s) : n - (size_t)eb;
    }
    return c;
}

/* ---- NEGATIVE CONTROL (rev 0's text, F3): `memchr` bounded by `end` with no entry exit ----------------------- */
static size_t c_libc_noguard(const unsigned char *s, size_t c, size_t n, int eb)
{
    size_t end = n - (size_t)eb;                 /* rev 0: the view's n - 1 folded into `end`, no guard */
    const void *q_ = MEMCHR(s, c, g_set->mem[0], end - c);
    return q_ ? (size_t)((const unsigned char *)q_ - s) : end;
}

/* ---- ADMITTED: PAIR (ofs_pair_text's leapfrog, one shot: at = c, the frontiers fresh, miss = the end) ---------- */
static size_t f_pair(const unsigned char *s, size_t c, size_t n, int eb)
{
    if (!(c + (size_t)eb < n)) return c;
    const size_t N = n - (size_t)eb;
    const int m[2] = { g_set->mem[0], g_set->mem[1] };
    size_t ha = 0, hb = 0, wa = 128, wb = 128, cand;
    if (ha < c) ha = c;
    if (hb < c) hb = c;
    for (;;) {
        if (ha <= hb) {
            size_t e = N - ha > wa ? ha + wa : N;
            if (e == ha || RD(s, ha) == m[0]) break;
            const void *q = MEMCHR(s, ha, m[0], e - ha);
            if (q) { ha = (size_t)((const unsigned char *)q - s); if (ha <= hb) break; } else { ha = e; wa += wa; }
        } else {
            size_t e = N - hb > wb ? hb + wb : N;
            if (RD(s, hb) == m[1]) break;
            const void *q = MEMCHR(s, hb, m[1], e - hb);
            if (q) { hb = (size_t)((const unsigned char *)q - s); if (hb < ha) break; } else { hb = e; wb += wb; }
        }
    }
    cand = ha < hb ? ha : hb;
    return cand;                       /* cand <= N: N itself is the miss (the run reaches the end) */
}

/* ---- WORD: one 8-byte exact word test per form, lowest by ctz forward, highest by clz reverse ------------------ */
typedef uint64_t (*mask_fn)(uint64_t w);      /* a flag (0x80 of the byte, or any bit of it) for every EXIT byte */
static uint64_t m_sign_exit(uint64_t w) { return w & H8; }                          /* EXIT = [0x80, 0xff] */
static uint64_t m_sign_stay(uint64_t w) { return ~w & H8; }                         /* STAY = [0x80, 0xff] */
static uint64_t m_not1(uint64_t w) { return w ^ (g_set->mem[0] * L8); }             /* STAY = {x}: raw XOR   */
static uint64_t x_rev_exit_exact(uint64_t w)                                        /* EXIT k <= 3: zero test */
{
    uint64_t m = 0;
    for (int i = 0; i < g_set->k; i++) m |= zero_exact(w ^ (g_set->mem[i] * L8));
    return m;
}
static uint64_t x_notin_exact(uint64_t w)                                           /* STAY k <= 3: non-zero */
{
    uint64_t m = H8;
    for (int i = 0; i < g_set->k; i++) m &= nonzero_exact(w ^ (g_set->mem[i] * L8));
    return m;
}
static uint64_t c_rev_exit_haszero(uint64_t w)                                      /* rev 0 (F1) */
{
    uint64_t m = 0;
    for (int i = 0; i < g_set->k; i++) m |= haszero_classic(w ^ (g_set->mem[i] * L8));
    return m;
}
static uint64_t c_notin_hzc(uint64_t w)                                             /* rev 0 (F2) */
{
    uint64_t m = 0;
    for (int i = 0; i < g_set->k; i++) m |= haszero_classic(w ^ (g_set->mem[i] * L8));
    return ~m & H8;
}
static mask_fn g_mask;
static size_t f_word_fwd(const unsigned char *s, size_t c, size_t n, int eb)
{
    if (!(c + (size_t)eb < n)) return c;
    const size_t end = n - (size_t)eb;
    while (end - c >= 8) {
        uint64_t m = g_mask(LD(s, c));
        if (m) return c + ((size_t)__builtin_ctzll(m) >> 3);
        c += 8;
    }
    while (c < end && stay_of(RD(s, c))) c++;
    return c;
}
static size_t f_word_rev(const unsigned char *s, size_t c, size_t fl)
{
    if (!(c > fl)) return c;
    while (c - fl >= 8) {
        uint64_t m = g_mask(LD(s, c - 8));
        if (m) return c - 8 + ((size_t)(63 - __builtin_clzll(m)) >> 3) + 1;
        c -= 8;
    }
    while (c > fl && stay_of(RD(s, c - 1))) c--;
    return c;
}

/* ---- the harness ----------------------------------------------------------------------------------------------- */
#define BUF 700
static unsigned char g_buf[BUF + 64];
typedef size_t (*fwd_fn)(const unsigned char *, size_t, size_t, int);
typedef struct { unsigned long long calls, fail, oob; size_t ex_c, ex_n, ex_len; int ex_eb; } tally;

static void one_fwd(fwd_fn f, const unsigned char *s, size_t c, size_t n, int eb, size_t len, tally *t)
{
    size_t want = plain_fwd(s, c, n, eb);
    g_lo = c; g_hi = c + (size_t)eb < n ? n - (size_t)eb : c;
    unsigned long long o0 = g_oob;
    size_t got = f(s, c, n, eb);
    t->calls++;
    if (g_oob != o0) t->oob++;
    if (got != want || g_oob != o0) {
        if (!t->fail++) { t->ex_c = c; t->ex_n = n; t->ex_eb = eb; t->ex_len = len; }
    }
}
static void one_rev(const unsigned char *s, size_t c, size_t fl, size_t len, tally *t)
{
    size_t want = plain_rev(s, c, fl);
    g_lo = fl; g_hi = c > fl ? c : fl;
    unsigned long long o0 = g_oob;
    size_t got = f_word_rev(s, c, fl);
    t->calls++;
    if (g_oob != o0) t->oob++;
    if (got != want || g_oob != o0) {
        if (!t->fail++) { t->ex_c = c; t->ex_n = fl; t->ex_eb = -1; t->ex_len = len; }
    }
}
/* every (c, n, end_back) for a forward form, every (c, floor) for a reverse one, over subject s[0..len) */
static void all_pairs(fwd_fn f, int rev, const unsigned char *s, size_t len, tally *t)
{
    if (!rev) {
        for (size_t n = 0; n <= len; n++)
            for (int eb = 0; eb <= 1; eb++)
                for (size_t c = 0; c <= n + 1; c++) one_fwd(f, s, c, n, eb, len, t);
    } else {
        for (size_t fl = 0; fl <= len; fl++)
            for (size_t c = fl ? fl - 1 : 0; c <= len; c++) one_rev(s, c, fl, len, t);
    }
}
/* lengths 10..600: one or no exit byte at chosen positions in a run of STAY bytes, plus random subjects; the
   cursors and bounds at the edges of the 8-byte words, the 128-byte PAIR look-ahead and the subject ends */
static unsigned long long g_rng = 88172645463325252ull;
static unsigned rnd(void) { g_rng ^= g_rng << 13; g_rng ^= g_rng >> 7; g_rng ^= g_rng << 17; return (unsigned)g_rng; }
static void structured(fwd_fn f, int rev, const unsigned char *alpha, int na, tally *t)
{
    unsigned char stayb = 0, exitb[8];
    int nexit = 0;
    for (int i = 0; i < na; i++) {
        if (g_stay[alpha[i]]) stayb = alpha[i];
        else exitb[nexit++] = alpha[i];
    }
    for (size_t L = 10; L <= 600; L++) {
        const size_t P[] = { 0, 1, 7, 8, 9, 63, 64, 65, 127, 128, 129, 255, 256, 257, L / 2, L - 9, L - 8, L - 2, L - 1 };
        for (int pi = -1; pi < (int)(sizeof P / sizeof P[0]); pi++)
            for (int xi = 0; xi < (pi < 0 ? 1 : nexit); xi++) {
                memset(g_buf, stayb, L);
                if (pi >= 0 && P[pi] < L) g_buf[P[pi]] = exitb[xi];
                const size_t C[] = { 0, 1, 7, 8, 9, L / 2, L - 9, L - 8, L - 1, L, L + 1 };
                for (unsigned ci = 0; ci < sizeof C / sizeof C[0]; ci++) {
                    size_t c = C[ci];
                    if (!rev) {
                        const size_t Nn[] = { L, L - 1, L - 8, pi >= 0 ? P[pi] : 3, pi >= 0 ? P[pi] + 1 : 4 };
                        for (unsigned ni = 0; ni < 5; ni++)
                            for (int eb = 0; eb <= 1; eb++)
                                if (Nn[ni] <= L && c <= Nn[ni] + 1) one_fwd(f, g_buf, c, Nn[ni], eb, L, t);
                    } else {
                        const size_t F[] = { 0, 1, 8, pi >= 0 ? P[pi] : 3, pi >= 0 ? P[pi] + 1 : 4 };
                        for (unsigned fi = 0; fi < 5; fi++)
                            if (F[fi] <= L && c <= L && c + 1 >= F[fi]) one_rev(g_buf, c, F[fi], L, t);
                    }
                }
            }
        for (int r = 0; r < 3; r++) {               /* random subjects over the alphabet, random cursors/bounds */
            for (size_t i = 0; i < L; i++) g_buf[i] = alpha[rnd() % (unsigned)na];
            for (int q = 0; q < 24; q++) {
                size_t a = rnd() % (L + 1), b = rnd() % (L + 1);
                if (!rev) one_fwd(f, g_buf, a, b, (int)(rnd() & 1), L, t);
                else one_rev(g_buf, a, b <= a + 1 ? b : a, L, t);
            }
        }
    }
}
static void exhaustive(fwd_fn f, int rev, const unsigned char *alpha, int na, int maxlen, tally *t)
{
    unsigned char s[16];
    for (int len = 0; len <= maxlen; len++) {
        unsigned long long total = 1;
        for (int i = 0; i < len; i++) total *= (unsigned)na;
        for (unsigned long long code = 0; code < total; code++) {
            unsigned long long k = code;
            for (int i = 0; i < len; i++) { s[i] = alpha[k % (unsigned)na]; k /= (unsigned)na; }
            memcpy(g_buf, s, (size_t)len);
            all_pairs(f, rev, g_buf, (size_t)len, t);
        }
    }
}

typedef struct { const char *form; int rev; fwd_fn f; mask_fn mask; int admitted; set_t set; } test_t;
static const test_t T[] = {
    /* ADMITTED */
    { "LIBC fwd |EXIT|1", 0, f_libc, NULL, 1, { "EXIT{x}", 1, { 'x' }, 0 } },
    { "LIBC fwd |EXIT|1", 0, f_libc, NULL, 1, { "EXIT{00}", 1, { 0x00 }, 0 } },
    { "LIBC fwd |EXIT|1", 0, f_libc, NULL, 1, { "EXIT{80}", 1, { 0x80 }, 0 } },
    { "LIBC fwd |EXIT|1", 0, f_libc, NULL, 1, { "EXIT{ff}", 1, { 0xff }, 0 } },
    { "PAIR fwd |EXIT|2", 0, f_pair, NULL, 1, { "EXIT{\",\\n}", 2, { '"', '\n' }, 0 } },
    { "PAIR fwd |EXIT|2", 0, f_pair, NULL, 1, { "EXIT{00,01}", 2, { 0x00, 0x01 }, 0 } },
    { "PAIR fwd |EXIT|2", 0, f_pair, NULL, 1, { "EXIT{7f,80}", 2, { 0x7f, 0x80 }, 0 } },
    { "PAIR fwd |EXIT|2", 0, f_pair, NULL, 1, { "EXIT{ff,00}", 2, { 0xff, 0x00 }, 0 } },
    { "WORD fwd sign-EXIT", 0, f_word_fwd, m_sign_exit, 1, { "EXIT[80,ff]", 1, { 0x80 }, 2 } },
    { "WORD rev sign-EXIT", 1, NULL, m_sign_exit, 1, { "EXIT[80,ff]", 1, { 0x80 }, 2 } },
    { "WORD fwd sign-STAY", 0, f_word_fwd, m_sign_stay, 1, { "STAY[80,ff]", 1, { 0x80 }, 3 } },
    { "WORD rev sign-STAY", 1, NULL, m_sign_stay, 1, { "STAY[80,ff]", 1, { 0x80 }, 3 } },
    { "WORD fwd not-in{x}", 0, f_word_fwd, m_not1, 1, { "STAY{x}", 1, { 'x' }, 1 } },
    { "WORD rev not-in{x}", 1, NULL, m_not1, 1, { "STAY{x}", 1, { 'x' }, 1 } },
    { "WORD fwd not-in{00}", 0, f_word_fwd, m_not1, 1, { "STAY{00}", 1, { 0x00 }, 1 } },
    { "WORD rev not-in{00}", 1, NULL, m_not1, 1, { "STAY{00}", 1, { 0x00 }, 1 } },
    { "WORD fwd not-in{ff}", 0, f_word_fwd, m_not1, 1, { "STAY{ff}", 1, { 0xff }, 1 } },
    { "WORD rev not-in{80}", 1, NULL, m_not1, 1, { "STAY{80}", 1, { 0x80 }, 1 } },
    /* RECORDED, NOT ADMITTED */
    { "rec rev EXIT exact-zero", 1, NULL, x_rev_exit_exact, 2, { "EXIT{x}", 1, { 'x' }, 0 } },
    { "rec rev EXIT exact-zero", 1, NULL, x_rev_exit_exact, 2, { "EXIT{00,01}", 2, { 0x00, 0x01 }, 0 } },
    { "rec rev EXIT exact-zero", 1, NULL, x_rev_exit_exact, 2, { "EXIT{ff,00,80}", 3, { 0xff, 0x00, 0x80 }, 0 } },
    { "rec fwd not-in exact-nz", 0, f_word_fwd, x_notin_exact, 2, { "STAY{00,01}", 2, { 0x00, 0x01 }, 1 } },
    { "rec rev not-in exact-nz", 1, NULL, x_notin_exact, 2, { "STAY{7f,80,ff}", 3, { 0x7f, 0x80, 0xff }, 1 } },
    /* NEGATIVE CONTROLS (rev 0's text: must fail) */
    { "ctl rev EXIT haszero (rev0 F1)", 1, NULL, c_rev_exit_haszero, 0, { "EXIT{x}", 1, { 'x' }, 0 } },
    { "ctl fwd LIBC no guard (rev0 F3)", 0, c_libc_noguard, NULL, 0, { "EXIT{x}", 1, { 'x' }, 0 } },
    { "ctl fwd not-in hz-compl (rev0 F2)", 0, f_word_fwd, c_notin_hzc, 0, { "STAY{x}", 1, { 'x' }, 1 } },
    { "ctl rev not-in hz-compl (rev0 F2)", 1, NULL, c_notin_hzc, 0, { "STAY{x}", 1, { 'x' }, 1 } },
};

int main(void)
{
    int bad_admitted = 0, bad_recorded = 0, ctl_held = 0;
    unsigned long long all_calls = 0;
    for (size_t i = 0; i < sizeof T / sizeof T[0]; i++) {
        const test_t *x = &T[i];
        build_stay(&x->set);
        g_mask = x->mask;
        unsigned char alpha[8];
        int na = 0;
        const unsigned char cand[] = { x->set.mem[0], (unsigned char)(x->set.mem[0] ^ 1),
                                       x->set.k > 1 ? x->set.mem[1] : 0x00,
                                       x->set.k > 1 ? (unsigned char)(x->set.mem[1] ^ 1) : 0x00,
                                       x->set.k > 2 ? x->set.mem[2] : 0x00, 0x00, 0x80, 0xff };
        for (unsigned j = 0; j < sizeof cand; j++) {
            int dup = 0;
            for (int q = 0; q < na; q++) dup |= alpha[q] == cand[j];
            if (!dup) alpha[na++] = cand[j];
        }
        int stays = 0;
        for (int q = 0; q < na; q++) stays += g_stay[alpha[q]];
        if (!stays) alpha[na++] = (unsigned char)(x->set.kind == 0 ? 'a' : 0x41);   /* a run needs a STAY byte */
        int maxlen = na <= 5 ? 9 : na == 6 ? 8 : 7;
        tally t = { 0 };
        exhaustive(x->f, x->rev, alpha, na, maxlen, &t);
        unsigned long long ex_calls = t.calls;
        structured(x->f, x->rev, alpha, na, &t);
        all_calls += t.calls;
        printf("%-34s %-15s alphabet=%d exhaustive<=%d: calls=%llu (+%llu structured L10..600) fail=%llu oob=%llu",
               x->form, x->set.name, na, maxlen, ex_calls, t.calls - ex_calls, t.fail, t.oob);
        if (t.fail) printf(" first: len=%zu c=%zu %s=%zu eb=%d", t.ex_len, t.ex_c, x->rev ? "floor" : "n", t.ex_n, t.ex_eb);
        printf("\n");
        if (x->admitted == 1 && t.fail) bad_admitted++;
        if (x->admitted == 2 && t.fail) bad_recorded++;
        if (x->admitted == 0 && !t.fail) ctl_held++;
    }
    printf("total calls=%llu\n", all_calls);
    printf("VERDICT: %s (admitted forms failing: %d; recorded forms failing: %d; negative controls NOT failing: %d)\n",
           !bad_admitted && !bad_recorded && !ctl_held ? "PASS" : "FAIL", bad_admitted, bad_recorded, ctl_held);
    return bad_admitted || bad_recorded || ctl_held;
}
