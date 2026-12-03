/* tests/core/product_check.c — [GRAPH-FORM] U2b: the checker-product
 * mechanism (src/ir/dfa.c, the checker build in src/opt/dfamemo.c, the
 * `N_CHK` lowering in src/ir/nfa.c) against libpcre2, below any emitter
 * (docs/design/graph_form.md §3.2-§3.5, §3.9's notempty root, §3.11's
 * families).
 *
 * The mechanism is DARK: no row of `pcrec_look_rows[]` hosts a lookaround as
 * checker components. So this check reaches it the one way a caller can: a
 * compose hook (`pcrec_compile_driver`) points every A_LOOK of the parsed
 * tree at a test-local row whose DFA host is `LOOK_DFA_CHECKER`, builds the
 * machines from that tree under a PRODUCT record exactly as the driver
 * builds an ENG_UNANCH artifact's, simulates each over a generated subject
 * set, and restores the rows (the compile itself then runs on the VM).
 *
 * THE INDEPENDENT CONTROL is libpcre2 (D26's source of truth), dlopen'd as
 * tests/parse/branch_count_check.c does: it shares no code with any machine
 * here. Without libpcre2-8-0 the check prints a SKIP banner and exits 77,
 * which the runner reports as a SKIP, never a pass. (The manager's brief
 * named an "erase-plus-VM reference"; running the VM means a gcc per case,
 * which the unit tier's cost shape forbids, tests/lib/unit_cc.sh.)
 *
 * Machines checked, per pattern, every subject searched from 0:
 *   search     the forward search (wrapped, pruning), minimized AND the same
 *              build unminimized: the last recorded end (`pos - adist` at
 *              each accepting position) vs libpcre2's match end;
 *   reverse    the reverse machine from libpcre2's end down to 0, the least
 *              `pos + adist` vs libpcre2's start (only where no lookahead is
 *              CONSUMED-side in reverse or the end is the subject's end: the
 *              reverse priming of §3.6 is U2c/U2d's);
 *   match-here the anchored machine vs libpcre2 PCRE2_ANCHORED;
 *   retry      the notempty root (NO_NEW on a build with an upcoming
 *              checker) vs libpcre2 ANCHORED|NOTEMPTY_ATSTART;
 *   marked     the anchored machine rebuilt through `pcrec_nfa_mark_distances`
 *              (its N_CHK arm is zero-width), vs ANCHORED;
 *   width      `pcrec_width_walk` over the product NFA equals its value over
 *              the ERASE NFA (kset's frontier passes an N_CHK).
 *
 * What it cannot see: priming (U2c), the RESOLVE twin (U2d), a subject
 * searched from a position other than 0, UTF-8 (a checker build refuses a
 * start-gated encoding), and anything emitted. */
#include <dlfcn.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "core/internal.h"
#include "facts/facts_derive.h"

static int pass_n, fail_n, skip_n;

/* ---- libpcre2, by dlsym ------------------------------------------------- */

#define P2_ANCHORED          0x80000000u
#define P2_NOTEMPTY_ATSTART  0x00000008u

typedef void  *(*p2_compile_fn)(const uint8_t *, size_t, uint32_t, int *, size_t *, void *);
typedef void  *(*p2_md_fn)(const void *, void *);
typedef int    (*p2_match_fn)(const void *, const uint8_t *, size_t, size_t, uint32_t,
                              void *, void *);
typedef size_t *(*p2_ov_fn)(void *);
typedef void   (*p2_free_fn)(void *);

static p2_compile_fn p2_compile;
static p2_md_fn      p2_md;
static p2_match_fn   p2_match;
static p2_ov_fn      p2_ov;
static p2_free_fn    p2_code_free, p2_md_free;

static bool p2_open(void)
{
    void *h = dlopen("libpcre2-8.so.0", RTLD_NOW);
    if (!h) return false;
    p2_compile   = (p2_compile_fn)dlsym(h, "pcre2_compile_8");
    p2_md        = (p2_md_fn)dlsym(h, "pcre2_match_data_create_from_pattern_8");
    p2_match     = (p2_match_fn)dlsym(h, "pcre2_match_8");
    p2_ov        = (p2_ov_fn)dlsym(h, "pcre2_get_ovector_pointer_8");
    p2_code_free = (p2_free_fn)dlsym(h, "pcre2_code_free_8");
    p2_md_free   = (p2_free_fn)dlsym(h, "pcre2_match_data_free_8");
    return p2_compile && p2_md && p2_match && p2_ov && p2_code_free && p2_md_free;
}

