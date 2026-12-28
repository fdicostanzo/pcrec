/* hunt_skip.c -- D244 rule hunt, group 3: the skips to a possible start, the EMITTED C against libpcre2.
 * Built from group 2's hunt_count.c (same trees, printer and judge). Each pattern is compiled under the default and under EVERY
 * set of cfg_name[] (one skip off, or another one pushed in); sets that give the same C are dropped. Texts are drawn from the
 * pattern, damaged, and laid into filler so that hits stand at every offset round a word and a vector block; an unreadable page
 * follows the text, or precedes it. Every text is searched from its start position, and iterated from there with <p>_next against
 * PCRE2's own loop (docs/spec/match_api.md 3.8).
 *   hunt_skip SEED SECONDS WORKDIR [O]       O: -O level of the emitted C (0 default)
 *   hunt_skip -f FILE WORKDIR [O]            FLAGS TAB PATTERN [TAB ALPHABET]
 * env PLANT=n planted mistake n (only with -DPLANTS). CALLOUTS=1 callouts. STYLE=n one style. NEED=set: only patterns whose C that
 * set changes. SIMD=1 adds the vector sets. LOOSE=n: percent kept of the patterns whose C no skip's switch changes (15). */
#define PCRE2_CODE_UNIT_WIDTH 8
#include <pcre2.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include <stdarg.h>
#include <time.h>
#include <dlfcn.h>
#include <unistd.h>
#include <signal.h>
#include <glob.h>
#include <sys/mman.h>
#include <sys/wait.h>
#include "core/internal.h"
#include "pcrec.h"
#ifdef PLANTS
extern int hunt_plant;
#endif

static uint64_t rs;
static unsigned rnd(unsigned n) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return (unsigned)((rs >> 11) % n); }
static int chance(int pc) { return (int)rnd(100) < pc; }

/* ---- profiles: an atom's text, and the characters it can match (indexes into ch) ---- */
typedef struct { const char *t; const char *m; } At;
typedef struct { const char *name; int ic, utf, ucp, w; const char *ch[8]; At at[17]; const char *fill; } Prof;   /* fill: filler characters no plain letter matches */
static const Prof prof[] = {
 { "ascii", 0,0,0, 6, { "a","b","c","d","x","\n" }, { {"a","0"},{"b","1"},{"c","2"},{"d","3"},{"[ab]","01"},{"[^a]","12345"},{".","01234"},{"\\w","01234"},{"[bc]","12"},{"x","4"},{"[a-d]","0123"},{"[^\\n]","01234"} }, ".- " },
 { "rare", 0,0,0, 6, { "a","e","@","#","0"," ","z" }, { {"@","2"},{"#","3"},{"a","0"},{"e","1"},{"\\d","4"},{"\\w","0146"},{"[a-e]","01"},{"\\s","5"},{"z","6"},{"[^@]","013456"},{"[a-z]","016"},{"@","2"},{"[^#\\s]","01246"},{" ","5"},{"[#@]","23"},{"0","4"} }, "e t" },
 { "ab", 0,0,0, 3, { "a","b" }, { {"a","0"},{"b","1"},{"a","0"},{"[ab]","01"} }, ".xz" },
 { "line", 0,0,0, 3, { "a","b","\n","\r"," " }, { {"a","0"},{"b","1"},{"\\n","2"},{"\\s","234"},{"[^\\n]","0134"},{"[^a]","1234"},{"\\N","0134"},{"a","0"},{"\\w","01"},{"(?s:.)","01234"} }, ".\n\r" },
 { "icase", 1,0,0, 2, { "a","A","b","B","k","K" }, { {"a","01"},{"B","23"},{"(?-i:a)","0"},{"[^a]","2345"},{"k","45"},{"(?-i:K)","5"},{"A","01"},{"[ak]","0145"} }, ".x-" },
 { "high", 0,0,0, 3, { "\x01","\x7f","\x80","\xff","a","\xe9" }, { {"\\x00","4"},{"\\x7f","1"},{"\\x80","2"},{"\\xff","3"},{"a","4"},{"[\\x80-\\xff]","235"},{"[^a]","01235"},{"[\\x00-\\x1f]","0"},{"[\\x7f\\x80]","12"},{"\\W","01235"},{"\\xe9","5"},{"[^\\xff]","01245"} }, "\x02.\xfe" },
 { "utf8i", 1,1,0, 3, { "k","K","\xe2\x84\xaa","s","\xc5\xbf","\xc3\xa9","\xc3\x89","a" }, { {"k","012"},{"s","34"},{"\\x{e9}","56"},{"\\x{212a}","012"},{"(?-i:k)","0"},{"[k\\x{e9}]","01256"},{"[^k]","34567"},{".","01234567"},{"\\x{17f}","34"},{"a","7"},{"[a-s]","0123457"} }, ".x" },
 { "utf8", 0,1,0, 4, { "a","\xc3\xa9","\xe2\x82\xac","b","\xf0\x9f\x98\x80","\xc2\x80","\xc3\xa8" }, { {"a","0"},{"\\x{e9}","1"},{"\\x{20ac}","2"},{"[^a]","123456"},{"[a\\x{20ac}]","02"},{".","0123456"},{"\\w","0136"},{"\\x{1f600}","4"},{"\\x{80}","5"},{"[\\x{e8}\\x{e9}]","16"},{"b","3"},{"[^\\x{e9}]","023456"},{"[\\x{80}-\\x{ffff}]","1256"} }, ".x" },
 { "mixed", 0,0,0, 2, { "a","A","b","B","k","K" }, { {"a","0"},{"A","1"},{"b","2"},{"(?i:a)","01"},{"[ab]","02"},{"(?i:b)","23"},{"(?i:k)","45"},{"[^ab]","1345"} }, ".x" },
};
enum { NPROF = sizeof prof / sizeof *prof };

