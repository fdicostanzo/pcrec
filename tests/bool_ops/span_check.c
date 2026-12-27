/* tests/bool_ops/span_check.c -- [CHECKERS] U7c: the machines of `A & B` and `A & ~B` against two independent answers.
 *
 * It builds the machines in process, every one of a program and none of the emitter's choices: the driver's derivation
 * hook receives the tree the parser and the anchor resolver made, runs the driver's own later passes on it, builds what
 * the driver would build and runs it over the subjects (tests/core/product_sim.h). Each program is then compiled without
 * the hook and must compile.
 *
 *   span_check answers FILE   a file of span_answers.py: every program and subject, WHOLE (asked as `(?:P)\z`), SEARCHED
 *                             and FIND-ALL. Prints one COUNT line. The expectation is libpcre2's and the Python
 *                             definition's, never pcrec's.
 *   span_check named          the lines printed in docs/design/checkers/span_row.md "Semantics", and its named cells.
 *   span_check pins           states built and minimized, per direction; what the payload edits of a search build walk and
 *                             remember; the checker entries of one node; a filter body that was not lowered exactly is
 *                             refused by name; an ERASE record says it erased.
 *
 * Machines, for a program with no `^` or `\G` outside its spans: the search, the reverse, match-here and the find-all
 * retry. Match-here is asked at every start up to the match. For the rest: the attempt machine and its retry, from
 * every start. A program whose `^` is on only some paths is built twice, for the one-pass search it gets and, under
 * PCREC_NO_ONE_PASS_CARET, for the attempt machine: `one_pass` counts those, and `attempt` counts them too. On a program whose only checkers are spans, each machine must read unprimed, with no accept distance and
 * no resolve phase.
 *
 * It cannot see anything emitted (emit_check.c does), nor text longer than span_answers.py's subjects. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "core/internal.h"
#include "opt/scan_choice.h"
#include "../core/product_sim.h"

#define ROW8  "this anchor is at the edge of the matched text on only some paths, which is not supported inside '&'"
#define DONE  "span_check: machines read"
#define COMPILED "compiled"

enum { MAX_SUBJ = 256, MAX_LEN = 64, MAX_ANS = 256 };

/* ---- one program's machines ---------------------------------------------- */

typedef struct {
    bool attempt;            /* `^` or `\G` outside a span: the attempt machine */
    bool moved;              /* ... unless the one-pass search took it */
    bool gst;                /* ... a `\G` */
    bool span_only;          /* no checker but spans' */
    Nfa  fn, rn;
    Dfa  fd, rd, ad, ne;     /* search (or attempt), reverse, match-here, retry */
} Machines;
static Machines M;

static void machines_free(void)
{
    free(M.fn.st); free(M.rn.st);
    Dfa *ds[] = { &M.fd, &M.rd, &M.ad, &M.ne };
    for (size_t i = 0; i < sizeof ds / sizeof ds[0]; i++) { free(ds[i]->st); free(ds[i]->tab); }
    memset(&M, 0, sizeof M);
}

static char why[256];        /* the first thing wrong with the program in hand */
#define WRONG(...) do { if (!why[0]) snprintf(why, sizeof why, __VA_ARGS__); } while (0)

/* The checker entries of every span of `nfa`, read off the list: one per filter, consecutive and in filter order, each
 * with its own body, a span's side and its filter's polarity; START and TEST name the first, and stand in equal number. */
static void entries_check(const Nfa *nfa)
{
    int starts = 0, tests = 0;
    for (int i = 0; i < nfa->n; i++) {
        if (nfa->st[i].k != N_CHK || nfa->st[i].role == CHK_CROSS) continue;
        *(nfa->st[i].role == CHK_START ? &starts : &tests) += 1;
        const int c = nfa->st[i].chk;
        const AstSpan *sp = nfa->chks[c].owner->u.span;
        if (nfa->chks[c].owner->k != A_BOOL || c + sp->n > nfa->nchk) { WRONG("entries: node %d names no span", i); return; }
        for (int f = 0; f < sp->n; f++) {
            const PcrecChk *e = &nfa->chks[c + f];
            if (e->owner != nfa->chks[c].owner || e->operand != f || e->body != sp->f[f].body ||
                e->side != CHK_SPAN || e->pol != (sp->f[f].neg ? CHK_HOLDS_OUT : CHK_HOLDS_IN))
                WRONG("entries: filter %d of %d is not entry %d", f, sp->n, c + f);
        }
    }
    if (starts != tests) WRONG("entries: %d START nodes, %d TEST nodes", starts, tests);
}