/* libpcre2's (start, end) for `s` from 0 under `opts`, or (-1, -1). */
static void p2_run(void *code, void *md, const uint8_t *s, int n, uint32_t opts,
                   int *st, int *en)
{
    int rc = p2_match(code, s, (size_t)n, 0, opts, md, NULL);
    if (rc < 0) { *st = *en = -1; return; }
    size_t *ov = p2_ov(md);
    *st = (int)ov[0];
    *en = (int)ov[1];
}

/* ---- the families ------------------------------------------------------- */

/* `plain`: a CHECKER-FREE control (no lookaround hosted as a checker), run
 * through the same simulation so a reading of a view that is wrong for
 * every machine (r153 REV-EDGE's `bc\z`) shows without a checker. */
typedef struct { const char *pat, *alpha; bool plain; } Case;

/* Every body here is longer than one character: a one-character body is
 * the `ctx-node` row's (an A_CTX, never an A_LOOK), which this check's
 * simulation (atom 0 only) does not model; `run_case` fails a case whose
 * machine came back multi-atom, so the list cannot drift into that row.
 * §3.4's bounded controls, §3.9/§3.10's witnesses and §3.11's families at
 * small sizes, each over the alphabet its bytes need. */
static const Case cases[] = {
    { "a(?=bc)b?",                                  "abc", false },
    { "(?:a(?=a{0,3}b))*",                          "ab", false },
    { "(?:a(?=a{0,8}b))*",                          "ab", false },
    { "x(?!ab)..",                                  "xab", false },
    { "a+(?=a?b)",                                  "ab", false },
    { "a+?(?=a?b)",                                 "ab", false },
    { "a(?=b{1,3}c)|ab",                            "abc", false },
    { "xa+(?=bc)|ya+(?=bb)",                        "xyabc", false },
    { "(?:a|ab)(?!ab)",                             "ab", false },
    { "a(?!bc)",                                    "abc", false },
    { "a(?=[ab]{3}c)",                              "abc", false },
    { "x(?=.{4})",                                  "xa", false },
    { "bar(?=baz)",                                 "barz", false },
    { "(?=ab)|a",                                   "ab", false },
    { "(?<=ab)c",                                   "abc", false },
    { "(?<!ab)c",                                   "abc", false },
    { "(?<=foo)bar",                                "fobar", false },
    { "(?<=a[ab]{3})x",                             "abx", false },
    { "(?:ab(?<=ab)){3}",                           "ab", false },
    { "(?<=[^a]{2})a|(?<=[^b]{2})b|(?<=[^c]{2})c|d", "abcd", false },
    { "(?<=c|zca)a*",                               "zca", false },
    { "(?<=ab?)b*",                                 "ab", false },
    { "(?<!ab)b+",                                  "ab", false },
    { "(?<=ba)d|ba[cd]",                            "abcd", false },
    { "(?:(?<=ab)xy)??",                            "abxy", false },
    { "(?<=bb)|(?<!ab)a",                           "ab", false },
    { "(?<!ab)b(?!cb)",                             "abc", false },
    { "(?=a|cb{1,2}b)b*?|b*?(?<!aab{1,2})c",        "abc", false },
    { "(?<!ba)(?=ab)a(?<=ba)",                      "ab", false },
    /* r153 REV-EDGE: a lookbehind in a `$`/`\z` host, where the reverse
     * INIT boundary (END view) and the termination (EDGE ACCEPT) are
     * opposite subject edges; and a checker-free reverse END read */
    { "(?<!ab)c\\z",                                "abc", false },
    { "ab(?<=ab)$",                                 "ab", false },
    { "bc\\z",                                      "abc", true },
};
enum { NCASES = (int)(sizeof cases / sizeof cases[0]) };

/* ---- the test row and the hook ------------------------------------------ */

/* The row a lookaround is pointed at: the checker host, VM-inline (unused,
 * the rows are restored before the compile reads them again). */
static const PcrecLookRow chk_row = {
    "product-test", 0, "test-local (tests/core/product_check.c)", NULL,
    LOOK_BUILD_LOOK, LOOK_DFA_CHECKER, LOOK_VM_INLINE, ENGM_VM, LOOK_REACH_WIDTHS
};

typedef struct { Ast *a; const PcrecLookRow *row; } Saved;
typedef struct { Saved v[64]; int n; } SaveList;

static void save_look(void *ud, const Ast *a)
{
    SaveList *sl = ud;
    if (a->k != A_LOOK || sl->n == 64) return;
    sl->v[sl->n].a = (Ast *)a;
    sl->v[sl->n].row = a->u.look.row;
    sl->n++;
}

