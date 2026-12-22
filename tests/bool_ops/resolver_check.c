/* tests/bool_ops/resolver_check.c -- [CHECKERS] U7b: what the anchor resolver (src/opt/span.c) leaves of a tree,
 * read where the driver's derivation hook runs, so the check covers the resolver AND its place in the hook list.
 *
 * No program with an `&` compiles yet, so nothing downstream shows a wrong rewrite. Each case's expected text was
 * written from docs/design/checkers/span_row.md "Anchors" and the meaning of the pattern, not from a run. Rendering:
 * `_` empty (a quantified bare anchor stands beside a second one), `!` the empty class (never), `^` `$` `\A`-kin anchors as they stand, `{L&F&~G}` an exact span.
 *
 * The last line times the resolver on nested loops around one long body: a walk that asks a subtree again at every
 * level is quadratic in the nesting. */
#include <stdio.h>
#include <string.h>
#include <time.h>

#include "core/internal.h"

typedef struct { const char *pat; const char *want; bool derive; } Case;
static const Case cases[] = {
    /* the design's table, one row each and its variants */
    { "^\\d$&.",            "{((_[])_)&[]}", false },
    { "a$\\n?&..",          "{((a_)n?)&([][])}", false },
    { "a^b&.",              "{((a!)b)&[]}", false },
    { "a\\z\\n&.",          "{((a!)n)&[]}", false },
    /* a filter's own edges, both polarities, and every spelling */
    { "a&\\Aa\\z",          "{a&((_a)_)}", false },
    { "a&~^a\\Z",           "{a&~((_a)_)}", false },
    { "a&~a^",              "{a&~(a!)}", false },
    /* `$` and `\Z` see one newline as the end; `\z` and `^` do not */
    { "a$\\n&..",           "{((a_)n)&([][])}", false },
    { "a$\\n\\n&...",       "{(((a!)n)n)&(([][])[])}", false },
    { "a\\Z\\n&..",         "{((a_)n)&([][])}", false },
    { "\\n^a&..",           "{((n!)a)&([][])}", false },
    /* alternation: each branch has the whole stretch's edges */
    { "(?:^a|^b)c&..",      "{(((_a)|(_b))c)&([][])}", false },
    { "(?:a$|b)&.",         "{((a_)|b)&[]}", false },
    { "(?:a|b)^c&..",       "{(((a|b)!)c)&([][])}", false },
    /* a loop: the other iterations count on both sides */
    { "(?:^)*a&a",          "{((__)*a)&a}", false },
    { "b(?:^a){0}&b",       "{(b(_a){0})&b}", false },
    { "(?:^a)?&a",          "{(_a)?&a}", false },
    /* outside every operand an anchor is the subject's and stays */
    { "^(?:^a&a$)$",        "((^{(_a)&(a_)})$)", false },
    { "^x|(?:^a&.)b$",      "((^x)|(({(_a)&[]}b)$))", false },
    /* an `&` in the left operand has its own edges */
    { "x(?:^a&a)&..",       "{(x{(_a)&a})&([][])}", false },
    /* the derivation after the resolver: only the subject's `^` dies */
    { "^x|(?:^a&.)b$",      "(({(_a)&[]}b)$)", true },
    /* flattening */
    { "a&(?:b&~c)",         "{a&b&~c}", false },
    { "a&(?:~b&~c)&d",      "{a&~b&~c&d}", false },
    { "~b&a",               "{a&~b}", false },
};

/* The programs refused by row 8, with the anchor's offset. */
typedef struct { const char *pat; size_t at; } Some;
static const Some some[] = {
    { "(?:^a|b)+&..", 3 }, { "(?:a|)^b&..", 6 }, { "(?:a^|)^b&..", 7 }, { "a\\z\\n?&..", 1 },
    { "a$[\\nx]&..", 1 }, { "(?:^a){2}&aa", 3 }, { "a&(?:a$)*", 6 }, { "a?^b|(?:a?^b&.)", 10 },
};
static const char SOME[] = "this anchor is at the edge of the matched text on only some paths, which is not "
                           "supported inside '&'";

static char buf[4096];
static size_t len;
static void put(const char *s)
{
    len += (size_t)snprintf(buf + len, sizeof buf - len, "%s", s);
    if (len >= sizeof buf) len = sizeof buf - 1;
}