/* A span-only machine is an ordinary one: no priming table, no accept distance, no resolve phase. */
static void plain_check(const char *name, const Nfa *nfa, const Dfa *d)
{
    if (nfa->prime || pcrec_dfa_primed(d)) WRONG("facts: the %s machine of a span-only program is primed", name);
    if (d->facts.dist_accepts) WRONG("facts: the %s machine of a span-only program has accept distances", name);
    if (pcrec_dfa_resolves(d)) WRONG("facts: the %s machine of a span-only program has a resolve phase", name);
}

/* The driver's passes between its tree hooks and its machine builds, in its order (src/core/compile.c). */
static Ast *lowered(Ctx *cx, Ast *root)
{
    machines_free();         /* a state limit makes the driver try again: the last attempt's lists are gone */
    root = pcrec_altcls(cx, root);
    root = pcrec_discharge_atomic(cx, root);
    pcrec_span_verify(cx, root);
    pcrec_callgraph_build(cx, root);
    pcrec_facts_seal_e1(cx, root);
    pcrec_postresolve(cx, root);
    return pcrec_lower_enc(cx, root);
}

static void build_all(Ctx *cx, Ast *root)
{
    pcrec_build_nfa(cx, root, &M.fn, false, false, &pcrec_nfa_lower_product, false);
    entries_check(&M.fn);
    if (M.fn.erased) WRONG("the program's NFA erased a construct (%#x)", (unsigned)M.fn.erased);
    M.span_only = true;
    int spans = 0;
    for (int c = 0; c < M.fn.nchk; c++) {
        if (M.fn.chks[c].side != CHK_SPAN) M.span_only = false;
        else spans++;
    }
    if (spans == 0) WRONG("no span entry was made");
    for (int i = 0; i < M.fn.n; i++) M.gst |= M.fn.st[i].k == N_GSTART;
    const PcrecScanAsk scan_ask = pcrec_scan_ask_nfa(cx, root, &M.fn);
    const PcrecScanRow *const scan = pcrec_scan_choice(&scan_ask).takes;
    M.attempt = scan->scan == PCREC_ENG_ATTEMPT;
    M.moved = M.fn.lower.present = scan->present;      /* as the driver's fork does; the reverse NFA below */
    M.ne.notempty = true;
    if (M.attempt) {
        pcrec_build_min_dfa(cx, &pcrec_bs_attempt, &M.fn, &M.fd, M.fn.start);
        pcrec_build_min_dfa(cx, &pcrec_bs_retry, &M.fn, &M.ne, M.fn.anch_start);
    } else {
        pcrec_nfa_wrap_unanchored(cx, &M.fn, PCREC_WRAP_GATE_COMPILE);
        pcrec_build_nfa(cx, root, &M.rn, true, false, &pcrec_nfa_lower_product, false);
        M.rn.lower.present = scan->present;
        entries_check(&M.rn);
        pcrec_build_min_dfa(cx, &pcrec_bs_search, &M.fn, &M.fd, M.fn.start);
        pcrec_build_min_dfa(cx, &pcrec_bs_reverse, &M.rn, &M.rd, M.rn.start);
        pcrec_build_min_dfa(cx, &pcrec_bs_match_here, &M.fn, &M.ad, M.fn.anch_start);
        pcrec_build_min_dfa(cx, &pcrec_bs_retry, &M.fn, &M.ne, M.fn.anch_start);
        pcrec_scanedge_dfa(cx, &M.fd, false, true);
        pcrec_scanedge_dfa(cx, &M.rd, false, false);
        pcrec_scanedge_dfa(cx, &M.ad, false, true);
        pcrec_scanedge_dfa(cx, &M.ne, false, true);
    }
    if (M.ad.overflowed || M.ne.overflowed) WRONG("an optional machine declined");
    if (!M.span_only) return;
    plain_check(M.attempt ? "attempt" : "search", &M.fn, &M.fd);
    plain_check("retry", &M.fn, &M.ne);
    if (M.attempt) return;
    plain_check("match-here", &M.fn, &M.ad);
    plain_check("reverse", &M.rn, &M.rd);
}

