/* tests/registry/pcre2_check.c — the registry against libpcre2 (step PC-3).
 *
 * WHY THIS EXISTS, and it is not "one more registry test". Everything else
 * that checks the registry reads pcrec's own files. registry_check.c compares
 * the table with the parser; tests/reject/ compares hand-written expectations
 * with the compiler; compliance_section.py compares a document with a dump.
 * All three are pcrec checking pcrec, and R4/R5/R6 each measured the same
 * consequence: a row that is plausibly WRONG in the single home is invisible
 * to every one of them, because the wrongness is what both sides read.
 *
 * This file is the first outside authority in the project. Two claims per row
 * are externally checkable, and nothing checked them before:
 *
 *   RS_REJECTED  the row says "PCRE2 rejects this too, so agreement is
 *                compliance". libpcre2 must REJECT the probe, and with a
 *                MATCHING ERROR IDENTITY — pcrec's message must be PCRE2's
 *                message, not merely some rejection for some other reason.
 *
 *   RS_MODULE    the row says "PCRE2 HAS this construct and pcrec has not
 *                implemented it". libpcre2 must COMPILE the probe. A row that
 *                names a construct PCRE2 does not have fails here, which is
 *                the fabrication check.
 *
 * MIND THE POLARITY. It was recorded backwards in docs/dev/plan.md until R6 caught
 * it, and as written there it would have passed every fabricated row it exists
 * to catch. RS_MODULE must COMPILE. It caught one on the first run: the verb
 * row's probe was `(*...)`, which is not a PCRE2 construct at all.
 *
 * PART 3 IS THE ONE THAT SCALES. Every finding in R4, R5 and R6 ran into the
 * same wall — a check that iterates what EXISTS cannot see what is MISSING —
 * and the only answer the project had was a hand-written manifest covering
 * eight rows. For a NAME-keyed doorway that wall comes down: generate names
 * from a source outside pcrec, ask libpcre2 what each one is, and require
 * pcrec to give the corresponding answer. Delete a verb row, misspell it, or
 * invent one PCRE2 does not have, and this finds it without anyone having
 * written that name down. It depends entirely on Q1 (D25): while one catch-all
 * answered "requires module 'verbs'" for every name, pcrec's answer did not
 * depend on the name and the comparison was vacuous.
 *
 * THE CANDIDATE NAMES COME FROM LIBPCRE2'S OWN BINARY. Not from this file's
 * author's memory of pcre2syntax, and emphatically not from pcrec's table. Four
 * sources, and the file tracks which one produced each name: (1) the shared
 * object dlopen resolved, its ASCII runs expanded to every prefix and suffix;
 * (2) single-character mutations of the names pcrec claims; (3) all 255 single
 * bytes; (4) runs of one letter at the lengths libpcre2's behaviour changes at.
 * The pool is a heuristic; the VERDICT on every candidate is libpcre2 compiling
 * it, which is not — and EVERY name pcrec claims must be produced by source (1)
 * independently, or this fails. Without that last rule the pool can quietly
 * become pcrec's own table, which is the circularity the file exists to break.
 *
 * ALL COMPILES USE options = 0 — no PCRE2_UTF, no PCRE2_UCP, no
 * PCRE2_CASELESS. Every claim this file makes is about default 8-bit mode.
 * It measures NO UTF conformance, and `-i` against PCRE2_CASELESS is not
 * covered here either.
 *
 * SKIPPING IS LOUD AND IS NOT A PASS. Without libpcre2-8-0 installed this
 * prints a SKIP banner and exits 0, because a stranger who clones the repo
 * must still get a green `make test`. It prints the library version and path
 * whenever it does run, so a result can be attributed to a build.
 *
 * Build/run: bash tests/registry/run_registry_tests.sh */

/* FIRST: pcre2_abi.h defines _GNU_SOURCE, needed before any libc header. */
#include "../fuzz/pcre2_abi.h"

#include <ctype.h>
#include <stdarg.h>
#include <stdlib.h>

#include "core/internal.h"
#include "parse/ucd_tables.h"
#include "pcrec.h"

static Pcre2Abi pcre2;
static int pass = 0, fail = 0;

/* [ORACLE-LINK]/D98: the resolved library's own major.minor, parsed once in
 * main() from pcre2_abi_version()'s printed string ("10.48 2026-08-31" ->
 * 10, 48). Two checks below (`check_verb_names`'s U15b exclusion,
 * `expected_posix_probes`) are pinned PER RESOLVED VERSION rather than to one
 * number, because direct linking means the reference (10.46) and this box's
 * local library (10.48, Homebrew) are BOTH real, reachable outcomes of a
 * clone of this repo — not a one-time migration where only the new number
 * matters. An unrecognized version fails loudly naming itself (see both call
 * sites) rather than silently accepting whatever it measures. */
static int g_lib_major, g_lib_minor;

/* [REL-1.6] THE VERSION FLOOR (2026-09-22, CI run 35675372280's own
 * measurement). Every check below is written against knowledge this
 * project's two named reference points (10.46, 10.48) carry — the `(?a)`/
 * `(?r)` group modifiers, the CASELESS_RESTRICT/TURKISH_CASING/scs/
 * scan_substring verb names, the two-value `want_probes` pin below — none
 * of which libpcre2 10.42 (Debian/Ubuntu's `libpcre2-dev` package, still
 * what `apt install` resolves on ubuntu-latest as of this writing) has.
 * Before this floor, CI's first real run measured 60 failures here, every
 * one of them this same fact restated once per row: not a regression, a
 * library four minor releases short of what this file assumes. `pcre2_
 * check.c`'s job is comparing pcrec against a SPECIFIC reference, not
 * against "whatever libpcre2 a box happens to have" the way [ORACLE-LINK]
 * treats absence — an older-than-floor library gets the same loud SKIP
 * shape absence does (main(), just below), naming the floor and the
 * resolved version, so a stranger's older distro package reads SKIP, not
 * 60 reds. Bump this pair only alongside a deliberate re-measurement of
 * every version-conditional pin in this file (the `u15b_excluded` 10.47+
 * gate, the `want_probes` 10.46/10.48 pair) against the new floor. */
#define PCREC_PCRE2_FLOOR_MAJOR 10
#define PCREC_PCRE2_FLOOR_MINOR 46

/* [REL-1.11]: `pcrec_compile()` no longer reads src/parse/enabled.c's
 * process-global implicitly — it resolves gating from `pcrec_options.
 * features` per call (D19: a global read would race two concurrent
 * compiles asking for different specs). This file's whole method rests on
 * "pcrec at whatever the current enabled set is" (see `pcrec_try_emit`'s
 * own comment below), installed once per pass via `pcrec_enabled_set_spec`
 * and left in force across many `pcrec_compile()` calls — so every call
 * this file makes to install a spec also updates this mirror, and every
 * compile helper passes it through `opt.features`, which is the ONE
 * mechanism `pcrec_compile()` now reads. Default "none" matches the
 * process-global's own default (empty) that every closed-gate sweep above
 * the GATED pass believes it runs at. */
static const char *g_pc2_features = "none";
static int pc2_set_spec(const char *spec, char *err, size_t errsz)
{
    int rc = pcrec_enabled_set_spec(spec, err, errsz);
    if (rc == 0) g_pc2_features = spec;
    return rc;
}

static void ok(const char *what)  { printf("PASS: %s\n", what); pass++; }
static void bad(const char *fmt, ...) __attribute__((format(printf, 1, 2)));
static void bad(const char *fmt, ...)
{
    va_list ap;
    fflush(stdout);   /* see registry_check.c: unbuffered stderr splices into
                         buffered stdout and breaks line-anchored greps */
    fputs("FAIL: ", stderr);
    va_start(ap, fmt);
    vfprintf(stderr, fmt, ap);
    va_end(ap);
    fputc('\n', stderr);
    fail++;
}

/* ---- the two compilers ------------------------------------------------- */

/* libpcre2: 0 if it compiles, else the PCRE2 error code, with its message. */
static int pcre2_try(const char *pat, size_t len, char *msg, size_t msgsz)
{
    int ec; PCRE2_SIZE eo;
    pcre2_code_8 *re = pcre2.compile((PCRE2_SPTR)pat, len, 0, &ec, &eo, NULL);
    if (re) { pcre2.code_free(re); if (msg) snprintf(msg, msgsz, "ok"); return 0; }
    if (msg) {
        unsigned char b[256];
        pcre2.get_error_message(ec, b, sizeof b);
        snprintf(msg, msgsz, "%s", (char *)b);
    }
    return ec;
}

/* pcrec: 0 if it compiles, -1 with the diagnostic in `msg` (exactly
 * pcrec_error.msg — no CLI decoration). */
static int pcrec_try(const char *pat, char *msg, size_t msgsz)
{
    pcrec_options opt; pcrec_output out; pcrec_error err; int rc;
    pcrec_default_options(&opt);
    opt.features = g_pc2_features;   /* [REL-1.11]: whatever this pass installed */
    memset(&out, 0, sizeof out);
    memset(&err, 0, sizeof err);
    rc = pcrec_compile(pat, &opt, &out, &err);
    if (rc == 0) { pcrec_output_free(&out); return 0; }
    snprintf(msg, msgsz, "%s", err.msg);
    return -1;
}

/* Same as pcrec_try, plus the blame OFFSET (pcrec_error.pos) — needed by the
 * uprops differential below, which pins offset as well as message text
 * (the S27 lesson: an offset is as load-bearing as the words around it). */
static int pcrec_try_pos(const char *pat, char *msg, size_t msgsz, size_t *pos)
{
    pcrec_options opt; pcrec_output out; pcrec_error err; int rc;
    pcrec_default_options(&opt);
    opt.features = g_pc2_features;   /* [REL-1.11]: whatever this pass installed */
    memset(&out, 0, sizeof out);
    memset(&err, 0, sizeof err);
    rc = pcrec_compile(pat, &opt, &out, &err);
    if (rc == 0) { pcrec_output_free(&out); return 0; }
    snprintf(msg, msgsz, "%s", err.msg);
    if (pos) *pos = err.pos;
    return -1;
}

/* ---- part 1 & 2: every registry row, against libpcre2 ------------------ *
 *
 * A row's `syntax` is a probe that reaches pcrec's DOORWAY. That is a weaker
 * contract than "a pattern libpcre2 will compile", and 22 rows need a context
 * PCRE2 insists on: `\1` is a backreference to a group that has to exist,
 * `(?1)` recurses into one, `\k<name>` needs the name declared. The wrappers
 * live HERE rather than in registry.c on purpose — they are facts about what
 * libpcre2 demands, not about pcrec's taxonomy, and registry.c is the home of
 * the second thing only.
 *
 * TWO RULES KEEP THIS FROM GOING VACUOUS.
 *   1. A wrapper MUST CONTAIN the row's `syntax` verbatim. Without that, a
 *      fabricated row could be rescued by wrapping it in something unrelated
 *      that happens to compile, and this check would applaud.
 *   2. A row whose `syntax` does not compile and has NO wrapper is a FAILURE,
 *      never a skip. A new row either compiles as written or forces someone to
 *      write down, deliberately, what context PCRE2 needs. */
/* `tail` matches the ROW's tail (SR-9), NULL meaning "the row with no tail".
 * Without it a wrapper keyed on `(RK_GROUP, 'P')` would answer for all four `P`
 * rows, and the three that need no wrapper would silently get one — which the
 * "a wrapper that is not NECESSARY is an error" check would then report against
 * the wrong row. */
/* [DD-14 wave F] `rowsyntax` JOINS THE KEY, and it joins for the reason
 * `tail` joined at SR-9: module `recursion`'s nine INDEX rows share a
 * (kind, sel, tail) with the PRIMARY row their spelling dispatches on -- that
 * is what an index row IS (D71 item 3) -- so `(?10)` was silently handed
 * `(?1)`'s wrapper `(a)(?1)`, which does not contain `(?10)` and would have
 * been testing a different construct. When `rowsyntax` is set the wrapper
 * matches ONLY the row whose `syntax` is exactly that string, and it is tried
 * FIRST; when it is NULL the (kind, sel, tail) key applies unchanged, which is
 * every wrapper that existed before this wave. */
typedef struct { RegKind kind; int sel; const char *tail; const char *rowsyntax; const char *probe; const char *why; } Wrapper;

static const Wrapper WRAPPERS[] = {
{RK_ESC, 'k', NULL, NULL, "(?<name>a)\\k<name>", "a backreference by name needs the name declared"},
{RK_ESC, 'g', NULL, NULL, "(a)\\g{-1}",          "a relative backreference needs a group to its left"},
{RK_ESC, '1', NULL, NULL, "(a)\\1",                       "PCRE2 error 115 without the group"},
{RK_ESC, '2', NULL, NULL, "(a)(a)\\2",                    "PCRE2 error 115 without the groups"},
{RK_ESC, '3', NULL, NULL, "(a)(a)(a)\\3",                 "PCRE2 error 115 without the groups"},
{RK_ESC, '4', NULL, NULL, "(a)(a)(a)(a)\\4",              "PCRE2 error 115 without the groups"},
{RK_ESC, '5', NULL, NULL, "(a)(a)(a)(a)(a)\\5",           "PCRE2 error 115 without the groups"},
{RK_ESC, '6', NULL, NULL, "(a)(a)(a)(a)(a)(a)\\6",        "PCRE2 error 115 without the groups"},
{RK_ESC, '7', NULL, NULL, "(a)(a)(a)(a)(a)(a)(a)\\7",     "PCRE2 error 115 without the groups"},
{RK_ESC, '8', NULL, NULL, "(a)(a)(a)(a)(a)(a)(a)(a)\\8",  "PCRE2 error 115 without the groups"},
{RK_ESC, '9', NULL, NULL, "(a)(a)(a)(a)(a)(a)(a)(a)(a)\\9","PCRE2 error 115 without the groups"},
{RK_GROUP, '(', NULL, NULL, "(a)(?(1)a|b)",        "a conditional on group 1 needs group 1"},
{RK_GROUP, '&', NULL, NULL, "(?<name>a)(?&name)",  "recursion by name needs the name declared"},
{RK_GROUP, '1', NULL, NULL, "(a)(?1)",                       "recursion into a group needs the group"},
{RK_GROUP, '2', NULL, NULL, "(a)(a)(?2)",                    "recursion into a group needs the group"},
{RK_GROUP, '3', NULL, NULL, "(a)(a)(a)(?3)",                 "recursion into a group needs the group"},
{RK_GROUP, '4', NULL, NULL, "(a)(a)(a)(a)(?4)",              "recursion into a group needs the group"},
{RK_GROUP, '5', NULL, NULL, "(a)(a)(a)(a)(a)(?5)",           "recursion into a group needs the group"},
{RK_GROUP, '6', NULL, NULL, "(a)(a)(a)(a)(a)(a)(?6)",        "recursion into a group needs the group"},
{RK_GROUP, '7', NULL, NULL, "(a)(a)(a)(a)(a)(a)(a)(?7)",     "recursion into a group needs the group"},
{RK_GROUP, '8', NULL, NULL, "(a)(a)(a)(a)(a)(a)(a)(a)(?8)",  "recursion into a group needs the group"},
{RK_GROUP, '9', NULL, NULL, "(a)(a)(a)(a)(a)(a)(a)(a)(a)(?9)","recursion into a group needs the group"},
/* SR-9's two tailed rows. Their `syntax` has to put the construct LEFTMOST for
 * pcrec (which reports the leftmost construct it cannot handle), so the group
 * declaration libpcre2 needs cannot live there — it lives here, which is what
 * this table is for. */
{RK_GROUP, 'P', "=", NULL, "(?<n>a)(?P=n)", "a python-style backreference needs the name declared"},
{RK_GROUP, 'P', ">", NULL, "(?<n>a)(?P>n)", "a python-style subroutine call needs the name declared"},
/* [M6.5.2] the two rows that split the `\g` doorway's SECOND construct out.
 * Same shape and same reason as the `(?P=` / `(?P>` pair above: the row's
 * `syntax` has to put the construct LEFTMOST for pcrec, so the group
 * declaration libpcre2 demands lives here. Note these wrap a SUBROUTINE CALL,
 * not a backreference — which is the whole point of the two rows existing. */
{RK_ESC, 'g', "<",  NULL, "(a)\\g<1>", "a subroutine call by number needs the group"},
{RK_ESC, 'g', "'",  NULL, "(a)\\g'1'", "a subroutine call by number needs the group"},
/* [DD-14 wave F] THE INDEX ROWS' OWN CONTEXTS -- FOUR of the nine; the other
 * five (`(?00)`, `(?+2)(a)(b)`, `(a)x10(?-10)`, `\\g<0>`, `\\g'0'`) compile
 * as written -- a WHOLE-PATTERN call needs no group to exist -- and
 * therefore MUST NOT have one (the "a wrapper that is not NECESSARY is an
 * error" rule below). Keyed by `rowsyntax` because these rows share their
 * primary's (kind, sel, tail) by construction. Every probe is the row's own
 * spelling in the smallest context libpcre2 accepts, and libpcre2's demand is
 * the same one it makes of the primaries: the group has to exist. */
{RK_ESC, 'g', NULL, "\\g<01>", "(a)\\g<01>",
 "a leading-zero subroutine call by number needs the group"},
{RK_ESC, 'g', NULL, "\\g'01'", "(a)\\g'01'",
 "a leading-zero subroutine call by number needs the group"},
{RK_GROUP, '1', NULL, "(?10)", "(a)(a)(a)(a)(a)(a)(a)(a)(a)(a)(?10)",
 "a multi-digit subroutine call needs ten groups"},
{RK_GROUP, '0', NULL, "(?01)", "(a)(?01)",
 "a leading-zero subroutine call names GROUP 1, which has to exist"},
};

/* Substitute `syntax` out of `probe` for an escape libpcre2 always rejects, and
 * report whether the result stops compiling. See the call site for why. */
static int wrapper_is_load_bearing(const char *probe, const char *syntax)
{
    char mutated[512];
    const char *at = strstr(probe, syntax);
    size_t head, taillen;
    if (!at) return 0;
    head = (size_t)(at - probe);
    taillen = strlen(at + strlen(syntax));
    if (head + 2 + taillen + 1 > sizeof mutated) return 0;
    memcpy(mutated, probe, head);
    mutated[head] = '\\';
    mutated[head + 1] = 'Y';
    memcpy(mutated + head + 2, at + strlen(syntax), taillen);
    mutated[head + 2 + taillen] = 0;
    return pcre2_try(mutated, head + 2 + taillen, NULL, 0) != 0;
}

static const Wrapper *wrapper_for(const RegRow *r)
{
    RegKind k = r->kind;
    int sel = r->sel;
    const char *tail = r->tail, *syntax = r->syntax;

    /* THE SYNTAX-KEYED PASS FIRST: an index row and its primary share the
     * (kind, sel, tail) key, so the more specific match has to win or the
     * index row silently inherits a probe that names a different construct. */
    for (size_t i = 0; i < sizeof WRAPPERS / sizeof WRAPPERS[0]; i++) {
        if (!WRAPPERS[i].rowsyntax || !syntax) continue;
        if (strcmp(WRAPPERS[i].rowsyntax, syntax) == 0) return &WRAPPERS[i];
    }
    /* AND AN INDEX ROW INHERITS NOTHING. It shares its primary's key BY
     * CONSTRUCTION (that is what RF_INDEX means, D71 item 3), so the key-based
     * pass below would hand `\g<0>` the module-`backrefs` `\g` row's wrapper
     * `(a)\g{-1}` — a probe that does not contain `\g<0>` and is testing a
     * different construct entirely. An index row gets a wrapper only by being
     * NAMED above, and if it needs none it is tested as written like any other
     * row. */
    if ((r->flags & RF_INDEX) != 0) return NULL;
    for (size_t i = 0; i < sizeof WRAPPERS / sizeof WRAPPERS[0]; i++) {
        if (WRAPPERS[i].rowsyntax) continue;
        if (WRAPPERS[i].kind != k || WRAPPERS[i].sel != sel) continue;
        bool same_tail = (!WRAPPERS[i].tail && !tail) ||
                         (WRAPPERS[i].tail && tail && strcmp(WRAPPERS[i].tail, tail) == 0);
        if (same_tail) return &WRAPPERS[i];
    }
    return NULL;
}

static const char *kind_name(RegKind k)
{
    switch (k) {
    case RK_ESC:          return "esc";
    case RK_GROUP:        return "group";
    case RK_VERB:         return "verb";
    case RK_CLASSBRACKET: return "classbracket";
    /* [M6.4.2] the fifth kind. PC-3 never PROBES a quant-suffix row against
     * libpcre2 — this file's sweeps are per-DOORWAY and there is no doorway —
     * but the mapping must stay total, and `check_rows` iterates RK_COUNT. */
    case RK_QUANTSUFFIX:  return "quantsuffix";
    /* [DD-11.1] the sixth kind, same shape: no doorway, no PC-3 sweep of
     * its own, but `check_rows` iterates RK_COUNT and the mapping must
     * stay total. */
    case RK_BARE:         return "bare";
    default:              return "?";
    }
}

/* [INLINE-C] stage 1b A FAMILY ROW: one RS_REJECTED row that stands for a
 * whole family of malformed spellings PCRE2 rejects with SEVERAL errors, so
 * no one PCRE2 sentence is its message (inline_c.md §2.4, D17: a malformed
 * `(?C` is refused as malformed in every module state, in pcrec's own words,
 * D26). For such a row the identity half of RS_REJECTED is checked BY CODE
 * rather than by text: libpcre2 rejects the row's syntax and every listed
 * member with an error in the declared set, and pcrec refuses each member
 * with the row's own message. The population is asserted below, like the
 * capability exemption's, so a second row cannot quietly take this path.
 * Codes measured against libpcre2 10.46 (lane ic1bfix, 2026-10-26). */
static const struct {
    const char *syntax;
    const char *members[8];
    int         codes[6];
} FAMILY_ROWS[] = {
    { "(?Cx)",
      { "(?C@a@)", "(?C!x!)", "(?C256)", "(?C1", "(?C1x)", "(?C\"a\"",
        "(?C\"a", "a(?C" },
      { 114, 138, 139, 181, 182, 0 } },
};

static bool family_code(size_t f, int rc)
{
    for (size_t i = 0; FAMILY_ROWS[f].codes[i]; i++)
        if (FAMILY_ROWS[f].codes[i] == rc) return true;
    return false;
}

/* The FAMILY_ROWS entry for `r`, or -1. */
static int family_for(const RegRow *r)
{
    for (size_t f = 0; f < sizeof FAMILY_ROWS / sizeof FAMILY_ROWS[0]; f++)
        if (!strcmp(FAMILY_ROWS[f].syntax, r->syntax)) return (int)f;
    return -1;
}

