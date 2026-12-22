/* tests/core/product_check.c — [CHECKERS] U2b: the checker-product
 * mechanism (src/ir/dfa.c, the checker build in src/opt/dfamemo.c, the
 * `N_CHK` lowering in src/ir/nfa.c) against libpcre2, below any emitter
 * (docs/design/checkers/checkers.md §3.2-§3.5, §3.9's notempty root, §3.11's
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
 *              the bytes before it, vs libpcre2 with that startoffset (a
 *              `\G` host from its `\G` family; with a consumed checker it
 *              is not driven, a NOTE: r161 SIMULATE-3);
 *   facts      the machine-fact record on search, match-here, retry and
 *              reverse against BEHAVIOUR (r161 CHECKS-2): primed <=> some
 *              start's answer moves between its primed row and row 0;
 *              dist_accepts <=> a reached accept read a nonzero adist;
 *              resolves <=> the AST's lookaround side; and row 0 of the
 *              column equal to the plain start; [CHECKERS] U2d the
 *              phase/twin invariants (RESOLVE states and switches only on a
 *              reverse machine with an upcoming checker, a twin is a
 *              RESOLVE state, a RESOLVE state has no switch);
 *   reverse@from [CHECKERS] U2d the reverse machine from libpcre2's end with
 *              every nonzero `search_from`: ADMIT down to `search_from`,
 *              the phase switch (`pcrec_dfa_twin`, STOP = dead) there, then
 *              RESOLVE down to 0 or the twin's death (no floor since lane
 *              u2e2b5), vs libpcre2's
 *              start from that offset (checkers.md §3.9);
 *   find-all   [CHECKERS] U2d the composed machines (search, reverse@from,
 *              the notempty retry after an empty match) vs pcre2demo's
 *              iteration, the empty-match rule included.
 * The search, match-here and retry machines carry the SCAN-EDGE pass
 * (r161 CHECKS-1), simulated as the emitter takes an edge (fwd_end_from).
 * Then the COUNT rows (CK_COUNT): build charges inside a window, and
 * refusals AT the priming row (read from the build trace); the READ ratio
 * rows (reads[], an operation count); the priming-decline row (CK_PRIMEDECLINE); U2d's REVERSE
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
 * encoding), and anything emitted. */
#include <dlfcn.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <unistd.h>

#include "core/internal.h"
#include "facts/nfa_width.h"
#include "../lib/heapcap.h"   /* set_cap: the decline row's bound (growth_driver's mechanism) */

static int pass_n, fail_n, skip_n, note_n;
static int dist_only;   /* [CHECKERS] U2e states uniform in accept, not in distance */
static int edge_only;   /* r175 CHECKS-2: uniform in accept and distance, not in the edge */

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
 *               crossing charge (a doubling step; r159 U-4); and the
 *               compile's arena holds no more after the build than the
 *               checker machines built before its frame (r160 F-14: the
 *               landing releases the declined build's arena, the frame's
 *               `arena-top` row; OPT_ARENA_MAX_GROWTH). IN-PROCESS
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
/*   CK_PRIMEDECLINE  [CHECKERS] r161 IDENTITY-1 an OPTIONAL primed build
 *               FIRST over its Nfa (match-here, as CK_OPTDECLINE builds it)
 *               whose PRIMING overflows: PASS iff the build declines
 *               (`overflowed`) at the priming row with no table left on
 *               the Nfa, the compile completes, the charge stays below K7
 *               (the row's own cap, not the budget's) and the arena holds
 *               no more than OPT_ARENA_MAX_GROWTH after it. Before the
 *               priming walk took its host's kind, this row refused the
 *               compile ("pattern too complex ... >32000 states"). */
typedef enum { CK_PRODUCT, CK_PLAIN, CK_DECLINE, CK_OPTDECLINE, CK_COUNT,
               CK_PRIMEDECLINE, CK_UTF8 } CaseKind;
typedef struct { const char *pat, *alpha; CaseKind kind; } Case;
/* K174 (2) a case's one EXTRA subject, `lead` then `nrep` copies of `rep`,
 * simulated after the generated pool: a fact whose shortest witness is
 * longer than the pool (`x(?=y{300})`) is observed on it. */
typedef struct { const char *pat, *lead; char rep; int nrep; } Extra;
static const Extra extras[] = {
    { "x(?=y{300})", "x", 'y', 300 },
};
enum { SUBJ_MAX = 400 };   /* the longest subject: the generated pool's 20 and an extra */