/* ---- their answers -------------------------------------------------------- */

static bool utf8;            /* starts are character boundaries */

/* Machine `d`'s end from start `i` of a search that began at `from`, or -1. */
static int end_at(Ctx *cx, const Dfa *d, const uint8_t *s, int n, int i, int from)
{
    long junk = 0;
    const int row = M.gst ? 0 : prime_row(M.fn.prime, s, n, i, false);
    return fwd_end_from(d, fwd_seed(cx, d, s, i, row, M.gst && i == from), s, n, i, &junk);
}

/* The leftmost match from `from`: its start, or -1, and its end. */
static int search_at(Ctx *cx, const uint8_t *s, int n, int from, int *end)
{
    if (M.attempt) {
        for (int i = from; i <= n; i++) {
            if (utf8 && i < n && (s[i] & 0xC0) == 0x80) continue;
            if ((*end = end_at(cx, &M.fd, s, n, i, from)) >= 0) return i;
        }
        return -1;
    }
    long junk = 0;
    *end = end_at(cx, &M.fd, s, n, from, from);
    const int st = *end < 0 ? -1
        : rev_start_from(cx, &M.rd, s, n, *end, *end < n ? prime_row(M.rn.prime, s, n, *end, true) : 0, from, &junk);
    /* match-here agrees: nothing at any start before the match, this end at it */
    for (int i = from; i <= (st < 0 ? n : st); i++) {
        if (utf8 && i < n && (s[i] & 0xC0) == 0x80) continue;
        const int h = end_at(cx, &M.ad, s, n, i, from);
        if (h != (i == st ? *end : -1)) WRONG("match-here at %d ends at %d, the search found (%d,%d)", i, h, st, *end);
    }
    return st;
}

/* `s`'s SEARCHED and FIND-ALL as the answer file spells them. */
static void answer(Ctx *cx, const uint8_t *s, int n, char *out, size_t cap)
{
    int e = -1, b = search_at(cx, s, n, 0, &e);
    size_t len = b < 0 ? (size_t)snprintf(out, cap, "-:") : (size_t)snprintf(out, cap, "%d,%d:", b, e);
    const size_t head = len;
    bool retry = false;
    for (int from = 0; from <= n && len < cap; ) {
        if (retry) { b = from; e = end_at(cx, &M.ne, s, n, from, from); }
        else b = search_at(cx, s, n, from, &e);
        if (e < 0 || b < 0) {
            if (!retry) break;
            retry = false;
            do from++; while (utf8 && from < n && (s[from] & 0xC0) == 0x80);
            continue;
        }
        len += (size_t)snprintf(out + len, cap - len, "%s%d,%d", len == head ? "" : ";", b, e);
        retry = b == e;
        from = e;
    }
    if (len == head) snprintf(out + len, cap - len, "-");
}

/* ---- the driver ------------------------------------------------------------ */

static int nsubj;
static uint8_t subj[MAX_SUBJ][MAX_LEN];
static int slen[MAX_SUBJ];
static bool whole[MAX_SUBJ];                 /* what the machines answered */
static char ans[MAX_SUBJ][MAX_ANS];

static bool was_attempt, was_span_only, was_moved;
static bool denied;                          /* compile under PCREC_NO_ONE_PASS_CARET */

