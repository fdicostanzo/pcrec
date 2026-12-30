/* tests/core/decline_refusal_check.c -- [CHECKERS] U7a (docs/design/checkers/span_row.md "Build units"): THE
 * REFUSAL TEXT OF EVERY ROW OF src/ir/dfa.c's `decline_kinds[]`, whole and byte for byte.
 *
 * Byte identity over the corpus reads artifacts, and a refusal is not one, so moving a refusal's words between
 * the table and its render function would pass every identity gate. Each case crosses one row's limit and
 * compares the caller's whole message and its offset. This file includes dfa.c, so it reads the table: every cell of
 * every row (a row and a route it has a text for) must have a case, and no case a cell without one. A row whose text
 * is one on every route has one case, route `any`. `lookaround-cells` has a second text, without "lower bound", that no known pattern reaches. The
 * literals were taken from the revision before the advice became a column (63f2633c1), where this file runs
 * green unchanged, except the `span` ones (a program with an `&`), written from docs/design/checkers/span_row.md
 * "Size and limits" by U7d.
 *
 * The limits are raise-only for a caller, so the cases of the two element budgets start the attempt's running
 * count at the limit from a compose hook. The lookaround budget's refusal is reachable from no pattern
 * (`decline-product` takes the arrival first, compile.c), so its case makes the arrival from the hook, over a
 * pattern with no lookaround. `one-pass-work` is the same: its arrival only ends the one-pass run and the compile
 * runs again without it (K271), so no caller reads the text and its case makes the arrival from the hook.
 * Sabotage S4924, S4926. */
#include <stdio.h>
#include <string.h>

#include "core/internal.h"
#include "ir/dfa.c"      /* the table; its symbols stand in for the library's own */

typedef enum { AT_NONE, AT_SUBSET, AT_AUTO, AT_LOOK_LB, AT_WORK, AT_WORK_VM } Start;

typedef struct {
    const char *row;      /* the `decline_kinds[]` row's name */
    const char *route;    /* what else could run the pattern: `route_names`, or "any" (one text) */
    int         engine;
    int         utf8;
    uint64_t    flags;
    Start       start;
    const char *pat;
    const char *want;
} Case;