static void check_rows(void)
{
    int wrappers_used = 0;
    int wrapper_hit[sizeof WRAPPERS / sizeof WRAPPERS[0]] = {0};
    int n_capability = 0;
    int n_family = 0;
    char label2[320];

    for (int k = 0; k < RK_COUNT; k++) {
        size_t n;
        const RegRow *rows = pcrec_registry((RegKind)k, &n);
        for (size_t i = 0; i < n; i++) {
            const RegRow *r = &rows[i];
            const Wrapper *w = wrapper_for(r);
            const char *probe = w ? w->probe : r->syntax;
            char label[256], msg[256];

            snprintf(label, sizeof label, "%s %s", kind_name(r->kind), r->syntax);

            if (w) {
                wrappers_used++;
                wrapper_hit[w - WRAPPERS] = 1;
                if (!strstr(w->probe, r->syntax)) {
                    bad("%s: wrapper \"%s\" does not CONTAIN the row's syntax "
                        "\"%s\" — it would be testing something else",
                        label, w->probe, r->syntax);
                    continue;
                }
                /* A wrapper that is not NEEDED is worse than none: it silently
                 * moves the check off the row's own `syntax` and onto a longer
                 * pattern, and it is the natural way to paper over a row that
                 * has started failing for a real reason. */
                if (pcre2_try(r->syntax, strlen(r->syntax), NULL, 0) == 0)
                    bad("%s: the row's own syntax compiles under libpcre2, so the "
                        "wrapper \"%s\" is unnecessary — delete it and let the row "
                        "be tested as written", label, w->probe);
                /* AND THE SYNTAX MUST BE LOAD-BEARING WHERE IT SITS. "Contains
                 * the syntax" is not enough: a critic hid a fabricated row's
                 * syntax inside a PCRE2 comment — `(?#\3)` compiles, and so does
                 * anything else you put there — which satisfied both guards
                 * above and turned the fabrication check into a PASS (R8/C1-F3).
                 *
                 * So substitute the syntax out for `\Y`, which libpcre2 always
                 * rejects (error 103, "unrecognized character follows \"), and
                 * require the wrapper to FAIL. If it still compiles, libpcre2
                 * never parsed that position as syntax and the probe proves
                 * nothing about the row. */
                if (!wrapper_is_load_bearing(w->probe, r->syntax))
                    bad("%s: replacing the row's syntax inside the wrapper \"%s\" "
                        "with an always-invalid escape STILL COMPILES — libpcre2 is "
                        "not parsing that position (a comment? a class?), so the "
                        "probe says nothing about this row", label, w->probe);
            }

            int rc = pcre2_try(probe, strlen(probe), msg, sizeof msg);

            /* AND pcrec's side of the same row. Without this, `check_rows` was
             * a one-sided check: it asked libpcre2 whether the construct exists
             * and never asked pcrec what it does with it, so a row that had
             * started MISCOMPILING — `\K` silently accepted as a literal, say —
             * passed here (R8/C1-F5). registry_check.c does catch that, but a
             * file whose header claims "two claims per row are externally
             * checkable" should check both halves of both claims.
             *
             * pcrec gets the row's OWN `syntax`, never the wrapper: the wrapper
             * exists to satisfy libpcre2's context rules and has nothing to do
             * with reaching pcrec's doorway. */
            char cmsg[256];
            int pcrec_rejected = pcrec_try(r->syntax, cmsg, sizeof cmsg) != 0;
            if (r->status == RS_BASE && pcrec_rejected)
                bad("%s: the row is RS_BASE — pcrec implements it — but pcrec "
                    "REJECTED its own syntax: \"%s\"", label, cmsg);
            else if ((r->flags & RF_OFF_PLAIN) && pcrec_rejected)
                /* [CHECKERS] U7b: with its module off (this binary's state)
                 * the row's syntax is ordinary text, as it is to PCRE2. */
                bad("%s: the row says its syntax is ordinary text without its "
                    "module, but pcrec REJECTED it: \"%s\"", label, cmsg);
            else if (r->status != RS_BASE && !(r->flags & RF_OFF_PLAIN) &&
                     !pcrec_rejected)
                bad("%s: the row is %s, so pcrec must not compile it, and pcrec "
                    "COMPILED '%s'. That is the miscompile the mandate forbids.",
                    label, r->status == RS_MODULE ? "RS_MODULE" : "RS_REJECTED",
                    r->syntax);

            switch (r->status) {
            case RS_BASE:
            case RS_MODULE:
                /* The row claims PCRE2 HAS this construct. */
                if (rc == 0) { ok(label); break; }
                /* A CAPABILITY refusal is PCRE2 confirming the construct, not
                 * denying it: it names the thing and says this MODE cannot have
                 * it. Our oracle compiles with options = 0 and so can never be
                 * in UTF mode, which is why `\N{U+0041}` can never return 0 here
                 * however it is wrapped. Q1 already made this call for error 204
                 * ((*TURKISH_CASING)); 193 is the same shape for `\N{U+dddd}`.
                 *
                 * THIS WIDENS THE ANTI-FABRICATION GUARD, so it is counted and
                 * the count is asserted below. Without that, "the probe did not
                 * compile but the error was in my allow-list" is exactly how a
                 * fabricated row would get in — the failure mode this whole file
                 * exists to prevent. */
                if (rc == 193 || rc == 204) {
                    n_capability++;
                    snprintf(label2, sizeof label2,
                             "%s (libpcre2 recognises it and refuses the MODE: error %d)", label, rc);
                    ok(label2);
                    break;
                }
                if (!w)
                    bad("%s: libpcre2 REJECTS the probe '%s' (error %d: %s).\n"
                        "        An %s row claims PCRE2 has this construct. Either the row "
                        "names something PCRE2 does not have, or the probe needs a context "
                        "wrapper in WRAPPERS[] here.",
                        label, probe, rc, msg,
                        r->status == RS_BASE ? "RS_BASE" : "RS_MODULE");
                else
                    bad("%s: libpcre2 REJECTS the wrapped probe '%s' (error %d: %s).\n"
                        "        The wrapper (%s) no longer supplies what PCRE2 needs.",
                        label, probe, rc, msg, w->why);
                break;

            case RS_REJECTED:
                /* The row claims agreement IS the compliance. Verdict AND
                 * identity: pcrec's own message must be PCRE2's message. A row
                 * rejected for an unrelated reason is not agreement. */
                if (rc == 0) {
                    bad("%s: libpcre2 COMPILES '%s'. The row is RS_REJECTED, which "
                        "claims PCRE2 rejects it too — pcrec is over-rejecting.",
                        label, probe);
                    break;
                }
                if (family_for(r) >= 0) {
                    const size_t f = (size_t)family_for(r);
                    int fbad = 0;
                    n_family++;
                    if (!family_code(f, rc)) {
                        bad("%s: a family row, and libpcre2 rejects its syntax "
                            "with error %d (%s), outside the declared family",
                            label, rc, msg);
                        fbad++;
                    }
                    for (size_t m = 0; m < 8 && FAMILY_ROWS[f].members[m]; m++) {
                        const char *mp = FAMILY_ROWS[f].members[m];
                        char mm[256], pm[256];
                        int mrc = pcre2_try(mp, strlen(mp), mm, sizeof mm);
                        if (!family_code(f, mrc)) {
                            bad("%s: family member '%s': libpcre2 answers %d "
                                "(%s), outside the declared family", label, mp,
                                mrc, mrc ? mm : "compiles");
                            fbad++;
                        }
                        if (pcrec_try(mp, pm, sizeof pm) == 0 ||
                            !r->msg || strcmp(pm, r->msg) != 0) {
                            bad("%s: family member '%s': pcrec must refuse it "
                                "with the row's message, and said \"%s\"",
                                label, mp, pm);
                            fbad++;
                        }
                    }
                    if (!fbad) {
                        snprintf(label2, sizeof label2, "%.200s (family "
                                 "row: all members rejected by both, within "
                                 "its codes)", label);
                        ok(label2);
                    }
                    break;
                }
                if (!r->msg || strcmp(r->msg, msg) != 0) {
                    bad("%s: libpcre2 rejects '%s' with error %d, but the identities differ.\n"
                        "        pcrec:   \"%s\"\n        libpcre2: \"%s\"",
                        label, probe, rc, r->msg ? r->msg : "(none)", msg);
                    break;
                }
                ok(label);
                break;
            }
        }
    }
    /* EXACTLY ONE row may take the capability-refusal path today: `\N{U+0041}`.
     * Asserting the number, not just printing it, is the difference between a
     * counter and a guard — a second row quietly acquiring the exemption is the
     * way this widening turns into the hole it was written to avoid. Raise it
     * deliberately, in the same commit as the row that needs it, or find out why
     * a row stopped compiling under libpcre2. */
    if (n_capability != 1)
        bad("capability-refusal exemptions: %d rows took the 193/204 path, expected "
            "exactly 1 (\\N{U+0041}). This path lets an RS_MODULE row pass without "
            "libpcre2 compiling its probe, so its population is asserted, not counted.",
            n_capability);
    else
        ok("capability-refusal exemptions: exactly 1 row (libpcre2 names the "
           "construct and refuses the mode)");
    /* The family path's population, asserted for the same reason. */
    if (n_family != (int)(sizeof FAMILY_ROWS / sizeof FAMILY_ROWS[0]))
        bad("family rows: %d RS_REJECTED rows took the by-code identity path, "
            "expected %zu (FAMILY_ROWS) -- a family row is gone or renamed, or "
            "a row reached the path it was not declared for", n_family,
            sizeof FAMILY_ROWS / sizeof FAMILY_ROWS[0]);
    else
        ok("family rows: exactly the declared FAMILY_ROWS took the by-code "
           "identity path");

    /* A wrapper for a row that no longer exists would sit here forever looking
     * like coverage. It is the same shape as the stale-count hazard R6 measured
     * in tests/reject/, one level down. */
    for (size_t i = 0; i < sizeof WRAPPERS / sizeof WRAPPERS[0]; i++)
        if (!wrapper_hit[i])
            bad("WRAPPERS[%zu] (%s selector '%c', probe \"%s\") matched no registry "
                "row — the row it was written for is gone", i,
                kind_name(WRAPPERS[i].kind), WRAPPERS[i].sel, WRAPPERS[i].probe);

    printf("  (%d of the probes needed a context wrapper; %zu wrappers defined)\n",
           wrappers_used, sizeof WRAPPERS / sizeof WRAPPERS[0]);
}

/* ---- part 3: the verb NAME differential -------------------------------- */

/* What libpcre2's answer OBLIGES pcrec to say. Total: every error code lands
 * in exactly one bucket. ONE exclusion exists on top of that, added
 * 2026-08-12 for K15 (docs/dev/known_issues.md): a verb name over the
 * 128-code-unit cap made entirely of non-identifier bytes gets pcrec's
 * "too long" message (its own extent scan hits the cap before it ever
 * compares the run to a table entry) while libpcre2, whose scan stops at
 * the first non-alnum/`_` byte, answers "not recognized" (160) about the
 * short prefix it actually read. Ruled an acceptable tier-2 divergence
 * (D26) by Frank, 2026-08-12 — see `k15_excluded()` below, which states
 * the exclusion's exact scope: the category comparison for that one cell
 * only, not a skip of the bucket, the candidate, or the form.
 *
 * TWO STRENGTHS OF OBLIGATION, and keeping them apart is the point (R8/C1-F2).
 * For 160, 195, 166 and 109 libpcre2 supplies an IDENTITY — it is saying which
 * thing is wrong — and pcrec must reproduce it exactly. For "it compiled", and
 * for the last bucket, libpcre2 supplies only a VERDICT: it says the construct
 * exists, and it has no opinion at all about what pcrec should call the module
 * that would implement it. Module names are pcrec's own taxonomy and no outside
 * authority can check them.
 *
 * So those two buckets require the diagnostic's SHAPE — a rejection naming some
 * module — and not its text. The first draft required the literal string
 * "(*...) requires module 'verbs'", which quietly made this file the authority
 * on a question libpcre2 was never asked: it certified `(*atomic:a)`,
 * `(*script_run:a)` and `(*UTF)` as belonging to module 'verbs' when in PCRE2's
 * own taxonomy they are atomic groups, script runs and option settings. Worse,
 * it ratcheted the wrong way — the day SR-6 routes those correctly, an exact
 * match would FAIL and someone would have to loosen the conformance test to
 * accept a more correct compiler. A check that must be weakened when the
 * subject improves is measuring the subject against itself.
 *
 * WHAT REMAINS UNCHECKED HERE, said plainly: that `(*ACCEPT)` names module
 * 'verbs' rather than module 'walruses'. tests/reject/'s hand-written rows are
 * the only check of that, exactly as they are for every other doorway. */
enum { OBL_MODULE, OBL_EXACT };

#define K15_TOO_LONG_MSG "subpattern name is too long (maximum 128 code units)"

static int required_answer(int rc, const char **want)
{
    switch (rc) {
    case 160: *want = "(*VERB) not recognized or malformed";          return OBL_EXACT;
    case 195: *want = "(*alpha_assertion) not recognized";            return OBL_EXACT;
    case 166: *want = "(*MARK) must have an argument";                return OBL_EXACT;
    case 109: *want = "quantifier does not follow a repeatable item"; return OBL_EXACT;
    case 148: *want = K15_TOO_LONG_MSG;                                return OBL_EXACT;
    default:  *want = "a rejection naming a module (\"... requires module '...'\")";
              return OBL_MODULE;
    }
}

/* The OBL_MODULE shape. Deliberately not `strstr(msg, "verbs")`.
 * [UCP] OR the ENCODING shape: `(*UTF)`/`(*UTF8)` are real and refused under
 * `byte` by the encoding they restate ("requires --encoding=utf8"), the one
 * way a construct pcrec knows can be refused truthfully without a module
 * (D130 Q2) — D26's tier-2 obligation is to name what would make it legal. */
static int names_a_module(const char *msg)
{
    const char *p = strstr(msg, "requires module '");
    if (strstr(msg, "requires --encoding=")) return 1;
    return p && strchr(p + 17, '\'') != NULL;
}

/* K15 (docs/dev/known_issues.md), ruled ACCEPTABLE tier-2 (D26) by Frank,
 * 2026-08-12. The cell: libpcre2 answers 160 ("not recognized or
 * malformed") because its own name scan stopped at the first
 * non-alnum/`_` byte and the short prefix it extracted matches no table
 * entry; pcrec's extent scan (scans.c) does not stop there — it reads
 * every byte up to `)` `:` `=` EOF — so once that run is over the
 * 128-code-unit cap pcrec answers "too long" before it ever compares the
 * run to a table entry at all. Both are honest refusals of a name that
 * can never match a real verb; only the REFUSAL CATEGORY differs, so
 * D26 places it at tier 2 (wording/category for a construct that is
 * refused either way), not tier 1.
 *
 * Deliberately narrow, matching the ruling exactly:
 *   - fires ONLY when libpcre2 said 160 AND the candidate is over the
 *     128-code-unit cap AND pcrec's message is the too-long text — the
 *     one cell the ruling names;
 *   - under-cap non-identifier runs are NOT excluded (K15's own control:
 *     both engines already agree there — pcrec's extent scan reads the
 *     whole under-cap run, fails the table lookup, and also says "not
 *     recognized") — those stay routed through the normal strcmp above;
 *   - over-cap IDENTIFIER runs are NOT excluded either: libpcre2 enforces
 *     the same 128-unit cap on identifier names (rc 148), and that
 *     bucket's text matches pcrec's exactly, so it was never a mismatch
 *     and never reaches this function. */
static int k15_excluded(const char *nm, int rc, const char *cmsg)
{
    return rc == 160 && strlen(nm) > 128 && strcmp(cmsg, K15_TOO_LONG_MSG) == 0;
}

/* U15b (docs/dev/upstream_issues.md), found on [ORACLE-LINK]'s FIRST real
 * measurement against 10.48 (D98) rather than ruled in advance — this file's
 * whole point is that a divergence like this could not have been SEEN
 * through the old dlopen shim, which never resolved a library newer than
 * the darwin system copy (10.42, itself missing several of these alpha-
 * assertion names outright). K15's shape, one library version over: a
 * candidate that is a single-character MUTATION of a real alpha-assertion
 * long name (`non_atomic_positive_lookahead`, `atomic_script_run`, ...),
 * truncated with no closing punctuation at all (FORMS[5], `"(*%s"`).
 *
 * Under 10.46 libpcre2's alpha-assertion name scan gives up on this shape
 * quickly and answers 195 ("(*alpha_assertion) not recognized") — an
 * OBL_EXACT bucket pcrec's own "(*alpha_assertion) not recognized" message
 * already matches character for character, so this cell has never been a
 * mismatch against the reference. Under 10.48 the SAME candidate text
 * answers 114 ("missing closing parenthesis") instead — `required_answer()`
 * has no named bucket for 114 (nothing in the 10.46-authored table expected
 * a truncated near-miss to ever reach it), so it falls to the generic
 * OBL_MODULE "must name a module" default, which pcrec's ANSWER — still the
 * exact same "(*alpha_assertion) not recognized" text, still correct for
 * what happened — does not satisfy (it names no module, because it isn't
 * one). Twenty candidates measured, D98: `docs/dev/lanes/oralink_report.md`
 * for the full run, `docs/dev/upstream_issues.md` U15b for the ruling.
 *
 * Deliberately narrow, one cell more than K15's:
 *   - fires ONLY on 10.47+ (this project's 10.46 reference must still
 *     score these cells OBL_EXACT the ordinary way — a real regression
 *     there is NOT covered by this exclusion and must still fail);
 *   - fires ONLY when libpcre2 answers 114 AND pcrec's own message is
 *     EXACTLY the alpha-assertion "not recognized" text (never a wider
 *     rc==114 exemption — this project owes a rejection naming a module
 *     for every OTHER real "missing closing parenthesis" divergence, and
 *     nothing here touches those);
 *   - does not touch pcrec's OWN answer text at all — the exclusion is
 *     entirely about which bucket libpcre2's rc gets sorted into on a
 *     newer library, not about relaxing what pcrec must say. */
static int u15b_excluded(int rc, const char *cmsg)
{
    return g_lib_major == 10 && g_lib_minor >= 47 && rc == 114 &&
           strcmp(cmsg, "(*alpha_assertion) not recognized") == 0;
}

/* K14 (MOD-0.1): for a name pcrec's tables mark ROADMAP_NEVER, the owed
 * OBL_MODULE answer is the scope refusal, never a module promise. The name is
 * re-derived from the probe by ext.c's own rule (runs to `)` `:` `=`; an
 * empty name before `:` is the MARK synonym) rather than by calling the
 * doorway — this is a check, and asking the doorway which row it picked in
 * order to check the doorway would share a source with what it controls.
 * libpcre2 cannot arbitrate the roadmap at all (it is pcrec's own taxonomy,
 * exactly like module names), so the independent pins for WHICH names are
 * NEVER are hand-written in tests/reject/; what this file guards is that the
 * two shapes are not swapped between names. */
static int verb_probe_is_never(const char *pat)
{
    const char *p = strstr(pat, "(*");
    if (!p) return 0;
    p += 2;
    const char *q = p;
    while (*q && *q != ')' && *q != ':' && *q != '=') q++;
    const char *name = p;
    size_t len = (size_t)(q - p);
    if (!len && *q == ':') { name = "MARK"; len = 4; }
    const VerbTable *t = pcrec_registry_verb_table(len ? (unsigned char)name[0] : -1);
    const VerbName  *v = t ? pcrec_registry_verb_find(t, name, len) : NULL;
    if (!v) return 0;
    if (v->roadmap == ROADMAP_NEVER) return 1;
    if (v->roadmap == ROADMAP_NONE) {
        const RegRow *r = pcrec_registry_find(RK_VERB, REG_SEL_ANY, NULL, 0);
        return r && r->roadmap == ROADMAP_NEVER;
    }
    return 0;
}

static int is_scope_refusal(const char *msg)
{
    return strstr(msg, "is outside pcrec's scope and no module will implement it") != NULL;
}

/* The "some other error code" bucket, COUNTED PER CODE and printed. The first
 * version of this file described that bucket in a comment naming errors 114,
 * 115 and 204 — and a critic measured what is actually in it: 231 of the 326
 * probes are error 122, "unmatched closing parenthesis", a code the comment did
 * not know existed. The reasoning that licenses the bucket had been checked
 * against a list that excluded its own dominant member.
 *
 * So the file no longer states the contents; it prints them. A reader can
 * reproduce the number, which is the whole difference between a measurement and
 * a remembered one — and if a libpcre2 upgrade introduces a new code here, it
 * appears in the output instead of hiding inside a comment's "etc". */
#define OTHER_CODES_CAP 32
static int      other_code[OTHER_CODES_CAP];
static unsigned other_n[OTHER_CODES_CAP];
static int      other_codes = 0;
static unsigned other_overflow = 0;

static void other_code_seen(int rc)
{
    for (int i = 0; i < other_codes; i++)
        if (other_code[i] == rc) { other_n[i]++; return; }
    if (other_codes == OTHER_CODES_CAP) { other_overflow++; return; }
    other_code[other_codes] = rc;
    other_n[other_codes++] = 1;
}

static void print_other_codes(void)
{
    printf("  the recognised-but-refused bucket, by code:");
    if (!other_codes) { printf(" (empty)\n"); return; }
    for (int i = 0; i < other_codes; i++) {
        unsigned char m[256];
        pcre2.get_error_message(other_code[i], m, sizeof m);
        printf("\n      %4d  n=%-6u %s", other_code[i], other_n[i], (char *)m);
    }
    if (other_overflow)
        printf("\n      (+%u probes with codes beyond the %d-code cap)",
               other_overflow, OTHER_CODES_CAP);
    putchar('\n');
}

/* A candidate-name set with a hash so the pool can be large. */
#define NAMESET_CAP (1u << 19)
static char       *ns_key[NAMESET_CAP];
/* WHICH SOURCE first produced each name. Without this the differential can
 * degrade to pcrec-checks-pcrec and every liveness assertion still passes — a
 * critic measured exactly that (R8/C1-F4): make pool_from_library() succeed but
 * yield nothing, and 84% of the probes still run (they come from mutations of
 * pcrec's OWN table), all four liveness checks pass, "every verb name pcrec
 * claims was reached" passes, and DELETING A REAL VERB ROW becomes invisible.
 * The liveness checks asserted the pool was non-empty; the property that
 * matters is that it is EXTERNAL, and only provenance can assert that. */
enum { NS_LIB = 1, NS_MUT = 2, NS_BYTE = 3 };
static unsigned char ns_src[NAMESET_CAP];
static int         ns_current_src = NS_LIB;
static unsigned    ns_count;
static unsigned    ns_dropped_long;   /* candidate longer than the cap */
static unsigned    ns_dropped_full;   /* the set filled up */

static unsigned ns_hash(const char *s, size_t n)
{
    unsigned h = 2166136261u;
    for (size_t i = 0; i < n; i++) { h ^= (unsigned char)s[i]; h *= 16777619u; }
    return h;
}

/* Returns 1 if newly added. Names may contain any byte except NUL; the pool is
 * built from NUL-terminated runs so that restriction is inherent, and the
 * embedded-NUL case is covered by a hand-written probe below instead. */
static int ns_add(const char *s, size_t n)
{
    if (n == 0) return 0;
    /* Both caps are REPORTED by check_verb_names, never silent: a sweep that
     * quietly stopped covering things reads as a sweep that covered them.
     *
     * This cap was 64, justified as "above every name PCRE2 has (the longest is
     * 30 bytes)". The premise is true and the inference was wrong (R8/C2-4):
     * the longest REAL name bounds where a match can occur, not where libpcre2's
     * REJECTION changes shape — and it changes at 129 bytes, to error 148
     * "subpattern name is too long", a rejection this sweep had never seen. */
    if (n > 256)                       { ns_dropped_long++; return 0; }
    if (ns_count * 2 >= NAMESET_CAP)   { ns_dropped_full++; return 0; }
    unsigned h = ns_hash(s, n) & (NAMESET_CAP - 1);
    while (ns_key[h]) {
        if (strlen(ns_key[h]) == n && memcmp(ns_key[h], s, n) == 0) return 0;
        h = (h + 1) & (NAMESET_CAP - 1);
    }
    char *c = malloc(n + 1);
    memcpy(c, s, n); c[n] = 0;
    ns_key[h] = c;
    ns_src[h] = (unsigned char)ns_current_src;
    ns_count++;
    return 1;
}

/* Slot for `name`, or -1. */
static long ns_slot(const char *name, size_t len)
{
    unsigned h = ns_hash(name, len) & (NAMESET_CAP - 1);
    while (ns_key[h]) {
        if (strlen(ns_key[h]) == len && memcmp(ns_key[h], name, len) == 0) return (long)h;
        h = (h + 1) & (NAMESET_CAP - 1);
    }
    return -1;
}

/* Candidate source 1: libpcre2's own binary. PCRE2 stores its verb, assertion
 * and script names as compiled-in strings, so the shared object is a source of
 * candidate names that is genuinely OUTSIDE pcrec. Prefixes and suffixes are
 * added too: `ANYCRLF`, `CRLF` and `LF` are all real PCRE2 option names that
 * appear in the binary only INSIDE `BSR_ANYCRLF`, so a run-only pool would
 * have missed three names it is this check's whole job to notice. */