static Ast *hook_search(Ctx *cx, Ast *root)
{
    build_all(cx, lowered(cx, root));
    was_attempt = M.attempt;
    was_span_only = M.span_only;
    was_moved |= M.moved;
    for (int i = 0; i < nsubj; i++) answer(cx, subj[i], slen[i], ans[i], sizeof ans[i]);
    pcrec_ctx_fail(cx, 0, DONE);
}

/* `(?:P)\z`, asked where the subject begins. */
static Ast *hook_whole(Ctx *cx, Ast *root)
{
    build_all(cx, lowered(cx, root));
    was_moved |= M.moved;
    for (int i = 0; i < nsubj; i++)
        whole[i] = end_at(cx, M.attempt ? &M.fd : &M.ad, subj[i], slen[i], 0, 0) == slen[i];
    pcrec_ctx_fail(cx, 0, DONE);
}

static const char *encoding_name = "byte";

/* Compiles `pat` with the package on and returns COMPILED or the refusal's text. */
static const char *compile(const char *pat, PcrecComposeFn derive)
{
    static pcrec_error err;
    pcrec_options o;
    pcrec_output out;
    PcrecEmitIn in;
    pcrec_default_options(&o);
    o.features = "all,bool-ops";
    if (denied) o.flags |= PCREC_NO_ONE_PASS_CARET;
    o.encoding = !strcmp(encoding_name, "utf8") ? PCREC_ENC_UTF8 : PCREC_ENC_BYTE;
    utf8 = o.encoding == PCREC_ENC_UTF8;
    memset(&out, 0, sizeof out);
    memset(&err, 0, sizeof err);
    memset(&in, 0, sizeof in);
    in.derive = derive;
    int rc = pcrec_compile_driver(pat, &o, &out, &err, NULL, NULL, NULL, NULL, NULL, derive ? &in : NULL);
    if (rc == 0) { pcrec_output_free(&out); return COMPILED; }
    return err.msg;
}

enum { LINE_CAP = 8192 };   /* the longest answers line, so the longest pattern */

/* Fills `whole` and `ans` for `pat` from the machines; false where a build stopped, `why` saying how. */
static bool run_arm(const char *pat)
{
    static char wp[LINE_CAP + 8];
    const char *msg = compile(pat, hook_search);
    machines_free();
    if (strcmp(msg, DONE)) { WRONG("%s", msg); return false; }
    snprintf(wp, sizeof wp, "(?:%s)\\z", pat);
    msg = compile(wp, hook_whole);
    machines_free();
    if (strcmp(msg, DONE)) { WRONG("(?:P)\\z: %s", msg); return false; }
    msg = compile(pat, NULL);
    if (strcmp(msg, COMPILED)) WRONG("without the hook: %s", msg);
    return true;
}

/* `run_arm`, and once more under the switch where the one-pass search took the program: the same answers, or wrong. */
static bool run_machines(const char *pat)
{
    static bool whole1[MAX_SUBJ];
    static char ans1[MAX_SUBJ][MAX_ANS];
    was_moved = denied = false;
    if (!run_arm(pat)) return false;
    if (!was_moved) return true;
    memcpy(whole1, whole, sizeof whole);
    memcpy(ans1, ans, sizeof ans);
    denied = true;
    const bool ran = run_arm(pat);
    denied = false;
    if (!ran) return false;
    for (int i = 0; i < nsubj; i++)
        if (whole1[i] != whole[i] || strcmp(ans1[i], ans[i]))
            WRONG("subject %d: one pass %d:%.60s, under the switch %d:%.60s", i, (int)whole1[i], ans1[i], (int)whole[i], ans[i]);
    return true;
}

/* Copies `t` to `s`, `\n` read as a newline; returns the length. */
static int unescape(uint8_t *s, const char *t)
{
    int n = 0;
    for (; *t && n < MAX_LEN; t++)
        if (t[0] == '\\' && t[1] == 'n') { s[n++] = '\n'; t++; }
        else s[n++] = (uint8_t)*t;
    return n;
}

/* ---- answers ---------------------------------------------------------------- */

