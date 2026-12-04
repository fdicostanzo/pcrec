/* tests/core/product_check.c — [CHECKERS] U2b: the checker-product
 * mechanism (src/ir/dfa.c, the checker build in src/opt/dfamemo.c, the
 * `N_CHK` lowering in src/ir/nfa.c) against libpcre2, below any emitter
 * (docs/design/checkers.md §3.2-§3.5, §3.9's notempty root, §3.11's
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
 *              `pos + adist` vs libpcre2's start, started through the
 *              reverse machine's start-index column at the priming row of
 *              the bytes after the end (U2c-3);
 *   match-here the anchored machine vs libpcre2 PCRE2_ANCHORED;
 *   retry      the notempty root (NO_NEW on a build with an upcoming
 *              checker) vs libpcre2 ANCHORED|NOTEMPTY_ATSTART;
 *   marked     the anchored machine rebuilt through `pcrec_nfa_mark_distances`
 *              (its N_CHK arm is zero-width), vs ANCHORED;
 *   width      `pcrec_width_walk` over the plain product NFA (before
 *              marking) equals its value over the ERASE NFA (kset's
 *              frontier passes an N_CHK);
 *   @from      [CHECKERS] U2c-3 search, match-here and retry from EVERY
 *              nonzero start position, started through the start-index
 *              column (`pcrec_dfa_seed_of`) at the priming table's row for
 *              the bytes before it, vs libpcre2 with that startoffset;
 *   facts      the machine-fact record (primed / resolves / dist_accepts)
 *              against the checker list and the accept column, and row 0
 *              of the column equal to the plain start; [CHECKERS] U2d the
 *              phase/twin invariants (RESOLVE states and switches only on a
 *              reverse machine with an upcoming checker, a twin is a
 *              RESOLVE state, a RESOLVE state has no switch);
 *   reverse@from [CHECKERS] U2d the reverse machine from libpcre2's end with
 *              every nonzero `search_from`: ADMIT down to `search_from`,
 *              the phase switch (`pcrec_dfa_twin`, STOP = dead) there, then
 *              RESOLVE down to max(0, search_from - before), vs libpcre2's
 *              start from that offset (checkers.md §3.9);
 *   find-all   [CHECKERS] U2d the composed machines (search, reverse@from,
 *              the notempty retry after an empty match) vs pcre2demo's
 *              iteration, the empty-match rule included.
 * Then the COUNT rows (CK_COUNT): build charges inside a window, and
 * refusals AT the priming row (read from the build trace); U2d's REVERSE
 * rows pin the reverse build's interned / RESOLVE / minimized counts
 * exactly and its refusal AT the reverse build.
 *
 * Each position is simulated in its POSITION view (END at n, EOL before a
 * final newline), in both directions and for BOTH reads the emitter makes
 * there: the accept, under the context atom of the byte the machine reads
 * next, AND the step out of the position (the emitter steps a final newline
 * through the EOL view's `$`-gated row, r154 EOL-VIEW-UNCHECKED), so mixed
 * ctx-node + checker hosts and `$`/`\Z` hosts on a newline alphabet are
 * simulated; the reverse walk starts in the END view at e == n (its INIT
 * boundary) and reads the EDGE ACCEPT at subject position 0 (checkers.md
 * §3.4, r153 REV-EDGE). A start-anchored host has no reverse machine
 * (ENG_ATTEMPT's route), a NOTE.
 *
 * Every line prints its POSITIVE count (subjects libpcre2 matches); a line
 * with none is a NOTE, never a pass (it is green for an always-reject
 * machine, r153 ZERO-POSITIVE). A libpcre2 call that hits a limit is
 * INCONCLUSIVE, skipped and counted, never "no match" (P2-ERRORS). The
 * runner pins the PASS and NOTE counts exactly (FLOOR-SLACK).
 *
 * What it cannot see: UTF-8 (a checker build refuses a start-gated
 * encoding), the scanedge pass (no product machine reaches it while the
 * mechanism is dark: its twin root/remap is unplanted), and anything
 * emitted. */
#include <dlfcn.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <unistd.h>

#include "core/internal.h"
#include "facts/facts_derive.h"
#include "../lib/heapcap.h"   /* set_cap: the decline row's bound (growth_driver's mechanism) */

static int pass_n, fail_n, skip_n, note_n;
static int dist_only;   /* [CHECKERS] U2e states uniform in accept, not in distance */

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

/* libpcre2's (start, end) for `s` from 0 under `opts`: (-1, -1) for NO
 * MATCH (rc == -1, PCRE2_ERROR_NOMATCH), and (-2, -2) for an INCONCLUSIVE
 * call (any other negative rc: a match, depth or heap limit hit, r153
 * P2-ERRORS), which is never a reference answer: the subject is skipped for
 * every machine that reads it and counted on that machine's line. */
enum { P2_NOMATCH = -1, P2_INCONCLUSIVE = -2 };

static void p2_run_from(void *code, void *md, const uint8_t *s, int n, int from,
                        uint32_t opts, int *st, int *en)
{
    int rc = p2_match(code, s, (size_t)n, (size_t)from, opts, md, NULL);
    if (rc < 0) {
        *st = *en = rc == P2_NOMATCH ? P2_NOMATCH : P2_INCONCLUSIVE;
        return;
    }
    size_t *ov = p2_ov(md);
    *st = (int)ov[0];
    *en = (int)ov[1];
}

/* ... from offset 0. */
static void p2_run(void *code, void *md, const uint8_t *s, int n, uint32_t opts,
                   int *st, int *en)
{
    p2_run_from(code, md, s, n, 0, opts, st, en);
}

/* ---- the families ------------------------------------------------------- */

/* What a case is:
 *   CK_PRODUCT  a checker-bearing pattern, every machine simulated;
 *   CK_PLAIN    a CHECKER-FREE control (no lookaround hosted as a checker),
 *               through the same simulation, so a reading of a view that is
 *               wrong for every machine (r153 REV-EDGE's `bc\z`) shows;
 *   CK_DECLINE  a growth family that must REFUSE cleanly on K7's element
 *               budget (checkers.md §3.11, r153 CHARGE-UNTESTED's pin):
 *               PASS iff the compile refuses with K7's message. It runs in
 *               a forked child under the child's OWN allocation bound
 *               (decline_row, r154 DECLINE-ROW), so a budget charged but
 *               not tested ends in an allocation failure (another message),
 *               never in a box-wide blow-up, whatever the runner's ulimit.
 *   CK_OPTDECLINE  the same family built through an OPTIONAL row only
 *               (match-here; [CHECKERS] U2c-2, checkers.md §3.11 "The ONE
 *               decline exit"): PASS iff the build DECLINES (`overflowed`)
 *               mid-closure through its decline frame, the compile completes,
 *               and the compile's charge total lies in (K7, 2 x K7): above,
 *               so the decline was the cap's (an absorbed allocation
 *               failure declines BELOW it: the K60 twin's signature, r159
 *               U-3, at any bound); below twice, so nothing ran on past the
 *               crossing charge (a doubling step; r159 U-4). IN-PROCESS
 *               (r159 U-9 (b)), under an in-process allocation bound set
 *               for the row (optdecline_row), so the same binary runs under
 *               LSan and valgrind. */
/*   CK_COUNT    [CHECKERS] U2c-3 a COUNT pin (checkers.md §3.11's projection
 *               row): the forward search build of the pattern alone, its
 *               charge to the subset counter (what both element budgets
 *               read) inside the case's two-sided window [lo, hi]. The
 *               projection's walk table is SPARSE, O(sum of each checker's
 *               neighbourhood); a dense one (a cell per NFA state per
 *               checker) adds O(K x NFA) and leaves the window above. */
typedef enum { CK_PRODUCT, CK_PLAIN, CK_DECLINE, CK_OPTDECLINE, CK_COUNT, CK_UTF8 } CaseKind;
typedef struct { const char *pat, *alpha; CaseKind kind; } Case;

/* Every lookaround a case means as a checker has a body longer than one
 * character: a one-character body is the `ctx-node` row's (an A_CTX, never
 * an A_LOOK), and the mixed rows below hold one ON PURPOSE (a class axis
 * beside a checker). §3.4's bounded controls, §3.9/§3.10's witnesses,
 * §3.11's families at small sizes and r153's added shapes, each over the
 * alphabet its bytes need. */