#define ISL(p) "(*UCP)\\b" p "\\b"
static const Case cases[] = {
    { "context-sets", "vm", PCREC_ENGINE_DFA, 0, 0, AT_NONE,
      "(?=a)x|(?=b)x|(?=c)x|(?=d)x|(?=e)x|(?=f)x|(?=g)x|(?=h)x|(?=i)x|(?=j)x|(?=k)x|(?=l)x|(?=m)x|(?=n)x|"
      "(?=o)x|(?=p)x|(?=q)x|(?=r)x|(?=s)x|(?=t)x|(?=u)x|(?=v)x|(?=w)x|(?=y)x|(?=z)x|(?=A)x|(?=B)x|(?=C)x|"
      "(?=D)x|(?=E)x|(?=F)x|(?=G)x|(?=H)x",
      "pattern too complex for the DFA engine (more than 32 context sets on one machine; try --engine=vm)" },
    { "context-sets", "island", PCREC_ENGINE_AUTO, 1, 0, AT_NONE, ISL("(?:"
      "(?=a)x|(?=b)x|(?=c)x|(?=d)x|(?=e)x|(?=f)x|(?=g)x|(?=h)x|(?=i)x|(?=j)x|(?=k)x|(?=l)x|(?=m)x|(?=n)x|"
      "(?=o)x|(?=p)x|(?=q)x|(?=r)x|(?=s)x|(?=t)x|(?=u)x|(?=v)x|(?=w)x|(?=y)x|(?=z)x|(?=A)x|(?=B)x|(?=C)x|"
      "(?=D)x|(?=E)x|(?=F)x|(?=G)x|(?=H)x" ")"),
      "pattern too complex for the DFA engine (more than 32 context sets on one machine; "
      "restrict the word set with (?aW))" },
    { "context-sets", "span", PCREC_ENGINE_AUTO, 0, 0, AT_NONE,
      "(?=a)x|(?=b)x|(?=c)x|(?=d)x|(?=e)x|(?=f)x|(?=g)x|(?=h)x|(?=i)x|(?=j)x|(?=k)x|(?=l)x|(?=m)x|(?=n)x|"
      "(?=o)x|(?=p)x|(?=q)x|(?=r)x|(?=s)x|(?=t)x|(?=u)x|(?=v)x|(?=w)x|(?=y)x|(?=z)x|(?=A)x|(?=B)x|(?=C)x|"
      "(?=D)x|(?=E)x|(?=F)x|(?=G)x|(?=H)x|(?:a&a)",
      "pattern too complex for the DFA engine (more than 32 context sets on one machine; use fewer different ones)" },
    { "context-atoms", "span", PCREC_ENGINE_AUTO, 0, 0, AT_NONE,
      "(?=[bdfhjlnprt])x|(?=[cdghklopst])x|(?=[efghmnop])x|(?=[ijklmnop])x|(?=[qrst])x|(?:a&a)",
      "pattern too complex for the DFA engine (more than 16 context atoms on one machine; use fewer different ones)" },
    { "context-atoms", "vm", PCREC_ENGINE_DFA, 0, 0, AT_NONE,
      "(?=[bdfhjlnprt])x|(?=[cdghklopst])x|(?=[efghmnop])x|(?=[ijklmnop])x|(?=[qrst])x",
      "pattern too complex for the DFA engine (more than 16 context atoms on one machine; try --engine=vm)" },
    { "context-atoms", "island", PCREC_ENGINE_AUTO, 1, 0, AT_NONE,
      ISL("(?:(?=[bdfhjlnprt])x|(?=[cdghklopst])x|(?=[efghmnop])x|(?=[ijklmnop])x|(?=[qrst])x)"),
      "pattern too complex for the DFA engine (more than 16 context atoms on one machine; "
      "restrict the word set with (?aW))" },
    { "island-sets", "island", PCREC_ENGINE_AUTO, 1, 0, AT_NONE,
      ISL("\\p{Greek}\\p{Cyrillic}\\p{Han}\\p{Arabic}\\p{Hebrew}\\p{Thai}\\p{Armenian}\\p{Georgian}"),
      "pattern too complex for the DFA engine (more than 8 non-ASCII character sets on one machine; "
      "restrict the word set with (?aW))" },
    { "island-atoms", "island", PCREC_ENGINE_AUTO, 1, 0, AT_NONE,
      ISL("[\\x{101}\\x{103}\\x{105}\\x{107}\\x{109}\\x{10b}\\x{10d}\\x{10f}\\x{111}\\x{113}\\x{115}\\x{117}"
          "\\x{119}\\x{11b}\\x{11d}]"
          "[\\x{102}\\x{103}\\x{106}\\x{107}\\x{10a}\\x{10b}\\x{10e}\\x{10f}\\x{112}\\x{113}\\x{116}\\x{117}"
          "\\x{11a}\\x{11b}]"
          "[\\x{104}\\x{105}\\x{106}\\x{107}\\x{10c}\\x{10d}\\x{10e}\\x{10f}\\x{114}\\x{115}\\x{116}\\x{117}"
          "\\x{11c}\\x{11d}]"
          "[\\x{108}\\x{109}\\x{10a}\\x{10b}\\x{10c}\\x{10d}\\x{10e}\\x{10f}\\x{118}\\x{119}\\x{11a}\\x{11b}"
          "\\x{11c}\\x{11d}]"
          "[\\x{110}\\x{111}\\x{112}\\x{113}\\x{114}\\x{115}\\x{116}\\x{117}\\x{118}\\x{119}\\x{11a}\\x{11b}"
          "\\x{11c}\\x{11d}]"),
      "pattern too complex for the DFA engine (more than 32 non-ASCII character atoms on one machine; "
      "restrict the word set with (?aW))" },
    { "states", "vm", PCREC_ENGINE_DFA, 0, 0, AT_NONE, "(?:a|b)*a(?:a|b){15}",
      "pattern too complex for the DFA engine (>32000 states; try --engine=vm)" },
    { "states", "island", PCREC_ENGINE_AUTO, 1, 0, AT_NONE, ISL("\\w*a\\w{14}"),
      "pattern too complex for the DFA engine (>32000 states; restrict the word set with (?aW))" },
    { "states", "span", PCREC_ENGINE_AUTO, 0, 0, AT_NONE, "(?:a|b)*a(?:a|b){15}&.*",
      "this pattern needs more than 32000 DFA states, and a pattern with '&' has no other engine; shorten a counted "
      "repeat, use fewer filters, or match the part without '&' in a pattern of its own" },
    { "states-goto", "vm", PCREC_ENGINE_DFA, 0, 0, AT_NONE, "^(?:(?:a|b)*a(?:a|b){14})|x",
      "pattern too complex for the DFA engine (>10000 states; try --engine=vm)" },
    { "states-goto", "span", PCREC_ENGINE_AUTO, 0, 0, AT_NONE, "^(?:(?:a|b)*a(?:a|b){14}&.*)|x",
      "pattern too complex for the DFA engine (>10000 states; raise with --max-dfa-states-goto)" },
    { "k7", "vm", PCREC_ENGINE_DFA, 0, 0, AT_SUBSET, "abc",
      "pattern too complex for the DFA engine (subset construction exceeds 48000000 state-set elements; "
      "try --engine=vm, or raise with --max-subset-elems)" },
    { "k7", "island", PCREC_ENGINE_DFA, 1, 0, AT_SUBSET, ISL("\\w+"),
      "pattern too complex for the DFA engine (subset construction exceeds 48000000 state-set elements; "
      "restrict the word set with (?aW), or raise with --max-subset-elems)" },
    { "k7", "span", PCREC_ENGINE_DFA, 0, 0, AT_SUBSET, "abc&.*",
      "pattern too complex for the DFA engine (subset construction exceeds 48000000 state-set elements; "
      "raise with --max-subset-elems)" },
    /* the machine is the prefilter `-fprefilter` demands of the VM (K286, r435 GENERAL-2): another engine does not
     * help, the caller's own option does */
    { "context-sets", "forced", PCREC_ENGINE_VM, 0, PCREC_FORCE_PREFILTER, AT_NONE,
      "(?=a)x|(?=b)x|(?=c)x|(?=d)x|(?=e)x|(?=f)x|(?=g)x|(?=h)x|(?=i)x|(?=j)x|(?=k)x|(?=l)x|(?=m)x|(?=n)x|"
      "(?=o)x|(?=p)x|(?=q)x|(?=r)x|(?=s)x|(?=t)x|(?=u)x|(?=v)x|(?=w)x|(?=y)x|(?=z)x|(?=A)x|(?=B)x|(?=C)x|"
      "(?=D)x|(?=E)x|(?=F)x|(?=G)x|(?=H)x",
      "pattern too complex for the DFA engine (more than 32 context sets on one machine; drop -fprefilter)" },
    { "context-atoms", "forced", PCREC_ENGINE_VM, 0, PCREC_FORCE_PREFILTER, AT_NONE,
      "(?=[bdfhjlnprt])x|(?=[cdghklopst])x|(?=[efghmnop])x|(?=[ijklmnop])x|(?=[qrst])x",
      "pattern too complex for the DFA engine (more than 16 context atoms on one machine; drop -fprefilter)" },
    { "states", "forced", PCREC_ENGINE_VM, 0, PCREC_FORCE_PREFILTER, AT_NONE, "(?:a|b)*a(?:a|b){15}",
      "pattern too complex for the DFA engine (>32000 states; drop -fprefilter)" },
    { "states-goto", "forced", PCREC_ENGINE_VM, 0, PCREC_FORCE_PREFILTER, AT_NONE, "^(?:(?:a|b)*a(?:a|b){14})|x",
      "pattern too complex for the DFA engine (>10000 states; drop -fprefilter)" },
    { "k7", "forced", PCREC_ENGINE_VM, 0, PCREC_FORCE_PREFILTER, AT_SUBSET, "abc",
      "pattern too complex for the DFA engine (subset construction exceeds 48000000 state-set elements; "
      "drop -fprefilter, or raise with --max-subset-elems)" },
    { "one-pass-work", "forced", PCREC_ENGINE_VM, 0, PCREC_FORCE_PREFILTER, AT_WORK_VM, "abc",
      "the one-pass search's machine costs more than 678 closure steps; try -fno-one-pass-caret" },
    /* a forced prefilter keeps the retry on the VM away, so the caller reads the row's own text */
    { "auto-budget", "any", PCREC_ENGINE_AUTO, 0, PCREC_FORCE_PREFILTER, AT_AUTO, "(a)bc",
      "auto-route DFA attempt exceeds the work budget (30000000 state-set elements; raise with "
      "--max-auto-dfa-elems, or use --engine=dfa for the full 48000000-element cap)" },
    { "nfa-states", "any", PCREC_ENGINE_DFA, 0, 0, AT_NONE, "(?:a{50000}){3}",
      "pattern too large (NFA exceeds 131072 states; raise with --max-nfa-states)" },
    { "lookaround-cells", "any", PCREC_ENGINE_DFA, 0, 0, AT_LOOK_LB, "abc",
      "the lookaround DFA exceeds its cells budget (lower bound 12345 cells > 678; raise with "
      "--max-lookaround-dfa-cells, or deny it with -fno-long-lookaround-dfa)" },
    { "one-pass-work", "vm", PCREC_ENGINE_DFA, 0, 0, AT_WORK, "abc",
      "the one-pass search's machine costs more than 678 closure steps; try -fno-one-pass-caret" },
};