static int answers(const char *path)
{
    long programs = 0, refused = 0, cases = 0, matches = 0, wrong = 0, attempt = 0, one_pass = 0, span_only = 0;
    static char line[LINE_CAP], pat[LINE_CAP];
    FILE *f = fopen(path, "r");
    if (!f) { perror(path); return 2; }
    int at = -1;                             /* the next subject of the program in hand; -1 none */
    bool ran = false;
    while (fgets(line, sizeof line, f)) {
        line[strcspn(line, "\n")] = 0;
        if (line[0] == 'U' && line[1] == '\t') {
            if (nsubj == MAX_SUBJ) { fprintf(stderr, "span_check: too many subjects\n"); return 2; }
            slen[nsubj] = unescape(subj[nsubj], line + 2);
            nsubj++;
            continue;
        }
        if (line[0] == 'P' && line[1] == '\t') {
            if (at >= 0 && at != nsubj) { fprintf(stderr, "span_check: %s: %d of %d answers\n", pat, at, nsubj); return 2; }
            char *enc = line + 2, *p = strchr(enc, '\t'), *r = p ? strchr(p + 1, '\t') : NULL;
            if (!r) { fprintf(stderr, "span_check: bad line: %s\n", line); return 2; }
            *p++ = 0; *r++ = 0;
            encoding_name = !strcmp(enc, "utf8") ? "utf8" : "byte";
            strcpy(pat, p);
            programs++;
            why[0] = 0;
            at = r[0] == 'R' ? -1 : 0;
            if (at < 0) {
                const char *msg = compile(pat, NULL);
                refused++;
                if (strcmp(msg, ROW8)) { wrong++; fprintf(stderr, "WRONG %s: should be refused as row 8: %s\n", pat, msg); }
                continue;
            }
            ran = run_machines(pat);
            attempt += was_attempt;
            one_pass += was_moved;
            span_only += was_span_only;
            if (why[0]) { wrong++; fprintf(stderr, "WRONG %s: %s\n", pat, why); }
            continue;
        }
        if (at < 0 || at >= nsubj || (line[0] != '0' && line[0] != '1') || line[1] != ':') {
            fprintf(stderr, "span_check: bad line: %s\n", line);
            return 2;
        }
        cases++;
        matches += line[2] != '-';
        if (!ran || whole[at] != (line[0] == '1') || strcmp(ans[at], line + 2)) {
            if (wrong++ < 20)
                fprintf(stderr, "WRONG %s on \"%.*s\": %s %d:%s, want %s\n", pat, slen[at], (const char *)subj[at],
                        ran ? "got" : "did not run", (int)whole[at], ran ? ans[at] : "", line);
        }
        at++;
    }
    fclose(f);
    if (at >= 0 && at != nsubj) { fprintf(stderr, "span_check: %s: %d of %d answers\n", pat, at, nsubj); return 2; }
    printf("COUNT programs=%ld refused=%ld cases=%ld matches=%ld attempt=%ld one_pass=%ld span_only=%ld wrong=%ld\n",
           programs, refused, cases, matches, attempt, one_pass, span_only, wrong);
    return wrong != 0;
}

/* ---- the named cells ---------------------------------------------------------- */