/* ---- pattern trees ---- */
typedef enum { N_AT, N_CAT, N_ALT, N_GRP, N_REP, N_LOOK, N_REF, N_CALL, N_GATE, N_EMPTY, N_KR, N_CO } Kind;
typedef struct Node { Kind k; int m, n, mode, no; const char *t; const char *cs; struct Node *kid[10]; int nk; } Node;
static Node pool[400]; static int npool;
static Node *nw(Kind k) { Node *x = &pool[npool < 399 ? npool++ : 399]; memset(x, 0, sizeof *x); x->k = k; return x; }
typedef struct { const Prof *p; At at[4]; int nat, ncap, budget, reps, caps, refs, calls, looks, gates, atomic, lazy, poss, empty, kr, co, big, maxref, open[12], nopen; } Gen;
static Node *g_alt(Gen *g, int d);
static Node *g_atom0(Gen *g) { Node *x = nw(N_AT); At a = g->at[rnd((unsigned)g->nat)]; x->t = a.t; x->cs = a.m; return x; }
static Node *g_group(Gen *g, Node *in, int cap) { (void)g; Node *x = nw(N_GRP); x->mode = cap; x->kid[0] = in; x->nk = 1; return x; }
static void g_counts(Gen *g, Node *r, int d)
{
    static const int ms[] = { 0,0,1,1,2,2,3,3,4,5,6,7,8,9,10,15,16,17 }, ad[] = { 0,0,1,1,2,3,5,6,7,8,9,16 };
    int lim = d ? 6 : 18;
    if (g->big == 0) lim = 8;
    r->m = ms[rnd((unsigned)lim)];
    int a = ad[rnd(d ? 6u : g->big ? 12u : 7u)];
    r->n = chance(22) ? -1 : r->m + a;
    if (r->n == 0 && chance(80)) r->n = 1 + (int)rnd(3);
    r->mode = g->lazy && chance(30) ? 1 : g->poss && chance(30) ? 2 : 0;
}
static Node *g_item(Gen *g, int d)
{
    g->budget--;
    unsigned x = rnd(100);
    int leaf = d > 4 || g->budget < 0;
    if (!leaf && x < 38) {
        if (g->caps && chance(60)) { int no = ++g->ncap; g->open[g->nopen++] = no; Node *in = g_alt(g, d + 1); g->nopen--; Node *r = g_group(g, in, 1); r->no = no; return r; }
        return g_group(g, g_alt(g, d + 1), g->atomic && chance(35) ? 2 : 0);
    }
    if (!leaf && g->looks && x < 48) { Node *l = nw(N_LOOK); l->mode = (int)rnd(5); l->nk = 1;
        if ((l->mode == 2 || l->mode == 3) && chance(35)) { Node *a = nw(N_ALT); int k = 2 + (int)rnd(2); for (int i = 0; i < k; i++) { Node *c = nw(N_CAT); int w = 1 + (int)rnd(2); while (w--) c->kid[c->nk++] = g_atom0(g); a->kid[a->nk++] = c; } l->kid[0] = a; }
        else if (l->mode == 2 || l->mode == 3) { l->kid[0] = g_atom0(g); if (chance(30)) { Node *r = nw(N_REP); r->m = 1 + (int)rnd(3); r->n = r->m + (int)rnd(3); r->kid[0] = l->kid[0]; r->nk = 1; l->kid[0] = r; } }
        else l->kid[0] = g_alt(g, d + 2);
        return l; }
    if (g->refs && x < 62) { Node *r = nw(N_REF); r->no = 1 + (int)rnd(3); if (r->no > g->maxref) g->maxref = r->no; return r; }
    if (g->calls && x < 72) { Node *r = nw(N_CALL); r->no = chance(8) ? 0 : 1 + (int)rnd(3); if (r->no > g->maxref) g->maxref = r->no; return r; }
    if (g->gates && x < 80) { static const char *t[] = { "$","\\b","\\B","^","\\z","\\G","(?m:^)","(?m:$)","\\Z" }; Node *r = nw(N_GATE); r->t = t[rnd(9)]; return r; }
    if (g->kr && x < 84) return nw(N_KR);
    if (g->co && x < 92) { Node *r = nw(N_CO); r->no = 1 + (int)rnd(3); return r; }
    return g_atom0(g);
}
static Node *g_cat(Gen *g, int d)
{
    Node *c = nw(N_CAT); int n = 1 + (int)rnd(d ? 3 : 4);
    for (int i = 0; i < n; i++) {
        Node *x = g_item(g, d);
        int q = x->k == N_GRP ? 70 : x->k == N_AT ? 35 : x->k == N_REF ? 25 : x->k == N_CALL ? 40 : x->k == N_LOOK ? 25 : 0;
        if (chance(q)) { Node *r = nw(N_REP); g_counts(g, r, d); r->kid[0] = x; r->nk = 1; x = r; g->reps++; }
        c->kid[c->nk++] = x;
    }
    return c;
}
static Node *g_alt(Gen *g, int d)
{
    int n = chance(d ? 50 : 8) ? 2 + (int)rnd(2) : 1;
    if (n == 1) return g_cat(g, d);
    Node *a = nw(N_ALT);
    for (int i = 0; i < n; i++) a->kid[a->nk++] = g->empty && chance(18) ? nw(N_EMPTY) : g_cat(g, d);
    return a;
}
/* The main shape: [prefix] (loop over a choice, with groups set in some passes only) [suffix reading them] */
static Node *g_shape(Gen *g)
{
    Node *c = nw(N_CAT);
    if (chance(20)) { Node *x = nw(N_GATE); x->t = chance(70) ? "^" : "\\G"; c->kid[c->nk++] = x; }
    if (chance(30)) { Node *x = g_item(g, 2); if (chance(40)) { Node *r = nw(N_REP); g_counts(g, r, 1); r->kid[0] = x; r->nk = 1; if (x->k != N_GATE && x->k != N_KR && x->k != N_CO) x = r; } c->kid[c->nk++] = x; }
    int loops = 1 + chance(35);
    for (int l = 0; l < loops; l++) {
        int cap = chance(30), no = 0; if (cap) no = ++g->ncap;
        Node *a = nw(N_ALT); int nb = 2 + (int)rnd(2);
        for (int i = 0; i < nb; i++) {
            if (g->empty && chance(15)) { a->kid[a->nk++] = nw(N_EMPTY); continue; }
            Node *b = nw(N_CAT); int k = 1 + (int)rnd(3);
            int all = g->caps && chance(35), n1 = all ? ++g->ncap : 0;
            for (int j = 0; j < k; j++) {
                Node *x = chance(70) ? g_atom0(g) : g_item(g, 2);
                if (g->caps && !all && chance(25)) { x = g_group(g, x, 1); x->no = -1; }
                if (chance(12) && x->k != N_GATE && x->k != N_KR && x->k != N_CO) { Node *r = nw(N_REP); g_counts(g, r, 1); r->kid[0] = x; r->nk = 1; x = r; }
                b->kid[b->nk++] = x;
            }
            if (all) { b = g_group(g, b, 1); b->no = n1; }
            a->kid[a->nk++] = b;
        }
        Node *x = g_group(g, a, 0), *r = nw(N_REP); g_counts(g, r, 0); r->kid[0] = x; r->nk = 1; x = r; g->reps++;
        if (cap) { x = g_group(g, x, 1); x->no = no; }
        if (g->atomic && chance(15)) x = g_group(g, x, 2);
        if (chance(15)) { x = x->k == N_GRP ? x : g_group(g, x, 0); r = nw(N_REP); g_counts(g, r, 1); r->kid[0] = x; r->nk = 1; x = r; }
        c->kid[c->nk++] = x;
        if (chance(45)) c->kid[c->nk++] = g_atom0(g);
    }
    if (g->refs && chance(60)) { Node *r = nw(N_REF); r->no = 1 + (int)rnd(3); if (r->no > g->maxref) g->maxref = r->no; c->kid[c->nk++] = r; }
    else if (c->nk < 6 && chance(30)) { Node *x = nw(N_GATE); x->t = chance(60) ? "$" : "\\b"; c->kid[c->nk++] = x; }
    return c;
}
static Node *lit(Gen *g, int i) { Node *x = nw(N_AT); At a = g->at[i % g->nat]; x->t = a.t; x->cs = a.m; return x; }
static Node *rep(Node *x, int m, int n, int mode) { Node *r = nw(N_REP); r->m = m; r->n = n; r->mode = mode; r->kid[0] = x; r->nk = 1; return r; }
static Node *cat2(Node *a, Node *b) { Node *c = nw(N_CAT); c->kid[c->nk++] = a; if (b) c->kid[c->nk++] = b; return c; }
static Node *gate(const char *t) { Node *x = nw(N_GATE); x->t = t; return x; }
static Node *txt(const char *t, const char *m) { Node *x = nw(N_AT); x->t = t; x->cs = m; return x; }
static Node *capg(Gen *g, Node *x) { x = g_group(g, x, 1); g->ncap++; return x; }
/* ---- group 3's shapes: what can stand first, last and between, on literal runs and class loops ---- */
typedef struct { int runs, loops, opts, looks, gates, grps, refs, calls, kr, co, front, end, alts, depth, fixed; } Style;
static Style sty;
static const Style styles[] = {      /* percentages; one style a pattern */
 /* 0 a run, plainly        */ { 60,10,10, 0, 5,15, 0,0, 0,0, 40,20, 25,1,0 },
 /* 1 loops then a landmark */ { 35,45,15, 0, 5,10, 0,0, 0,0, 30,20, 12,1,0 },
 /* 2 fixed width, looks    */ { 45, 0, 0,25,12,15, 0,0, 0,0, 35,15, 35,1,1 },
 /* 3 looks everywhere      */ { 35,15,10,30, 8,10, 0,0, 0,0, 50,20, 25,2,0 },
 /* 4 gates everywhere      */ { 35,15,12, 5,30,12, 0,0, 0,0, 70,45, 40,2,0 },
 /* 5 end pinned            */ { 35,20,15, 8, 8,15, 0,0, 0,0, 25,95, 35,1,0 },
 /* 6 the VM with a search  */ { 35,18,12, 8, 5,20,25,0, 0,0, 35,20, 20,2,0 },
 /* 7 calls, \K             */ { 35,15,12, 8, 6,25, 8,18,8,0, 35,20, 25,2,0 },
 /* 8 empty things first    */ { 30,15,35,12,12,15, 8,0, 0,0, 90,25, 30,2,0 },
 /* 9 anything              */ { 30,15,15,12,12,20,10,8,5,0, 50,30, 25,2,0 },
 /*10 callouts              */ { 35,15,15, 8, 8,15, 5,0,0,25, 50,20, 25,1,0 },
};
enum { NSTYLE = sizeof styles / sizeof *styles };
static Node *s_seq(Gen *g, int d, int items);
static Node *s_lit(Gen *g) { for (int i = 0; i < 6; i++) { Node *x = g_atom0(g); if (strlen(x->cs) == 1 || g->p->ic) return x; } return g_atom0(g); }
static Node *s_run(Gen *g, int n) { Node *c = nw(N_CAT); while (n-- > 0) c->kid[c->nk++] = chance(85) ? s_lit(g) : g_atom0(g); return c; }
static Node *s_gate(void) { static const char *t[] = { "^","(?m:^)","\\b","\\B","\\G","$","(?m:$)","\\z","\\Z","\\A" }; return gate(t[rnd(10)]); }
static Node *s_look(Gen *g, int mode)      /* 0 ahead 1 not ahead 2 behind 3 not behind 4 non-atomic ahead */
{
    Node *l = nw(N_LOOK), *b; l->mode = mode; l->nk = 1; int behind = mode == 2 || mode == 3;
    if (chance(18)) { b = nw(N_ALT); int k = 2 + (int)rnd(2); while (k--) b->kid[b->nk++] = chance(12) ? s_gate() : s_run(g, 1 + (int)rnd(3)); }
    else { b = s_run(g, 1 + (int)rnd(3)); if (chance(20) && b->nk < 9) { if (behind) { memmove(b->kid + 1, b->kid, sizeof b->kid[0] * (size_t)b->nk); b->kid[0] = s_gate(); b->nk++; } else b->kid[b->nk++] = s_gate(); }
        if (chance(20)) { int m = (int)rnd(3); Node *r = rep(g_atom0(g), m, behind ? m + 1 + (int)rnd(2) : chance(50) ? -1 : m + 1, 0); if (b->nk < 9) b->kid[b->nk++] = r; } }
    if (g->caps && chance(15)) b = capg(g, b);
    l->kid[0] = b; return l;
}
static Node *s_loop(Gen *g)
{
    Node *x = g_atom0(g); int m = (int)rnd(3); if (chance(20)) x = g_group(g, cat2(x, g_atom0(g)), g->caps && chance(40) ? (g->ncap++, 1) : 0);
    return rep(x, m, chance(65) ? -1 : m + 1 + (int)rnd(6), chance(70) ? 0 : 1 + (int)rnd(2));
}
static Node *s_piece(Gen *g, int d)
{
    const Style *s = &sty; int tot = s->runs + s->loops + s->opts + s->looks + s->gates + (d < s->depth ? s->grps : 0) + s->refs + s->calls + s->kr + s->co, w = (int)rnd((unsigned)tot);
    if ((w -= s->runs) < 0) return s_run(g, 1 + (int)rnd(chance(25) ? 7 : 3));
    if ((w -= s->loops) < 0) { g->reps++; return s_loop(g); }
    if ((w -= s->opts) < 0) { Node *x = chance(60) ? g_atom0(g) : g_group(g, s_run(g, 2), g->caps && chance(40) ? (g->ncap++, 1) : 0); return rep(x, 0, chance(75) ? 1 : 2, chance(70) ? 0 : 1 + (int)rnd(2)); }
    if ((w -= s->looks) < 0) { Node *l = s_look(g, (int)rnd(chance(6) ? 5 : 4)); return chance(8) ? rep(l, (int)rnd(2), 1, 0) : l; }
    if ((w -= s->gates) < 0) { Node *x = s_gate(); return chance(10) ? rep(x, (int)rnd(2), 1, 0) : x; }
    if ((w -= s->refs) < 0) { Node *r = nw(N_REF); r->no = 1 + (int)rnd(2); if (r->no > g->maxref) g->maxref = r->no; return chance(25) ? rep(r, 0, 1 + (int)rnd(2), 0) : r; }
    if ((w -= s->calls) < 0) { Node *r = nw(N_CALL); r->no = chance(5) ? 0 : 1 + (int)rnd(2); if (r->no > g->maxref) g->maxref = r->no; return chance(25) ? rep(r, 0, 1, 0) : r; }
    if ((w -= s->kr) < 0) return nw(N_KR);
    if ((w -= s->co) < 0) { Node *r = nw(N_CO); r->no = 1 + (int)rnd(3); return r; }
    Node *a, *x; int nb = chance(60) ? 2 + (int)rnd(3) : 1;
    if (nb == 1) a = s_seq(g, d + 1, 1 + (int)rnd(2)); else { a = nw(N_ALT); while (nb--) a->kid[a->nk++] = !s->fixed && chance(12) ? nw(N_EMPTY) : s_seq(g, d + 1, 1 + (int)rnd(2)); }
    x = g_group(g, a, g->caps && chance(55) ? (g->ncap++, 1) : g->atomic && chance(25) ? 2 : 0);
    if (chance(s->fixed ? 15 : 35)) { int m = (int)rnd(3); g->reps++; x = s->fixed ? rep(x, m + 1, m + 1, 0) : rep(x, m, chance(45) ? -1 : m + 1 + (int)rnd(3), chance(70) ? 0 : 1 + (int)rnd(2)); }
    return x;
}
static Node *s_seq(Gen *g, int d, int items) { Node *c = nw(N_CAT); while (items-- > 0) c->kid[c->nk++] = s_piece(g, d); return c; }
/* what stands first: a gate, a lookbehind, something that may be empty, a loop with minimum 0 */
static Node *s_front(Gen *g)
{
    switch (rnd(9)) {
    case 0: case 1: return s_gate();
    case 2: return s_look(g, 2);
    case 3: return s_look(g, (int)rnd(4));
    case 4: g->reps++; return rep(g_atom0(g), 0, chance(70) ? -1 : 1 + (int)rnd(8), chance(60) ? 0 : 1 + (int)rnd(2));
    case 5: { Node *a = nw(N_ALT); a->kid[0] = chance(50) ? s_gate() : s_look(g, 2 + (int)rnd(2)); a->kid[1] = chance(50) ? nw(N_EMPTY) : g_atom0(g); a->nk = 2; if (chance(40)) { Node *t = a->kid[0]; a->kid[0] = a->kid[1]; a->kid[1] = t; } return g_group(g, a, g->caps && chance(40) ? (g->ncap++, 1) : 0); }
    case 6: g->reps++; return rep(g_group(g, s_seq(g, 1, 1 + (int)rnd(2)), g->caps && chance(50) ? (g->ncap++, 1) : 0), 0, chance(50) ? -1 : 1 + (int)rnd(3), chance(60) ? 0 : 1);
    case 7: { Node *b = nw(N_CAT); b->kid[0] = rep(g_atom0(g), 0, 1, 0); b->kid[1] = rep(g_atom0(g), 0, chance(50) ? -1 : 1, 0); b->nk = 2; return b; }
    default: { Node *n = txt("(?s:.)", g->p->utf ? "0123" : "01"); g->reps++; return rep(n, 0, chance(60) ? -1 : 1 + (int)rnd(3), chance(50)); }
    }
}
static Node *s_end(void) { static const char *t[] = { "$","\\z","\\Z","$","(?m:$)","\\b" }; return gate(t[rnd(chance(80) ? 4 : 6)]); }
static Node *s_branch(Gen *g)
{
    Node *c = nw(N_CAT);
    if (chance(sty.front)) c->kid[c->nk++] = s_front(g);
    int n = 1 + (int)rnd(4); while (n--) c->kid[c->nk++] = s_piece(g, 0);
    if (chance(sty.end)) { c->kid[c->nk++] = s_end(); if (chance(12)) c->kid[c->nk++] = chance(50) ? s_gate() : s_look(g, (int)rnd(4)); }
    return c;
}
static Node *s_root(Gen *g)
{
    if (!chance(sty.alts)) return s_branch(g);
    Node *a = nw(N_ALT); int nb = 2 + (int)rnd(3); while (nb--) a->kid[a->nk++] = !sty.fixed && chance(4) ? nw(N_EMPTY) : s_branch(g);
    if (chance(35)) return a;
    Node *c = nw(N_CAT); if (chance(40)) c->kid[c->nk++] = chance(40) ? s_front(g) : g_atom0(g);
    c->kid[c->nk++] = g_group(g, a, g->caps && chance(50) ? (g->ncap++, 1) : 0); if (chance(50)) c->kid[c->nk++] = s_piece(g, 1); return c;
}
static char now_pat[400]; static int now_cfg, now_st, now_n; static const char *now_txt, *now_who = "?";   /* what runs now, for a crash */
typedef struct { char s[2048]; int n; } Buf;
static void put(Buf *b, const char *f, ...) { va_list ap; va_start(ap, f); b->n += vsnprintf(b->s + b->n, sizeof b->s - (size_t)b->n, f, ap); va_end(ap); if (b->n > 1900) b->n = 1900; }
/* group numbers are given here, in the order PCRE2 will give them */
static int pr_cap;
static void pr(Buf *b, Node *x, int inlook)
{
    switch (x->k) {
    case N_AT: case N_GATE: put(b, "%s", x->t); return;
    case N_CAT: for (int i = 0; i < x->nk; i++) pr(b, x->kid[i], inlook); return;
    case N_ALT: for (int i = 0; i < x->nk; i++) { if (i) put(b, "|"); pr(b, x->kid[i], inlook); } return;
    case N_GRP: if (x->mode == 1) x->no = ++pr_cap;
        put(b, x->mode == 1 ? "(" : x->mode == 2 ? "(?>" : "(?:"); pr(b, x->kid[0], inlook); put(b, ")"); return;
    case N_REP: {
        Node *k = x->kid[0]; int wrap = k->k == N_REP || k->k == N_CAT || k->k == N_ALT || k->k == N_GATE;
        if (wrap) put(b, "(?:"); pr(b, k, inlook); if (wrap) put(b, ")");
        if (x->n < 0) { if (x->m < 2 && chance(70)) put(b, x->m ? "+" : "*"); else put(b, "{%d,}", x->m); }
        else if (x->m == x->n) put(b, "{%d}", x->m);
        else if (x->m == 0 && x->n == 1 && chance(70)) put(b, "?");
        else put(b, "{%d,%d}", x->m, x->n);
        if (x->mode == 1) put(b, "?"); if (x->mode == 2) put(b, "+");
        return; }
    case N_LOOK: { static const char *o[] = { "(?=", "(?!", "(?<=", "(?<!", "(?*" }; put(b, "%s", o[x->mode]); pr(b, x->kid[0], 1); put(b, ")"); return; }
    case N_REF: put(b, x->mode == 1 ? "(?i:\\%d)" : x->mode == 2 ? "(?-i:\\%d)" : "(?:\\%d)", x->no); return;
    case N_CALL: put(b, "(?%d)", x->no); return;
    case N_EMPTY: return;
    case N_KR: put(b, inlook ? "" : "\\K"); return;
    case N_CO: put(b, "(?C%d)", x->no); return;
    }
}
/* ---- a text drawn from the tree ---- */
enum { TMAX = 700 };
typedef struct { const Prof *p; char s[4096]; int n; int c0[16], c1[16]; Node *grp[16]; int depth, fuel; } Smp;
static void find_grp(Smp *s, Node *x) { if (x->k == N_GRP && x->mode == 1 && x->no < 16) s->grp[x->no] = x; for (int i = 0; i < x->nk; i++) find_grp(s, x->kid[i]); }
static void add(Smp *s, const char *c) { int l = (int)strlen(c); if (s->n + l < TMAX) { memcpy(s->s + s->n, c, (size_t)l); s->n += l; } }
static void smp(Smp *s, Node *x)
{
    if (--s->fuel < 0) return;
    switch (x->k) {
    case N_AT: if (!strcmp(x->t, "\\x00")) { if (s->n < TMAX) s->s[s->n++] = 0; return; } add(s, s->p->ch[x->cs[rnd((unsigned)strlen(x->cs))] - '0']); return;
    case N_CAT: for (int i = 0; i < x->nk; i++) smp(s, x->kid[i]); return;
    case N_ALT: smp(s, x->kid[rnd((unsigned)x->nk)]); return;
    case N_GRP: { int a = s->n; smp(s, x->kid[0]); if (x->mode == 1 && x->no < 16) { s->c0[x->no] = a; s->c1[x->no] = s->n; } return; }
    case N_REP: { int hi = x->n < 0 ? x->m + (int)rnd(chance(15) ? 40 : 4) : x->n, k = x->m + (int)rnd((unsigned)(hi - x->m + 1));
        if (chance(25)) k = x->m; else if (chance(25)) k = hi; else if (chance(8)) k = hi + 1; else if (chance(8) && x->m) k = x->m - 1;
        while (k-- > 0) smp(s, x->kid[0]); return; }
    case N_LOOK: if (x->mode == 2 ? chance(60) : x->mode == 3 ? chance(12) : chance(x->mode == 1 ? 8 : 20)) smp(s, x->kid[0]); return;
    case N_GATE: if (s->p->utf == 0 && strchr(x->t, 'm') && chance(35)) add(s, "\n"); return;
    case N_REF: if (x->no < 16 && s->c1[x->no] > s->c0[x->no]) { char t[TMAX]; int l = s->c1[x->no] - s->c0[x->no]; if (l < 100 && s->n + l < TMAX) { memcpy(t, s->s + s->c0[x->no], (size_t)l); memcpy(s->s + s->n, t, (size_t)l); s->n += l; } } return;
    case N_CALL: if (x->no && x->no < 16 && s->grp[x->no] && s->depth < 4) { s->depth++; smp(s, s->grp[x->no]->kid[0]); s->depth--; } return;
    default: return;
    }
}
static int cb_down(const char *s, int a) { while (a > 0 && ((unsigned char)s[a] & 0xC0) == 0x80) a--; return a; }
static int cb_up(const char *s, int n, int a) { while (a < n && ((unsigned char)s[a] & 0xC0) == 0x80) a++; return a; }
static void fill(Smp *m, int n, int k)      /* n characters no hit is meant to stand in */
{
    const Prof *p = m->p; int way = (int)rnd(5); const char *one = p->ch[rnd((unsigned)k)]; char f[2] = { 0, 0 }; int nf = (int)strlen(p->fill); char f1 = p->fill[rnd((unsigned)nf)];
    while (n-- > 0) switch (way) {
    case 0: f[0] = f1; add(m, f); break;                       /* one stranger */
    case 1: f[0] = p->fill[rnd((unsigned)nf)]; add(m, f); break;
    case 2: add(m, one); break;                                /* one of the pattern's own */
    case 3: add(m, p->ch[rnd((unsigned)k)]); break;
    default: if (chance(12)) add(m, p->ch[rnd((unsigned)k)]); else { f[0] = f1; add(m, f); }
    }
}
/* a pattern from a file has no tree: its texts are built of its own words, the runs of plain characters in it */
static struct { char s[48]; int n; } word[32]; static int nword;
static int hexd(int c) { return c >= '0' && c <= '9' ? c - '0' : (c | 32) >= 'a' && (c | 32) <= 'f' ? (c | 32) - 'a' + 10 : -1; }
static void words(const char *p, int utf)
{
    nword = 0; char b[48]; int n = 0;
    for (const char *q = p;; ) {
        char c[5]; int k = 0;      /* one plain character, or none */
        if (*q == '\\' && q[1] == 'x') { unsigned v = 0; q += 2; if (*q == '{') { q++; while (hexd(*q) >= 0) v = v * 16 + (unsigned)hexd(*q++); if (*q) q++; } else for (int i = 0; i < 2 && hexd(*q) >= 0; i++) v = v * 16 + (unsigned)hexd(*q++);
            if (!utf || v < 128) c[k++] = (char)v; else if (v < 0x800) { c[k++] = (char)(0xC0 | v >> 6); c[k++] = (char)(0x80 | (v & 63)); } else if (v < 0x10000) { c[k++] = (char)(0xE0 | v >> 12); c[k++] = (char)(0x80 | (v >> 6 & 63)); c[k++] = (char)(0x80 | (v & 63)); }
            else { c[k++] = (char)(0xF0 | v >> 18); c[k++] = (char)(0x80 | (v >> 12 & 63)); c[k++] = (char)(0x80 | (v >> 6 & 63)); c[k++] = (char)(0x80 | (v & 63)); } }
        else if (*q == '\\' && q[1]) { if (q[1] == 'n') c[k++] = '\n'; q += 2; }
        else if (*q == '(' && q[1] == '?') { q += 2; while (*q && strchr("<=!*>:ims-(DEFIN)&123", *q) && *q != '(') { if (*q == ':' || *q == '=' || *q == '!' || *q == '>' || *q == '*') { q++; break; } q++; } }
        else if (*q == '{') { while (*q && *q != '}') q++; if (*q) q++; continue; }
        else if (*q && !strchr("()[]|^$.*+?", *q)) c[k++] = *q++;
        else if (*q) q++; else { if (n && nword < 32) { memcpy(word[nword].s, b, (size_t)n); word[nword++].n = n; } return; }
        if (k && n + k < 48) { memcpy(b + n, c, (size_t)k); n += k; }
        else if (n) { if (nword < 32) { memcpy(word[nword].s, b, (size_t)n); word[nword++].n = n; } n = 0; }
    }
}
static void add_word(Smp *s) { int i = (int)rnd((unsigned)nword), n = word[i].n; if (chance(12) && n > 1 && !s->p->utf) n--; if (s->n + n < TMAX) { memcpy(s->s + s->n, word[i].s, (size_t)n); s->n += n; } }
static int flen(void) { static const int lo[] = { 0,1,5,13,29,60,120,250 }, hi[] = { 1,4,10,20,37,70,135,262 }; unsigned i = rnd(8); return lo[i] + (int)rnd((unsigned)(hi[i] - lo[i] + 1)); }
/* ---- switch sets: one skip's switch each. A word is an engine, a flag of flagtab[], an internal lever, or m:KITOPTION ---- */
static const char *const cfg_name[] = { "auto", "vm",
    "no-offset-skip", "no-req-byte", "no-req-run", "no-run-prefilter", "no-req-run-fold", "no-req-handoff", "no-start-set", "no-rev-end", "no-landmark-walk", "no-scan-edge",
    "no-end-window", "no-start-pinned", "no-start-width", "no-start-landing", "no-rev-floor", "no-rev-end-onewalk", "no-anchored-dfa", "no-view-edge", "no-ctx-node", "no-landmark-ctx",
    "no-min-width", "one-pass-caret", "vm-free-search", "no-long-look", "no-cls-fold", "no-cls-kit", "run-tie-left",
    "m:no-window-search", "m:no-window-search,no-offset-skip", "m:no-window-skip", "m:no-text-first", "m:no-pres-set-lead", "m:no-lone-byte", "m:no-pair-price", "m:no-pres-ctx", "m:no-fd-d1", "m:no-fd-pres-pick", "m:no-span-loop", "m:no-run-verify-wide", "m:no-precheck-assign-byte",
    "no-prefilter", "prefilter", "prefilter,no-hyb-reseed", "prefilter,no-req-handoff", "prefilter,no-offset-skip", "prefilter,no-start-set", "prefilter,no-req-byte", "prefilter,collapse",
    "vm,no-start-set", "vm,no-req-handoff", "vm,no-vm-anchor-bound", "vm,no-end-window", "vm,no-length-prune", "vm,no-req-byte",
    "nocap", "nocap,dfa", "nocap,dfa,no-rev-end,no-landmark-walk", "nocap,m:no-window-search", "nocap,no-landmark-walk,no-req-byte", "nocap,one-pass-caret,no-landmark-walk", "nocap,no-req-handoff,no-offset-skip,no-start-set", "nocap,prefilter", "tune=-2", "tune=2",
    "vm,no-start-set,no-req-byte,no-vm-anchor-bound,no-end-window,no-length-prune,no-prefilter",
    "simd", "simd,m:no-window-search", "nocap,simd", "nocap,simd,m:no-vrun-w16+no-vrun-w32", "vm,simd" };
