/* g2_forms_gen.c -- see g2_forms_gen.h and CLAUDE.md for the axes. */
#include "g2_forms_gen.h"
#include "g2_forms_oracle.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAXSETS 1400
enum { F_CORE = 1, F_LONG = 2, F_DEEP = 4 };
static forms_set sets[MAXSETS];
static unsigned setflags[MAXSETS];
static unsigned nsets;

static void add(const char *name, int adv, const uint8_t *bytes, int nb, int comp, unsigned fl)
{
    forms_set *s = &sets[nsets];
    memset(s->b, 0, 32);
    for (int i = 0; i < nb; i++) s->b[bytes[i] >> 3] |= (uint8_t)(1u << (bytes[i] & 7));
    if (comp) for (int i = 0; i < 32; i++) s->b[i] = (uint8_t)~s->b[i];
    char *nm = malloc(48);
    snprintf(nm, 48, "%s", name);
    s->name = nm; s->adv = adv; setflags[nsets++] = fl;
}
static void add1(int comp, unsigned b, unsigned fl)
{
    uint8_t x = (uint8_t)b; char nm[32];
    snprintf(nm, sizeof nm, "%s%02x", comp ? "cmpl_" : "one_", b);
    add(nm, comp, &x, 1, comp, fl);
}
static void add2(int comp, unsigned a, unsigned b, unsigned fl)
{
    uint8_t x[2] = { (uint8_t)a, (uint8_t)b }; char nm[40];
    snprintf(nm, sizeof nm, "%s%02x_%02x", comp ? "cmplpair_" : "pair_", a, b);
    add(nm, comp, x, 2, comp, fl);
}
static unsigned corefl(unsigned a, unsigned b, int comp)
{
    static const unsigned cp[][2] = { {0,1},{0x40,0x41},{0x7e,0x7f},{0xfe,0xff},{0,0x80},{0x41,0xc1},{0x7f,0xff},{0,0xff},{0x7f,0x80} };
    unsigned f = 0;
    for (unsigned i = 0; i < sizeof cp / sizeof cp[0]; i++)
        if (cp[i][0] == a && cp[i][1] == b) f |= comp ? (i == 0 || i == 7 || i == 8 ? F_CORE : 0) : F_CORE;
    if (!comp && ((a == 0x40 && b == 0x41) || (a == 0 && b == 0xff) || (a == 0x41 && b == 0xc1))) f |= F_LONG;
    if (!comp && ((a == 0x40 && b == 0x41) || (a == 0 && b == 0x80) || (a == 0 && b == 0xff))) f |= F_DEEP;
    if (comp && a == 0 && b == 0xff) f |= F_LONG | F_DEEP;
    return f;
}

static void build(void)
{
    if (nsets) return;
    add("empty", 0, NULL, 0, 0, F_CORE | F_LONG);
    add("full", 0, NULL, 0, 1, F_CORE | F_LONG);   /* the full set, FIND-flavoured */
    for (unsigned b = 0; b < 256; b++) {
        unsigned f = 0;
        if (b == 0 || b == 1 || b == 0x41 || b == 0x7f || b == 0x80 || b == 0xfe || b == 0xff) f |= F_CORE;
        if (b == 0 || b == 0x41 || b == 0x7f || b == 0x80 || b == 0xff) f |= F_LONG;
        if (b == 0x41 || b == 0x80) f |= F_DEEP;
        add1(0, b, f);
    }
    for (unsigned b = 0; b < 256; b += 2) add2(0, b, b ^ 1, corefl(b, b ^ 1, 0));
    for (unsigned b = 0; b < 128; b++) add2(0, b, b ^ 0x80, corefl(b, b ^ 0x80, 0));
    add2(0, 0, 0xff, corefl(0, 0xff, 0));
    add2(0, 0x7f, 0x80, corefl(0x7f, 0x80, 0));
    {   /* 64 fixed pseudo-random pairs */
        uint32_t st = 0x2545F491u;
        for (int i = 0; i < 64; i++) {
            st = st * 1664525u + 1013904223u; unsigned a = (st >> 16) & 255;
            st = st * 1664525u + 1013904223u; unsigned b = (st >> 16) & 255;
            if (a == b) b ^= 0x55;
            if (a > b) { unsigned t = a; a = b; b = t; }
            add2(0, a, b, 0);
        }
    }
    {   uint8_t r[128]; for (int i = 0; i < 128; i++) r[i] = (uint8_t)(0x80 + i);
        add("range_80_ff", 0, r, 128, 0, F_CORE | F_LONG);
        for (int i = 0; i < 128; i++) r[i] = (uint8_t)i;
        add("range_00_7f", 0, r, 128, 0, F_CORE); }
    for (unsigned b = 0; b < 256; b++) {
        unsigned f = 0;
        if (b == 0 || b == 0x41 || b == 0x80 || b == 0xff) f |= F_CORE;
        if (b == 0x41) f |= F_LONG | F_DEEP;
        add1(1, b, f);
    }
    /* complements of every pair added above (the sets named pair_*) */
    unsigned np = nsets;
    for (unsigned i = 0; i < np; i++)
        if (!strncmp(sets[i].name, "pair_", 5)) {
            unsigned a, b; sscanf(sets[i].name + 5, "%x_%x", &a, &b);
            add2(1, a, b, corefl(a, b, 1));
        }
}

