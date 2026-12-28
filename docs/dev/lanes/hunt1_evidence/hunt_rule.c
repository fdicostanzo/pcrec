/* hunt_rule.c -- D244 rule hunt, group 1: is a loop pcrec MARKS "needs no way
 * back" really one? No generated C is built here: the marked tree is written
 * back as a PCRE2 pattern with each marked loop possessive, and libpcre2
 * answers three spellings on every short text:
 *   A the pattern as generated;
 *   C the tree with no mark written (tests the passes before possessify, and
 *     this file's own unparser);
 *   B the tree with every mark written `(?>X{m,n})`.
 * C != A: a pass before the marks, or the unparser. B != C: a wrong mark.
 * JIT screens; the interpreter with NO_AUTO_POSSESS|NO_START_OPTIMIZE confirms.
 * Needs a scratch build with the hook `hunt_hook` at the end of
 * pcrec_possessify and plants on `hunt_plant` (plants.diff beside this file).
 *   hunt_rule SEED SECONDS PROFILE|-1 [PLANT]     random
 *   hunt_rule -p PATTERN [i][u][U] [ALPHABET]     one pattern, verbose */
#define PCRE2_CODE_UNIT_WIDTH 8
#include <pcre2.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <stdarg.h>
#include "core/internal.h"
#include "pcrec.h"

extern void (*hunt_hook)(Ctx *cx, Ast *root);
extern int hunt_plant;

static int up_bad;
/* ---- text buffer ---- */
typedef struct { char s[65536]; int n; } Buf;
static void put(Buf *b, const char *f, ...)
{
    va_list ap; va_start(ap, f);
    int r = vsnprintf(b->s + b->n, sizeof b->s - (size_t)b->n, f, ap);
    va_end(ap);
    if (b->n + r >= (int)sizeof b->s) { b->n = (int)sizeof b->s - 1; up_bad = 1; } else b->n += r;
}