enum { NCFG = sizeof cfg_name / sizeof *cfg_name, NSIMD = 5, NB = 10, NTX = 130 };
static const struct { const char *n; uint64_t f; } flagtab[] = {
    { "no-offset-skip", PCREC_NO_OFFSET_SKIP }, { "no-req-byte", PCREC_NO_REQ_BYTE }, { "no-req-run", PCREC_NO_REQ_RUN }, { "no-run-prefilter", PCREC_NO_RUN_PREFILTER }, { "no-req-run-fold", PCREC_NO_REQ_RUN_FOLD },
    { "no-req-handoff", PCREC_NO_REQ_HANDOFF }, { "no-start-set", PCREC_NO_START_SET }, { "no-rev-end", PCREC_NO_REV_END }, { "no-landmark-walk", PCREC_NO_LANDMARK_WALK }, { "no-scan-edge", PCREC_NO_SCAN_EDGE },
    { "no-long-look", PCREC_NO_LONG_LOOKAROUND_DFA }, { "no-cls-kit", PCREC_NO_CLS_KIT }, { "no-hyb-reseed", PCREC_NO_HYB_RESEED }, { "no-prefilter", PCREC_NO_PREFILTER }, { "prefilter", PCREC_FORCE_PREFILTER },
    { "collapse", PCREC_FORCE_PREFILTER_COLLAPSE }, { "nocap", PCREC_NO_CAPTURES }, { "simd", PCREC_FORCE_MEMFN_SIMD } };
