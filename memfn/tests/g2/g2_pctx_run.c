/* SPDX-License-Identifier: 0BSD
 * Provenance: original pcrec-memory-functions text (G2's landmark-context
 *   family "pctx", R-55 unit LC-1b, lane lc1b).
 *
 * memfn/tests/g2/g2_pctx_run.c -- G2'S LANDMARK-CONTEXT FAMILY, THE DRIVER,
 * over the text g2_pctx_gen.c rendered (OUT/g2c_sites.c, linked in) and the
 * oracle memfn/tests/g2/pctx_oracle/g2_pctx_oracle.c (D27-authored, never
 * edited here). It NEVER links the kit.
 *
 * THE EXACT CHECK (landctx_design.md "G2 tests and sabotage rows"): for every
 * ASSIGN site, at the ENTRY and the RE-ENTRY use, the kit's answer (the
 * ASSIGNed position, NOMATCH as n) EQUALS g2_pctx_oracle under the EXPECTED
 * reading the join derived from STATED facts and the trace's BODY/RUNG picks
 * (--expect FILE: `id<TAB>PC1|PC2`): PC1 the stated w and sets, PC2 w = 0.
 * cfloor = lo for a member landmark, max(0, lo + omin) for the run.
 * THE SUBJECT CLASSES (each counted; `disc` = the two readings' answers
 * differ, so a wrong choice cannot pass there):
 *   firstfail  the first landmark occurrence's context fails, a later one holds
 *   single     per position d in 1..w (its set not all 256): the first
 *              occurrence's context fails at -d ALONE (the w x w cells)
 *   clow       a first occurrence at c < w (its context runs off the subject)
 *   belowlo    the holding occurrence's context lies below `lo`; and the
 *              re-entry from lo = c - 1
 *   ominbelow  a run with omin < 0, lo = c - omin: the context lies below
 *              lo + omin (and at or above 0)
 *   restfail   every verified rest member present, each preceded by a byte its
 *              own -1 context excludes (a context leaked to the rest reds)
 *   random     drawn bytes over the site's own alphabet
 * THE LAYOUTS (g2_pres_run.c's, reused): U the subject ending at a guard page,
 * L the subject at a page start with a guard page below; the ASan build
 * (G2C_ASAN) layout A, the subject an exact-size heap block (ASan's redzones
 * both sides). A fault is a failure.
 *
 *   g2c_run --expect FILE [--seed N]
 */
#define _GNU_SOURCE
#include <setjmp.h>
#include <signal.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <unistd.h>

#include "g2_pctx.h"
#include "g2_pctx_oracle.h"

static long g_pass, g_fail;
static unsigned long long g_rng = 0x70637472756eull;
static unsigned rnd(unsigned n)
{
    g_rng = g_rng * 6364136223846793005ull + 1442695040888963407ull;
    return n ? (unsigned)((g_rng >> 33) % n) : 0;
}

static int in_set(const uint8_t *s, unsigned b) { return s[b >> 3] >> (b & 7) & 1; }
static int full(const uint8_t *s) { for (int i = 0; i < 32; i++) if (s[i] != 0xFF) return 0; return 1; }
static unsigned member_of(const uint8_t *s)
{
    unsigned m[256], k = 0;
    for (unsigned b = 0; b < 256; b++) if (in_set(s, b)) m[k++] = b;
    return k ? m[rnd(k)] : 0;
}
static int outside(const uint8_t *s)
{
    unsigned m[256], k = 0;
    for (unsigned b = 0; b < 256; b++) if (!in_set(s, b)) m[k++] = b;
    return k ? (int)m[rnd(k)] : -1;
}

/* ---- the expected choice ------------------------------------------------------ */

static signed char g_pc1[1 << 14];      /* by site id: 1 PC1, 0 PC2, -1 unread */

/* ---- the layouts --------------------------------------------------------------- */