unsigned forms_gen_nsets(void) { build(); return nsets; }
const forms_set *forms_gen_set(unsigned i) { build(); return &sets[i]; }

typedef struct {
    void (*cb)(const forms_case *, void *); void *ud;
    unsigned set; unsigned long serial;
} G;

static size_t limit_of(size_t n, size_t eb) { return n > eb ? n - eb : 0; }

static void emit_fwd(G *g, const char *axis, const uint8_t *s, size_t m, size_t n, size_t floor, size_t eb, size_t c)
{
    forms_case k; const forms_set *S = &sets[g->set];
    size_t lim = limit_of(n, eb);
    k.dir = 0; k.set = g->set; k.floor = floor; k.n = n; k.eb = eb; k.c = c;
    if (c < lim) { k.ok_lo = c; k.ok_hi = lim; } else { k.ok_lo = 0; k.ok_hi = 0; }
    k.exp = forms_ref_fwd(s, n, eb, c, S->b);
    k.axis = axis; k.subj = s; k.m = m; k.serial = g->serial;
    g->cb(&k, g->ud);
}
static void emit_rev(G *g, const char *axis, const uint8_t *s, size_t m, size_t n, size_t floor, size_t c)
{
    forms_case k; const forms_set *S = &sets[g->set];
    k.dir = 1; k.set = g->set; k.floor = floor; k.n = n; k.eb = 0; k.c = c;
    if (c > floor) { k.ok_lo = floor; k.ok_hi = n; } else { k.ok_lo = 0; k.ok_hi = 0; }
    k.exp = forms_ref_rev(s, floor, c, S->b);
    k.axis = axis; k.subj = s; k.m = m; k.serial = g->serial;
    g->cb(&k, g->ud);
}

static int cmpz(const void *a, const void *b) { size_t x = *(const size_t *)a, y = *(const size_t *)b; return x < y ? -1 : x > y; }
static size_t uniq(size_t *v, size_t k) { qsort(v, k, sizeof *v, cmpz); size_t o = 0; for (size_t i = 0; i < k; i++) if (!o || v[i] != v[o-1]) v[o++] = v[i]; return o; }

/* every cursor, both directions, for one (subject, n, floor): forward c in
 * [floor, n+1], reverse c in [0, n] (so c < floor and c == floor are the
 * past-the-bound entries). */
static void all_cursors(G *g, const char *axis, const uint8_t *s, size_t m, size_t n, size_t floor)
{
    for (size_t eb = 0; eb <= 1; eb++)
        for (size_t c = floor; c <= n + 1; c++) emit_fwd(g, axis, s, m, n, floor, eb, c);
    for (size_t c = 0; c <= n; c++) emit_rev(g, axis, s, m, n, floor, c);
}

/* a sparse cursor set for long subjects: the first 10 offsets after the floor,
 * around the hit, around the bound, and the past-the-bound cursors. */
static void sparse_cursors(G *g, const char *axis, const uint8_t *s, size_t m, size_t n, size_t floor, size_t h)
{
    size_t v[96], k;
    for (int dir = 0; dir < 2; dir++) {
        k = 0;
        for (size_t i = 0; i <= 9; i++) v[k++] = floor + i;
        for (long i = -9; i <= 1; i++) if ((long)h + i >= 0) v[k++] = (size_t)((long)h + i);
        for (long i = -9; i <= 1; i++) if ((long)n + i >= 0) v[k++] = (size_t)((long)n + i);
        v[k++] = n; v[k++] = n + 1; v[k++] = floor;
        if (dir) { v[k++] = 0; if (floor) v[k++] = floor - 1; }
        size_t kk = 0;
        for (size_t i = 0; i < k; i++) if (v[i] <= n + (dir ? 0 : 1) && (dir || v[i] >= floor)) v[kk++] = v[i];
        kk = uniq(v, kk);
        for (size_t i = 0; i < kk; i++) {
            if (!dir) { emit_fwd(g, axis, s, m, n, floor, 0, v[i]); emit_fwd(g, axis, s, m, n, floor, 1, v[i]); }
            else emit_rev(g, axis, s, m, n, floor, v[i]);
        }
    }
}