/* The case's extra subject, or NULL. */
static const Extra *extra_of(const char *pat)
{
    for (size_t i = 0; i < sizeof extras / sizeof extras[0]; i++)
        if (strcmp(extras[i].pat, pat) == 0) return &extras[i];
    return NULL;
}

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
    /* u2efix (r164 R-1) a PRIMED reverse machine whose row-0 starts are all
     * dead and a later column row live: the never-match proof's witness */
    { "z(?=ab)",                                    "zab", CK_PRODUCT },
    { "(?<!ab)c",                                   "abc", CK_PRODUCT },
    /* K178 the never-match proof's NEGATIVE CONTROL beside its witness
     * `(?<=ab)(?<!b)c` (tests/lookaround/product_never.rxt): a satisfiable
     * near miss (after `ab` the last byte is not `a`), whose positives the
     * walk's live-cell rule must keep (the never-match line) */
    { "(?<=ab)(?<!a)c",                             "abc", CK_PRODUCT },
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
     * (`abcc` from 2 -> `2 4`, `ooobar` from 3 -> `3 6`: §3.9's `xoobar`
     * with a byte of the case's alphabet, which is `fobar` so the pool is
     * exhaustive to length 6 and reaches `foobar`, the subject the primed
     * search column moves on; the merge with r161's behavioural `primed`) */
    { "(?<=ba)c|ba[cd]",                            "abcd", CK_PRODUCT },
    /* r162 CHECKS-1 one witness red under BOTH partition plants (S3864,
     * S3865) whichever representative a block keeps: two merge pairs in
     * opposite interning orders (`bad`@1 and `xye`@1) */
    { "(?<=ba)d|ba[cd]|(?<=xy)e|xy[ef]",            "abcdxyef", CK_PRODUCT },
    { "(?<=ab)c+",                                  "abc", CK_PRODUCT },
    { "(?<!foo)bar",                                "fobar", CK_PRODUCT },
    { "(?<=ab{3})b*",                               "ab", CK_PRODUCT },
    /* r174 GENERAL-1: an EDGE-ONLY distance machine: the only nonzero-
     * distance accept is the EDGE one (`xc` from 0 -> (1,2)), so
     * `dist_accepts` is 1 on the edge distance ALONE and the simulator's
     * `rev_read` is the independent control of dr_reads (plant S4194) */
    { "(?<![\\s\\S]{2})c+",                            "xc", CK_PRODUCT },
    /* U2e-2 R8 (r168 B1): CHAIN-BEARING resolves machines (their reverse
     * chains survive the twin conjunct: every member's twin is STOP), so the
     * reverse simulator's scan-edge arm runs on correct chains; and the
     * counted lookbehind run whose members' twins differ (no chain may span
     * them: the U1 fault's witness) */
    { "(?<=ab)\\d{4,8}c",                             "ab1c", CK_PRODUCT },
    { "(?<=ab)c+\\d{4}",                              "ab1c", CK_PRODUCT },
    { "(?<!ab)c+\\d{4}",                              "ab1c", CK_PRODUCT },
    { "(?<=a\\d{5})c+",                               "a1c", CK_PRODUCT },
    { "(?:(?<=ab)xy)??",                            "abxy", CK_PRODUCT },
    { "(?<=bb)|(?<!ab)a",                           "ab", CK_PRODUCT },
    { "(?<!ab)b(?!cb)",                             "abc", CK_PRODUCT },
    { "(?=a|cb{1,2}b)b*?|b*?(?<!aab{1,2})c",        "abc", CK_PRODUCT },
    { "(?<!ba)(?=ab)a(?<=ba)",                      "ab", CK_PRODUCT },
    /* r161 SIMULATE-3 `\\G` hosts: past 0 the start is the `\\G` family
     * (`s1g[]`); with a consumed checker there is none in the machine, so
     * its @from lines are NOTEs (attempt-look's decline, U2e) */
    { "\\Gc(?=ab)",                                  "abc", CK_PRODUCT },
    { "\\G(?<=ab)c",                                 "abc", CK_PRODUCT },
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
      "(?:(?=a{16}b)|)(?:(?=a{17}b)|)(?:(?=a{18}b)|)(?:(?=a{19}b)|)(?:(?=a{20}b)|)a", "ab", CK_OPTDECLINE },
    /* r161 IDENTITY-1 the priming row's cap under an OPTIONAL host built
     * first (CK_PRIMEDECLINE above; the count rows' n = 32 refusal is the
     * same overflow under the mandatory search) */
    { "(?<=[^a]{32})a|(?<=[^b]{32})b|(?<=[^c]{32})c|d", "abcd", CK_PRIMEDECLINE },
    /* [CHECKERS] U2e THE UTF-8 CHECKER GATE (checkers.md §3.1): a checker
     * built under `-e utf8` with the wrap's gate NONE (refused as an
     * internal error before U2e); `alpha` is a list of CHARACTERS */
    { "(?<=\xc3\xa9\xc3\xa9)x",                     "\xc3\xa9" "xa", CK_UTF8 },
    /* U2e-2 R4: one 2-byte character behind (the reach agreement's witness:
     * 2 bytes, 1 character) */
    { "(?<=\xc3\xa9)c",                              "\xc3\xa9" "ca", CK_UTF8 },
    { "(?<!\xc3\xa9" "a)x+",                           "\xc3\xa9" "xa", CK_UTF8 },
    { "(?<=[^a]{2})x",                              "\xc3\xa9" "xa", CK_UTF8 },
    { "x(?=\xc3\xa9" "a)",                             "\xc3\xa9" "xa", CK_UTF8 },
    /* u2efix (r164 R-13) a NULLABLE host with a consumed-side checker: the
     * minimum witness of the checker's gate (S3893), which a non-nullable
     * host never reaches */
    { "(?<=\xc3\xa9\xc3\xa9)x?",                    "\xc3\xa9" "xa", CK_UTF8 },
    /* K174 (dist-fact-fail) both causes as pins: (1) the nonzero-distance
     * accept sits behind an EOL view's `c` edge, dead in every run, so
     * `dist_accepts` must read 0; (2) the accept needs a 301-byte subject,
     * so the pool alone cannot observe `dist_accepts` 1 (a NOTE with the
     * length) and the extra subject x y^300 must */
    { "ab(?=cd)$|abcd",                             "abcd", CK_PRODUCT },
    { "x(?=y{300})",                                "xy",   CK_PRODUCT },   /* extras[] */
    /* [CHECKERS] U2e-2 (j) THE FIRST ACCEPT-UNIFORM WITNESS (checkers.md
     * E-3): states whose accept bits agree across the class views while
     * their distance differs (the tentative `ab(?=cd)` and the certain
     * `abcd\b` share a state), so an accept-only compare misreads them */
    { "abcd\\b|ab(?=cd)",                            "abcd", CK_PRODUCT },
    /* [CHECKERS] U2e-2 r175 CHECKS-2 THE EDGE-ARM WITNESS: reverse state 2
     * agrees across the class views in accept AND distance and differs only
     * in its EDGE accept, so a compare of accept and adist alone (plant
     * S4303) misreads it; no other case holds such a state */
    { "(?<!ab)c\\b",                                 "abc ", CK_PRODUCT },
    /* [CHECKERS] U3 3d-B R-2 THE `s0-fresh` CONTROL (F-4's four fact-FAILS
     * hazard rows, checkers.md 3d-B): a minimization merge puts an
     * in-flight thread in `s0` whose fresh primed start differs, so the
     * build's fact and the independent letter must both read 0 here */
    { "(?<!bc)XYZ(?:bcXYZ)*d",                       "XYZbcd", CK_PRODUCT },
    { "(?<!-x)XY(?:-xXY)*!",                         "XY-x!", CK_PRODUCT },
    { "(?<=zq)(?<!bzq)X(?:bzqX)*c",                  "zqXbc", CK_PRODUCT },
    { "(?<=YZQW)(?<!bYZQW)(?:bYZQW)*[^b]",           "YZQWbx", CK_PRODUCT },
    /* r208 FACT-3 THE BUDGET EXIT: the walk's bound (states x rows x
     * (classes + 1), 753 x 428 x 9 here) exceeds PCREC_MAX_TABLE_ENTRIES, so
     * the build declines unwalked (`s0_fresh_budget`); counted, never
     * compared (the letter's own cap is exceeded too), floor S0F_BUDGET_MIN */
    { "(?<=[^a]{7})aYZQW|(?<=[^b]{7})bYZQW|(?<=[^c]{7})cYZQW", "xxxxxxxaYZQW", CK_PRODUCT },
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
     * a dense walk table would add ~K x 5K cells (1.3M). r162 COMPLEXITY-1
     * re-pin: 798,215 -> 1,590,794 (each state's entries charged once per
     * byte class stepped, 3 classes); window ~+-7%. U3 step 1 R1 re-pin
     * (lane u3s1, ruling R-3): 1,590,794 -> 1,323,030, the 512 copies of
     * the one lookbehind node now share ONE checker entry (`chk_entry`'s
     * node-keyed lookup), fewer checker builds charged */
    { "(?:ab(?<=ab)){512}", NULL, 1230000, 1420000, false, 0, 0, 0 },
    /* s3909tri (2026-12-09) THE PROJECTION'S WITNESS since U3 step 1 R1:
     * the K=512 row above no longer sees it (its copies share ONE checker
     * slot, so the projection drops nothing and S3909's unprojected intern
     * moved its charge by 2). Eight DISTINCT lookbehind nodes, one slot
     * each, give the projection tuples to drop: measured 5,333 charged,
     * 5,375 with the unprojected intern (S3909). The window is NARROW
     * (~+-0.65%) because the defect's whole effect is ~0.8%; any change
     * to this build's charging re-pins it (a deliberate tripwire).
     * s3904fix (2026-12-10) MARGIN: the high edge is 5345 (headroom 12 over
     * the clean 5,333), so S3909's 5,375 overshoots it by 30 = 2.5x the
     * headroom (it was 15 over 27 = 0.56x at 5360); the low edge 5290 is
     * S3911's (5,093 planted: 4.6x its headroom of 43). */
    { "(?:abc(?<=abc)|bcd(?<=bcd)|cde(?<=cde)|def(?<=def)|efg(?<=efg)|fgh(?<=fgh)|ghi(?<=ghi)|hij(?<=hij))*z", NULL, 5290, 5345, false, 0, 0, 0 },
    /* r161 COMPLEXITY-3 the projection walk table's WORK pin: zero-width
     * lookbehinds in one epsilon chain, whose checkers' walks visit far
     * more than the table records; the table is charged by its work, not
     * its cells (S3912 charges the cells). Until U3 step 1 the witness was
     * `xy(?:(?<=xy)){1000}z` (1,015,023; S3912 13,023): its K^2 was ONE
     * node's 1000 copies each built as its own checker, which R1 (one
     * checker per node) removed (2,073: R1's effect row below).
     * RE-WITNESSED (lane u3s1, rulings R-3/R-5) with K = 64 DISTINCT
     * optional lookbehinds `(?:(?<=xy|qN))?` (distinct bodies, so no copy
     * sharing; optional, so the chain is epsilon and none folds against its
     * left context); K = 64 is SAVE_MAX, the most an all-checker case
     * holds. Measured K = 16/32/48/64: work 2,152 / 6,900 / 13,918 / 23,274
     * (x3.2-x3.4 per doubling) while S3912's plant charges 1,214 / 3,202 /
     * 5,668 / 8,680; written-out identical or `(?<=x|yN)` chains charge
     * only linearly near their cells. Window ~+-7% */
    {
      "xy"
      "(?:(?<=xy|q0))?(?:(?<=xy|q1))?(?:(?<=xy|q2))?(?:(?<=xy|q3))?(?:(?<=xy|q4))?(?:(?<=xy|q5))?"
      "(?:(?<=xy|q6))?(?:(?<=xy|q7))?(?:(?<=xy|q8))?(?:(?<=xy|q9))?(?:(?<=xy|q10))?(?:(?<=xy|q11))?"
      "(?:(?<=xy|q12))?(?:(?<=xy|q13))?(?:(?<=xy|q14))?(?:(?<=xy|q15))?(?:(?<=xy|q16))?(?:(?<=xy|q17))?"
      "(?:(?<=xy|q18))?(?:(?<=xy|q19))?(?:(?<=xy|q20))?(?:(?<=xy|q21))?(?:(?<=xy|q22))?(?:(?<=xy|q23))?"
      "(?:(?<=xy|q24))?(?:(?<=xy|q25))?(?:(?<=xy|q26))?(?:(?<=xy|q27))?(?:(?<=xy|q28))?(?:(?<=xy|q29))?"
      "(?:(?<=xy|q30))?(?:(?<=xy|q31))?(?:(?<=xy|q32))?(?:(?<=xy|q33))?(?:(?<=xy|q34))?(?:(?<=xy|q35))?"
      "(?:(?<=xy|q36))?(?:(?<=xy|q37))?(?:(?<=xy|q38))?(?:(?<=xy|q39))?(?:(?<=xy|q40))?(?:(?<=xy|q41))?"
      "(?:(?<=xy|q42))?(?:(?<=xy|q43))?(?:(?<=xy|q44))?(?:(?<=xy|q45))?(?:(?<=xy|q46))?(?:(?<=xy|q47))?"
      "(?:(?<=xy|q48))?(?:(?<=xy|q49))?(?:(?<=xy|q50))?(?:(?<=xy|q51))?(?:(?<=xy|q52))?(?:(?<=xy|q53))?"
      "(?:(?<=xy|q54))?(?:(?<=xy|q55))?(?:(?<=xy|q56))?(?:(?<=xy|q57))?(?:(?<=xy|q58))?(?:(?<=xy|q59))?"
      "(?:(?<=xy|q60))?(?:(?<=xy|q61))?(?:(?<=xy|q62))?(?:(?<=xy|q63))?"
      "z",
      NULL, 21650, 24900, false, 0, 0, 0 },
    /* U3 step 1 R1's EFFECT pin (lane u3s1, ruling R-5): ONE lookbehind node
     * in a counted repeat is ONE checker entry (`chk_entry`'s node-keyed
     * lookup), so the walk table is charged for one walk, not for the 1000
     * copies' own (the base binary, before R1: 1,015,059). Its plant is
     * S4414 (the lookup bypassed); window ~+-7% */
    { "xy(?:(?<=xy)){1000}z", NULL, 1930, 2220, false, 0, 0, 0 },
    /* [CHECKERS] U2c-3 the PRIMING rows' family at its row cap (§3.11's k = 3
     * consumed checkers, rows (n+1)^3 - O(n)): n = 31 builds 31,280 rows;
     * n = 32 refuses at the priming row (>32000 states), CK_DECLINE-like
     * through the one decline exit. A window on the build's charge.
     * r161 COMPLEXITY-1(a)/-3 re-pin: 408,509 -> 474,073 (each priming row's
     * root closure now charged at the column, ~2 cells x 31,280 rows; the
     * walk table charged by its work); window ~+-7%. r162 COMPLEXITY-1
     * re-pin: 474,073 -> 801,773 (per-class stepping charged) */
    { "(?<=[^a]{31})a|(?<=[^b]{31})b|(?<=[^c]{31})c|d", NULL, 745000, 860000, false, 0, 0, 0 },
    { "(?<=[^a]{32})a|(?<=[^b]{32})b|(?<=[^c]{32})c|d", ">32000 states", -1, -1, false, 0, 0, 0 },
    /* ... and at its CELLS column (rows x classes to PCREC_MAX_TABLE_ENTRIES):
     * a 36-pair checker makes 73 priming classes, so the rows bind at
     * 2,000,000 / 73 = 27,397 before the row cap; n = 26 builds 25,740
     * rows, n = 27 refuses at the priming row. r161 re-pin (as above):
     * 289,036 -> 317,453; r162 COMPLEXITY-1 (per-class stepping charged,
     * 73+ classes): -> 2,390,215; window ~+-7% */
    { "(?<=[^a]{26})a|(?<=[^b]{26})b|(?<=0a|1b|2c|3d|4e|5f|6g|7h|8i|9j|Ak|Bl|Cm|Dn|Eo|Fp|Gq|Hr|Is|Jt|Ku|Lv|Mw|Nx|Oy|Pz|Q!|R#|S%|T&|U,|V;|W<|X=|Y>|Z@)x", NULL, 2220000, 2560000, false, 0, 0, 0 },
    { "(?<=[^a]{27})a|(?<=[^b]{27})b|(?<=0a|1b|2c|3d|4e|5f|6g|7h|8i|9j|Ak|Bl|Cm|Dn|Eo|Fp|Gq|Hr|Is|Jt|Ku|Lv|Mw|Nx|Oy|Pz|Q!|R#|S%|T&|U,|V;|W<|X=|Y>|Z@)x", ">27397 states", -1, -1, false, 0, 0, 0 },
    /* [CHECKERS] U2d §3.11's RESOLVE row, the two-sided count pin at n = 64
     * (the model, gfmin.py M2-3: ADMIT 67 + RESOLVE 2,147, minimized joint
     * 2,214; this build has one state fewer in each phase, its dead-state
     * convention): RESOLVE is C(n+2,2) + O(1), and minimization keeps it
     * (the range of pending tentatives is information the answer needs).
     * Charge window: r162 COMPLEXITY-1 re-pin 103,105 -> 253,456 (per-class
     * stepping charged); ~+-7% */
    { "(?<=ab{64})b*", NULL, 235000, 272000, true, 2212, 2146, 2212 },
    /* ... the builds-within twin AT the reverse state cap's binding point
     * (ADMIT + RESOLVE together, before minimization: n = 250 builds
     * 31,879, n = 251 refuses; the model's 31,881 / 32,134, r133), so a
     * regression that lowers the binding point by one byte of reach is red
     * here (§3.11 names n = 240 as the twin; 250 is the sharper pin), and
     * the decline itself at n = 260 (0.3 s CPU measured, lane u2d) */
    { "(?<=ab{250})b*", NULL, -1, -1, true, 31879, 31627, 31879 },
    { "(?<=ab{260})b*", ">32000 states", -1, -1, true, 0, 0, 0 },
    /* [CHECKERS] r162 COMPLEXITY-1 the k-ALTERNATED same-reach family
     * (§3.11's RESOLVE row, k term): k = 16 lookbehinds of reach 201, each
     * RESOLVE state carrying k tentatives. With the per-class stepping
     * charged it refuses AT the reverse build on the element budget (0.9 s
     * CPU measured, the whole case); uncharged it BUILT (20,504 states,
     * 44,775,734 charged, 4.9 s), its work ~3x what the budget saw */
    { "(?<=ab{200})b*|(?<=cb{200})b*|(?<=db{200})b*|(?<=eb{200})b*|(?<=fb{200})b*|(?<=gb{200})b*|(?<=hb{200})b*|(?<=ib{200})b*|(?<=jb{200})b*|(?<=kb{200})b*|(?<=lb{200})b*|(?<=mb{200})b*|(?<=nb{200})b*|(?<=ob{200})b*|(?<=pb{200})b*|(?<=qb{200})b*", "state-set elements", -1, -1, true, 0, 0, 0 },
};
enum { NCOUNTS = (int)(sizeof counts / sizeof counts[0]) };

/* [CHECKERS] r161 COMPLEXITY-2 the READ RATIO pins (r162 follow-up: an
 * OPERATION COUNT in place of r161's CPU ratio, which a loaded box turns
 * red): the forward search build's checker-slot examinations
 * (`Ctx.chk_reads`, src/ir/dfa.c `slot_live`) at size K and 2K, their
 * ratio at most `max`. A charge pin cannot see a READ cost (the sparse
 * `gchk` read was a linear scan: the charge doubled x3.9, the CPU x6.4,
 * K^3). The family's work is K^2 (x4 per doubling); `max` sits between that
 * and K^3's x8. Deterministic: the count is a function of the pattern.
 * Measured: x4.00 fixed (1,047,554 -> 4,192,258), x8.00 with the linear
 * read planted (S3904: 357,915,648 -> 2,863,314,944); 6.0 is between them,
 * and no load moves either. The CPU figures are the report's
 * (docs/dev/lanes/u2dfix_report.md), never an assertion here.
 * SCOPE (r165 R-7): the counter is bumped by `slot_live`, so the pin covers
 * the slot reads that go THROUGH it; that every read does (the stamp
 * `cqstamp` is read nowhere else) is start_readers_check.py's fact (3)
 * (S3968: the same linear read done inline is x4.00 here, red there). */
#define READ_RATIO_MAX 6.0
#define READ_RATIO_PROBE_MAX 5.0 /* the distinct-node row (below): clean x4.06, S3904 x7.96 */
typedef struct { const char *pat, *pat2; double max; } ReadCase;
static const ReadCase reads[] = {
    { "(?:ab(?<=ab)){1024}", "(?:ab(?<=ab)){2048}", READ_RATIO_MAX },
    /* s3904fix (2026-12-10): S3904's witness since U3 step 1 R1. The K
     * copies of ONE lookbehind node above share ONE checker slot, so the
     * planted scan of "the slots below" has nothing to scan (x4.00 planted:
     * undetected, cloud run 48415078121). Sixteen vs thirty-two DISTINCT
     * nodes have a slot each: clean x4.06 (32 -> 130), S3904 planted x7.96
     * (272 -> 2,164), measured by the margins job (s3904tri). The bound 5.0
     * leaves the clean figure 0.94 of headroom and the plant 2.96 past the
     * edge = 3.1x (6.0 would be 1.0x). (The 32 -> 64 pair is not used: it
     * is x2.00 clean and x3.92 planted, no margin.) */
    { "(?:aaz(?<=aaz)|abz(?<=abz)|acz(?<=acz)|adz(?<=adz)|aez(?<=aez)|afz(?<=afz)|agz(?<=agz)|ahz(?<=ahz)|aiz(?<=aiz)|ajz(?<=ajz)|akz(?<=akz)|alz(?<=alz)|amz(?<=amz)|anz(?<=anz)|aoz(?<=aoz)|apz(?<=apz))*q", "(?:aaz(?<=aaz)|abz(?<=abz)|acz(?<=acz)|adz(?<=adz)|aez(?<=aez)|afz(?<=afz)|agz(?<=agz)|ahz(?<=ahz)|aiz(?<=aiz)|ajz(?<=ajz)|akz(?<=akz)|alz(?<=alz)|amz(?<=amz)|anz(?<=anz)|aoz(?<=aoz)|apz(?<=apz)|aqz(?<=aqz)|arz(?<=arz)|asz(?<=asz)|atz(?<=atz)|auz(?<=auz)|avz(?<=avz)|awz(?<=awz)|axz(?<=axz)|ayz(?<=ayz)|azz(?<=azz)|baz(?<=baz)|bbz(?<=bbz)|bcz(?<=bcz)|bdz(?<=bdz)|bez(?<=bez)|bfz(?<=bfz))*q", READ_RATIO_PROBE_MAX },
};
enum { NREADS = (int)(sizeof reads / sizeof reads[0]) };