/* ---- unparser ---- */
static int up_utf, up_marks, up_nmark, up_ncap;
static PcrecCpRange w_iv[2][4096]; static int w_n[2], w_get = -1;
static void up_set(Buf *b, const PcrecCpRange *iv, int n, int neg)
{
    unsigned top = up_utf ? 0x10FFFF : 0xFF;
    if (n == 0) { put(b, neg ? "[\\x{0}-\\x{%x}]" : "[^\\x{0}-\\x{%x}]", top); return; }
    if (n > 200) {      /* \\w and \\W by name; any other long set in full */
        for (int k = 0; k < 2; k++)
            if (w_n[k] == n && !memcmp(w_iv[k], iv, (size_t)n * sizeof *iv)) { put(b, k != neg ? "\\W" : "\\w"); return; }
    }
    put(b, neg ? "[^" : "[");
    for (int i = 0; i < n; i++) {
        if (iv[i].lo > top) continue;
        unsigned hi = iv[i].hi > top ? top : iv[i].hi, lo = iv[i].lo;
        /* surrogates cannot be written under UTF */
        if (up_utf && lo <= 0xDFFF && hi >= 0xD800) {
            if (lo < 0xD800) put(b, "\\x{%x}-\\x{%x}", lo, 0xD7FF);
            if (hi > 0xDFFF) put(b, "\\x{%x}-\\x{%x}", 0xE000, hi);
            continue;
        }
        put(b, "\\x{%x}-\\x{%x}", lo, hi);
    }
    put(b, "]");
}
static void up(Buf *b, const Ast *a);
static void up_cat(Buf *b, const Ast *a) { if (a->k == A_CAT) { up_cat(b, a->l); up(b, a->r); } else up(b, a); }
static void up_alt(Buf *b, const Ast *a) { if (a->k == A_ALT) { up_alt(b, a->l); put(b, "|"); up_cat(b, a->r); } else up_cat(b, a); }
static void up(Buf *b, const Ast *a)
{
    switch (a->k) {
    case A_CLASS: up_set(b, a->u.cls.iv, a->u.cls.n, 0); return;
    case A_EMPTY: put(b, "(?:)"); return;
    case A_CAT: put(b, "(?:"); up_cat(b, a); put(b, ")"); return;
    case A_ALT: put(b, "(?:"); up_alt(b, a); put(b, ")"); return;
    case A_EOL: put(b, "(?:\\Z)"); return;
    case A_GSTART: put(b, "(?:\\G)"); return;
    case A_KRESET: put(b, "\\K"); return;
    case A_CAP:
        if (a->u.cap.no != ++up_ncap) up_bad = 1;
        put(b, "("); up_alt(b, a->l); put(b, ")"); return;
    case A_ATOMIC: put(b, "(?>"); up_alt(b, a->l); put(b, ")"); return;
    case A_REP: {
        int m = up_marks && a->u.rep.possessive;
        if (a->u.rep.possessive) up_nmark++;
        if (m) put(b, "(?>");
        put(b, "(?:"); up_alt(b, a->l); put(b, ")");
        if (a->u.rep.rmax < 0) put(b, "{%d,}", a->u.rep.rmin);
        else put(b, "{%d,%d}", a->u.rep.rmin, a->u.rep.rmax);
        if (m) put(b, ")"); else if (!a->u.rep.greedy) put(b, "?");
        return;
    }
    case A_CTX: {
        put(b, "(?:");
        int k = 0;
        for (unsigned p = 0; p < 3; p++) for (unsigned q = 0; q < 3; q++) {
            if (!ctxfn_cell(a->u.ctx.fn, p, q)) continue;
            if (k++) put(b, "|");
            if (p == 2) put(b, "\\A"); else { put(b, "(?<="); up_set(b, a->u.ctx.iv, a->u.ctx.n, p == 0); put(b, ")"); }
            if (q == 2) put(b, "\\z"); else { put(b, "(?="); up_set(b, a->u.ctx.iv, a->u.ctx.n, q == 0); put(b, ")"); }
        }
        if (!k) put(b, "(?!)");
        put(b, ")");
        return;
    }
    case A_BREF: {
        int n = a->u.bref.nrefs;
        for (int i = 0; i < n; i++) {
            int g = a->u.bref.refs[i];
            if (n > 1) put(b, "(?(%d)", g);
            put(b, a->u.bref.caseless ? "(?i:\\g{%d})" : "(?:\\g{%d})", g);
            if (n > 1) put(b, "|");
        }
        if (n > 1) { put(b, "(?!)"); for (int i = 0; i < n; i++) put(b, ")"); }
        return;
    }
    case A_LOOK:
        put(b, a->u.look.behind ? (a->u.look.neg ? "(?<!" : a->u.look.atomic ? "(?<=" : "(?<*")
                                : (a->u.look.neg ? "(?!" : a->u.look.atomic ? "(?=" : "(?*"));
        up_alt(b, a->l); put(b, ")"); return;
    case A_CALL: put(b, "(?%d)", a->u.call.target); return;
    default: up_bad = 1; return;
    }
}

static Buf bufB, bufC;
static int hk_ran, hk_marks, hk_bad, hk_go_on;
static void hook(Ctx *cx, Ast *root)
{
    hk_ran = 1;
    if (w_get >= 0 && root->k == A_CLASS) { w_n[w_get] = root->u.cls.n; memcpy(w_iv[w_get], root->u.cls.iv, (size_t)root->u.cls.n * sizeof(PcrecCpRange)); }
    bufB.n = bufC.n = 0; bufB.s[0] = bufC.s[0] = 0;
    up_bad = 0; up_nmark = 0; up_marks = 1; up_ncap = 0; up_alt(&bufB, root);
    up_marks = 0; up_ncap = 0; up_alt(&bufC, root);
    hk_marks = up_nmark / 2; hk_bad = up_bad || up_ncap != (int)cx->ncap;
    if (!hk_go_on) pcrec_ctx_fail(cx, 0, "hunt: seen");
}

/* ---- generator ---- */
static uint64_t rs;
static unsigned rnd(unsigned n) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return (unsigned)((rs >> 11) % n); }
static int chance(int pc) { return (int)rnd(100) < pc; }