static const Case cases[] = {
    { "a(?=bc)b?",                                  "abc", CK_PRODUCT },
    { "(?:a(?=a{0,3}b))*",                          "ab", CK_PRODUCT },
    { "(?:a(?=a{0,8}b))*",                          "ab", CK_PRODUCT },
    { "x(?!ab)..",                                  "xab", CK_PRODUCT },
    { "a+(?=a?b)",                                  "ab", CK_PRODUCT },
    { "a+?(?=a?b)",                                 "ab", CK_PRODUCT },
    { "a(?=b{1,3}c)|ab",                            "abc", CK_PRODUCT },
    { "xa+(?=bc)|ya+(?=bb)",                        "xyabc", CK_PRODUCT },
    { "(?:a|ab)(?!ab)",                             "ab", CK_PRODUCT },
    { "a(?!bc)",                                    "abc", CK_PRODUCT },
    { "a(?=[ab]{3}c)",                              "abc", CK_PRODUCT },
    { "x(?=.{4})",                                  "xa", CK_PRODUCT },
    { "bar(?=baz)",                                 "barz", CK_PRODUCT },
    { "(?=ab)|a",                                   "ab", CK_PRODUCT },
    { "(?<=ab)c",                                   "abc", CK_PRODUCT },
    { "(?<!ab)c",                                   "abc", CK_PRODUCT },
    { "(?<=foo)bar",                                "fobar", CK_PRODUCT },
    { "(?<=a[ab]{3})x",                             "abx", CK_PRODUCT },
    { "(?:ab(?<=ab)){3}",                           "ab", CK_PRODUCT },
    { "(?<=[^a]{2})a|(?<=[^b]{2})b|(?<=[^c]{2})c|d", "abcd", CK_PRODUCT },
    { "(?<=c|zca)a*",                               "zca", CK_PRODUCT },
    { "(?<=ab?)b*",                                 "ab", CK_PRODUCT },
    { "(?<!ab)b+",                                  "ab", CK_PRODUCT },
    { "(?<=ba)d|ba[cd]",                            "abcd", CK_PRODUCT },
    /* [CHECKERS] U2d §3.9's RESOLVE witnesses: the twin's partition plant's
     * second witness (`bac` from 1, libpcre2 `2 3`), the lower bound's
     * (`abcc` from 2 -> `2 4`, `xoobar` from 3 -> `3 6`) */
    { "(?<=ba)c|ba[cd]",                            "abcd", CK_PRODUCT },
    { "(?<=ab)c+",                                  "abc", CK_PRODUCT },
    { "(?<!foo)bar",                                "fxobar", CK_PRODUCT },
    { "(?<=ab{3})b*",                               "ab", CK_PRODUCT },
    { "(?:(?<=ab)xy)??",                            "abxy", CK_PRODUCT },
    { "(?<=bb)|(?<!ab)a",                           "ab", CK_PRODUCT },
    { "(?<!ab)b(?!cb)",                             "abc", CK_PRODUCT },
    { "(?=a|cb{1,2}b)b*?|b*?(?<!aab{1,2})c",        "abc", CK_PRODUCT },
    { "(?<!ba)(?=ab)a(?<=ba)",                      "ab", CK_PRODUCT },
    /* r153 REV-EDGE: a lookbehind in a `$`/`\z` host, where the reverse
     * INIT boundary (END view) and the termination (EDGE ACCEPT) are
     * opposite subject edges; and a checker-free reverse END read */
    { "(?<!ab)c\\z",                                "abc", CK_PRODUCT },
    { "ab(?<=ab)$",                                 "ab", CK_PRODUCT },
    { "(?<=ab)\\z",                                 "xab", CK_PRODUCT },   /* r153 REV-EDGE: reverse upcoming side is the LEFT */
    { "bc\\z",                                      "abc", CK_PLAIN },
    /* r154 EOL-VIEW-UNCHECKED: `$`/`\Z` hosts on a NEWLINE alphabet, where
     * the EOL view (before a final newline) is read AND stepped from: two
     * checker-free controls (the simulation's own reading of the view, both
     * directions) and checker hosts in that view */
    { "b*$",                                        "b\n", CK_PLAIN },
    { "a\\Z",                                       "a\n", CK_PLAIN },
    { "a$\\n",                                      "a\n", CK_PLAIN },   /* `$` inside: the reverse loop's view */
    { "(?<!ab)\\Z",                                 "ab\n", CK_PRODUCT },
    { "(?<!b\\n)$",                                  "ab\n", CK_PRODUCT },
    /* r154 EDGE-MIN-UNWITNESSED: two reverse states equal in transitions,
     * `accept` and `adist` but not in their EDGE ACCEPT; the `|c` branch
     * makes the merged machine undershoot a TRUE start the reverse line
     * reads (r154 lesson 2) */
    { "(?<!ab)xc|(?<=[^b]|[^a]b)yc|c",              "abcxy", CK_PRODUCT },
    /* r153 CHECK-SHAPES: mixed ctx-node + checker hosts (a one-character
     * lookaround or `\b` stays an A_CTX beside a checker: a class axis) */
    { "(?<=a)b(?=cd)",                              "abcd", CK_PRODUCT },
    { "(?<=b )\\bc",                                "ab c", CK_PRODUCT },
    { "x(?=a)(?!ab)",                               "xab",  CK_PRODUCT },
    /* ... start-anchored hosts (ENG_ATTEMPT's route: no reverse machine) */
    { "^a(?=bc)",                                   "abc",  CK_PRODUCT },
    { "(?m)^a(?!bc)",                               "abc\n", CK_PRODUCT },
    /* ... a caseless body, a newline alphabet, nullable bodies */
    { "(?i)a(?=bc)",                                "aAbBc", CK_PRODUCT },
    { "a(?=.b)",                                    "a\nb", CK_PRODUCT },
    { "(?<=\\n.)a",                                 "a\nb", CK_PRODUCT },
    { "a(?=b?c?)x?",                                "abcx", CK_PRODUCT },
    { "(?<=b?)a",                                   "ab",   CK_PRODUCT },
    /* r153 PAYCMP-UNPLANTED: `view_same`'s payload compare is reached on a
     * SLOT collision (linear probing), not only a hash collision; these two
     * go red with the compare planted to "equal" (V1, now S3793) */
    { "(?:a(?=[ab]{4}c)|b(?=[ab]{3}a))+",           "abc",  CK_PRODUCT },
    { "a(?=[ab]{6}c)",                              "abc",  CK_PRODUCT },
    /* r153 CHARGE-UNTESTED: k = 26 optional lookaheads, 2^(upcoming
     * checkers on one epsilon path) payloads in one closure; K7 binds at
     * k ~ 16 (0.6 s, ~350 MB measured); before the one charge-and-test
     * helper this family charged without testing and k = 26 reached 25 GB
     * (r153 BOUND-1) */
    { "(?:(?=a{1}b)|)(?:(?=a{2}b)|)(?:(?=a{3}b)|)(?:(?=a{4}b)|)(?:(?=a{5}b)|)"
      "(?:(?=a{6}b)|)(?:(?=a{7}b)|)(?:(?=a{8}b)|)(?:(?=a{9}b)|)(?:(?=a{10}b)|)"
      "(?:(?=a{11}b)|)(?:(?=a{12}b)|)(?:(?=a{13}b)|)(?:(?=a{14}b)|)(?:(?=a{15}b)|)"
      "(?:(?=a{16}b)|)(?:(?=a{17}b)|)(?:(?=a{18}b)|)(?:(?=a{19}b)|)(?:(?=a{20}b)|)"
      "(?:(?=a{21}b)|)(?:(?=a{22}b)|)(?:(?=a{23}b)|)(?:(?=a{24}b)|)(?:(?=a{25}b)|)"
      "(?:(?=a{26}b)|)a",                           "ab",   CK_DECLINE },
    /* [CHECKERS] U2c-2 the OPTIONAL decline rows (CK_OPTDECLINE above): the
     * k = 26 address-space pin (before the decline frame: "out of memory"
     * at ~1.8 GB under the 2 GB bound) and the bound-independent k = 20
     * (before: overflowed at `intern` after 116,389,636 elements, 2.42 x K7,
     * so red on the charge's upper side, 660 MB) */
    { "(?:(?=a{1}b)|)(?:(?=a{2}b)|)(?:(?=a{3}b)|)(?:(?=a{4}b)|)(?:(?=a{5}b)|)"
      "(?:(?=a{6}b)|)(?:(?=a{7}b)|)(?:(?=a{8}b)|)(?:(?=a{9}b)|)(?:(?=a{10}b)|)"
      "(?:(?=a{11}b)|)(?:(?=a{12}b)|)(?:(?=a{13}b)|)(?:(?=a{14}b)|)(?:(?=a{15}b)|)"
      "(?:(?=a{16}b)|)(?:(?=a{17}b)|)(?:(?=a{18}b)|)(?:(?=a{19}b)|)(?:(?=a{20}b)|)"
      "(?:(?=a{21}b)|)(?:(?=a{22}b)|)(?:(?=a{23}b)|)(?:(?=a{24}b)|)(?:(?=a{25}b)|)"
      "(?:(?=a{26}b)|)a",                           "ab",   CK_OPTDECLINE },
    { "(?:(?=a{1}b)|)(?:(?=a{2}b)|)(?:(?=a{3}b)|)(?:(?=a{4}b)|)(?:(?=a{5}b)|)"
      "(?:(?=a{6}b)|)(?:(?=a{7}b)|)(?:(?=a{8}b)|)(?:(?=a{9}b)|)(?:(?=a{10}b)|)"
      "(?:(?=a{11}b)|)(?:(?=a{12}b)|)(?:(?=a{13}b)|)(?:(?=a{14}b)|)(?:(?=a{15}b)|)"
      "(?:(?=a{16}b)|)(?:(?=a{17}b)|)(?:(?=a{18}b)|)(?:(?=a{19}b)|)(?:(?=a{20}b)|)a",
                                                    "ab",   CK_OPTDECLINE },
    /* [CHECKERS] U2e THE UTF-8 CHECKER GATE (checkers.md §3.1): a checker
     * built under `-e utf8` with the wrap's gate NONE (refused as an
     * internal error before U2e); `alpha` is a list of CHARACTERS */
    { "(?<=\xc3\xa9\xc3\xa9)x",                     "\xc3\xa9" "xa", CK_UTF8 },
    { "(?<!\xc3\xa9" "a)x+",                           "\xc3\xa9" "xa", CK_UTF8 },
    { "(?<=[^a]{2})x",                              "\xc3\xa9" "xa", CK_UTF8 },
    { "x(?=\xc3\xa9" "a)",                             "\xc3\xa9" "xa", CK_UTF8 },
};
enum { NCASES = (int)(sizeof cases / sizeof cases[0]) };