/* ---- the test row and the hook ------------------------------------------ */

/* The row a lookaround is pointed at: the checker host, VM-inline (unused,
 * the rows are restored before the compile reads them again). */
static const PcrecLookRow chk_row = {
    "product-test", 0, "test-local (tests/core/product_check.c)", NULL,
    LOOK_BUILD_LOOK, LOOK_DFA_CHECKER, LOOK_VM_INLINE, ENGM_VM, LOOK_REACH_WIDTHS,
    0, NULL
};

typedef struct { Ast *a; const PcrecLookRow *row; } Saved;
enum { SAVE_MAX = 64 };
typedef struct { Saved v[SAVE_MAX]; int n; bool over; } SaveList;

/* Records one A_LOOK and its row; past SAVE_MAX it records only `over`. */
static void save_look(void *ud, const Ast *a)
{
    SaveList *sl = ud;
    if (a->k != A_LOOK) return;
    if (sl->n == SAVE_MAX) { sl->over = true; return; }
    sl->v[sl->n].a = (Ast *)a;
    sl->v[sl->n].row = a->u.look.row;
    sl->n++;
}

/* Points every A_LOOK of `root` at the checker row, saving its own row in
 * `sl` (restore_looks puts them back). A case with more than SAVE_MAX
 * lookarounds is a FAIL (r161 CHECKS-7): its later ones would keep their
 * default row, so the case would not be all-checker without saying so. */
static void point_looks(Ast *root, SaveList *sl, const char *pat)
{
    *sl = (SaveList){ .n = 0 };
    pcrec_ast_visit(root, save_look, sl);
    for (int i = 0; i < sl->n; i++) sl->v[i].a->u.look.row = &chk_row;
    if (sl->over) {
        fprintf(stderr, "FAIL: %.46s: more than %d lookarounds: the case is "
                "not all-checker\n", pat, SAVE_MAX);
        fail_n++;
    }
}

/* Restores the rows point_looks saved. */
static void restore_looks(const SaveList *sl)
{
    for (int i = 0; i < sl->n; i++) sl->v[i].a->u.look.row = sl->v[i].row;
}

static const Case *cur;
static bool hook_ran;
/* u2efix (r164 R-12) run_utf8 reached its verdict line: set at its END,
 * so a failure INSIDE it (a refusal that lands in the compile) is a FAIL,
 * never the silent `continue` a CK_UTF8 compile error otherwise takes */
static bool utf8_done;
/* r170 CHECKSNEW-4: the RUN asked at least one CK_UTF8 case (the reach
 * agreement floor's enabling condition). A run-level fact, set where the
 * case loop dispatches one and never reset per case: `utf8_done` above is
 * per-case, so read after the loop it held the LAST case's value and the
 * floor was 0 on every full run */
static bool utf8_any;
/* r170 CHECKSNEW-7: the cases with an `extras[]` subject that reached their
 * pool, and those whose LONGEST simulated subject is at least the extra's
 * length (read off the simulation's `pool_max`, never the generator) */
static int extra_cases, extra_ran;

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

/* Reads the accept of view `v` under atom `u` at `pos` into `*last`
 * (`pos - adist`), counting a read whose `adist` is nonzero in `*hits`
 * (r161 CHECKS-2: the behavioural control of `dist_accepts`). */
static void read_accept(const Dfa *d, int v, int u, int pos, int *last,
                        long *hits)
{
    if (!pcrec_dfa_view_accept(d, v, u)) return;
    const int ad = pcrec_dfa_view_adist(d, v, u);
    *last = pos - ad;
    if (ad != 0) (*hits)++;
}

/* The forward scan from `start` over s[0..n): the last recorded end, each
 * position's accept read in its view, under the atom of the byte AFTER it,
 * and the step taken FROM that view (r154 EOL-VIEW-UNCHECKED: the emitter
 * steps a final newline through the EOL view's row). A SCAN EDGE (r161
 * CHECKS-1; src/opt/scanedge.c's header) is taken as the emitter takes it:
 * from a head whose set holds the byte, the bytes of the set are consumed
 * up to its bound, each position passed reading the head's accept (the
 * chain's constant bit, preconditions (2)/(3)); at the bound the state is
 * `scan_next`, an early stop leaves it at the head (its exit door is every
 * member's). Machines without the pass have no edge and step as before. */
static int fwd_end_from(const Dfa *d, int start, const uint8_t *s, int n,
                        int from, long *hits)
{
    int last = -1, S = start;
    for (int pos = from; S >= 0; pos++) {
        int v = view_at(d, S, pos, s, n), u = atom_at(d, s, n, pos);
        read_accept(d, v, u, pos, &last, hits);
        if (pos == n) break;
        const DState *h = &d->st[v];
        if (pcrec_scan_has(h, d->clsmap[s[pos]])) {
            int k = 0;
            while (pos < n && pcrec_scan_has(h, d->clsmap[s[pos]]) &&
                   (h->scan_span < 0 || k < h->scan_span)) {
                pos++;
                k++;
                if (h->scan_span > 0 && k == h->scan_span) break;
                read_accept(d, view_at(d, S, pos, s, n), atom_at(d, s, n, pos),
                            pos, &last, hits);
            }
            if (h->scan_span > 0 && k == h->scan_span) S = h->scan_next;
            pos--;   /* the loop's step reads `pos` itself next */
            continue;
        }
        S = h->tr[d->clsmap[s[pos]]];
    }
    return last;
}

/* ... from offset 0, `start` the machine's `s0`. */
static int fwd_end(const Dfa *d, int start, const uint8_t *s, int n, long *hits)
{
    return fwd_end_from(d, start, s, n, 0, hits);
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

/* [CHECKERS] U3 step 3d-A THE WINDOW PREMISE (checkers.md step 3d-A, r201
 * A-5), checked here and never asserted by the compiler: the whole-history
 * priming row equals the `before`-byte window's row, `delta(r, w) ==
 * delta(0, w)` for every reachable row r and every class string w of
 * length W = `before`; it is what makes the emitted window walk (any of its
 * three shapes) exact. THE PAIR WALK: from {(r, 0) : r a row} (every row is
 * reachable: the table interns from row 0), each step maps a pair (a, b) to
 * (tr[a][c], tr[b][c]) for every class c, pairs deduplicated; a diagonal
 * pair stays diagonal, so it is dropped; the premise holds iff no pair is
 * left after W steps. O(W x rows^2 x ncls) worst case, so a table over
 * PREMISE_ROWS_MAX rows is COUNTED as unchecked (printed), never passed. An
 * unbounded window (`before` -1) walks the whole side: no premise. Returns
 * -1 unchecked, 0 holds, 1 fails. */
#define PREMISE_ROWS_MAX 1024
/* The population's FLOOR (r205 R-4): the bounded priming tables the cases build
 * today (65, measured 2026-12-10) and no table skipped over PREMISE_ROWS_MAX;
 * a case set that stops building them, or a table that outgrows the cap, is
 * red here instead of a smaller PASS. Raise the floor when cases are added. */
#define PREMISE_TABLES_MIN 65
static int prem_tables, prem_skip, prem_bad;
static char prem_first[160];

static int prime_premise(Ctx *cx, const PcrecPrime *pt)
{
    if (!pt || pt->before < 0) return -1;
    if (pt->nrows > PREMISE_ROWS_MAX) return -1;
    const size_t R = (size_t)pt->nrows, K = (size_t)pt->ncls;
    Scope sc = pcrec_scope_open(&cx->arena);
    uint8_t *seen = pcrec_scope_calloc(&sc, R * R, 1);
    int *cur = pcrec_scope_malloc(&sc, R * R * 2 * sizeof *cur);
    int *nxt = pcrec_scope_malloc(&sc, R * R * 2 * sizeof *nxt);
    size_t n = 0;
    for (size_t r = 1; r < R; r++) { cur[2 * n] = (int)r; cur[2 * n + 1] = 0; n++; }
    for (int d = 0; d < pt->before && n > 0; d++) {
        size_t m = 0;
        for (size_t i = 0; i < n; i++)
            for (size_t c = 0; c < K; c++) {
                int a = pt->tr[(size_t)cur[2 * i] * K + c];
                int b = pt->tr[(size_t)cur[2 * i + 1] * K + c];
                if (a == b) continue;
                if (a > b) { int t = a; a = b; b = t; }
                uint8_t *s = &seen[(size_t)a * R + (size_t)b];
                if (*s) continue;
                *s = 1;
                nxt[2 * m] = a; nxt[2 * m + 1] = b; m++;
            }
        for (size_t i = 0; i < m; i++) seen[(size_t)nxt[2 * i] * R + (size_t)nxt[2 * i + 1]] = 0;
        int *t = cur; cur = nxt; nxt = t;
        n = m;
    }
    pcrec_scope_close(&sc);
    return n > 0;
}

static void premise_tally(Ctx *cx, const PcrecPrime *pt, const char *pat, const char *side)
{
    if (!pt) return;
    const int v = prime_premise(cx, pt);
    if (v < 0) {
        if (pt->before >= 0) {
            printf("NOTE: %-46s premise: %s priming table %d rows over %d, unchecked\n",
                   pat, side, pt->nrows, PREMISE_ROWS_MAX);
            prem_skip++;
        }
        return;
    }
    prem_tables++;
    if (v == 0) return;
    /* printed per table, so the one-pattern run (the opt-in corpus pass,
     * `product_check PAT SUBJ`) reports it too */
    fprintf(stderr, "FAIL: %s: window premise: the %s priming table (before %d, %d rows) "
            "has two rows a %d-byte window does not join\n", pat, side, pt->before,
            pt->nrows, pt->before);
    fail_n++;
    if (prem_bad++ == 0)
        snprintf(prem_first, sizeof prem_first, "%s (%s, before %d, %d rows)", pat, side,
                 pt->before, pt->nrows);
}

/* [CHECKERS] U3 3d-B R-2 THE `s0-fresh` LETTER, read INDEPENDENTLY of the
 * build's walk (`pcrec_dfa_s0_fresh`, src/ir/dfa.c): F-2's walk
 * (`fresh_fact.py`, u3bdfix2's `fresh_fact3.py`) ported to C over the
 * in-memory machine at the fact's own stage (after the last minimization,
 * before the scan-edge pass). Independent CODE, shared DATA: a depth-first
 * walk stepping every BYTE (no joint-class representatives), over
 * configurations (forward state, priming row, last byte + 1, 0 = none),
 * the fresh start read through the column per byte. The in-memory priming
 * table is whole on every machine, so the emitted LENGTH-FOLD form
 * (`rx_prime_fwd` as `at > W ? W : at`, r207 U3BD-8) needs no branch here:
 * it is a spelling of this table. Returns 1 holds, 0 fails, -1 unchecked
 * (over S0F_SPACE_MAX configurations). */
#define S0F_SPACE_MAX 32000000
/* the population floors (measured 2026-12-10, lane u3bb: 36 hold, 4 fail; the
 * collide pass runs no CK_UTF8 case, 31 hold; raise when cases are added) */
#define S0F_HOLDS_MIN 36
#define S0F_HOLDS_MIN_COLLIDE 31
#define S0F_FAILS_MIN 4
#define S0F_BUDGET_MIN 1
static int s0f_holds, s0f_fails, s0f_skip, s0f_bad, s0f_budget;
static char s0f_first[160];
static int s0fresh_indep(Ctx *cx, const Dfa *d, const PcrecPrime *pt)
{
    if (d->s0 < 0) return 1;
    const size_t R = (size_t)pt->nrows, N = (size_t)d->n, L = 257;
    if (N * R * L > S0F_SPACE_MAX) return -1;
    Scope sc = pcrec_scope_open(&cx->arena);
    uint8_t *seen = pcrec_scope_calloc(&sc, N * R * L, 1);
    uint32_t *stack = pcrec_scope_malloc(&sc, N * R * L * sizeof *stack);
    size_t sp = 0;
    uint8_t *rows = pcrec_scope_calloc(&sc, R, 1);
    /* the reachable rows, to a fixed point */
    rows[0] = 1;
    for (bool grew = true; grew; ) {
        grew = false;
        for (size_t r = 0; r < R; r++)
            for (int b = 0; rows[r] && b < 256; b++) {
                int r2 = pt->tr[r * (size_t)pt->ncls + pt->clsmap[b]];
                if (!rows[r2]) { rows[r2] = 1; grew = true; }
            }
    }
#define S0F_VISIT(st_, r_, l_) do { if ((st_) >= 0) { \
        size_t k_ = ((size_t)(st_) * R + (size_t)(r_)) * L + (size_t)(l_); \
        if (!seen[k_]) { seen[k_] = 1; stack[sp++] = (uint32_t)k_; } } } while (0)
    S0F_VISIT(d->s0, 0, 0);
    for (size_t r0 = 0; r0 < R; r0++)
        for (int b = 0; rows[r0] && b < 256; b++) {
            int r = pt->tr[r0 * (size_t)pt->ncls + pt->clsmap[b]];
            S0F_VISIT(pcrec_dfa_seed_of(cx, d, r, d->catom[d->clsmap[b]]), r, b + 1);
        }
    int holds = 1;
    while (sp > 0 && holds) {
        size_t k = stack[--sp];
        int last = (int)(k % L), r = (int)(k / L % R), st = (int)(k / L / R);
        if (st == d->s0 && last > 0 &&
            pcrec_dfa_seed_of(cx, d, r, d->catom[d->clsmap[last - 1]]) != d->s0)
            holds = 0;
        for (int b = 0; holds && b < 256; b++)
            S0F_VISIT(d->st[st].tr[d->clsmap[b]],
                      pt->tr[(size_t)r * (size_t)pt->ncls + pt->clsmap[b]], b + 1);
    }