enum { LAY_U, LAY_L, LAY_A, LAY_N };
static const char *const lay_name[] = { "U", "L", "A" };
static long g_page;
static unsigned char *g_map;
static sigjmp_buf g_jb;
static volatile int g_faulted;
static void on_fault(int sig) { (void)sig; g_faulted = 1; siglongjmp(g_jb, 1); }

static __attribute__((noinline)) int call_use(g2c_use_fn f, const unsigned char *s, size_t n, size_t lo,
                                              size_t *out)
{
    g_faulted = 0;
    if (!sigsetjmp(g_jb, 1)) return f(s, n, lo, out);
    return 0;
}

/* ---- the checks ------------------------------------------------------------------ */

enum { C_FIRSTFAIL, C_SINGLE, C_CLOW, C_BELOWLO, C_REENTRY_C1, C_OMINBELOW, C_RESTFAIL, C_RANDOM, C_N };
static const char *const cls_name[] = { "firstfail", "single", "clow", "belowlo", "reentry_c1", "ominbelow",
                                        "restfail", "random" };
static long g_cell[2][C_N], g_disc[2][C_N], g_lay[LAY_N], g_calls[2], g_pc1sites, g_pc2sites;
static long g_wd[G2C_MAXBACK + 1][G2C_MAXBACK + 1];   /* (w, d) single-failure cells with disc */

static size_t oracle(const g2c_site *x, const unsigned char *s, size_t n, size_t lo, unsigned w)
{
    g2_pctx_in in;
    memset(&in, 0, sizeof in);
    in.w = w;
    in.ctx = (const uint8_t (*)[32])x->ctx;
    in.run = x->kind == G2C_RUN;
    in.lm_byte = x->lm_byte;
    in.run_len = x->run_len;
    in.run_set = x->run_set;
    in.ver_lo = x->ver_lo;
    in.ver_len = x->ver_len;
    in.nrest = x->nrest;
    in.rest = x->rest;
    in.lo = lo;
    long cf = x->kind == G2C_RUN ? (long)lo + x->omin : (long)lo;
    in.cfloor = cf < 0 ? 0 : (size_t)cf;
    return g2_pctx_oracle(s, n, &in);
}

static void hexdump(char *out, size_t cap, const unsigned char *s, size_t n)
{
    size_t at = 0;
    for (size_t i = 0; i < n && at + 3 < cap; i++) at += (size_t)snprintf(out + at, cap - at, "%02x", s[i]);
    out[at] = 0;
}

/* one subject at `lo`: both uses, every layout of this build, held EXACT */
static void check(const g2c_site *x, const unsigned char *src, size_t n, size_t lo, int cls, int dsingle,
                  int reentry_only)
{
    int pc1 = g_pc1[x->id];
    size_t want = oracle(x, src, n, lo, pc1 ? x->w : 0);
    size_t w1 = oracle(x, src, n, lo, x->w), w0 = oracle(x, src, n, lo, 0);
    int disc = w1 != w0;
    int kind = x->kind;
    g_cell[kind][cls]++;
    g_disc[kind][cls] += disc;
    if (cls == C_SINGLE && disc) g_wd[x->w][dsingle]++;
    for (int call = reentry_only; call < 2; call++) {
        g2c_use_fn f = call ? x->reentry : x->entry;
#ifdef G2C_ASAN
        int lays[] = { LAY_A };
#else
        int lays[] = { LAY_U, LAY_L };
#endif
        for (unsigned li = 0; li < sizeof lays / sizeof lays[0]; li++) {
            int lay = lays[li];
            unsigned char *s, *blk = NULL;
            if (lay == LAY_A) {
                blk = malloc(n ? n : 1);
                if (!blk) { perror("malloc"); exit(2); }
                s = blk;
            } else s = lay == LAY_U ? g_map + 2 * g_page - n : g_map + g_page;
            memcpy(s, src, n);
            size_t out = 0;
            int hit = call_use(f, s, n, lo, &out);
            size_t got = g_faulted ? (size_t)-2 : hit ? out : n;
            free(blk);
            g_lay[lay]++;
            g_calls[call]++;
            if (got == want) { g_pass++; continue; }
            if (++g_fail > 40) continue;
            char hx[600];
            hexdump(hx, sizeof hx, src, n);
            printf("FAIL %s site %d (%s %s w=%u): EXACT: layout %s %s class %s%s: lo %zu n %zu: kit %ld, "
                   "oracle %ld (stated-w %ld, w0 %ld) subject=%s\n", x->tag, x->id,
                   kind ? "run" : "member", pc1 ? "PC1" : "PC2", x->w, lay_name[lay], call ? "re-entry" : "entry",
                   cls_name[cls], g_faulted ? " FAULTED" : "", lo, n, g_faulted ? -2L : (long)got, (long)want,
                   (long)w1, (long)w0, hx);
        }
    }
}