typedef struct { char pat[400]; char *text[NTX]; int tlen[NTX], tst[NTX], nt; int ic, utf, ucp, co; int cfg[NCFG], slot[NCFG], nc; unsigned salt; } Row;
static long c_try, c_ref[NCFG], c_run[NCFG], c_same[NCFG], c_big, c_pat, c_code[NCFG], c_loose;
static struct { char k[72]; long n; } stamp[600]; static int nstamp;
static void count_stamps(const char *c)      /* which skips the emitted C says it has */
{
    static const char *w[] = { "_DFA_SCAN \"","_DFA_PREFILTER \"","_DFA_START \"","_REQ_HANDOFF \"","_REQ_WHY \"","_VM_START_SCAN \"","_VM_RESEED \"","_VM_START \"","_VM_PREFILTER \"","_VM_SEARCH \"","_ENGINE \"" };
    for (const char *s = c; (s = strstr(s, "\n#define ")); s++) for (unsigned i = 0; i < sizeof w / sizeof *w; i++) {
        const char *e = strchr(s + 1, '\n'), *h = strstr(s, w[i]); if (!h || h > e || h - s > 20) continue;
        char k[72]; int l = (int)(e - h) - 1; if (l > 70) l = 70; memcpy(k, h + 1, (size_t)l); k[l] = 0; int j = 0; while (j < nstamp && strcmp(stamp[j].k, k)) j++;
        if (j == nstamp) { if (nstamp == 600) return; strcpy(stamp[nstamp++].k, k); } stamp[j].n++; }
}