static const Case *cur;
static bool hook_ran;

/* ---- simulation ---------------------------------------------------------- */

/* The POSITION view of state `s` at subject position `pos` (the emitter's
 * three-way rule, both directions): the END view at `pos == n` (`endvar`,
 * relative to the EOL view), the EOL view before a final newline, else the
 * state itself. */
static int view_at(const Dfa *d, int s, int pos, const uint8_t *subj, int n)
{
    int v = d->st[s].eolvar >= 0 ? d->st[s].eolvar : s;
    if (pos == n) return d->st[s].endvar >= 0 ? d->st[s].endvar : v;
    if (pos == n - 1 && subj[pos] == '\n') return v;
    return s;
}

/* The context atom of the byte at `i`, or atom 0 (the empty vector) where
 * there is none. */
static int atom_at(const Dfa *d, const uint8_t *s, int n, int i)
{
    return i >= 0 && i < n ? d->catom[d->clsmap[s[i]]] : 0;
}

/* The forward scan from `start` over s[0..n): the last recorded end, each
 * position's accept read in its view, under the atom of the byte AFTER it. */
static int fwd_end(const Dfa *d, int start, const uint8_t *s, int n)
{
    int last = -1, S = start;
    for (int pos = 0; S >= 0; pos++) {
        int v = view_at(d, S, pos, s, n), u = atom_at(d, s, n, pos);
        if (pcrec_dfa_view_accept(d, v, u))
            last = pos - pcrec_dfa_view_adist(d, v, u);
        if (pos == n) break;
        S = d->st[S].tr[d->clsmap[s[pos]]];
    }
    return last;
}

/* The reverse scan from `e` down to 0: the least `pos + adist`. It starts in
 * the start state's POSITION view at `e` (the END state when e == n: the
 * reverse INIT boundary, where `\z`/`$` pass and no lookbehind obligation
 * resolves), steps from that view, reads each position's accept under the
 * atom of the byte BEFORE it, and at subject position 0, the termination,
 * reads the EDGE ACCEPT (graph_form.md §3.4, r153 REV-EDGE). */
static int rev_start(const Dfa *d, const uint8_t *s, int n, int e)
{
    int S = e == n ? d->s0 : d->s1u[atom_at(d, s, n, e)];
    if (S < 0) return -1;
    S = view_at(d, S, e, s, n);
    int best = -1;
    for (int pos = e; S >= 0; pos--) {
        int u = atom_at(d, s, n, pos - 1);
        int c = -1;
        if (pos == 0) {
            int ed = pcrec_dfa_view_edge(d, S, u);
            if (ed >= 0) c = ed;
        } else if (pcrec_dfa_view_accept(d, S, u)) {
            c = pcrec_dfa_view_adist(d, S, u);
        }
        if (c >= 0 && (best < 0 || pos + c < best)) best = pos + c;
        if (pos == 0) break;
        S = d->st[S].tr[d->clsmap[s[pos - 1]]];
    }
    return best;
}

/* ---- one pattern --------------------------------------------------------- */

enum { M_SEARCH, M_SEARCH_RAW, M_REVERSE, M_HERE, M_RETRY, M_MARKED, M_N };
static const char *const mname[M_N] = {
    "search", "search-unminimized", "reverse", "match-here", "retry", "marked"
};

typedef struct { long cases, bad; char first[160]; } Tally;

static void tally(Tally *t, bool ok, const char *subj, int got, int want)
{
    t->cases++;
    if (ok) return;
    if (t->bad++ == 0)
        snprintf(t->first, sizeof t->first, "subject \"%s\": got %d, libpcre2 %d",
                 subj, got, want);
}