typedef struct {
    const char *name; int icase, utf, ucp;
    const char *atom[24]; const char *ch[12];
} Prof;
static const Prof prof[] = {
 { "ascii", 0, 0, 0, { "a","b","c","a","b","[ab]","[^a]","[bc]",".","[^b\\n]","\\n" }, { "a","b","c","\n" } },
 { "word", 0, 0, 0, { "a","-","\\w","\\W","[a-]","\\n","\\s","[^a]","b","\\S","\\N","[a\\n]","[-\\n]","[^\\n]" }, { "a","-","\n","b" } },
 { "icase", 1, 0, 0, { "a","A","b","[^a]","(?-i:a)","(?-i:A)","[ab]","(?-i:[^a])","B","-" }, { "a","A","b","B","-" } },
 { "utf8i", 1, 1, 0, { "k","K","\\x{212a}","(?-i:k)","\\x{e9}","\\x{c9}","(?-i:\\x{e9})","[^k]","\\w","\\W","s","\\x{17f}","-","[^\\x{e9}]","(?-i:[^k])","\\x{3c3}","\\x{3c2}" },
   { "k","K","\xe2\x84\xaa","\xc3\xa9","\xc3\x89","s","\xc5\xbf","-","\xcf\x83","\xcf\x82" } },
 { "utf8", 0, 1, 0, { "a","\\x{e9}","\\x{e8}","\\x{20ac}","[a\\x{e9}]","[^a]","[^\\x{e9}]","\\w","\\W","-",".","\\x{100}","[\\x{80}-\\x{ff}]","(?aW:\\b)","(?aW:\\w)","(?aW:\\B)" },
   { "a","\xc3\xa9","\xc3\xa8","\xe2\x82\xac","-","\xc4\x80","\n" } },
 { "ucpbyte", 1, 0, 1, { "\\x{e9}","\\x{c9}","\\w","\\W","a","\\x{b5}","\\x{ff}","\\x{df}","-","[^\\x{e9}]","(?-i:\\x{e9})","\\d","\\x{d7}" },
   { "\xe9","\xc9","a","\xb5","\xff","\xdf","-","\xd7" } },
};
enum { NPROF = sizeof prof / sizeof *prof };

typedef struct {        /* swarm: each pattern picks which features it uses */
    const Prof *p; const char *at[24]; int nat;
    int caps, refs, calls, looks, gates, atomic, lazy, poss, empty, kreset, counted, scoped, named;
    int ncap, maxref; int budget;
} Gen;
static void g_alt(Gen *g, Buf *b, int d);
static void g_quant(Gen *g, Buf *b)
{
    static const char *q[] = { "+", "*", "?", "+", "*", "+" };
    static const char *c[] = { "{2}", "{1,2}", "{2,}", "{0,2}", "{3}", "{1}", "{0}", "{2,3}", "{0,1}", "{1,3}", "{0,3}", "{2,4}", "{0,9}", "{1,11}", "{2,10}" };
    put(b, "%s", g->counted && chance(45) ? c[rnd(15)] : q[rnd(6)]);
    if (g->lazy && chance(25)) put(b, "?");
    else if (g->poss && chance(20)) put(b, "+");
}
static void g_gate(Gen *g, Buf *b)
{
    static const char *t[] = { "$","\\Z","\\z","\\b","\\B","^","\\G","\\A","(?m:$)","(?m:^)","$","\\b" };
    (void)g; put(b, "%s", t[rnd(12)]);
}
static void g_atom(Gen *g, Buf *b, int d)
{
    g->budget--;
    int leaf = d > 3 || g->budget < 0;
    unsigned x = rnd(100);
    if (!leaf && x < 34) {
        if (g->caps && chance(60)) { g->ncap++; put(b, "("); }
        else if (g->atomic && chance(35)) put(b, "(?>");
        else if (g->scoped && chance(30)) put(b, chance(50) ? "(?i:" : "(?-i:");
        else put(b, "(?:");
        g_alt(g, b, d + 1); put(b, ")");
        return;
    }
    if (!leaf && g->looks && x < 44) {
        static const char *o[] = { "(?=", "(?!", "(?<=", "(?<!", "(?*" };
        unsigned k = rnd(5);
        put(b, "%s", o[k]);
        if (k == 2 || k == 3) { put(b, "%s", g->at[rnd((unsigned)g->nat)]); if (chance(30)) put(b, "|%s%s", g->at[rnd((unsigned)g->nat)], g->at[rnd((unsigned)g->nat)]); }
        else g_alt(g, b, d + 2);
        put(b, ")");
        return;
    }
    if (g->refs && x < 58) { int r = 1 + (int)rnd(3); if (r > g->maxref) g->maxref = r;
        put(b, g->scoped && chance(30) ? "(?i:\\%d)" : "(?:\\%d)", r); return; }
    if (g->calls && x < 66) { int r = (int)rnd(chance(15) ? 3 : 3) + (chance(85) ? 1 : 0); if (r > 3) r = 3; if (r > g->maxref) g->maxref = r;
        put(b, "(?%d)", r); return; }
    put(b, "%s", g->at[rnd((unsigned)g->nat)]);
}
static void g_cat(Gen *g, Buf *b, int d)
{
    int n = 1 + (int)rnd(d ? 3 : 4);
    for (int i = 0; i < n; i++) {
        if (g->gates && chance(18)) { g_gate(g, b); continue; }
        if (g->kreset && chance(12)) { put(b, "\\K"); continue; }
        g_atom(g, b, d);
        if (chance(d ? 45 : 65)) g_quant(g, b);
    }
}
static void g_alt(Gen *g, Buf *b, int d)
{
    int n = chance(d ? 35 : 10) ? 2 + (int)rnd(2) : 1;
    for (int i = 0; i < n; i++) {
        if (i) put(b, "|");
        if (g->empty && chance(20)) continue;
        g_cat(g, b, d);
    }
}
/* Shapes the reference and empty-way clauses are about: a loop, groups that can
 * be empty under cuts and loops, references, in any order and nesting. */