static uint64_t hash_c(const char *s, const char *px)
{
    uint64_t h = 1469598103934665603ull; size_t lp = strlen(px);
    while (*s) {
        const char *e = strchr(s, '\n'); if (!e) e = s + strlen(s);
        int skip = 0;
        if (!strncmp(s, "#define", 7)) { char l[256]; size_t n = (size_t)(e - s) < 255 ? (size_t)(e - s) : 255; memcpy(l, s, n); l[n] = 0;
            static const char *st[] = { "FLAGS","UNROLL","WHY","TUNE","ENGINE","_REQ_","_DFA_","_VM_","END_WINDOW","STRATS","RUNGS","PRUNES","PREFILTER","ALTCLS","SPLICE","_MAX_EMIT","MEMFN","LANG" }; for (unsigned i = 0; i < sizeof st / sizeof *st; i++) if (strstr(l, st[i])) skip = 1; }
        if (strstr(s, ".flags") && strstr(s, ".flags") < e) skip = 1;
        if (!skip) for (const char *q = s; q < e; q++) { if ((*q | 32) == *px && !strncasecmp(q, px, lp)) { q += lp - 1; continue; } h = (h ^ (unsigned char)*q) * 1099511628211ull; }
        s = *e ? e + 1 : e;
    }
    return h;
}
static void showtext(FILE *f, const char *s, int n) { fputc('"', f); for (int i = 0; i < n; i++) if (s[i] >= 32 && s[i] < 127) fputc(s[i], f); else fprintf(f, "\\x%02x", (unsigned char)s[i]); fputc('"', f); }
static void on_crash(int sg) { if (now_txt) { printf("IN\t%s\t%s\t@%d\t", now_who, now_pat, now_st); showtext(stdout, now_txt, now_n); puts(""); } else printf("COMPILER-SIGNAL%d\t%s\t%s\n", sg, cfg_name[now_cfg], now_pat); fflush(stdout); signal(sg, SIG_DFL); raise(sg); }
/* 1 written, 0 refused, 2 same C as an earlier set of this row */
static int emit(Row *r, int cfg, int slot, FILE *f, uint64_t *seen, int nseen, uint64_t *hv)
{
    pcrec_options o; pcrec_default_options(&o);
    char px[16], up[16], mem[80] = ""; snprintf(px, sizeof px, "q%03dz", slot); snprintf(up, sizeof up, "Q%03dZ", slot);
    o.prefix = px; o.features = "all"; o.encoding = r->utf ? PCREC_ENC_UTF8 : 0; o.step_budget = 3000000; o.work_budget = 30000000;
    o.flags |= PCREC_NO_COMMENTS;
    if (r->ic) o.flags |= PCREC_CASELESS;
    if (r->ucp || r->utf) o.flags |= PCREC_UCP;
    PcrecHarnessOptions h; memset(&h, 0, sizeof h);
    char c[160]; strcpy(c, cfg_name[cfg]);
    for (char *t = strtok(c, ","); t; t = strtok(NULL, ",")) {
        unsigned i = 0; while (i < sizeof flagtab / sizeof *flagtab && strcmp(flagtab[i].n, t)) i++;
        if (i < sizeof flagtab / sizeof *flagtab) { o.flags |= flagtab[i].f; continue; }
        if (!strcmp(t, "auto")) ; else if (!strcmp(t, "vm")) o.engine = PCREC_ENGINE_VM; else if (!strcmp(t, "dfa")) o.engine = PCREC_ENGINE_DFA;
        else if (!strncmp(t, "tune=", 5)) o.tune = atoi(t + 5); else if (!strncmp(t, "m:", 2)) { strcpy(mem, t + 2); for (char *q = mem; *q; q++) if (*q == '+') *q = ','; o.memfn = mem; }
        else if (!strcmp(t, "no-min-width")) h.no_min_width = 1; else if (!strcmp(t, "one-pass-caret")) h.one_pass_caret = 1; else if (!strcmp(t, "vm-free-search")) h.vm_free_search = 1; else if (!strcmp(t, "run-tie-left")) h.run_tie_left = 1;
        else { PcrecXKey k = pcrec_xaxis_by_lever(t); if (!k) { fprintf(stderr, "no lever %s\n", t); exit(2); } pcrec_xset_add(&h.xdeny, k); }
    }
    pcrec_output out; pcrec_error err; memset(&out, 0, sizeof out); strcpy(now_pat, r->pat); now_cfg = cfg;
    if (pcrec_harness_compile(r->pat, &o, &h, &out, &err)) {
        if (strstr(err.msg, "internal error")) { printf("INTERNAL\t%s\t%s\t%s\n", cfg_name[cfg], r->pat, err.msg); fflush(stdout); }
        if (getenv("SAYREF") && cfg == 0) printf("REFUSED\t%s\t%s\n", r->pat, err.msg);
        return 0; }
    *hv = hash_c(out.c_src, px); int ret = 1;
    for (int i = 0; i < nseen; i++) if (seen[i] == *hv) ret = 2;
    if (strlen(out.c_src) > 200000) { c_big++; ret = 0; }
    if (ret == 1) {
        fputs(out.c_src, f); count_stamps(out.c_src);
        fprintf(f, "\nint %s_all(const unsigned char *s, size_t n, size_t st, ptrdiff_t *o, int max) { rx_iter it = rx_iter_init(s, n); rx_iter_at(&it, st); ptrdiff_t c[%s_NCAPS][2]; int k = 0;\n"
                   " for (;;) { for (int i = 0; i < %s_NCAPS; i++) c[i][0] = c[i][1] = -1; if (!%s_next(&it, c)) return it.rc < 0 ? it.rc : k; for (int i = 0; i < %s_NCAPS; i++) { *o++ = c[i][0]; *o++ = c[i][1]; } if (++k == max) return k; } }\n", px, up, up, px, up);
    }
    pcrec_output_free(&out);
    return ret;
}