/* ---- the subjects ----------------------------------------------------------------- */

#define CAP 240
static unsigned g_F;                    /* the filler: in no run set, not the landmark, no rest byte */

static unsigned own_len(const g2c_site *x) { return x->kind == G2C_RUN ? x->run_len : 1; }

static void occ(const g2c_site *x, unsigned char *b, size_t c)
{
    if (x->kind == G2C_MEMBER) { b[c] = x->lm_byte; return; }
    for (unsigned j = 0; j < x->run_len; j++) b[c + j] = (unsigned char)member_of(x->run_set[j]);
}
/* the context at c holding, except at -fail_d (0: none), which takes a byte outside */
static void ctx_at(const g2c_site *x, unsigned char *b, size_t c, unsigned fail_d)
{
    for (unsigned d = 1; d <= x->w && d <= c; d++) {
        const uint8_t *S = x->ctx[x->w - d];
        if (d == fail_d) { int o = outside(S); b[c - d] = (unsigned char)(o >= 0 ? o : (int)member_of(S)); }
        else b[c - d] = (unsigned char)member_of(S);
    }
}
/* the rest members after `at` (each preceded by its context's excluded byte where `fail`) */
static size_t rest_at(const g2c_site *x, unsigned char *b, size_t at, int fail, int drop)
{
    for (unsigned k = 0; k < x->nrest; k++) {
        if ((int)k == drop) continue;
        b[at++] = (unsigned char)(fail && x->rfail[k] >= 0 ? (unsigned)x->rfail[k] : g_F);
        b[at++] = x->rest[k];
        b[at++] = (unsigned char)g_F;
    }
    return at;
}

static void fill(unsigned char *b, size_t n) { memset(b, (int)g_F, n); }

/* first occurrence at c1 with its context failing at fail_d (or c1 < w), a
   later holding one; the rest after */
static void two_occ(const g2c_site *x, int cls, unsigned fail_d, int clow)
{
    unsigned char b[CAP];
    unsigned L = own_len(x), w = x->w;
    size_t c1 = clow ? rnd(w ? w : 1) : w + rnd(4);
    size_t c2 = c1 + L + w + 1 + rnd(5);
    size_t end = c2 + L + 1 + rnd(3);
    if (end + 3 * x->nrest + 2 > CAP) return;
    fill(b, CAP);
    occ(x, b, c1);
    ctx_at(x, b, c1, clow ? 0 : fail_d);
    occ(x, b, c2);
    ctx_at(x, b, c2, 0);
    size_t n = rest_at(x, b, end, 0, -1);
    size_t lo = rnd((unsigned)c1 + 1);
    check(x, b, n, lo, cls, (int)fail_d, 0);
}

