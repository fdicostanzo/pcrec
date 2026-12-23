/* tests/bool_ops/resolver_check.c -- [CHECKERS] U7b: what the anchor resolver (src/opt/span.c) leaves of a tree,
 * read where the driver's derivation hook runs, so the check covers the resolver AND its place in the hook list.
 *
 * Each case's expected text was
 * written from docs/design/checkers/span_row.md "Anchors" and the meaning of the pattern, not from a run. Rendering:
 * `_` empty (a quantified bare anchor stands beside a second one), `!` the empty class (never), `^` `$` `\A`-kin anchors as they stand, `{L&F&~G}` an exact span,
 * `(1:..)` capture group 1, `(>..)` an atomic group.
 *
 * WHY TREES. A wrong tree may still give the right answer on a short subject, so a case about what the parser or the
 * resolver BUILT compares the tree here.
 *
 * The record cases read `Ctx.span` and `Ctx.nbools` after the derivation has copied or dropped nodes, and let the
 * driver compile the derived tree.
 *
 * The cost cases COUNT, they do not time: run_bool_ops_tests.sh links a second build of span.c with
 * -fsanitize-coverage=trace-pc, which calls `__sanitizer_cov_trace_pc` once per basic block entered. One asks for
 * nested loops around one long body (a walk that asks a subtree again at every level is quadratic in the nesting),
 * one for dots under utf8 (a walk over a class's code points is a million steps a dot). */
#include <stdint.h>
#include <stdio.h>
#include <string.h>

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
    { "a&(?:b&(?:c&~d))",   "{a&b&c&~d}", false },   /* a chain in a chain in a chain */
    { "~b&a",               "{a&~b}", false },
    /* two anchors on one edge: the second's empty text counts, the rewrite of it does not (it reads the summary first) */
    { "a$\\Z&a",             "{((a_)_)&a}", false },
    { "\\A^a&a",             "{((__)a)&a}", false },
    /* an anchor inside a capture group, an atomic group */
    { "(^a)&.",             "{(1:(_a))&[]}", false },
    { "(?>^a)&.",           "{(>(_a))&[]}", false },
    /* a chain longer than the parser's first array */
    { "a&b&c&d&e&f",        "{a&b&c&d&e&f}", false },
    { "a&~b&(?:c&d&~e)&f&g&h", "{a&~b&c&d&~e&f&g&h}", false },
    /* a flag written in an operand lasts to the end of the group, past the `|` (H3) */
    { "a&(?i)b|c",          "({a&[]}|[])", false },
    { "a&b|c",              "({a&b}|c)", false },
};

/* The record after the derivation: how many `&` the derived tree holds, the offset of the earliest (`count` 0: none),
 * and whether the driver then refuses it (a later part with no `&` left is an ordinary program). */
typedef struct { const char *pat; int count; size_t at; } Rec;
static const Rec recs[] = {
    { "^(?:a&.)|b$", 0, 0 },              /* dropped with its arm */
    { "^a(?:b&.)|b$", 0, 0 },
    { "^x|(?:^a&.)b$", 1, 8 },            /* kept, in a rebuilt concatenation */
    { "^x|(?:(?:cd&..)b&...)", 2, 11 },   /* one inside the left operand of another; both nodes are copies */
    { "^(?:a&.)|c(?:d&.)$", 1, 14 },      /* the earliest is dropped, a later one stays */
};

/* The programs refused by row 8, with the anchor's offset. */
typedef struct { const char *pat; size_t at; } Some;
static const Some some[] = {
    { "(?:^a|b)+&..", 3 }, { "(?:a|)^b&..", 6 }, { "(?:a^|)^b&..", 7 }, { "a\\z\\n?&..", 1 },
    { "a$[\\nx]&..", 1 }, { "a$\\n{1,2}&...", 1 }, { "(?:^a){2}&aa", 3 }, { "a&(?:a$)*", 6 }, { "a?^b|(?:a?^b&.)", 10 },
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
    case A_CAP:
        snprintf(t, sizeof t, "(%d:", a->u.cap.no);
        put(t); render(a->l); put(")");
        return;
    case A_ATOMIC: put("(>"); render(a->l); put(")"); return;
    case A_BOOL:
        put("{"); render(a->l);
        PCREC_FILTER_EACH(f, a) { put(f->neg ? "&~" : "&"); render(f->body); }
        put("}");
        return;
    default: put("?"); return;
    }
}