static void exhaustive(G *g, int maxlen)
{
    const forms_set *S = &sets[g->set];
    int first = -1, nm = -1;
    for (int b = 0; b < 256; b++) { if (forms_set_has(S->b, (uint8_t)b)) { if (first < 0) first = b; } else if (nm < 0) nm = b; }
    uint8_t al[8]; int na = 0;
    int cand[8]; int nc = 0;
    int m0 = first < 0 ? 0x41 : first;
    cand[nc++] = m0; cand[nc++] = m0 ^ 1; cand[nc++] = (m0 + 1) & 255; cand[nc++] = 0; cand[nc++] = 0x80; cand[nc++] = 0xff;
    if (nm >= 0) cand[nc++] = nm;
    for (int i = 0; i < nc; i++) { int d = 0; for (int j = 0; j < na; j++) if (al[j] == cand[i]) d = 1; if (!d) al[na++] = (uint8_t)cand[i]; }
    uint8_t buf[8];
    for (int L = 0; L <= maxlen; L++) {
        size_t total = 1; for (int i = 0; i < L; i++) total *= (size_t)na;
        for (size_t idx = 0; idx < total; idx++) {
            size_t t = idx; for (int i = 0; i < L; i++) { buf[i] = al[t % (size_t)na]; t /= (size_t)na; }
            g->serial++;
            for (int variant = 0; variant < 2; variant++) {
                size_t n = variant ? (size_t)L - 1 : (size_t)L;   /* variant 1: the last byte is a past-the-bound trap */
                if (variant && L == 0) continue;
                size_t fls[2] = { 0, n / 2 }; int nf = (n >= 2) ? 2 : 1;
                for (int f = 0; f < nf; f++) all_cursors(g, "exh", buf, (size_t)L, n, fls[f]);
            }
        }
    }
}

static const size_t LONGL[] = { 8, 9, 15, 16, 17, 64, 65, 130, 257, 600 };

static void longs(G *g)
{
    const forms_set *S = &sets[g->set];
    int first = -1; int bgb = -1;
    for (int b = 0; b < 256; b++) if (forms_set_has(S->b, (uint8_t)b)) { first = b; break; }
    if (first >= 0 && !forms_set_has(S->b, (uint8_t)(first + 1))) bgb = (first + 1) & 255;   /* the borrow trap byte */
    if (bgb < 0) for (int b = 0; b < 256; b++) if (!forms_set_has(S->b, (uint8_t)b)) { bgb = b; break; }
    if (bgb < 0) bgb = 0x41;
    uint8_t bg = (uint8_t)bgb, hb = (uint8_t)(first < 0 ? 0x41 : first);
    uint8_t *s = malloc(700);
    for (size_t li = 0; li < sizeof LONGL / sizeof LONGL[0]; li++) {
        size_t L = LONGL[li];
        size_t fls[2] = { 0, L / 2 };
        for (int f = 0; f < 2; f++) {
            size_t fl = fls[f];
            /* hit1: a single member at h (every offset), plus one member trap byte at s[L] */
            if (first >= 0)
                for (size_t h = 0; h < L; h++) {
                    memset(s, bg, L + 1); s[h] = hb; s[L] = hb; g->serial++;
                    sparse_cursors(g, "hit1", s, L + 1, L, fl, h);
                }
            /* none: no member in [0, L]; only the bound stops the skip */
            memset(s, bg, L + 1); g->serial++;
            sparse_cursors(g, "none", s, L + 1, L, fl, L / 2);
            if (first >= 0) {
                /* past, forward: members only in [L-1, L+2): the holdback byte and a 2-byte trap tail */
                memset(s, bg, L + 2); s[L - 1] = hb; s[L] = hb; s[L + 1] = hb; g->serial++;
                { size_t v[96], k = 0;
                  for (size_t i = 0; i <= 9; i++) v[k++] = fl + i;
                  for (long i = -9; i <= 1; i++) v[k++] = (size_t)((long)L + i);
                  v[k++] = L; v[k++] = L + 1;
                  size_t kk = 0; for (size_t i = 0; i < k; i++) if (v[i] >= fl && v[i] <= L + 1) v[kk++] = v[i];
                  kk = uniq(v, kk);
                  for (size_t i = 0; i < kk; i++) { emit_fwd(g, "past", s, L + 2, L, fl, 0, v[i]); emit_fwd(g, "past", s, L + 2, L, fl, 1, v[i]); } }
                /* past, reverse: members only below the floor */
                if (fl > 0) {
                    memset(s, bg, L); memset(s, hb, fl); g->serial++;
                    size_t v[96], k = 0;
                    for (size_t i = 0; i <= 9; i++) v[k++] = fl + i;
                    for (long i = -2; i <= 1; i++) v[k++] = (size_t)((long)fl + i);
                    v[k++] = 0; v[k++] = L; v[k++] = L - 1;
                    size_t kk = 0; for (size_t i = 0; i < k; i++) if (v[i] <= L) v[kk++] = v[i];
                    kk = uniq(v, kk);
                    for (size_t i = 0; i < kk; i++) emit_rev(g, "past", s, L, L, fl, v[i]);
                }
            }
        }
    }
    free(s);
}

void forms_gen_run(const forms_gen_opts *o, void (*cb)(const forms_case *, void *), void *ud)
{
    build();
    G g; g.cb = cb; g.ud = ud; g.serial = 0;
    for (unsigned i = 0; i < nsets; i++) {
        g.set = i;
        int ml = (setflags[i] & F_DEEP) ? o->len_deep : (setflags[i] & F_CORE) ? o->len_core : o->len_other;
        exhaustive(&g, ml);
        if (setflags[i] & F_LONG) longs(&g);
    }
}