static const char *A(Gen *g) { return g->at[rnd((unsigned)g->nat)]; }
static const char *G(Gen *g) { g->ncap++; return g->named ? "(?<n>" : "("; }
static void t_grp(Gen *g, Buf *b)       /* a group that can be empty */
{
    static const char *w[] = { "", "(?>", "", "", "", "" };
    static const char *e[] = { ")", "))", ")%s)+", ")%s)*", ")?", ")?+" };
    unsigned k = rnd(6);
    if (k == 2 || k == 3) { put(b, "(?:"); if (chance(40)) put(b, "%s", A(g)); } else put(b, "%s", w[k]);
    put(b, "%s", G(g));
    static const char *q[] = { "*", "?", "*+", "?+", "??", "*?", "{0,2}", "{0}", "", "+" };
    switch (rnd(6)) {
    case 0: put(b, "%s|", A(g)); break;
    case 1: put(b, "|%s", A(g)); break;
    case 2: break;
    case 3: put(b, "%s%s%s%s", A(g), q[rnd(10)], A(g), q[rnd(10)]); break;
    default: put(b, "%s%s", A(g), q[rnd(10)]);
    }
    if (k == 2 || k == 3) put(b, e[k], chance(40) ? A(g) : ""); else put(b, "%s", e[k]);
}
static void t_ref(Gen *g, Buf *b)
{
    if (g->named && g->ncap) { put(b, chance(20) ? "(?i:\\k<n>)" : "\\k<n>"); return; }
    int r = 1 + (int)rnd(g->ncap ? (unsigned)g->ncap : 1); if (r > g->maxref) g->maxref = r;
    static const char *f[] = { "\\%d", "\\%d", "(?i:\\%d)", "(?:\\%d)?", "(?:\\%d)*", "(?:\\%d)+", "(?!\\%d)", "(?=\\%d)", "(?%d)", "(?-i:\\%d)" };
    put(b, f[rnd(10)], r);
}
static void t_loop(Gen *g, Buf *b)
{
    static const char *q[] = { "+", "*", "{2}", "{1,2}", "{2,}", "+?", "{1,3}", "{3}", "*?", "{2,3}?", "++" };
    if (chance(50)) { put(b, "%s%s", A(g), q[rnd(11)]); return; }
    put(b, "(?:");
    if (chance(80)) put(b, "%s", A(g));
    if (chance(30)) { put(b, "(?:"); t_grp(g, b); put(b, "|"); if (chance(60)) t_grp(g, b); put(b, ")"); }
    else if (chance(75)) t_grp(g, b);
    if (chance(20)) t_ref(g, b);
    if (chance(60)) put(b, "%s", A(g));
    put(b, ")%s", q[rnd(11)]);
}
static void t_gen(Gen *g, Buf *b)
{
    int n = 2 + (int)rnd(3), wrap = chance(20);
    g->nat = 2 + (int)rnd(2);
    if (chance(12)) { g->named = 1; put(b, "(?J)"); }
    if (wrap) put(b, "(?:");
    for (int i = 0; i < n; i++) switch (rnd(5)) {
        case 0: case 1: t_loop(g, b); break;
        case 2: t_grp(g, b); break;
        case 3: t_ref(g, b); break;
        default: if (chance(50)) put(b, "%s", A(g)); else t_ref(g, b);
    }
    if (chance(50)) t_ref(g, b);
    if (chance(15)) put(b, "$");
    if (wrap) put(b, chance(50) ? ")+" : "){2}");
}
/* Loops one body copy can serve (the backward walk, the counter), holding
 * groups that only some passes set, inside loops, groups and calls. */