/* The design's printed lines ("Semantics", "Named cells"), in the package's spelling. `whole` '-' : not printed there. */
static const struct { const char *pat, *subject; char whole; const char *want; } named[] = {
    { "a+&(?:aa)*",                 "aaaaa",      '0', "0,4:0,4" },
    { "a+?&(?:aa)*",                "aaaaa",      '0', "0,2:0,2;2,4" },
    { "(?:a|ab|abb)&~a",            "abb",        '1', "0,2:0,2" },
    { ".*&b.*",                     "ab",         '0', "1,2:1,2" },
    { "a*&~a",                      "ab",         '0', "0,0:0,0;1,1;2,2" },
    { "(?:a*|b){0,2}&~(?:)",        "ba",         '1', "0,1:0,1;1,2" },
    { "(?:^a|b)&.",                 "b",          '1', "0,1:0,1" },
    { "(?:^a&.)+",                  "aa",         '1', "0,2:0,2" },
    { "(?:(?:^a|b)&.)b",            "bb",         '1', "0,2:0,2" },
    { "(?:(?:(?:^a|b)&.)b)+&.+",    "abab",       '1', "0,4:0,4" },
    { "x(?:a$&a)y",                 "xay",        '1', "0,3:0,3" },
    { "\\d+&^\\d$",                 "a12 1",      '0', "1,2:1,2;2,3;4,5" },
    { "\\d+&~7\\d*",                "7 12 77 37", '0', "2,4:2,4;8,10" },
    { "(?<=ab)c(?:^x&x)",           "abcx",       '0', "2,4:2,4" },
    { "^x|(?:^a&.)b$",              "cab",        '0', "1,3:1,3" },
    /* Not the design's: cells a sabotage row needs, kept here because no stride drops them. The answers are
     * span_answers.py's two oracles'. A lookahead pending when the loop comes round to START, above its member; one
     * pending on each side of it (r300 F3); two filters on one node. */
    { "(?:(?:[ab]&(?:[ab])+)(?!ba))+",                "aba",  '0', "1,3:1,3" },
    { "(?=[ab]{1,3}c)(?:(?:[ab]&[ab])(?!ba))+c",      "abac", '0', "1,4:1,4" },
    { "(?=[ab]{1,3}c)(?:(?:[ab]&~c)(?!ba))+c",        "abac", '0', "1,4:1,4" },
    { "[ab]+&a.*&~.*b",                               "aab",  '0', "0,2:0,2" },
};

static int named_cells(void)
{
    int bad = 0;
    nsubj = 1;
    for (size_t i = 0; i < sizeof named / sizeof *named; i++) {
        why[0] = 0;
        slen[0] = unescape(subj[0], named[i].subject);
        const bool ok = run_machines(named[i].pat) && !why[0] && whole[0] == (named[i].whole == '1') &&
                        !strcmp(ans[0], named[i].want);
        printf("%s: named: %s on %s: %d:%s %s\n", ok ? "PASS" : "FAIL", named[i].pat, named[i].subject, (int)whole[0], ans[0], why);
        bad += !ok;
    }
    return bad != 0;
}

/* ---- the state pins, the entry list, an inexact filter ---------------------------- */

typedef struct { const char *pat; int built[3], min[3]; } Pin;   /* search, reverse, match-here */
static const Pin pins[] = {              /* 0: not in the design, not compared */
    { "(?:a+&(?:aa)*)b", { 5, 4, 4 }, { 4, 4, 4 } },
    { "a+&~a",           { 3, 3, 3 }, { 3, 3, 3 } },
    /* the end-of-subject row: 10/8 without it, the answers the same */
    { "(?:[ab]+&~.*ab)\\z", { 15, 0, 7 }, { 4, 0, 0 } },
    /* an `&` member whose checker dies while the left operand goes on ends the thread: 3/3 if it stays (r300 F4) */
    { "a+&a",            { 2, 2, 2 }, { 2, 2, 2 } },
    /* one lookahead pending twice in the same state is one member (r300 F8) */
    { "(?:(?:[ab]{1,2}&~bb)(?!b{1,2}[bc][ab]))+", { 25, 14, 22 }, { 20, 6, 17 } },
};
static int got_built[3], got_min[3];