/* Builds every machine of the current case from `root` and checks it. */
static void run_case(Ctx *cx, Ast *root)
{
    const Case *k = cur;
    int erc; size_t eoff;
    void *code = p2_compile((const uint8_t *)k->pat, strlen(k->pat), 0, &erc, &eoff, NULL);
    if (!code) {
        printf("SKIP: %s: libpcre2 does not compile it (error %d)\n", k->pat, erc);
        skip_n++;
        return;
    }
    void *md = p2_md(code, NULL);

    SaveList sl = { .n = 0 };
    pcrec_ast_visit(root, save_look, &sl);
    for (int i = 0; i < sl.n; i++) sl.v[i].a->u.look.row = &chk_row;

    /* forward: the wrapped product, as the driver's ENG_UNANCH build */
    Nfa fn; Dfa fd, fr, ad, ne, md2; Nfa mn, en, rn; Dfa rd;
    memset(&fn, 0, sizeof fn); memset(&fd, 0, sizeof fd); memset(&fr, 0, sizeof fr);
    memset(&ad, 0, sizeof ad); memset(&ne, 0, sizeof ne); memset(&md2, 0, sizeof md2);
    memset(&mn, 0, sizeof mn); memset(&en, 0, sizeof en); memset(&rn, 0, sizeof rn);
    memset(&rd, 0, sizeof rd);
    pcrec_build_nfa(cx, root, &fn, false, false, &pcrec_nfa_lower_product);
    bool built_chk = fn.nchk > 0;
    pcrec_nfa_wrap_unanchored(cx, &fn);
    pcrec_build_min_dfa(cx, &pcrec_bs_search, &fn, &fd, fn.start);
    pcrec_build_dfa(cx, &fn, &fr, true, false, PCREC_MAX_DFA_STATES_TABLE,
                    fn.start, false);
    pcrec_build_min_dfa(cx, &pcrec_bs_match_here, &fn, &ad, fn.anch_start);
    ne.notempty = true;
    pcrec_build_min_dfa(cx, &pcrec_bs_retry, &fn, &ne, fn.anch_start);
    /* the marked walk over the unwrapped product (no tail: d stays 0) */
    pcrec_build_nfa(cx, root, &mn, false, false, &pcrec_nfa_lower_product);
    int top = pcrec_nfa_mark_distances(cx, &mn, 0);
    pcrec_build_min_dfa(cx, &pcrec_bs_match_here, &mn, &md2, mn.anch_start);
    /* reverse */
    pcrec_build_nfa(cx, root, &rn, true, false, &pcrec_nfa_lower_product);
    bool rev_cons = false;
    for (int c = 0; c < rn.nchk; c++)
        rev_cons |= (ChkSide)rn.chks[c].side == CHK_CONSUMED;
    pcrec_build_min_dfa(cx, &pcrec_bs_reverse, &rn, &rd, rn.start);
    /* width: the product NFA's walk equals the ERASE NFA's */
    long long pmin, pmax, emin, emax;
    pcrec_width_walk(cx, &mn, &pmin, &pmax);
    pcrec_build_nfa(cx, root, &en, false, false, &pcrec_nfa_lower_erase);
    pcrec_width_walk(cx, &en, &emin, &emax);

    Tally t[M_N];
    memset(t, 0, sizeof t);
    char buf[64];
    uint8_t s[64];
    int na = (int)strlen(k->alpha), maxlen = 1;
    for (long cnt = na; cnt * na <= 20000 && maxlen < 12; cnt *= na) maxlen++;
    unsigned rng = 12345u;
    for (long iter = 0;; iter++) {
        int n;
        /* exhaustive up to maxlen, then 300 pseudo-random longer subjects */
        static int idx[64];
        if (iter == 0) { n = 0; memset(idx, 0, sizeof idx); }
        else {
            long r = iter, len = 0, span = 1;
            while (r >= span) { r -= span; span *= na; len++; }
            if (len > maxlen) {
                if (iter - 1 > 300 + 50000) break;
                long ex = iter;
                long tot = 0; span = 1;
                for (int L = 0; L <= maxlen; L++) { tot += span; span *= na; }
                if (ex - tot >= 300) break;
                n = maxlen + 1 + (int)((rng = rng * 1103515245u + 12345u) >> 16) % 8;
                for (int i = 0; i < n; i++)
                    s[i] = (uint8_t)k->alpha[((rng = rng * 1103515245u + 12345u) >> 16) % (unsigned)na];
                goto have;
            }
            n = (int)len;
            for (int i = n - 1; i >= 0; i--) { idx[i] = (int)(r % na); r /= na; }
        }
        for (int i = 0; i < n; i++) s[i] = (uint8_t)k->alpha[idx[i]];
    have:
        memcpy(buf, s, (size_t)n);
        buf[n] = 0;
        int ps, pe, as, ae, rs, re;
        p2_run(code, md, s, n, 0, &ps, &pe);
        p2_run(code, md, s, n, P2_ANCHORED, &as, &ae);
        p2_run(code, md, s, n, P2_ANCHORED | P2_NOTEMPTY_ATSTART, &rs, &re);
        int g = fwd_end(&fd, fd.s0, s, n);
        tally(&t[M_SEARCH], g == pe, buf, g, pe);
        g = fwd_end(&fr, fr.s0, s, n);
        tally(&t[M_SEARCH_RAW], g == pe, buf, g, pe);
        g = fwd_end(&ad, ad.s0, s, n);
        tally(&t[M_HERE], g == ae, buf, g, ae);
        g = fwd_end(&ne, ne.s0, s, n);
        tally(&t[M_RETRY], g == re, buf, g, re);
        g = fwd_end(&md2, md2.s0, s, n);
        tally(&t[M_MARKED], g == ae, buf, g, ae);
        if (pe >= 0 && (!rev_cons || pe == n)) {
            g = rev_start(&rd, s, n, pe);
            tally(&t[M_REVERSE], g == ps, buf, g, ps);
        }
    }

    for (int m = 0; m < M_N; m++) {
        if (t[m].bad == 0 && t[m].cases > 0) {
            printf("PASS: %-46s %-18s %ld subjects\n", k->pat, mname[m], t[m].cases);
            pass_n++;
        } else if (t[m].cases == 0) {
            printf("NOTE: %-46s %-18s not reached (reverse priming is U2c/U2d's)\n",
                   k->pat, mname[m]);
        } else {
            fprintf(stderr, "FAIL: %s %s: %ld of %ld wrong; first %s\n", k->pat,
                    mname[m], t[m].bad, t[m].cases, t[m].first);
            fail_n++;
        }
    }
    if (fd.natoms != 1) {
        fprintf(stderr, "FAIL: %s: a multi-atom machine (a ctx-node row): outside "
                "this check's simulation\n", k->pat);
        fail_n++;
    }
    if (built_chk == k->plain) {
        fprintf(stderr, "FAIL: %s: %s\n", k->pat,
                k->plain ? "a checker lowered in a checker-free control"
                         : "no checker lowered");
        fail_n++;
    }
    if (top != 0) { fprintf(stderr, "FAIL: %s: marked walk top %d\n", k->pat, top); fail_n++; }
    if (pmin != emin || pmax != emax) {
        fprintf(stderr, "FAIL: %s: width walk %lld..%lld vs erase %lld..%lld\n",
                k->pat, pmin, pmax, emin, emax);
        fail_n++;
    } else {
        pass_n++;
        printf("PASS: %-46s width walk %lld..%lld\n", k->pat, pmin, pmax);
    }
    printf("INFO: %-46s states search %d (unminimized %d) reverse %d "
           "match-here %d retry %d\n", k->pat, fd.n, fr.n, rd.n, ad.n, ne.n);

    free(fn.st); free(mn.st); free(en.st); free(rn.st);
    Dfa *ds[] = { &fd, &fr, &ad, &ne, &md2, &rd };
    for (size_t i = 0; i < sizeof ds / sizeof ds[0]; i++) { free(ds[i]->st); free(ds[i]->tab); }
    for (int i = 0; i < sl.n; i++) sl.v[i].a->u.look.row = sl.v[i].row;
    p2_md_free(md);
    p2_code_free(code);
}