static bool then_derive;
/* The derivation's place in the driver's hook list. The driver goes on with the tree it returns. */
static Ast *see(Ctx *cx, Ast *root)
{
    len = 0;
    buf[0] = 0;
    if (then_derive) root = pcrec_derive_split_q(cx, root);
    render(root);
    return root;
}

typedef struct { const Ast *want; int n; bool in; size_t first; } Held;
static Held held;
static bool rec_any;      /* the compile kept a span; its place. Copied: the record dies with the compile */
static size_t rec_at;
static int rec_n;
static void hold(void *ud, const Ast *a)
{
    Held *h = ud;
    if (a->k != A_BOOL) return;
    if (!h->n++ || a->reg_at < h->first) h->first = a->reg_at;
    h->in |= a == h->want;
}
/* Derives, then sets the record beside what a walk of the derived tree finds. */
static Ast *see_record(Ctx *cx, Ast *root)
{
    root = pcrec_derive_split_q(cx, root);
    rec_any = cx->span != NULL;
    rec_at = cx->span ? cx->span->reg_at : 0;
    rec_n = cx->nbools;
    held = (Held){ .want = cx->span };
    pcrec_ast_visit(root, hold, &held);
    return root;
}

/* Basic blocks of span.c entered while `counting`. */
static uint64_t blocks;
static bool counting;
void __sanitizer_cov_trace_pc(void);
void __sanitizer_cov_trace_pc(void) { if (counting) blocks++; }

/* The composer's place, before the driver's own call: counts one resolution. */
static Ast *counted(Ctx *cx, Ast *root)
{
    blocks = 0;
    counting = true;
    pcrec_span_tree(cx, root);
    counting = false;
    return root;
}

static int encoding;
static int compile(const char *pat, PcrecComposeFn compose, PcrecComposeFn derive, pcrec_error *err)
{
    pcrec_options o;
    pcrec_output out;
    PcrecEmitIn in;
    pcrec_default_options(&o);
    o.features = "all,bool-ops";
    o.encoding = encoding;
    memset(&out, 0, sizeof out);
    memset(err, 0, sizeof *err);
    memset(&in, 0, sizeof in);
    in.derive = derive;
    int rc = pcrec_compile_driver(pat, &o, &out, err, NULL, NULL, compose, NULL, NULL, derive ? &in : NULL);
    if (rc == 0) pcrec_output_free(&out);
    return rc;
}

#define COUNTED "resolver_check: counted"
/* Ends the compile behind the resolver: what follows is not counted, and is long on these patterns. */
static Ast *stop(Ctx *cx, Ast *root)
{
    (void)root;
    pcrec_ctx_fail(cx, 0, COUNTED);
}

static uint64_t cost(const char *pat)
{
    pcrec_error err;
    blocks = 0;
    compile(pat, counted, stop, &err);
    if (!strcmp(err.msg, COUNTED) && blocks) return blocks;
    printf("FAIL: resolver: cost of %.20s: %s, %llu blocks\n", pat, err.msg, (unsigned long long)blocks);
    return 0;
}

/* `n` dots as a filter, in encoding `enc`. */
static uint64_t dots(int n, int enc)
{
    static char pat[1024];
    strcpy(pat, "a&");
    memset(pat + 2, '.', (size_t)n);
    pat[2 + n] = 0;
    encoding = enc;
    const uint64_t c = cost(pat);
    encoding = PCREC_ENC_BYTE;
    return c;
}