static void render(const Ast *a)
{
    char t[32];
    switch (a->k) {
    case A_CLASS:
        if (!a->u.cls.n) { put("!"); return; }
        if (a->u.cls.n > 1 || a->u.cls.iv[0].lo != a->u.cls.iv[0].hi) { put("[]"); return; }
        snprintf(t, sizeof t, "%c", a->u.cls.iv[0].lo == '\n' ? 'n' : (int)a->u.cls.iv[0].lo);
        put(t);
        return;
    case A_EMPTY: put("_"); return;
    case A_EOL:   put("$"); return;
    case A_CTX:   put(pcrec_ctx_class(a) == CTX_PIN_START ? "^" : "\\z"); return;
    case A_CAT: case A_ALT:
        put("("); render(a->l); if (a->k == A_ALT) put("|"); render(a->r); put(")");
        return;
    case A_REP:
        render(a->l);
        if (a->u.rep.rmin == 0 && a->u.rep.rmax < 0) put("*");
        else if (a->u.rep.rmin == 0 && a->u.rep.rmax == 1) put("?");
        else { snprintf(t, sizeof t, "{%d}", a->u.rep.rmin); put(t); }
        return;
    case A_BOOL:
        put("{"); render(a->l);
        PCREC_FILTER_EACH(f, a) { put(f->neg ? "&~" : "&"); render(f->body); }
        put("}");
        return;
    default: put("?"); return;
    }
}

static bool then_derive;
/* The derivation's place in the driver's hook list. */
static Ast *see(Ctx *cx, Ast *root)
{
    len = 0;
    buf[0] = 0;
    render(then_derive ? pcrec_derive_split_q(cx, root) : root);
    return root;
}

static double best;
/* The composer's place, before the driver's own call: times one resolution. */
static Ast *timed(Ctx *cx, Ast *root)
{
    struct timespec a, b;
    clock_gettime(CLOCK_MONOTONIC, &a);
    pcrec_span_tree(cx, root);
    clock_gettime(CLOCK_MONOTONIC, &b);
    const double t = (double)(b.tv_sec - a.tv_sec) * 1e6 + (double)(b.tv_nsec - a.tv_nsec) / 1e3;
    if (t < best) best = t;
    return root;
}

static int compile(const char *pat, PcrecComposeFn compose, PcrecComposeFn derive, pcrec_error *err)
{
    pcrec_options o;
    pcrec_output out;
    PcrecEmitIn in;
    pcrec_default_options(&o);
    o.features = "all,bool-ops";
    memset(&out, 0, sizeof out);
    memset(err, 0, sizeof *err);
    memset(&in, 0, sizeof in);
    in.derive = derive;
    int rc = pcrec_compile_driver(pat, &o, &out, err, NULL, NULL, compose, NULL, NULL, derive ? &in : NULL);
    if (rc == 0) pcrec_output_free(&out);
    return rc;
}

/* Microseconds, best of nine, for `depth` loops around 20,000 letters. */
static double nested(int depth)
{
    static char pat[32768];
    size_t n = 0;
    for (int i = 0; i < depth; i++) n += (size_t)sprintf(pat + n, "(?:");
    memset(pat + n, 'a', 20000);
    n += 20000;
    for (int i = 0; i < depth; i++) n += (size_t)sprintf(pat + n, "b)+");
    sprintf(pat + n, "&.*");
    best = 1e30;
    for (int i = 0; i < 9; i++) {
        pcrec_error err;
        compile(pat, timed, NULL, &err);
        if (strcmp(err.msg, "'&' is not built yet")) { printf("FAIL: resolver: depth %d: %s\n", depth, err.msg); return -1; }
    }
    return best;
}

int main(void)
{
    int bad = 0;
    for (size_t i = 0; i < sizeof cases / sizeof *cases; i++) {
        pcrec_error err;
        then_derive = cases[i].derive;
        snprintf(buf, sizeof buf, "(no tree)");
        const int rc = compile(cases[i].pat, NULL, see, &err);
        const bool ok = !strcmp(buf, cases[i].want) && rc != 0;
        if (!ok) bad++;
        printf("%s: resolver: %s%s -> %s\n", ok ? "PASS" : "FAIL", cases[i].pat, then_derive ? " (derived)" : "", buf);
        if (!ok) printf("      want: %s; compile: rc %d, %s\n", cases[i].want, rc, err.msg);
    }
    for (size_t i = 0; i < sizeof some / sizeof *some; i++) {
        pcrec_error err;
        const int rc = compile(some[i].pat, NULL, NULL, &err);
        const bool ok = rc != 0 && !strcmp(err.msg, SOME) && err.pos == some[i].at;
        if (!ok) bad++;
        printf("%s: resolver: %s -> row 8 at %zu\n", ok ? "PASS" : "FAIL", some[i].pat, some[i].at);
        if (!ok) printf("      got: %s at %zu\n", rc ? err.msg : "compiled", (size_t)err.pos);
    }
    const double few = nested(50), many = nested(250);
    const bool ok = few > 0 && many > 0 && many < 2.5 * few;
    if (!ok) bad++;
    printf("%s: resolver: 250 nested loops cost under 2.5 times 50\n", ok ? "PASS" : "FAIL");
    fprintf(stderr, "resolver: %.0f us at 50 loops, %.0f us at 250\n", few, many);
    return bad != 0;
}