static void v_body(Gen *g, Buf *b)
{
    int k = 2 + (int)rnd(2), s = (int)rnd(3);
    for (int i = 0; i < k; i++) {
        if (i) put(b, "|");
        int c = chance(60), all = chance(40);
        if (c && all) { g->ncap++; put(b, "("); }
        put(b, "%s", g->at[(i + s) % 3]);
        int n = (int)rnd(3);
        for (int j = 0; j < n; j++) {
            if (c && !all && j == 0) { g->ncap++; put(b, "(%s)", g->at[(i + j + 1) % 3]); }
            else put(b, "%s%s", g->at[(i + j + 1) % 3], chance(20) ? "{2}" : "");
        }
        if (c && all) put(b, ")");
    }
}
static void v_loop(Gen *g, Buf *b, int d)
{
    static const char *q[] = { "+", "*", "{1,3}", "{2,}", "{2,5}", "{0,4}", "{2}", "+?", "{1,4}?", "*?", "{3,}", "{0,9}", "*+", "{1,3}+" };
    int cap = chance(35);
    if (cap) g->ncap++;
    put(b, cap ? "((?:" : "(?:"); v_body(g, b);
    if (d < 2 && chance(20)) { put(b, "|"); v_loop(g, b, d + 1); }
    put(b, ")%s%s", q[rnd(14)], cap ? ")" : "");
}
static void v_gen(Gen *g, Buf *b)
{
    static const char *o[] = { "+", "*", "{2}", "{1,2}", "?", "", "+?", "{2,}" };
    for (int i = g->nat; i < 3; i++) g->at[i] = g->p->atom[rnd(2) ? 0 : 2];
    g->nat = 3;
    int n = 1 + (int)rnd(2);
    for (int i = 0; i < n; i++) {
        int w = chance(45), c = w && chance(50);
        if (w) { if (c) g->ncap++; put(b, c ? "(" : chance(30) ? "(?>" : "(?:"); if (chance(35)) put(b, "%s%s", A(g), chance(30) ? "?" : ""); }
        v_loop(g, b, 0);
        if (w) { if (chance(50)) put(b, "%s%s", A(g), chance(30) ? "?" : ""); if (chance(20)) t_ref(g, b); put(b, ")%s", o[rnd(8)]); }
        if (chance(35)) put(b, "%s%s", A(g), chance(30) ? "*" : "");
        if (chance(35)) t_ref(g, b);
        if (g->ncap && chance(20)) { int r = 1 + (int)rnd((unsigned)g->ncap); put(b, "(?%d)%s", r, chance(30) ? "?" : ""); }
    }
    if (chance(20)) put(b, "$");
}
static int gen(Gen *g, Buf *b, int pr)
{
    memset(g, 0, sizeof *g);
    b->n = 0; b->s[0] = 0;
    g->p = &prof[pr < 0 ? (int)rnd(NPROF) : pr];
    int all = 0; while (g->p->atom[all]) all++;
    g->nat = 2 + (int)rnd(4);
    for (int i = 0; i < g->nat; i++) g->at[i] = g->p->atom[rnd((unsigned)all)];
    g->caps = chance(70); g->refs = g->caps && chance(45); g->calls = g->caps && chance(35);
    g->looks = chance(35); g->gates = chance(45); g->atomic = chance(35); g->lazy = chance(45);
    g->poss = chance(30); g->empty = chance(30); g->kreset = chance(15); g->counted = chance(55);
    g->scoped = g->p->icase && chance(50);
    g->budget = 4 + (int)rnd(9);
    if (chance(50)) {   /* small patterns over two or three atoms, one or two features turned up */
        g->nat = 2 + (int)rnd(2); g->budget = 3 + (int)rnd(5);
        if (chance(50)) { g->caps = 1; g->refs = 1; if (chance(60)) g->empty = 1; }
        else if (chance(40)) { g->caps = 1; g->calls = 1; }
        g->looks = g->looks && chance(40); g->gates = g->gates && chance(60);
    }
    int tm = (int)rnd(100);
    if (tm < 25) t_gen(g, b); else if (tm < 50) v_gen(g, b); else g_alt(g, b, 0);
    return b->n < 120 && g->maxref <= g->ncap;
}