static Ast *hook_pins(Ctx *cx, Ast *root)
{
    root = lowered(cx, root);
    pcrec_build_nfa(cx, root, &M.fn, false, false, &pcrec_nfa_lower_product, false);
    pcrec_nfa_wrap_unanchored(cx, &M.fn, PCREC_WRAP_GATE_COMPILE);
    pcrec_build_nfa(cx, root, &M.rn, true, false, &pcrec_nfa_lower_product, false);
    /* each minimized build first: it builds the checkers */
    const struct { const PcrecBuildSite *site; Nfa *nfa; int root; bool prune, reverse; } b[3] = {
        { &pcrec_bs_search,     &M.fn, M.fn.start,      true,  false },
        { &pcrec_bs_reverse,    &M.rn, M.rn.start,      false, true  },
        { &pcrec_bs_match_here, &M.fn, M.fn.anch_start, true,  false },
    };
    Dfa *min[3] = { &M.fd, &M.rd, &M.ad };
    for (int i = 0; i < 3; i++) {
        pcrec_build_min_dfa(cx, b[i].site, b[i].nfa, min[i], b[i].root);
        got_min[i] = min[i]->n;
        free(M.ne.st); free(M.ne.tab);
        memset(&M.ne, 0, sizeof M.ne);
        pcrec_build_dfa(cx, b[i].nfa, &M.ne, b[i].prune, b[i].reverse, PCREC_MAX_DFA_STATES_TABLE,
                        PCREC_MAX_TABLE_ENTRIES, b[i].root, false);
        got_built[i] = M.ne.n;
    }
    pcrec_ctx_fail(cx, 0, DONE);
}

/* What the payload edits of a program's search build walk, put in one by one and remember (`Ctx.pay_cells`, `pay_inserts`,
 * `pay_kept`): the pattern is `head`, `unit` k times (each `###` the next three letters), `tail`. The first two are r300's
 * F2 at two repeats and the third its F1: without the memo they walk k * r * r members, with it the repeat does not count;
 * a START that puts back the members above its own one at a time inserts more. The fourth repeats no edit; unbounded it
 * would keep 48,055. The last is r305's B7F-1: payloads are most of what it holds, and its memo grows with them. */
typedef struct { const char *head, *unit, *tail; int k; long long cells, inserts; int kept; } EditPin;
static const EditPin edits[] = {
    { "(?:a?",  "&a*",     "){100}",              200, 800, 400, 3 },
    { "(?:a?",  "&a*",     "){200}",              200, 800, 400, 3 },
    { "(?:",    "(?!aab)", "a?){50}",             40,  19100, 840, 313 },
    { "(?:a(?=", "a{1,160}b", "))*",              1,   2860166, 721602, 32768 },
    { "(?:",    "(?!###)", "[a-z]?){40}",         160, 12474406, 181356, 75631 },
};
static long long got_cells, got_inserts;
static int got_kept;

static Ast *hook_edits(Ctx *cx, Ast *root)
{
    root = lowered(cx, root);
    pcrec_build_nfa(cx, root, &M.fn, false, false, &pcrec_nfa_lower_product, false);
    pcrec_nfa_wrap_unanchored(cx, &M.fn, PCREC_WRAP_GATE_COMPILE);
    const long long before = cx->pay_cells, before_ins = cx->pay_inserts;
    pcrec_build_min_dfa(cx, &pcrec_bs_search, &M.fn, &M.fd, M.fn.start);
    got_cells = cx->pay_cells - before;
    got_inserts = cx->pay_inserts - before_ins;
    got_kept = cx->pay_kept;
    pcrec_ctx_fail(cx, 0, DONE);
}

/* The entry list of two nodes with three filters and one, inside a counted loop (so each is lowered twice and must
 * reuse its entries), in both directions. */
static Ast *hook_entries(Ctx *cx, Ast *root)
{
    root = lowered(cx, root);
    for (int rev = 0; rev < 2; rev++) {
        Nfa *n = rev ? &M.rn : &M.fn;
        pcrec_build_nfa(cx, root, n, rev, false, &pcrec_nfa_lower_product, false);
        entries_check(n);
        if (n->nchk != 4) WRONG("entries: %d for four filters", n->nchk);
    }
    pcrec_ctx_fail(cx, 0, DONE);
}

/* An ERASE record (the end-marked and landmark builds', a prefilter's) keeps the left operand alone and says so, which
 * is what makes those builds decline. */
static Ast *hook_erase(Ctx *cx, Ast *root)
{
    root = lowered(cx, root);
    pcrec_build_nfa(cx, root, &M.fn, false, false, &pcrec_nfa_lower_erase, false);
    if (M.fn.nchk || !M.fn.erased) WRONG("%d checker entries, erased %#x", M.fn.nchk, (unsigned)M.fn.erased);
    pcrec_ctx_fail(cx, 0, DONE);
}