/* ---- the judge ---- */
static int broken; static pcre2_match_context *mc; static unsigned g_salt;
__attribute__((visibility("default"))) int hunt_co(int no, size_t pos) { return ((unsigned)no * 2654435761u ^ (unsigned)pos * 40503u ^ g_salt) % 7 < 3; }
static int co_cb(pcre2_callout_block *b, void *u) { (void)u; return b->callout_number == 255 ? 0 : hunt_co((int)b->callout_number, b->current_position); }
static pcre2_code *comp(const char *p, uint32_t o, uint32_t x)
{
    int e; PCRE2_SIZE eo; pcre2_code *c = pcre2_compile((PCRE2_SPTR)p, PCRE2_ZERO_TERMINATED, o | x, &e, &eo, NULL);
    if (c) pcre2_jit_compile(c, PCRE2_JIT_COMPLETE); return c;
}
typedef struct { int rc; long v[40]; } Ans;
static void ask(const pcre2_code *c, pcre2_match_data *md, const char *s, int n, int st, int nc, uint32_t mo, Ans *a)
{
    int rc = pcre2_match(c, (PCRE2_SPTR)s, (PCRE2_SIZE)n, (PCRE2_SIZE)st, mo | (broken ? 0 : PCRE2_NO_UTF_CHECK), md, mc);
    a->rc = rc >= 0 ? 1 : rc == PCRE2_ERROR_NOMATCH ? 0 : -1; PCRE2_SIZE *o = pcre2_get_ovector_pointer(md);
    for (int i = 0; i < 2 * (nc + 1); i++) a->v[i] = rc >= 0 && i < 2 * rc ? (long)o[i] : -1;
}
static int same(const Ans *a, const Ans *b, int nc) { return a->rc == b->rc && !memcmp(a->v, b->v, sizeof(long) * 2 * (size_t)(nc + 1)); }
static void show(FILE *f, const char *n, const Ans *a, int nc)
{
    fprintf(f, " %s=", n); if (a->rc <= 0) { fprintf(f, a->rc ? "giveup" : "none"); return; }
    for (int i = 0; i <= nc; i++) fprintf(f, "%s%ld..%ld", i ? "," : "", a->v[2*i], a->v[2*i+1]);
}
typedef int SearchFn(const unsigned char *, size_t, size_t, ptrdiff_t (*)[2]);
typedef int AllFn(const unsigned char *, size_t, size_t, ptrdiff_t *, int);
enum { MAXM = 40 };
static int u8len(const unsigned char *s, int n);
/* PCRE2's global iteration as match_api.md 3.8 states it; the number of matches, or -1 where libpcre2 gave up */
static int loop2(const pcre2_code *A, pcre2_match_data *md, const char *s, int n, int st, int nc, uint32_t mo, int utf, long *o)
{
    int k = 0, pos = st; Ans a;
    for (;;) {
        ask(A, md, s, n, pos, nc, mo, &a); if (a.rc < 0) return -1; if (!a.rc) return k;
        for (;;) {
            memcpy(o + (size_t)k * 2 * (size_t)(nc + 1), a.v, sizeof(long) * 2 * (size_t)(nc + 1)); if (++k == MAXM) return k;
            int e = (int)a.v[1]; if (a.v[0] != a.v[1]) { pos = e; break; }
            if (e >= n) return k;
            ask(A, md, s, n, e, nc, mo | PCRE2_NOTEMPTY_ATSTART | PCRE2_ANCHORED, &a); if (a.rc < 0) return -1;
            if (broken && a.rc > 0 && a.v[0] != e && !u8len((const unsigned char *)s + e, n - e)) a.rc = 0;      /* U20: the asked place is ill-formed and was stepped over; \K moves a start too */
            if (!a.rc) { pos = e + 1; if (utf) pos = cb_up(s, n, pos); break; }
        }
    }
}
static void check(const Row *r, void *d, FILE *res)
{
    static char *pg; if (!pg) { pg = mmap(NULL, 16384, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0); mprotect(pg + 12288, 4096, PROT_NONE); mprotect(pg, 4096, PROT_NONE); }
    uint32_t po = (r->ic ? PCRE2_CASELESS : 0) | (r->utf ? PCRE2_UTF | PCRE2_UCP | (broken ? PCRE2_MATCH_INVALID_UTF : 0) : 0) | (r->ucp ? PCRE2_UCP : 0);
    pcre2_code *A = comp(r->pat, po, PCRE2_NO_AUTO_POSSESS | PCRE2_NO_START_OPTIMIZE | PCRE2_NO_DOTSTAR_ANCHOR);
    if (!A) { fprintf(res, "PCRE2REFUSES\t%s\n", r->pat); return; }
    uint32_t nc; pcre2_pattern_info(A, PCRE2_INFO_CAPTURECOUNT, &nc); if (nc > 18) return;
    pcre2_match_data *md = pcre2_match_data_create(20, NULL); SearchFn *fn[NCFG]; AllFn *al[NCFG]; int dead[NCFG] = { 0 };
    g_salt = r->salt;
    for (int c = 0; c < r->nc; c++) { char nm[32]; snprintf(nm, sizeof nm, "q%03dz_search", r->slot[c]); fn[c] = (SearchFn *)dlsym(d, nm); snprintf(nm, sizeof nm, "q%03dz_all", r->slot[c]); al[c] = (AllFn *)dlsym(d, nm); }
    long cells = 0, hit = 0, iter = 0; static long L[MAXM * 40], LI[MAXM * 40]; static ptrdiff_t P[MAXM * 40];
    char fl[8]; snprintf(fl, sizeof fl, "%s%s%s%s", r->ic ? "i" : "", r->utf ? "u" : "", r->ucp ? "U" : "", r->co ? "C" : "");
    for (int t = 0; t < r->nt; t++) {
        int n = r->tlen[t], st = r->tst[t]; char *s = t % 4 == 3 ? pg + 4096 : pg + 12288 - n; memset(pg + 4096, 'a', 8192); memcpy(s, r->text[t], (size_t)n);
        Ans a, i; int have = 0; now_txt = s; now_n = n; now_st = st; now_who = "libpcre2"; strcpy(now_pat, r->pat); alarm(60); ask(A, md, s, n, st, (int)nc, 0, &a); if (a.rc < 0) continue;
        int nm = loop2(A, md, s, n, st, (int)nc, 0, r->utf, L), nmi = -2;
        hit += a.rc > 0;
        for (int c = 0; c < r->nc; c++) {
            if (dead[c]) continue;
            const char *cn_ = cfg_name[r->cfg[c]]; int cn = strstr(cn_, "nocap") ? 0 : (int)nc;
            ptrdiff_t k[24][2]; memset(k, 0xff, sizeof k); alarm(10); now_who = cn_;
            int rc = fn[c]((const unsigned char *)s, (size_t)n, (size_t)st, k);
            if (rc < 0) { fprintf(res, "%s%d\t%s\t%s\t", rc >= -4 && rc <= -2 ? "GIVEUP" : "ERROR", rc, cn_, r->pat); showtext(res, s, n); fprintf(res, "@%d\n", st); dead[c] = 1; continue; }
            Ans p; p.rc = rc; for (int g = 0; g <= cn; g++) { p.v[2*g] = rc ? k[g][0] : -1; p.v[2*g+1] = rc ? k[g][1] : -1; }
            cells++;
            if (!same(&a, &p, cn)) {
                if (!have) { now_who = "libpcre2"; alarm(60); ask(A, md, s, n, st, (int)nc, PCRE2_NO_JIT, &i); have = 1; }
                if (i.rc < 0 || same(&i, &p, cn)) continue;
                dead[c] = 1;
                fprintf(res, "WRONG\t%s\t%s\t%s\t", fl, cn_, r->pat);
                showtext(res, s, n); fprintf(res, " @%d", st); show(res, "pcre2", &i, cn); show(res, "jit", &a, cn); show(res, "pcrec", &p, cn); fprintf(res, " salt=%u\n", r->salt);
                continue;
            }
            if (nm < 0 || !al[c]) continue;
            alarm(10); int m = al[c]((const unsigned char *)s, (size_t)n, (size_t)st, P, MAXM); iter++;
            if (m < 0) { fprintf(res, "%s%d\t%s\t%s\tnext ", m >= -4 && m <= -2 ? "GIVEUP" : "ERROR", m, cn_, r->pat); showtext(res, s, n); fprintf(res, "@%d\n", st); dead[c] = 1; continue; }
            for (int tries = 0; tries < 2; tries++) {
                long *R = tries ? LI : L; int M = tries ? nmi : nm, bad = M != m, at = 0;
                for (int x = 0; x < (m < M ? m : M); x++) { int b = 0; for (int g = 0; g < 2 * (cn + 1); g++) b |= R[(size_t)x * 2 * (nc + 1) + (size_t)g] != P[(size_t)x * 2 * (size_t)(cn + 1) + (size_t)g]; if (b) { bad = 1; break; } at = x + 1; }
                if (!bad) break;
                if (!tries) { if (nmi == -2) { now_who = "libpcre2"; alarm(60); nmi = loop2(A, md, s, n, st, (int)nc, PCRE2_NO_JIT, r->utf, LI); } if (nmi < 0) break; continue; }
                dead[c] = 1; fprintf(res, "WRONG\t%s\t%s\t%s\t", fl, cn_, r->pat); showtext(res, s, n); fprintf(res, " @%d NEXT: %d matches, pcre2 %d; first differs #%d", st, m, nmi, at);
                for (int g = 0; g < 2 * (cn + 1); g++) fprintf(res, "%s%ld/%ld", g ? "," : " pcrec/pcre2 ", at < m ? (long)P[(size_t)at * 2 * (size_t)(cn + 1) + (size_t)g] : -9, at < nmi ? LI[(size_t)at * 2 * (nc + 1) + (size_t)g] : -9);
                fprintf(res, " salt=%u\n", r->salt);
            }
        }
    }
    fprintf(res, "CELLS\t%ld\t%ld\t%ld\n", cells, hit, iter); fflush(res); pcre2_match_data_free(md); pcre2_code_free(A);
}