static void below_lo(const g2c_site *x)
{
    unsigned char b[CAP];
    unsigned L = own_len(x), w = x->w;
    size_t c = w + rnd(6);
    size_t end = c + L + 1 + rnd(4);
    if (end + 3 * x->nrest + 2 > CAP) return;
    fill(b, CAP);
    occ(x, b, c);
    ctx_at(x, b, c, 0);
    size_t n = rest_at(x, b, end, 0, -1);
    size_t lo = c - (w ? rnd(w) : 0);           /* the context's lowest position below lo */
    if (x->kind == G2C_RUN && x->omin < 0) lo = c;  /* the run's floor lies below lo; keep lo = c */
    check(x, b, n, lo, C_BELOWLO, 0, 0);
    if (c >= 1) check(x, b, n, c - 1, C_REENTRY_C1, 0, 1);  /* re-entry from c - 1 */
}

static void omin_below(const g2c_site *x)
{
    unsigned char b[CAP];
    unsigned L = own_len(x), w = x->w, back = (unsigned)-x->omin;
    size_t c = w + rnd(4);
    size_t lo = c + back;                        /* lo + omin = c: the context lies below the floor */
    size_t end = (c + L > lo ? c + L : lo) + 1 + rnd(3);
    if (end + 3 * x->nrest + 2 > CAP) return;
    fill(b, CAP);
    occ(x, b, c);
    ctx_at(x, b, c, 0);
    size_t n = rest_at(x, b, end, 0, -1);
    check(x, b, n, lo, C_OMINBELOW, 0, 0);
}

static void rest_fail(const g2c_site *x)
{
    unsigned char b[CAP];
    unsigned L = own_len(x), w = x->w;
    size_t c = w + rnd(4);
    size_t end = c + L + 1;
    if (end + 3 * x->nrest + 2 > CAP) return;
    fill(b, CAP);
    occ(x, b, c);
    ctx_at(x, b, c, 0);
    size_t n = rest_at(x, b, end, 1, -1);
    check(x, b, n, rnd((unsigned)c + 1), C_RESTFAIL, 0, 0);
}

static void random_subject(const g2c_site *x)
{
    unsigned char b[CAP];
    size_t n = rnd(64);
    for (size_t i = 0; i < n; i++) {
        unsigned r = rnd(8);
        if (r < 2) b[i] = (unsigned char)g_F;
        else if (r < 4 && x->w) b[i] = (unsigned char)member_of(x->ctx[rnd(x->w)]);
        else if (r < 6) b[i] = x->kind == G2C_RUN ? (unsigned char)member_of(x->run_set[rnd(x->run_len)]) : x->lm_byte;
        else if (r < 7 && x->nrest) b[i] = x->rest[rnd(x->nrest)];
        else b[i] = (unsigned char)rnd(256);
    }
    if (n > own_len(x) + x->w && rnd(2)) {
        size_t c = x->w + rnd((unsigned)(n - own_len(x) - x->w + 1));
        occ(x, b, c);
        ctx_at(x, b, c, rnd(2) ? 0 : 1 + rnd(x->w ? x->w : 1));
    }
    check(x, b, n, rnd((unsigned)n + 1), C_RANDOM, 0, 0);
}

static unsigned filler(const g2c_site *x)
{
    for (unsigned b = 1; b < 256; b++) {
        int bad = x->kind == G2C_MEMBER && b == x->lm_byte;
        for (unsigned j = 0; j < x->run_len && !bad; j++) bad = in_set(x->run_set[j], b);
        for (unsigned k = 0; k < x->nrest && !bad; k++) bad = b == x->rest[k];
        if (!bad) return b;
    }
    return 0;
}