#undef S0F_VISIT
    pcrec_scope_close(&sc);
    return holds;
}

/* The letter against the build's fact on a primed forward machine; one
 * `S0FRESH` line per machine (the opt-in corpus pass reads them). */
static int s0fresh_agree(Ctx *cx, const Dfa *d, const PcrecPrime *pt, const char *pat)
{
    if (!pt || d->overflowed || !pcrec_dfa_primed(d)) return 1;
    /* the budget exit (r208 FACT-3): a decline by bound, never wrong; it
     * must read false and must be the bound's own answer */
    if (d->facts.s0_fresh_budget) {
        printf("S0FRESH\tbudget\t%d\t%s\n", (int)d->facts.s0_fresh, pat);
        if (!d->facts.s0_fresh && pcrec_dfa_s0_fresh_over_budget(cx, d, pt)) {
            s0f_budget++;
            return 0;
        }
        fprintf(stderr, "FAIL: %s: s0-fresh: budget exit reads %d\n", pat,
                (int)d->facts.s0_fresh);
        fail_n++;
        if (s0f_bad++ == 0) snprintf(s0f_first, sizeof s0f_first, "%s", pat);
        return 0;
    }
    const int v = s0fresh_indep(cx, d, pt);
    printf("S0FRESH\t%d\t%d\t%s\n", v, (int)d->facts.s0_fresh, pat);
    if (v < 0) { s0f_skip++; return v; }
    if (v) s0f_holds++; else s0f_fails++;
    if (v == (int)d->facts.s0_fresh) return v;
    fprintf(stderr, "FAIL: %s: s0-fresh: the build reads %d, the independent walk %d\n",
            pat, (int)d->facts.s0_fresh, v);
    fail_n++;
    if (s0f_bad++ == 0) snprintf(s0f_first, sizeof s0f_first, "%s", pat);
    return v;
}

/* The letter on a forward machine the agreement line does not print (the
 * match-here and retry builds also carry the fact): -1 = not read. */
static int s0fresh_quiet(Ctx *cx, const Dfa *d, const PcrecPrime *pt)
{
    if (!pt || d->overflowed || !pcrec_dfa_primed(d)) return 1;
    return s0fresh_indep(cx, d, pt);
}

/* The forward start state at `from` (`s0` at the subject's start, else the
 * start-index column at row `row` and the previous byte's atom; a `\G`
 * host's start is its `\G` family `s1g[]`, which has no column (r161
 * SIMULATE-3: such a host with a consumed checker is not driven at all). */
static int fwd_seed(Ctx *cx, const Dfa *d, const uint8_t *s, int from,
                    int row, bool gst)
{
    if (from == 0) return d->s0;
    const int u = d->catom[d->clsmap[s[from - 1]]];
    return gst ? d->s1g[u] : pcrec_dfa_seed_of(cx, d, row, u);
}

/* The reverse scan from `e` down to 0: the least `pos + adist`. It starts in
 * the start state at `e` (the END state when e == n: the reverse INIT
 * boundary, where `\z`/`$` pass and no lookbehind obligation resolves), and
 * at EVERY position, as the emitter's reverse loop does (r154
 * EOL-VIEW-UNCHECKED), reads and steps from the state's POSITION view,
 * each accept under the atom of the byte BEFORE it; at subject position 0,
 * the termination, it reads the EDGE ACCEPT (checkers.md §3.4, r153
 * REV-EDGE). */
/* [CHECKERS] U2e-2 R4 THE REACH AGREEMENT (checkers.md (b) "Reads", R4's
 * binding check), over every checker of every product build the cases
 * make: (1) its BYTE reach (`PcrecChkMachine.reach`, the built body's width
 * walk) is at least its CHARACTER reach (`pcrec_look_reach_chars`, the
 * node's row: PCRE2's `max_lookbehind`), and unbounded only as -1; (2) each
 * side's accessor `pcrec_nfa_side_reach` equals this check's own fold of the
 * per-checker values (written here from its definition). `ra_wider` counts
 * the LOOKBEHIND checkers whose bytes exceed their characters (UTF-8), the
 * population that tells the two questions apart (floor RA_WIDER_MIN). */
static int ra_chk, ra_wider, ra_bad;
static char ra_first[160];
enum { RA_WIDER_MIN = 4 };   /* measured 5 (u2e2b1) */
static void reach_agree(Ctx *cx, const Nfa *nfa, const char *pat)
{
    static const struct { ChkSide side; const char *name; } sides[] =
        { { CHK_CONSUMED, "consumed" }, { CHK_UPCOMING, "upcoming" } };
    enum { NSIDES = sizeof sides / sizeof sides[0] };
    int fold[NSIDES] = { 0 };
    for (int c = 0; c < nfa->nchk; c++) {
        const PcrecChk *k = &nfa->chks[c];
        const int b = k->m->reach, ch = pcrec_look_reach_chars(cx, k->owner);
        ra_chk++;
        if (ch > 0 && b > ch) ra_wider++;   /* a lookbehind wider in bytes */
        if (b < -1 || (b >= 0 && b < ch)) {
            if (!ra_bad++)
                snprintf(ra_first, sizeof ra_first, "%s: checker %d bytes %d < chars %d",
                         pat, c, b, ch);
        }
        for (int sd = 0; sd < NSIDES; sd++)
            if ((ChkSide)k->side == sides[sd].side && fold[sd] >= 0)
                fold[sd] = b < 0 ? -1 : b > fold[sd] ? b : fold[sd];
    }
    for (int sd = 0; sd < NSIDES; sd++) {
        const int got = pcrec_nfa_side_reach(nfa, sides[sd].side);
        if (got != fold[sd] && !ra_bad++)
            snprintf(ra_first, sizeof ra_first, "%s: %s side reach %d, fold %d", pat,
                     sides[sd].name, got, fold[sd]);
    }
}

/* The reverse scan from `e` for a search from `from`: the least
 * `pos + adist`. ADMIT from `e` down to `from` (recording there too), then
 * [CHECKERS] U2d the switch `SW` once (`pcrec_dfa_twin`, -1 = STOP) and
 * the RESOLVE phase, recording at every position, until the twin DIES or
 * the walk reaches subject position 0 (the EDGE ACCEPT is read only there).
 * Since lane u2e2b5 the emitted walk has NO resolve floor (the twin's own
 * bounded checker dies at most one byte below `search_from - before`, r173b
 * NETS-1), so this simulator walks the same way: down to 0 unless the twin
 * dies (r174 GENERAL-2: it used to model the deleted floor
 * `max(0, from - before)` and so ASSUMED NETS-1's argument instead of
 * controlling it). `from` 0 has no RESOLVE phase. */
/* One reverse READ at `pos` from the (viewed) state `V`: its accept under
 * the atom of the byte before `pos`, or at subject position 0 the EDGE
 * accept; the least `pos + adist` kept in `*best`. */
static void rev_read(const Dfa *d, int V, int pos, const uint8_t *s, int n,
                     int *best, long *hits)
{
    int u = atom_at(d, s, n, pos - 1);
    int c = -1;
    if (pos == 0) {
        int ed = pcrec_dfa_view_edge(d, V, u);
        if (ed >= 0) c = ed;
    } else if (pcrec_dfa_view_accept(d, V, u)) {
        c = pcrec_dfa_view_adist(d, V, u);
    }
    if (c > 0) (*hits)++;
    if (c >= 0 && (*best < 0 || pos + c < *best)) *best = pos + c;
}

static int rev_start_from(Ctx *cx, const Dfa *d, const uint8_t *s, int n, int e,
                          int row, int from, long *hits)
{
    /* [CHECKERS] U2c-3 the reverse start is PRIMED over [e, e + before)
     * (checkers.md §3.6, §3.9's priming row) through the column, at row
     * `row` (the caller's prime_row; row 0 for the r161 primed control) */
    int S = e == n ? d->s0 : pcrec_dfa_seed_of(cx, d, row, atom_at(d, s, n, e));
    if (S < 0) return -1;
    const int lo = 0;   /* no resolve floor: the twin's death or position 0 stops the walk */
    int best = -1;
    for (int pos = e; S >= 0; pos--) {
        S = view_at(d, S, pos, s, n);
        rev_read(d, S, pos, s, n, &best, hits);
        if (pos == lo) break;
        if (pos == from && (S = pcrec_dfa_twin(d, S)) < 0) break;
        /* [CHECKERS] U2e-2 R8 (checkers.md (b), r168 B1) THE SCAN-EDGE ARM,
         * the mirror of fwd_end_from's: from a head whose set holds the class
         * of s[pos-1], consume the set's bytes DOWNWARD while above the PHASE
         * FLOOR (`from` in ADMIT, `lo` after the switch) and under the span,
         * reading the HEAD's accept at every position passed; at the span
         * the state is `scan_next`; an EARLY stop leaves the HEAD, so the
         * switch at `from` reads the head's twin (the U1 fault's mechanism) */
        const DState *h = &d->st[S];
        const int floor = pos > from ? from : lo;
        if (pos > floor && pcrec_scan_has(h, d->clsmap[s[pos - 1]])) {
            int k = 0;
            while (pos > floor && pcrec_scan_has(h, d->clsmap[s[pos - 1]]) &&
                   (h->scan_span < 0 || k < h->scan_span)) {
                pos--;
                k++;
                if (h->scan_span > 0 && k == h->scan_span) break;
                rev_read(d, view_at(d, S, pos, s, n), pos, s, n, &best, hits);
            }
            if (h->scan_span > 0 && k == h->scan_span) S = h->scan_next;
            pos++;   /* the loop's step reads `pos` itself next */
            continue;
        }
        S = d->st[S].tr[d->clsmap[s[pos - 1]]];
    }
    return best;
}

/* ... from 0: no RESOLVE phase (nothing lies below `search_from`). */
static int rev_start(Ctx *cx, const Dfa *d, const uint8_t *s, int n, int e,
                     int row, long *hits)
{
    return rev_start_from(cx, d, s, n, e, row, 0, hits);
}

/* [CHECKERS] U2d one FIND-ALL over `s`, as libpcre2's iteration does it
 * (pcre2demo's loop: after an empty match at `p`, retry at `p` with
 * ANCHORED|NOTEMPTY_ATSTART; on failure advance one byte and search),
 * written as "(s,e)" pairs into `out`; returns false when a reference call
 * is inconclusive. With `code` NULL the machines answer instead: the
 * search from `from` (its end, started at the primed row) and the reverse
 * pass from that end down to `from` (its start, primed at the end), the
 * notempty root for the retry (start `p`). */