/* ---- judges ---- */
static pcre2_match_context *mc;
static pcre2_code *comp(const char *p, uint32_t o, int jit)
{
    int e; PCRE2_SIZE eo;
    pcre2_code *c = pcre2_compile((PCRE2_SPTR)p, PCRE2_ZERO_TERMINATED, o | PCRE2_NO_AUTO_POSSESS | PCRE2_NO_START_OPTIMIZE, &e, &eo, NULL);
    if (c && jit) pcre2_jit_compile(c, PCRE2_JIT_COMPLETE);
    return c;
}
typedef struct { int rc; long v[20]; } Ans;
static void ask(const pcre2_code *c, pcre2_match_data *md, const char *s, int n, int st, int ncap, uint32_t mo, Ans *a)
{
    int rc = pcre2_match(c, (PCRE2_SPTR)s, (PCRE2_SIZE)n, (PCRE2_SIZE)st, mo | PCRE2_NO_UTF_CHECK, md, mc);
    a->rc = rc >= 0 ? 1 : rc == PCRE2_ERROR_NOMATCH ? 0 : -1;
    PCRE2_SIZE *o = pcre2_get_ovector_pointer(md);
    for (int i = 0; i < 2 * (ncap + 1) && i < 20; i++) a->v[i] = rc >= 0 && i < 2 * rc ? (long)o[i] : -1;
}
static int same(const Ans *a, const Ans *b, int ncap) { return a->rc == b->rc && !memcmp(a->v, b->v, sizeof(long) * 2 * (size_t)(ncap + 1)); }
static void show(const char *n, const Ans *a, int ncap)
{
    printf(" %s=", n);
    if (a->rc < 0) { printf("giveup"); return; }
    if (!a->rc) { printf("none"); return; }
    for (int i = 0; i <= ncap; i++) printf("%s%ld..%ld", i ? "," : "", a->v[2 * i], a->v[2 * i + 1]);
}
static void showtext(const char *s, int n) { putchar('"'); for (int i = 0; i < n; i++) if (s[i] >= 32 && s[i] < 127) putchar(s[i]); else printf("\\x%02x", (unsigned char)s[i]); putchar('"'); }

static long n_pat, n_ref, n_nomark, n_bad, n_pc, n_marked, n_cells, n_hit, n_giveup, n_wrongB, n_wrongC;
/* A longer text: a few short blocks, each repeated. Returns its length in
 * bytes; off[] holds the character starts. */
