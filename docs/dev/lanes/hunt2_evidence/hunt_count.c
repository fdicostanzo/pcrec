/* hunt_count.c -- D244 rule hunt, group 2: counted loops, the EMITTED C against libpcre2.
 * A pattern is a small tree, so that texts can be drawn FROM the pattern (a count of 9 or 17 is never met by
 * short exhaustive texts) and then damaged. EVERY pattern is compiled under the default, under --engine=vm and
 * under NEXTRA switch sets that turn one rule off or push a loop onto another rung; all of them must give
 * libpcre2's answer (interpreter, no auto-possessification, no start optimisation; the JIT screens).
 *   hunt_count SEED SECONDS WORKDIR [O]       O: -O level of the emitted C (0 default)
 *   hunt_count -f FILE WORKDIR [O]            FLAGS TAB PATTERN TAB ALPHABET; every switch set
 * env PLANT=n : planted mistake n (only in a build with plants.diff). CALLOUTS=1: half the patterns carry callouts;
 * a callout passes or fails by its number, its position and a salt, the same function on both sides. */
#define PCRE2_CODE_UNIT_WIDTH 8
#include <pcre2.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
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
typedef struct { const char *name; int ic, utf, ucp, w; const char *ch[8]; At at[16]; } Prof;
static const Prof prof[] = {
 { "ascii", 0,0,0, 5, { "a","b","c","\n" }, { {"a","0"},{"b","1"},{"c","2"},{"a","0"},{"b","1"},{"[ab]","01"},{"[^a]","123"},{".","012"},{"\\w","012"},{"[bc]","12"} } },
 { "ab", 0,0,0, 4, { "a","b" }, { {"a","0"},{"b","1"},{"a","0"},{"[ab]","01"} } },
 { "icase", 1,0,0, 2, { "a","A","b","B" }, { {"a","01"},{"B","23"},{"(?-i:a)","0"},{"[^a]","23"},{"(?-i:b)","2"},{"A","01"} } },
 { "utf8i", 1,1,0, 3, { "k","K","\xe2\x84\xaa","s","\xc5\xbf","\xc3\xa9","\xc3\x89" }, { {"k","012"},{"s","34"},{"\\x{e9}","56"},{"\\x{212a}","012"},{"(?-i:k)","0"},{"[k\\x{e9}]","01256"},{"[^k]","3456"},{".","0123456"},{"\\x{17f}","34"} } },
 { "utf8", 0,1,0, 2, { "a","\xc3\xa9","\xe2\x82\xac","b" }, { {"a","0"},{"\\x{e9}","1"},{"\\x{20ac}","2"},{"[^a]","123"},{"[a\\x{20ac}]","02"},{".","0123"},{"\\w","013"} } },
 { "mixed", 0,0,0, 1, { "a","A","b","B" }, { {"a","0"},{"A","1"},{"b","2"},{"(?i:a)","01"},{"[ab]","02"},{"(?i:b)","23"} } },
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
static Node *cat2(Node *a, Node *b);
/* ---- shapes aimed at one rung each ---- */
static Node *lit(Gen *g, int i) { Node *x = nw(N_AT); At a = g->at[i % g->nat]; x->t = a.t; x->cs = a.m; return x; }
static Node *rep(Node *x, int m, int n, int mode) { Node *r = nw(N_REP); r->m = m; r->n = n; r->mode = mode; r->kid[0] = x; r->nk = 1; return r; }
static Node *tail(Gen *g, Node *c)      /* what follows: reads a group, or takes back what the loop took */
{
    int k = (int)rnd(3); while (k--) { Node *x; if (g->refs && chance(50)) { x = nw(N_REF); x->no = 1 + (int)rnd((unsigned)(g->ncap ? g->ncap : 1)); if (x->no > g->maxref) g->maxref = x->no; } else x = g_atom0(g); c->kid[c->nk++] = chance(30) ? rep(x, (int)rnd(3), 3, chance(30)) : x; }
    if (chance(20)) { Node *x = nw(N_GATE); x->t = "$"; c->kid[c->nk++] = x; }
    return c;
}
/* the backward walk and the span cursor: branches that begin and end with different letters, groups in some of them */
static Node *g_rev(Gen *g)
{
    Node *c = nw(N_CAT), *a = nw(N_ALT); int nb = chance(25) ? 1 : 2 + (int)rnd(2), s = (int)rnd(3);
    if (chance(30)) c->kid[c->nk++] = g_atom0(g);
    for (int i = 0; i < nb; i++) {
        Node *b = nw(N_CAT); int k = 1 + (int)rnd(4), whole = chance(30);
        for (int j = 0; j < k; j++) {
            Node *x = lit(g, j == 0 ? i : j == k - 1 ? i + s : (int)rnd(3));
            if (chance(25)) { x = g_group(g, x, 1); g->ncap++; }
            if (chance(20)) { int e = 1 + (int)rnd(3); x = rep(x, e, e, 0); }
            b->kid[b->nk++] = x;
        }
        if (whole) { b = g_group(g, b, 1); g->ncap++; }
        a->kid[a->nk++] = b;
    }
    Node *r = nw(N_REP); g->lazy = 1; g_counts(g, r, 0); if (chance(35)) { int e = 1 + (int)rnd(3); Node *w = rep(g_group(g, a, 0), e, e, 0); a = chance(40) ? cat2(w, g_atom0(g)) : w; } r->kid[0] = g_group(g, a, chance(20) ? (g->ncap++, 1) : 0); r->nk = 1; Node *x = r; g->reps++;
    if (chance(20)) { Node *r2 = nw(N_REP); g_counts(g, r2, 1); x = g_group(g, x, 0); if (chance(40)) { Node *d = nw(N_CAT); d->kid[0] = x; d->kid[1] = g_atom0(g); d->nk = 2; x = g_group(g, d, 0); } r2->kid[0] = x; r2->nk = 1; x = r2; }
    c->kid[c->nk++] = x; return tail(g, c);
}
/* alternations that share a counted beginning or end */
static Node *g_fac(Gen *g)
{
    Node *c = nw(N_CAT), *a = nw(N_ALT); int nb = 2 + (int)rnd(4), pre = chance(60), suf = chance(60), m = 1 + (int)rnd(3), n = m + (int)rnd(3), md = chance(25) ? 1 : chance(20) ? 2 : 0, L = (int)rnd(3), R = (int)rnd(3);
    for (int i = 0; i < nb; i++) {
        Node *b = nw(N_CAT); int j = chance(20), z = chance(15);
        if (pre) { if (chance(50)) b->kid[b->nk++] = lit(g, L); b->kid[b->nk++] = rep(lit(g, L + 1), m + j, n + j, md); }
        int k = (int)rnd(3); while (k--) { Node *x = g_atom0(g); if (g->caps && chance(20)) { x = g_group(g, x, 1); g->ncap++; } b->kid[b->nk++] = x; }
        if (suf) { b->kid[b->nk++] = rep(lit(g, R), m, z ? n + 1 : n, chance(12) ? md ^ 1 : md); if (chance(50)) b->kid[b->nk++] = lit(g, R + 1); }
        a->kid[a->nk++] = b->nk ? b : nw(N_EMPTY);
    }
    Node *x = g_group(g, a, chance(40) ? (g->ncap++, 1) : chance(15) ? 2 : 0);
    if (chance(60)) { Node *r = nw(N_REP); g_counts(g, r, 0); r->kid[0] = x; r->nk = 1; x = r; }
    g->reps++; c->kid[c->nk++] = x; return tail(g, c);
}
/* what the no-way-back test reads after a loop: a reference (folded or not) to a group, a gate on the left character */
static Node *g_fol(Gen *g)
{
    Node *c = nw(N_CAT), *x; int w = (int)rnd(3); g->reps++;
    if (w == 0) { x = g_group(g, chance(70) ? g_atom0(g) : rep(g_atom0(g), (int)rnd(2), 1 + (int)rnd(2), 0), 1); g->ncap++; c->kid[c->nk++] = x; if (chance(30)) c->kid[c->nk++] = g_atom0(g); }
    if (w && chance(40)) c->kid[c->nk++] = g_atom0(g);
    x = g_atom0(g); if (chance(35)) { Node *b = nw(N_CAT); b->kid[0] = x; b->kid[1] = g_atom0(g); b->nk = 2; x = g_group(g, b, 0); }
    int m = (int)rnd(3); c->kid[c->nk++] = rep(x, m, chance(60) ? -1 : m + 1 + (int)rnd(8), w == 1 ? 1 : (int)rnd(2));
    if (w == 0) { x = nw(N_REF); x->no = g->maxref = 1; x->mode = (int)rnd(3); c->kid[c->nk++] = x; }
    else if (chance(80)) { static const char *t[] = { "\\b","\\B","(?m:^)","$","(?m:$)" }; x = nw(N_GATE); x->t = t[rnd(5)]; if (chance(35)) { x = nw(N_LOOK); x->mode = 2 + (int)rnd(2); x->kid[0] = g_atom0(g); x->nk = 1; } c->kid[c->nk++] = x; }
    if (chance(60)) { x = g_atom0(g); c->kid[c->nk++] = chance(50) ? rep(x, (int)rnd(2), 1 + (int)rnd(2), 0) : x; }
    return c;
}
static Node *cat2(Node *a, Node *b) { Node *c = nw(N_CAT); c->kid[c->nk++] = a; if (b) c->kid[c->nk++] = b; return c; }
static Node *gate(const char *t) { Node *x = nw(N_GATE); x->t = t; return x; }
static Node *txt(const char *t, const char *m) { Node *x = nw(N_AT); x->t = t; x->cs = m; return x; }
static Node *capg(Gen *g, Node *x) { x = g_group(g, x, 1); g->ncap++; return x; }
/* one small witness-like shape per rule the wide shapes seldom reach */
static Node *own_body(Gen *g, int d)
{
    Node *b = nw(N_CAT); int k = 1 + (int)rnd(2);
    while (k--) {
        Node *x; int w = (int)rnd(100);
        if (w < 45 && d > 0) { x = nw(N_ALT); int nb = chance(75) ? 2 + chance(25) : 1; for (int i = 0; i < nb; i++) { Node *y = own_body(g, d - 1); if (chance(55)) y = capg(g, y); x->kid[x->nk++] = y; } x = g_group(g, x, chance(15) ? 2 : 0); }
        else { x = chance(60) ? lit(g, (int)rnd(4)) : g_atom0(g); if (chance(35)) x = capg(g, x); }
        if (chance(d == 1 ? 70 : 35)) { int m = (int)rnd(3), a = chance(45) ? 0 : 1 + (int)rnd(3); if (m + a == 0) a = 1; x = rep(x, m, m + a, chance(35) ? 1 : chance(20) ? 2 : 0); }
        b->kid[b->nk++] = x;
    }
    return b;
}
/* every loop bounded, so the capacities are exact and small: the price of a loop is on trial */
static Node *g_price(Gen *g)
{
    Node *c = nw(N_CAT), *x = own_body(g, 2); int m = (int)rnd(3); g->reps++;
    c->kid[c->nk++] = rep(g_group(g, x, chance(30) ? (g->ncap++, 1) : 0), m, m + 1 + (int)rnd(chance(70) ? 4 : 10), chance(50) ? 1 : chance(12) ? 2 : 0); return tail(g, c);
}
/* no group: lookarounds that count, before, in and after counted loops (the DFA carries them as checkers) */
static Node *g_chk(Gen *g)
{
    Node *c = nw(N_CAT), *x, *l; int parts = 2 + (int)rnd(3); g->reps++;
    if (chance(35)) c->kid[c->nk++] = gate(chance(60) ? "^" : "\\b");
    while (parts--) {
        if (chance(55)) {
            int m = (int)rnd(4), n = m + (int)rnd(chance(70) ? 4 : 10); if (!n) n = 2; Node *b = nw(N_CAT);
            if (chance(40)) b->kid[b->nk++] = g_atom0(g); x = g_atom0(g); if (chance(30)) x = g_group(g, cat2(x, g_atom0(g)), 0); b->kid[b->nk++] = rep(x, m, chance(25) ? -1 : n, chance(25)); if (chance(50)) b->kid[b->nk++] = chance(35) ? gate("$") : g_atom0(g);
            l = nw(N_LOOK); l->mode = (int)rnd(4); if (l->mode > 1) for (int i = 0; i < b->nk; i++) if (b->kid[i]->k == N_REP && b->kid[i]->n < 0) b->kid[i]->n = b->kid[i]->m + 2; l->kid[0] = b; l->nk = 1; x = l;
            if (chance(40)) { x = chance(50) ? cat2(l, g_atom0(g)) : cat2(g_atom0(g), l); m = (int)rnd(3); x = rep(g_group(g, x, 0), m, chance(35) ? -1 : m + 1 + (int)rnd(8), chance(25)); }
        } else { int m = (int)rnd(4); x = rep(g_atom0(g), m, chance(35) ? -1 : m + 1 + (int)rnd(8), chance(20)); }
        c->kid[c->nk++] = x;
    }
    return c;
}
static Node *g_aim(Gen *g)
{
    Node *c = nw(N_CAT), *x, *a, *b; int m, w = getenv("AIM") ? atoi(getenv("AIM")) : (int)rnd(9); g->reps++;
    switch (w) {
    case 0:  /* a body empty in some passes only, open or bounded, a group in it */
        a = nw(N_ALT); a->nk = 2; m = (int)rnd(2); x = chance(50) ? nw(N_EMPTY) : gate(chance(50) ? "\\b" : "(?=a)"); if (chance(75)) x = capg(g, x);
        b = g_atom0(g); if (chance(40)) b = capg(g, b); a->kid[m] = x; a->kid[!m] = chance(40) ? cat2(b, g_atom0(g)) : b;
        m = chance(50) ? 1 + (int)rnd(3) : 7 + (int)rnd(4); c->kid[c->nk++] = rep(g_group(g, a, 0), m, chance(70) ? -1 : m + (int)rnd(10), chance(40) ? 1 : chance(20) ? 2 : 0); return tail(g, c);
    case 1:  /* a lazy or greedy loop over a body that cannot give back, then what it could take */
        x = g_atom0(g); if (chance(40)) x = cat2(x, g_atom0(g)); if (chance(30)) x = capg(g, x); m = chance(40) ? (int)rnd(3) : 7 + (int)rnd(4);
        c->kid[c->nk++] = rep(g_group(g, x, 2), m, chance(60) ? -1 : m + 1 + (int)rnd(10), chance(70)); x = g_atom0(g); c->kid[c->nk++] = chance(30) ? rep(x, 1, 3, 0) : x; return c;
    case 2:  /* every group at a fixed place, but for one thing */
        if (chance(50)) c->kid[c->nk++] = g_atom0(g); b = nw(N_CAT); m = 1 + (int)rnd(3); while (m--) { x = g_atom0(g); if (chance(50)) x = capg(g, x); if (chance(25)) { int e = 1 + (int)rnd(4); if (x->k == N_AT || chance(50)) x = rep(x, e, e, 0); } b->kid[b->nk++] = x; if (chance(15)) b->kid[b->nk++] = capg(g, chance(50) ? nw(N_EMPTY) : gate("\\b")); }
        x = chance(50) ? capg(g, b) : g_group(g, b, 0); m = chance(70) ? 1 + (int)rnd(10) : (int)rnd(2); c->kid[c->nk++] = rep(x, m, chance(80) ? m : m + 1, 0);
        if (chance(30)) { x = capg(g, chance(50) ? nw(N_EMPTY) : gate(chance(50) ? "\\b" : "$")); c->kid[c->nk++] = rep(x, (int)rnd(2), 1 + (int)rnd(2), (int)rnd(2)); }
        if (chance(50)) c->kid[c->nk++] = g_atom0(g); return c;
    case 3:  /* a counted loop over a lookaround with a reference in it */
        if (chance(30)) c->kid[c->nk++] = gate("^"); x = nw(N_REF); x->no = 1; m = chance(50); a = g_atom0(g); b = m ? cat2(rep(x, 0, chance(60) ? -1 : 2, (int)rnd(2)), a) : cat2(a, rep(x, 0, chance(60) ? -1 : 2, (int)rnd(2))); b = capg(g, b); g->maxref = 1;
        x = nw(N_LOOK); x->mode = 0; x->kid[0] = b; x->nk = 1; if (chance(25)) x = g_group(g, x, 0); m = (int)rnd(4); x = rep(x, m, chance(60) ? -1 : m + (int)rnd(4), chance(40) ? 1 : chance(20) ? 2 : 0); if (chance(25)) x = rep(g_group(g, cat2(x, g_atom0(g)), 0), 1, 3, 0);
        c->kid[c->nk++] = x; if (chance(60)) c->kid[c->nk++] = g_atom0(g); x = nw(N_REF); x->no = 1; c->kid[c->nk++] = x; return c;
    case 4:  /* branches of one width, some with a group, that could move past each other */
        a = nw(N_ALT); m = 3 + (int)rnd(3); for (int i = 0; i < m; i++) { b = nw(N_CAT); int k = chance(85) ? 2 : 1 + (int)rnd(3); while (k--) b->kid[b->nk++] = chance(60) ? lit(g, k ? 0 : (int)rnd(4)) : g_atom0(g); if (chance(30)) { int j = (int)rnd((unsigned)b->nk); b->kid[j] = capg(g, b->kid[j]); } a->kid[a->nk++] = b; }
        x = chance(50) ? capg(g, a) : g_group(g, a, 0); c->kid[c->nk++] = chance(70) ? rep(x, (int)rnd(3), 3 + (int)rnd(8), chance(20)) : x; return tail(g, c);
    case 5:  /* an anchor in a loop that may make no pass */
        m = (int)rnd(2); b = nw(N_CAT); if (m) b->kid[b->nk++] = gate(chance(60) ? "^" : "\\G"); b->kid[b->nk++] = g_atom0(g); if (chance(40)) b->kid[b->nk++] = g_atom0(g); if (!m) b->kid[b->nk++] = gate(chance(50) ? "$" : "\\z");
        x = rep(g_group(g, b, chance(30) ? (g->ncap++, 1) : 0), chance(75) ? 0 : 1, 1 + (int)rnd(3), chance(30)); if (!m) c->kid[c->nk++] = g_atom0(g); c->kid[c->nk++] = x; if (m) c->kid[c->nk++] = g_atom0(g); return c;
    case 6:  /* mixed case: a loop over one case, then a reference that folds */
        { static const char *L[] = { "a","A","b","B" }, *I[] = { "0","1","2","3" }; g->p = &prof[NPROF - 1]; m = (int)rnd(4); c->kid[0] = capg(g, txt(L[m], I[m])); int o = chance(70) ? m ^ 1 : (int)rnd(4); int lo = (int)rnd(3); c->kid[1] = rep(txt(L[o], I[o]), lo, chance(60) ? -1 : lo + 1 + (int)rnd(8), (int)rnd(2)); x = nw(N_REF); x->no = g->maxref = 1; x->mode = chance(80) ? 1 : 0; c->kid[2] = x; c->nk = 3; if (chance(40)) c->kid[c->nk++] = txt(L[m], I[m]); return c; }
    case 7:  /* a loop, then a test of the character on its left */
        x = g_atom0(g); m = 1 + (int)rnd(2); if (chance(30)) x = g_group(g, cat2(x, g_atom0(g)), 0); c->kid[c->nk++] = rep(x, m, chance(60) ? -1 : m + 1 + (int)rnd(8), chance(75)); a = nw(N_LOOK); a->mode = 2 + (int)rnd(2); a->kid[0] = g_atom0(g); a->nk = 1; a = chance(50) ? gate(chance(60) ? "\\b" : "\\B") : a; if (chance(50)) { b = nw(N_ALT); b->kid[0] = a; b->kid[1] = nw(N_EMPTY); b->nk = 2; a = g_group(g, b, 0); c->kid[c->nk++] = a; c = capg(g, c); c = cat2(c, NULL); } else c->kid[c->nk++] = a; if (chance(50)) c->kid[c->nk++] = g_atom0(g); return c;
    default: /* a counted loop that calls the group it stands in, or another that counts */
        { a = nw(N_ALT); Node *k = nw(N_CALL); k->no = 1; b = cat2(g_atom0(g), chance(60) ? rep(k, chance(80) ? 0 : 1, 1 + (int)rnd(2), (int)rnd(2)) : k); if (chance(60)) b->kid[b->nk++] = g_atom0(g); a->kid[0] = b; a->kid[1] = g_atom0(g); a->nk = 2; if (b->kid[1] == k) { Node *z = a->kid[0]; if (chance(30)) { a->kid[0] = a->kid[1]; a->kid[1] = z; } }
          m = (int)rnd(4); x = capg(g, rep(g_group(g, a, 0), m, chance(20) ? -1 : m + 1 + (int)rnd(9), chance(30) ? 1 : chance(20) ? 2 : 0)); c->kid[c->nk++] = x; g->maxref = 1; if (chance(30)) { k = nw(N_CALL); k->no = 1; c->kid[c->nk++] = k; } return tail(g, c); }
    }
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
typedef struct { const Prof *p; char s[4096]; int n; int c0[16], c1[16]; Node *grp[16]; int depth, fuel; } Smp;
static void find_grp(Smp *s, Node *x) { if (x->k == N_GRP && x->mode == 1 && x->no < 16) s->grp[x->no] = x; for (int i = 0; i < x->nk; i++) find_grp(s, x->kid[i]); }
static void add(Smp *s, const char *c) { int l = (int)strlen(c); if (s->n + l < 300) { memcpy(s->s + s->n, c, (size_t)l); s->n += l; } }
static void smp(Smp *s, Node *x)
{
    if (--s->fuel < 0) return;
    switch (x->k) {
    case N_AT: add(s, s->p->ch[x->cs[rnd((unsigned)strlen(x->cs))] - '0']); return;
    case N_CAT: for (int i = 0; i < x->nk; i++) smp(s, x->kid[i]); return;
    case N_ALT: smp(s, x->kid[rnd((unsigned)x->nk)]); return;
    case N_GRP: { int a = s->n; smp(s, x->kid[0]); if (x->mode == 1 && x->no < 16) { s->c0[x->no] = a; s->c1[x->no] = s->n; } return; }
    case N_REP: { int hi = x->n < 0 ? x->m + (int)rnd(4) : x->n, k = x->m + (int)rnd((unsigned)(hi - x->m + 1));
        if (chance(25)) k = x->m; else if (chance(25)) k = hi; else if (chance(12)) k = hi + 1; else if (chance(12) && x->m) k = x->m - 1;
        while (k-- > 0) smp(s, x->kid[0]); return; }
    case N_LOOK: if (x->mode == 0 || x->mode == 4) { if (chance(12)) smp(s, x->kid[0]); } return;
    case N_REF: if (x->no < 16 && s->c1[x->no] > s->c0[x->no]) { char t[400]; int l = s->c1[x->no] - s->c0[x->no]; if (l < 100 && s->n + l < 300) { memcpy(t, s->s + s->c0[x->no], (size_t)l); memcpy(s->s + s->n, t, (size_t)l); s->n += l; } } return;
    case N_CALL: if (x->no && x->no < 16 && s->grp[x->no] && s->depth < 4) { s->depth++; smp(s, s->grp[x->no]->kid[0]); s->depth--; } return;
    default: return;
    }
}

/* ---- switch sets ---- */
static const char *const cfg_name[] = { "auto", "vm",
    "vm,no-counter", "vm,no-revdet", "vm,no-possessify", "vm,no-length-prune", "vm,no-altnf", "vm,no-atomic-discharge",
    "vm,unroll=1", "vm,unroll=2", "vm,unroll=3", "vm,unroll=1,no-possessify", "vm,unroll=1,no-revdet", "vm,unroll=1,no-revdet,no-possessify",
    "vm,unroll=2,no-revdet,no-length-prune", "vm,no-revdet,no-counter,no-possessify", "no-prefilter", "prefilter", "prefilter,collapse",
    "prefilter,collapse,unroll=1", "nocap", "nocap,dfa", "nocap,dfa,no-scan-edge", "nocap,vm,unroll=1", "tune=-2", "tune=2", "vm,no-alt-island,unroll=2",
    "vm,no-splice", "vm,no-end-window,no-vm-anchor-bound", "no-end-window,no-start-width,no-start-landing", "nocap,vm,no-revdet", "vm,unroll=16", "vm,unroll=1,no-altnf", "dfa" };
enum { NCFG = sizeof cfg_name / sizeof *cfg_name, NEXTRA = 3, NB = 10 };
typedef struct { char pat[400]; char *text[160]; int tlen[160], tst[160], nt; int ic, utf, ucp, co; int cfg[NCFG], slot[NCFG], nc; unsigned salt; int trunc_; } Row;
static long c_try, c_ref[NCFG], c_run[NCFG], c_same[NCFG], c_big, c_pat, c_code[NCFG];

static uint64_t hash_c(const char *s, const char *px)
{
    uint64_t h = 1469598103934665603ull; size_t lp = strlen(px);
    while (*s) {
        const char *e = strchr(s, '\n'); if (!e) e = s + strlen(s);
        int skip = 0;
        if (!strncmp(s, "#define", 7)) { char l[256]; size_t n = (size_t)(e - s) < 255 ? (size_t)(e - s) : 255; memcpy(l, s, n); l[n] = 0;
            static const char *st[] = { "FLAGS","UNROLL","WHY","TUNE","ENGINE","STRATS","RUNGS","PRUNES","PREFILTER","ALTCLS","SPLICE","_MAX_EMIT","MEMFN","LANG" }; for (unsigned i = 0; i < sizeof st / sizeof *st; i++) if (strstr(l, st[i])) skip = 1; }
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
    char px[16]; snprintf(px, sizeof px, "q%03dz", slot);
    o.prefix = px; o.features = "all"; o.encoding = r->utf ? PCREC_ENC_UTF8 : 0; o.step_budget = 3000000; o.work_budget = 30000000;
    o.flags |= PCREC_NO_COMMENTS;
    if (r->ic) o.flags |= PCREC_CASELESS;
    if (r->ucp || r->utf) o.flags |= PCREC_UCP;
    PcrecHarnessOptions h; memset(&h, 0, sizeof h);
    char c[120]; strcpy(c, cfg_name[cfg]);
    for (char *t = strtok(c, ","); t; t = strtok(NULL, ",")) {
        if (!strcmp(t, "auto")) ; else if (!strcmp(t, "vm")) o.engine = PCREC_ENGINE_VM; else if (!strcmp(t, "dfa")) o.engine = PCREC_ENGINE_DFA;
        else if (!strncmp(t, "unroll=", 7)) o.unroll_k = atoi(t + 7); else if (!strncmp(t, "tune=", 5)) o.tune = atoi(t + 5);
        else if (!strcmp(t, "no-altnf")) o.flags |= PCREC_NO_ALTCLS_MERGE | PCREC_NO_ALTCLS_FACTOR;
        else if (!strcmp(t, "no-prefilter")) o.flags |= PCREC_NO_PREFILTER; else if (!strcmp(t, "prefilter")) o.flags |= PCREC_FORCE_PREFILTER;
        else if (!strcmp(t, "collapse")) o.flags |= PCREC_FORCE_PREFILTER_COLLAPSE; else if (!strcmp(t, "nocap")) o.flags |= PCREC_NO_CAPTURES;
        else if (!strcmp(t, "no-scan-edge")) o.flags |= PCREC_NO_SCAN_EDGE; else if (!strcmp(t, "no-splice")) o.flags |= PCREC_NO_SPLICE_CALLS;
        else { PcrecXKey k = pcrec_xaxis_by_lever(t); if (!k) { fprintf(stderr, "no lever %s\n", t); exit(2); } pcrec_xset_add(&h.xdeny, k); }
    }
    pcrec_output out; pcrec_error err; memset(&out, 0, sizeof out); strcpy(now_pat, r->pat); now_cfg = cfg;
    if (pcrec_harness_compile(r->pat, &o, &h, &out, &err)) {
        if (strstr(err.msg, "internal error")) { printf("INTERNAL\t%s\t%s\t%s\n", cfg_name[cfg], r->pat, err.msg); fflush(stdout); }
        return 0; }
    *hv = hash_c(out.c_src, px); int ret = 1;
    for (int i = 0; i < nseen; i++) if (seen[i] == *hv) ret = 2;
    if (strlen(out.c_src) > 200000) { c_big++; ret = 0; }
    /* NOGC=1: the undo trail is never compacted, so its stamped size must hold by the price alone; only artifacts that stamp no ceiling */
    if (ret == 1 && getenv("NOGC")) {
        char *g = strstr((char *)out.c_src, "return cap - (margin"), *cl = strstr((char *)out.c_src, "RESUME_FRAMES 2048"); if (cl) ret = 0;
        if (g) { char *e = strchr(g, ';'); memset(g, ' ', (size_t)(e - g)); memcpy(g, "return (size_t)-1", 17); }
    }
    if (ret == 1) fputs(out.c_src, f);
    pcrec_output_free(&out);
    return ret;
}

/* ---- the judge ---- */
static pcre2_match_context *mc; static unsigned g_salt;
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
    int rc = pcre2_match(c, (PCRE2_SPTR)s, (PCRE2_SIZE)n, (PCRE2_SIZE)st, mo | PCRE2_NO_UTF_CHECK, md, mc);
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

static void check(const Row *r, void *d, FILE *res)
{
    static char *pg; if (!pg) { pg = mmap(NULL, 12288, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0); mprotect(pg + 8192, 4096, PROT_NONE); }
    uint32_t po = (r->ic ? PCRE2_CASELESS : 0) | (r->utf ? PCRE2_UTF | PCRE2_UCP : 0) | (r->ucp ? PCRE2_UCP : 0);
    pcre2_code *A = comp(r->pat, po, PCRE2_NO_AUTO_POSSESS | PCRE2_NO_START_OPTIMIZE | PCRE2_NO_DOTSTAR_ANCHOR);
    if (!A) { fprintf(res, "PCRE2REFUSES\t%s\n", r->pat); return; }
    uint32_t nc; pcre2_pattern_info(A, PCRE2_INFO_CAPTURECOUNT, &nc); if (nc > 18) return;
    pcre2_match_data *md = pcre2_match_data_create(20, NULL); SearchFn *fn[NCFG]; int dead[NCFG] = { 0 };
    g_salt = r->salt;
    for (int c = 0; c < r->nc; c++) { char nm[32]; snprintf(nm, sizeof nm, "q%03dz_search", r->slot[c]); fn[c] = (SearchFn *)dlsym(d, nm); }
    long cells = 0, hit = 0;
    for (int t = 0; t < r->nt; t++) {
        int n = r->tlen[t], st = r->tst[t]; char *s = pg + 8192 - n; memcpy(s, r->text[t], (size_t)n);
        Ans a, i; int have = 0; now_txt = s; now_n = n; now_st = st; now_who = "libpcre2"; strcpy(now_pat, r->pat); ask(A, md, s, n, st, (int)nc, 0, &a); if (a.rc < 0) continue;
        hit += a.rc > 0;
        for (int c = 0; c < r->nc; c++) {
            if (dead[c]) continue;
            ptrdiff_t k[24][2]; memset(k, 0xff, sizeof k); alarm(10); now_who = cfg_name[r->cfg[c]];
            int rc = fn[c]((const unsigned char *)s, (size_t)n, (size_t)st, k);
            if (rc < 0) { if (rc == -2 || rc == -3) { fprintf(res, "GIVEUP%d\t%s\t%s\t", rc, cfg_name[r->cfg[c]], r->pat); showtext(res, s, n); fprintf(res, "@%d\n", st); } else { fprintf(res, "ERROR%d\t%s\t%s\t", rc, cfg_name[r->cfg[c]], r->pat); showtext(res, s, n); fprintf(res, "@%d\n", st); } dead[c] = 1; continue; }
            Ans p; p.rc = rc; int cn = strstr(cfg_name[r->cfg[c]], "nocap") ? 0 : (int)nc;
            for (int g = 0; g <= cn; g++) { p.v[2*g] = rc ? k[g][0] : -1; p.v[2*g+1] = rc ? k[g][1] : -1; }
            cells++;
            if (same(&a, &p, cn)) continue;
            if (!have) { now_who = "libpcre2"; ask(A, md, s, n, st, (int)nc, PCRE2_NO_JIT, &i); have = 1; }
            if (i.rc < 0 || same(&i, &p, cn)) continue;
            dead[c] = 1;
            fprintf(res, "WRONG\t%s%s%s%s\t%s\t%s\t", r->ic ? "i" : "", r->utf ? "u" : "", r->ucp ? "U" : "", r->co ? "C" : "", cfg_name[r->cfg[c]], r->pat);
            showtext(res, s, n); fprintf(res, " @%d", st); show(res, "pcre2", &i, cn); show(res, "jit", &a, cn); show(res, "pcrec", &p, cn); fprintf(res, " salt=%u\n", r->salt);
        }
    }
    fprintf(res, "CELLS\t%ld\t%ld\n", cells, hit); fflush(res);
}

static int batch_no; static long t_cells, t_hit, t_wrong, t_crash, t_give, t_err; static const char *olev = "0";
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
        int last = from; char l[4096]; res = fopen(rp, "r"); while (fgets(l, sizeof l, res)) if (!strncmp(l, "ROW\t", 4)) last = atoi(l + 4); fclose(res);
        t_crash++; printf("SIGNAL%d\t%s%s\t%s\n", WTERMSIG(st), rows[last].ic ? "i" : "", rows[last].utf ? "u" : "", rows[last].pat); from = last + 1;
    }
    char l[8192]; res = fopen(rp, "r");
    while (fgets(l, sizeof l, res)) {
        long a, b; if (sscanf(l, "CELLS\t%ld\t%ld", &a, &b) == 2) { t_cells += a; t_hit += b; continue; }
        if (!strncmp(l, "ROW", 3)) continue; if (!strncmp(l, "GIVEUP", 6)) { t_give++; fputs(l, stdout); continue; }
        if (!strncmp(l, "WRONG", 5)) t_wrong++; if (!strncmp(l, "ERROR", 5)) t_err++; fputs(l, stdout);
    }
    fclose(res); fflush(stdout);
}
static void addtext(Row *r, const Prof *p, const char *s, int n)
{
    if (r->nt == 160) return; r->text[r->nt] = realloc(r->text[r->nt], (size_t)n + 1); memcpy(r->text[r->nt], s, (size_t)n); r->tlen[r->nt] = n;
    int st = 0; if (n && chance(25)) { st = (int)rnd((unsigned)n + 1); if (p->utf) while (st < n && ((unsigned char)s[st] & 0xC0) == 0x80) st++; }
    r->tst[r->nt++] = st;
}
static void texts(Row *r, const Prof *p, Node *root)
{
    r->nt = 0; int k = 0; while (k < 8 && p->ch[k]) k++;
    char s[64]; int u = k > 3 ? 3 : k; const char *ch[3]; for (int i = 0; i < u; i++) ch[i] = p->ch[rnd(2) ? i : (int)rnd((unsigned)k)];
    for (int len = 0; len <= 3; len++) { int tot = 1; for (int i = 0; i < len; i++) tot *= u; for (int v = 0; v < tot; v++) { int n = 0, x = v; for (int i = 0; i < len; i++, x /= u) { int l = (int)strlen(ch[x % u]); memcpy(s + n, ch[x % u], (size_t)l); n += l; } addtext(r, p, s, n); } }
    while (r->nt < 160) {
        static Smp m; m.p = p; m.n = 0; m.depth = 0; m.fuel = 400; memset(m.c0, 0, sizeof m.c0); memset(m.c1, 0, sizeof m.c1); memset(m.grp, 0, sizeof m.grp);
        if (root) find_grp(&m, root);
        if (chance(30)) for (int i = (int)rnd(3); i >= 0; i--) add(&m, p->ch[rnd((unsigned)k)]);
        if (root) smp(&m, root); else for (int i = (int)rnd(30); i >= 0; i--) add(&m, p->ch[rnd((unsigned)k)]);
        if (chance(35)) for (int i = (int)rnd(4); i >= 0; i--) add(&m, p->ch[rnd((unsigned)k)]);
        for (int e = chance(45) ? 1 + (int)rnd(2) : 0; e > 0 && m.n; e--) {      /* damage: drop, double or change one character */
            int a = (int)rnd((unsigned)m.n); while (a && ((unsigned char)m.s[a] & 0xC0) == 0x80) a--; int b = a + 1; while (b < m.n && ((unsigned char)m.s[b] & 0xC0) == 0x80) b++;
            char t[4096]; memcpy(t, m.s, (size_t)m.n); int n = m.n; m.n = a; int w = (int)rnd(3);
            if (w == 1) { memcpy(m.s + m.n, t + a, (size_t)(b - a)); m.n += b - a; memcpy(m.s + m.n, t + a, (size_t)(b - a)); m.n += b - a; }
            if (w == 2) { const char *c = p->ch[rnd((unsigned)k)]; memcpy(m.s + m.n, c, strlen(c)); m.n += (int)strlen(c); }
            memcpy(m.s + m.n, t + b, (size_t)(n - b)); m.n += n - b;
        }
        addtext(r, p, m.s, m.n);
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
int main(int argc, char **argv)
{
    static char alt[65536]; stack_t ss = { .ss_sp = alt, .ss_size = sizeof alt }; sigaltstack(&ss, NULL); struct sigaction sa = { .sa_handler = on_crash, .sa_flags = SA_ONSTACK }; sigaction(SIGSEGV, &sa, NULL); sigaction(SIGABRT, &sa, NULL);
    mc = pcre2_match_context_create(NULL); pcre2_set_match_limit(mc, 100000); pcre2_set_depth_limit(mc, 20000); pcre2_set_callout(mc, co_cb, NULL);
#ifdef PLANTS
    if (getenv("PLANT")) hunt_plant = atoi(getenv("PLANT"));
#endif
    int wantco = getenv("CALLOUTS") != NULL, nextra = getenv("NEXTRA") ? atoi(getenv("NEXTRA")) : NEXTRA;
    static Row rows[NB]; int file = !strcmp(argv[1], "-f"), n = 0, slot = 0; const char *dir = argv[3]; if (argc > 4) olev = argv[4];
    char cp[300]; snprintf(cp, sizeof cp, "%s/b.c", dir); FILE *in = file ? fopen(argv[2], "r") : NULL, *src = fopen(cp, "w");
    double secs = file ? 1e9 : atof(argv[2]); rs = (file ? 7 : strtoull(argv[1], 0, 10)) * 0x9E3779B97F4A7C15ull + 88172645463325252ull; for (int i = 0; i < 20; i++) rnd(2);
    struct timespec t0, t; clock_gettime(CLOCK_MONOTONIC, &t0);
    for (;;) {
        Row *r = &rows[n]; const Prof *p; Node *root = NULL; Prof fp;
        if (file) {
            char l[1024]; if (!fgets(l, sizeof l, in)) break; l[strcspn(l, "\n")] = 0; if (!*l) continue;
            char *a = strchr(l, '\t'); if (!a) continue; *a++ = 0; char *al = strchr(a, '\t'); if (al) *al++ = 0; else al = (char *)"abc";
            snprintf(r->pat, sizeof r->pat, "%s", a); r->ic = !!strchr(l, 'i'); r->utf = !!strchr(l, 'u'); r->ucp = !!strchr(l, 'U'); r->co = strstr(a, "(?C") != NULL;
            static char cs[8][8]; memset(&fp, 0, sizeof fp); fp.utf = r->utf; int k = 0; for (char *q = al; *q && k < 7; k++) { int j = 0; do cs[k][j++] = *q++; while (r->utf && ((unsigned char)*q & 0xC0) == 0x80); cs[k][j] = 0; fp.ch[k] = cs[k]; } p = &fp;
        } else {
            clock_gettime(CLOCK_MONOTONIC, &t); if ((double)(t.tv_sec - t0.tv_sec) > secs) break; if (box_timed()) { printf("STOPPED: a timing job runs or waits\n"); break; }
            int tot = 0; for (int i = 0; i < NPROF; i++) tot += prof[i].w; int w = (int)rnd((unsigned)tot), pi = 0; while (w >= prof[pi].w) w -= prof[pi++].w; p = &prof[pi];
            Gen g; memset(&g, 0, sizeof g); npool = 0; g.p = p; int na = 0; while (na < 16 && p->at[na].t) na++;
            g.nat = 2 + (int)rnd(3); for (int i = 0; i < g.nat; i++) g.at[i] = p->at[rnd((unsigned)na)];
            g.caps = chance(75); g.refs = g.caps && chance(45); g.calls = g.caps && chance(25); g.looks = chance(30); g.gates = chance(30); g.atomic = chance(30); g.lazy = chance(45); g.poss = chance(35);
            g.empty = chance(35); g.kr = chance(12); g.big = chance(55); g.co = wantco && chance(70); g.budget = 3 + (int)rnd(8);
            int sh = getenv("SHAPE") ? atoi(getenv("SHAPE")) : (int)rnd(158); root = sh < 45 ? g_shape(&g) : sh < 65 ? g_alt(&g, 0) : sh < 82 ? g_rev(&g) : sh < 93 ? g_fac(&g) : sh < 100 ? g_fol(&g) : sh < 125 ? g_aim(&g) : sh < 140 ? g_price(&g) : g_chk(&g); p = g.p; if (npool > 390) continue;
            Buf b; b.n = 0; b.s[0] = 0; pr_cap = 0; pr(&b, root, 0); if (npool > 390 || b.n > 180 || pr_cap > 9 || g.maxref > pr_cap || !g.reps || copies(root) > (chance(75) ? 120 : 400)) continue;
            strcpy(r->pat, b.s); r->ic = p->ic; r->utf = p->utf; r->ucp = p->ucp; r->co = strstr(b.s, "(?C") != NULL;
            if (wantco && !r->co && chance(80)) continue;
        }
        if (getenv("NEED") && !file) {      /* NEED=vm,no-revdet: only patterns whose C that switch changes, so the rule is at work */
            static FILE *nul; if (!nul) nul = fopen("/dev/null", "w"); int nc = 0; while (nc < NCFG && strcmp(cfg_name[nc], getenv("NEED"))) nc++; if (nc == NCFG) { puts("no such NEED"); return 2; }
            uint64_t h1[1], h2; if (emit(r, 1, 0, nul, h1, 0, &h1[0]) != 1 || emit(r, nc, 0, nul, h1, 1, &h2) != 1) continue;
        }
        if (getenv("DUMP")) printf("DUMP\t%s\n", r->pat);
        c_try++; r->nc = 0; r->salt = rnd(1000000); uint64_t seen[NCFG], hv; int ns = 0;
        for (int k = 0; k < (file ? (int)NCFG : 2 + nextra); k++) {
            int c = k < 2 || file ? k : k == 2 && pr_cap && chance(35) ? NCFG - 1 : 2 + (int)rnd(NCFG - 2); int e = emit(r, c, slot, src, seen, ns, &hv);
            c_run[c]++; if (!e) { c_ref[c]++; if (!k && !file) break; continue; } if (e == 2) { c_same[c]++; continue; }
            c_code[c]++; seen[ns++] = hv; r->cfg[r->nc] = c; r->slot[r->nc++] = slot++;
        }
        if (!r->nc) continue;
        c_pat++; texts(r, p, root);
        if (++n == NB) { run_batch(rows, n, src, cp, dir); n = 0; slot = 0; src = fopen(cp, "w"); }
    }
    if (n) run_batch(rows, n, src, cp, dir);
    printf("DONE seed=%s O%s tried=%ld patterns=%ld toobig=%ld answers=%ld matched-texts=%ld giveup=%ld error=%ld signal=%ld WRONG=%ld\n", argv[1], olev, c_try, c_pat, c_big, t_cells, t_hit, t_give, t_err, t_crash, t_wrong);
    for (int i = 0; i < NCFG; i++) printf("SET\t%s\ttried=%ld refused=%ld same-C=%ld own-C=%ld\n", cfg_name[i], c_run[i], c_ref[i], c_same[i], c_code[i]);
    return 0;
}