/* `depth` loops around 20,000 letters. */
static uint64_t nested(int depth)
{
    static char pat[32768];
    size_t n = 0;
    for (int i = 0; i < depth; i++) n += (size_t)sprintf(pat + n, "(?:");
    memset(pat + n, 'a', 20000);
    n += 20000;
    for (int i = 0; i < depth; i++) n += (size_t)sprintf(pat + n, "b)+");
    sprintf(pat + n, "&.*");
    return cost(pat);
}

int main(void)
{
    int bad = 0;
    for (size_t i = 0; i < sizeof cases / sizeof *cases; i++) {
        pcrec_error err;
        then_derive = cases[i].derive;
        snprintf(buf, sizeof buf, "(no tree)");
        const int rc = compile(cases[i].pat, NULL, see, &err);
        const bool ok = !strcmp(buf, cases[i].want) && (rc == 0 || !strstr(err.msg, "internal error"));
        if (!ok) bad++;
        printf("%s: resolver: %s%s -> %s\n", ok ? "PASS" : "FAIL", cases[i].pat, then_derive ? " (derived)" : "", buf);
        if (!ok) printf("      want: %s; compile: rc %d, %s\n", cases[i].want, rc, rc ? err.msg : "compiled");
    }
    for (size_t i = 0; i < sizeof some / sizeof *some; i++) {
        pcrec_error err;
        const int rc = compile(some[i].pat, NULL, NULL, &err);
        const bool ok = rc != 0 && !strcmp(err.msg, SOME) && err.pos == some[i].at;
        if (!ok) bad++;
        printf("%s: resolver: %s -> row 8 at %zu\n", ok ? "PASS" : "FAIL", some[i].pat, some[i].at);
        if (!ok) printf("      got: %s at %zu\n", rc ? err.msg : "compiled", (size_t)err.pos);
    }
    for (size_t i = 0; i < sizeof recs / sizeof *recs; i++) {
        const Rec *r = &recs[i];
        pcrec_error err;
        held = (Held){ .n = -1 };
        const int rc = compile(r->pat, NULL, see_record, &err);
        const bool ok = held.n == r->count && rec_n == r->count && (r->count ? held.in : !rec_any) &&
                        (!r->count || (rec_at == r->at && held.first == r->at)) &&
                        rc == 0;
        if (!ok) bad++;
        printf("%s: resolver: record after the derivation of %s: %d\n", ok ? "PASS" : "FAIL", r->pat, r->count);
        if (!ok) printf("      got: the tree holds %d, nbools %d, span %s; rc %d, %s\n", held.n, rec_n,
                        !rec_any ? "none" : held.in ? "in the tree" : "NOT in the tree", rc, rc ? err.msg : "compiled");
    }
    const uint64_t few = nested(50), many = nested(250);
    const bool lin = few && many && many < few + few / 4;
    if (!lin) bad++;
    printf("%s: resolver: 250 nested loops cost under 1.25 times 50\n", lin ? "PASS" : "FAIL");
    if (!lin) printf("      got: %llu blocks at 50, %llu at 250\n", (unsigned long long)few, (unsigned long long)many);
    const uint64_t byte = dots(100, PCREC_ENC_BYTE), utf8 = dots(100, PCREC_ENC_UTF8), utf8x4 = dots(400, PCREC_ENC_UTF8);
    const bool wide = byte && utf8 && utf8x4 && utf8 < 2 * byte && utf8x4 < 5 * utf8;
    if (!wide) bad++;
    printf("%s: resolver: 100 dots cost under twice as much in utf8 as in byte, 400 under 5 times 100\n", wide ? "PASS" : "FAIL");
    if (!wide) printf("      got: %llu blocks in byte, %llu in utf8, %llu for 400\n", (unsigned long long)byte,
                      (unsigned long long)utf8, (unsigned long long)utf8x4);
    fprintf(stderr, "resolver: blocks: 50 loops %llu, 250 loops %llu; 100 dots byte %llu, utf8 %llu, 400 dots utf8 %llu\n",
            (unsigned long long)few, (unsigned long long)many, (unsigned long long)byte, (unsigned long long)utf8,
            (unsigned long long)utf8x4);
    return bad != 0;
}