static int longtext(char *s, int *off, int *nc, const char *const *ch, int nch)
{
    int n = 0, k = 0, want = 8 + (int)rnd(40);
    while (k < want) {
        int bl = 1 + (int)rnd(4), rep = 1 + (int)rnd(12), w[4];
        for (int i = 0; i < bl; i++) w[i] = (int)rnd((unsigned)nch);
        for (int r = 0; r < rep && k < want; r++) for (int i = 0; i < bl && k < want; i++) {
            off[k++] = n; size_t l = strlen(ch[w[i]]); memcpy(s + n, ch[w[i]], l); n += (int)l;
        }
    }
    off[k] = n; *nc = k;
    return n;
}
/* the whole test of one pattern; returns 1 on a confirmed difference */
static int test(const char *pat, int icase, int utf, int ucp, const char **ch, int nch, int maxlen, int verbose)
{
    pcrec_options o; pcrec_default_options(&o);
    o.features = "all"; o.engine = PCREC_ENGINE_VM; o.encoding = utf ? PCREC_ENC_UTF8 : 0;
    if (icase) o.flags |= PCREC_CASELESS;
    if (ucp || utf) o.flags |= PCREC_UCP;
    pcrec_output out; pcrec_error err; memset(&out, 0, sizeof out);
    hk_ran = 0; up_utf = utf;
    n_pat++;
    if (pcrec_compile(pat, &o, &out, &err) == 0) { pcrec_output_free(&out); }
    if (!hk_ran) { n_ref++; if (verbose) printf("refused: %s\n", err.msg); return 0; }
    if (verbose) printf("C %s\nB %s\nmarks %d bad %d\n", bufC.s, bufB.s, hk_marks, hk_bad);
    if (hk_bad) { n_bad++; return 0; }
    if (!hk_marks) { n_nomark++; if (!verbose && rnd(8)) return 0; } else { n_marked++; if (getenv("DUMP")) printf("DUMP\t%s\n", pat); }
    uint32_t po = (utf ? PCRE2_UTF | PCRE2_UCP : 0) | (ucp ? PCRE2_UCP : 0) | PCRE2_DUPNAMES;
    pcre2_code *A = comp(pat, po | (icase ? PCRE2_CASELESS : 0), 1), *B = comp(bufB.s, po, 1), *C = comp(bufC.s, po, 1);
    int bad = 0;
    if (!A || !B || !C) { n_pc++; if (verbose || (A && !C)) printf("PCRE2REFUSES %d%d%d %s\n", !!A, !!B, !!C, pat); goto end; }
    uint32_t nc; pcre2_pattern_info(A, PCRE2_INFO_CAPTURECOUNT, &nc);
    if (nc > 8) goto end;
    pcre2_match_data *md = pcre2_match_data_create(12, NULL);
    int idx[16];
    for (int len = 0; len <= maxlen && !bad; len++) {
        memset(idx, 0, sizeof idx);
        for (int more = 1; more && !bad; ) {
            char s[80]; int off[17], n = 0;
            for (int i = 0; i < len; i++) { off[i] = n; size_t l = strlen(ch[idx[i]]); memcpy(s + n, ch[idx[i]], l); n += (int)l; }
            off[len] = n;
            int st = 0;
            for (int pass = 0; pass < 2; pass++) {
                if (pass) { if (len < 2 || rnd(3)) break; st = 1 + (int)rnd((unsigned)len); }
                Ans a, b, c;
                ask(A, md, s, n, off[st], (int)nc, 0, &a); ask(B, md, s, n, off[st], (int)nc, 0, &b); ask(C, md, s, n, off[st], (int)nc, 0, &c);
                n_cells++; if (a.rc > 0) n_hit++;
                if (a.rc < 0 || b.rc < 0 || c.rc < 0) { n_giveup++; goto done; }
                if (same(&a, &b, (int)nc) && same(&a, &c, (int)nc)) continue;
                Ans ai, bi, ci;
                ask(A, md, s, n, off[st], (int)nc, PCRE2_NO_JIT, &ai); ask(B, md, s, n, off[st], (int)nc, PCRE2_NO_JIT, &bi); ask(C, md, s, n, off[st], (int)nc, PCRE2_NO_JIT, &ci);
                int wc = !same(&ai, &ci, (int)nc), wb = !same(&bi, &ci, (int)nc);
                if (!wc && !wb) { if (verbose) printf("JIT-only difference\n"); continue; }
                bad = 1; if (wb) n_wrongB++; else n_wrongC++;
                printf("%s\t%s%s%s\t%s\t", wb ? "MARK" : "PRE", icase ? "i" : "", utf ? "u" : "", ucp ? "U" : "", pat);
                showtext(s, n); printf(" @%d", off[st]); show("A", &ai, (int)nc); show("C", &ci, (int)nc); show("B", &bi, (int)nc);
                printf("\n"); fflush(stdout);
                break;
            }
            int i = len - 1; while (i >= 0 && ++idx[i] == nch) idx[i--] = 0;
            more = i >= 0;
        }
    }
    for (int t = 0; t < 30 && !bad && maxlen > 0; t++) {
        char s[400]; int off[64], k, n = longtext(s, off, &k, ch, nch), st = off[rnd(3) ? 0 : rnd((unsigned)k)];
        Ans a, b, c;
        ask(A, md, s, n, st, (int)nc, PCRE2_NO_JIT, &a); ask(B, md, s, n, st, (int)nc, PCRE2_NO_JIT, &b); ask(C, md, s, n, st, (int)nc, PCRE2_NO_JIT, &c);
        if (a.rc < 0 || b.rc < 0 || c.rc < 0) break;
        n_cells++; n_hit += a.rc > 0;
        int wc = !same(&a, &c, (int)nc), wb = !same(&b, &c, (int)nc);
        if (!wc && !wb) continue;
        bad = 1; if (wb) n_wrongB++; else n_wrongC++;
        printf("%s\t%s%s%s\t%s\t", wb ? "MARK" : "PRE", icase ? "i" : "", utf ? "u" : "", ucp ? "U" : "", pat);
        showtext(s, n); printf(" @%d", st); show("A", &a, (int)nc); show("C", &c, (int)nc); show("B", &b, (int)nc); printf("\n"); fflush(stdout);
    }
done:
    pcre2_match_data_free(md);
end:
    pcre2_code_free(A); pcre2_code_free(B); pcre2_code_free(C);
    return bad;
}