static const Case *cur;

/* Puts the attempt where the case's limit is crossed next (the header). */
static Ast *at_limit(Ctx *cx, Ast *root)
{
    switch (cur->start) {
    case AT_NONE:    break;
    case AT_SUBSET:  cx->subset_elems = (long long)pcrec_limit_value(cx, PCREC_LIMIT_ID(PCREC_MAX_SUBSET_ELEMS)); break;
    case AT_AUTO:    cx->subset_elems = (long long)pcrec_limit_value(cx, PCREC_LIMIT_ID(PCREC_MAX_AUTO_DFA_ELEMS)); break;
    case AT_LOOK_LB: pcrec_look_lb_decline(cx, 678, 12345);
    case AT_WORK_VM: cx->job->fit.chosen = ENGM_VM;   /* the hook runs before the selection */ /* fallthrough */
    case AT_WORK:    decline_arrival(cx, false, false, DK_WORK, (DeclineArg){ 678, 0, "closure steps" });
    }
    return root;
}

int main(void)
{
    int bad = 0;
    for (size_t i = 0; i < sizeof cases / sizeof *cases; i++) {
        pcrec_options o;
        pcrec_output out;
        pcrec_error err;
        cur = &cases[i];
        pcrec_default_options(&o);
        o.features = strchr(cur->pat, '&') ? "all,bool-ops" : "all";
        o.engine = cur->engine;
        o.flags |= cur->flags;
        if (cur->utf8) o.encoding = PCREC_ENC_UTF8;
        memset(&out, 0, sizeof out);
        memset(&err, 0, sizeof err);
        int rc = pcrec_compile_driver(cur->pat, &o, &out, &err, NULL, NULL, at_limit, NULL, NULL, NULL);
        if (rc == 0) pcrec_output_free(&out);
        const char *got = rc ? err.msg : "compiled";
        const int ok = rc && strcmp(got, cur->want) == 0 && err.pos == 0;   /* a limit is the whole pattern's */
        if (!ok) bad++;
        printf("%s: decline_refusal: row=%s route=%s: %s (offset %zu)\n", ok ? "PASS" : "FAIL", cur->row, cur->route, got, err.pos);
        if (!ok) printf("      want: %s (offset 0)\n", cur->want);
    }
    /* The audit: `any` is a case for every cell that says ADVICE_OWN. */
    int cells = 0;
    for (int r = 0; r < DK_N; r++)
        for (int t = 0; t < ROUTE_N; t++) {
            const char *advice = decline_kinds[r].advice[t];
            int has = 0;
            for (size_t i = 0; i < sizeof cases / sizeof *cases; i++)
                has |= !strcmp(cases[i].row, decline_kinds[r].name) &&
                       (!strcmp(cases[i].route, route_names[t]) || (advice && !*advice && !strcmp(cases[i].route, "any")));
            cells += advice != NULL;
            if (has == (advice != NULL)) continue;
            bad++;
            printf("FAIL: decline_refusal: row %s, route %s: %s\n", decline_kinds[r].name, route_names[t],
                   advice ? "no case" : "a case, and the table has no text");
        }
    printf("AUDIT rows=%d cells=%d\n", (int)DK_N, cells);
    return bad != 0;
}