static Ast *hook(Ctx *cx, Ast *root)
{
    if (!hook_ran) {
        hook_ran = true;
        run_case(cx, root);
    }
    return root;
}

int main(int argc, char **argv)
{
    Case one = { argc > 2 ? argv[1] : NULL, argc > 2 ? argv[2] : NULL,
                 argc > 3 && strcmp(argv[3], "plain") == 0 };
    setvbuf(stdout, NULL, _IOLBF, 0);   /* PASS/FAIL lines interleave in order */
    if (!p2_open()) {
        printf("\n  *** SKIP: libpcre2-8-0 not present: the product's reference is\n"
               "  *** missing. This is a SKIP, not a PASS.\n\n");
        return 77;
    }
    for (int i = 0; i < (one.pat ? 1 : NCASES); i++) {
        const Case *ci = one.pat ? &one : &cases[i];
        pcrec_options o;
        pcrec_output out;
        pcrec_error err;
        pcrec_default_options(&o);
        o.engine = PCREC_ENGINE_VM;
        o.features = "all";
        cur = ci;
        hook_ran = false;
        memset(&out, 0, sizeof out);
        int rc = pcrec_compile_driver(ci->pat, &o, &out, &err, NULL, NULL,
                                      hook, NULL, NULL, NULL);
        if (rc != 0) {
            fprintf(stderr, "FAIL: %s: compile: %s\n", ci->pat, err.msg);
            fail_n++;
            continue;
        }
        pcrec_output_free(&out);
        if (!hook_ran) { fprintf(stderr, "FAIL: %s: hook not run\n", ci->pat); fail_n++; }
    }
    printf("product_check: %d passed, %d failed, %d skipped\n", pass_n, fail_n, skip_n);
    return fail_n ? 1 : 0;
}