static int pool_from_library(const char *path, int *runs_out)
{
    FILE *f = fopen(path, "rb");
    if (!f) return 0;
    if (fseek(f, 0, SEEK_END) != 0) { fclose(f); return 0; }
    long sz = ftell(f);
    if (sz <= 0) { fclose(f); return 0; }
    rewind(f);
    unsigned char *buf = malloc((size_t)sz);
    if (!buf) { fclose(f); return 0; }
    size_t got = fread(buf, 1, (size_t)sz, f);
    fclose(f);
    if (got != (size_t)sz) { free(buf); return 0; }

    int runs = 0;
    char cur[128]; size_t cl = 0;
    for (long i = 0; i <= sz; i++) {
        int c = i < sz ? buf[i] : 0;
        int isname = (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') ||
                     (c >= '0' && c <= '9') || c == '_';
        if (isname && cl < sizeof cur) { cur[cl++] = (char)c; continue; }
        if (cl > 0) {
            runs++;
            for (size_t a = 0; a < cl; a++) {
                ns_add(cur + a, cl - a);          /* every suffix  */
                ns_add(cur, a + 1);               /* every prefix  */
            }
            cl = 0;
        }
    }
    free(buf);
    *runs_out = runs;
    return 1;
}

/* Candidate source 2: single-character mutations of every name pcrec claims.
 * This is the direction that catches a MISSPELLING — `ACCPET` for `ACCEPT` —
 * which no pool built from PCRE2's binary would ever contain, and it catches
 * shadowing (a longer row swallowing a shorter one). It seeds from pcrec's
 * table on purpose: a deleted row is still covered, because source 1 supplies
 * the real name independently. */
static const char MUT_ALPHA[] =
    "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_:=) ";

static void pool_from_mutations(void)
{
    ns_current_src = NS_MUT;
    for (int w = 0; w < 2; w++) {
        const VerbTable *t = pcrec_registry_verb_tables(w);
        for (size_t i = 0; i < t->n; i++) {
            const char *nm = t->rows[i].name;
            size_t len = strlen(nm);
            char b[128];
            if (len + 2 >= sizeof b) continue;

            for (size_t p = 0; p < len; p++) {            /* delete one */
                memcpy(b, nm, p); memcpy(b + p, nm + p + 1, len - p - 1);
                ns_add(b, len - 1);
            }
            for (size_t p = 0; p < len; p++)               /* substitute one */
                for (const char *a = MUT_ALPHA; *a; a++) {
                    memcpy(b, nm, len); b[p] = *a; ns_add(b, len);
                }
            for (size_t p = 0; p <= len; p++)              /* insert one */
                for (const char *a = MUT_ALPHA; *a; a++) {
                    memcpy(b, nm, p); b[p] = *a;
                    memcpy(b + p + 1, nm + p, len - p);
                    ns_add(b, len + 1);
                }
            for (size_t p = 0; p < len; p++) {             /* flip one case */
                memcpy(b, nm, len);
                if (b[p] >= 'a' && b[p] <= 'z') b[p] = (char)(b[p] - 32);
                else if (b[p] >= 'A' && b[p] <= 'Z') b[p] = (char)(b[p] + 32);
                ns_add(b, len);
            }
        }
    }
}

/* Candidate source 3: every single byte, so the doorway's first-byte decision
 * (which of PCRE2's two name tables applies) is swept exhaustively rather than
 * sampled. */
static void pool_from_bytes(void)
{
    ns_current_src = NS_BYTE;
    for (int b = 1; b < 256; b++) { char c = (char)b; ns_add(&c, 1); }
}

/* Candidate source 4: LENGTHS, straddling the boundaries libpcre2 actually has.
 * The library pool cannot supply these — nothing inside libpcre2 is a 129-byte
 * run of one letter — so a length rule is invisible to sources 1 and 2 no matter
 * how large the cap is. Both cases, because the two name tables reach the limit
 * separately.
 *
 * NON-IDENTIFIER fillers, at the same 126-130 boundary (K15,
 * docs/dev/known_issues.md). Until this row every over-cap candidate was built
 * from repeated 'A'/'a' — pure identifiers — so the cell "long AND
 * non-identifier" was structurally unreachable: libpcre2's own name scan
 * stops at the first non-alnum/`_` byte, so a non-identifier run only
 * disagrees with pcrec's extent scan (which swallows everything up to `)`
 * `:` `=` EOF) once the run is ALSO long enough to cross the 128-byte cap.
 * Three filler bytes: space (the K15 repro byte), `*` (a byte that is
 * itself construct-shaped), and 0x80 (a high byte, so the boundary is
 * checked outside the printable range too). */
static const char NS_FILL[] = {' ', '*', (char)0x80};

static void pool_from_lengths(void)
{
    static const int LENS[] = {1, 2, 3, 30, 31, 32, 63, 64, 65,
                               126, 127, 128, 129, 130, 200, 256};
    static const int NI_LENS[] = {126, 127, 128, 129, 130};
    char buf[300];
    ns_current_src = NS_BYTE;
    for (size_t i = 0; i < sizeof LENS / sizeof LENS[0]; i++) {
        int n = LENS[i];
        memset(buf, 'A', (size_t)n); ns_add(buf, (size_t)n);
        memset(buf, 'a', (size_t)n); ns_add(buf, (size_t)n);
    }
    for (size_t i = 0; i < sizeof NI_LENS / sizeof NI_LENS[0]; i++) {
        int n = NI_LENS[i];
        for (size_t f = 0; f < sizeof NS_FILL / sizeof NS_FILL[0]; f++) {
            memset(buf, NS_FILL[f], (size_t)n); ns_add(buf, (size_t)n);
        }
    }
}

/* The forms each candidate is written in. Two positions, because a
 * start-of-pattern option is only valid at the start and nothing in the repo
 * tested that before.
 *
 * THE PRECONDITION EVERY FORM HERE OBEYS, and it is not a detail (R8/C2):
 * **the `(*` doorway must be the pattern's ONLY error.** pcrec reports the
 * LEFTMOST construct it cannot handle and stops; libpcre2 compiles what it can
 * and reports whatever it reaches. On a pattern with two problems the two are
 * answering different questions, and comparing their messages measures the
 * ordering, not the doorway.
 *
 * A critic generated exactly those patterns and found 111 "mismatches":
 * `(*FAIL)*` is PCRE2 error 109 (the verb is real, the quantifier is not
 * allowed on it) while pcrec says "requires module 'verbs'" about the verb it
 * met first; `(*UTF)a(*UTF)` is PCRE2 error 160 for the SECOND option while
 * pcrec answers about the first. Neither is a verb-doorway defect, and the
 * proof that it is not is that the same shape exists at every other doorway and
 * always has: `\d{3,1}` is PCRE2 error 104 "numbers out of order" and pcrec
 * says "\d requires module 'classes'". Nobody has ever called that a bug.
 *
 * So the forms stay single-error, and the reason is written down rather than
 * left to be rediscovered as a finding a third time. If you add a form, check
 * it cannot introduce a second error — `(*%s)b` is safe because a literal is
 * not an error; `(*%s)*` is not.
 *
 * ONE THING THAT MEASUREMENT LEFT BEHIND, worth having when SR-6 arrives:
 * PCRE2's quantifiability split across the verb surface is exactly
 * `(*ACCEPT)` plus the whole lower table (which are group constructs, hence
 * quantifiable) against everything else. `(*ACCEPT)*` compiles and `(*FAIL)*`
 * does not. Module 'verbs' has to reproduce that; nothing in this repo measures
 * it, because pcrec has no verb to quantify yet. */
static const char *FORMS[] = {
    "(*%s)", "(*%s:x)", "(*%s:)", "(*%s=1)", "(*%s=x)", "(*%s",
    "a(*%s)", "a(*%s:x)", "a(*%s=1)", "(*%s:x", "(*%s)b",
    /* The two straddling libpcre2's `=digits` MAGNITUDE boundary. Without them
     * the `=` axis is only ever one digit wide, and reverting pcrec's magnitude
     * rule produced ZERO failures here — the fix was in place and nothing
     * generated a probe that could see it. A fix whose guard does not fire is
     * an unguarded fix. */
    "(*%s=4294967289)", "(*%s=4294967290)",
};

static void check_verb_names(void)
{
    size_t nforms = sizeof FORMS / sizeof FORMS[0];
    unsigned long probes = 0, mismatches = 0;
    unsigned long buckets[7] = {0};   /* accept, 160, 195, 166, 109, defer, 148 */
    unsigned long k15_cells = 0, u15b_cells = 0;
    int reported = 0;

    for (unsigned h = 0; h < NAMESET_CAP; h++) {
        if (!ns_key[h]) continue;
        const char *nm = ns_key[h];
        for (size_t fi = 0; fi < nforms; fi++) {
            char pat[256], pmsg[256], cmsg[256];
            snprintf(pat, sizeof pat, FORMS[fi], nm);

            const char *want;
            int rc  = pcre2_try(pat, strlen(pat), pmsg, sizeof pmsg);
            int obl = required_answer(rc, &want);
            probes++;
            switch (rc) {
            case 0:   buckets[0]++; break;
            case 160: buckets[1]++; break;
            case 195: buckets[2]++; break;
            case 166: buckets[3]++; break;
            case 109: buckets[4]++; break;
            case 148: buckets[6]++; break;   /* an identity, not the default bucket */
            default:  buckets[5]++; other_code_seen(rc); break;
            }

            cmsg[0] = 0;
            if (pcrec_try(pat, cmsg, sizeof cmsg) == 0) {
                /* pcrec compiled a verb construct. It has no verb module, so
                 * this can only mean the doorway was never reached. */
                mismatches++;
                if (reported++ < 20)
                    bad("verb differential: pcrec COMPILED '%s'; libpcre2 says "
                        "%d (%s), so pcrec owed %s", pat, rc, pmsg, want);
                continue;
            }
            if (k15_excluded(nm, rc, cmsg)) {
                k15_cells++;
                continue;
            }
            if (u15b_excluded(rc, cmsg)) {
                u15b_cells++;
                continue;
            }
            int nev = obl != OBL_EXACT && verb_probe_is_never(pat);
            if (nev)
                want = "a refusal stating the construct is outside pcrec's scope (ROADMAP_NEVER, K14)";
            if (obl == OBL_EXACT ? strcmp(cmsg, want) != 0
                                 : (nev ? !is_scope_refusal(cmsg) : !names_a_module(cmsg))) {
                mismatches++;
                if (reported++ < 20)
                    bad("verb differential: '%s'\n"
                        "        libpcre2: %d (%s)\n"
                        "        pcrec owed: %s\n"
                        "        pcrec said: \"%s\"", pat, rc, pmsg, want, cmsg);
            }
        }
    }

    /* The exclusion above must actually FIRE, or it is a dead branch that
     * reads as coverage (this file's own recurring lesson — see the PC-3
     * README's "a conformance test that cannot fail is worse than none").
     * If this ever goes to zero because the hostile-alphabet pool
     * regressed, or because SR-6's real verb handler changed the extent
     * scan and closed K15 outright, that is news: either fix the pool or
     * delete k15_excluded() and update docs/dev/known_issues.md K15 in the
     * same commit. */
    if (k15_cells == 0)
        bad("the K15 exclusion never fired (0 cells) — either the "
            "hostile-alphabet pool in pool_from_lengths regressed, or K15's "
            "divergence has closed. Investigate before trusting this run; a "
            "silent zero here is exactly the sweep-narrows-to-nothing "
            "failure this file warns about elsewhere.");
    else
        ok("K15 exclusion: fired on the over-cap non-identifier cell "
           "and nowhere else (see docs/dev/known_issues.md K15)");
    printf("  K15 cells excluded (over-cap non-identifier verb names, "
           "category divergence ruled acceptable): %lu\n", k15_cells);

    /* U15b's own liveness, in BOTH directions — the same "a control sharing
     * a source with the thing it controls" lesson K15's comment states,
     * applied to a control that is also VERSION-gated. On 10.47+ it must
     * fire (the divergence is real and reproducible on this box; a silent
     * zero means the pool or the mutation alphabet moved and stopped
     * generating the shape, not that the divergence closed) — and on 10.46
     * it must NOT fire, because on the reference these same candidates are
     * supposed to already agree via the ordinary OBL_EXACT path, and a
     * cell reaching this exclusion there would mean the reference itself
     * regressed onto 10.48's answer. */
    if (g_lib_major == 10 && g_lib_minor >= 47) {
        if (u15b_cells == 0)
            bad("the U15b exclusion never fired on libpcre2 %d.%d (0 cells) "
                "— either the mutation pool stopped generating alpha-"
                "assertion near-misses, or the drift has closed. Investigate "
                "before trusting this run (docs/dev/upstream_issues.md U15b).",
                g_lib_major, g_lib_minor);
        else
            ok("U15b exclusion: fired on truncated alpha-assertion "
               "near-misses and nowhere else (docs/dev/upstream_issues.md U15b)");
    } else if (u15b_cells != 0) {
        bad("the U15b exclusion fired %lu time(s) on libpcre2 %d.%d, which "
            "this project treats as the 10.46 REFERENCE — U15b is scoped to "
            "10.47+ only; either the reference regressed onto 10.48's answer "
            "(real news) or this pin needs widening (docs/dev/upstream_issues.md "
            "U15b, docs/dev/decisions.md D98)", u15b_cells, g_lib_major, g_lib_minor);
    } else {
        ok("U15b exclusion: correctly inert on the 10.46 reference "
           "(docs/dev/upstream_issues.md U15b)");
    }
    printf("  U15b cells excluded (truncated alpha-assertion near-misses, "
           "10.46->10.48 category divergence): %lu\n", u15b_cells);

    printf("  verb names probed: %u candidates x %zu forms = %lu probes\n",
           ns_count, nforms, probes);
    printf("  candidates dropped: %u over the 256-byte cap, %u for a full set\n",
           ns_dropped_long, ns_dropped_full);
    if (ns_dropped_full)
        bad("the candidate set filled up (%u dropped): the sweep silently "
            "narrowed. Raise NAMESET_CAP.", ns_dropped_full);
    printf("  libpcre2 verdicts: %lu compile, %lu err160, %lu err195, %lu err166, "
           "%lu err109, %lu err148, %lu other(recognised)\n",
           buckets[0], buckets[1], buckets[2], buckets[3], buckets[4],
           buckets[6], buckets[5]);
    if (buckets[6] == 0)
        bad("no candidate was longer than PCRE2's 128-byte name limit — the "
            "length boundary that pool_from_lengths exists to reach is unswept");
    print_other_codes();
    if (reported > 20)
        printf("  (only the first 20 of %lu mismatches were printed)\n", mismatches);

    if (mismatches == 0)
        ok("verb differential: pcrec matched libpcre2 on every generated name");

    /* A differential that found no disagreement proves nothing unless it was
     * LIVE. These four assert that the pool actually reached each interesting
     * verdict; a pool that had silently collapsed to nothing would pass the
     * comparison above and fail here. */
    if (buckets[0] == 0) bad("verb differential is not live: no candidate COMPILED");
    else ok("verb differential liveness: some candidate compiled");
    if (buckets[1] == 0) bad("verb differential is not live: no candidate hit error 160");
    else ok("verb differential liveness: some candidate was an unknown upper-table name");
    if (buckets[2] == 0) bad("verb differential is not live: no candidate hit error 195");
    else ok("verb differential liveness: some candidate was an unknown lower-table name");
    if (buckets[5] == 0) bad("verb differential is not live: no candidate was "
                             "recognised-but-refused (see the per-code breakdown above)");
    else ok("verb differential liveness: some candidate was recognised and refused");

    /* PROVENANCE, and this is the assertion that keeps the differential
     * external (R8/C1-F4). Every name pcrec claims must be reached by the pool,
     * and reached BY THE LIBRARY — not by a mutation of pcrec's own table,
     * which would make the check circular exactly where it claims not to be.
     *
     * The earlier version asked only "was it reached". A critic then made
     * pool_from_library() succeed and yield nothing: 84% of the probes still
     * ran (from mutations), all four liveness checks passed, this check passed,
     * and deleting the real `(*SKIP)` row became completely invisible. Asking
     * WHERE the name came from is what turns that into a failure. */
    unsigned n_lib = 0, n_mut = 0, n_byte = 0;
    for (unsigned h = 0; h < NAMESET_CAP; h++)
        if (ns_key[h]) {
            if      (ns_src[h] == NS_LIB)  n_lib++;
            else if (ns_src[h] == NS_MUT)  n_mut++;
            else                           n_byte++;
        }
    printf("  candidates by source: %u from libpcre2's binary, %u from mutations "
           "of pcrec's table, %u generated\n", n_lib, n_mut, n_byte);

    int unreached = 0, not_external = 0;
    for (int w = 0; w < 2; w++) {
        const VerbTable *t = pcrec_registry_verb_tables(w);
        for (size_t i = 0; i < t->n; i++) {
            const char *nm = t->rows[i].name;
            long slot = ns_slot(nm, strlen(nm));
            if (slot < 0) {
                bad("verb name '%s' is in pcrec's table but the generated pool "
                    "never produced it — it is unswept", nm);
                unreached++;
            } else if (ns_src[slot] != NS_LIB) {
                bad("verb name '%s' was reached only by mutating pcrec's OWN table, "
                    "not by libpcre2's binary. Deleting this row would be invisible: "
                    "the candidate would vanish with it.", nm);
                not_external++;
            }
        }
    }
    if (!unreached && !not_external)
        ok("every verb name pcrec claims was produced INDEPENDENTLY by libpcre2's "
           "own binary");

    /* And the source itself has to be carrying weight. A floor, not an exact
     * count: the pool's size depends on the installed libpcre2 build. */
    if (n_lib < 1000)
        bad("only %u candidate names came from libpcre2's binary (floor 1000). "
            "The external source has stopped contributing and the differential is "
            "degrading to pcrec-checks-pcrec.", n_lib);
    else
        ok("libpcre2's binary supplied the bulk of the candidate pool");
}

/* ---- part 4: the CLASS-BRACKET doorway, generated ---------------------- *
 *
 * PC-3's own spec text said it would be "the natural home for the finding that
 * pcrec accepts `[:alpha:]` (K3) — found by hand, and findable mechanically".
 * It was not built at PC-3, because it went red on a pinned deferred bug; it
 * lands with FIX-2, which is the change that makes it green (R8/C4-9).
 *
 * The same shape as the verb differential and for the same reason: GENERATE the
 * space, do not list it. A hand-written list is what the project had — five
 * pinned known-wrong lines — and the generator found 126 divergences across 555
 * patterns on its first run, including two families nobody had written down
 * (`[::]` over-accepted, and the whole `[[.a\]b]x.]` escape family
 * over-rejected).
 *
 * THE OBLIGATION IS A VERDICT, NOT A MESSAGE. Under D26 this is tier 2: pcrec
 * must not COMPILE what PCRE2 refuses (a silent wrong matcher, the one class
 * the charter forbids) and must not REFUSE what PCRE2 compiles. Naming a module
 * for something PCRE2 accepts is neither — it is the honest "not implemented
 * yet", and `[[:alpha:]]` is exactly that until module `classes` lands. */
static const char *CLS_DELIMS  = ":.=";
/* Bodies are expanded through `cls_expand` too, so a `%c` here is the delimiter
 * under test. Before R9/C2-6 the only body containing a delimiter was the
 * literal `x[:y` — colon-hardcoded — so no generated pattern ever placed a
 * LOOSE delimiter inside a class for `.` or `=`. Dropping the `]` from the
 * close check (making a bare delimiter close the pair) then produced 19,964
 * over-rejections against libpcre2, minimal cases `[::a]` and `[.a.b]`, while
 * this differential printed its unchanged totals and its per-delimiter
 * nested-opener floor passed. One hand-written `accept '[.a.b]'` row in
 * tests/reject/ was the entire defence. */
static const char *CLS_BODIES[] = {
    "a", "", "alpha", "a\\]b", "a\\\\", "^a", "b]c",
    "x[%cy",      /* a nested opener, at every delimiter rather than only `:` */
    "a%cb",       /* a LOOSE delimiter mid-body */
    "%c",         /* ...and alone */
    "%c%c"        /* ...and doubled, so `::` and `..` are generated */
};
static const char *CLS_SHAPES[] = {
    "[%c%s%c]",        /* the class's own bracket is the opener (doorway 4a) */
    "[[%c%s%c]]",      /* an inner bracket (4b) */
    "[x[%c%s%c]]",
    "[[%c%s]",         /* nothing closes the pair */
    "[a[%c%s]",
    "[^%c%s%c]",       /* negated: `^` sits between the bracket and the delimiter */
    "[[%c]",
    "[%c]",
    "[[%c%s%c]",
    "[[%ca[%cb%c]%c]]", /* a NESTED opener, which wins */
    /* And the same at the class's OWN bracket. R9/C2-3 turned rule 2 off for
     * doorway 4a at the `.` and `=` delimiters only and the ENTIRE repository
     * stayed green — including the nested-opener floor added hours earlier,
     * because every nested opener the sweep generated was a 4b one. The
     * five-byte reduction is `[.[.]`, which libpcre2 compiles as a class of `.`
     * and `[`. Two shapes for one rule because the rule has two positions. */
    "[%c[%c%s]",
    "[%c[%c]"
};
static const char *CLS_TRAILERS[] = {"", "x", "x%c]", "y]", "$", "]", "\\\\"};

/* Expand a shape template: `%c` becomes the delimiter and `%s` the body,
 * WHEREVER each appears and in whatever order.
 *
 * This used to be `snprintf(body, sizeof body, CLS_SHAPES[si], *d,
 * CLS_BODIES[bi], *d, *d, *d)` with a comment claiming "every shape takes at
 * most four %c and one %s; snprintf ignores the extras it is not given, so pass
 * generously". That is only true when the specifiers appear in the ARGUMENT
 * LIST'S ORDER, and exactly one shape broke it: `[[%ca[%cb%c]%c]]` takes four
 * %c and no %s, so its second %c consumed `CLS_BODIES[bi]`, a `const char *`,
 * as an `int`. Undefined behaviour, and in practice it emitted the low byte of
 * a string-literal address — so the ONE shape written to exercise K4's
 * nested-opener rule generated no nested opener at all, at any delimiter, and
 * at -O0 it truncated 21 of its probes to the five-character stub `[[=a[`.
 * Which patterns the sweep probed depended on `.rodata` layout while the header
 * kept printing the full count (R9/C1-F1).
 *
 * A positional expander cannot have that bug: there is no argument list to fall
 * out of step with, and no non-literal format string for `-Wformat-nonliteral`
 * to be unable to see through. */
static void cls_expand(char *out, size_t cap, const char *shape,
                       char delim, const char *body)
{
    size_t o = 0;
    for (const char *p = shape; *p && o + 1 < cap; p++) {
        if (p[0] == '%' && p[1] == 'c') {
            out[o++] = delim; p++;
        } else if (p[0] == '%' && p[1] == 's') {
            for (const char *b = body; *b && o + 1 < cap; b++) out[o++] = *b;
            p++;
        } else {
            out[o++] = *p;
        }
    }
    out[o] = 0;
}

/* Does `pat` contain a nested opener — a SECOND `[` + delimiter, met while the
 * scan is already inside the first one? That is the construct K4's scan rule 2
 * exists for, and TWO occurrences is the whole definition: the first `[%c` is
 * the pair the scan is looking to close, the second is the one that wins.
 *
 * The count, not merely the presence, is the point. The first version of this
 * function returned true on ONE occurrence, which made `[x[=a=]]` — an ordinary
 * inner bracket, doorway 4b — look like a nested opener, so the floor read
 * 511/504/504 and stayed green when the nested shape was sabotaged away. It was
 * a control that measured something adjacent to what it named. Caught by
 * running the positive control before believing the green (R9). */
static int has_nested_opener(const char *pat, char delim)
{
    int seen = 0;
    for (const char *p = pat; p[0] && p[1]; p++)
        if (p[0] == '[' && p[1] == delim && ++seen == 2) return 1;
    return 0;
}

/* ...and WHERE the outer one sits, because rule 2 has two positions and the
 * floor below must require both. 1 = the class's own bracket (doorway 4a, the
 * `[.[.]` corner), 0 = an inner bracket (4b), -1 = no nested opener.
 *
 * This split exists because the per-delimiter floor DEGRADED the moment the 4a
 * shapes were added for C2-F3: with them present, deleting the 4b nested-opener
 * shape left the counts at 154/112/112 and the floor green, so the guard that
 * caught R9/C1-1 stopped being able to catch it. A check that silently narrows
 * when you extend it is this project's own warning, arrived at by extending the
 * check. Six counters, not three. */
static int nested_opener_pos(const char *pat, char delim)
{
    if (!has_nested_opener(pat, delim)) return -1;
    return (pat[0] == '[' && pat[1] == delim) ? 1 : 0;
}

/* PROBE-COUNT FLOORS (R9/C1F-4). Every liveness assertion in this file is
 * two-dimensional in what it PROBES (axis x shapes) and one-dimensional in what
 * it ASSERTS — the shape axis has no floor, and the shape axis is exactly what a
 * later refactor trims. A critic shrank `CLS_TRAILERS` 7->1, `CLS_BODIES` 8->2,
 * `DELIM_SHAPES` 5->1 and `POS_SHAPES` 5->2, deleting **89% of all probes at
 * this doorway** — 3371 down to 359 — with every PASS line intact, the PC-3
 * count guard satisfied at its exact number, and all nine manifest needles
 * still matching. The count guard protects a check's EXISTENCE; nothing
 * protected its SIZE.
 *
 * So each sweep hard-checks its own probe total, which is the mechanism
 * tests/reject/ has used since R7 for `nrej`/`naccept`. Same caveat as there,
 * and it is why these sit BESIDE the manifest rather than replacing it: an
 * exact count tells you a number moved, never whether the change was right.
 * Update deliberately, in the same commit as the table you widened. */
/* A COUNT CANNOT SEE A SWAP. The probe-count floors above close every DELETION,
 * and a critic then showed what they cannot close: blanking a shape to `""`, or
 * replacing one shape with a duplicate of another, leaves the probe total
 * unchanged at 2772 and loses the same coverage with no signal (R9/C1-final2).
 *
 * So each sweep also checksums the PATTERN SET it actually generated. Same
 * discipline as the counts — a deliberate widening updates the constant in the
 * same commit — but it sees any change to WHICH patterns are probed, not merely
 * how many. FNV-1a, with a separator so that concatenation cannot alias. */
static unsigned long long set_hash(unsigned long long h, const char *s)
{
    for (const unsigned char *p = (const unsigned char *)s; *p; p++) {
        h ^= *p; h *= 1099511628211ULL;
    }
    h ^= (unsigned char)'\n'; h *= 1099511628211ULL;
    return h;
}
#define SET_HASH_INIT 14695981039346656037ULL

static void expect_set(const char *what, unsigned long long got, unsigned long long want)
{
    if (got != want)
        bad("%s: pattern-set checksum %#llx, expected %#llx. The number of probes may "
            "be unchanged — a shape that was blanked or replaced by a duplicate of "
            "another loses coverage without moving any count. Update this in the same "
            "commit if you changed the tables on purpose",
            what, got, want);
    else {
        char line[160];
        snprintf(line, sizeof line, "%s: pattern set unchanged (%#llx)", what, got);
        ok(line);
    }
}

static void expect_probes(const char *what, unsigned long got, unsigned long want)
{
    if (got != want)
        bad("%s: %lu probes, expected %lu. If you widened or trimmed a table on "
            "purpose, update this number in the same commit — if not, coverage "
            "was removed and every liveness assertion here would still pass",
            what, got, want);
    else {
        char line[160];
        snprintf(line, sizeof line, "%s: probe count intact (%lu)", what, got);
        ok(line);
    }
}

/* [pc3floor] THE PROBE-COUNT FLOOR, for the one count in this file that is
 * NOT a property of pcrec's own generator (`expect_probes`'s exact-match
 * pins above and below all iterate pcrec-owned tables/loops, so the same
 * source produces the same count on every box; this one instead reads
 * `pool_from_library()`, i.e. the RESOLVED LIBRARY BINARY's own ASCII
 * strings — a property of the (version, toolchain, build) triple, not of
 * the version alone). CI run 35681785230 measured this the hard way:
 * three DIFFERENT, individually legitimate probe counts for the same
 * libpcre2 10.46 — 149804 (ubuntubudu's gcc build), 154210 (the GitHub
 * Actions runner's own gcc build), 155742 (darwin's Apple-clang/Mach-O
 * build) — because a richer or leaner string table in the linked object
 * changes how many real names `pool_from_library()` recovers, which
 * mechanically changes every probe count downstream of it. An exact pin
 * cannot hold across that; it would have to be re-measured and re-pinned
 * every time a stranger's `make test` resolves a different build of the
 * SAME version, which is exactly the "someone made an innocuous change and
 * now has to guess a magic number" failure `expect_probes` exists to avoid
 * for everything else. A FLOOR still catches what this check is FOR
 * (coverage removed — a trimmed table, a probe source that stopped
 * reaching the binary): asserting `>= smallest known-good measurement`
 * fails loudly on a real drop and passes on ordinary build-to-build noise.
 * The exact recorded values stay live in the RECORD line (never folded
 * into the floor itself) so a future reader sees the spread across boxes
 * without re-deriving it, and a genuine regression on a box that has
 * always read high still shows as a floor-breach, not silently absorbed
 * into "well, it varies". */
static void expect_probes_floor(const char *what, unsigned long got,
                                 unsigned long floor, const char *recorded)
{
    printf("  RECORD: %s: %lu probes (floor %lu; recorded %s)\n",
           what, got, floor, recorded);
    if (got < floor)
        bad("%s: %lu probes, expected at least %lu (floor). If you widened or "
            "trimmed a table on purpose and this is a genuine increase, update "
            "the floor AND the RECORD list in the same commit — if not, "
            "coverage was removed", what, got, floor);
    else {
        char line[160];
        snprintf(line, sizeof line, "%s: probe count at or above floor (%lu >= %lu)",
                 what, got, floor);
        ok(line);
    }
}

static void check_class_brackets(void)
{
    unsigned long probed = 0, agree = 0, deferred = 0;
    unsigned long over_accept = 0, over_reject = 0;
    int reported = 0;
    unsigned long nested[3][2] = {{0,0},{0,0},{0,0}};  /* [delimiter][4b=0, 4a=1] */
    unsigned long pc2_refused = 0;         /* the bucket the comment claimed */
    unsigned long long seth = SET_HASH_INIT;
    unsigned long promised = 0;            /* module named for what PCRE2 refuses */
    unsigned long unterminated = 0;        /* ...but only because the class never closed */

    for (const char *d = CLS_DELIMS; *d; d++)
        for (size_t bi = 0; bi < sizeof CLS_BODIES / sizeof CLS_BODIES[0]; bi++)
            for (size_t si = 0; si < sizeof CLS_SHAPES / sizeof CLS_SHAPES[0]; si++)
                for (size_t ti = 0; ti < sizeof CLS_TRAILERS / sizeof CLS_TRAILERS[0]; ti++) {
                    char body[128], tail[32], pat[256], cmsg[256];
                    char bodytxt[64];
                    cls_expand(bodytxt, sizeof bodytxt, CLS_BODIES[bi], *d, "");
                    cls_expand(body, sizeof body, CLS_SHAPES[si], *d, bodytxt);
                    cls_expand(tail, sizeof tail, CLS_TRAILERS[ti], *d, "");
                    snprintf(pat, sizeof pat, "%s%s", body, tail);
                    {   int np = nested_opener_pos(pat, *d);
                        if (np >= 0) nested[d - CLS_DELIMS][np]++; }
                    seth = set_hash(seth, pat);

                    int pc2 = pcre2_try(pat, strlen(pat), NULL, 0);
                    cmsg[0] = 0;
                    int rejected = pcrec_try(pat, cmsg, sizeof cmsg) != 0;
                    probed++;
                    if (pc2 != 0) pc2_refused++;

                    if (pc2 == 0 && !rejected)      { agree++; continue; }
                    if (pc2 != 0 && rejected) {
                        /* BOTH REFUSE — and this branch used to stop here,
                         * counting agreement without ever reading pcrec's
                         * message (R9/C1-8). That is 746 of the 1680 patterns,
                         * and it is exactly where the property FIX-2 exists to
                         * establish lives: promising module 'classes' for
                         * `[:alpha:]` is wrong BECAUSE libpcre2 rejects it.
                         * `check_posix_names` tests this for the 4b form only,
                         * so the class's own bracket had no external check of
                         * its own over-promise at all. */
                        if (strstr(cmsg, "requires module")) {
                            /* Naming a module for something libpcre2 refuses is
                             * the over-promise — UNLESS libpcre2's complaint is
                             * about something pcrec never reached. pcrec reports
                             * the LEFTMOST construct it cannot handle and stops,
                             * so `[[:alpha:]` is an honest "module needed" whose
                             * pattern also happens to lack its closing `]`.
                             *
                             * Separating the two mechanically rather than by a
                             * hand-listed exemption: append the `]` and ask
                             * libpcre2 again. If it compiles then, its objection
                             * was the termination and the construct pcrec named
                             * is real. `[:alpha:]]` does NOT compile, so the 4a
                             * over-promise is still caught. */
                            char closed[300];
                            snprintf(closed, sizeof closed, "%s]", pat);
                            if (pcre2_try(closed, strlen(closed), NULL, 0) != 0) {
                                promised++;
                                if (reported++ < 12)
                                    bad("class doorway: libpcre2 REJECTS '%s' and pcrec "
                                        "answered \"%s\" — a module promised for a pattern "
                                        "no module can make legal. This is the doorway's own "
                                        "over-promise (R8/C4-7) at the position where nothing "
                                        "external checked it (R9/C1-8)", pat, cmsg);
                            } else unterminated++;
                        }
                        agree++; continue;
                    }
                    if (pc2 == 0 && rejected) {
                        if (strstr(cmsg, "requires module")) { deferred++; continue; }
                        over_reject++;
                        if (reported++ < 12)
                            bad("class doorway: libpcre2 COMPILES '%s'; pcrec refused "
                                "with \"%s\", which names no module — an over-rejection",
                                pat, cmsg);
                        continue;
                    }
                    over_accept++;
                    if (reported++ < 12)
                        bad("class doorway: libpcre2 REJECTS '%s' and pcrec COMPILED it. "
                            "That is a matcher emitted for a pattern PCRE2 refuses — the "
                            "one class the charter forbids", pat);
                }

    printf("  class-bracket doorway: %lu generated patterns — %lu agree, "
           "%lu deferred to a module\n", probed, agree, deferred);
    expect_probes("class-bracket doorway", probed, 2772);
    expect_set("class-bracket doorway", seth, 0x69e3ddacf18fce3fULL);
    printf("  of the %lu both-refuse cases, %lu name a module wrongly, %lu name one "
           "for a construct PCRE2 has in a pattern that merely never closed\n",
           pc2_refused, promised, unterminated);
    if (promised == 0)
        ok("class-bracket doorway: no module promised for a pattern PCRE2 will never accept");
    if (over_accept == 0 && over_reject == 0)
        ok("class-bracket doorway: no over-acceptance and no over-rejection");
    else
        printf("  (%lu over-accept, %lu over-reject; first %d shown)\n",
               over_accept, over_reject, reported < 12 ? reported : 12);

    /* Liveness. A generator that produced only agreeing patterns would pass the
     * comparison above while testing nothing interesting. Both buckets must be
     * non-empty: some pattern PCRE2 refuses, and some it accepts and pcrec
     * defers. */
    if (deferred == 0)
        bad("class doorway: no generated pattern reached a module — the sweep is "
            "not exercising `[[:alpha:]]`-shaped constructs at all");
    else
        ok("class-bracket sweep is live: it reaches the POSIX-class deferral");

    /* THE OTHER BUCKET THE COMMENT ABOVE NAMED. It said "both buckets must be
     * non-empty: some pattern PCRE2 refuses, and some it accepts and pcrec
     * defers", and only the second was ever evaluated — `agree` merges both
     * directions, so the first half was an assertion that existed in prose only
     * (R9/C1-6). Healthy today at 746 of 1680; if a `pcre2_try` regression made
     * libpcre2 accept everything, the sweep would keep printing its totals and
     * its stated liveness proof would still pass. */
    if (pc2_refused == 0)
        bad("class doorway: libpcre2 refused NONE of %lu generated patterns. The "
            "over-acceptance half of this differential is comparing against nothing",
            probed);
    else
        ok("class-bracket sweep is live in both directions: libpcre2 refuses some too");

    /* PER-CONSTRUCT liveness, not just per-bucket. The two assertions above were
     * both green while the nested-opener shape generated nothing, because they
     * ask "did the sweep reach A module" and "did both verdict buckets fill" —
     * questions a sweep missing one whole construct still answers yes to.
     *
     * K4's scan rule 2 (a `[` followed by the same delimiter is a nested opener
     * and WINS) is the branch this floor guards, and it is the one that changes
     * only the error OFFSET, so a verdict differential cannot see it even when
     * the patterns ARE generated. Requiring the construct to appear FOR EVERY
     * DELIMITER is what makes the shape's absence visible: before R9/C1-F1 the
     * count was 42 for `:` and ZERO for `.` and `=`, so `[.` and `[=` — the two
     * collating rows — had rule 2 entirely unswept while the header printed the
     * full pattern total. */
    printf("  nested openers generated (4b/4a):");
    for (const char *d = CLS_DELIMS; *d; d++)
        printf(" '%c'=%lu/%lu", *d, nested[d - CLS_DELIMS][0], nested[d - CLS_DELIMS][1]);
    printf("\n");
    int all_live = 1;
    for (const char *d = CLS_DELIMS; *d; d++)
        for (int pos = 0; pos < 2; pos++)
            if (nested[d - CLS_DELIMS][pos] == 0) {
                all_live = 0;
                bad("class doorway: the sweep generated NO `[%c` nested opener at %s, so "
                    "K4's scan rule 2 is unexercised for delimiter '%c' in that position. "
                    "A shape that names the construct is not the same as a pattern that "
                    "contains it, and the two positions are two different shapes",
                    *d, pos ? "a class's OWN bracket (4a)" : "an inner bracket (4b)", *d);
            }
    if (all_live)
        ok("class-bracket sweep generates a nested opener for every delimiter, in BOTH positions");
}

/* ---- the DELIMITER byte sweep, against libpcre2 (R9/C1-F3) --------------
 *
 * `CLS_DELIMS` is `":.="`, hand-listed from pcrec's own three rows — so the
 * only instrument at this doorway with an EXTERNAL oracle never left the three
 * bytes pcrec already knows about. The sweep in registry_check.c does generate
 * bytes 1..255, but it compares the parser against pcrec's registry, which is a
 * control sharing a source with what it controls; every byte without a
 * `RD_FIXED` row falls through both `if` chains with no assertion evaluated
 * while the line still prints "all 255 bytes agree".
 *
 * A critic added `if (c2 == '!') pcrec_ctx_fail(...)` to the doorway — a construct
 * with no registry row, and a genuine tier-2 over-rejection, since libpcre2
 * compiles both `[!alpha!]` and `[[!alpha!]]` — and every suite in the
 * repository stayed green.
 *
 * So: every byte in the delimiter slot, against libpcre2, in four shapes. Byte
 * 0 is absent because these patterns are built as C strings; the verb doorway's
 * `check_embedded_nul` is the only NUL probe in this file and doorway 4 has
 * none, which is recorded rather than fixed here. */
static const char *DELIM_SHAPES[] = {
    "[[%ca%c]]",       /* 4b, the inner bracket */
    "[%ca%c]",         /* 4a, the class's own bracket */
    "[[%c]]",
    "[a[%cb%c]c]",
    "[[%calpha%c]]"    /* a REAL POSIX name, so the module path is reachable */
};

static void check_class_delim_bytes(void)
{
    unsigned long probed = 0, agree = 0, deferred = 0;
    unsigned long over_accept = 0, over_reject = 0;
    int reported = 0;
    unsigned sig[256];                   /* pcrec's verdict vector per byte */
    unsigned long long seth = SET_HASH_INIT;

    for (int c = 1; c < 256; c++) {
        sig[c] = 0;
        for (size_t si = 0; si < sizeof DELIM_SHAPES / sizeof DELIM_SHAPES[0]; si++) {
            char pat[128], cmsg[256];
            cls_expand(pat, sizeof pat, DELIM_SHAPES[si], (char)c, "");

            int pc2 = pcre2_try(pat, strlen(pat), NULL, 0);
            cmsg[0] = 0;
            int rejected = pcrec_try(pat, cmsg, sizeof cmsg) != 0;
            probed++;
            sig[c] = (sig[c] << 1) | (unsigned)rejected;
            seth = set_hash(seth, pat);

            if ((pc2 == 0) == (!rejected)) { agree++; continue; }
            if (pc2 == 0 && rejected) {
                /* libpcre2 compiles it. "requires module" is the honest
                 * not-implemented-yet; anything else is an over-rejection, and
                 * that is the shape a construct with no registry row takes. */
                if (strstr(cmsg, "requires module")) { deferred++; continue; }
                over_reject++;
                if (reported++ < 12)
                    bad("class delimiter byte %d (0x%02x): libpcre2 COMPILES '%s'; pcrec "
                        "refused with \"%s\", which names no module. A construct recognised "
                        "at this doorway with no registry row looks exactly like this",
                        c, c, pat, cmsg);
                continue;
            }
            over_accept++;
            if (reported++ < 12)
                bad("class delimiter byte %d (0x%02x): libpcre2 REJECTS '%s' and pcrec "
                    "COMPILED it — a matcher emitted for a pattern PCRE2 refuses",
                    c, c, pat);
        }
    }

    printf("  class delimiter bytes: %lu probes over 255 bytes x %zu shapes — "
           "%lu agree, %lu deferred\n", probed,
           sizeof DELIM_SHAPES / sizeof DELIM_SHAPES[0], agree, deferred);
    expect_probes("class delimiter byte sweep", probed, 1275);
    expect_set("class delimiter byte sweep", seth, 0x0538673c9e76127fULL);
    if (over_accept == 0 && over_reject == 0)
        ok("class delimiter byte sweep: no over-acceptance and no over-rejection");

    /* LIVENESS WITHOUT READING THE TABLE. The obvious floor — "exactly three
     * bytes route to a module" — is both wrong (`[[.a.]]` is a fixed-text
     * rejection, not a module) and circular. This asks a question only the
     * PARSER can answer: how many bytes behave DIFFERENTLY from the ordinary
     * byte in the delimiter slot?
     *
     * Every byte gets a verdict vector across the shapes. Bytes with no
     * construct behind them share one vector — they are ordinary class members.
     * A byte the doorway recognises cannot share it. So the count of bytes
     * departing from the most common vector IS the number of live delimiters,
     * derived from behaviour rather than from `registry.c`, which is the whole
     * point of this file. Expect exactly three: `:`, `.`, `=`. */
    unsigned best = 0; int bestn = 0;
    for (int c = 1; c < 256; c++) {
        int n = 0;
        for (int d = 1; d < 256; d++) if (sig[d] == sig[c]) n++;
        if (n > bestn) { bestn = n; best = sig[c]; }
    }
    char odd[260]; size_t ol = 0;
    for (int c = 1; c < 256 && ol + 1 < sizeof odd; c++)
        if (sig[c] != best) odd[ol++] = (char)c;
    odd[ol] = 0;

    /* The expected SET, hand-written, not derived — a control has to be. Three
     * of these are the delimiter rows. The fourth is `\`, which behaves unlike
     * an ordinary member for a reason that has nothing to do with this doorway:
     * it is the class escape. It is left in the sweep rather than special-cased
     * out, because a sweep that quietly excludes the bytes it finds
     * inconvenient is how a 255-byte check becomes a 1-byte check. */
    printf("  bytes departing from ordinary-member behaviour: %s\n", ol ? odd : "(none)");
    if (strcmp(odd, ".:=\\") != 0)
        bad("class delimiter byte sweep: the live bytes are \"%s\", expected \".:=\\\\\" "
            "(the three delimiter rows, plus `\\` which is the class escape). A byte "
            "appearing here with no row behind it is what R9/C1-F3's `[!alpha!]` "
            "sabotage looked like; a byte DISAPPEARING means a doorway stopped working",
            odd);
    else
        ok("class delimiter byte sweep: exactly `:` `.` `=` (and the class escape) are "
           "live — no byte is recognised without a row");
}

/* The POSIX class NAME differential — the class-bracket doorway's half of the
 * same check `check_verb_names` runs at `(*`, and the direct answer to R8/C4-7.
 * It reuses the candidate pool already generated from libpcre2's own binary, so
 * the names come from PCRE2 and not from pcrec's fourteen.
 *
 * The obligation is the one D26 makes tier 2: a name libpcre2 HAS must be
 * deferred to a module, and a name it does not have must NOT be — promising
 * module 'classes' for `[[:foo:]]` is a promise no module can keep. Before
 * FIX-2 pcrec answered "requires module 'classes'" for all 12531 candidates,
 * i.e. its answer did not depend on the name at all, which is exactly the
 * property that makes a differential vacuous. */
static void check_posix_names(void)
{
    unsigned long probed = 0, real = 0, unknown = 0, wrong = 0;
    unsigned long real_ext = 0, real_mut = 0;
    int reported = 0;

    for (unsigned h = 0; h < NAMESET_CAP; h++) {
        if (!ns_key[h]) continue;
        for (int neg = 0; neg < 2; neg++) {
            char pat[512], cmsg[256];
            snprintf(pat, sizeof pat, "[[:%s%s:]]", neg ? "^" : "", ns_key[h]);
            int pc2 = pcre2_try(pat, strlen(pat), NULL, 0);
            cmsg[0] = 0;
            int rejected = pcrec_try(pat, cmsg, sizeof cmsg) != 0;
            probed++;

            if (pc2 == 0) {
                /* libpcre2 ACCEPTED the pattern, which means one of two things:
                 * the name is a real POSIX class (pcrec must defer it to a
                 * module), or the text was never a construct at all and both
                 * engines read ordinary class members — `[[:]:]]` is the latter,
                 * because the `]` ends the class before any name begins. Only a
                 * rejection that names NO module is wrong here. */
                real++;
                if (ns_src[h] == NS_MUT) real_mut++; else real_ext++;
                if (rejected && !strstr(cmsg, "requires module")) {
                    wrong++;
                    if (reported++ < 10)
                        bad("POSIX names: libpcre2 accepts '%s' but pcrec refused with "
                            "\"%s\" — an over-rejection", pat, cmsg);
                }
            } else {                              /* libpcre2 does NOT */
                unknown++;
                if (!rejected) {
                    wrong++;
                    if (reported++ < 10)
                        bad("POSIX names: libpcre2 REJECTS '%s' and pcrec COMPILED it", pat);
                } else if (strstr(cmsg, "requires module")) {
                    wrong++;
                    if (reported++ < 10)
                        bad("POSIX names: '%s' is not a POSIX class name libpcre2 has, "
                            "but pcrec answered \"%s\" — a module that will never "
                            "implement it", pat, cmsg);
                }
            }
        }
    }

    printf("  POSIX class names: %lu probes — %lu real names (%lu from libpcre2's own "
           "binary or the byte sweep, %lu from mutations of pcrec's table), "
           "%lu libpcre2 does not have\n",
           probed, real, real_ext, real_mut, unknown);
    /* 149774 -> 149804 (2026-08-12): K15's hostile-alphabet row added 15
     * non-identifier names to the shared source-4 pool this check also
     * draws on (5 lengths x 3 fillers), each probed here in both the bare
     * and negated ("^") forms — +30, mechanical, not a new divergence
     * (`every name deferred or refused as libpcre2 does` still holds).
     *
     * [ORACLE-LINK]/D98: this count moves with the RESOLVED LIBRARY's own
     * binary, not with pcrec — `pool_from_library()` (source 1) recovers
     * however many real ASCII runs the linked library's string table
     * happens to contain (34 on Homebrew's richer 10.48 build vs 6 on the
     * old dlopen shim's darwin-system 10.42 one, docs/dev/lanes/
     * oralink_report.md), and every recovered run gets fed through the
     * SAME prefix/suffix expansion as every other source before landing
     * here — more real names in means more total probes out, mechanically,
     * with no change to what "agrees with libpcre2" means for any one of
     * them. So the pin was PER RESOLVED VERSION, the smallest honest
     * mechanism (no parallel pin table — a version this project has not
     * measured yet fails loudly naming itself rather than guessing).
     *
     * [pc3floor] "per resolved version" wasn't small enough: CI run
     * 35681785230 (ubuntu-latest, libpcre2 10.46 built from source BY the
     * workflow, not by hand) measured 154210 here against the 149804 pin
     * measured on ubuntubudu's own build of the same 10.46 — a THIRD real
     * value (darwin's own from-source 10.46 build reads 155742) for a
     * version this file already treated as fully pinned. The library
     * BINARY, not the library VERSION, is what pool_from_library() reads;
     * "per resolved version" was only ever "per resolved version, on the
     * one build I measured it on". Below is now a FLOOR (see
     * expect_probes_floor's comment) at the smallest of the values known
     * for each version, with every measured value kept visible in the
     * RECORD line — not a wider pin, and not a per-build pin table (a
     * version this project has not measured a floor for still fails
     * loudly naming itself). */
    unsigned long want_floor = 0;
    const char *want_recorded = NULL;
    if (g_lib_major == 10 && g_lib_minor == 46) {
        want_floor = 149804;
        want_recorded = "149804 ubuntubudu (gcc, hand-built 10.46) / "
                         "154210 ubuntu-latest (gcc, CI-built 10.46, run "
                         "35681785230) / 155742 darwin (Apple clang/Mach-O, "
                         "hand-built 10.46)";
    } else if (g_lib_major == 10 && g_lib_minor == 48) {
        want_floor = 187872;
        want_recorded = "187872 darwin (Homebrew 10.48)";
    } else if (g_lib_major == 10 && g_lib_minor == 49) {
        want_floor = 155338;
        want_recorded = "155338 Linux dev box (gcc, hand-built 10.49 from "
                         "the release tarball, [ORACLE-UPGRADE] 2026-11-12)";
    } else
        bad("POSIX class names: no probe-count floor for libpcre2 %d.%d — "
            "measure it and add one beside the 10.46/10.48/10.49 floors "
            "(docs/dev/decisions.md D98)", g_lib_major, g_lib_minor);
    if (want_floor)
        expect_probes_floor("POSIX class names", probed, want_floor, want_recorded);
    if (!wrong) ok("POSIX class names: every name deferred or refused as libpcre2 does");

    /* Liveness, both directions. A pool that produced no real name would make
     * the "must defer" half vacuous, and one with no unknown name would make
     * the over-promise half vacuous — which is the half that was broken. */
    if (!real)    bad("POSIX name sweep is not live: no candidate was a real class name");
    else          ok("POSIX name sweep reaches real class names");
    if (!unknown) bad("POSIX name sweep is not live: no candidate was an unknown name");
    else          ok("POSIX name sweep reaches names libpcre2 does not have");

    /* PROVENANCE, and this is R8/C1-F4 one doorway across (R9/C1-F2).
     *
     * Everything above was satisfiable with the external source contributing
     * nothing. `real` counts patterns libpcre2 ACCEPTED, which is not the same
     * as names that are POSIX class names — `[[:]:]]` compiles because the `]`
     * ends the class before any name begins. A critic filtered PCRE2's class
     * names out of the pool and deleted `graph` from pcrec's table, and this
     * function printed "6 real names" and three PASS lines, all six of them
     * non-class byte probes, with a deleted name under test. The 51-failure
     * empty-pool sabotage that DOES catch it lives in `check_verb_names` and is
     * about a different name space — so this check's correctness was parasitic
     * on an assertion elsewhere.
     *
     * The property that matters is not that the pool is non-empty. It is that
     * the pool contains PCRE2's POSIX class names and that PCRE2 put them
     * there. So: every name pcrec claims must appear in the pool from a source
     * that is not a mutation of pcrec's own table. */
    size_t nnames = 0;
    const PosixName *names = pcrec_registry_posix_names(&nnames);
    unsigned long missing = 0, self_sourced = 0;
    for (size_t i = 0; i < nnames; i++) {
        long h = ns_slot(names[i].name, strlen(names[i].name));
        if (h < 0) { missing++;
            if (reported++ < 10)
                bad("POSIX names: pcrec claims '%s' but no candidate pool produced it, so "
                    "nothing external ever tested that claim", names[i].name);
        } else if (ns_src[h] == NS_MUT) { self_sourced++;
            if (reported++ < 10)
                bad("POSIX names: '%s' reached the pool ONLY as a mutation of pcrec's own "
                    "table. A name pcrec invented, mutated and then recognised is not an "
                    "external check of anything", names[i].name);
        }
    }
    if (!missing && !self_sourced)
        ok("every POSIX class name pcrec claims was produced INDEPENDENTLY of pcrec's table");

    /* A FLOOR ON THE CLAIMED NAMES, not on the accepted probes. The first
     * version of this compared `real_ext` against `real`, both of which count
     * patterns libpcre2 ACCEPTED — and under the very sabotage this section
     * exists to catch, both were 6, the same six non-class byte probes
     * (`[[:<:]]`, `[[:[:]]`, `[[:]:]]` and their `^` forms) that made the
     * original liveness vacuous. `24 < 6` is false, so it passed, and it would
     * pass with the external source contributing zero real class names. It
     * measured a ratio the byte pool guarantees, one line from the loop that
     * does the actual work (R9/C1F-5).
     *
     * The quantity that matters is how many of the names PCREC CLAIMS were
     * produced externally, which is what the loop above counted per name. */
    unsigned long ext_claimed = nnames - missing - self_sourced;
    printf("  POSIX names pcrec claims: %zu, of which %lu were produced by a source "
           "that is not a mutation of pcrec's own table\n", nnames, ext_claimed);
    if (ext_claimed != nnames)
        bad("POSIX names: only %lu of %zu names pcrec claims came from an external "
            "source. The differential is degrading to pcrec checking itself",
            ext_claimed, nnames);
    else
        ok("every POSIX name pcrec claims has an external source behind it");
}

/* ---- NAME x POSITION, the cell neither existing sweep generates (R9/C3-4) --
 *
 * `check_posix_names` varies the NAME across ~12000 candidates and builds every
 * one as `[[:NAME:]]` — the isolated shape, position fixed.
 * `check_class_brackets` varies POSITION across shapes and trailers and never
 * uses `<` or `>` as a body. Each is real and large on its own axis, and the
 * defect lived in the cross-product: libpcre2 accepts `[[:<:]]` but rejects
 * `[x[:<:]]`, `[[:<:]a]` and `[^[:<:]]`, while every ordinary class name works
 * in all four positions. pcrec promised module 'classes' for all of them.
 *
 * So: every name pcrec claims, in every position, against libpcre2. The names
 * come from pcrec's table ON PURPOSE here — the question is not "what names
 * exist" (that is `check_posix_names`' job, and it sources externally) but
 * "for each name pcrec claims, does its POSITION behaviour match PCRE2". */
static const char *POS_SHAPES[] = {
    "[[:%s:]]",      /* alone — the only shape `<` and `>` may take */
    "[x[:%s:]]",     /* a member before */
    "[[:%s:]x]",     /* a member after */
    "[^[:%s:]]",     /* negated: even a bare `^` breaks `<`/`>` */
    "[x[:%s:]y]"
};

static void check_posix_positions(void)
{
    size_t nnames = 0;
    const PosixName *names = pcrec_registry_posix_names(&nnames);
    unsigned long probed = 0, agree = 0, deferred = 0, wrong = 0, restricted = 0;
    unsigned long pcrec_restricted = 0;
    unsigned long long seth = SET_HASH_INIT;
    int reported = 0;

    for (size_t i = 0; i < nnames; i++) {
        int any_reject = 0;        /* libpcre2 refused it in some position */
        int pcrec_varies = 0;      /* ...and pcrec's OWN answer changed too */
        int pcrec_deferred = 0;
        for (size_t si = 0; si < sizeof POS_SHAPES / sizeof POS_SHAPES[0]; si++) {
            char pat[256], cmsg[256];
            snprintf(pat, sizeof pat, POS_SHAPES[si], names[i].name);
            seth = set_hash(seth, pat);

            int pc2 = pcre2_try(pat, strlen(pat), NULL, 0);
            cmsg[0] = 0;
            int rejected = pcrec_try(pat, cmsg, sizeof cmsg) != 0;
            probed++;

            if (rejected && strstr(cmsg, "requires module")) pcrec_deferred = 1;
            else if (rejected) pcrec_varies = 1;

            if (pc2 == 0) {
                /* libpcre2 has it here. pcrec owes a module, not a refusal. */
                if (rejected && strstr(cmsg, "requires module")) { deferred++; agree++; continue; }
                wrong++;
                if (reported++ < 10)
                    bad("POSIX position: libpcre2 compiles '%s' but pcrec answered \"%s\" "
                        "— a real name in a position PCRE2 accepts must still name a module",
                        pat, cmsg);
            } else {
                any_reject = 1;
                /* libpcre2 will never accept it here, so no module can. */
                if (!rejected) {
                    wrong++;
                    if (reported++ < 10)
                        bad("POSIX position: libpcre2 REJECTS '%s' and pcrec COMPILED it", pat);
                } else if (strstr(cmsg, "requires module")) {
                    wrong++;
                    if (reported++ < 10)
                        bad("POSIX position: '%s' is a name libpcre2 will not accept in this "
                            "POSITION, but pcrec answered \"%s\" — a module promised for a "
                            "pattern no module can make legal (R9/C3-4)", pat, cmsg);
                } else agree++;
            }
        }
        if (any_reject) restricted++;
        if (pcrec_varies && pcrec_deferred) pcrec_restricted++;
    }

    printf("  POSIX name x position: %lu probes over %zu names x %zu shapes — "
           "%lu agree, %lu deferred, %lu names position-restricted\n",
           probed, nnames, sizeof POS_SHAPES / sizeof POS_SHAPES[0],
           agree, deferred, restricted);
    expect_probes("POSIX name x position", probed, 80);
    expect_set("POSIX name x position", seth, 0xaf2c87f99da26e22ULL);
    if (!wrong)
        ok("POSIX name x position: every name's position behaviour matches libpcre2");

    /* Liveness that names the phenomenon rather than counting rows: at least
     * one name must be position-RESTRICTED, or this sweep has lost the only
     * thing it exists to see. Exactly two are (`<` and `>`); if that changes,
     * either PCRE2 changed or the doorway stopped distinguishing position. */
    if (restricted != 2)
        bad("POSIX name x position: LIBPCRE2 restricts %lu names by position, expected 2 "
            "(`<` and `>`). This is a statement about PCRE2 and about this probe pool, "
            "NOT about pcrec — if it moved, PCRE2 changed or the shapes stopped covering "
            "the positions", restricted);
    else
        ok("POSIX name x position: libpcre2 restricts exactly 2 names, so the pool is live");

    /* AND THE SAME COUNT FROM PCREC'S SIDE. The assertion above is computed
     * entirely from `pc2` and never reads pcrec's answer, so it stays green
     * under a FULL REVERT of the position rule — a critic proved that by
     * disabling `whole_class_only` and watching this line PASS in a run that
     * failed 8 other checks (R9/C3-verify). It is a real check of the probe
     * pool's liveness and its comment used to imply it was a check of pcrec.
     * `wrong == 0` above is what actually catches the regression; this counter
     * makes the claim its name suggests, by asking pcrec the same question:
     * for how many names does PCREC itself answer differently depending on
     * position — deferring to a module somewhere and refusing outright
     * elsewhere? That must be the same 2, and it is a fact about pcrec. */
    if (pcrec_restricted != restricted)
        bad("POSIX name x position: libpcre2 restricts %lu names by position but PCREC "
            "varies its answer by position for %lu. pcrec is not enforcing the same "
            "position rule PCRE2 has (R9/C3-4)", restricted, pcrec_restricted);
    else
        ok("POSIX name x position: pcrec varies its own answer by position for exactly "
           "the names libpcre2 restricts");
}

/* The one probe the pool cannot express, kept hand-written for that reason:
 * a name containing a NUL byte. argv and NUL-terminated pools both stop there,
 * and pcrec's own pattern buffer does not — it carries a length. */
static void check_embedded_nul(void)
{
    static const char pat[] = "(*A\0B)";
    size_t len = sizeof pat - 1;   /* 6 bytes, the NUL is DATA */
    char pmsg[256];
    const char *want;
    int rc = pcre2_try(pat, len, pmsg, sizeof pmsg);
    (void)required_answer(rc, &want);

    /* pcrec's public entry point takes a NUL-terminated pattern, so this probe
     * can only reach the parser as the truncated `(*A`. That is still worth
     * asserting — and stating — because the honest claim is "pcrec cannot be
     * handed this pattern", not "pcrec handles it". */
    char cmsg[256];
    if (pcrec_try("(*A", cmsg, sizeof cmsg) == 0) {
        bad("embedded NUL: pcrec compiled '(*A'");
        return;
    }
    if (rc != 160)
        bad("embedded NUL: libpcre2 gave %d (%s) for a NUL inside a verb name; "
            "this check assumed 160", rc, pmsg);
    else if (strcmp(cmsg, want) != 0)
        bad("embedded NUL: pcrec said \"%s\" for the truncation '(*A', owed \"%s\"",
            cmsg, want);
    else
        ok("a NUL inside a verb name is error 160, and pcrec's reachable "
           "truncation agrees");
}


/* ---- Q2: the `(?` doorway against libpcre2, generated ------------------
 *
 * THE CHECK THAT MAKES Q2 MEAN ANYTHING. Q1 gave the `(*` doorway a name
 * differential and PC-3's CLAUDE.md records why it works: while one catch-all
 * answered for every name, pcrec's answer did not depend on the name and the
 * comparison was vacuous. The `(?` doorway was in exactly that state until Q2 —
 * one catch-all promising module 'modifiers' for all 255 bytes — so this
 * differential could not have existed before the fix, and it is what stops the
 * fix from silently reverting.
 *
 * PCRE2'S "NO CONSTRUCT HERE" ERRORS ARE 111 AND 141, and treating any other
 * error as recognition is the load-bearing judgement in this file. `(?+x)` is
 * error 129 "digit expected after (?+ or (?-" — PCRE2 has DISPATCHED on `+` and
 * is complaining about what followed, which is recognition. Bucketing 129 with
 * 111 would make this check demand that pcrec refuse `(?+`, which is the
 * misattribution Q2 exists to remove. */

#define PCRE2_NO_SUCH_CONSTRUCT(ec) ((ec) == 111 || (ec) == 141)

/* Does pcrec's answer for `pat` PROMISE A MODULE? That is the tier-2 question
 * D26 makes exact, and the only one an external oracle can pose here: libpcre2
 * can say a construct exists, never that pcrec should call its module
 * 'recursion'. Which module is tests/reject/'s job, as it has always been. */
static bool pcrec_promises_module(const char *pat)
{
    char msg[256];
    if (pcrec_try(pat, msg, sizeof msg) == 0) return true;   /* implemented is stronger */
    /* Since K14 (MOD-0.1) "pcrec attributes a real construct here" has TWO
     * shapes: the module promise, and the ROADMAP_NEVER scope refusal — which
     * also names the construct as real, it just refuses to promise a module
     * for it. The differential's question is attribution, not wording, so
     * both count. `(?C` was the one byte in this sweep that answered the
     * second way, until [M4-CALLOUTS] step 1 (D36, 2026-08-14) flipped the
     * callouts row to PLANNED — no byte answers via scope refusal here today;
     * this branch stays live for the day one does. */
    return strstr(msg, "requires module") != NULL || is_scope_refusal(msg);
}

/* Completions after `(?<byte>`, generated rather than listed. A byte counts as
 * recognised if ANY completion gets past the dispatch, because several
 * constructs are errors in isolation — `(?P)` is error 141 while `(?P<n>a)`
 * compiles — and a single completion would under-count exactly the bytes this
 * check is about. */
static const char *const Q2_COMPLETIONS[] = {
    ")", "a)", ":a)", "=a)", "!a)", "<n>a)", "'n'a)", "1)", "n>a)", ">n)",
    "-i)", "i)", "i:a)", "{1})", "&n)", "(1)a|b)", "R)", "0)", "+1)", "[a]])",
    "*a)", "#c)", "C1)", "|a)", "^)", "=n)", "<=a)", "<!a)", "n)", "1a)",
};

static void check_group_bytes(void)
{
    int n_recognised = 0, n_not = 0, mismatches = 0;
    unsigned long long seth = SET_HASH_INIT;
    size_t probes = 0;

    for (int b = 1; b < 256; b++) {
        bool p2_recognised = false, pcrec_module = false;

        for (size_t i = 0; i < sizeof Q2_COMPLETIONS / sizeof Q2_COMPLETIONS[0]; i++) {
            char pat[64];
            int len = snprintf(pat, sizeof pat, "(?%c%s", b, Q2_COMPLETIONS[i]);
            if (len < 0 || (size_t)len >= sizeof pat) continue;
            seth = set_hash(seth, pat);
            probes++;
            if (!PCRE2_NO_SUCH_CONSTRUCT(pcre2_try(pat, (size_t)len, NULL, 0)))
                p2_recognised = true;
            if (pcrec_promises_module(pat)) pcrec_module = true;
        }

        if (p2_recognised) n_recognised++; else n_not++;

        if (p2_recognised != pcrec_module) {
            if (mismatches < 12)
                bad("(? byte differential: byte 0x%02x ('%c') — libpcre2 %s a construct, "
                    "pcrec %s a module. An over-promise here is Q2's defect returning; "
                    "an under-promise is a construct pcrec has stopped recognising.",
                    b, (b >= 32 && b < 127) ? b : '?',
                    p2_recognised ? "HAS" : "has NO",
                    pcrec_module ? "promises" : "promises NO");
            mismatches++;
        }
    }

    char line[224];
    snprintf(line, sizeof line,
             "(? byte differential: %zu probes over 255 bytes — %d bytes are constructs, "
             "%d are not, and pcrec agrees on every one [RECOGNITION tier: default gate]",
             probes, n_recognised, n_not);
    if (mismatches == 0) ok(line); else printf("  %s (%d mismatches)\n", line, mismatches);

    /* LIVENESS, in both directions. "All 255 agree" is also what a doorway that
     * promises a module for everything would print if this check were reading
     * the wrong thing — which is the near-miss Q1's sweep_verb() was rewritten
     * for. Pin BOTH populations: 38 real constructs and 217 non-constructs,
     * measured against libpcre2 10.46. A PCRE2 upgrade moving either is a tier-2
     * finding under D26, not drift to wave through. */
    if (n_recognised != 38 || n_not != 217)
        bad("(? byte differential: libpcre2 now recognises %d bytes and refuses %d "
            "(expected 38 and 217). If a PCRE2 upgrade added a construct after `(?`, "
            "that is a TIER 2 finding: give it a row, do not relax this number.",
            n_recognised, n_not);
    else
        ok("(? byte differential: libpcre2's own populations are unchanged (38 constructs, 217 not)");

    expect_set("(? byte differential", seth, 0x2cefbc6df53a8337ULL);
}

/* ============ THE THREE SWEEPS BELOW ARE RECOGNITION TIER ================
 *
 * They compile pcrec at the DEFAULT enabled set, which is EMPTY, so every
 * module-owned construct is refused at the gate before any producer runs.
 * Against libpcre2 — which has everything "on", always — that compares
 * pcrec's REFUSAL with pcre2's ACCEPTANCE. It is a real and load-bearing
 * comparison (does pcrec know this construct is real, and whose it is), and
 * it is NOT behavioural coverage of a producing construct. Their PASS lines
 * say so in the text, not only here.
 *
 * SPEC-1 lived in exactly that mislabel: `a(?i)*` is refused correctly at the
 * closed gate, so all three of these agreed while the ACCEPTING path — the
 * one that emitted a matcher for a pattern libpcre2 calls error 109 — had
 * never been compared to the oracle at all. `check_gated_option_space` at the
 * bottom of this file is where these same three spaces are compared with the
 * module ENABLED, one focused pass per feature.
 *
 * See docs/testing.md, "The differential gate principle". ================= */

/* ---- Q2: the option RUN, not just its first byte ----------------------- */

/* Splitting the catch-all into eleven letter rows fixed the BYTE and left the
 * same over-promise one level down: `(?iZ)` is PCRE2 error 111 and pcrec still
 * promised module 'modifiers', because the row was chosen by the first byte and
 * nothing read the rest. This sweep is what refuses to let that come back —
 * and it is what found it, while it was being written. */

/* The alphabet is every option-relevant byte PLUS bytes that are not, so the
 * sweep sees both answers. The two TERMINATORS are excluded on purpose and the
 * exclusion is asserted below rather than left implicit: a run containing `)`
 * ends the group early, so `(?))` is a well-formed option group followed by a
 * stray `)` — libpcre2 error 122, about a position this doorway does not own. */
static const char Q2_RUN_ALPHA[] = "JUaimnrsxDPSTW-^ZqQ0.";

static void check_option_runs(void)
{
    int mismatches = 0, n_valid = 0, n_invalid = 0;
    unsigned long long seth = SET_HASH_INIT;
    size_t probes = 0;
    const size_t na = sizeof Q2_RUN_ALPHA - 1;

    for (size_t i = 0; i < na; i++)
        if (Q2_RUN_ALPHA[i] == ')' || Q2_RUN_ALPHA[i] == ':')
            bad("option-run alphabet contains a terminator ('%c'), which makes the "
                "probe a group followed by stray text rather than a run",
                Q2_RUN_ALPHA[i]);

    /* Runs of length 0..3 over the alphabet, in both terminator shapes. Length
     * 3 is where the `a`-sub-option rule and the one-hyphen rule interact
     * (`aP-i`, `i-aP`, `^aP`), which is why two would not be enough. */
    char run[4];
    for (int len = 0; len <= 3; len++) {
        int total = 1;
        for (int k = 0; k < len; k++) total *= (int)na;
        for (int idx = 0; idx < total; idx++) {
            int v = idx;
            for (int k = 0; k < len; k++) { run[k] = Q2_RUN_ALPHA[v % na]; v /= (int)na; }
            run[len] = 0;

            static const char *const shapes[] = {"(?%s)", "(?%s:a)"};
            for (size_t sh = 0; sh < 2; sh++) {
                char pat[32];
                int n = snprintf(pat, sizeof pat, shapes[sh], run);
                if (n < 0 || (size_t)n >= sizeof pat) continue;
                seth = set_hash(seth, pat);
                probes++;

                /* RECOGNITION, not compilation — the same bar the byte and
                 * tail sweeps use, and it has to be. `(?i-m-s)` is error 194,
                 * a MALFORMED option setting, and `(?0J)` is error 114, a
                 * malformed recursion call: both are constructs PCRE2 has, so a
                 * module is owed for both. Asking "does it compile" here
                 * demanded that pcrec refuse them, and reported 967 mismatches
                 * that were the check's error rather than the parser's. */
                bool p2_recognised = !PCRE2_NO_SUCH_CONSTRUCT(pcre2_try(pat, (size_t)n, NULL, 0));
                bool promised = pcrec_promises_module(pat);
                if (p2_recognised) n_valid++; else n_invalid++;

                if (p2_recognised != promised) {
                    if (mismatches < 12)
                        bad("option run: '%s' — libpcre2 %s a construct, pcrec %s a "
                            "module. The run is the construct; a row keyed on its "
                            "first byte cannot see this.",
                            pat, p2_recognised ? "HAS" : "has NO",
                            promised ? "promises" : "promises NO");
                    mismatches++;
                }
            }
        }
    }

    char line[224];
    snprintf(line, sizeof line,
             "option runs: %zu probes over runs of length 0-3 — %d are constructs "
             "libpcre2 has, %d are not, pcrec agrees on every one [RECOGNITION tier: default gate]",
             probes, n_valid, n_invalid);
    if (mismatches == 0) ok(line); else printf("  %s (%d mismatches)\n", line, mismatches);

    /* Both buckets must be large. A sweep where every run is invalid would agree
     * with a doorway that refuses everything, and would read as coverage. */
    if (n_valid < 100 || n_invalid < 100)
        bad("option runs: buckets are %d valid / %d invalid — one of them is nearly "
            "empty, so agreement is cheap and this sweep is not measuring the rule",
            n_valid, n_invalid);
    else
        ok("option runs: both verdict buckets are well populated, so agreement is not vacuous");

    expect_set("option runs", seth, 0xd502f808e522c30dULL);
}

/* ---- Q2/SR-9: the TAIL sweeps ------------------------------------------
 *
 * The gap tests/registry/CLAUDE.md has named since R5: every sweep here varies
 * ONE byte, so `(?P=` versus `(?P<` was invisible to all of them. SR-9's tail
 * is the fix in the parser; this is the fix in the check. */

struct TailPrefix { const char *pfx; const char *lead; const char *why; };

/* FILE SCOPE since MOD-0.8c slice 2, and the move is the point rather than
 * tidiness: the gated pass at the bottom of this file walks these SAME three
 * tables (with Q2_COMPLETIONS and Q2_RUN_ALPHA above) instead of holding a
 * second copy of the completion strings. A duplicated table drifts, and the
 * drift is invisible — this project's oldest recorded failure. What the two
 * walkers cannot share is their per-cell bookkeeping, so the gated pass
 * asserts the SAME pattern-set checksums the closed-gate checks pin: if the
 * two loop structures ever stop generating the same space, the checksum says
 * so. Hoisting changed no value and no order, so the pins below are unmoved. */
static const struct TailPrefix TAIL_PREFIXES[] = {
    {"P", "",       "(?P< (?P= and (?P> are three modules; every other tail is error 141"},
    {"<", "",       "(?<= (?<! and (?<* are lookaround; every other tail is a named group"},
    {"+", "(a)(a)", "every tail is a relative subroutine call; non-digits are error 129"},
    {"-", "(a)(a)", "digits are subroutine calls, option letters are settings"},
};
#define TAILCOMP_NCLOSED 10
static const char *const TAILCOMP[] = {
    /* CLOSED — indices 0..TAILCOMP_NCLOSED-1 */
    ")", "a)", "n>a)", "1)", "=a)", ":a)", "i)", "n)", "]])", "'n')",
    /* TRUNCATED — the same shapes with the `)` removed */
    "", "a", "n>a", "1", "=a", ":a", "i", "n", "]]", "'n'",
};

#define TAIL_NPREFIX (sizeof TAIL_PREFIXES / sizeof TAIL_PREFIXES[0])
#define TAILCOMP_N   (sizeof TAILCOMP / sizeof TAILCOMP[0])

static void check_group_tails(void)
{
    /* TWO HALVES SINCE R20/OPTRUN-1, and the second one is the fix for a
     * measured blindness. Every completion here used to contain a `)`, so
     * every generated pattern was a CLOSED construct — and the whole
     * truncated region was invisible to all 48.7M probes of this doorway.
     * That is where OPTRUN-1 lived: `(?P` at end of pattern is libpcre2 err
     * 114 (the construct is UNCLOSED) while pcrec called it "unrecognized
     * character after (?P", a sentence about a byte the pattern does not
     * contain. Proved blind by sabotage (OPTRUN-B1: invert the truncation
     * rule and PC-3 stays all green while registry_check fails 11).
     *
     * THE TWO HALVES ARE AGGREGATED SEPARATELY, and that is not tidiness —
     * the first version of this extension appended the truncated shapes to
     * the SAME per-byte OR and was measurably VACUOUS. The per-byte verdicts
     * are ORs across completions, so a closed shape that still recognises and
     * still promises pins both sides true and no truncated shape can ever
     * contribute a mismatch. Measured: a sabotage making every truncated
     * pattern in a tailed bucket drop its module promise scored ZERO failures
     * repository-wide. That is this directory's own recorded lesson —
     * "extending a check disarmed it", the R9 nested-opener floor, one
     * doorway over — so `HALF_CLOSED` and `HALF_TRUNC` carry their own
     * verdicts, their own populations and their own mismatch reports.
     *
     * THE RESIDUAL, stated because narrowing a blind spot is not closing it:
     * the template `"%s(?%s%c%s"` always inserts byte `b` after the prefix,
     * so the ZERO-TAIL cell — `(?P` itself — is still a pattern this loop
     * cannot generate. What the truncated half buys is its REGION: every
     * shape that ends without a `)`. The exact cell is a hand pin in
     * tests/reject/ and an expectation in registry_check's `(?%c` sweep
     * (which does end at the selector); OPTRUN-B1's general lesson ("every
     * completion contains `)`") is recorded for PC-4. */
    enum { HALF_CLOSED = 0, HALF_TRUNC = 1, NHALF = 2 };
    static const char *const HALF_NAME[NHALF] = { "closed", "truncated" };

    unsigned long long seth = SET_HASH_INIT;
    size_t probes = 0;
    int total_mismatch = 0, live_prefixes = 0;

    for (size_t p = 0; p < TAIL_NPREFIX; p++) {
        int recognised[NHALF] = {0, 0}, refused[NHALF] = {0, 0};
        int mismatches[NHALF] = {0, 0};

        for (int b = 1; b < 256; b++) {
            bool p2_recognised[NHALF] = {false, false};
            bool pcrec_module[NHALF] = {false, false};

            for (size_t i = 0; i < TAILCOMP_N; i++) {
                int h = i < TAILCOMP_NCLOSED ? HALF_CLOSED : HALF_TRUNC;
                char pat[64];
                int n = snprintf(pat, sizeof pat, "%s(?%s%c%s",
                                 TAIL_PREFIXES[p].lead, TAIL_PREFIXES[p].pfx, b, TAILCOMP[i]);
                if (n < 0 || (size_t)n >= sizeof pat) continue;
                seth = set_hash(seth, pat);
                probes++;
                if (!PCRE2_NO_SUCH_CONSTRUCT(pcre2_try(pat, (size_t)n, NULL, 0)))
                    p2_recognised[h] = true;
                if (pcrec_promises_module(pat)) pcrec_module[h] = true;
            }

            for (int h = 0; h < NHALF; h++) {
                if (p2_recognised[h]) recognised[h]++; else refused[h]++;
                if (p2_recognised[h] == pcrec_module[h]) continue;
                if (total_mismatch < 12)
                    bad("tail sweep (?%s [%s]: byte 0x%02x ('%c') — libpcre2 %s a "
                        "construct, pcrec %s a module. %s",
                        TAIL_PREFIXES[p].pfx, HALF_NAME[h], b,
                        (b >= 32 && b < 127) ? b : '?',
                        p2_recognised[h] ? "HAS" : "has NO",
                        pcrec_module[h] ? "promises" : "promises NO",
                        TAIL_PREFIXES[p].why);
                mismatches[h]++;
                total_mismatch++;
            }
        }

        char line[256];
        snprintf(line, sizeof line,
                 "tail sweep (?%s: 255 tails — closed %d/%d constructs/not, "
                 "truncated %d/%d [RECOGNITION tier: default gate]", TAIL_PREFIXES[p].pfx,
                 recognised[HALF_CLOSED], refused[HALF_CLOSED],
                 recognised[HALF_TRUNC], refused[HALF_TRUNC]);
        if (mismatches[HALF_CLOSED] == 0 && mismatches[HALF_TRUNC] == 0) ok(line);

        /* A prefix where libpcre2 answers the SAME for every tail cannot detect
         * anything by agreement, and saying so is the point. TWO of the four
         * are that case, not one (R20/OPTRUN-3 — this comment named only the
         * first, which made a floor sitting exactly ON its threshold read as
         * though it had slack):
         *
         *     (?P   3 constructs / 252 not     LIVE
         *     (?-  22 constructs / 233 not     LIVE
         *     (?<  255 / 0   SATURATED — every tail is a lookbehind or a name
         *     (?+  255 / 0   SATURATED — every tail is a relative call, and a
         *                    non-digit is err 129, which is DISPATCH
         *
         * So the module splits for `(?<` and `(?+` are pinned in tests/reject/
         * and NOT here. Counting how many prefixes are live stops this whole
         * sweep from quietly becoming that — and with exactly 2 of 4 live, the
         * floor below has NO margin: losing either live prefix trips it. That
         * is measured, and left as measured.
         *
         * Liveness is read off the CLOSED half so the floor keeps meaning the
         * same thing it did before R20 widened the completion set. */
        if (recognised[HALF_CLOSED] > 0 && refused[HALF_CLOSED] > 0)
            live_prefixes++;
    }

    if (live_prefixes < 2)
        bad("tail sweeps: only %d prefix(es) have both verdict buckets populated. "
            "A sweep where libpcre2 answers alike for every tail agrees with any "
            "doorway at all and is not evidence.", live_prefixes);
    else {
        char line[192];
        snprintf(line, sizeof line,
                 "tail sweeps: %d of 4 prefixes have both buckets populated (%zu probes)",
                 live_prefixes, probes);
        ok(line);
    }

    expect_set("tail sweeps", seth, 0x29c2e21e28d1bbc9ULL);
}

/* ---- MOD-0.6 phase 2 / slice 4: the \p and \P shape space --------------
 *
 * docs/design/design_notes_mod06.md §5's "PC-3 differential additions", plus the
 * manager's phase-2 ruling 2 amendment (§8): the name axis must ALSO sweep
 * all 52 single letters, not just the 14 mod_uprops.c's hand-written table
 * claims — because a table GENERATED from libpcre2 and then CHECKED by a
 * differential against the SAME libpcre2 is one source wearing two hats
 * (the memory `pcrec-check-design-lessons` finding, cited by
 * mod_uprops.c's own header as the reason the table stays hand-written).
 * The 52-letter sweep is what keeps that hand-written table honest: it asks
 * libpcre2, independently of anything pcrec claims, whether each of the 52
 * possible bare `\pX` letters compiles, and requires pcrec's message to
 * agree — so an eighth PCRE2 short-category letter, or a typo in the
 * fourteen, surfaces as a differential failure rather than a stale table.
 *
 * WHAT IS AND ISN'T ORACLE-DERIVED, stated because it is easy to blur.
 * pcrec's own message-SHAPE rule — a single significant character with no
 * `=` is the axis pcrec's table claims to be EXHAUSTIVE for, and every other
 * well-formed body (empty, or two-or-more significant characters) gets the
 * GENERIC "requires module" text unconditionally — is pcrec's OWN taxonomy
 * decision (manager ruling 3, §8), not something libpcre2 can arbitrate: no
 * oracle query can say whether pcrec OUGHT to claim exhaustiveness over a
 * wider axis, the same way no oracle query can say a construct belongs to
 * module 'unicode-props' rather than 'walruses'. What IS oracle-derived, on
 * every single generated cell, is the one claim libpcre2 CAN adjudicate:
 * for the single-significant-character axis, is this exact letter one
 * libpcre2 accepts? That answer comes from a live `pcre2_try` on each
 * cell's own escape text (never from mod_uprops.c's table, and never from a
 * hardcoded pass/fail list here) and is what decides, per cell, whether
 * pcrec owes the GENERIC message or the "not... recognises" one.
 *
 * THE OFFSET OBLIGATION is computed, not measured against libpcre2 (D26:
 * offsets are pcrec's own convention). mod_uprops.c's scan blames the
 * absolute pattern position one past the last byte it consumed
 * (docs/design/design_notes_mod06.md §3), so for a well-formed body reaching the
 * lookup step the expected offset is exactly
 * `escape_start + 2 (the backslash and selector) + strlen(body)`, where
 * `body` is everything after the selector exactly as generated (braces,
 * caret, noise and all) and `escape_start` is how many bytes of the
 * doorway's own embedding (a class bracket, a range side, negation)
 * precede the backslash. This is the same arithmetic
 * tests/reject/run_reject_tests.sh's hand-written uprops pins already
 * confirm at the atom position; this check re-derives it at every
 * generated position instead of pinning eight lines by hand.
 *
 * THE GENERATED SPACE, crossing (both selectors `p`/`P` throughout):
 *   - BARE shape: the 14 known short names (both cases), at all 5
 *     positions, no noise (a bare `\pX` has no room for any) and no
 *     prefix (the negation caret is a `{...}`-only shape).
 *   - BRACE shape, single-letter names: the same 14, crossed with the
 *     {none, leading space, trailing space} noise variants (the only ones
 *     that fit in a one-character name), the {"", "^"} prefix, and all 5
 *     positions.
 *   - BRACE shape, multi-letter names: Alpha/Alphabetic/Any (all measured
 *     COMPILING, docs/design/design_notes_mod06.md §5) and Foo (unknown), crossed
 *     with the FULL noise set (adding internal hyphen/underscore/space and
 *     mixed-case, all of which need >= 2 characters), the prefix axis and
 *     all 5 positions.
 *   - BRACE shape, the empty name (`\p{}`, `\p{^}`): both prefixes, all 5
 *     positions — the sig_count==0 cell the "not... recognises" text also
 *     owns (§3: an empty name is a KNOWN-bad name, not a shape error).
 *   - The 52-letter drift guard: every A-Z/a-z, both shapes (bare and
 *     `{X}`), both selectors, at the atom and class positions — the
 *     independent check on the hand-written 14-of-52 table itself.
 *
 * Every cell is WELL-FORMED by construction (a real name run, a real
 * closing brace) — the malformed-shape space (truncated, unterminated, a
 * non-letter/non-brace tail byte, the 48/49-character cap boundary, the
 * caret-counts-or-not question) is already pinned by hand in
 * tests/reject/, offset by offset, and is not regenerated here. */

typedef enum { UP_ATOM, UP_CLASS, UP_CLASS_LOW, UP_CLASS_HIGH, UP_CLASS_NEG, UP_N_POS } UpropsPos;

/* Embed `escape` (the full `\p...` or `\P...` text) at the given position.
 * `*escape_start` is how many bytes precede the backslash — the doorway's
 * own contribution to the blame offset. */
static void uprops_embed(char *out, size_t outsz, const char *escape,
                         UpropsPos pos, size_t *escape_start)
{
    switch (pos) {
    case UP_ATOM:      snprintf(out, outsz, "%s", escape);        *escape_start = 0; break;
    case UP_CLASS:     snprintf(out, outsz, "[%s]", escape);      *escape_start = 1; break;
    case UP_CLASS_LOW: snprintf(out, outsz, "[%s-z]", escape);    *escape_start = 1; break;
    case UP_CLASS_HIGH:snprintf(out, outsz, "[0-%s]", escape);    *escape_start = 3; break;
    case UP_CLASS_NEG: snprintf(out, outsz, "[^%s]", escape);     *escape_start = 2; break;
    default:           snprintf(out, outsz, "%s", escape);        *escape_start = 0; break;
    }
}

enum { UP_NOISE_NONE, UP_NOISE_LEAD, UP_NOISE_TRAIL,
       UP_NOISE_HYPHEN, UP_NOISE_UNDERSCORE, UP_NOISE_SPACE, UP_NOISE_MIXED,
       UP_N_NOISE };

/* Every noise variant is measured insignificant (docs/design/design_notes_mod06.md
 * §3): none of them may change sig_count, the accumulated name, or which
 * bucket a cell falls in — only the BYTE LENGTH of the body, which is why
 * the offset formula above reads `strlen(body)` off whatever this produces
 * rather than off the bare name. HYPHEN/UNDERSCORE/SPACE/MIXED need a
 * midpoint to insert at or a second character to flip, so callers only
 * request them for names of length >= 2. */
static void uprops_noise_apply(char *out, size_t outsz, const char *name, int noise)
{
    size_t len = strlen(name);
    size_t mid = len / 2;
    if (mid == 0) mid = 1;
    switch (noise) {
    case UP_NOISE_NONE:       snprintf(out, outsz, "%s", name); break;
    case UP_NOISE_LEAD:       snprintf(out, outsz, " %s", name); break;
    case UP_NOISE_TRAIL:      snprintf(out, outsz, "%s ", name); break;
    case UP_NOISE_HYPHEN:     snprintf(out, outsz, "%.*s-%s", (int)mid, name, name + mid); break;
    case UP_NOISE_UNDERSCORE: snprintf(out, outsz, "%.*s_%s", (int)mid, name, name + mid); break;
    case UP_NOISE_SPACE:      snprintf(out, outsz, "%.*s %s", (int)mid, name, name + mid); break;
    case UP_NOISE_MIXED: {
        size_t i;
        for (i = 0; i < len && i + 1 < outsz; i++)
            out[i] = (i % 2 == 0) ? (char)toupper((unsigned char)name[i])
                                   : (char)tolower((unsigned char)name[i]);
        out[i] = 0;
        break;
    }
    default: snprintf(out, outsz, "%s", name); break;
    }
}

/* Running counters for the whole sweep, grouped so the per-cell function
 * below does not need fifteen parameters. */
typedef struct {
    unsigned long probed, mismatches;
    int reported;
    /* liveness buckets, keyed by (sig_count class) x (libpcre2's own
     * verdict on the cell's exact escape text, taken alone) */
    unsigned long b_single_compile, b_single_unknown;
    unsigned long b_multi_compile, b_multi_unknown;
    unsigned long b_empty;
    unsigned long pos_seen[UP_N_POS];
    unsigned long sel_seen[2];   /* 'p', 'P' */
    unsigned long long seth;
} UpropsSweep;

/* One generated cell. `body` is everything after the selector, exactly as
 * it will appear in the pattern (a bare letter, or a full `{...}` run
 * including braces/caret/noise). `sig_count` is the number of SIGNIFICANT
 * characters in the name BEFORE noise was applied — 0 for the empty name,
 * 1 for a single letter, >=2 for a multi-letter name — which is pcrec's own
 * axis boundary (docs/design/design_notes_mod06.md §8 ruling 3), not something an
 * oracle query can supply. */
static void uprops_check_cell(UpropsSweep *sw, int sel, int sel_idx,
                              const char *body, int sig_count, bool is_brace,
                              UpropsPos pos)
{
    char escape[96];
    snprintf(escape, sizeof escape, "\\%c%s", sel, body);

    char full_pat[160];
    size_t escape_start;
    uprops_embed(full_pat, sizeof full_pat, escape, pos, &escape_start);
    sw->seth = set_hash(sw->seth, full_pat);

    /* THE LIVE ORACLE QUERY, once per cell, on the escape ALONE (never
     * embedded — the position doorways are pcrec's own arithmetic, not a
     * question for libpcre2, and docs/design/design_notes_mod06.md §8 records that
     * pcrec's uprops promise stays position-invariant even where the
     * embedding pattern would fail for an unrelated reason, e.g. a range
     * endpoint). Every cell here is well-formed by construction, so the
     * only two verdicts the headline finding (§0) allows are COMPILES and
     * ERR 147 (unknown property) — never ERR 146, which is the malformed
     * space this sweep does not generate. */
    int identity_rc = pcre2_try(escape, strlen(escape), NULL, 0);
    bool oracle_known = (identity_rc == 0);
    if (identity_rc != 0 && identity_rc != 147)
        bad("uprops differential: '%s' (identity form) — libpcre2 gave error %d, "
            "expected 0 (compiles) or 147 (unknown property) for a well-formed "
            "\\p/\\P body; the headline finding (design_notes_mod06.md §0) says "
            "nothing else is reachable here", escape, identity_rc);

    if (sig_count == 0)      sw->b_empty++;
    else if (sig_count == 1) { if (oracle_known) sw->b_single_compile++; else sw->b_single_unknown++; }
    else                     { if (oracle_known) sw->b_multi_compile++;  else sw->b_multi_unknown++;  }
    sw->pos_seen[pos]++;
    sw->sel_seen[sel_idx]++;
    sw->probed++;

    /* THE OBLIGATION MAP. sig_count <= 1 (no '=' — none generated here) is
     * pcrec's own claimed-exhaustive axis (mod_uprops.c's `verifiable_axis`,
     * restated from the design note rather than re-read from the source, so
     * this is the axis BOUNDARY as a design fact, not a copy of the table
     * the oracle query above exists to check independently). Within that
     * axis the oracle decides known-vs-not; outside it (multi-letter, or
     * the manager's ruling-3 "no lookup" cases) pcrec's own promise is
     * unconditional regardless of what libpcre2 says about the name. */
    bool verifiable_axis = sig_count <= 1;
    bool want_not_recognised = verifiable_axis && !(sig_count == 1 && oracle_known);

    char want_msg[300];
    if (want_not_recognised)
        snprintf(want_msg, sizeof want_msg,
                 "\\%c%s: not a one-letter Unicode property code pcrec "
                 "recognises \xe2\x80\x94 requires module 'unicode-props'",
                 sel, is_brace ? "{...}" : "");
    else
        snprintf(want_msg, sizeof want_msg, "\\%c requires module 'unicode-props'", sel);

    size_t want_off = escape_start + 2 + strlen(body);

    char got_msg[256]; size_t got_off = 0;
    int rc = pcrec_try_pos(full_pat, got_msg, sizeof got_msg, &got_off);
    if (rc == 0) {
        sw->mismatches++;
        if (sw->reported++ < 20)
            bad("uprops differential: pcrec COMPILED '%s' — \\p/\\P has no "
                "producer this phase (docs/design/design_notes_mod06.md §6), so a "
                "compile here can only mean the doorway was never reached",
                full_pat);
        return;
    }
    if (strcmp(got_msg, want_msg) != 0 || got_off != want_off) {
        sw->mismatches++;
        if (sw->reported++ < 20)
            bad("uprops differential: '%s'\n"
                "        libpcre2 identity verdict: %d (%s)\n"
                "        pcrec owed:  \"%s\" at offset %zu\n"
                "        pcrec said:  \"%s\" at offset %zu",
                full_pat, identity_rc, oracle_known ? "known" : "unknown",
                want_msg, want_off, got_msg, got_off);
    }
}

static void check_uprops_differential(void)
{
    static const char *SINGLE_NAMES[] = {"C","c","L","l","M","m","N","n","P","p","S","s","Z","z"};
    static const char *MULTI_NAMES[]  = {"Alpha","Alphabetic","Any","Foo"};
    static const char *PREFIXES[] = {"", "^"};
    static const int   SELS[] = {'p', 'P'};

    UpropsSweep sw; memset(&sw, 0, sizeof sw);

    for (int si = 0; si < 2; si++) {
        int sel = SELS[si];

        /* BARE shape: the 14 single-letter names, no noise (none fits),
         * no prefix (the caret is a brace-only shape), all 5 positions. */
        for (size_t ni = 0; ni < sizeof SINGLE_NAMES / sizeof SINGLE_NAMES[0]; ni++)
            for (int pos = 0; pos < UP_N_POS; pos++)
                uprops_check_cell(&sw, sel, si, SINGLE_NAMES[ni], 1, false, (UpropsPos)pos);

        /* BRACE shape, single-letter names: only the noise variants that
         * fit in one character (none/leading/trailing space). */
        for (size_t ni = 0; ni < sizeof SINGLE_NAMES / sizeof SINGLE_NAMES[0]; ni++)
            for (int noise = UP_NOISE_NONE; noise <= UP_NOISE_TRAIL; noise++)
                for (int pi = 0; pi < 2; pi++)
                    for (int pos = 0; pos < UP_N_POS; pos++) {
                        char noised[32], body[64];
                        uprops_noise_apply(noised, sizeof noised, SINGLE_NAMES[ni], noise);
                        snprintf(body, sizeof body, "{%s%s}", PREFIXES[pi], noised);
                        uprops_check_cell(&sw, sel, si, body, 1, true, (UpropsPos)pos);
                    }

        /* BRACE shape, multi-letter names: the full noise set. */
        for (size_t ni = 0; ni < sizeof MULTI_NAMES / sizeof MULTI_NAMES[0]; ni++)
            for (int noise = 0; noise < UP_N_NOISE; noise++)
                for (int pi = 0; pi < 2; pi++)
                    for (int pos = 0; pos < UP_N_POS; pos++) {
                        char noised[32], body[64];
                        uprops_noise_apply(noised, sizeof noised, MULTI_NAMES[ni], noise);
                        snprintf(body, sizeof body, "{%s%s}", PREFIXES[pi], noised);
                        uprops_check_cell(&sw, sel, si, body,
                                          (int)strlen(MULTI_NAMES[ni]), true, (UpropsPos)pos);
                    }

        /* BRACE shape, the empty name: \p{} and \p{^}. */
        for (int pi = 0; pi < 2; pi++)
            for (int pos = 0; pos < UP_N_POS; pos++) {
                char body[8];
                snprintf(body, sizeof body, "{%s}", PREFIXES[pi]);
                uprops_check_cell(&sw, sel, si, body, 0, true, (UpropsPos)pos);
            }
    }

    /* The 52-letter drift guard (manager ruling 2, §8): every A-Z/a-z,
     * both shapes, both selectors, at the atom and class positions —
     * deliberately smaller on the position/noise axes than the sweep
     * above, because its whole job is the NAME axis independence, not
     * more position coverage (the sweep above already proves the offset
     * arithmetic at all 5 positions for the 14-letter subset). */
    for (int si = 0; si < 2; si++) {
        int sel = SELS[si];
        for (int c = 'A'; c <= 'Z'; c++) {
            char upper[2] = {(char)c, 0};
            char lower[2] = {(char)(c + 32), 0};
            const char *letters[2] = {upper, lower};
            for (int cs = 0; cs < 2; cs++)
                for (int pos = 0; pos < 2; pos++) {   /* UP_ATOM, UP_CLASS */
                    uprops_check_cell(&sw, sel, si, letters[cs], 1, false, (UpropsPos)pos);
                    char body[8];
                    snprintf(body, sizeof body, "{%s}", letters[cs]);
                    uprops_check_cell(&sw, sel, si, body, 1, true, (UpropsPos)pos);
                }
        }
    }

    printf("  uprops shape differential: %lu probes over \\p/\\P x prefix x name x "
           "noise x shape x position, plus the 52-letter drift guard\n", sw.probed);
    expect_probes("uprops differential", sw.probed, 1976);
    expect_set("uprops differential", sw.seth, 0x89762073cd5e48acULL);
    if (sw.mismatches == 0)
        ok("uprops differential: pcrec matched libpcre2's live verdict (or its own "
           "no-lookup promise) on every generated cell");

    /* LIVENESS, both directions per bucket (the K15 lesson: a bucket with
     * zero cells is a dead branch reading as coverage). */
    if (!sw.b_single_compile) bad("uprops differential is not live: no single-letter name compiled under libpcre2");
    else ok("uprops differential liveness: some single-letter name is a known short code");
    if (!sw.b_single_unknown) bad("uprops differential is not live: no single-letter name was unknown to libpcre2");
    else ok("uprops differential liveness: some single-letter name is NOT a known short code");
    if (!sw.b_multi_compile) bad("uprops differential is not live: no multi-letter name compiled under libpcre2");
    else ok("uprops differential liveness: some multi-letter name compiles under libpcre2 (Alpha/Alphabetic/Any)");
    if (!sw.b_multi_unknown) bad("uprops differential is not live: no multi-letter name was unknown to libpcre2");
    else ok("uprops differential liveness: some multi-letter name is unknown to libpcre2 (Foo)");
    if (!sw.b_empty) bad("uprops differential is not live: the empty-name cell never ran");
    else ok("uprops differential liveness: the empty-name cell ran");

    int pos_live = 0;
    for (int p = 0; p < UP_N_POS; p++) if (sw.pos_seen[p]) pos_live++;
    if (pos_live != UP_N_POS)
        bad("uprops differential: only %d of %d positions were generated — the "
            "position axis narrowed", pos_live, UP_N_POS);
    else
        ok("uprops differential liveness: all 5 positions (atom, class, class low/high "
           "endpoint, negated class) were generated");

    if (!sw.sel_seen[0] || !sw.sel_seen[1])
        bad("uprops differential: one of \\p / \\P never ran — the selector axis narrowed");
    else
        ok("uprops differential liveness: both \\p and \\P ran");
}

/* ---- MOD-0.8c slice 2 / R20-OPTRUN-B3: THE SAME SPACES, GATE OPEN -------
 *
 * WHY THIS EXISTS, and it is not "the option-run sweeps again". Every
 * differential above compiles pcrec with the DEFAULT enabled set, which is
 * EMPTY (src/parse/enabled.c) — so every module-owned construct is refused at
 * the gate before any producer runs, and what all 48.7M probes of the `(?`
 * doorway have ever measured is pcrec's RECOGNITION. The boundary R20 recorded
 * as OPTRUN-B3: "no differential opens the module gate; nothing in the suite
 * would catch a gated-recognition regression."
 *
 * That boundary had already cost a tier-1. SPEC-1 — a quantifier after a bare
 * option run, `a(?i)*`, accepted by pcrec and libpcre2 error 109, with the
 * emitted matcher really matching a/aa/aaa — is a GATE-OPEN-ONLY miscompile.
 * At the closed gate `a(?i)*` is refused with "requires module 'modifiers'",
 * which is the correct answer, so every closed-gate differential agreed with a
 * compiler that was wrong. A D27-blinded writer's generated sweep found it;
 * nothing in this file could have.
 *
 * THE CLAUSE. check14's T1 (tests/spec_mod0/check14_option_runs.c), ported
 * here: **pcrec must not ACCEPT what libpcre2 REJECTS.** A pattern libpcre2
 * refuses has no meaning to be faithful to, so whatever pcrec emits for it is
 * a matcher for a language PCRE2 never defined — which D26 puts squarely in
 * the exact tier (what a pattern MATCHES). Note this is a different bar from
 * every other sweep in this file: those ask RECOGNITION (did libpcre2 DISPATCH
 * here), because at the closed gate acceptance is not on the table. Here it
 * is, so the question becomes acceptance, and error 109 — a construct libpcre2
 * dispatched to and then refused — is a T1 violation rather than a recognition
 * agreement. Reading OPTRUN-B3's cell with the recognition bar would have
 * passed SPEC-1 too.
 *
 * T3 comes free in-process: a refusal must emit no C. Measured as
 * `out.c_src == NULL` after a nonzero return, not inferred from the code.
 *
 * WHAT IS DELIBERATELY NOT ASSERTED: check14's T2 (pcrec must not refuse as
 * INVALID what libpcre2 ACCEPTS). Three of this project's live, RULED tier-2
 * divergences are T2-shaped — K15's too-long verb names, K16's \p body bytes,
 * and the deferred-validation ordering documented in docs/pcre2_compliance.md
 * — so a T2 clause here would fire on decisions already made rather than on
 * regressions. T1 has no such exemptions and needs none, which is why it is
 * the clause worth spending an open gate on.
 *
 * THE ENABLED SET IS FOCUSED — exactly the module the sweep exercises, ONE
 * PASS PER FEATURE, never `--features all` (docs/testing.md, "The differential
 * gate principle", Frank 2026-08-12). The pass is PARAMETERISED by its set and
 * NAMED by it in every line it prints, so a reader always knows which
 * configuration produced a number.
 *
 * Two reasons, and the first version of this pass got both wrong by opening
 * `all`. ATTRIBUTION: a failure in a focused sweep implicates the module under
 * test; under `all` it could be any of seventeen, or an interaction between
 * them, and the check would not say which. COVERAGE HONESTY: interactions
 * between enabled modules are a REAL axis, and they earn their own deliberate,
 * labelled sweeps — they must not be smuggled in as noise inside every
 * differential, where they are neither controlled nor reported. (Same rule the
 * `--features` CLI surface already pins: per-module, not blanket.)
 *
 * `modifiers` is the set here because it is the one module with PRODUCERS that
 * these three spaces exercise. The `(?` byte and tail spaces reach constructs
 * owned by many modules, but every one of those still refuses at the gate, so
 * `modifiers` is the only enablement that can change an answer in this space —
 * which is exactly what "the module(s) the sweep exercises" means. When a
 * second module gains producers at this doorway, it gets its OWN call with its
 * OWN name, not an extra bit in this one.
 *
 * The set is installed at entry and restored to empty at exit, and both
 * transitions are asserted: this is a process-global (write-once-then-read by
 * design), and a check that silently left it open would change the meaning of
 * anything added after it. */

/* pcrec at whatever the current enabled set is, reporting BOTH the verdict and
 * whether any C came out. `emitted` is an observation, never an inference from
 * the return code — that distinction is spec_pcrec.h's, and it is the half
 * that makes T3 a measurement. */
static int pcrec_try_emit(const char *pat, bool *emitted)
{
    pcrec_options opt; pcrec_output out; pcrec_error err; int rc;
    pcrec_default_options(&opt);
    opt.features = g_pc2_features;   /* [REL-1.11]: whatever this pass installed */
    memset(&out, 0, sizeof out);
    memset(&err, 0, sizeof err);
    rc = pcrec_compile(pat, &opt, &out, &err);
    *emitted = (out.c_src != NULL && out.c_src[0] != '\0');
    if (out.c_src || out.h_src) pcrec_output_free(&out);
    return rc == 0 ? 0 : -1;
}

/* The quantifier forms crossed with every accepted spelling. Eight, matching
 * check14's family J: the three bare quantifiers, three brace forms (exact,
 * open-ended, ranged), one lazy and one possessive — the possessive and lazy
 * suffixes included because `a(?i)**` was diagnosed as "multiple quantifiers
 * on the same item", the same wrong model speaking twice, and a family that
 * stopped at single quantifiers would not have seen it. */
static const char *const GATE_QUANTS[] = {
    "*", "+", "?", "{2}", "{2,}", "{2,3}", "*?", "++",
};
#define GATE_NQUANT (sizeof GATE_QUANTS / sizeof GATE_QUANTS[0])

/* Spellings BOTH engines accepted, collected from the gated option-run walk
 * and kept in two lists so the SCOPING form stays a live control rather than
 * an anecdote (check14's split: the bare-vs-scoping boundary was exact over
 * 7,040 cells, so a family that pooled them would report a 50% disagreement
 * rate and name nothing). Sized to hold the whole measured population; the
 * overflow counter is checked, because a collection that quietly loses cells
 * is the vacuous-population shape this suite exists to refuse. */
#define GATE_ACC_MAX 4096
#define GATE_ACC_LEN 40
struct GateAcc {
    char  s[GATE_ACC_MAX][GATE_ACC_LEN];
    long  n, dropped_full, dropped_long;
};

static void gate_acc_add(struct GateAcc *a, const char *pat)
{
    if (strlen(pat) + 1 > GATE_ACC_LEN) { a->dropped_long++; return; }
    if (a->n >= GATE_ACC_MAX)           { a->dropped_full++; return; }
    snprintf(a->s[a->n], GATE_ACC_LEN, "%s", pat);
    a->n++;
}

struct GateTally {
    long probes;                 /* cells generated */
    long p2_accept, p2_reject;   /* libpcre2's verdict populations */
    long pc_accept;              /* cells pcrec ACCEPTED (the gate is open)   */
    long t1, t3;                 /* violations */
    int  shown;
};

static void gate_cell(struct GateTally *t, const char *family, const char *pat)
{
    bool emitted = false;
    int p2 = pcre2_try(pat, strlen(pat), NULL, 0);
    int pc = pcrec_try_emit(pat, &emitted);

    t->probes++;
    if (p2 == 0) t->p2_accept++; else t->p2_reject++;
    if (pc == 0) t->pc_accept++;

    if (p2 != 0 && pc == 0) {
        if (t->shown < 12)
            bad("GATED T1 [%s]: '%s' — libpcre2 REJECTS this (error %d) and pcrec "
                "ACCEPTS it with the gate open, emitting a matcher for a language "
                "PCRE2 never defined. This is SPEC-1's shape; the closed-gate "
                "sweeps cannot see it because the gate refuses first.",
                family, pat, p2);
        t->shown++;
        t->t1++;
    }
    if (pc != 0 && emitted) {
        if (t->shown < 12)
            bad("GATED T3 [%s]: '%s' — pcrec refused and still produced C source. "
                "A refusal must emit nothing; a caller that ignores the status "
                "would compile it.", family, pat);
        t->shown++;
        t->t3++;
    }
}

static void check_gated_option_space(const char *set)
{
    char err[256];
    unsigned mask_before = pcrec_enabled_mask();
    struct GateTally t = {0};
    unsigned long long seth;
    char lbl[96];
    static struct GateAcc bare, scoping;      /* static: ~320 KB, not a stack frame */

    /* `set` must name ONE module. Guarded rather than trusted: "focused" is
     * the property the whole pass rests on, and `all` or a comma list would
     * silently turn every finding below into an unattributable one. */
    if (!set || !*set || strchr(set, ',') || !strcmp(set, "all"))
        bad("gated pass: enabled set '%s' is not FOCUSED. This pass must name "
            "exactly ONE module (docs/testing.md, the differential gate "
            "principle): a failure has to implicate the module under test, and "
            "cross-module interaction is its own deliberate sweep, not noise "
            "inside this one.", set ? set : "(null)");

    if (mask_before != 0)
        bad("gated[%s]: the enabled set was ALREADY non-empty (0x%x) on entry. "
            "Every check above this line believes it ran at the default (empty) "
            "set, so their results are not what their PASS lines claim.",
            set, mask_before);

    if (pc2_set_spec(set, err, sizeof err) != 0) {
        bad("gated[%s]: could not open the module gate: %s. The whole pass "
            "measured nothing.", set, err);
        return;
    }
    if (pcrec_enabled_mask() == 0) {
        bad("gated[%s]: that set installed an EMPTY enabled mask, so this pass "
            "is a second copy of the closed-gate sweeps wearing an open-gate "
            "name.", set);
        return;
    }
    printf("  gated[%s]: focused enabled set installed (feature mask 0x%x)\n",
           set, pcrec_enabled_mask());

    /* ---- family 1: the OPTION RUN space, gate open ---------------------
     * The same runs of length 0..3 over the same alphabet in the same two
     * terminator shapes as check_option_runs above, walked with the same loop
     * so the checksum below can hold the two generators to one space.
     * STOPPING BOUNDARY: inherited unchanged from the closed-gate sweep —
     * length 3 is where the `a`-sub-option rule and the one-hyphen rule
     * interact, and length 4 multiplies the space by 21 for interactions the
     * grammar has none of. Not restrided here: at 0.16s for the whole space
     * there is nothing to buy. */
    seth = SET_HASH_INIT;
    {
        const size_t na = sizeof Q2_RUN_ALPHA - 1;
        char run[4];
        for (int len = 0; len <= 3; len++) {
            long total = 1;
            for (int k = 0; k < len; k++) total *= (long)na;
            for (long idx = 0; idx < total; idx++) {
                long v = idx;
                for (int k = 0; k < len; k++) { run[k] = Q2_RUN_ALPHA[v % (long)na]; v /= (long)na; }
                run[len] = 0;
                static const char *const shapes[] = {"(?%s)", "(?%s:a)"};
                for (size_t sh = 0; sh < 2; sh++) {
                    char pat[32];
                    int n = snprintf(pat, sizeof pat, shapes[sh], run);
                    if (n < 0 || (size_t)n >= sizeof pat) continue;
                    seth = set_hash(seth, pat);
                    long before_acc = t.pc_accept, before_p2 = t.p2_accept;
                    gate_cell(&t, "option runs", pat);
                    /* Collected for family 4 only when BOTH engines accept:
                     * a spelling libpcre2 refuses is already a T1 cell here,
                     * and quantifying it would test the same thing twice. */
                    if (t.pc_accept > before_acc && t.p2_accept > before_p2)
                        gate_acc_add(sh == 0 ? &bare : &scoping, pat);
                }
            }
        }
    }
    /* The SAME constant check_option_runs pins. Two walkers, one space — if
     * they ever disagree, this is what says so. */
    snprintf(lbl, sizeof lbl, "gated[%s] option runs", set);
    expect_set(lbl, seth, 0xd502f808e522c30dULL);

    /* ---- family 2: the `(?` BYTE space, gate open ----------------------
     * STOPPING BOUNDARY: bytes 1..255 x the 30 shared completions. Byte 0 is
     * K9's territory (the API takes no length) and is out of every sweep in
     * this file. */
    seth = SET_HASH_INIT;
    for (int b = 1; b < 256; b++) {
        for (size_t i = 0; i < sizeof Q2_COMPLETIONS / sizeof Q2_COMPLETIONS[0]; i++) {
            char pat[64];
            int n = snprintf(pat, sizeof pat, "(?%c%s", b, Q2_COMPLETIONS[i]);
            if (n < 0 || (size_t)n >= sizeof pat) continue;
            seth = set_hash(seth, pat);
            gate_cell(&t, "(? byte", pat);
        }
    }
    snprintf(lbl, sizeof lbl, "gated[%s] (? byte", set);
    expect_set(lbl, seth, 0x2cefbc6df53a8337ULL);

    /* ---- family 3: the TAIL space, gate open ---------------------------
     * Both halves, closed and truncated. STOPPING BOUNDARY: the four prefixes
     * and twenty completions of the closed-gate sweep, and its residual comes
     * with them — the template always inserts a byte after the prefix, so the
     * zero-tail cell `(?P` is not generated here either. */
    seth = SET_HASH_INIT;
    for (size_t p = 0; p < TAIL_NPREFIX; p++) {
        for (int b = 1; b < 256; b++) {
            for (size_t i = 0; i < TAILCOMP_N; i++) {
                char pat[64];
                int n = snprintf(pat, sizeof pat, "%s(?%s%c%s",
                                 TAIL_PREFIXES[p].lead, TAIL_PREFIXES[p].pfx, b, TAILCOMP[i]);
                if (n < 0 || (size_t)n >= sizeof pat) continue;
                seth = set_hash(seth, pat);
                gate_cell(&t, "tail sweep", pat);
            }
        }
    }
    snprintf(lbl, sizeof lbl, "gated[%s] tail sweeps", set);
    expect_set(lbl, seth, 0x29c2e21e28d1bbc9ULL);

    long space_probes = t.probes;

    /* ---- family 4: ACCEPTED SPELLING x QUANTIFIER — the SPEC-1 shape ----
     *
     * GENERATED, not hand-listed, and that is the whole reason this family
     * exists. check11 owns this module and did not find SPEC-1 because its
     * structural table is 21 hand-written spellings with not one quantified
     * form; the spellings below are whatever family 1 just MEASURED both
     * engines accepting, so the family cannot stop at its author's
     * imagination.
     *
     * STOPPING BOUNDARY / STRIDE: each list is strided down to at most
     * GATE_CAP spellings, taken evenly across the list rather than from its
     * head (a head slice would take only the shortest runs, which is a
     * different space, not a smaller one). The two lists are strided
     * SEPARATELY so the scoping control's size is a property of this check
     * and not of whatever the accepted set happens to contain. Every dropped
     * cell is COUNTED and printed — no silent caps. */
#define GATE_CAP 96
/* Both floors are MEASURED at the focused set, not guessed, and they are the
 * two liveness numbers this pass rests on: nothing accepted means the gate
 * never opened, nothing rejected means T1 is free. */
#define GATE_ACCEPT_FLOOR 1000
#define GATE_REJECT_FLOOR  1000
    {
        struct { struct GateAcc *a; const char *name; long taken; } lists[2] = {
            { &bare,    "bare"    , 0 },
            { &scoping, "scoping" , 0 },
        };
        for (int li = 0; li < 2; li++) {
            struct GateAcc *a = lists[li].a;
            /* FLOOR division, not ceiling: a ceiling stride overshoots and the
             * walk runs out of list one cell short of the cap, which would put
             * the floor below permanently out of reach and read as a real
             * finding forever. Floor division spreads the take across the whole
             * list and still fills the cap whenever n >= cap. */
            long stride = a->n / GATE_CAP;
            if (stride < 1) stride = 1;
            long taken = 0;
            for (long i = 0; i < a->n && taken < GATE_CAP; i += stride, taken++) {
                for (size_t q = 0; q < GATE_NQUANT; q++) {
                    char pat[64];
                    int n = snprintf(pat, sizeof pat, "a%s%s", a->s[i], GATE_QUANTS[q]);
                    if (n < 0 || (size_t)n >= sizeof pat) continue;
                    gate_cell(&t, "quantified", pat);
                }
            }
            lists[li].taken = taken;
            printf("  gated[%s] quantifier cross [%s]: %ld spellings accepted by both "
                   "engines, stride %ld, %ld taken x %zu quantifiers = %ld cells "
                   "(%ld dropped by the stride, %ld too long to store, %ld over "
                   "the collector's capacity)\n",
                   set, lists[li].name, a->n, stride, taken, GATE_NQUANT,
                   taken * (long)GATE_NQUANT, a->n - taken,
                   a->dropped_long, a->dropped_full);
            if (a->dropped_full > 0)
                bad("gated[%s] quantifier cross [%s]: %ld accepted spellings did not fit "
                    "the collector (capacity %d). The stride is supposed to be the "
                    "only thing that drops a cell.",
                    set, lists[li].name, a->dropped_full, GATE_ACC_MAX);
        }

        /* FLOORS FROM THE DEMAND SIDE. `taken` is what the strider asked for,
         * not what arrived — the mech denominator lesson, one file over: a
         * count derived from the rows that turned up shares its source with
         * the numerators and reads 19/19 where 20 were requested. */
        long want = (lists[0].taken + lists[1].taken) * (long)GATE_NQUANT;
        long got  = t.probes - space_probes;
        if (got != want)
            bad("gated[%s] quantifier cross: %ld cells ran, %ld were generated. A cell "
                "lost between the generator and the comparison is coverage nobody "
                "would miss.", set, got, want);
        else {
            snprintf(lbl, sizeof lbl, "gated[%s] quantifier cross: every generated "
                     "cell reached the comparison", set);
            ok(lbl);
        }

        /* Both lists must be FULL. This is the floor that catches the family
         * going quiet: check14 measured a refuse-everything pcrec collapsing
         * this family to zero cells with no disagreement reported, because
         * with nothing accepted there is nothing to quantify. A shrunken
         * accepted set is a finding about the gate, not a smaller sweep. */
        if (lists[0].taken < GATE_CAP || lists[1].taken < GATE_CAP)
            bad("gated[%s] quantifier cross: bare %ld / scoping %ld spellings, floor %d "
                "each. Fewer accepted spellings than the cap means the open gate "
                "stopped producing, and this family measures nothing without them.",
                set, lists[0].taken, lists[1].taken, GATE_CAP);
        else {
            char line[192];
            snprintf(line, sizeof line,
                     "gated[%s] quantifier cross: both spelling lists full (%d bare "
                     "+ %d scoping x %zu quantifiers), so the bare-vs-scoping control "
                     "is live", set, GATE_CAP, GATE_CAP, GATE_NQUANT);
            ok(line);
        }
    }

    /* ---- verdict and liveness ------------------------------------------ */

    char line[256];
    snprintf(line, sizeof line,
             "gated[%s] recognition (OPTRUN-B3): %ld cells with ONLY module '%s' "
             "enabled — libpcre2 accepts %ld and rejects %ld, pcrec accepts %ld, "
             "and pcrec accepts nothing libpcre2 rejects",
             set, t.probes, set, t.p2_accept, t.p2_reject, t.pc_accept);
    if (t.t1 == 0 && t.t3 == 0) ok(line);
    else printf("  %s (T1 %ld, T3 %ld)\n", line, t.t1, t.t3);

    /* THE LIVENESS THAT MATTERS, and it is not the probe count. If pcrec
     * accepts NOTHING here, the gate never opened and this whole pass is the
     * closed-gate sweeps run twice — which is precisely the failure OPTRUN-B3
     * describes, reproduced by the check written to close it. Floored at a
     * measured number rather than at 1: one accepted cell would satisfy a
     * gate that opened for a single row. */
    if (t.pc_accept < GATE_ACCEPT_FLOOR)
        bad("gated[%s]: pcrec accepted only %ld of %ld cells with the gate OPEN "
            "(floor %d). Either the producers stopped producing or the enabled "
            "set is not reaching them — and with nothing accepted, T1 cannot fail "
            "and this pass reads as coverage while measuring nothing.",
            set, t.pc_accept, t.probes, GATE_ACCEPT_FLOOR);
    else {
        snprintf(line, sizeof line,
                 "gated[%s] liveness: pcrec ACCEPTED %ld cells with the gate open "
                 "(floor %d) — the producers really ran, so T1 had something to catch",
                 set, t.pc_accept, GATE_ACCEPT_FLOOR);
        ok(line);
    }
    /* And the other direction: T1 is only meaningful over cells libpcre2
     * REJECTS. A space where everything compiles agrees with any compiler. */
    if (t.p2_reject < GATE_REJECT_FLOOR)
        bad("gated[%s]: libpcre2 rejected only %ld of %ld cells (floor %d). T1 "
            "is a claim about rejected cells; with too few, agreement is free.",
            set, t.p2_reject, t.probes, GATE_REJECT_FLOOR);
    else {
        snprintf(line, sizeof line,
                 "gated[%s] liveness: libpcre2 REJECTED %ld cells (floor %d), so "
                 "T1 is asserted over a real population", set, t.p2_reject,
                 GATE_REJECT_FLOOR);
        ok(line);
    }

    /* ---- restore, and prove it -----------------------------------------
     * The enabled set is process-global. Leaving it open would silently
     * re-scope every check added after this one. */
    if (pc2_set_spec("none", err, sizeof err) != 0)
        bad("gated[%s]: could not restore the empty enabled set: %s", set, err);
    else if (pcrec_enabled_mask() != 0)
        bad("gated[%s]: the enabled set is still 0x%x after restoring 'none'. Any "
            "check added below this line would run at an open gate while its own "
            "text says otherwise — and the NEXT focused pass would not be "
            "focused.", set, pcrec_enabled_mask());
    else {
        snprintf(line, sizeof line,
                 "gated[%s]: the enabled set is restored to empty (this pass leaves "
                 "no process-global behind, so the next focused pass really is "
                 "focused)", set);
        ok(line);
    }
}

/* Binary properties Unicode ADDED after 14.0.0 (an older oracle genuinely
 * refuses them, like a newer script): ID_Compat_Math_* in 15.1,
 * Modifier_Combining_Mark in 16.0.  Names are the table's normalised keys.
 * Every OTHER name is old enough that a refusal is a bug, not drift. */
static bool uprop_added_since(const char *norm)
{
    static const char *const NEW[] = { "IDCOMPATMATHCONTINUE",
        "IDCOMPATMATHSTART", "MCM", "MODIFIERCOMBININGMARK" };
    for (size_t i = 0; i < sizeof NEW / sizeof NEW[0]; i++)
        if (strcmp(norm, NEW[i]) == 0) return true;
    return false;
}

/* One cell of the [UPROP-MORE] converse: pcrec must accept exactly what
 * libpcre2 accepts, at the open gate.  A name libpcre2 accepts and pcrec
 * refuses is a MISSING property (goal 1); the reverse is T1, which
 * `gate_cell` has already counted. */
static void converse_cell(const char *pat, long *accept, long *refuse, long *missing)
{
    char err[256];
    int p2 = pcre2_try(pat, strlen(pat), NULL, 0);
    int pc = pcrec_try(pat, err, sizeof err);
    if (p2 == 0) {
        (*accept)++;
        if (pc != 0) {
            if ((*missing)++ < 8)
                bad("GATED [uprops converse]: '%s' — libpcre2 ACCEPTS it and "
                    "pcrec refuses it: %s", pat, err);
        }
    } else {
        (*refuse)++;
    }
}

/* ---- [M5.0 stage 3]: THE SAME NAME SPACE, GATE OPEN --------------------
 *
 * WHY THE SWEEP ABOVE IS NO LONGER ENOUGH, and it is worth stating because
 * that sweep still reads GREEN. Every cell it generates runs at the DEFAULT
 * enabled set, which is empty, so `\p` is refused at the gate before any
 * producer runs — and its own per-cell wall says so: *"pcrec COMPILED '%s' —
 * \p/\P has no producer this phase, so a compile here can only mean the
 * doorway was never reached"*. That sentence was true for three milestones
 * and stopped being true the day stage 3 landed a producer. The sweep did not
 * fail; it stopped certifying what its name claims, which is exactly the
 * S70/S155 shape `[MECH-REACH]` exists for.
 *
 * SO THE ARM IS ADDED RATHER THAN THE SWEEP REWRITTEN. The closed-gate sweep
 * keeps its whole job — the malformed-vs-unknown-name refusal taxonomy and its
 * load-bearing offsets, which do not change when the gate opens — and this arm
 * asks the question only an open gate can: **pcrec must not ACCEPT a property
 * name libpcre2 REJECTS.** That is check14's T1 clause, the one the section
 * below spends an open gate on for module `modifiers`, and it is the honest
 * bar here for the same reason: a name PCRE2 refuses has no meaning to be
 * faithful to, so a matcher pcrec emits for it matches a language nobody
 * defined.
 *
 * T2 IS ASSERTED NOW, over a committed population ([UPROP-MORE]). Stage 3
 * shipped a SUBSET of the names libpcre2 has, on purpose, so "pcrec must not
 * refuse what libpcre2 accepts" could not be asked; the binary properties and
 * Bidi_Class ship now, and the converse clause (2) below asks it of every
 * spelling in the vendored `PropertyAliases.txt` binary section and the `bc`
 * values, both directions, with libpcre2 the arbiter of each cell.
 *
 * THE POPULATION IS THE ORACLE'S, NOT PCREC'S TABLE. The names swept are the
 * closed-gate sweep's own generated space plus the converse list of clause
 * (2), read from the vendored UCD alias files and never from
 * the generated Unicode tables (`src/parse/ucd_tables.h`), because a population derived from the table
 * under test could not contain a name the table forgot. Both floors below are what stop the arm going vacuous if the
 * gate silently fails to open. */
static void check_gated_uprops_space(const char *set)
{
    char err[256];
    unsigned mask_before = pcrec_enabled_mask();
    struct GateTally t = {0};

    if (mask_before != 0)
        bad("gated[%s]: the enabled set was ALREADY non-empty (0x%x) on entry",
            set, mask_before);
    if (pc2_set_spec(set, err, sizeof err) != 0) {
        bad("gated[%s]: could not open the module gate: %s. The whole pass "
            "measured nothing.", set, err);
        return;
    }
    if (pcrec_enabled_mask() == 0) {
        bad("gated[%s]: that set installed an EMPTY enabled mask, so this pass "
            "is a second copy of the closed-gate sweep wearing an open-gate "
            "name.", set);
        return;
    }
    printf("  gated[%s]: focused enabled set installed (feature mask 0x%x)\n",
           set, pcrec_enabled_mask());

    /* [UPROP-MORE] THE CONVERSE POPULATION, a committed, counted list read from
     * the vendored `PropertyAliases.txt` (every spelling of every row of its
     * "Binary Properties" section -- 73 rows, the 55 libpcre2 10.46 accepts
     * and the 18 it refuses) plus PCRE2's own `ASCII` and `Any`, and from
     * `PropertyValueAliases.txt` every spelling of the 23 `bc` values (the
     * short names libpcre2 accepts, the long ones it refuses).  It replaces
     * the stage-3 list of REAL-BUT-UNSHIPPED families: the binary properties
     * and Bidi_Class ship now, and with them that population is EMPTY, so
     * the clause that asked "refused as the module's gap" has nothing left to
     * ask.  What replaces it asks the sharper question in both directions on
     * a population the oracle arbitrates: pcrec REFUSES NO NAME libpcre2
     * ACCEPTS (goal 1) and ACCEPTS NO NAME libpcre2 REFUSES (T1).  The
     * population is the vendored file's, not pcrec's table, so a name the
     * generator forgot is a name this list still contains. */
    static const char *const CONVERSE_BIN[] = {
    "AHex", "ASCII_Hex_Digit", "Alpha", "Alphabetic", "Bidi_C",
    "Bidi_Control", "Bidi_M", "Bidi_Mirrored", "Cased", "CE",
    "Composition_Exclusion", "CI", "Case_Ignorable", "Comp_Ex",
    "Full_Composition_Exclusion", "CWCF", "Changes_When_Casefolded", "CWCM",
    "Changes_When_Casemapped", "CWKCF", "Changes_When_NFKC_Casefolded",
    "CWL", "Changes_When_Lowercased", "CWT", "Changes_When_Titlecased",
    "CWU", "Changes_When_Uppercased", "Dash", "Dep", "Deprecated", "DI",
    "Default_Ignorable_Code_Point", "Dia", "Diacritic", "EBase",
    "Emoji_Modifier_Base", "EComp", "Emoji_Component", "EMod",
    "Emoji_Modifier", "Emoji", "EPres", "Emoji_Presentation", "Ext",
    "Extender", "ExtPict", "Extended_Pictographic", "Gr_Base",
    "Grapheme_Base", "Gr_Ext", "Grapheme_Extend", "Gr_Link",
    "Grapheme_Link", "Hex", "Hex_Digit", "Hyphen",
    "ID_Compat_Math_Continue", "ID_Compat_Math_Start", "IDC", "ID_Continue",
    "Ideo", "Ideographic", "IDS", "ID_Start", "IDSB", "IDS_Binary_Operator",
    "IDST", "IDS_Trinary_Operator", "IDSU", "IDS_Unary_Operator", "Join_C",
    "Join_Control", "kEH_NoMirror", "kEH_NoRotate", "LOE",
    "Logical_Order_Exception", "Lower", "Lowercase", "Math", "MCM",
    "Modifier_Combining_Mark", "NChar", "Noncharacter_Code_Point", "OAlpha",
    "Other_Alphabetic", "ODI", "Other_Default_Ignorable_Code_Point",
    "OGr_Ext", "Other_Grapheme_Extend", "OIDC", "Other_ID_Continue", "OIDS",
    "Other_ID_Start", "OLower", "Other_Lowercase", "OMath", "Other_Math",
    "OUpper", "Other_Uppercase", "Pat_Syn", "Pattern_Syntax", "Pat_WS",
    "Pattern_White_Space", "PCM", "Prepended_Concatenation_Mark", "QMark",
    "Quotation_Mark", "Radical", "RI", "Regional_Indicator", "SD",
    "Soft_Dotted", "STerm", "Sentence_Terminal", "Term",
    "Terminal_Punctuation", "UIdeo", "Unified_Ideograph", "Upper",
    "Uppercase", "VS", "Variation_Selector", "WSpace", "White_Space",
    "space", "XIDC", "XID_Continue", "XIDS", "XID_Start", "XO_NFC",
    "Expands_On_NFC", "XO_NFD", "Expands_On_NFD", "XO_NFKC",
    "Expands_On_NFKC", "XO_NFKD", "Expands_On_NFKD", "ASCII", "Any",
    };
    static const char *const CONVERSE_BC[] = {
    "AL", "Arabic_Letter", "AN", "Arabic_Number", "B",
    "Paragraph_Separator", "BN", "Boundary_Neutral", "CS",
    "Common_Separator", "EN", "European_Number", "ES", "European_Separator",
    "ET", "European_Terminator", "FSI", "First_Strong_Isolate", "L",
    "Left_To_Right", "LRE", "Left_To_Right_Embedding", "LRI",
    "Left_To_Right_Isolate", "LRO", "Left_To_Right_Override", "NSM",
    "Nonspacing_Mark", "ON", "Other_Neutral", "PDF",
    "Pop_Directional_Format", "PDI", "Pop_Directional_Isolate", "R",
    "Right_To_Left", "RLE", "Right_To_Left_Embedding", "RLI",
    "Right_To_Left_Isolate", "RLO", "Right_To_Left_Override", "S",
    "Segment_Separator", "WS", "White_Space",
    };
    /* Bodies libpcre2 refuses outright -- the T1 population.  `Block=`/`blk=`
     * are NOT here: they are pcrec EXTENSIONS beyond PCRE2 (D178), checked
     * on their own below; `InGreek`/`IsGreek` stay refused. */
    static const char *const UNKNOWN[] = {
        "Foo", "Q", "Bogus", "InGreek", "IsGreek", "Assigned", "gc=Lu",
        "ea=W", "Alphabetic=Y", "bc=Arabic_Letter",
    };
    static const char *const SELS = "pP";

    long shipped = 0, conv_accept = 0, conv_refuse = 0, conv_missing = 0;

    for (const char *s = SELS; *s; s++) {
        /* (1) THE T1 CLAUSE over every body the closed-gate sweep generates
         *     plus the outright-unknown list: pcrec must never accept what
         *     libpcre2 rejects. */
        for (size_t i = 0; i < sizeof UNKNOWN / sizeof UNKNOWN[0]; i++) {
            char pat[96];
            snprintf(pat, sizeof pat, "\\%c{%s}", *s, UNKNOWN[i]);
            gate_cell(&t, "uprops unknown names", pat);
        }
        for (int c = 'A'; c <= 'Z'; c++) {
            char pat[16];
            snprintf(pat, sizeof pat, "\\%c%c", *s, c);
            gate_cell(&t, "uprops bare letters", pat);
            snprintf(pat, sizeof pat, "\\%c{%c}", *s, c);
            gate_cell(&t, "uprops braced letters", pat);
            if (pcrec_try(pat, err, sizeof err) == 0) shipped++;
        }

        /* (2) THE CONVERSE, over the committed population above: bare binary
         *     property spellings, and every Bidi_Class value under the three
         *     property-name spellings PCRE2 reads (`bc`, `bidiclass`, with
         *     either separator).  libpcre2 is the arbiter of each cell. */
        for (size_t i = 0; i < sizeof CONVERSE_BIN / sizeof CONVERSE_BIN[0]; i++) {
            char pat[96];
            snprintf(pat, sizeof pat, "\\%c{%s}", *s, CONVERSE_BIN[i]);
            gate_cell(&t, "uprops converse", pat);
            converse_cell(pat, &conv_accept, &conv_refuse, &conv_missing);
        }
        for (size_t i = 0; i < sizeof CONVERSE_BC / sizeof CONVERSE_BC[0]; i++) {
            static const char *const PFX[] = { "bc=", "bidiclass:", "Bidi Class = " };
            for (size_t k = 0; k < sizeof PFX / sizeof PFX[0]; k++) {
                char pat[128];
                snprintf(pat, sizeof pat, "\\%c{%s%s}", *s, PFX[k], CONVERSE_BC[i]);
                gate_cell(&t, "uprops converse", pat);
                converse_cell(pat, &conv_accept, &conv_refuse, &conv_missing);
            }
        }
    }

    /* (3) [M5.0 stage 5] EVERY NAME PCREC'S OWN TABLE SHIPS, ASKED OF THE
     *     LIVE ORACLE.  The stage-3 shape — a hand-written list of names to
     *     probe — does not scale past 45: the table now holds 171 script
     *     values in four spellings across three namespaces, and a hand list
     *     of those would be a second copy of the generator's output that
     *     could only ever agree with it or be stale.  So the population is
     *     read from the table (`pcrec_ucd_row_name`) and the ARBITER is
     *     libpcre2, which did not produce it.  That is the same independence
     *     argument mod_uprops.c's caseless-rule comment makes, one level up.
     *
     *     THE NAME AXIS DRIFTS BETWEEN UNICODE VERSIONS AND IT DID NOT
     *     BEFORE.  Every stage-3 name is a general category that has existed
     *     since Unicode 1.0; Unicode ADDS SCRIPTS, so an oracle older than
     *     the pin genuinely refuses `\p{Kawi}` while `Kawi` is real at the
     *     pin and on the reference.  Two resolutions, and neither is a skip:
     *     when the oracle IS at the pin the demand is exact, and otherwise a
     *     name the oracle refuses must be a SCRIPT row (a category may never
     *     drift) and is counted and named in the output.  The sharper
     *     per-code-point form of the same question — that every member of a
     *     drifting name is unassigned on the oracle's side — needs a UTF
     *     sweep this byte-oriented check has no machinery for, and lives in
     *     `tests/uprops/uprops_compare.py`. */
    char oracle_uni[64] = "", pin_uni[64] = "";
    pcre2_abi_unicode_version(&pcre2, oracle_uni, sizeof oracle_uni);
    snprintf(pin_uni, sizeof pin_uni, "%s", pcrec_ucd_unicode_version());
    bool same_unicode = strcmp(oracle_uni, pin_uni) == 0;
    long shipped_names = 0, name_drift = 0, name_under = 0;
    long ext_names = 0, ext_clash = 0;
    for (size_t i = 0; i < pcrec_ucd_row_count(); i++) {
        unsigned ns = 0;
        const char *nm = pcrec_ucd_row_name(i, &ns);
        static const struct { unsigned bit; const char *prefix; } NSPFX[] = {
            { PCREC_UCD_NS_BARE, "" }, { PCREC_UCD_NS_SC, "sc=" },
            { PCREC_UCD_NS_SCX, "scx=" }, { PCREC_UCD_NS_BC, "bc=" },
            { PCREC_UCD_NS_BLK, "blk=" }, { PCREC_UCD_NS_AGE, "age=" },
        };
        for (size_t k = 0; k < sizeof NSPFX / sizeof NSPFX[0]; k++) {
            if (!(ns & NSPFX[k].bit)) continue;
            char pat[128];
            snprintf(pat, sizeof pat, "\\p{%s%s}", NSPFX[k].prefix, nm);
            int p2 = pcre2_try(pat, strlen(pat), NULL, 0);
            char err2[256];
            int pc = pcrec_try(pat, err2, sizeof err2);
            if (NSPFX[k].bit & (PCREC_UCD_NS_BLK | PCREC_UCD_NS_AGE)) {
                /* THE EXTENSIONS BEYOND PCRE2 (D178): Block and Age.  pcrec
                 * must ACCEPT them and libpcre2 must REFUSE them -- if a
                 * libpcre2 ever accepts one, D26 makes PCRE2 the truth for
                 * what it means and this row needs re-measuring, so this is
                 * a red, not a note. */
                ext_names++;
                if (pc != 0) {
                    if (name_under++ < 6)
                        bad("GATED [uprops extension]: '%s' is in pcrec's own "
                            "table and pcrec REFUSES it: %s", pat, err2);
                } else if (p2 == 0) {
                    if (ext_clash++ < 6)
                        bad("GATED [uprops extension]: '%s' is a pcrec "
                            "EXTENSION but this libpcre2 ACCEPTS it -- D26: "
                            "PCRE2 is the truth, re-measure and re-rule", pat);
                }
                continue;
            }
            shipped_names++;
            if (pc != 0) {
                if (name_under++ < 6)
                    bad("GATED [uprops shipped]: '%s' is in pcrec's own "
                        "property table and pcrec REFUSES it: %s", pat, err2);
                continue;
            }
            if (p2 == 0)
                continue;
            if (same_unicode) {
                if (name_drift++ < 6)
                    bad("GATED [uprops shipped]: '%s' — pcrec ships this name "
                        "and libpcre2 rejects it (error %d) at the SAME "
                        "Unicode version (%s), so it is not version drift: "
                        "pcrec is claiming a property PCRE2 does not have",
                        pat, p2, pin_uni);
                continue;
            }
            if (!(ns & (2u | 4u)) && !uprop_added_since(nm)) {
                if (name_drift++ < 6)
                    bad("GATED [uprops shipped]: '%s' — pcrec ships this name "
                        "and libpcre2 rejects it (error %d). It is a general "
                        "CATEGORY, not a script, and categories do not appear "
                        "between Unicode versions, so the version gap "
                        "(%s vs %s) does not explain it",
                        pat, p2, pin_uni, oracle_uni);
                continue;
            }
            if (name_drift++ < 6)
                printf("  gated[%s]: NOTE '%s' is a script name this oracle "
                       "(Unicode %s) does not have and the pin (%s) does — "
                       "counted as name drift; tests/uprops is where its "
                       "members are held to being unassigned here\n",
                       set, pat, oracle_uni, pin_uni);
        }
    }
    if (name_under == 0 && name_drift == 0)
    {
        char line[320];
        snprintf(line, sizeof line,
                 "gated[unicode-props]: every one of the %ld property names "
                 "pcrec ships compiles in pcrec AND in libpcre2 (oracle "
                 "Unicode %s, pin %s)", shipped_names, oracle_uni, pin_uni);
        ok(line);
    } else if (name_under == 0 && !same_unicode) {
        char line[320];
        snprintf(line, sizeof line,
                 "gated[unicode-props]: %ld of the %ld property names pcrec "
                 "ships compile in libpcre2 too; the other %ld are SCRIPT "
                 "names this oracle (Unicode %s) does not have, and no "
                 "category drifted", shipped_names - name_drift,
                 shipped_names, name_drift, oracle_uni);
        ok(line);
    }
    /* THE VACUITY FLOOR FOR THE SWEEP ITSELF. A table accessor returning 0
     * rows, or a build where every name refuses, would satisfy every clause
     * above by having nothing to check. The floor is the SHIPPED DESIGN's own
     * shape — 45 categories plus 171 script values in at least two namespaces
     * — not a pin that has to move when the table grows. */
    if (shipped_names < 400)
        bad("gated[unicode-props] name sweep is NOT LIVE: pcrec's table "
            "offered only %ld names across all namespaces, and the shipped "
            "design has 45 categories plus 171 script values in three "
            "namespaces — the accessor is empty or the table is gone",
            shipped_names);

    printf("  gated[%s]: %ld probes, libpcre2 accepted %ld / rejected %ld, "
           "pcrec accepted %ld; converse population %ld accepted + %ld refused "
           "by libpcre2; %ld shipped names asked of the oracle (%ld of them "
           "pcrec extensions)\n",
           set, t.probes, t.p2_accept, t.p2_reject, t.pc_accept,
           conv_accept, conv_refuse, shipped_names, ext_names);

    if (t.t1 == 0)
        ok("gated[unicode-props] T1: pcrec accepted no property name libpcre2 rejects");
    if (t.t3 == 0)
        ok("gated[unicode-props] T3: every refusal emitted no C source");
    if (conv_missing == 0)
        ok("gated[unicode-props] T2: pcrec refused no property name libpcre2 accepts "
           "(every binary-property spelling and Bidi_Class form in the committed list)");
    if (ext_names > 0 && ext_clash == 0)
        ok("gated[unicode-props]: the Block and Age extensions compile in pcrec and "
           "are refused by libpcre2");

    /* THE VACUITY FLOORS. Without the first, a gate that failed to open
     * would make every cell refuse and every clause pass; without the second,
     * a converse list that lost its accepted half (or its refused half) would
     * make T2 (or T1) vacuous.  FLOORS, not pins: properties of the shipped
     * design, so a list that grows does not have to edit them. */
    if (shipped < 14)
        bad("gated[unicode-props] is NOT LIVE: only %ld of the 52 braced single "
            "letters compiled, and the seven general-category codes across both "
            "selectors are 14 -- the gate did not open, or the producer is gone",
            shipped);
    else
        ok("gated[unicode-props] liveness: the producer really compiles property "
           "names with the gate open");
    if (conv_accept < 200 || conv_refuse < 100)
        bad("gated[unicode-props] converse is NOT LIVE: libpcre2 accepted only "
            "%ld and refused %ld of the committed list (floors 200 and 100) -- "
            "the list is stale or the oracle is not the one it was measured "
            "against", conv_accept, conv_refuse);
    else
        ok("gated[unicode-props] liveness: the converse list has both accepted and "
           "refused names to check");
    if (ext_names < 300)
        bad("gated[unicode-props] extension arm is NOT LIVE: only %ld Block/Age "
            "rows were offered (the vendored files give 339 + 28)", ext_names);

    if (pc2_set_spec("none", err, sizeof err) != 0)
        bad("gated[%s]: could not restore the empty enabled set: %s", set, err);
    else if (pcrec_enabled_mask() != 0)
        bad("gated[%s]: the enabled set did not return to empty (0x%x) — every "
            "check after this line would run at an open gate",
            set, pcrec_enabled_mask());
    else
        ok("gated[unicode-props]: enabled set restored to empty");
}

int main(void)
{
    char why[512], ver[64];

    if (pcre2_abi_load(&pcre2, why, sizeof why) != PCRE2_ABI_OK) {
        printf("SKIP: pcre2_check (PC-3): %s\n", why);
        printf("SKIP: the registry's EXTERNAL checks did not run. Everything "
               "else in `make test` compares pcrec with pcrec.\n");
        printf("SKIP: install the PCRE2 8-bit runtime (Debian/Ubuntu package "
               "'libpcre2-8-0') to enable them.\n");
        return 0;
    }

    pcre2_abi_version(&pcre2, ver, sizeof ver);
    if (sscanf(ver, "%d.%d", &g_lib_major, &g_lib_minor) != 2) {
        bad("could not parse a major.minor out of the resolved libpcre2 "
            "version string \"%s\" — the U15b/D98 version-conditional pins "
            "below cannot key off it", ver);
    } else if (g_lib_major < PCREC_PCRE2_FLOOR_MAJOR ||
               (g_lib_major == PCREC_PCRE2_FLOOR_MAJOR &&
                g_lib_minor < PCREC_PCRE2_FLOOR_MINOR)) {
        /* THE VERSION FLOOR (see the #define site above). Same SKIP shape
         * run_registry_tests.sh prints for outright absence, so the outer
         * script's own `grep -q "^SKIP:"` coverage-guard gate treats this
         * exactly like a box with no libpcre2 at all: no PC-3 checks ran,
         * so no PASS/FAIL count is expected or compared. */
        printf("SKIP: pcre2_check (PC-3): resolved libpcre2 %s is older "
               "than\n", ver);
        printf("SKIP: this project's version floor (%d.%d) — every check "
               "here is\n", PCREC_PCRE2_FLOOR_MAJOR, PCREC_PCRE2_FLOOR_MINOR);
        printf("SKIP: written against constructs/verbs %d.%d and %d.%d "
               "both have\n", PCREC_PCRE2_FLOOR_MAJOR, PCREC_PCRE2_FLOOR_MINOR,
               PCREC_PCRE2_FLOOR_MAJOR, 48);
        printf("SKIP: (docs/dev/decisions.md D98) and %s does not, so "
               "running them\n", ver);
        printf("SKIP: would compare pcrec against a library this file was "
               "never\n");
        printf("SKIP: measured against, not against a regression.\n");
        printf("SKIP: the registry's EXTERNAL checks did not run. "
               "Everything \n");
        printf("SKIP: else in `make test` compares pcrec with pcrec.\n");
        printf("SKIP: install libpcre2 %d.%d+ (Debian/Ubuntu's "
               "'libpcre2-dev' package\n", PCREC_PCRE2_FLOOR_MAJOR,
               PCREC_PCRE2_FLOOR_MINOR);
        printf("SKIP: trails upstream; build from the official release "
               "tarball, or use\n");
        printf("SKIP: a distro whose package is current) to enable "
               "them.\n");
        return 0;
    }
    const char *path = pcre2_abi_path(&pcre2);
    printf("== registry vs libpcre2 (PC-3) ==\n");
    printf("  libpcre2 version: %s\n", ver);
    printf("  library path:     %s\n", path ? path : "(unknown)");
    printf("  compile options:  0 (no PCRE2_UTF, no PCRE2_UCP, no PCRE2_CASELESS)\n");

    check_rows();

    int runs = 0;
    if (!path || !pool_from_library(path, &runs)) {
        bad("could not read '%s' to generate candidate verb names. The pool "
            "would fall back to pcrec's own table, which is exactly the "
            "circularity this part exists to break.", path ? path : "(unknown)");
    } else {
        printf("  candidate pool: %d ASCII runs in %s, expanded to prefixes "
               "and suffixes\n", runs, path);
    }
    pool_from_mutations();
    pool_from_bytes();
    pool_from_lengths();
    check_verb_names();
    check_class_brackets();
    check_class_delim_bytes();
    check_posix_names();
    check_posix_positions();
    check_embedded_nul();
    check_group_bytes();
    check_option_runs();
    check_group_tails();
    check_uprops_differential();
    /* LAST, and deliberately: it is the only check here that writes the
     * process-global enabled set. It restores it and asserts the restore, but
     * ordering it last means nothing above can be re-scoped by a bug in that
     * restore rather than merely reported by it. */
    check_gated_option_space("modifiers");
    /* [M5.0 stage 3] The SECOND focused gated pass, and it is a second CALL
     * rather than a second bit in the first one — the section's own rule:
     * "when a second module gains producers at this doorway, it gets its OWN
     * call with its OWN name, not an extra bit in this one". Each installs
     * and restores the global itself, and each asserts both transitions, so
     * running two in sequence is safe by the same argument that makes one
     * safe. */
    check_gated_uprops_space("unicode-props");

    printf("\n== Summary (PC-3) ==\nchecks passed: %d\nchecks failed: %d\n", pass, fail);
    return fail ? 1 : 0;
}