static int batch_no; static long t_cells, t_hit, t_iter, t_wrong, t_crash, t_give, t_err; static const char *olev = "0";
static void run_batch(Row *rows, int n, FILE *src, const char *cpath, const char *dir)
{
    int co = 0; for (int i = 0; i < n; i++) co |= rows[i].co && rows[i].nc;
    if (co) fputs("\nextern int hunt_co(int, size_t);\n#define HCO(N) static ptrdiff_t hco##N(const rx_ctx *c) { return hunt_co(N, c->pos) ? RX_FAIL : RX_PASS; } const rx_callout_ref rx_callout_##N = { hco##N, 0 };\nHCO(1)\nHCO(2)\nHCO(3)\n", src);
    fclose(src); if (getenv("DRY")) return;      /* DRY=1: the compiler only, same patterns */
    char so[300], cmd[900], rp[300]; snprintf(so, sizeof so, "%s/b%d.so", dir, batch_no % 4); snprintf(rp, sizeof rp, "%s/res", dir);
    snprintf(cmd, sizeof cmd, "gcc -O%s -w -fPIC -shared -o %s %s 2>%s/gcc.err", olev, so, cpath, dir);
    if (system(cmd)) { printf("GCCFAILS %s (see %s/gcc.err)\n", cpath, dir); fflush(stdout); exit(3); }
    batch_no++;
    FILE *res = fopen(rp, "w"); fclose(res);
    for (int from = 0; from < n; ) {
        fflush(stdout); pid_t p = fork();
        if (!p) {
            res = fopen(rp, "a"); void *d = dlopen(so, RTLD_NOW); if (!d) { fprintf(res, "DLOPEN %s\n", dlerror()); fflush(res); _exit(0); }
            for (int i = from; i < n; i++) { fprintf(res, "ROW\t%d\n", i); fflush(res); if (rows[i].nc) check(&rows[i], d, res); }
            fflush(res); _exit(0);
        }
        int st; waitpid(p, &st, 0); if (WIFEXITED(st)) break;
        int last = from; static char l[16384]; res = fopen(rp, "r"); while (fgets(l, sizeof l, res)) if (!strncmp(l, "ROW\t", 4)) last = atoi(l + 4); fclose(res);
        t_crash++; printf("SIGNAL%d\t%s%s\t%s\n", WTERMSIG(st), rows[last].ic ? "i" : "", rows[last].utf ? "u" : "", rows[last].pat); from = last + 1;
    }
    static char l[16384]; res = fopen(rp, "r");
    while (fgets(l, sizeof l, res)) {
        long a, b, e; if (sscanf(l, "CELLS\t%ld\t%ld\t%ld", &a, &b, &e) == 3) { t_cells += a; t_hit += b; t_iter += e; continue; }
        if (!strncmp(l, "ROW", 3)) continue; if (!strncmp(l, "GIVEUP", 6)) { t_give++; fputs(l, stdout); continue; }
        if (!strncmp(l, "WRONG", 5)) t_wrong++; if (!strncmp(l, "ERROR", 5)) t_err++; fputs(l, stdout);
    }
    fclose(res); fflush(stdout);
}
/* the length of the well-formed UTF-8 character at s, 0 where there is none */
static int u8len(const unsigned char *s, int n)
{
    int c = s[0], k = c < 0x80 ? 1 : c >= 0xc2 && c <= 0xdf ? 2 : (c & 0xf0) == 0xe0 ? 3 : c >= 0xf0 && c <= 0xf4 ? 4 : 0; if (!k || k > n) return 0;
    for (int i = 1; i < k; i++) if ((s[i] & 0xc0) != 0x80) return 0;
    if ((c == 0xe0 && s[1] < 0xa0) || (c == 0xed && s[1] > 0x9f) || (c == 0xf0 && s[1] < 0x90) || (c == 0xf4 && s[1] > 0x8f)) return 0;
    return k;
}
/* a utf8 text is well-formed (libpcre2 is asked without its check, where anything else is undefined); BROKEN=1 keeps ill-formed ones, and asks in the MATCH_INVALID_UTF mode */
static void addtext(Row *r, const Prof *p, const char *s, int n, int near_)
{
    static char ok[4096]; if (p->utf && !broken) { int o = 0; for (int i = 0; i < n; ) { int k = u8len((const unsigned char *)s + i, n - i); if (!k) { if (i < near_) near_--; i++; continue; } memcpy(ok + o, s + i, (size_t)k); o += k; i += k; } s = ok; n = o; }
    if (r->nt == NTX) return; r->text[r->nt] = realloc(r->text[r->nt], (size_t)n + 1); memcpy(r->text[r->nt], s, (size_t)n); r->tlen[r->nt] = n;
    int st = 0; if (n && chance(40)) { st = chance(65) ? near_ - 3 + (int)rnd(8) : (int)rnd((unsigned)n + 1); if (st < 0) st = 0; if (st > n) st = n; if (p->utf) st = cb_up(s, n, st); }
    r->tst[r->nt++] = st;
}
static void damage(Smp *m, int from, int k)      /* drop, double or change one character at or after `from` */
{
    if (m->n <= from) return; int a = cb_down(m->s, from + (int)rnd((unsigned)(m->n - from))), b = cb_up(m->s, m->n, a + 1); if (a < from) return;
    static char t[4096]; memcpy(t, m->s, (size_t)m->n); int n = m->n, w = (int)rnd(3); m->n = a;
    if (w == 1) { memcpy(m->s + m->n, t + a, (size_t)(b - a)); m->n += b - a; memcpy(m->s + m->n, t + a, (size_t)(b - a)); m->n += b - a; }
    if (w == 2) { const char *c = m->p->ch[rnd((unsigned)k)]; memcpy(m->s + m->n, c, strlen(c)); m->n += (int)strlen(c); }
    memcpy(m->s + m->n, t + b, (size_t)(n - b)); m->n += n - b;
}
static void texts(Row *r, const Prof *p, Node *root)
{
    r->nt = 0; if (root) nword = 0; else words(r->pat, r->utf); int k = 0; while (k < 8 && p->ch[k]) k++;
    char s[64]; int u = k > 3 ? 3 : k; const char *ch[3]; for (int i = 0; i < u; i++) ch[i] = p->ch[rnd(2) ? i : (int)rnd((unsigned)k)];
    for (int len = 0; len <= 3; len++) { int tot = 1; for (int i = 0; i < len; i++) tot *= u; for (int v = 0; v < tot; v++) { int n = 0, x = v; for (int i = 0; i < len; i++, x /= u) { int l = (int)strlen(ch[x % u]); memcpy(s + n, ch[x % u], (size_t)l); n += l; } addtext(r, p, s, n, 0); } }
    while (r->nt < NTX) {
        static Smp m; m.p = p; m.n = 0; m.depth = 0; m.fuel = 400; memset(m.c0, 0, sizeof m.c0); memset(m.c1, 0, sizeof m.c1); memset(m.grp, 0, sizeof m.grp);
        if (root) find_grp(&m, root);
        fill(&m, flen(), k); int near_ = 0, hits = 1 + (int)rnd(3);
        for (int h = 0; h < hits; h++) {
            int a = m.n; m.fuel = 400; memset(m.c0, 0, sizeof m.c0); memset(m.c1, 0, sizeof m.c1); if (root) smp(&m, root); else if (nword && chance(75)) for (int i = (int)rnd(5); i >= 0; i--) { if (chance(65)) add_word(&m); else add(&m, p->ch[rnd((unsigned)k)]); } else for (int i = (int)rnd(12); i >= 0; i--) add(&m, p->ch[rnd((unsigned)k)]);
            if (chance(h + 1 < hits ? 65 : 25)) damage(&m, a, k); if (!h || chance(50)) near_ = a;
            if (h + 1 < hits) fill(&m, chance(60) ? (int)rnd(4) : flen() / 2, k);
        }
        if (chance(60)) { if (chance(30)) add(&m, "\n"); } else fill(&m, flen(), k);
        addtext(r, p, m.s, m.n, near_);
    }
}
static int copies(const Node *x) { int s = 1; for (int i = 0; i < x->nk; i++) s += copies(x->kid[i]); if (x->k == N_REP) { int k = x->n < 0 ? x->m + 1 : x->n; s *= k > 1 ? k : 1; } return s > 100000 ? 100000 : s; }