typedef struct { const Dfa *fd, *ne, *rd; const Nfa *fn, *rn; } FindAll;
static bool find_all(Ctx *cx, const FindAll *fa, void *code, void *md,
                     const uint8_t *s, int n, char *out, size_t cap)
{
    size_t len = 0;
    out[0] = 0;
    int from = 0;
    bool retry = false;
    long junk = 0;
    for (int guard = 0; from <= n && guard < 4 * n + 8; guard++) {
        int ms, me;
        if (code) {
            p2_run_from(code, md, s, n, from,
                        retry ? P2_ANCHORED | P2_NOTEMPTY_ATSTART : 0, &ms, &me);
            if (ms == P2_INCONCLUSIVE) return false;
        } else {
            const Dfa *x = retry ? fa->ne : fa->fd;
            const int row = prime_row(fa->fn->prime, s, n, from, false);
            me = fwd_end_from(x, fwd_seed(cx, x, s, from, row, false), s, n, from, &junk);
            if (retry) ms = me >= 0 ? from : -1;
            else ms = me >= 0 ? rev_start_from(cx, fa->rd, s, n, me,
                                    me < n ? prime_row(fa->rn->prime, s, n, me, true) : 0,
                                    from, &junk)
                              : -1;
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
    Dfa   fd, fr, ad, ne, md2, rd, cap1;
    void *code, *md;
} Builds;
static Builds B;

/* Frees the current case's builds and handles and clears them. */
static void builds_free(void)
{
    Nfa *ns[] = { &B.fn, &B.mn, &B.en, &B.rn };
    for (size_t i = 0; i < sizeof ns / sizeof ns[0]; i++) free(ns[i]->st);
    Dfa *ds[] = { &B.fd, &B.fr, &B.ad, &B.ne, &B.md2, &B.rd, &B.cap1 };
    for (size_t i = 0; i < sizeof ds / sizeof ds[0]; i++) { free(ds[i]->st); free(ds[i]->tab); }
    if (B.md) p2_md_free(B.md);
    if (B.code) p2_code_free(B.code);
    memset(&B, 0, sizeof B);
}

/* [r163 R-3] THE EMPTIED VIEW: each case's search product is built once
 * more as an OPTIONAL machine under a one-state cap, which declines at its
 * second state with one interned; after the landing the view must be empty
 * (`n` 0, `s0` -1): the release freed every array its states pointed at.
 * (The k-family optional rows decline with no state interned, so they
 * cannot see this.) Summed over the cases into one line. */
static int cap1_declined, cap1_bad, cap1_interned;
/* u2efix (r164 R-1) the never-match proof (`pcrec_dfa_pair_matches_nothing`)
 * against libpcre2: cases with a reverse machine, those with a positive
 * subject (the proof must say "live"), those it calls empty anyway, and the
 * REACH: a primed reverse machine with every row-0 start dead */
static int pair_cases, pair_pos, pair_bad, pair_reach;
static char pair_first[96];
#define PAIR_REACH_MIN 6   /* half the measured 12 (`z(?=ab)` among them), 2026-12-04 */
#define CAP1_MIN 25   /* half the measured 50 (r163, 2026-12-04) */

/* K174 (2) / r168b F4 THE POOL'S BOUND, stated per sampled fact: the length
 * of the shortest subject over `alpha` that can show the fact, -1 when none
 * can. A fact true on the machine that no pool subject showed is a NOTE
 * naming that length when it exceeds the pool's longest subject, never a
 * silent pass and never a FAIL the pool could not have avoided.
 * Both run inside the compile hook and ask `pcrec_dfa_seed_of`, whose
 * invariant refuses by longjmp: their tables are SCOPE entries on the
 * compile's arena (coding.md 1.6, r170 MEMSTRUCT-5), released by the close
 * on return and by the arena's teardown on a refusal. */

/* `primed`: the fewest bytes of `alpha` that step the priming table from
 * row 0 to a row whose column differs from row 0 (breadth first). */
static int primed_witness_len(Ctx *cx, const Dfa *x, const PcrecPrime *pt,
                              const char *alpha)
{
    if (!pt || x->nprime <= 1) return -1;
    Scope sc = pcrec_scope_open(&cx->arena);
    int *dist = pcrec_scope_malloc(&sc, (size_t)pt->nrows * sizeof *dist);
    int *q = pcrec_scope_malloc(&sc, (size_t)pt->nrows * sizeof *q);
    for (int r = 0; r < pt->nrows; r++) dist[r] = -1;
    int qh = 0, qt = 0, best = -1;
    dist[0] = 0;
    q[qt++] = 0;
    while (qh < qt && best < 0) {
        const int r = q[qh++];
        for (int u = 0; u < x->natoms && best < 0; u++)
            if (pcrec_dfa_seed_of(cx, x, r, u) != pcrec_dfa_seed_of(cx, x, 0, u)) best = dist[r];
        for (const char *a = alpha; *a && best < 0; a++) {
            const int t = pt->tr[(size_t)r * (size_t)pt->ncls + pt->clsmap[(uint8_t)*a]];
            if (dist[t] < 0) { dist[t] = dist[r] + 1; q[qt++] = t; }
        }
    }
    pcrec_scope_close(&sc);
    return best;
}

/* `dist_accepts`: the fewest bytes of `alpha` from a start (`s0`, the column)
 * to a state one of whose position views accepts at a nonzero distance
 * (breadth first over `tr`; a read at the reached position, plus one byte
 * for a view entered past it). */
static int dist_witness_len(Ctx *cx, const Dfa *x, const char *alpha)
{
    if (x->n == 0) return -1;
    Scope sc = pcrec_scope_open(&cx->arena);
    int *dist = pcrec_scope_malloc(&sc, (size_t)x->n * sizeof *dist);
    int *q = pcrec_scope_malloc(&sc, (size_t)x->n * sizeof *q);
    for (int i = 0; i < x->n; i++) dist[i] = -1;
    int qh = 0, qt = 0, best = -1;
    for (int r = 0; r < (x->nprime ? x->nprime : 1); r++)
        for (int u = -1; u < x->natoms; u++) {
            const int st = u < 0 ? x->s0 : pcrec_dfa_seed_of(cx, x, r, u);
            if (st >= 0 && dist[st] < 0) { dist[st] = u < 0 ? 0 : 1; q[qt++] = st; }
        }
    while (qh < qt && best < 0) {
        const int st = q[qh++];
        const int vs[3] = { st, x->st[st].eolvar, x->st[st].endvar };
        for (int i = 0; i < 3 && best < 0; i++)
            for (int u = 0; vs[i] >= 0 && u < x->natoms; u++)
                if ((pcrec_dfa_view_accept(x, vs[i], u) && pcrec_dfa_view_adist(x, vs[i], u) != 0) ||
                    pcrec_dfa_view_edge(x, vs[i], u) > 0)   /* r174: the EDGE distance counts too */
                    best = dist[st] + (i > 0);
        for (const char *a = alpha; *a && best < 0; a++) {
            const int t = x->st[st].tr[x->clsmap[(uint8_t)*a]];
            if (t >= 0 && dist[t] < 0) { dist[t] = dist[st] + 1; q[qt++] = t; }
        }
        /* a SCAN EDGE's members are not on `tr` (src/opt/scanedge.c): its
         * exit is `scan_next` after `scan_span` bytes (an upper bound on the
         * shortest, enough for a NOTE's length) */
        const DState *h = &x->st[st];
        if (h->scan_span > 0 && h->scan_next >= 0 && dist[h->scan_next] < 0) {
            dist[h->scan_next] = dist[st] + h->scan_span;
            q[qt++] = h->scan_next;
        }
    }
    pcrec_scope_close(&sc);
    return best;
}

/* THE SUBJECT POOL of one case: every subject over `alpha` up to `maxlen`
 * bytes (exhaustive), then 300 pseudo-random longer ones, then the case's
 * extra subject (K174 (2)) once, last. `next_subject` hands them out in
 * that order (r170 MEMSTRUCT-6 (b): one generator, no jump into the loop). */
typedef struct {
    const char *alpha;
    int na, maxlen;
    const Extra *xs;   /* the extra subject still owed, or NULL */
    long iter;
    unsigned rng;
} Pool;

/* A case's pool, before its first subject. */
static Pool pool_open(const Case *k)
{
    Pool p = { k->alpha, (int)strlen(k->alpha), 1, extra_of(k->pat), 0, 12345u };
    for (long cnt = p.na; cnt * p.na <= 20000 && p.maxlen < 12; cnt *= p.na) p.maxlen++;
    return p;
}

/* Writes the pool's next subject into `s`: its length, or -1 when the pool
 * is spent. */
static int next_subject(Pool *p, uint8_t *s)
{
    const long iter = p->iter++;
    const int na = p->na;
    long r = iter, len = 0, span = 1;
    while (r >= span) { r -= span; span *= na; len++; }
    if (len <= p->maxlen) {   /* exhaustive: `iter`'s digits in base `na` */
        for (int i = (int)len - 1; i >= 0; i--) { s[i] = (uint8_t)p->alpha[r % na]; r /= na; }
        return (int)len;
    }
    long tot = 0;
    span = 1;
    for (int L = 0; L <= p->maxlen; L++) { tot += span; span *= na; }
    if (iter - 1 > 300 + 50000 || iter - tot >= 300) {
        const Extra *xs = p->xs;
        if (!xs) return -1;
        p->xs = NULL;
        int n = (int)strlen(xs->lead);
        memcpy(s, xs->lead, (size_t)n);
        for (int i = 0; i < xs->nrep && n < SUBJ_MAX; i++) s[n++] = (uint8_t)xs->rep;
        return n;
    }
    const int n = p->maxlen + 1 + (int)((p->rng = p->rng * 1103515245u + 12345u) >> 16) % 8;
    for (int i = 0; i < n; i++)
        s[i] = (uint8_t)p->alpha[((p->rng = p->rng * 1103515245u + 12345u) >> 16) % (unsigned)na];
    return n;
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

    SaveList sl;
    point_looks(root, &sl, k->pat);
    /* r161 CHECKS-2 the `resolves` expectation from the AST, not from the
     * checker list the build reads: a forward build's UPCOMING side is a
     * lookahead, a reverse build's a lookbehind */
    bool has_ahead = false, has_behind = false;
    for (int i = 0; i < sl.n; i++) {
        if (sl.v[i].a->u.look.behind) has_behind = true;
        else has_ahead = true;
    }

    /* forward: the wrapped product, as the driver's ENG_UNANCH build */
    Nfa *fn = &B.fn, *mn = &B.mn, *en = &B.en, *rn = &B.rn;
    Dfa *fd = &B.fd, *fr = &B.fr, *ad = &B.ad, *ne = &B.ne, *md2 = &B.md2, *rd = &B.rd;
    pcrec_build_nfa(cx, root, fn, false, false, &pcrec_nfa_lower_product, false);
    bool built_chk = fn->nchk > 0;
    pcrec_nfa_wrap_unanchored(cx, fn, PCREC_WRAP_GATE_COMPILE);
    pcrec_build_min_dfa(cx, &pcrec_bs_search, fn, fd, fn->start);
    const int fresh_search = s0fresh_agree(cx, fd, fn->prime, k->pat);   /* before the scan-edge pass */
    reach_agree(cx, fn, k->pat);
    pcrec_build_dfa(cx, fn, fr, true, false, PCREC_MAX_DFA_STATES_TABLE,
                    PCREC_MAX_TABLE_ENTRIES, fn->start, false);
    pcrec_build_min_dfa(cx, &pcrec_bs_match_here, fn, ad, fn->anch_start);
    const int fresh_here = s0fresh_quiet(cx, ad, fn->prime);
    ne->notempty = true;
    pcrec_build_min_dfa(cx, &pcrec_bs_retry, fn, ne, fn->anch_start);
    const int fresh_retry = s0fresh_quiet(cx, ne, fn->prime);
    /* r161 CHECKS-1 the SCAN-EDGE pass on the three forward machines the
     * driver runs it on, as it runs it (after minimization; the forward
     * walk ends at `n`, `end_is_exit`; no prefilter reseed, which only
     * declines more), so the column's remap and its rows >= 1 root count
     * (src/opt/scanedge.c) are reached and every forward line below reads
     * the edges (fwd_end_from); the unminimized search stays edge-free */
    Dfa *const edged[3] = { fd, ad, ne };
    for (int i = 0; i < 3; i++)   /* a declined machine has no rows to pass */
        if (!edged[i]->overflowed) pcrec_scanedge_dfa(cx, edged[i], false, true);
    /* the marked walk over the unwrapped product (no tail: d stays 0); the
     * width walk reads the PLAIN product NFA, before marking (r153
     * WIDTH-INPUT: walking the marked one let a mark_distances defect
     * read as a width failure) */
    pcrec_build_nfa(cx, root, mn, false, false, &pcrec_nfa_lower_product, false);
    long long pmin, pmax, emin, emax;
    pcrec_width_walk(cx, mn, &pmin, &pmax);
    int top = pcrec_nfa_mark_distances(cx, mn, 0);
    pcrec_build_min_dfa(cx, &pcrec_bs_match_here, mn, md2, mn->anch_start);
    /* reverse: none on a start-anchored host, whose route (ENG_ATTEMPT,
     * `pcrec_nfa_has_bot`) builds no reverse machine (r153 CHECK-SHAPES) */
    pcrec_build_nfa(cx, root, rn, true, false, &pcrec_nfa_lower_product, false);
    const bool has_rev = !pcrec_nfa_has_bot(rn);
    if (has_rev) {
        pcrec_build_min_dfa(cx, &pcrec_bs_reverse, rn, rd, rn->start);
        /* [CHECKERS] U2e-2 R8 (r168 B1) the SCAN-EDGE pass on the reverse
         * machine, as the driver runs it (compile.c), so every reverse line
         * reads its chains through rev_start_from's arm */
        if (!rd->overflowed) pcrec_scanedge_dfa(cx, rd, false, false);
        reach_agree(cx, rn, k->pat);
    }
    /* [CHECKERS] U3 step 3d-A the window premise of each priming table */
    premise_tally(cx, fn->prime, k->pat, "forward");
    if (has_rev) premise_tally(cx, rn->prime, k->pat, "reverse");
    /* width: the product NFA's walk equals the ERASE NFA's */
    pcrec_build_nfa(cx, root, en, false, false, &pcrec_nfa_lower_erase, false);
    pcrec_width_walk(cx, en, &emin, &emax);
    /* r161 SIMULATE-3 a `\G` host starts past 0 in its `\G` family; with a
     * consumed checker it has NO correct start in the machine (the column
     * has no `\G` rows: §3.10's attempt-look decline, U2e), so its @from
     * lines are not driven and say so */
    bool gst = false;
    for (int i = 0; i < fn->n; i++) gst |= fn->st[i].k == N_GSTART;
    const bool from_off = gst && fn->prime != NULL;

    /* the machines the facts line checks, with their behavioural evidence
     * (r161 CHECKS-2/SIMULATE-2): `differ` = some start's answer through
     * its primed row differs from the same start through row 0; `hits` =
     * accept reads with a nonzero `adist` the simulation reached */
    enum { F_SEARCH, F_HERE, F_RETRY, F_REVERSE, F_N };
    static const char *const fname[F_N] = { "search", "match-here", "retry", "reverse" };
    const Dfa *fm[F_N] = { fd, ad, ne, rd };
    bool differ[F_N] = { false };
    long hits[F_N] = { 0 }, junk = 0;
    /* U3 3d-B `s0-fresh`, the INDEPENDENT letter per forward machine (the
     * reverse machine never carries the fact: 0, so `s0-stale` = primed) */
    const int fresh[F_N] = { fresh_search, fresh_here, fresh_retry, 0 };

    Tally t[M_N];
    memset(t, 0, sizeof t);
    char buf[SUBJ_MAX + 24];
    uint8_t s[SUBJ_MAX];
    int pool_max = 0;   /* the longest subject simulated (K174 (2)) */
    Pool pool = pool_open(k);
    for (int n; (n = next_subject(&pool, s)) >= 0; ) {
        if (n > pool_max) pool_max = n;
        memcpy(buf, s, (size_t)n);
        buf[n] = 0;
        int ps, pe, as, ae, rs, re;
        p2_run(code, md, s, n, 0, &ps, &pe);
        p2_run(code, md, s, n, P2_ANCHORED, &as, &ae);
        p2_run(code, md, s, n, P2_ANCHORED | P2_NOTEMPTY_ATSTART, &rs, &re);
        int g = fwd_end(fd, fd->s0, s, n, &hits[F_SEARCH]);
        tally(&t[M_SEARCH], g == pe, buf, g, pe);
        g = fwd_end(fr, fr->s0, s, n, &junk);
        tally(&t[M_SEARCH_RAW], g == pe, buf, g, pe);
        g = fwd_end(ad, ad->s0, s, n, &hits[F_HERE]);
        tally(&t[M_HERE], g == ae, buf, g, ae);
        g = fwd_end(ne, ne->s0, s, n, &hits[F_RETRY]);
        tally(&t[M_RETRY], g == re, buf, g, re);
        g = fwd_end(md2, md2->s0, s, n, &junk);
        tally(&t[M_MARKED], g == ae, buf, g, ae);
        /* [CHECKERS] U2c-3 a consumed-side reverse checker (a lookahead) is
         * primed now, so every end is reached (the RESOLVE phase below
         * `search_from` is U2d's, and from 0 there is nothing below) */
        if (has_rev && pe >= 0 && ps >= 0) {
            const int row = pe < n ? prime_row(rn->prime, s, n, pe, true) : 0;
            g = rev_start(cx, rd, s, n, pe, row, &junk);
            tally(&t[M_REVERSE], g == ps, buf, g, ps);
        } else if (has_rev && pe == P2_INCONCLUSIVE) {
            t[M_REVERSE].inc++;   /* its reference is the search's (r154) */
        }
        /* the reverse machine's facts evidence (r161 CHECKS-2), from EVERY
         * end, not only libpcre2's: a reverse walk is a function of its end,
         * so its answer through the primed row and through row 0 compare
         * without a reference (at e == n the start is `s0`, row 0) */
        for (int e = 0; has_rev && e <= n; e++) {
            const int row = e < n ? prime_row(rn->prime, s, n, e, true) : 0;
            g = rev_start(cx, rd, s, n, e, row, &hits[F_REVERSE]);
            if (row != 0 && rev_start(cx, rd, s, n, e, 0, &junk) != g)
                differ[F_REVERSE] = true;
        }
        /* [CHECKERS] U2c-3 every startpos past 0: the forward machines
         * started from the column at the primed row (one line per machine;
         * a subject counts once per startpos) */
        for (int from = 1; !from_off && from <= n; from++) {
            snprintf(buf + n, sizeof buf - (size_t)n, "@%d", from);
            p2_run_from(code, md, s, n, from, 0, &ps, &pe);
            p2_run_from(code, md, s, n, from, P2_ANCHORED, &as, &ae);
            p2_run_from(code, md, s, n, from, P2_ANCHORED | P2_NOTEMPTY_ATSTART,
                        &rs, &re);
            const int row = gst ? 0 : prime_row(fn->prime, s, n, from, false);
            const int want[3] = { pe, ae, re };
            for (int f = F_SEARCH; f <= F_RETRY; f++) {
                const Dfa *x = fm[f];
                g = fwd_end_from(x, fwd_seed(cx, x, s, from, row, gst), s, n, from,
                                 &hits[f]);
                tally(&t[M_SEARCH_FROM + f], g == want[f], buf, g, want[f]);
                if (row != 0 &&
                    fwd_end_from(x, fwd_seed(cx, x, s, from, 0, false), s, n,
                                 from, &junk) != g)
                    differ[f] = true;
            }
            /* [CHECKERS] U2d the reverse pass from libpcre2's end for this
             * start position, through the switch */
            if (has_rev && pe >= 0 && ps >= 0) {
                const int rrow = pe < n ? prime_row(rn->prime, s, n, pe, true) : 0;
                g = rev_start_from(cx, rd, s, n, pe, rrow, from, &hits[F_REVERSE]);
                tally(&t[M_REVERSE_FROM], g == ps, buf, g, ps);
            } else if (has_rev && pe == P2_INCONCLUSIVE) {
                t[M_REVERSE_FROM].inc++;
            }
        }
        buf[n] = 0;
        /* [CHECKERS] U2d find-all, the machines composed as the emitted
         * iterator composes them, against libpcre2's own iteration (not
         * driven where the @from lines are not: a `\G` host) */
        if (has_rev && !gst) {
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
    /* r170 CHECKSNEW-7: did the pool simulate the case's extra subject? */
    const Extra *xe = extra_of(k->pat);
    if (xe) {
        extra_cases++;
        if (pool_max >= (int)strlen(xe->lead) + xe->nrep) extra_ran++;
    }

    /* u2efix (r164 R-1) the never-match proof: a pattern with a positive
     * subject is not proved empty (an independent reading: the reference) */
    if (has_rev) {
        bool row0_dead = true;
        for (int u = 0; u < rd->natoms; u++) row0_dead &= rd->s1u[u] < 0;
        pair_reach += rd->s0 < 0 && row0_dead && pcrec_dfa_primed(rd);
        pair_cases++;
        if (t[M_SEARCH].pos > 0) {
            pair_pos++;
            if (pcrec_dfa_pair_matches_nothing(fd, rd) && pair_bad++ == 0)
                snprintf(pair_first, sizeof pair_first, "%s", k->pat);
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
                   : m == M_FINDALL && gst
                       ? "not driven: a \\G host (find-all retries from past 0)"
                   : m >= M_SEARCH_FROM && from_off
                       ? "not driven: a \\G host with a consumed checker has no start "
                         "past 0 in the machine (attempt-look declines it, U2e)"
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
    /* [CHECKERS] U2c-3 the machine-fact record (checkers.md §3.10) on every
     * machine with a column (search, match-here, retry, reverse), each fact
     * against an INDEPENDENT reading (r161 CHECKS-2/SIMULATE-2), never the
     * source the build derives it from:
     *   primed       <=> some start's answer through its primed row differs
     *                    from the same start through row 0 (`differ`; the
     *                    machine fact, ruled r161: a constant column is not
     *                    primed). A primed machine whose difference no
     *                    subject of the pool reaches is a FAIL too: the pool
     *                    is exhaustive to maxlen, deeper rows are the count
     *                    rows' (no answers);
     *   resolves     <=> the AST holds a lookaround on the build's UPCOMING
     *                    side (forward: ahead; reverse: behind);
     *   dist_accepts <=> a reached accept read a nonzero `adist` (`hits`);
     * and the column's row 0 IS `s1u[]` (§3.6). Not driven from past 0 (a
     * `\G` host with a consumed checker), `differ` has no evidence: primed
     * is then not compared.
     * K174 / r168b F4 THE SAMPLING BOUND, one rule for both sampled facts:
     * the UNSAFE direction (evidence without the fact: a primed machine
     * read as unprimed, a distance read as none) is always a FAIL. A fact
     * with no evidence is a NOTE, counted and pinned, naming the length of
     * its shortest witness over the case's alphabet against the pool's
     * longest subject: for `dist_accepts` only when that witness is longer
     * than the pool (the fact is a RUN fact since K174 (1), so a short
     * witness the pool missed is a FAIL); for `primed` also where the pool
     * reaches the row (a column whose rows differ only where no answer can
     * tell them apart, `ab(?=cd)$|abcd`'s reverse: the fact is the
     * column's, r161, and over-approximates the answers; it only declines
     * more). */
    {
        bool ok = true;
        char why[256] = "";
        for (int f = 0; f < F_N; f++) {
            if (f == F_REVERSE && !has_rev) continue;
            const Dfa *x = fm[f];
            const bool upc = f == F_REVERSE ? has_behind : has_ahead;
            const PcrecPrime *ptab = f == F_REVERSE ? rn->prime : fn->prime;
            const bool pr_seen0 = !(f != F_REVERSE && from_off);
            if (pr_seen0 && pcrec_dfa_primed(x) && !differ[f]) {
                const int L = primed_witness_len(cx, x, ptab, k->alpha);
                printf("NOTE: %-46s facts: %s primed 1, no answer moved by the column "
                       "(shortest row-moving window %d bytes, pool longest %d)\n",
                       k->pat, fname[f], L, pool_max);
                note_n++;
                differ[f] = true;   /* the NOTE stands for the evidence */
            }
            if (pcrec_dfa_dist_accepts(x) && hits[f] == 0) {
                const int L = dist_witness_len(cx, x, k->alpha);
                if (L > pool_max) {
                    printf("NOTE: %-46s facts: %s dist_accepts 1, no nonzero-distance read "
                           "(shortest witness %d bytes, pool longest %d)\n",
                           k->pat, fname[f], L, pool_max);
                    note_n++;
                    hits[f] = -1;   /* the NOTE stands for the evidence */
                }
            }
            const bool pr_ok = (f != F_REVERSE && from_off) ||
                               pcrec_dfa_primed(x) == differ[f];
            const bool f_ok = pr_ok && pcrec_dfa_resolves(x) == upc &&
                              pcrec_dfa_dist_accepts(x) == (hits[f] != 0);
            if (!f_ok && ok)
                snprintf(why, sizeof why, "%s: primed %d (answers moved by "
                         "the column: %d), resolves %d (AST %d), dist_accepts %d "
                         "(nonzero adist reads %ld)", fname[f],
                         pcrec_dfa_primed(x), differ[f], pcrec_dfa_resolves(x),
                         upc, pcrec_dfa_dist_accepts(x), hits[f]);
            ok &= f_ok;
            for (int u = 0; u < x->natoms; u++)
                if (pcrec_dfa_seed_of(cx, x, 0, u) != x->s1u[u]) {
                    if (ok) snprintf(why, sizeof why, "%s: column row 0 != s1u", fname[f]);
                    ok = false;
                }
            /* [CHECKERS] U2e the decline rows (dfa.c `decline_rows[]`)
             * against checkers.md 3.10's site list, stated HERE by hand:
             * every seed/landing/cover-entry site reads `primed`, the
             * cover's accept reads `dist_accepts`; U2e-2 R5 (checkers.md
             * (g)(1), (a)): a row is a fact SET; LOCATE's rev-end reads
             * `primed` (its `resolves` member deleted by u2e2b6, r174
             * GENERAL-4: rev-end carries the RESOLVE switch since (d)),
             * the landmark's build gate `primed`.
             * Each against the fact's INDEPENDENT reading above (`differ`,
             * the AST's upcoming side, `hits`), so a set holding `p` is not
             * compared where `primed` has no evidence */
            {
                static const struct { PcrecDeclineSite s; const char *facts; } want[] = {
                    /* U3 3d-B: RESEED reads `s0-stale` (`s`: primed AND
                     * NOT the independent `s0-fresh` letter); HAT_RESEED,
                     * new, `primed` */
                    { PCREC_DSITE_RESEED, "s" },      { PCREC_DSITE_WINDOW_RESEED, "p" },
                    { PCREC_DSITE_PINNED, "p" },      { PCREC_DSITE_LANDING, "p" },
                    { PCREC_DSITE_SCAN_HEAD, "p" },   { PCREC_DSITE_REV_END, "p" } ,
                    { PCREC_DSITE_COVER_ENTRY, "p" }, { PCREC_DSITE_COVER_ACCEPT, "dt" },
                    { PCREC_DSITE_LANDMARK, "p" },    { PCREC_DSITE_HAT_RESEED, "p" },
                };
                _Static_assert(sizeof want / sizeof want[0] == PCREC_DSITE_N,
                               "one expectation per declared decline site");
                const bool pr_seen = !(f != F_REVERSE && from_off);
                for (size_t w = 0; w < sizeof want / sizeof want[0]; w++) {
                    const char *fs = want[w].facts;
                    if (strchr(fs, 'p') && !pr_seen) continue;
                    if (strchr(fs, 's') && (!pr_seen || fresh[f] < 0)) continue;
                    const bool exp = (strchr(fs, 'p') && differ[f]) ||
                                     (strchr(fs, 's') && differ[f] && fresh[f] == 0) ||
                                     (strchr(fs, 'd') && hits[f] != 0) ||
                                     (strchr(fs, 't') && x->tagged);
                    if (pcrec_dfa_site_declines(x, want[w].s) != exp) {
                        if (ok) snprintf(why, sizeof why, "%s: decline site %s "
                                         "reads the wrong fact", fname[f],
                                         pcrec_dfa_site_name(want[w].s));
                        ok = false;
                    }
                }
                /* the dead-start column reader: a dead cell in ANY row of
                 * a built column (no column: nothing to read) */
                bool dead = false;
                for (int r = 0; r < (x->nprime ? x->nprime : 1); r++)
                    for (int u = 0; u < x->natoms; u++)
                        dead |= pcrec_dfa_seed_of(cx, x, r, u) < 0;
                if (pcrec_dfa_seedcol_has_dead(x) != (dead && x->seedcol != NULL)) {
                    if (ok) snprintf(why, sizeof why, "%s: dead-start column "
                                     "reader", fname[f]);
                    ok = false;
                }
            }
            /* [CHECKERS] U2e ACCEPT-UNIFORM: a state's accept is uniform iff
             * every view's accept, adist and edge equal view 0's (the three
             * members stated by hand); `dist_only` counts the states whose
             * accept bits agree and whose distance does not, the states a
             * compare of `accept` alone would misread */
            for (int st = 0; st < x->n; st++) {
                const DState *ds = &x->st[st];
                bool uni = true, acc_same = true, dist_same = true;
                for (int u = 1; u < x->natoms; u++) {
                    acc_same &= ds->up[u].accept == ds->up[0].accept;
                    dist_same &= ds->up[u].accept == ds->up[0].accept &&
                                 ds->up[u].adist == ds->up[0].adist;
                    uni &= ds->up[u].accept == ds->up[0].accept &&
                           ds->up[u].adist == ds->up[0].adist &&
                           ds->up[u].edge == ds->up[0].edge;
                }
                dist_only += acc_same && !dist_same;
                edge_only += dist_same && !uni;
                if (pcrec_dstate_accept_uniform(x, ds) != uni) {
                    if (ok) snprintf(why, sizeof why, "%s: state %d accept "
                                     "uniformity", fname[f], st);
                    ok = false;
                }
            }
            /* [CHECKERS] U2d the phase and the switch exist only on the
             * reverse machine of a build with an upcoming checker; a twin is
             * a RESOLVE state, a RESOLVE state has no switch */
            for (int st = 0; st < x->n; st++) {
                const int w = pcrec_dfa_twin(x, st);
                const bool res = pcrec_dfa_phase(x, st) == PCREC_PHASE_RESOLVE;
                const bool p_ok =
                    ((!res && w < 0) || (f == F_REVERSE && upc)) &&
                    (w < 0 || (!res && pcrec_dfa_phase(x, w) == PCREC_PHASE_RESOLVE));
                if (!p_ok && ok)
                    snprintf(why, sizeof why, "%s: state %d phase %s twin %d",
                             fname[f], st, res ? "RESOLVE" : "ADMIT", w);
                ok &= p_ok;
                /* r162 SIMULATE-1/CHECKS-5 the phase is CLOSED under the
                 * byte transitions: a RESOLVE state steps (under the
                 * RESOLVE Mach) to RESOLVE states, an ADMIT state to ADMIT
                 * ones; only the switch crosses (dead is -1, no state) */
                for (int c = 0; c < x->ncls; c++) {
                    const int to = x->st[st].tr[c];
                    if (to < 0 || (pcrec_dfa_phase(x, to) == PCREC_PHASE_RESOLVE) == res)
                        continue;
                    if (ok)
                        snprintf(why, sizeof why, "%s: phase crosses on a byte: "
                                 "state %d (%s) class %d -> %d", fname[f], st,
                                 res ? "RESOLVE" : "ADMIT", c, to);
                    ok = false;
                }
            }
            /* ... and every START state (`s0`, each start-index row) is ADMIT */
            for (int r = 0; r < (x->nprime ? x->nprime : 1); r++)
                for (int u = 0; u < x->natoms; u++) {
                    const int s = pcrec_dfa_seed_of(cx, x, r, u);
                    if (s >= 0 && pcrec_dfa_phase(x, s) == PCREC_PHASE_RESOLVE) {
                        if (ok) snprintf(why, sizeof why, "%s: start row %d atom %d "
                                         "is a RESOLVE state", fname[f], r, u);
                        ok = false;
                    }
                }
            if (x->s0 >= 0 && pcrec_dfa_phase(x, x->s0) == PCREC_PHASE_RESOLVE) {
                if (ok) snprintf(why, sizeof why, "%s: s0 is a RESOLVE state", fname[f]);
                ok = false;
            }
        }
        if (ok) {
            pass_n++;
            printf("PASS: %-46s facts primed %d%d%d%d resolves %d%d%d%d dist %d%d%d%d rows %d/%d\n",
                   k->pat,
                   pcrec_dfa_primed(fd), pcrec_dfa_primed(ad), pcrec_dfa_primed(ne),
                   has_rev && pcrec_dfa_primed(rd),
                   pcrec_dfa_resolves(fd), pcrec_dfa_resolves(ad), pcrec_dfa_resolves(ne),
                   has_rev && pcrec_dfa_resolves(rd),
                   pcrec_dfa_dist_accepts(fd), pcrec_dfa_dist_accepts(ad),
                   pcrec_dfa_dist_accepts(ne), has_rev && pcrec_dfa_dist_accepts(rd),
                   fn->prime ? fn->prime->nrows : 1,
                   has_rev && rn->prime ? rn->prime->nrows : 1);
        } else {
            fprintf(stderr, "FAIL: %s: facts: %s\n", k->pat, why);
            fail_n++;
        }
    }
    int nres = 0;
    for (int st = 0; st < rd->n; st++)
        nres += pcrec_dfa_phase(rd, st) == PCREC_PHASE_RESOLVE;
    printf("INFO: %-46s states search %d (unminimized %d) reverse %d "
           "(resolve %d) match-here %d retry %d atoms %d\n", k->pat, fd->n, fr->n,
           rd->n, nres, ad->n, ne->n, fd->natoms);

    if (fr->n > 1) {
        pcrec_build_dfa(cx, fn, &B.cap1, true, false, 1, PCREC_MAX_TABLE_ENTRIES, fn->start, true);
        if (B.cap1.overflowed) {
            cap1_declined++;
            if (B.cap1.n != 0 || B.cap1.s0 != -1 || B.cap1.seedcol) cap1_bad++;
        }
        cap1_interned++;
    }

    restore_looks(&sl);
}

/* [CHECKERS] U2c-3 a count row's (CK_COUNT) build charge and priming rows */
static long long count_charged;
static int count_rows;
static long long count_reads;   /* the build's checker-slot examinations */
/* [CHECKERS] U2d the count row being run (its `rev` picks the machine) */
static const CountCase *count_cur;

/* Builds the forward search of a count row (CK_COUNT): the wrapped product
 * NFA through the search row, the charge read around it. */
static void run_count(Ctx *cx, Ast *root)
{
    SaveList sl;
    point_looks(root, &sl, cur->pat);
    const long long before = cx->subset_elems;
    const long long r0 = cx->chk_reads;
    if (count_cur && count_cur->rev) {   /* [CHECKERS] U2d the reverse machine alone */
        pcrec_build_nfa(cx, root, &B.rn, true, false, &pcrec_nfa_lower_product, false);
        pcrec_build_min_dfa(cx, &pcrec_bs_reverse, &B.rn, &B.rd, B.rn.start);
    } else {
        pcrec_build_nfa(cx, root, &B.fn, false, false, &pcrec_nfa_lower_product, false);
        pcrec_nfa_wrap_unanchored(cx, &B.fn, PCREC_WRAP_GATE_COMPILE);
        pcrec_build_min_dfa(cx, &pcrec_bs_search, &B.fn, &B.fd, B.fn.start);
    }
    count_reads = cx->chk_reads - r0;
    count_charged = cx->subset_elems - before;
    count_rows = B.fn.prime ? B.fn.prime->nrows : 1;
    restore_looks(&sl);
}

/* [CHECKERS] U2c-2 an optional decline row's build (CK_OPTDECLINE): the
 * forward product NFA, wrapped, and ONE build, the OPTIONAL match-here row
 * (the driver's own order builds the mandatory search first, which refuses
 * first and would hide it). Reads the machine's `overflowed` and the
 * compile's charge total after it. */
static bool opt_overflowed, opt_primed;
static long long opt_charged;
static long long opt_arena_grew;   /* arena block bytes across the build */

/* [CHECKERS] r160 F-14 THE ARENA-TOP PIN: the compile's arena may hold at
 * most this much more after the declined build than before it. What stays
 * is the checker machines `pcrec_build_min_dfa` builds BEFORE the decline
 * frame is armed (measured: one 64 KiB block at k = 20 and k = 26); the
 * declined build itself is released at the landing (the frame's `arena-top`
 * row). Measured with that row's release deleted: +184,811,520 bytes
 * (k = 20) and +236,482,560 (k = 26), three orders above this bound, which
 * is 4 blocks of the arena's 64 KiB minimum (src/core/arena.c ABLOCK_MIN):
 * a margin for the checker machines, not a tuned figure. */
#define OPT_ARENA_MAX_GROWTH (4LL * 64 * 1024)

/* The bytes the compile's arena holds in blocks. */
static long long arena_held(const Arena *a)
{
    long long n = 0;
    for (const ABlock *b = a->head; b; b = b->next) n += (long long)b->cap;
    return n;
}

static void run_optdecline(Ctx *cx, Ast *root)
{
    SaveList sl;
    point_looks(root, &sl, cur->pat);
    pcrec_build_nfa(cx, root, &B.fn, false, false, &pcrec_nfa_lower_product, false);
    pcrec_nfa_wrap_unanchored(cx, &B.fn, PCREC_WRAP_GATE_COMPILE);
    long long held = arena_held(&cx->arena);
    pcrec_build_min_dfa(cx, &pcrec_bs_match_here, &B.fn, &B.ad, B.fn.anch_start);
    opt_arena_grew = arena_held(&cx->arena) - held;
    opt_overflowed = B.ad.overflowed;
    opt_primed = B.fn.prime != NULL;
    opt_charged = cx->subset_elems;
    restore_looks(&sl);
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
    /* u2efix (r164 R-13) the hook runs BEFORE the E1 seal, and the host's
     * COMPILE gate reads `nullable`: seal E1 here, on the structural tree,
     * as compile.c does (the compile re-seals it after the hook), so the
     * host wraps with its real gate and a checker given the COMPILE gate
     * (S3893) is red for the gate's own effect, not for an unsealed ask */
    pcrec_facts_seal_e1(cx, root);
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
    pcrec_build_nfa(cx, root, fn, false, false, &pcrec_nfa_lower_product, false);
    const bool built_chk = fn->nchk > 0;
    /* the HOST takes the artifact's own gate (COMPILE: E1 is sealed above);
     * the checkers inside it are wrapped NONE by their build (3.1) */
    pcrec_nfa_wrap_unanchored(cx, fn, PCREC_WRAP_GATE_COMPILE);
    pcrec_build_min_dfa(cx, &pcrec_bs_search, fn, fd, fn->start);
    s0fresh_agree(cx, fd, fn->prime, k->pat);    /* before the scan-edge pass */
    reach_agree(cx, fn, k->pat);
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
                long junk = 0;
                const int row = prime_row(fn->prime, s, n, bnd[b], false);
                int g = fwd_end_from(fd, fwd_seed(cx, fd, s, bnd[b], row, false), s, n,
                                     bnd[b], &junk);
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
    utf8_done = true;
}

static Ast *hook(Ctx *cx, Ast *root)
{
    if (!hook_ran) {
        hook_ran = true;
        if (cur->kind == CK_UTF8) run_utf8(cx, root);
        else if (cur->kind == CK_OPTDECLINE || cur->kind == CK_PRIMEDECLINE)
            run_optdecline(cx, root);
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

/* The checker-slot examinations of the forward search build of `pat`
 * (run_count's), or -1 when it does not build. */
static long long reads_of(const char *pat, const pcrec_options *o)
{
    static Case kc;
    kc = (Case){ pat, "", CK_COUNT };
    count_cur = NULL;   /* the forward search */
    pcrec_output out;
    pcrec_error err;
    memset(&out, 0, sizeof out);
    cur = &kc;
    hook_ran = false;
    int rc = pcrec_compile_driver(pat, o, &out, &err, NULL, NULL,
                                  hook, NULL, NULL, NULL);
    builds_free();
    if (rc == 0) pcrec_output_free(&out);
    return rc != 0 || !hook_ran ? -1 : count_reads;
}

/* Runs read ratio row `ci` (reads[] above): PASS iff both sizes build and
 * the 2K build's checker reads are at most `max` times the K build's. */
static void read_row(const ReadCase *ci, const pcrec_options *o)
{
    const long long a = reads_of(ci->pat, o), b = reads_of(ci->pat2, o);
    if (a > 0 && b > 0 && (double)b <= ci->max * (double)a) {
        printf("PASS: %-46.46s reads: x%.2f per doubling (%lld -> %lld), at most x%.1f\n",
               ci->pat, (double)b / (double)a, a, b, ci->max);
        pass_n++;
    } else {
        fprintf(stderr, "FAIL: %.46s: read row: %lld -> %lld (x%.2f), at most x%.1f\n",
                ci->pat, a, b, a > 0 ? (double)b / (double)a : 0.0, ci->max);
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
    opt_arena_grew = -1;
    int rc = pcrec_compile_driver(ci->pat, o, &out, &err, NULL, NULL,
                                  hook, NULL, NULL, NULL);
    builds_free();
    if (rc == 0) pcrec_output_free(&out);
    (void)set_cap(0);
    if (rc == 0 && hook_ran && opt_overflowed && opt_charged > cap && opt_charged < 2 * cap &&
        opt_arena_grew >= 0 && opt_arena_grew <= OPT_ARENA_MAX_GROWTH) {
        printf("PASS: %.46s... optional row declines mid-closure (k = %d, charged %lld in (K7, 2 x K7), arena +%lld bytes)\n",
               ci->pat, k, opt_charged, opt_arena_grew);
        pass_n++;
    } else {
        fprintf(stderr, "FAIL: %.46s...: optional row (k = %d): %s; overflowed %d, charged %lld "
                "(K7 %lld; must lie in (K7, 2 x K7)), arena +%lld bytes across the build "
                "(at most %lld: the declined build's arena released at its landing)\n", ci->pat, k,
                rc ? err.msg : hook_ran ? "compiled" : "hook not run",
                (int)opt_overflowed, opt_charged, cap, opt_arena_grew, OPT_ARENA_MAX_GROWTH);
        fail_n++;
    }
}

/* Runs priming-decline row `ci` (CK_PRIMEDECLINE above) in-process. */
static void primedecline_row(const Case *ci, const pcrec_options *o)
{
    const long long cap = PCREC_MAX_SUBSET_ELEMS;
    pcrec_output out;
    pcrec_error err;
    memset(&out, 0, sizeof out);
    cur = ci;
    hook_ran = false;
    opt_overflowed = opt_primed = false;
    opt_charged = 0;
    opt_arena_grew = -1;
    int rc = pcrec_compile_driver(ci->pat, o, &out, &err, NULL, NULL,
                                  hook, NULL, NULL, NULL);
    builds_free();
    if (rc == 0) pcrec_output_free(&out);
    if (rc == 0 && hook_ran && opt_overflowed && !opt_primed && opt_charged < cap &&
        opt_arena_grew >= 0 && opt_arena_grew <= OPT_ARENA_MAX_GROWTH) {
        printf("PASS: %-46.46s optional primed build declines at the priming row (charged %lld, arena +%lld bytes)\n",
               ci->pat, opt_charged, opt_arena_grew);
        pass_n++;
    } else {
        fprintf(stderr, "FAIL: %.46s: optional priming row: %s; overflowed %d, "
                "table left %d, charged %lld (below K7 %lld), arena +%lld bytes "
                "(at most %lld)\n", ci->pat,
                rc ? err.msg : hook_ran ? "compiled" : "hook not run",
                (int)opt_overflowed, (int)opt_primed, opt_charged, cap,
                opt_arena_grew, OPT_ARENA_MAX_GROWTH);
        fail_n++;
    }
}

int main(int argc, char **argv)
{
    Case one = { argc > 2 ? argv[1] : NULL, argc > 2 ? argv[2] : NULL,
                 argc > 3 && strcmp(argv[3], "plain") == 0 ? CK_PLAIN
                 : argc > 3 && strcmp(argv[3], "decline") == 0 ? CK_DECLINE
                 : argc > 3 && strcmp(argv[3], "optdecline") == 0 ? CK_OPTDECLINE
                 : argc > 3 && strcmp(argv[3], "primedecline") == 0 ? CK_PRIMEDECLINE
                 : argc > 3 && strcmp(argv[3], "utf8") == 0 ? CK_UTF8
                 : CK_PRODUCT };
    /* `product_check optdecline`: the decline rows that land INSIDE an
     * optional build alone, i.e. every body `decline_framed` runs (the
     * machine build: CK_OPTDECLINE; the priming walk: CK_PRIMEDECLINE; r165
     * R-1) (the memory gate's valgrind run, docs/testing.md "The
     * setjmp-memory gate") */
    const bool only_opt = argc == 2 && strcmp(argv[1], "optdecline") == 0;
    /* [CHECKERS] U2d `product_check counts`: the COUNT rows alone (the
     * lane's n/2n/4n and decline-time measurements) */
    const bool only_counts = argc == 2 && strcmp(argv[1], "counts") == 0;
    /* r162 CHECKS-2 `product_check collide`: the answer cases again with
     * every product state hashed to one slot (src/ir/dfa.c's test-only
     * `Dfa.hash_collide`), so only intern's KEY COMPARE keeps an ADMIT and
     * a RESOLVE state of equal content apart: the phase compare's net */
    const bool only_collide = argc == 2 && strcmp(argv[1], "collide") == 0;
    if (only_collide) setenv("PCREC_DFA_HASH_COLLIDE", "1", 1);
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
        if (only_opt && ci->kind != CK_OPTDECLINE && ci->kind != CK_PRIMEDECLINE) continue;
        if (only_counts) break;
        if (only_collide && ci->kind != CK_PRODUCT && ci->kind != CK_PLAIN) continue;
        if (ci->kind == CK_DECLINE) { decline_row(ci, &o); continue; }
        if (ci->kind == CK_OPTDECLINE) { optdecline_row(ci, &o); continue; }
        if (ci->kind == CK_PRIMEDECLINE) { primedecline_row(ci, &o); continue; }
        cur = ci;
        hook_ran = false;
        utf8_done = false;
        if (ci->kind == CK_UTF8) utf8_any = true;
        memset(&out, 0, sizeof out);
        int rc = pcrec_compile_driver(ci->pat, &o, &out, &err, NULL, NULL,
                                      hook, NULL, NULL, NULL);
        builds_free();   /* both paths: a refusal strands them (DECLINE-ROW) */
        if (rc != 0 && ci->kind == CK_UTF8 && utf8_done) continue;   /* run_utf8's note */
        if (rc != 0) {
            fprintf(stderr, "FAIL: %s: compile: %s\n", ci->pat, err.msg);
            fail_n++;
            continue;
        }
        pcrec_output_free(&out);
        if (!hook_ran) { fprintf(stderr, "FAIL: %s: hook not run\n", ci->pat); fail_n++; }
    }
    for (int i = 0; !one.pat && !only_opt && !only_collide && i < NCOUNTS; i++) {
        pcrec_options o;
        pcrec_default_options(&o);
        o.engine = PCREC_ENGINE_VM;
        o.features = "all";
        count_row(&counts[i], &o);
    }
    for (int i = 0; !one.pat && !only_opt && !only_collide && i < NREADS; i++) {
        pcrec_options o;
        pcrec_default_options(&o);
        o.engine = PCREC_ENGINE_VM;
        o.features = "all";
        read_row(&reads[i], &o);
    }
    /* [CHECKERS] U2e-2 (j) ACCEPT-UNIFORM's `> 0` pin (r164 R-15 left it a
     * NOTE): `abcd\b|ab(?=cd)` holds states that agree in accept and differ
     * in distance, so an accept-only `pcrec_dstate_accept_uniform` is red on
     * the per-state compare above; a case list that loses every such state
     * is red HERE, not a quiet zero */
    if (!only_counts && !one.pat) {
        /* r175 CHECKS-2: the two position arms, each its own `> 0` pin */
        if (dist_only > 0) {
            printf("PASS: accept-uniform: %d states agree in accept and differ in distance "
                   "(U2e-2 (j) adist arm; > 0)\n", dist_only);
            pass_n++;
        } else {
            printf("FAIL: accept-uniform: no state agrees in accept and differs in distance "
                   "(the witness `abcd\\b|ab(?=cd)` lost; U2e-2 (j))\n");
            fail_n++;
        }
        if (edge_only > 0) {
            printf("PASS: accept-uniform: %d states agree in accept and distance and differ "
                   "in the edge accept (r175 CHECKS-2 edge arm; > 0)\n", edge_only);
            pass_n++;
        } else {
            printf("FAIL: accept-uniform: no state agrees in accept and distance and differs "
                   "in the edge accept (the witness `(?<!ab)c\\b` lost; r175 CHECKS-2)\n");
            fail_n++;
        }
    }
    if (!only_opt && !only_counts && !one.pat) {   /* r165 R-6: counts runs no case */
        if (pair_bad == 0 && pair_reach >= PAIR_REACH_MIN && pair_pos > 0) {
            printf("PASS: the never-match proof calls none of %d cases with a positive "
                   "empty (%d with a reverse machine; %d reach a primed reverse machine "
                   "with every row-0 start dead, floor %d; r164 R-1)\n",
                   pair_pos, pair_cases, pair_reach, PAIR_REACH_MIN);
            pass_n++;
        } else {
            fprintf(stderr, "FAIL: the never-match proof: %d of %d cases with a positive "
                    "proved empty (first %s); reach %d (floor %d; r164 R-1)\n", pair_bad,
                    pair_pos, pair_bad ? pair_first : "-", pair_reach, PAIR_REACH_MIN);
            fail_n++;
        }
        /* [CHECKERS] U3 step 3d-A THE WINDOW PREMISE (r201 A-5): every bounded
         * priming table the cases build, by the pair walk; floor PREMISE_TABLES_MIN */
        if (prem_bad == 0 && prem_tables >= PREMISE_TABLES_MIN && prem_skip == 0) {
            printf("PASS: window premise: %d bounded priming tables, the whole-history "
                   "row = the window row by the pair walk (%d unchecked over %d rows; "
                   "checkers.md step 3d-A)\n", prem_tables, prem_skip, PREMISE_ROWS_MAX);
            pass_n++;
        } else {
            fprintf(stderr, "FAIL: window premise: %d of %d priming tables fail the pair "
                    "walk (first %s; floor %d tables, %d unchecked, none allowed)\n",
                    prem_bad, prem_tables, prem_bad ? prem_first : "-",
                    PREMISE_TABLES_MIN, prem_skip);
            fail_n++;
        }
        /* [CHECKERS] U3 3d-B R-2 THE `s0-fresh` LETTER: every primed forward
         * machine the cases build, the build's fact equal to the independent
         * walk; both readings must occur (floors S0F_HOLDS_MIN/S0F_FAILS_MIN) */
        const int s0f_hmin = only_collide ? S0F_HOLDS_MIN_COLLIDE : S0F_HOLDS_MIN;
        if (s0f_bad == 0 && s0f_skip == 0 && s0f_holds >= s0f_hmin &&
            s0f_fails >= S0F_FAILS_MIN && s0f_budget >= S0F_BUDGET_MIN) {
            printf("PASS: s0-fresh: %d primed forward machines, the build's fact = the "
                   "independent walk (%d hold, %d fail; checkers.md 3d-B R-2), "
                   "%d budget exits\n",
                   s0f_holds + s0f_fails, s0f_holds, s0f_fails, s0f_budget);
            pass_n++;
        } else {
            fprintf(stderr, "FAIL: s0-fresh: %d disagree (first %s); %d hold (floor %d), "
                    "%d fail (floor %d), %d budget exits (floor %d), %d unchecked "
                    "(none allowed)\n", s0f_bad,
                    s0f_bad ? s0f_first : "-", s0f_holds, s0f_hmin, s0f_fails,
                    S0F_FAILS_MIN, s0f_budget, S0F_BUDGET_MIN, s0f_skip);
            fail_n++;
        }
        /* r170 CHECKSNEW-7 THE EXTRA SUBJECTS ran: a named line, so a pool
         * that drops them is red here and not only through the pins (every
         * extras[] case is CK_PRODUCT: it runs in the collide pass too) */
        if (extra_cases >= 1 && extra_ran == extra_cases) {
            printf("PASS: extra subjects: simulated for %d of %d cases with one (the "
                   "longest pool subject reaches its length; K174 (2))\n",
                   extra_ran, extra_cases);
            pass_n++;
        } else {
            fprintf(stderr, "FAIL: extra subjects: simulated for %d of %d cases with one "
                    "(floor 1 case; K174 (2))\n", extra_ran, extra_cases);
            fail_n++;
        }
        /* the floor's population is the CK_UTF8 cases' (a run without them,
         * `collide`, has no lookbehind wider in bytes) */
        const int ra_floor = utf8_any ? RA_WIDER_MIN : 0;
        if (ra_bad == 0 && ra_wider >= ra_floor) {
            printf("PASS: reach agreement: %d checkers, bytes >= characters, each side's "
                   "pcrec_nfa_side_reach = the per-checker fold (%d wider in bytes, floor "
                   "%d; U2e-2 R4)\n", ra_chk, ra_wider, ra_floor);
            pass_n++;
        } else {
            fprintf(stderr, "FAIL: reach agreement: %d of %d checkers disagree (first %s); "
                    "%d wider in bytes (floor %d; U2e-2 R4)\n", ra_bad, ra_chk,
                    ra_bad ? ra_first : "-", ra_wider, ra_floor);
            fail_n++;
        }
        /* floor: half the measured count (the cases with 2+ states) */
        if (cap1_bad == 0 && cap1_declined >= CAP1_MIN && cap1_declined == cap1_interned) {
            printf("PASS: a one-state-cap optional decline empties its view on all %d cases "
                   "(n 0, s0 -1; r163 R-3)\n", cap1_declined);
            pass_n++;
        } else {
            fprintf(stderr, "FAIL: one-state-cap optional declines: %d declined of %d built "
                    "(floor %d), %d left a non-empty view (r163 R-3)\n",
                    cap1_declined, cap1_interned, CAP1_MIN, cap1_bad);
            fail_n++;
        }
    }
    printf("product_check: %d passed, %d failed, %d skipped, %d notes\n",
           pass_n, fail_n, skip_n, note_n);
    return fail_n ? 1 : 0;
}