static void site(const g2c_site *x)
{
    g_F = filler(x);
    for (int t = 0; t < 3; t++) {
        /* firstfail: a random failing position (a non-full one), else c < w */
        unsigned nf = 0, fd[G2C_MAXBACK];
        for (unsigned d = 1; d <= x->w; d++) if (!full(x->ctx[x->w - d])) fd[nf++] = d;
        if (nf) two_occ(x, C_FIRSTFAIL, fd[rnd(nf)], 0);
        else two_occ(x, C_CLOW, 0, 1);
        for (unsigned i = 0; i < nf; i++) two_occ(x, C_SINGLE, fd[i], 0);
        two_occ(x, C_CLOW, 0, 1);
        below_lo(x);
        if (x->kind == G2C_RUN && x->omin < 0) omin_below(x);
        if (x->nrest) rest_fail(x);
        for (int r = 0; r < 4; r++) random_subject(x);
    }
}

int main(int argc, char **argv)
{
    const char *exp = NULL;
    setvbuf(stdout, NULL, _IOLBF, 0);
    for (int i = 1; i < argc; i++) {
        if (!strcmp(argv[i], "--expect") && i + 1 < argc) exp = argv[++i];
        else if (!strcmp(argv[i], "--seed") && i + 1 < argc) g_rng ^= strtoull(argv[++i], NULL, 10);
        else { fprintf(stderr, "usage: g2c_run --expect FILE [--seed N]\n"); return 2; }
    }
    if (!exp) { fprintf(stderr, "g2c_run: --expect FILE is required (the join's expected choice)\n"); return 2; }
    memset(g_pc1, -1, sizeof g_pc1);
    FILE *e = fopen(exp, "r");
    if (!e) { perror(exp); return 2; }
    char line[256];
    while (fgets(line, sizeof line, e)) {
        int id;
        char row[16];
        if (line[0] == '#' || sscanf(line, "%d %15s", &id, row) != 2) continue;
        if (id < 0 || id >= (int)sizeof g_pc1) { fprintf(stderr, "g2c_run: id %d out of range\n", id); return 2; }
        g_pc1[id] = !strcmp(row, "PC1");
    }
    fclose(e);
    g_page = sysconf(_SC_PAGESIZE);
    g_map = mmap(NULL, 3 * (size_t)g_page, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    if (g_map == MAP_FAILED) { perror("mmap"); return 2; }
    if (mprotect(g_map, (size_t)g_page, PROT_NONE) || mprotect(g_map + 2 * g_page, (size_t)g_page, PROT_NONE)) {
        perror("mprotect");
        return 2;
    }
    struct sigaction sa;
    memset(&sa, 0, sizeof sa);
    sa.sa_handler = on_fault;
    sa.sa_flags = SA_NODEFER;
    sigaction(SIGSEGV, &sa, NULL);
    sigaction(SIGBUS, &sa, NULL);
    for (int i = 0; i < g2c_nsites; i++) {
        const g2c_site *x = &g2c_sites[i];
        if (g_pc1[x->id] < 0) {
            g_fail++;
            printf("FAIL %s site %d: the join wrote no expected choice for it\n", x->tag, x->id);
            continue;
        }
        if (g_pc1[x->id]) g_pc1sites++; else g_pc2sites++;
        site(x);
    }
    printf("G2C sites=%d pc1=%ld pc2=%ld calls entry=%ld reentry=%ld layout U=%ld L=%ld A=%ld\n", g2c_nsites,
           g_pc1sites, g_pc2sites, g_calls[0], g_calls[1], g_lay[LAY_U], g_lay[LAY_L], g_lay[LAY_A]);
    printf("G2C cells");
    for (int k = 0; k < 2; k++)
        for (int c = 0; c < C_N; c++)
            printf(" %s_%s=%ld/%ld", k ? "run" : "member", cls_name[c], g_cell[k][c], g_disc[k][c]);
    long wd = 0;
    for (unsigned w = 1; w <= G2C_MAXBACK; w++)
        for (unsigned d = 1; d <= w; d++) wd += g_wd[w][d] > 0;
    printf(" wd_pairs=%ld (cells/disc)\n", wd);
    printf("checks passed: %ld\nchecks failed: %ld\n", g_pass, g_fail);
    return g_fail ? 1 : 0;
}