/* [CHECKERS] U2c-3 the COUNT rows (CK_COUNT above): a pattern, the
 * refusal its compile must give (NULL: it builds) and its charge window.
 * [CHECKERS] U2d a REVERSE row (`rev`) builds the reverse machine instead
 * and pins, read from the build trace, its exact interned count, the
 * RESOLVE states among them (checkers.md §3.11's RESOLVE row: ADMIT and
 * RESOLVE separately) and its minimized count; a refusal row names the
 * reverse build as the refusing site. */
typedef struct {
    const char *pat, *refuse;
    long long lo, hi;
    bool rev;
    int interned, resolve, minimized;
} CountCase;
static const CountCase counts[] = {
    /* [CHECKERS] U2c-3 the projection's COUNT pin (CK_COUNT above), K = 512
     * written-out `(?:ab(?<=ab))`: measured 796,675 charged (the state lists'
     * K^2 term, 2 cells per entry with the payload column, plus 512 walk
     * cells, the priming table's 3 rows and the projected tuples). The
     * dense unprojected base charged 533,507: the projection splits the
     * tuples 512 lockstep copies shared (checkers.md PROJECTION-NONMONOTONE);
     * a dense walk table would add ~K x 5K cells (1.3M) */
    { "(?:ab(?<=ab)){512}", NULL, 700000, 900000, false, 0, 0, 0 },
    /* [CHECKERS] U2c-3 the PRIMING rows' family at its row cap (§3.11's k = 3
     * consumed checkers, rows (n+1)^3 - O(n)): n = 31 builds 31,280 rows;
     * n = 32 refuses at the priming row (>32000 states), CK_DECLINE-like
     * through the one decline exit. A window on the build's charge. */
    { "(?<=[^a]{31})a|(?<=[^b]{31})b|(?<=[^c]{31})c|d", NULL, 380000, 440000, false, 0, 0, 0 },
    { "(?<=[^a]{32})a|(?<=[^b]{32})b|(?<=[^c]{32})c|d", ">32000 states", -1, -1, false, 0, 0, 0 },
    /* ... and at its CELLS column (rows x classes to PCREC_MAX_TABLE_ENTRIES):
     * a 36-pair checker makes 73 priming classes, so the rows bind at
     * 2,000,000 / 73 = 27,397 before the row cap; n = 26 builds 25,740
     * rows, n = 27 refuses at the priming row */
    { "(?<=[^a]{26})a|(?<=[^b]{26})b|(?<=0a|1b|2c|3d|4e|5f|6g|7h|8i|9j|Ak|Bl|Cm|Dn|Eo|Fp|Gq|Hr|Is|Jt|Ku|Lv|Mw|Nx|Oy|Pz|Q!|R#|S%|T&|U,|V;|W<|X=|Y>|Z@)x", NULL, 250000, 330000, false, 0, 0, 0 },
    { "(?<=[^a]{27})a|(?<=[^b]{27})b|(?<=0a|1b|2c|3d|4e|5f|6g|7h|8i|9j|Ak|Bl|Cm|Dn|Eo|Fp|Gq|Hr|Is|Jt|Ku|Lv|Mw|Nx|Oy|Pz|Q!|R#|S%|T&|U,|V;|W<|X=|Y>|Z@)x", ">27397 states", -1, -1, false, 0, 0, 0 },
    /* [CHECKERS] U2d §3.11's RESOLVE row, the two-sided count pin at n = 64
     * (the model, gfmin.py M2-3: ADMIT 67 + RESOLVE 2,147, minimized joint
     * 2,214; this build has one state fewer in each phase, its dead-state
     * convention): RESOLVE is C(n+2,2) + O(1), and minimization keeps it
     * (the range of pending tentatives is information the answer needs) */
    { "(?<=ab{64})b*", NULL, 90000, 120000, true, 2212, 2146, 2212 },
    /* ... the builds-within twin AT the reverse state cap's binding point
     * (ADMIT + RESOLVE together, before minimization: n = 250 builds
     * 31,879, n = 251 refuses; the model's 31,881 / 32,134, r133), so a
     * regression that lowers the binding point by one byte of reach is red
     * here (§3.11 names n = 240 as the twin; 250 is the sharper pin), and
     * the decline itself at n = 260 (0.3 s CPU measured, lane u2d) */
    { "(?<=ab{250})b*", NULL, -1, -1, true, 31879, 31627, 31879 },
    { "(?<=ab{260})b*", ">32000 states", -1, -1, true, 0, 0, 0 },
};
enum { NCOUNTS = (int)(sizeof counts / sizeof counts[0]) };

/* ---- the test row and the hook ------------------------------------------ */

/* The row a lookaround is pointed at: the checker host, VM-inline (unused,
 * the rows are restored before the compile reads them again). */