/* a timing job on the box: this run gets out of its way */
static int box_timed(void)
{
    static time_t last; static int r; time_t now = time(NULL); glob_t g;
    if (now - last < 2) return r; last = now;
    r = glob("/home/pcrec/projects/pcrec/worktrees/.boxqueue/[rp]*ing/*timing*", 0, NULL, &g) == 0; if (r) globfree(&g); return r;
}
/* sets that change nearly every pattern's C: a third of the patterns take each */
static int often(int c) { static const char *const o[] = { "no-req-byte", "no-min-width", "no-scan-edge", "no-anchored-dfa", "prefilter,no-req-byte", "vm,no-req-byte", "vm,no-length-prune", "tune=-2", "run-tie-left" };
    for (unsigned i = 0; i < sizeof o / sizeof *o; i++) if (!strcmp(cfg_name[c], o[i])) return 1; return c > 60 && strstr(cfg_name[c], "vm,no-start-set,no-req-byte") != NULL; }
int main(int argc, char **argv)
{ broken = getenv("BROKEN") != NULL;
    static char alt[65536]; stack_t ss = { .ss_sp = alt, .ss_size = sizeof alt }; sigaltstack(&ss, NULL); struct sigaction sa = { .sa_handler = on_crash, .sa_flags = SA_ONSTACK }; sigaction(SIGSEGV, &sa, NULL); sigaction(SIGABRT, &sa, NULL); sigaction(SIGBUS, &sa, NULL); sigaction(SIGALRM, &sa, NULL);
    mc = pcre2_match_context_create(NULL); pcre2_set_match_limit(mc, 200000); pcre2_set_depth_limit(mc, 20000); pcre2_set_callout(mc, co_cb, NULL);
#ifdef PLANTS
    if (getenv("PLANT")) hunt_plant = atoi(getenv("PLANT"));
#endif
    int wantco = getenv("CALLOUTS") != NULL, simd = getenv("SIMD") != NULL, loose = getenv("LOOSE") ? atoi(getenv("LOOSE")) : 15; const int ncfg = NCFG - (simd ? 0 : NSIMD);
    static Row rows[NB]; int file = !strcmp(argv[1], "-f"), n = 0, slot = 0; const char *dir = argv[3]; if (argc > 4) olev = argv[4];
    char cp[300]; snprintf(cp, sizeof cp, "%s/b.c", dir); FILE *in = file ? fopen(argv[2], "r") : NULL, *src = fopen(cp, "w");
    double secs = file ? 1e9 : atof(argv[2]); rs = (file ? 7 : strtoull(argv[1], 0, 10)) * 0x9E3779B97F4A7C15ull + 88172645463325252ull; for (int i = 0; i < 20; i++) rnd(2);
    struct timespec t0, t; clock_gettime(CLOCK_MONOTONIC, &t0); long sn[NSTYLE + 1] = { 0 };
    int need = 0; if (getenv("NEED")) { while (need < NCFG && strcmp(cfg_name[need], getenv("NEED"))) need++; if (need == NCFG) { puts("no such NEED"); return 2; } }
    for (;;) {
        Row *r = &rows[n]; const Prof *p; Node *root = NULL; static Prof fp; int sno = NSTYLE;
        if (file) {
            static char l[1024]; if (!fgets(l, sizeof l, in)) break; l[strcspn(l, "\n")] = 0; if (!*l) continue;
            char *a = strchr(l, '\t'); if (!a) continue; *a++ = 0; char *al = strchr(a, '\t'); if (al) *al++ = 0; else al = (char *)"abc"; for (char *q; (q = strstr(al, "\\n")); ) { *q = '\n'; memmove(q + 1, q + 2, strlen(q + 2) + 1); }
            snprintf(r->pat, sizeof r->pat, "%s", a); r->ic = !!strchr(l, 'i'); r->utf = !!strchr(l, 'u'); r->ucp = !!strchr(l, 'U'); r->co = strstr(a, "(?C") != NULL;
            static char cs[8][8]; memset(&fp, 0, sizeof fp); fp.utf = r->utf; fp.fill = "."; int k = 0; for (char *q = al; *q && k < 8; k++) { int j = 0; do cs[k][j++] = *q++; while (r->utf && ((unsigned char)*q & 0xC0) == 0x80); cs[k][j] = 0; fp.ch[k] = cs[k]; } p = &fp;
        } else {
            clock_gettime(CLOCK_MONOTONIC, &t); if ((double)(t.tv_sec - t0.tv_sec) > secs) break; if (box_timed()) { printf("STOPPED: a timing job runs or waits\n"); break; }
            int tot = 0; for (int i = 0; i < NPROF; i++) tot += prof[i].w; int w = (int)rnd((unsigned)tot), pi = 0; while (w >= prof[pi].w) w -= prof[pi++].w; if (getenv("PROF")) pi = atoi(getenv("PROF")); p = &prof[pi];
            Gen g; memset(&g, 0, sizeof g); npool = 0; g.p = p; int na = 0; while (na < 16 && p->at[na].t) na++;
            g.nat = 2 + (int)rnd(3); for (int i = 0; i < g.nat; i++) g.at[i] = p->at[rnd((unsigned)na)];
            sno = getenv("STYLE") ? atoi(getenv("STYLE")) : wantco ? 10 : (int)rnd(NSTYLE - 1 + 1); if (!wantco && sno == 10) sno = NSTYLE;
            if (sno < NSTYLE) { sty = styles[sno]; g.caps = sno == 6 || sno == 7 || chance(45); g.atomic = chance(30); root = s_root(&g); }
            else { g.caps = chance(60); g.refs = g.caps && chance(40); g.calls = g.caps && chance(20); g.looks = chance(40); g.gates = chance(40); g.atomic = chance(30); g.lazy = chance(45); g.poss = chance(35); g.empty = chance(35); g.kr = chance(12); g.big = 0; g.budget = 3 + (int)rnd(8); root = chance(40) ? g_shape(&g) : g_alt(&g, 0); }
            if (npool > 390) continue;
            Buf b; b.n = 0; b.s[0] = 0; pr_cap = 0; pr(&b, root, 0); if (npool > 390 || b.n > 180 || b.n == 0 || pr_cap > 9 || g.maxref > pr_cap || copies(root) > 200) continue;
            strcpy(r->pat, b.s); r->ic = p->ic; r->utf = p->utf; r->ucp = p->ucp; r->co = strstr(b.s, "(?C") != NULL;
            if (wantco && !r->co && chance(80)) continue;
        }
        if (need && !file) {      /* only patterns whose C that switch changes, so the rule is at work */
            static FILE *nul; if (!nul) nul = fopen("/dev/null", "w"); uint64_t h1[1], h2; if (emit(r, 0, 0, nul, h1, 0, &h1[0]) != 1 || emit(r, need, 0, nul, h1, 1, &h2) != 1) continue;
        }
        if (getenv("DUMP")) printf("DUMP\t%s\n", r->pat);
        c_try++; r->nc = 0; r->salt = rnd(1000000); uint64_t seen[NCFG], hv; int ns = 0, sk = 0; long at0 = ftell(src); int slot0 = slot;
        for (int c = 0; c < ncfg; c++) {
            if (!file && c > 1 && often(c) && !chance(35)) continue;
            int e = emit(r, c, slot, src, seen, ns, &hv);
            c_run[c]++; if (!e) { c_ref[c]++; if (!c && !file) break; continue; } if (e == 2) { c_same[c]++; continue; }
            c_code[c]++; seen[ns++] = hv; r->cfg[r->nc] = c; r->slot[r->nc++] = slot++; sk += c > 1 && !often(c) && strncmp(cfg_name[c], "nocap", 6) && strncmp(cfg_name[c], "tune", 4);
        }
        if (!r->nc) continue;
        if (!file && !sk && !chance(loose)) { c_loose++; slot = slot0; fseek(src, at0, SEEK_SET); if (ftruncate(fileno(src), at0)) return 4; continue; }
        c_pat++; sn[sno]++; texts(r, p, root);
        if (++n == NB) { run_batch(rows, n, src, cp, dir); n = 0; slot = 0; src = fopen(cp, "w"); }
    }
    if (n) run_batch(rows, n, src, cp, dir);
    printf("DONE seed=%s O%s tried=%ld patterns=%ld dropped=%ld toobig=%ld answers=%ld iterations=%ld matched-texts=%ld giveup=%ld error=%ld signal=%ld WRONG=%ld\n", argv[1], olev, c_try, c_pat, c_loose, c_big, t_cells, t_iter, t_hit, t_give, t_err, t_crash, t_wrong);
    for (int i = 0; i < ncfg; i++) printf("SET\t%s\ttried=%ld refused=%ld same-C=%ld own-C=%ld\n", cfg_name[i], c_run[i], c_ref[i], c_same[i], c_code[i]);
    for (int i = 0; i < nstamp; i++) printf("STAMP\t%s\t%ld\n", stamp[i].k, stamp[i].n);
    for (int i = 0; i <= NSTYLE; i++) printf("STYLE\t%d\t%ld\n", i, sn[i]);
    return 0;
}