#ifndef HUNT_LIB
int main(int argc, char **argv)
{
    hunt_hook = hook;
    mc = pcre2_match_context_create(NULL);
    pcre2_set_match_limit(mc, 200000); pcre2_set_depth_limit(mc, 20000);
    for (w_get = 0; w_get < 2; w_get++) test(w_get ? "\\W" : "\\w", 0, 1, 0, NULL, 0, -1, 0);
    w_get = -1; n_pat = 0;
    if (argc > 2 && !strcmp(argv[1], "-p")) {
        const char *f = argc > 3 ? argv[3] : "", *al = argc > 4 ? argv[4] : "abc\n";
        if (getenv("PLANT")) hunt_plant = atoi(getenv("PLANT"));
        static char cs[8][5]; const char *ch[8]; int n = 0;
        for (const char *p = al; *p && n < 8; n++) { int k = 0; do cs[n][k++] = *p++; while (((unsigned char)*p & 0xC0) == 0x80 && strchr(f, 'u')); cs[n][k] = 0; ch[n] = cs[n]; }
        int r = test(argv[2], !!strchr(f, 'i'), !!strchr(f, 'u'), !!strchr(f, 'U'), ch, n, n > 3 ? 6 : 7, 1);
        printf(r ? "DIFFERENT\n" : "same on %ld cells, %ld matches\n", n_cells, n_hit);
        return r;
    }
    rs = strtoull(argv[1], 0, 10) * 0x9E3779B97F4A7C15ull + 88172645463325252ull; for (int i = 0; i < 20; i++) rnd(2);
    double secs = atof(argv[2]); int pr = atoi(argv[3]);
    if (argc > 4) hunt_plant = atoi(argv[4]);
    struct timespec t0, t; clock_gettime(CLOCK_MONOTONIC, &t0);
    static Buf b; Gen g;
    for (;;) {
        clock_gettime(CLOCK_MONOTONIC, &t);
        if ((double)(t.tv_sec - t0.tv_sec) > secs) break;
        if (!gen(&g, &b, pr)) continue;
        const Prof *p = g.p; int all = 0; while (p->ch[all]) all++;
        const char *ch[12]; int n = 0, k = 3;
        for (int i = 0; i < all && n < k; i++) if ((int)rnd((unsigned)(all - i)) < k - n) ch[n++] = p->ch[i];
        test(b.s, p->icase, p->utf, p->ucp, ch, n, 6, 0);
    }
    printf("DONE seed=%s prof=%d plant=%d patterns=%ld refused=%ld unparse-skip=%ld pcre2-refused=%ld unmarked=%ld marked=%ld cells=%ld matched=%ld giveup=%ld MARK-wrong=%ld PRE-wrong=%ld\n",
           argv[1], pr, hunt_plant, n_pat, n_ref, n_bad, n_pc, n_nomark, n_marked, n_cells, n_hit, n_giveup, n_wrongB, n_wrongC);
    return 0;
}
#endif