/* `(?:F&x)(?>a|ab)`: the atomic group is put in place of the filter `x`, where no parse or tree check has seen it. */
static Ast *hook_inexact(Ctx *cx, Ast *root)
{
    root = lowered(cx, root);
    if (root->k != A_CAT || root->l->k != A_BOOL || root->r->k != A_ATOMIC) pcrec_ctx_fail(cx, 0, "the tree is not the expected one");
    root->l->u.span->f[0].body = root->r;
    build_all(cx, root->l);
    pcrec_ctx_fail(cx, 0, DONE);
}

static int report(bool ok, const char *what, const char *msg)
{
    printf("%s: %s: %s %s\n", ok ? "PASS" : "FAIL", what, msg, why);
    machines_free();
    why[0] = 0;
    return !ok;
}

static int pins_all(void)
{
    int bad = 0;
    for (size_t i = 0; i < sizeof pins / sizeof *pins; i++) {
        char t[128];
        const char *msg = compile(pins[i].pat, hook_pins);
        const bool ran = !strcmp(msg, DONE);
        snprintf(t, sizeof t, "search %d/%d reverse %d/%d match-here %d/%d", got_built[0], got_min[0], got_built[1],
                 got_min[1], got_built[2], got_min[2]);
        bool same = ran;
        for (int k = 0; k < 3; k++)
            same &= (!pins[i].built[k] || pins[i].built[k] == got_built[k]) && (!pins[i].min[k] || pins[i].min[k] == got_min[k]);
        bad += report(same, pins[i].pat, ran ? t : msg);
    }
    for (size_t i = 0; i < sizeof edits / sizeof *edits; i++) {
        const EditPin *e = &edits[i];
        char pat[2048], t[128];
        size_t n = (size_t)snprintf(pat, sizeof pat, "%s", e->head);
        for (int k = 0; k < e->k; k++) {
            n += (size_t)snprintf(pat + n, sizeof pat - n, "%s", e->unit);
            char *at = strstr(pat, "###");
            if (at) for (int j = 0, v = k; j < 3; j++, v /= 26) at[j] = (char)('a' + v % 26);
        }
        snprintf(pat + n, sizeof pat - n, "%s", e->tail);
        const char *msg = compile(pat, hook_edits);
        const bool ran = !strcmp(msg, DONE);
        snprintf(t, sizeof t, "%lld members walked, %lld put in, %d edits kept, want %lld, %lld and %d", got_cells, got_inserts,
                 got_kept, e->cells, e->inserts, e->kept);
        snprintf(pat, sizeof pat, "edits: %s%s (%d times) %s", e->head, e->unit, e->k, e->tail);
        bad += report(ran && got_cells == e->cells && got_inserts == e->inserts && got_kept == e->kept, pat, ran ? t : msg);
    }
    const char *msg = compile("(?:(?:.+&a.*&~a.*&b)c|x&~x){2}", hook_entries);
    bad += report(!strcmp(msg, DONE) && !why[0], "entries: four filters of two nodes, each lowered twice", msg);
    msg = compile("(?:a+&a.*&~aa)b", hook_erase);
    bad += report(!strcmp(msg, DONE) && !why[0], "an ERASE record builds the left operand alone and records it", msg);
    msg = compile("(?:[ab]+&x)(?>a|ab)", hook_inexact);
    bad += report(!strncmp(msg, "internal error: a checker body outside the product's admission", 62),
                  "a filter body that is not exact is refused", msg);
    return bad != 0;
}

int main(int argc, char **argv)
{
    if (argc == 3 && !strcmp(argv[1], "answers")) return answers(argv[2]);
    if (argc == 2 && !strcmp(argv[1], "named")) return named_cells();
    if (argc == 2 && !strcmp(argv[1], "pins")) return pins_all();
    fprintf(stderr, "usage: span_check answers FILE | named | pins\n");
    return 2;
}