static const PcrecLookRow chk_row = {
    "product-test", 0, "test-local (tests/core/product_check.c)", NULL,
    LOOK_BUILD_LOOK, LOOK_DFA_CHECKER, LOOK_VM_INLINE, ENGM_VM, LOOK_REACH_WIDTHS,
    NULL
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
 * position's accept read in its view, under the atom of the byte AFTER it,
 * and the step taken FROM that view (r154 EOL-VIEW-UNCHECKED: the emitter
 * steps a final newline through the EOL view's row). */
static int fwd_end_from(const Dfa *d, int start, const uint8_t *s, int n,
                        int from)
{
    int last = -1, S = start;
    for (int pos = from; S >= 0; pos++) {
        int v = view_at(d, S, pos, s, n), u = atom_at(d, s, n, pos);
        if (pcrec_dfa_view_accept(d, v, u))
            last = pos - pcrec_dfa_view_adist(d, v, u);
        if (pos == n) break;
        S = d->st[v].tr[d->clsmap[s[pos]]];
    }
    return last;
}

/* ... from offset 0, `start` the machine's `s0`. */
static int fwd_end(const Dfa *d, int start, const uint8_t *s, int n)
{
    return fwd_end_from(d, start, s, n, 0);
}

/* [CHECKERS] U2c-3 THE RUN-TIME PRIMING, as checkers.md §3.6 states the
 * emitted scan does it: the NFA's priming table stepped from row 0 over the
 * `before` bytes the direction reads (forward s[max(0, from - before) ..
 * from) left to right; reverse s[e .. min(n, e + before)) right to left;
 * `before` -1 = the whole side), giving the row the start-index column is
 * read at. Row 0 when the NFA has no priming table. */
static int prime_row(const PcrecPrime *pt, const uint8_t *s, int n, int at,
                     bool reverse)
{
    if (!pt) return 0;
    int r = 0;
    if (!reverse) {
        int lo = pt->before < 0 || pt->before > at ? 0 : at - pt->before;
        for (int i = lo; i < at; i++) r = pt->tr[(size_t)r * (size_t)pt->ncls + pt->clsmap[s[i]]];
    } else {
        int hi = pt->before < 0 || pt->before > n - at ? n : at + pt->before;
        for (int i = hi - 1; i >= at; i--) r = pt->tr[(size_t)r * (size_t)pt->ncls + pt->clsmap[s[i]]];
    }
    return r;
}

/* The forward start state at `from` (`s0` at the subject's start, else the
 * start-index column at the primed row and the previous byte's atom). */
static int fwd_seed(Ctx *cx, const Dfa *d, const Nfa *nfa, const uint8_t *s,
                    int n, int from)
{
    if (from == 0) return d->s0;
    return pcrec_dfa_seed_of(cx, d, prime_row(nfa->prime, s, n, from, false),
                             d->catom[d->clsmap[s[from - 1]]]);
}

/* The reverse scan from `e` down to 0: the least `pos + adist`. It starts in
 * the start state at `e` (the END state when e == n: the reverse INIT
 * boundary, where `\z`/`$` pass and no lookbehind obligation resolves), and
 * at EVERY position, as the emitter's reverse loop does (r154
 * EOL-VIEW-UNCHECKED), reads and steps from the state's POSITION view,
 * each accept under the atom of the byte BEFORE it; at subject position 0,
 * the termination, it reads the EDGE ACCEPT (checkers.md §3.4, r153
 * REV-EDGE). */
/* [CHECKERS] U2d the reverse walk's BYTES BEFORE reach (checkers.md
 * §3.9's lower bound): the widest UPCOMING-side checker of the reverse NFA
 * (a lookbehind), -1 when one is unbounded, 0 with none. */
static int rev_before(const Nfa *nfa)
{
    int w = 0;
    for (int c = 0; c < nfa->nchk; c++) {
        if ((ChkSide)nfa->chks[c].side != CHK_UPCOMING) continue;
        if (nfa->chks[c].m->reach < 0) return -1;
        if (nfa->chks[c].m->reach > w) w = nfa->chks[c].m->reach;
    }
    return w;
}

/* The reverse scan from `e` for a search from `from`: the least
 * `pos + adist`. ADMIT from `e` down to `from` (recording there too), then
 * [CHECKERS] U2d the switch `SW` once (`pcrec_dfa_twin`, -1 = STOP) and
 * the RESOLVE phase down to the lower bound `max(0, from - before)`
 * (checkers.md §3.9), recording at every position; the EDGE ACCEPT only
 * where the walk reaches subject position 0. `from` 0 has no RESOLVE
 * phase. */
static int rev_start_from(Ctx *cx, const Dfa *d, const Nfa *nfa,
                          const uint8_t *s, int n, int e, int from)
{
    /* [CHECKERS] U2c-3 the reverse start is PRIMED over [e, e + before)
     * (checkers.md §3.6, §3.9's priming row) through the column */
    int S = e == n ? d->s0
                   : pcrec_dfa_seed_of(cx, d, prime_row(nfa->prime, s, n, e, true),
                                       atom_at(d, s, n, e));
    if (S < 0) return -1;
    const int before = rev_before(nfa);
    const int lo = before < 0 || before >= from ? 0 : from - before;
    int best = -1;
    for (int pos = e; S >= 0; pos--) {
        S = view_at(d, S, pos, s, n);
        int u = atom_at(d, s, n, pos - 1);
        int c = -1;
        if (pos == 0) {
            int ed = pcrec_dfa_view_edge(d, S, u);
            if (ed >= 0) c = ed;
        } else if (pcrec_dfa_view_accept(d, S, u)) {
            c = pcrec_dfa_view_adist(d, S, u);
        }
        if (c >= 0 && (best < 0 || pos + c < best)) best = pos + c;
        if (pos == lo) break;
        if (pos == from && (S = pcrec_dfa_twin(d, S)) < 0) break;
        S = d->st[S].tr[d->clsmap[s[pos - 1]]];
    }
    return best;
}

/* ... from 0: no RESOLVE phase (nothing lies below `search_from`). */
static int rev_start(Ctx *cx, const Dfa *d, const Nfa *nfa, const uint8_t *s,
                     int n, int e)
{
    return rev_start_from(cx, d, nfa, s, n, e, 0);
}

/* [CHECKERS] U2d one FIND-ALL over `s`, as libpcre2's iteration does it
 * (pcre2demo's loop: after an empty match at `p`, retry at `p` with
 * ANCHORED|NOTEMPTY_ATSTART; on failure advance one byte and search),
 * written as "(s,e)" pairs into `out`; returns false when a reference call
 * is inconclusive. With `code` NULL the machines answer instead: the
 * search from `from` (its end) and the reverse pass from that end down to
 * `from` (its start), the notempty root for the retry (start `p`). */
typedef struct { const Dfa *fd, *ne, *rd; const Nfa *fn, *rn; } FindAll;
static bool find_all(Ctx *cx, const FindAll *fa, void *code, void *md,
                     const uint8_t *s, int n, char *out, size_t cap)
{
    size_t len = 0;
    out[0] = 0;
    int from = 0;
    bool retry = false;
    for (int guard = 0; from <= n && guard < 4 * n + 8; guard++) {
        int ms, me;
        if (code) {
            p2_run_from(code, md, s, n, from,
                        retry ? P2_ANCHORED | P2_NOTEMPTY_ATSTART : 0, &ms, &me);
            if (ms == P2_INCONCLUSIVE) return false;
        } else if (retry) {
            me = fwd_end_from(fa->ne, fwd_seed(cx, fa->ne, fa->fn, s, n, from), s, n, from);
            ms = me >= 0 ? from : -1;
        } else {
            me = fwd_end_from(fa->fd, fwd_seed(cx, fa->fd, fa->fn, s, n, from), s, n, from);
            ms = me >= 0 ? rev_start_from(cx, fa->rd, fa->rn, s, n, me, from) : -1;
        }
        if (me < 0) {
            if (!retry) break;
            retry = false;
            from++;
            continue;
        }
        len += (size_t)snprintf(out + len, len < cap ? cap - len : 0, "(%d,%d)", ms, me);
        if (len >= cap) break;
        retry = me == ms;
        from = me;
    }
    return true;
}

/* ---- one pattern --------------------------------------------------------- */

enum { M_SEARCH, M_SEARCH_RAW, M_REVERSE, M_HERE, M_RETRY, M_MARKED,
       M_SEARCH_FROM, M_HERE_FROM, M_RETRY_FROM, M_REVERSE_FROM, M_FINDALL,
       M_N };
static const char *const mname[M_N] = {
    "search", "search-unminimized", "reverse", "match-here", "retry", "marked",
    /* [CHECKERS] U2c-3 every startpos 1..n through the priming table and
     * the start-index column (checkers.md §3.6, §3.10's PRIME sites) */
    "search@from", "match-here@from", "retry@from",
    /* [CHECKERS] U2d the reverse pass from every nonzero start position
     * (ADMIT to `search_from`, the switch, RESOLVE to the lower bound), and
     * find-all composed of search, reverse and retry (checkers.md §3.9) */
    "reverse@from", "find-all"
};

/* One machine's line: subjects compared, wrong, POSITIVES (libpcre2 found a
 * match: a line with none passes for an always-reject machine, r153
 * ZERO-POSITIVE, so it is a NOTE and never counted) and INCONCLUSIVE
 * subjects, whose reference call hit a limit (P2-ERRORS): not compared,
 * counted per line. ("skipped" is the summary's word for a CASE libpcre2
 * does not compile, r154 INCONCLUSIVE-PATH: one word per meaning.) */
typedef struct { long cases, bad, pos, inc; char first[160]; } Tally;

static void tally(Tally *t, bool ok, const char *subj, int got, int want)
{
    if (want == P2_INCONCLUSIVE) { t->inc++; return; }
    t->cases++;
    if (want >= 0) t->pos++;
    if (ok) return;
    if (t->bad++ == 0)
        snprintf(t->first, sizeof t->first, "subject \"%s\": got %d, libpcre2 %d",
                 subj, got, want);
}

/* The current case's heap builds and libpcre2 handles, owned by main and
 * freed there after the driver returns, on BOTH paths (coding.md §1.6's
 * CALLER-OWNS rule, r154 DECLINE-ROW): a refusal is a `pcrec_ctx_fail`
 * longjmp out of a build, which leaves run_case mid-way and strands every
 * local it held. */
typedef struct {
    Nfa   fn, mn, en, rn;
    Dfa   fd, fr, ad, ne, md2, rd;
    void *code, *md;
} Builds;
static Builds B;

/* Frees the current case's builds and handles and clears them. */
static void builds_free(void)
{
    Nfa *ns[] = { &B.fn, &B.mn, &B.en, &B.rn };
    for (size_t i = 0; i < sizeof ns / sizeof ns[0]; i++) free(ns[i]->st);
    Dfa *ds[] = { &B.fd, &B.fr, &B.ad, &B.ne, &B.md2, &B.rd };
    for (size_t i = 0; i < sizeof ds / sizeof ds[0]; i++) { free(ds[i]->st); free(ds[i]->tab); }
    if (B.md) p2_md_free(B.md);
    if (B.code) p2_code_free(B.code);
    memset(&B, 0, sizeof B);
}

/* Builds every machine of the current case from `root` into `B` and checks
 * it. */
static void run_case(Ctx *cx, Ast *root)
{
    const Case *k = cur;
    int erc; size_t eoff;
    void *code = B.code = p2_compile((const uint8_t *)k->pat, strlen(k->pat), 0, &erc, &eoff, NULL);
    if (!code) {
        printf("SKIP: %s: libpcre2 does not compile it (error %d)\n", k->pat, erc);
        skip_n++;
        return;
    }
    void *md = B.md = p2_md(code, NULL);

    SaveList sl = { .n = 0 };
    pcrec_ast_visit(root, save_look, &sl);
    for (int i = 0; i < sl.n; i++) sl.v[i].a->u.look.row = &chk_row;

    /* forward: the wrapped product, as the driver's ENG_UNANCH build */
    Nfa *fn = &B.fn, *mn = &B.mn, *en = &B.en, *rn = &B.rn;
    Dfa *fd = &B.fd, *fr = &B.fr, *ad = &B.ad, *ne = &B.ne, *md2 = &B.md2, *rd = &B.rd;
    pcrec_build_nfa(cx, root, fn, false, false, &pcrec_nfa_lower_product);
    bool built_chk = fn->nchk > 0;
    pcrec_nfa_wrap_unanchored(cx, fn, PCREC_WRAP_GATE_COMPILE);
    pcrec_build_min_dfa(cx, &pcrec_bs_search, fn, fd, fn->start);
    pcrec_build_dfa(cx, fn, fr, true, false, PCREC_MAX_DFA_STATES_TABLE,
                    PCREC_MAX_TABLE_ENTRIES, fn->start, false);
    pcrec_build_min_dfa(cx, &pcrec_bs_match_here, fn, ad, fn->anch_start);
    ne->notempty = true;
    pcrec_build_min_dfa(cx, &pcrec_bs_retry, fn, ne, fn->anch_start);
    /* the marked walk over the unwrapped product (no tail: d stays 0); the
     * width walk reads the PLAIN product NFA, before marking (r153
     * WIDTH-INPUT: walking the marked one let a mark_distances defect
     * read as a width failure) */
    pcrec_build_nfa(cx, root, mn, false, false, &pcrec_nfa_lower_product);
    long long pmin, pmax, emin, emax;
    pcrec_width_walk(cx, mn, &pmin, &pmax);
    int top = pcrec_nfa_mark_distances(cx, mn, 0);
    pcrec_build_min_dfa(cx, &pcrec_bs_match_here, mn, md2, mn->anch_start);
    /* reverse: none on a start-anchored host, whose route (ENG_ATTEMPT,
     * `pcrec_nfa_has_bot`) builds no reverse machine (r153 CHECK-SHAPES) */
    pcrec_build_nfa(cx, root, rn, true, false, &pcrec_nfa_lower_product);
    const bool has_rev = !pcrec_nfa_has_bot(rn);
    bool rev_cons = false;
    for (int c = 0; c < rn->nchk; c++)
        rev_cons |= (ChkSide)rn->chks[c].side == CHK_CONSUMED;
    if (has_rev) pcrec_build_min_dfa(cx, &pcrec_bs_reverse, rn, rd, rn->start);
    /* width: the product NFA's walk equals the ERASE NFA's */
    pcrec_build_nfa(cx, root, en, false, false, &pcrec_nfa_lower_erase);
    pcrec_width_walk(cx, en, &emin, &emax);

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
        int g = fwd_end(fd, fd->s0, s, n);
        tally(&t[M_SEARCH], g == pe, buf, g, pe);
        g = fwd_end(fr, fr->s0, s, n);
        tally(&t[M_SEARCH_RAW], g == pe, buf, g, pe);
        g = fwd_end(ad, ad->s0, s, n);
        tally(&t[M_HERE], g == ae, buf, g, ae);
        g = fwd_end(ne, ne->s0, s, n);
        tally(&t[M_RETRY], g == re, buf, g, re);
        g = fwd_end(md2, md2->s0, s, n);
        tally(&t[M_MARKED], g == ae, buf, g, ae);
        /* [CHECKERS] U2c-3 a consumed-side reverse checker (a lookahead) is
         * primed now, so every end is reached (the RESOLVE phase below
         * `search_from` is U2d's, and from 0 there is nothing below) */
        if (has_rev && pe >= 0 && ps >= 0) {
            g = rev_start(cx, rd, rn, s, n, pe);
            tally(&t[M_REVERSE], g == ps, buf, g, ps);
        } else if (has_rev && pe == P2_INCONCLUSIVE) {
            t[M_REVERSE].inc++;   /* its reference is the search's (r154) */
        }
        /* [CHECKERS] U2c-3 every startpos past 0: the forward machines
         * started from the column at the primed row (one line per machine;
         * a subject counts once per startpos) */
        for (int from = 1; from <= n; from++) {
            snprintf(buf + n, sizeof buf - (size_t)n, "@%d", from);
            p2_run_from(code, md, s, n, from, 0, &ps, &pe);
            p2_run_from(code, md, s, n, from, P2_ANCHORED, &as, &ae);
            p2_run_from(code, md, s, n, from, P2_ANCHORED | P2_NOTEMPTY_ATSTART,
                        &rs, &re);
            g = fwd_end_from(fd, fwd_seed(cx, fd, fn, s, n, from), s, n, from);
            tally(&t[M_SEARCH_FROM], g == pe, buf, g, pe);
            g = fwd_end_from(ad, fwd_seed(cx, ad, fn, s, n, from), s, n, from);
            tally(&t[M_HERE_FROM], g == ae, buf, g, ae);
            g = fwd_end_from(ne, fwd_seed(cx, ne, fn, s, n, from), s, n, from);
            tally(&t[M_RETRY_FROM], g == re, buf, g, re);
            /* [CHECKERS] U2d the reverse pass from libpcre2's end for this
             * start position, through the switch */
            if (has_rev && pe >= 0 && ps >= 0) {
                g = rev_start_from(cx, rd, rn, s, n, pe, from);
                tally(&t[M_REVERSE_FROM], g == ps, buf, g, ps);
            } else if (has_rev && pe == P2_INCONCLUSIVE) {
                t[M_REVERSE_FROM].inc++;
            }
        }
        buf[n] = 0;
        /* [CHECKERS] U2d find-all, the machines composed as the emitted
         * iterator composes them, against libpcre2's own iteration */
        if (has_rev) {
            char want[512], got[512];
            const FindAll fa = { fd, ne, rd, fn, rn };
            if (!find_all(cx, &fa, code, md, s, n, want, sizeof want)) {
                t[M_FINDALL].inc++;
            } else {
                find_all(cx, &fa, NULL, NULL, s, n, got, sizeof got);
                Tally *tf = &t[M_FINDALL];
                tf->cases++;
                if (want[0]) tf->pos++;
                if (strcmp(want, got) != 0 && tf->bad++ == 0)
                    snprintf(tf->first, sizeof tf->first,
                             "subject \"%.20s\": got %.50s, libpcre2 %.50s", buf, got, want);
            }
        }
    }

    for (int m = 0; m < M_N; m++) {
        if (t[m].bad == 0 && t[m].pos > 0) {
            printf("PASS: %-46s %-18s %ld subjects, %ld positive, %ld inconclusive\n",
                   k->pat, mname[m], t[m].cases, t[m].pos, t[m].inc);
            pass_n++;
        } else if (t[m].bad == 0) {
            /* the reason by CAUSE, first match (r154 INCONCLUSIVE-PATH) */
            printf("NOTE: %-46s %-18s %s (%ld inconclusive)\n", k->pat, mname[m],
                   (m == M_REVERSE || m == M_REVERSE_FROM || m == M_FINDALL) && !has_rev
                       ? "no reverse machine (a start anchor: ENG_ATTEMPT's route)"
                   : t[m].cases == 0 && t[m].inc > 0
                       ? "no subject compared: every reference call inconclusive"
                   : t[m].cases == 0
                       ? "no subject compared"
                       : "no positive subject: green for an always-reject machine, not counted",
                   t[m].inc);
            note_n++;
        } else {
            fprintf(stderr, "FAIL: %s %s: %ld of %ld wrong; first %s\n", k->pat,
                    mname[m], t[m].bad, t[m].cases, t[m].first);
            fail_n++;
        }
    }
    if (built_chk == (k->kind == CK_PLAIN)) {
        fprintf(stderr, "FAIL: %s: %s\n", k->pat,
                k->kind == CK_PLAIN ? "a checker lowered in a checker-free control"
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
    /* [CHECKERS] U2c-3 the machine-fact record (checkers.md §3.10) against
     * the checker lists (`primed`/`resolves`) and a read of every view
     * through PR-4's accessor (`dist_accepts`), on the forward search and
     * the reverse machine; and the column's row 0 IS `s1u[]` (§3.6). */
    {
        const Dfa *fm[2] = { fd, rd };
        const Nfa *fnn[2] = { fn, rn };
        bool ok = true;
        for (int i = 0; i < (has_rev ? 2 : 1); i++) {
            bool cons = false, upc = false, dist = false;
            for (int c = 0; c < fnn[i]->nchk; c++) {
                cons |= (ChkSide)fnn[i]->chks[c].side == CHK_CONSUMED;
                upc  |= (ChkSide)fnn[i]->chks[c].side == CHK_UPCOMING;
            }
            for (int st = 0; st < fm[i]->n; st++)
                for (int u = 0; u < fm[i]->natoms; u++)
                    dist |= pcrec_dfa_view_adist(fm[i], st, u) != 0;
            ok &= pcrec_dfa_primed(fm[i]) == cons &&
                  pcrec_dfa_resolves(fm[i]) == upc &&
                  pcrec_dfa_dist_accepts(fm[i]) == dist &&
                  (fnn[i]->prime != NULL) == cons &&
                  (fm[i]->seedcol != NULL) == cons;
            for (int u = 0; u < fm[i]->natoms; u++)
                ok &= pcrec_dfa_seed_of(cx, fm[i], 0, u) == fm[i]->s1u[u];
            /* [CHECKERS] U2e the decline rows (dfa.c `decline_rows[]`)
             * against checkers.md 3.10's site list, stated HERE by hand and
             * read against the checker list (not the fact record): every
             * seed/landing/cover-entry site reads `primed`, LOCATE's rev-end
             * reads `resolves`, the cover's accept reads `dist_accepts` */
            {
                static const struct { PcrecDeclineSite s; char fact; } want[] = {
                    { PCREC_DSITE_RESEED, 'p' },      { PCREC_DSITE_WINDOW_RESEED, 'p' },
                    { PCREC_DSITE_PINNED, 'p' },      { PCREC_DSITE_LANDING, 'p' },
                    { PCREC_DSITE_SCAN_HEAD, 'p' },   { PCREC_DSITE_REV_END, 'r' },
                    { PCREC_DSITE_COVER_ENTRY, 'p' }, { PCREC_DSITE_COVER_ACCEPT, 'd' },
                };
                _Static_assert(sizeof want / sizeof want[0] == PCREC_DSITE_N,
                               "one expectation per declared decline site");
                for (size_t w = 0; w < sizeof want / sizeof want[0]; w++) {
                    const bool exp = want[w].fact == 'p' ? cons
                                   : want[w].fact == 'r' ? upc : dist;
                    if (pcrec_dfa_site_declines(fm[i], want[w].s) != exp) {
                        fprintf(stderr, "FAIL: %s: decline site %s reads the "
                                "wrong fact (machine %d)\n", k->pat,
                                pcrec_dfa_site_name(want[w].s), i);
                        ok = false;
                    }
                }
                /* the dead-start column reader: a dead cell in ANY row */
                bool dead = false;
                const int nr = fnn[i]->prime ? fnn[i]->prime->nrows : 1;
                for (int r = 0; r < nr; r++)
                    for (int u = 0; u < fm[i]->natoms; u++)
                        dead |= pcrec_dfa_seed_of(cx, fm[i], r, u) < 0;
                ok &= pcrec_dfa_seedcol_has_dead(fm[i]) == (dead && cons);
            }
            /* [CHECKERS] U2e ACCEPT-UNIFORM: a state's accept is uniform iff
             * every view's accept, adist and edge equal view 0's (the three
             * members stated by hand); `dist_only` counts the states whose
             * accept bits agree and whose distance does not, the states a
             * compare of `accept` alone would misread */
            for (int st = 0; st < fm[i]->n; st++) {
                const DState *ds = &fm[i]->st[st];
                bool uni = true, acc_same = true;
                for (int u = 1; u < fm[i]->natoms; u++) {
                    acc_same &= ds->up[u].accept == ds->up[0].accept;
                    uni &= ds->up[u].accept == ds->up[0].accept &&
                           ds->up[u].adist == ds->up[0].adist &&
                           ds->up[u].edge == ds->up[0].edge;
                }
                dist_only += acc_same && !uni;
                ok &= pcrec_dstate_accept_uniform(fm[i], ds) == uni;
            }
            /* [CHECKERS] U2d the phase and the switch exist only on the
             * reverse machine of a build with an upcoming checker; a twin is
             * a RESOLVE state, a RESOLVE state has no switch */
            for (int st = 0; st < fm[i]->n; st++) {
                const int w = pcrec_dfa_twin(fm[i], st);
                const bool res = pcrec_dfa_phase(fm[i], st) == PCREC_PHASE_RESOLVE;
                ok &= (!res && w < 0) || (i == 1 && upc);
                ok &= w < 0 || (!res && pcrec_dfa_phase(fm[i], w) == PCREC_PHASE_RESOLVE);
            }
        }
        if (ok) {
            pass_n++;
            printf("PASS: %-46s facts primed %d/%d resolves %d/%d dist %d/%d rows %d/%d\n",
                   k->pat, pcrec_dfa_primed(fd), has_rev && pcrec_dfa_primed(rd),
                   pcrec_dfa_resolves(fd), has_rev && pcrec_dfa_resolves(rd),
                   pcrec_dfa_dist_accepts(fd), has_rev && pcrec_dfa_dist_accepts(rd),
                   fn->prime ? fn->prime->nrows : 1,
                   has_rev && rn->prime ? rn->prime->nrows : 1);
        } else {
            fprintf(stderr, "FAIL: %s: the machine-fact record or the column's "
                    "row 0 disagrees with the checker list\n", k->pat);
            fail_n++;
        }
    }
    int nres = 0;
    for (int st = 0; st < rd->n; st++)
        nres += pcrec_dfa_phase(rd, st) == PCREC_PHASE_RESOLVE;
    printf("INFO: %-46s states search %d (unminimized %d) reverse %d "
           "(resolve %d) match-here %d retry %d atoms %d\n", k->pat, fd->n, fr->n,
           rd->n, nres, ad->n, ne->n, fd->natoms);

    for (int i = 0; i < sl.n; i++) sl.v[i].a->u.look.row = sl.v[i].row;
}

/* [CHECKERS] U2c-2 an optional decline row's build (CK_OPTDECLINE): the
 * forward product NFA, wrapped, and ONE build, the OPTIONAL match-here row
 * (the driver's own order builds the mandatory search first, which refuses
 * first and would hide it). Reads the machine's `overflowed` and the
 * compile's charge total after it. */
static bool opt_overflowed;
static long long opt_charged;
/* [CHECKERS] U2c-3 a count row's (CK_COUNT) build charge and priming rows */
static long long count_charged;
static int count_rows;
/* [CHECKERS] U2d the count row being run (its `rev` picks the machine) */
static const CountCase *count_cur;

/* Builds the forward search of a count row (CK_COUNT): the wrapped product
 * NFA through the search row, the charge read around it. */
static void run_count(Ctx *cx, Ast *root)
{
    SaveList sl = { .n = 0 };
    pcrec_ast_visit(root, save_look, &sl);
    for (int i = 0; i < sl.n; i++) sl.v[i].a->u.look.row = &chk_row;
    const long long before = cx->subset_elems;
    if (count_cur->rev) {   /* [CHECKERS] U2d the reverse machine alone */
        pcrec_build_nfa(cx, root, &B.rn, true, false, &pcrec_nfa_lower_product);
        pcrec_build_min_dfa(cx, &pcrec_bs_reverse, &B.rn, &B.rd, B.rn.start);
    } else {
        pcrec_build_nfa(cx, root, &B.fn, false, false, &pcrec_nfa_lower_product);
        pcrec_nfa_wrap_unanchored(cx, &B.fn, PCREC_WRAP_GATE_COMPILE);
        pcrec_build_min_dfa(cx, &pcrec_bs_search, &B.fn, &B.fd, B.fn.start);
    }
    count_charged = cx->subset_elems - before;
    count_rows = B.fn.prime ? B.fn.prime->nrows : 1;
    for (int i = 0; i < sl.n; i++) sl.v[i].a->u.look.row = sl.v[i].row;
}

static void run_optdecline(Ctx *cx, Ast *root)
{
    SaveList sl = { .n = 0 };
    pcrec_ast_visit(root, save_look, &sl);
    for (int i = 0; i < sl.n; i++) sl.v[i].a->u.look.row = &chk_row;
    pcrec_build_nfa(cx, root, &B.fn, false, false, &pcrec_nfa_lower_product);
    pcrec_nfa_wrap_unanchored(cx, &B.fn, PCREC_WRAP_GATE_COMPILE);
    pcrec_build_min_dfa(cx, &pcrec_bs_match_here, &B.fn, &B.ad, B.fn.anch_start);
    opt_overflowed = B.ad.overflowed;
    opt_charged = cx->subset_elems;
    /* the build's [SEL-1] record is the optional site caller's to restore
     * (compile.c, as at `build_anchored_dfa`); the VM compile after the
     * hook reads none of it */
    cx->dfa_overflowed = false;
    cx->dfa_overflow_why[0] = 0;
    for (int i = 0; i < sl.n; i++) sl.v[i].a->u.look.row = sl.v[i].row;
}

/* [CHECKERS] U2e a CK_UTF8 case: the forward search product built under
 * `-e utf8` (its checkers through the wrap's gate NONE, §3.1), simulated
 * from EVERY character boundary through the priming table (the `@from`
 * rule), against libpcre2 compiled with PCRE2_UTF, over every subject of
 * up to 5 characters of `alpha` (its characters, UTF-8). */
#define P2_UTF 0x00080000u
static void run_utf8(Ctx *cx, Ast *root)
{
    const Case *k = cur;
    int erc; size_t eoff;
    void *code = B.code = p2_compile((const uint8_t *)k->pat, strlen(k->pat), P2_UTF,
                                     &erc, &eoff, NULL);
    if (!code) {
        printf("SKIP: %s: libpcre2 does not compile it (error %d)\n", k->pat, erc);
        skip_n++;
        return;
    }
    void *md = B.md = p2_md(code, NULL);
    /* the compose hook runs BEFORE the pipeline's encoding lowering, so the
     * tree is lowered here (in place); the pipeline lowers it again after
     * the hook, so the compile that follows is not read: a CK_UTF8 case's
     * verdict is this line alone (main ignores its compile's result) */
    root = pcrec_lower_enc(cx, root);
    SaveList sl = { .n = 0 };
    pcrec_ast_visit(root, save_look, &sl);
    for (int i = 0; i < sl.n; i++) sl.v[i].a->u.look.row = &chk_row;
    Nfa *fn = &B.fn;
    Dfa *fd = &B.fd;
    pcrec_build_nfa(cx, root, fn, false, false, &pcrec_nfa_lower_product);
    const bool built_chk = fn->nchk > 0;
    /* the HOST's gate is NONE here too: every CK_UTF8 pattern is
     * non-nullable, so the artifact's COMPILE gate is the omission, whose
     * self-check reads the `nullable` fact this hook runs before */
    pcrec_nfa_wrap_unanchored(cx, fn, PCREC_WRAP_GATE_NONE);
    pcrec_build_min_dfa(cx, &pcrec_bs_search, fn, fd, fn->start);
    /* the characters of `alpha` */
    const char *ch[8];
    int chl[8], nch = 0;
    for (const char *a = k->alpha; *a && nch < 8; ) {
        int l = ((unsigned char)*a < 0x80) ? 1 : ((unsigned char)*a < 0xe0) ? 2
              : ((unsigned char)*a < 0xf0) ? 3 : 4;
        ch[nch] = a; chl[nch++] = l; a += l;
    }
    Tally t;
    memset(&t, 0, sizeof t);
    int idx[5];
    for (int len = 0; len <= 5; len++) {
        long tot = 1;
        for (int i = 0; i < len; i++) tot *= nch;
        for (long w = 0; w < tot; w++) {
            uint8_t s[32];
            int n = 0, bnd[8], nb = 0;
            long r = w;
            for (int i = 0; i < len; i++) { idx[i] = (int)(r % nch); r /= nch; }
            for (int i = 0; i < len; i++) {
                bnd[nb++] = n;
                memcpy(s + n, ch[idx[i]], (size_t)chl[idx[i]]);
                n += chl[idx[i]];
            }
            bnd[nb++] = n;
            char buf[40];
            memcpy(buf, s, (size_t)n);
            buf[n] = 0;
            for (int b = 0; b < nb; b++) {
                int ps, pe;
                p2_run_from(code, md, s, n, bnd[b], 0, &ps, &pe);
                if (pe == P2_INCONCLUSIVE) { t.inc++; continue; }
                int g = fwd_end_from(fd, fwd_seed(cx, fd, fn, s, n, bnd[b]), s, n, bnd[b]);
                tally(&t, g == pe, buf, g, pe);
            }
        }
    }
    if (!built_chk) {
        fprintf(stderr, "FAIL: %s: no checker lowered\n", k->pat);
        fail_n++;
    } else if (t.bad == 0 && t.pos > 0 && t.inc == 0) {
        printf("PASS: %-46s %-18s %ld subjects, %ld positive\n", k->pat,
               "utf8-search@from", t.cases, t.pos);
        pass_n++;
    } else {
        fprintf(stderr, "FAIL: %s utf8-search@from: %ld of %ld wrong (%ld positive, "
                "%ld inconclusive); first %s\n", k->pat, t.bad, t.cases, t.pos, t.inc,
                t.bad ? t.first : "-");
        fail_n++;
    }
    for (int i = 0; i < sl.n; i++) sl.v[i].a->u.look.row = sl.v[i].row;
}

static Ast *hook(Ctx *cx, Ast *root)
{
    if (!hook_ran) {
        hook_ran = true;
        if (cur->kind == CK_UTF8) run_utf8(cx, root);
        else if (cur->kind == CK_OPTDECLINE) run_optdecline(cx, root);
        else if (cur->kind == CK_COUNT) run_count(cx, root);
        else run_case(cx, root);
    }
    return root;
}

/* r154 DECLINE-ROW, r155 FIXES-1: a decline row's allocation bound, the
 * CHILD's own, so the K7-vs-allocation-failure verdict depends on no runner
 * `ulimit` (which a sanitizer run drops). The bound is growth_driver's
 * mechanism, tests/lib/heapcap.h's `set_cap`: RLIMIT_DATA, or under ASan
 * (-DGROWTH_HEAPCAP, linked with --wrap, set by run_core_tests.sh) a
 * live-heap budget, so the row RUNS on every build the suite runs. Linux
 * only: a Mac does not enforce RLIMIT_DATA, so on the Mac the row is
 * UNTESTED (an unbound child; K7 still refuses, the allocation-failure
 * half of the verdict is not witnessed there). And the least k a decline
 * row may have: S3797 (a charge added but not tested) still PASSES at
 * k = 20 under 2 GB and goes red from k = 22 (measured r154 under an
 * address-space bound; re-measured under this one, r155), so a smaller row
 * would pass every pin while witnessing nothing. */
#define DECLINE_CAP_BYTES (2000000000L)
#define DECLINE_MIN_K    22

/* The number of lookaheads `(?=` in `pat` (a decline row's k). */
static int count_looks(const char *pat)
{
    int k = 0;
    for (const char *p = pat; (p = strstr(p, "(?=")) != NULL; p += 3) k++;
    return k;
}

/* Runs decline row `ci` in a forked child under its own allocation bound:
 * PASS iff the compile refuses on K7's element budget. The child's heap
 * dies with it. */
static void decline_row(const Case *ci, const pcrec_options *o)
{
    int k = count_looks(ci->pat);
    if (k < DECLINE_MIN_K) {
        fprintf(stderr, "FAIL: %.46s...: k = %d lookaheads, below %d: cannot "
                "witness an untested charge under the child's bound\n",
                ci->pat, k, DECLINE_MIN_K);
        fail_n++;
        return;
    }
    fflush(stdout);
    fflush(stderr);
    pid_t pid = fork();
    if (pid < 0) { fprintf(stderr, "FAIL: decline row: fork failed\n"); fail_n++; return; }
    if (pid == 0) {
        if (set_cap((size_t)DECLINE_CAP_BYTES) != 0) _exit(3);
        pcrec_output out;
        pcrec_error err;
        memset(&out, 0, sizeof out);
        cur = ci;
        hook_ran = false;
        int rc = pcrec_compile_driver(ci->pat, o, &out, &err, NULL, NULL,
                                      hook, NULL, NULL, NULL);
        builds_free();
        bool k7 = rc != 0 && strstr(err.msg, "subset construction exceeds") &&
                  strstr(err.msg, "state-set elements");
        if (!k7) fprintf(stderr, "decline row: %s\n", rc ? err.msg : "compiled: no budget refusal");
        if (rc == 0) pcrec_output_free(&out);
        fflush(stderr);
        _exit(k7 ? 0 : 1);
    }
    int st = 0;
    if (waitpid(pid, &st, 0) == pid && WIFEXITED(st) && WEXITSTATUS(st) == 0) {
        printf("PASS: %.46s... declines on K7's budget (k = %d, child bound %ld bytes)\n",
               ci->pat, k, DECLINE_CAP_BYTES);
        pass_n++;
    } else {
        fprintf(stderr, "FAIL: %.46s...: no K7 refusal (child %s %d)\n", ci->pat,
                WIFSIGNALED(st) ? "signal" : "exit",
                WIFSIGNALED(st) ? WTERMSIG(st) : WEXITSTATUS(st));
        fail_n++;
    }
}

/* Runs optional decline row `ci` IN-PROCESS (CK_OPTDECLINE above) under an
 * in-process allocation bound, the decline row's 2 GB, lifted after the row:
 * a regression at k = 26 ends in an allocation failure (a FAIL), never a
 * box-wide blow-up. The builds are freed on both paths (builds_free). */
/* Runs count row `ci` (CK_COUNT above): PASS iff the search builds and its
 * charge lies in the row's window. */
static void count_row(const CountCase *ci, const pcrec_options *o)
{
    static Case kc;
    kc = (Case){ ci->pat, "", CK_COUNT };
    pcrec_output out;
    pcrec_error err;
    memset(&out, 0, sizeof out);
    cur = &kc;
    count_cur = ci;
    hook_ran = false;
    count_charged = -1;
    /* a refusal row reads the REFUSING SITE from the build trace (the
     * search build's own caps can refuse at the same count): stderr is a
     * pipe for the compile, the trace's few lines fit its buffer */
    int pfd[2] = { -1, -1 }, saved = -1;
    if ((ci->refuse || ci->rev) && pipe(pfd) == 0) {
        fflush(stderr);
        saved = dup(2);
        dup2(pfd[1], 2);
        setenv("PCREC_DFA_BUILD_TRACE", "1", 1);
    }
    int rc = pcrec_compile_driver(ci->pat, o, &out, &err, NULL, NULL,
                                  hook, NULL, NULL, NULL);
    char trace[8192] = "";
    if (saved >= 0) {
        unsetenv("PCREC_DFA_BUILD_TRACE");
        fflush(stderr);
        dup2(saved, 2);
        close(saved);
        close(pfd[1]);
        ssize_t got = read(pfd[0], trace, sizeof trace - 1);
        trace[got > 0 ? got : 0] = '\0';
        close(pfd[0]);
    }
    builds_free();
    if (rc == 0) pcrec_output_free(&out);
    /* a REFUSAL row: the compile must refuse naming the cap's count, AT
     * the priming row ([CHECKERS] U2d: a reverse row, AT the reverse build) */
    const char *site = ci->rev ? "site=reverse\trefused" : "site=priming-forward\trefused";
    if (ci->refuse) {
        if (rc != 0 && strstr(err.msg, ci->refuse) && strstr(trace, site)) {
            printf("PASS: %-46.46s count: refuses at the cap (%s)\n", ci->pat, ci->refuse);
            pass_n++;
        } else {
            fprintf(stderr, "FAIL: %.46s: count row: %s (want a refusal naming %s at "
                    "%s); trace: %.300s\n",
                    ci->pat, rc ? err.msg : "compiled", ci->refuse, site, trace);
            fail_n++;
        }
        return;
    }
    /* [CHECKERS] U2d a reverse row: the trace's reverse line, its exact
     * counts, and the charge window where the row states one */
    if (ci->rev) {
        const char *ln = strstr(trace, "site=reverse\tinterned=");
        int in = -1, res = -1, mn = -1;
        long long ch = -1;
        if (ln) sscanf(ln, "site=reverse\tinterned=%d\tcharged=%lld\tminimized=%d\tresolve=%d",
                       &in, &ch, &mn, &res);
        if (rc == 0 && hook_ran && in == ci->interned && res == ci->resolve &&
            mn == ci->minimized && (ci->lo < 0 || (ch >= ci->lo && ch <= ci->hi))) {
            printf("PASS: %-46.46s count: reverse interned %d (resolve %d), minimized %d, "
                   "charged %lld\n", ci->pat, in, res, mn, ch);
            pass_n++;
        } else {
            fprintf(stderr, "FAIL: %.46s: reverse count row: %s; interned %d (want %d), "
                    "resolve %d (want %d), minimized %d (want %d), charged %lld "
                    "(window [%lld, %lld])\n", ci->pat,
                    rc ? err.msg : hook_ran ? "compiled" : "hook not run",
                    in, ci->interned, res, ci->resolve, mn, ci->minimized, ch,
                    ci->lo, ci->hi);
            fail_n++;
        }
        return;
    }
    if (rc == 0 && hook_ran && count_charged >= ci->lo && count_charged <= ci->hi) {
        printf("PASS: %-46.46s count: charged %lld in [%lld, %lld], %d priming rows\n",
               ci->pat, count_charged, ci->lo, ci->hi, count_rows);
        pass_n++;
    } else {
        fprintf(stderr, "FAIL: %.46s: count row: %s; charged %lld, window [%lld, %lld]\n",
                ci->pat, rc ? err.msg : hook_ran ? "compiled" : "hook not run",
                count_charged, ci->lo, ci->hi);
        fail_n++;
    }
}

static void optdecline_row(const Case *ci, const pcrec_options *o)
{
    const long long cap = PCREC_MAX_SUBSET_ELEMS;
    int k = count_looks(ci->pat);
    if (set_cap((size_t)DECLINE_CAP_BYTES) != 0) {
        fprintf(stderr, "FAIL: optional decline row: the allocation bound could not be set\n");
        fail_n++;
        return;
    }
    pcrec_output out;
    pcrec_error err;
    memset(&out, 0, sizeof out);
    cur = ci;
    hook_ran = false;
    opt_overflowed = false;
    opt_charged = 0;
    int rc = pcrec_compile_driver(ci->pat, o, &out, &err, NULL, NULL,
                                  hook, NULL, NULL, NULL);
    builds_free();
    if (rc == 0) pcrec_output_free(&out);
    (void)set_cap(0);
    if (rc == 0 && hook_ran && opt_overflowed && opt_charged > cap && opt_charged < 2 * cap) {
        printf("PASS: %.46s... optional row declines mid-closure (k = %d, charged %lld in (K7, 2 x K7))\n",
               ci->pat, k, opt_charged);
        pass_n++;
    } else {
        fprintf(stderr, "FAIL: %.46s...: optional row (k = %d): %s; overflowed %d, charged %lld "
                "(K7 %lld; must lie in (K7, 2 x K7))\n", ci->pat, k,
                rc ? err.msg : hook_ran ? "compiled" : "hook not run",
                (int)opt_overflowed, opt_charged, cap);
        fail_n++;
    }
}

int main(int argc, char **argv)
{
    Case one = { argc > 2 ? argv[1] : NULL, argc > 2 ? argv[2] : NULL,
                 argc > 3 && strcmp(argv[3], "plain") == 0 ? CK_PLAIN
                 : argc > 3 && strcmp(argv[3], "decline") == 0 ? CK_DECLINE
                 : argc > 3 && strcmp(argv[3], "optdecline") == 0 ? CK_OPTDECLINE
                 : CK_PRODUCT };
    /* `product_check optdecline`: the optional decline rows alone (the
     * memory gate's valgrind run, docs/testing.md) */
    const bool only_opt = argc == 2 && strcmp(argv[1], "optdecline") == 0;
    /* [CHECKERS] U2d `product_check counts`: the COUNT rows alone (the
     * lane's n/2n/4n and decline-time measurements) */
    const bool only_counts = argc == 2 && strcmp(argv[1], "counts") == 0;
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
        if (ci->kind == CK_UTF8) o.encoding = PCREC_ENC_UTF8;
        if (only_opt && ci->kind != CK_OPTDECLINE) continue;
        if (only_counts) break;
        if (ci->kind == CK_DECLINE) { decline_row(ci, &o); continue; }
        if (ci->kind == CK_OPTDECLINE) { optdecline_row(ci, &o); continue; }
        cur = ci;
        hook_ran = false;
        memset(&out, 0, sizeof out);
        int rc = pcrec_compile_driver(ci->pat, &o, &out, &err, NULL, NULL,
                                      hook, NULL, NULL, NULL);
        builds_free();   /* both paths: a refusal strands them (DECLINE-ROW) */
        if (rc != 0 && ci->kind == CK_UTF8 && hook_ran) continue;   /* run_utf8's note */
        if (rc != 0) {
            fprintf(stderr, "FAIL: %s: compile: %s\n", ci->pat, err.msg);
            fail_n++;
            continue;
        }
        pcrec_output_free(&out);
        if (!hook_ran) { fprintf(stderr, "FAIL: %s: hook not run\n", ci->pat); fail_n++; }
    }
    for (int i = 0; !one.pat && !only_opt && i < NCOUNTS; i++) {
        pcrec_options o;
        pcrec_default_options(&o);
        o.engine = PCREC_ENGINE_VM;
        o.features = "all";
        count_row(&counts[i], &o);
    }
    printf("INFO: accept-uniform: %d states agree in accept and differ in distance or edge\n", dist_only);
    printf("product_check: %d passed, %d failed, %d skipped, %d notes\n",
           pass_n, fail_n, skip_n, note_n);
    return fail_n ? 1 : 0;
}
