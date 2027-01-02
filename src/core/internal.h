/* Internal shared definitions for the pcrec compiler. Not installed. */
#ifndef PCREC_INTERNAL_H
#define PCREC_INTERNAL_H

#include <setjmp.h>
#include <stdarg.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

#include "pcrec.h"
/* Every number that decides what pcrec accepts, rejects or promises, with its
 * provenance — ours, PCRE2 syntax, or a PCRE2 internal (D26). */
#include "core/limits.h"

/* [M4.7b/K7] The compile context, named early so the two allocators below can
 * carry a back-pointer to it. THAT back-pointer is the whole mechanism behind
 * K7's second half: pcrec is a LIBRARY, and an allocator that calls abort() on
 * a failed malloc kills the caller's process — the worst failure on K7's list,
 * and the one a caller who set a memory limit was specifically trying to avoid.
 * With a Ctx in reach, every allocation failure on the compile path becomes an
 * ordinary pcrec_ctx_fail (longjmp to compile_driver's setjmp, job_cleanup, return
 * -1 with a diagnostic) instead. See pcrec_ctx_nomem() below. */
typedef struct Ctx Ctx;

/* [M6.2 wave A] The scoped inline-option state, INCOMPLETE ON PURPOSE — see
 * `Ctx.mods` and src/parse/parse_mods.h. */
typedef struct ParseMods ParseMods;

/* [VLOOKBEHIND] stage 2 the group table (src/opt/callgraph.c), declared this
 * early because `Ctx.grouptab` names it; its layout sits with the width
 * entries that read it. */
typedef struct PcrecGroupTab PcrecGroupTab;

/* [REVW.3] THE COMPOSER HOOK's type. Declared this early because `Ctx`
 * carries one and `Ast` is not defined yet; see `Ctx.compose` for what it
 * is for and `src/core/compile_defs.c` for the only thing that sets it. */
struct Ast;
typedef struct Ast *(*PcrecComposeFn)(Ctx *cx, struct Ast *root);
/* [PATFACTS] `--emit-facts`' HOOK (design §11): called by the driver once, on
 * the FINAL attempt's success path, after the artifact and its stamps are
 * complete and the record's unasked facts have been forced — with that
 * attempt's `Ctx`, whose records it reads. The listing lives in
 * `src/dump/`, above the driver, so the driver names no dump symbol: the
 * composer hook's shape one line up. NULL on every other entry.
 * It appends its rows to `out`, which the driver holds with the artifact they
 * describe: a compile that builds two artifacts calls the hook for each and
 * hands its caller the rows of the one that ships. */
typedef struct PcrecListing PcrecListing;
typedef void (*PcrecFactsHook)(Ctx *cx, PcrecListing *out);

/* ---- [EMIT-ENTRIES] the artifact's entry table (src/gen/entries.c) -------
 *
 * Every function or object an artifact defines that another definition, or
 * a caller, can name. The PUBLIC rows are the caller-facing set
 * (docs/spec/match_api.md §3¶1 plus `--emit-main`'s `main`); the INTERNAL
 * rows are definitions an entry calls that a request can never export
 * (the VM's per-entry `_run` bodies, the hybrid's embedded DFA search, a
 * compound controller's two operands `<p>__<role>_search`).
 * Declared this early because `Ctx` carries the request. Design:
 * docs/design/compound.md §A.4 (B0); the operands' rows are
 * docs/design/compound_entries.md §4.1's (E0). */
typedef enum {
    PCREC_ENTRY_SEARCH, PCREC_ENTRY_SEARCH_IN,
    PCREC_ENTRY_MATCH, PCREC_ENTRY_MATCH_IN,
    PCREC_ENTRY_MATCH_CAPS, PCREC_ENTRY_MATCH_CAPS_IN,
    PCREC_ENTRY_NEXT_POS, PCREC_ENTRY_VALID_UPTO, PCREC_ENTRY_VAR_VALID,
    PCREC_ENTRY_INFO, PCREC_ENTRY_MAIN,
    PCREC_ENTRY_NEXT,                      /* [FINDALL-NEXT] the find-all iterator */
    PCREC_ENTRY_NEXT_N,                    /* ... and its batch form */
    PCREC_ENTRY_PUBLIC_N,                  /* rows below are internal */
    PCREC_ENTRY_SEARCH_RUN = PCREC_ENTRY_PUBLIC_N,
    PCREC_ENTRY_MATCH_RUN, PCREC_ENTRY_MATCH_CAPS_RUN,
    PCREC_ENTRY_PREFILTER,
    PCREC_ENTRY_COMP_A, PCREC_ENTRY_COMP_B,
    /* [FINDALL-NEXT] the search BODY, `<p>__find`: what the search entry
     * (DFA `<p>_search`, VM `<p>_search_run`) runs after its caller-position
     * prologue and what `<p>_next` runs at every step with none
     * (findall_iter.md §2.1), where that prologue writes anything. */
    PCREC_ENTRY_FIND,
    /* [FINDALL-NEXT] the iterator's retry `<p>__retry`: one anchored attempt
     * after an empty match, under NOTEMPTY_ATSTART (findall_iter.md §3.3). */
    PCREC_ENTRY_RETRY,
    /* [ENG-TDFA] the search that reports the match alone, `<p>__span`: on a DFA
     * artifact whose groups move, what `<p>_search` (or `<p>__find`) runs
     * before it finds the groups, and what `<p>_match` runs, which reports
     * none. */
    PCREC_ENTRY_SPAN,
    PCREC_ENTRY_N
} PcrecEntry;

#define PCREC_ENTRY_BIT(e) (1u << (e))

/* [COMPOUND] E0 (docs/design/compound_entries.md §3.2): an edge's RANK, how
 * often its call site runs per exported call, read off the caller's place in
 * the controller. R3 inside a per-candidate or per-attempt loop; R2 once per
 * call; R1 on a data-dependent subset of calls; R0 on an error, tie or
 * fallback path. The part-layout row (E1) reads it; nothing emits it. */
typedef enum {
    PCREC_RANK_R0_RARE, PCREC_RANK_R1_CONDITIONAL, PCREC_RANK_R2_PER_CALL,
    PCREC_RANK_R3_INNER,
    PCREC_RANK_N
} PcrecEdgeRank;

/* [COMPOUND] E0 (docs/design/compound_entries.md §1.2): the combinator an
 * entry's body is, `entry_rows[]`'s column. Only the ones with an emitted
 * client: E0c writes each of the first four through its ONE emitter
 * (`pcrec_emit_entry`, src/gen/emit_comb.c); the last three are written by
 * no combinator emitter. */
typedef enum {
    PCREC_COMB_LOCATE_FINISH,   /* a search body: locate, then finish */
    PCREC_COMB_FINISH_AT,       /* finish at the caller's position (own body,
                                 * or search-and-filter) */
    PCREC_COMB_FORWARD,         /* call a sibling for the same answer,
                                 * binding storage or not */
    PCREC_COMB_FIRST_NONZERO,   /* a compound controller (compound.md §A.2) */
    PCREC_COMB_ITERATE,         /* [FINDALL-NEXT] the find-all iterator: bind
                                 * once, then one STEP per call */
    PCREC_COMB_LEAF,            /* a residual: no controller */
    PCREC_COMB_DATA,            /* `info` */
    PCREC_COMB_DRIVER           /* `main` */
} PcrecEntryComb;

/* A linkage request: the entries to EXPORT and the entries to KEEP static
 * whether or not an exported one reaches them. Everything else an exported
 * or kept entry reaches through the dependency edges is kept static too;
 * the rest is OMITTED. Masks of PCREC_ENTRY_BIT. */
typedef struct {
    unsigned exported;
    unsigned kept;
} PcrecEntryReq;

/* [COMPOUND] The emission's BOUND (compound.md §A.5; alignment note §10.3,
 * unlock U1): `PCREC_PB_ONE_ATTEMPT` makes the artifact's search ONE attempt
 * at `search_from` (the BOUND slot's `attempt-gstart` row, whatever the
 * pattern's own BOUND would be). A general emission option carried by the
 * request (`PcrecEmitIn.bound`); a compound part is its first reader. The
 * zero value is UNSTATED, which a part may not be. */
typedef enum {
    PCREC_PB_UNSTATED = 0,
    PCREC_PB_NONE,
    PCREC_PB_ONE_ATTEMPT
} PcrecEmitBound;

/* What a compile's EMISSION is asked for beyond the caller's options: the
 * driver-tier input the compound tool sets (compound.md §A.3-§A.5) and no
 * `pcrec_options` field carries. NULL on every public compile, which is the
 * default request (the public default set exported) and no part mode. */
/* [COMPOUND] What a derivation reports (src/opt/derive.c): written through
 * `PcrecEmitIn.derive_report` when the caller asks, on every attempt. */
typedef struct {
    const char *decline;   /* NULL, or why the part refuses (A2) */
    int killed;            /* floor anchors killed: P's count less Q's */
    int killed_g;          /* of which `\G` */
    int pruned_arms;       /* never alternatives dropped */
    int kept_never;        /* never alternatives kept for a reachable group */
    bool never;            /* Q matches nothing: the floor-only form */
    bool has_g;            /* P carries a `\G` */
} PcrecDeriveReport;

/* [COMPOUND] What a part's compile reports (defined in the driver group). */
typedef struct PcrecPartFacts PcrecPartFacts;
/* [MEASURE-SET] the measurement set a part inherits (defined beside `Job`). */
typedef struct PcrecMeasInherit PcrecMeasInherit;

/* [COMPOUND] THE HARNESS-ONLY OPTIONS (compound.md §A.11, D163 add. 2 item
 * 2): outside `pcrec_options` and outside the caller contract, reached only
 * through `pcrec_harness_compile` by `build/pcrec-harness`. `compound_off`
 * force-declines the whole compound family: the walk runs the complete
 * admission and ships the plain text, stamped "forced-off" exactly where
 * the default build would have shipped a row name. */
/* [MEMFN] R17-b' B1 (r17b_prime.md §1.6 [rev3 B6], §3.1): the second
 * harness lever, `--harness=measures=FILE`: the measurement set the compile
 * hands the memfn kit (mf_art_begin's `mf_measures`, R-MS1) in a test build,
 * until [MEASURE-SET] M0 gives a shipped compile one. Only the kit's trace
 * build's SHADOW reads it before B4 (no routed row reads a set key through
 * B3b), so an artifact under any set is byte-identical to one without: the
 * B2/B3b gates' synthetic-set arms check exactly that. NULL: no set. */
/* [MEMFN] R17-b' B2 (R-MS6, R-22): the third, `--harness=arm-reach`: the
 * memfn kit counts how often each arm of a routed finder decision is ENTERED
 * (mf_reach), in a file-scope array of the artifact under the reserved
 * prefix, `pcrec_harness_reach_<prefix>` (with its row ids and count; the
 * definitions are appended to the artifact's end, mf_reach_table). Off on
 * every shipped compile, so a default artifact is untouched by it. */
/* [KIT-VERIFY] U1 Z2 (kit_proof.md §7, "The harness lever's kit channel"):
 * the fourth, `--harness=kit-proof`, changes no byte: the default build
 * routes `cover` itself. It sets only the KITPROOF trace record's `routed`
 * field, and its callers (tests/kitproof/, site_census.py) still pass it;
 * its retirement is filed under [KIT-VERIFY] (docs/dev/plan.md). */
/* [MEMFN] R-30's fifth, `--harness=pres-window` (the kit's lever restoring
 * the run window beside the whole run), RETIRED at R-38 K38-2 with the
 * two-part run it restored; its bit is gone, never reused. */
/* [MEMFN] R-38 K38-2a: the seventh, `--harness=run-tie-left`, the kit's PROBE
 * lever (mf_lever(art, "run-tie-left")): the kit breaks a pre-check run's
 * decision's ties LEFTMOST on every reader of it (span_runs_sheet.md §2.4
 * C4's reaching regime, §5). Since K38-2 pcrec reads the kit's reply at
 * every reader (no run index of its own to disagree), so the lever compiles
 * every pattern; pcrec's own pick (`req_byte`) stays rightmost. Off on every
 * shipped compile. */
/* [FLAG-DEMOTE] THE INTERNAL DENY KEYS (D195; docs/design/flag_demote_map.md
 * 1.0-1.1). A mechanism whose denial is a TEST-ONLY lever has no bit in the
 * public `pcrec_options.flags` word: its key is the ADDRESS of its
 * `PCREC_XAXIS` row in core/axes.def (`PCREC_XKEY(NAME)`), and a set of
 * such keys is a one-member struct. A pointer cannot be OR-ed into, AND-ed
 * with or passed as a `uint64_t`, and a struct cannot meet the word at all,
 * so an internal key cannot reach a public-bit primitive: the compiler
 * refuses the mix (comparisons and positional-table brace elision only
 * under `make strict`; map rev 2.1 G1/G3). The table is defined ONCE, with
 * external linkage, in src/core/compile.c; the primitives index by the
 * row's `n`, never by address arithmetic (G5). */
/* FLAG-ACCESS-BEGIN (the internal key set; tests/core/flag_access_check.py) */
struct PcrecXAxis {
    unsigned    n;       /* the key's index: `x<n>` */
    const char *name;    /* the axis NAME, `PREMUL_TABLE` */
    const char *macro;   /* `PCREC_XKEY(NAME)`, the listing's deny_macro cell */
    const char *lever;   /* "--harness=no-<axis>", the one home of the spelling */
    int         defst;   /* PCREC_AXIS_DEFAULT_ON/_OFF */
};
typedef const struct PcrecXAxis *PcrecXKey;   /* NULL: no key */
typedef struct { uint32_t xbits; } PcrecXSet; /* a set of internal keys */
enum {
#define PCREC_AXIS(dm, df, fm, ff, defst)
#define PCREC_XAXIS(n, NAME, lever, defst) PCREC_XI_##NAME = (n),
#include "core/axes.def"
    PCREC_XI_UNUSED_
};
enum {
    PCREC_XI_COUNT = 0   /* the row count, by construction */
#define PCREC_AXIS(dm, df, fm, ff, defst)
#define PCREC_XAXIS(n, NAME, lever, defst) + 1
#include "core/axes.def"
};
extern const struct PcrecXAxis pcrec_xaxis_rows[PCREC_XI_COUNT];
/* The key whose lever spelling less `--harness=` is `x` (NULL: none). */
PcrecXKey pcrec_xaxis_by_lever(const char *x);
#define PCREC_XKEY(NAME) (&pcrec_xaxis_rows[PCREC_XI_##NAME])
/* A constant set's one spelling (positional tables are written designated). */
#define PCREC_XBIT(NAME)      (1u << PCREC_XI_##NAME)
#define PCREC_XSET_INIT(NAME) { .xbits = PCREC_XBIT(NAME) }
/* Is key `k` in set `s`? (NULL: no key, never in a set.) */
static inline bool pcrec_xset_has(PcrecXSet s, PcrecXKey k)
{
    return k && ((s.xbits >> k->n) & 1u) != 0;
}
/* Adds key `k` (NULL: nothing) to the set `*s`. */
static inline void pcrec_xset_add(PcrecXSet *s, PcrecXKey k)
{
    if (k) s->xbits |= 1u << k->n;
}
/* The union of two key sets. */
static inline PcrecXSet pcrec_xset_or(PcrecXSet a, PcrecXSet b)
{
    PcrecXSet r = { a.xbits | b.xbits };
    return r;
}
/* Does the set hold any key? */
static inline bool pcrec_xset_any(PcrecXSet s)
{
    return s.xbits != 0;
}
/* Do two sets hold the same keys? (A struct `==` does not compile.) */
static inline bool pcrec_xset_eq(PcrecXSet a, PcrecXSet b)
{
    return a.xbits == b.xbits;
}
/* The set as a plain number, for a trace line's `%#x` only. */
static inline unsigned pcrec_xset_word(PcrecXSet s)
{
    return s.xbits;
}
/* The key of row `n` (NULL past the last row): the listing's walk. */
static inline PcrecXKey pcrec_xkey_at(unsigned n)
{
    return n < (unsigned)PCREC_XI_COUNT ? &pcrec_xaxis_rows[n] : NULL;
}
/* FLAG-ACCESS-END */

struct mf_measures;
typedef struct {
    unsigned compound_off : 1;
    unsigned arm_reach : 1;
    unsigned kit_proof : 1;
    unsigned run_tie_left : 1;
    /* [FIND-MINW] the eighth, `--harness=no-min-width`, the INVERSE lever
     * of a change with no public deny (it only removes work; its risk is a
     * wrong answer): WIDTH's `min-width` row declines, so no search stops
     * at the minimum width and the answer-identity sweep can still produce
     * the form before it. Off on every shipped compile. */
    unsigned no_min_width : 1;
    /* [MEMFN] lane mfind: the eleventh, `--harness=mfind`, the kit's PROBE
     * lever (mf_lever(art, "mfind")): the offset-skip function's one-byte
     * scan takes the kit's INLINE ONE-MEMBER FINDER (its BODY row fn-mfind,
     * the SWAR word; at an art target admitting a level, its mfind-w16 /
     * mfind-w32 helpers) instead of fn-memchr, an unpicked measuring
     * instrument (D197). Off on every shipped compile. */
    unsigned mfind : 1;
    /* [LOOK-LOCATE] RM: `--harness=run-choice`, a trace that changes no byte:
     * the choice of the necessary run (src/facts/facts.c
     * `pf_choose_req_run`) prints `RUNCHOICE` and the name of the row that
     * answered to stderr, once per derivation
     * (the fact is memoised: once per attempt), so a check can ask for each row by
     * name. Off on every shipped compile. */
    unsigned run_choice : 1;
    /* `--harness=first-run-over`: every compile's first run counts as a one-pass
     * run (src/core/compile.c `run_is_one_pass`), so a limit that would end
     * such a run ends it, and the run after it must give the default's
     * artifact to the byte. Prints `FIRSTRUN` lines to stderr. Off on every
     * shipped compile. */
    unsigned first_run_over : 1;
    /* `--harness=scan-choice`: a trace that changes no byte. The scan-choice
     * table (src/opt/scan_choice.c) prints `SCANCHOICE`, the part (`-`: none),
     * `bound` (selection's forecast) or `table` (the fork's answer) and the row
     * wanted, read before a denied row is passed over, to stderr. Off on every
     * shipped compile. */
    unsigned scan_choice : 1;
    /* `--harness=one-pass-caret`: a trace that changes no byte. A pattern with
     * a start anchor on some branches is searched in one pass by default
     * (docs/spec/tuning.md section 2.64); where such a compile did not fit, or
     * lost its match-here machine, the lever prints `FIRSTRUN` lines to stderr
     * that say by what and what became of it. Off on every shipped compile. */
    unsigned one_pass_caret : 1;
    /* [MEMFN] R-45 (r45_reply rev 6 §3 "The head lever"): the twelfth,
     * `--harness=span-head=N`, the kit's VALUED test-only lever
     * (mf_lever(art, "span-head=N")): the span forms' inline head h on the
     * art, so the form cards time every H(h) on one binary and the identity
     * check compares the lever at h* with the rebuilt default. span_head is
     * N + 1 (0: unset, every shipped compile). */
    unsigned span_head;
    /* [RUN-POS-SET] stage 2a: the ninth, `run-pos-sets`, and the tenth,
     * `alt-union-run`, both RETIRED (lanes s2land, r1on) when what they
     * turned on became the default; the tenth's restore is the walk arm
     * `--harness=restore=alt` (src/facts/walk_arms.def). Bits never reused. */
    /* [ENG-TDFA] `--harness=finish-listing`: builds the finish of the
     * pattern's moving groups (src/opt/mark_finish.c) and writes it to standard
     * error as text, or the reason there is none. The artifact is the
     * ordinary one. */
    unsigned finish_listing : 1;
    /* `--harness=state-records`: a check that changes no byte. The one writer of
     * a DFA written as code (src/gen/state_code.c) refuses a customer's record,
     * of a state or of a start, that breaks state_code.h's promises (a byte with
     * two ways, a jump to no place), and prints `STATERECORDS`, the machine's name,
     * the states it wrote, those whose records it checked, and whether the customer
     * says that every byte can come (`every`), to stderr. Off on
     * every shipped compile. */
    unsigned state_records : 1;
    /* [REQ-EMPTYCAT] span_arms E1 (§3.7): the sixth, `--harness=restore=`,
     * the necessary-run walk's RESTORED ARMS (`PCREC_WALK_ARM` bits,
     * src/facts/walk_arms.def), read once at the walk entry into its
     * parameter record. 0 on every shipped compile. */
    unsigned walk_arms;
    /* [CHOICE-TIES] `--harness=scan-ask=READER:yes|no`: that one reader of
     * "what does the scan prove" (src/gen/scan_asks.def) is given this
     * answer, right or wrong. 0 unset, else (reader + 1) * 2 + answer. The
     * artifact may then be WRONG; every shipped compile leaves it 0. */
    unsigned scan_ask;
    const struct mf_measures *measures;
    /* [FLAG-DEMOTE] the AXIS lever, `--harness=no-<axis>` for each
     * `PCREC_XAXIS` row of core/axes.def: the internal keys the caller
     * denies (empty on every shipped compile). */
    PcrecXSet xdeny;
} PcrecHarnessOptions;

/* [CHECKERS] U2e-2 R3 (checkers.md (h)): the lever IDS, one per row of
 * src/core/harness_levers.def (the one declaration of every member above;
 * tests/core/harness_levers_check.py holds the two to each other).
 * LEVER_NONE (0): "no lever", an id no row holds (the switch's own case; the
 * look rows' `lever` column it filled was retired at [CHECKERS] U3 step 4c). */
typedef enum {
    LEVER_NONE = 0,
#define PCREC_LEVER(ID, KIND, SPELLING, FIELD, PARSE) LEVER_##ID,
#include "harness_levers.def"
#undef PCREC_LEVER
} PcrecLeverId;

/* Is lever `id` set in `h` (NULL: no harness, every shipped compile)? A bit
 * row's field is 1, a valued row's field nonzero. The ONE way a compile
 * reads a bit lever (the check's dead-lever arm counts these calls). */
static inline bool pcrec_harness_lever_on(const PcrecHarnessOptions *h,
                                          PcrecLeverId id)
{
    if (!h) return false;
    switch (id) {
    case LEVER_NONE: return false;
#define LEVER_ON_BIT(x)   ((x) != 0)
#define LEVER_ON_VALUE(x) ((x) != 0)
#define LEVER_ON_AXIS(x)  pcrec_xset_any(x)
#define PCREC_LEVER(ID, KIND, SPELLING, FIELD, PARSE) \
    case LEVER_##ID: return LEVER_ON_##KIND(h->FIELD);
#include "harness_levers.def"
#undef PCREC_LEVER
#undef LEVER_ON_AXIS
#undef LEVER_ON_VALUE
#undef LEVER_ON_BIT
    }
    return false;   /* no `default:` (-Wswitch) */
}

/* The lever's RESERVED symbol prefix: the namespace table refuses a user
 * prefix beginning with it, and the archive carries exactly one global
 * under it (the lever fence). Not part of the caller contract. */
#define PCREC_HARNESS_PREFIX "pcrec_harness_"

/* [INLINE-C] 1b ONE NUMBERED CALLOUT'S DECLARATION (inline_c.md §2.2): a
 * numbered callout has no string to carry its attributes, so they arrive
 * from a `.rxt` block's `callout <n> <attr>...` line or the CLI's
 * `--callout N:attr,...`. `attrs` is the comma-separated list, read by the
 * one attribute grammar (`pcrec_callout_attrs`). No library member carries
 * it in v1 ([IFACE-PUSH]). */
typedef struct {
    int         num;      /* 0..255 */
    const char *attrs;    /* "consume,once"; never empty (`pcrec_callout_decl_read`) */
} PcrecCalloutDecl;

/* [INLINE-C] stage 2 ONE `code-header` LINE (inline_c.md §3.3): a `.rxt`
 * head line `code-header <lang> <header>` or the CLI's `--code-header
 * <lang>:<header>`. `header` is AS WRITTEN, quotes or angle brackets
 * included (`"octet.h"`, `<stdint.h>`): pcrec emits it after `#include ` and
 * never opens, resolves or reads the file. No library member carries it in
 * v1 ([IFACE-PUSH]). `line` is the head line's own: a `#line` before the
 * `#include` names it in the emit input's `code_file`, so a missing header is
 * reported at the line that names it (DT-3.3); 0 for `--code-header`. */
typedef struct {
    const char *lang;     /* a registered language tag: "c" */
    const char *header;   /* "octet.h" or <stdint.h>, quotes kept */
    size_t      line;     /* the `code-header` line; 0: none */
    /* [INLINE-C] stage 3 the file whose head writes the line, for its
     * `#line`; NULL: the emit input's `code_file` (the target's own). */
    const char *file;
} PcrecCodeHeader;

/* WHY A COMPILE FAILED: one value, written by the raise that ended the attempt
 * (`Ctx.cause`) and handed to a caller that asks (`PcrecEmitIn.cause`). Every
 * reader switches over it with no `default:`, so a value added here is a
 * warning at each reader until that reader has chosen (K235). */
typedef enum {
    PCREC_CAUSE_NONE,       /* nothing has failed */
    PCREC_CAUSE_DECLINED,   /* this FORM of the pattern is not built: a size or
                             * machine limit, a derivation that does not apply.
                             * The one cause another form may answer: a
                             * compound's part that ends so ends its row */
    PCREC_CAUSE_REFUSED,    /* the pattern or its options are refused, whatever the form */
    PCREC_CAUSE_NOMEM,      /* memory ran out */
    PCREC_CAUSE_INTERNAL,   /* an invariant of the compiler's own did not hold */
    PCREC_CAUSE_UNREAD      /* a file could not be read, but not for want of memory (K234) */
} PcrecCause;

/* Does the pattern a part was split off state a needed byte or run? UNSTATED:
 * this compile is of a whole pattern (or a part compiled by itself), whose own
 * facts answer. */
typedef enum {
    PCREC_WHOLE_NEEDS_UNSTATED = 0,
    PCREC_WHOLE_NEEDS_NOTHING,
    PCREC_WHOLE_NEEDS_SOME
} PcrecWholeNeeds;

typedef struct {
    const PcrecEntryReq *req;     /* NULL: the default request */
    /* PART MODE (compound.md §A.5): non-NULL renders the artifact as the part
     * `<prefix>__<role>` of a compound -- no shared blocks (the ABI block,
     * its includes, the feature macros). NULL: an ordinary artifact. */
    const char *part_role;
    /* [ENTRY-TABLE] E1 the part's row in the SHELL's entry table
     * (`PCREC_ENTRY_COMP_A`/`_B`), which names its part-layout mark: the
     * shell lays the part out (src/gen/part_layout.c). Read only in part
     * mode, and only when `unrendered` (a spliced part). */
    PcrecEntry part_entry;
    /* THE BOUND (PCREC_PB_*), read by the BOUND slot on ANY artifact, part
     * or not (`pcrec_emit_one_attempt`); UNSTATED and NONE leave the
     * pattern's own BOUND. */
    PcrecEmitBound bound;
    /* THE DERIVATION (compound.md §B.1): a tree rewrite the driver runs after
     * the composer, the hook list's second entry; NULL none. Its report, if
     * the caller wants one, goes to `derive_report`. */
    PcrecComposeFn derive;
    PcrecDeriveReport *derive_report;
    /* [COMPOUND] the text is SPLICED into another compile's text, which
     * validates and renders the prefix itself: this compile keeps the
     * placeholder (K79 holds across the whole compound). */
    bool unrendered;
    /* [COMPOUND] the part's facts, written at success (NULL: not wanted). */
    PcrecPartFacts *facts;
    /* [COMPOUND] the harness lever (NULL on every shipped path). */
    const PcrecHarnessOptions *harness;
    /* [MEASURE-SET]/[K113] a compound PART's measurement set and analysis
     * chain/object, the walking attempt's own (non-NULL exactly on a walk's
     * part compile): the part takes them and resolves none of its own. */
    const PcrecMeasInherit *meas;
    /* [COMPOUND] out (the unit drive's decline controls, compound.md §E.4):
     * the last walk's verdict, the first failing conjunct's id or "admit";
     * untouched where no walk ran (NULL: not wanted). */
    const char **comp_verdict;
    /* [EMIT-ENTRIES] out (E0's rank fixture, compound_entries.md §3.6): the
     * shipped attempt's edge relation as `entry_rows[]` derives it for the
     * stated shape, `edge_rank[from][to]` = the edge's PcrecEdgeRank + 1, and
     * 0 where the shape has no such edge (NULL: not wanted). */
    unsigned char (*edge_rank)[PCREC_ENTRY_N];
    /* [INLINE-C] 1b the numbered callouts' declarations (NULL/0: none), read
     * by `pcrec_callout_sites` (src/opt/callout.c). */
    const PcrecCalloutDecl *callout_decls;
    int                     ncallout_decls;
    /* [INLINE-C] stage 2 WHERE THE PATTERN'S CODE CAME FROM, for each code
     * segment's `#line` (inline_c.md §3.1, §3.4): `code_file` is the source
     * AS WRITTEN (a FILE operand, or "<command line>" for `--pattern`; NULL
     * reads "<pattern>"), `code_line` the 1-based line of the pattern's
     * first byte (0 reads 1), `code_col` the 1-based column of that byte on
     * its line, or 0 when the text before it on the line is not plain ASCII
     * without a TAB (then no segment is padded to a column), and `code_esc`
     * true when the pattern was DECODED from one escaped source line
     * (`pattern-esc`, `--pattern-esc`), so every decoded line maps to
     * `code_line` and no column is padded. */
    const char             *code_file;
    size_t                  code_line;
    size_t                  code_col;
    bool                    code_esc;
    /* [INLINE-C] stage 3 WHETHER THE PATTERN'S CODE IS LOCAL (inline_c.md
     * §5.2, §5.4): `code_origin` NULL means the pattern is the invoker's own
     * (a FILE operand's target, `--pattern`, a library caller's string);
     * otherwise it is the REAL path of the file the pattern was reached in
     * (`--include-block`), judged against `code_reach`, the graph of the
     * lines that reach it from the local file. */
    const struct RxtReach  *code_reach;
    const char             *code_origin;
    /* [INLINE-C] stage 3 a REVIEW compile (`--list-callouts`, §5.6): the
     * code port records a segment's refused character and its trust
     * verdict on the node instead of refusing, so a reviewer reads code
     * before trusting it. Set by the listing entry alone; its C is
     * discarded. */
    bool                    code_review;
    /* [INLINE-C] stage 2 the `code-header` lines (NULL/0: none), emitted
     * after the matcher in the order written, a repeated text once. */
    const PcrecCodeHeader  *code_headers;
    int                     ncode_headers;
    /* [FLAG-DEMOTE] a compound PART's carried internal denials: the shell
     * attempt's effective key set (the size-cap ladder's writes among
     * them), OR-ed into the part's own (map 1.3 item 4). Empty elsewhere. */
    PcrecXSet               xdeny;
    /* a compound PART's: the enclosing run denies the one-pass search, so the
     * part's runs do (`Ctx.one_pass_denied`). False elsewhere. */
    bool                    one_pass_denied;
    /* a compound PART's: where its compile puts what it says of the artifact,
     * for the enclosing run to print or drop (`Ctx.says`). NULL elsewhere. */
    char                  **says;
    /* a compound PART's, set by the walk: the WHOLE pattern's needed byte or
     * run, whose test stands in front of the search the split would replace
     * (`rev_end_drops_test`). A part's own needed byte says nothing of that. */
    PcrecWholeNeeds         whole_needs;
    /* written with why this compile failed, for a caller that reads a failure
     * as an answer; to be read only where it returned nonzero (NULL: not asked). */
    PcrecCause             *cause;
} PcrecEmitIn;

/* ---- arena allocator (all AST/IR memory; freed wholesale) ---- */

typedef struct ABlock {
    struct ABlock *next;
    size_t used, cap;
    char mem[];
} ABlock;

/* [ARENA-SCOPES] an entry record of an arena's REGISTRY (arena.c). */
typedef struct LEnt LEnt;
typedef struct ArenaLand ArenaLand;   /* arena.c */

/* Two kinds and a scope's child ([ARENA-SCOPES] D-10). A Ctx's own (`cx` set,
 * freed by its teardown). Ctx-bound and freed by hand (`DfaMemo.arena`: `.cx`
 * re-pointed per attempt, freed by `compile_driver`'s hand calls). Detached
 * (`cx` NULL, freed by its owner, and allocated from only inside a
 * `pcrec_arena_run` over it: K226). A scope's child (`child`
 * set, an ARENA entry: freed at its scope's close, or by its parent's
 * teardown; no scope opens on it): clskit's and `uprops_produce`'s scratch.
 * `top`/`open`/`gen` are the registry (`pcrec_scope_open`), written and read
 * by arena.c only; `child` is set only by `pcrec_scope_arena`. Every field's
 * zero is valid, so a zeroed or `{ .cx = cx }` Arena is an empty one. */
typedef struct {
    ABlock  *head; Ctx *cx;
    LEnt    *top;   /* the registry, newest first; the holds at the bottom */
    LEnt    *open;  /* the innermost open scope's MARK; NULL when none is open */
    uint64_t gen;   /* the last scope stamp issued on this arena (L1) */
    bool     child; /* a scope's child arena: no scope opens on it (L5) */
    ArenaLand *land; /* the innermost `pcrec_arena_run` over it, or NULL */
    /* WHY that run last came back false: ENOMEM and NULL for a failed
     * allocation, else what `pcrec_arena_lose` was given. */
    int         why;
    const char *said;
} Arena;

void *pcrec_arena_alloc(Arena *a, size_t sz);   /* zeroed, 16-aligned; never NULL */
/* Runs `body(ud)` with a LANDING on `a`: true when it returned, false when an
 * allocation on `a` failed inside it, with every scope opened since closed and
 * `a` still the caller's to free. The owner of an arena no compile owns
 * allocates from it only in here, and turns false into its own refusal
 * (K226). A caller that holds something `a` does not own (a parsed source, a
 * heap block) runs its allocations in here too, whoever owns `a`: on false it
 * frees what it holds and passes the failure on with `pcrec_arena_nomem`.
 * Whatever `body` holds that `a` does not is reachable from `ud`, or it leaks.
 * `body` does not leave by any other jump, but for a refusal through the
 * compile that owns `a`: its frame restores the landing (frame.c), and what
 * the caller holds must then be the compile's. */
bool  pcrec_arena_run(Arena *a, void (*body)(void *ud), void *ud);
/* What a failed allocation on `a` does: to its innermost landing, else its
 * compile's out-of-memory refusal. */
void  pcrec_arena_nomem(const Arena *a) __attribute__((noreturn));
/* The same exit for a failure that is not `a`'s own but that its user must
 * not read as an answer: a file that could not be read for `why` (an
 * `errno`). `said` names the file and the reason, or is NULL; the landing
 * finds both in `a->why` and `a->said`, so a caller with one gives `a`'s own
 * text. */
void  pcrec_arena_lose(Arena *a, int why, const char *said) __attribute__((noreturn));
/* Releases the registry (open scopes, their entries, the holds), then the
 * blocks: the arena's one teardown. */
void  pcrec_arena_free(Arena *a);
/* The arena's top as a mark (its newest block and that block's fill), and
 * the release of every byte allocated since one: the recovery frame's
 * `arena-top` row (src/core/frame.c, a DECLINE landing), and a declined island
 * analysis (`vm_isl_build`, src/gen/emit_vm.c). */
void  pcrec_arena_top(Arena *a, ABlock **blk, size_t *used);
/* True in the POISON variant (`-DPCREC_ARENA_POISON`, `make asan`'s trees):
 * a mark fills the newest block, so a release FREES every byte allocated
 * since the mark instead of cutting it back for reuse (arena.c). */
extern const bool pcrec_arena_poison;
void  pcrec_arena_release_to(Arena *a, ABlock *blk, size_t used);

/* A string-keyed index, arena-owned: a key's bytes (borrowed, not
 * NUL-terminated) to one `size_t`. Open addressing over folded FNV-1a, at most half
 * full, so `get` and `add` cost O(key length) expected. Zero-initialised is
 * empty. Defined in src/parse/rxt_source.c. */
typedef struct { const char *key; size_t len, val; } PcrecNameSlot;
typedef struct { PcrecNameSlot *slot; size_t cap, n; } PcrecNames;
/* The value under `key`, or SIZE_MAX; `probes`, when not NULL, gains the
 * number of slots inspected (the composer's work record). */
size_t pcrec_names_get(const PcrecNames *m, const char *key, size_t len,
                       size_t *probes);
/* Inserts `val` unless `key` is present; returns the value now stored. */
size_t pcrec_names_add(Arena *a, PcrecNames *m, const char *key, size_t len,
                       size_t val);

/* A map from a 64-bit key to a pointer, arena-owned: open addressing, at most
 * half full. The caller decides what one key stands for. Zero-initialised is
 * empty. Defined in src/core/keymap.c. */
typedef struct { uint64_t key; void *v; } PcrecKeyCell;
typedef struct {
    PcrecKeyCell *t;
    size_t        n, cap;
    long long     probes;   /* cells inspected (PCREC_WALK_TRACE) */
} PcrecKeyMap;
/* The value cell of `key` in `m`, added with a NULL value when new (and then
 * to be filled by the caller). Valid until the next call. */
void **pcrec_keymap_at(Arena *ar, PcrecKeyMap *m, uint64_t key);
/* The value under `key`, or NULL. */
void *pcrec_keymap_get(PcrecKeyMap *m, uint64_t key);


/* ---- the C-stack rule for a recursive walk ([DD-10]) ----
 *
 * Marks a helper whose large locals must stay in ITS OWN frame rather than be
 * inlined into a recursive caller's. A walk bounded by the pattern's nesting
 * pays its frame once per level, up to `PCREC_MAX_GROUP_DEPTH` times on one
 * stack (docs/spec/limits.md §3.10 states the resulting budget), so a scratch
 * array or a by-value analysis struct that is dead before the walk recurses
 * belongs in a callee marked this way. The mark has a SECOND use, on the
 * recursive arm itself: a dispatcher that switches over every node kind and
 * recurses (`vm_emit_node`, `vm_cost`) would otherwise inline its arms and
 * pay the UNION of their locals at every level, so each recursive arm is
 * marked and the dispatcher keeps only the frames on a level's own path
 * (K146; precedent `rb_look_item`, src/facts/req.c). Mark an arm for either
 * reason, and say which in its header. `tests/thread/run_compile_stack.sh`
 * measures the result; nothing checks the marking itself. */
#define PCREC_OWN_FRAME __attribute__((noinline))

/* Loops over the elements of a left-nested `kind` spine (`A_CAT` or `A_ALT`)
 * rooted at `root`, with `e` naming each in turn: every spine node's right
 * child from the top down, then the head below the last node, so the order is
 * right to left in pattern text. A spine is as long as the pattern, not as
 * deep as its nesting, so a walk iterates it here and recurses only into the
 * elements ([DD-10]; coding_guide.md §2.4). A `root` of another kind is one
 * element. `break` and `return` leave the loop as usual. Its array form is
 * `pcrec_spine_flatten`/`pcrec_spine_build` (declared with `pcrec_ast_node`). */
#define PCREC_SPINE_EACH(e, root, kind)                                        \
    for (const Ast *e##_at_ = (root), *e;                                       \
         e##_at_ && (e = e##_at_->k == (kind) ? e##_at_->r : e##_at_, 1);       \
         e##_at_ = e##_at_->k == (kind) ? e##_at_->l : NULL)

/* THE FIRST-ROW WALKER (architecture.md's register row 19): which row of the
 * array `tab` a declared FIRST-MATCH table answers, `test` being asked with
 * `row` naming the row under test (a pointer to it). `test` runs at most once
 * per row, in table order, and stops at the first row it holds for, so a test
 * that fills an out-parameter leaves it filled for the row returned. A new
 * first-match table is walked by one of the two spellings below, never by a
 * hand-written loop; the older hand walkers that remain move onto them as
 * ride-alongs (row 19 lists them). They differ in the FALLBACK POLICY, what
 * the walk answers when no row holds:
 *
 *   PCREC_FIRST_ROW          LAST-ROW-UNTESTED: the table's last row, taken
 *                            without asking it. So the last row must always
 *                            apply (no deny, a test that is always true or
 *                            NULL); tests/core/first_row_check.py holds
 *                            every table walked this way to that.
 *   PCREC_FIRST_ROW_OR_NONE  NONE: every row is tested, the last too, and the
 *                            answer is NULL when none holds; the caller takes
 *                            its own default there.
 *
 * An all-rows (COMBINING) walk is another shape (src/facts/req.c's
 * `RB_ROW_EACH`). `tab` must be an array, not a pointer. */
#define PCREC_NROWS(tab) (sizeof (tab) / sizeof (tab)[0])
/* The walk both spellings share: the index of the first of `tab`'s first
 * `ntest` rows for which `test` holds, `ntest` when none does. */
#define PCREC_ROW_INDEX_(tab, row, test, ntest)                                \
    ({  size_t pfr_i_ = 0;                                                      \
        for (; pfr_i_ < (ntest); pfr_i_++) {                                    \
            __typeof__(&(tab)[0]) row = &(tab)[pfr_i_];                         \
            if (test) break;                                                    \
        }                                                                       \
        pfr_i_; })
#define PCREC_FIRST_ROW(tab, row, test)                                        \
    (&(tab)[PCREC_ROW_INDEX_(tab, row, test, PCREC_NROWS(tab) - 1)])
#define PCREC_FIRST_ROW_OR_NONE(tab, row, test)                                \
    ({  const size_t pfr_n_ = PCREC_ROW_INDEX_(tab, row, test, PCREC_NROWS(tab)); \
        pfr_n_ < PCREC_NROWS(tab) ? &(tab)[pfr_n_] : NULL; })

/* ---- growable string buffer (codegen output) ---- */

/* `cx` is the owning compile, or NULL — and unlike Arena, NULL is a REAL case
 * here: src/dump/syntax_dump.c builds `--features`/syntax-query text in bare
 * `StrBuf sb = {0}` locals that belong to no compile. An allocation failure in
 * such a DETACHED buffer is STICKY (`oom`, K99): the appends after it write
 * nothing and `pcrec_sb_take` returns NULL, so its owner tests the taken text
 * and nothing before it, and never ends the caller's process. A text built
 * from another buffer's carries the failure along (`pcrec_sb_splice`,
 * `pcrec_sb_carry_oom`); a buffer read without a take is asked for its `oom`. */
/* [EMIT-VERB] (D112, D108) THE COMMENT GATE'S THREE FIELDS — the RENDER-time
 * decision `-fno-comments` is. The walk still emits every comment EVENT it
 * always did (the emitters are unchanged in what they SAY); this buffer
 * decides whether the text reaches the artifact, which is D108's data-in /
 * text-out seam read in the one direction a verbosity axis needs.
 *
 * `cmt_drop` is the POLICY, resolved once per compile from
 * `pcrec_axis_on(flags, PCREC_NO_COMMENTS, PCREC_FORCE_COMMENTS)` and set on
 * the artifact's buffers only — never on `irsb` (the `--emit-ir` listing is a
 * debug surface, not emitted C) and never on a dump's bare `StrBuf sb = {0}`,
 * which is why the field defaults to false and there is no global.
 *
 * `cmt_depth`/`cmt_mute_depth` are the region stack, and they are two plain
 * counters rather than a bit stack because the invariant is exactly
 * expressible that way: muting starts at the depth of the first NON-ESSENTIAL
 * region and ends when THAT depth closes, so nesting in either order is
 * correct with no bound on depth. An ESSENTIAL region nested inside a
 * NON-ESSENTIAL one stays muted, which is the only possible answer — its
 * enclosing `/` `*` is not being written either. */
/* [ART-SIZE] (D84) the size caps' breakdown of emitted C text: TOTAL bytes
 * including newlines, PROSE bytes (both comment styles) and TABLE bytes (an
 * open `static const ...[N] = {` initializer to its closing brace). Measured
 * by `pcrec_emit_size_measure`, read by the caps through
 * `pcrec_sb_size_decide`. */
typedef struct { size_t total, prose, tables; } PcrecEmitSize;

/* [K155] `ar`: where the bytes live. NULL is the heap (realloc'd, freed by
 * pcrec_sb_free or taken): the Job's own buffers, which job_cleanup frees on
 * every exit, and the buffers outside a compile. Non-NULL is a SCRATCH
 * builder (`pcrec_sb_scratch`): every growth is a fresh arena block, the old
 * one is left for the arena, and pcrec_sb_free only forgets the pointer. A
 * builder live across anything that can reach `pcrec_ctx_fail` or
 * `pcrec_ctx_nomem` is a scratch one (src/core/NOTES.md), so a refused
 * compile's longjmp strands nothing: the arena it lives in is freed by
 * job_cleanup. `tests/core/scratch_builder_check.py` holds the line; its
 * allowlist names the heap builders still waiting on [ARENA-SCOPES]. */
typedef struct {
    char *p; size_t len, cap; Ctx *cx;
    Arena *ar;
    bool     oom;   /* K99: a detached buffer's sticky allocation failure */
    bool     cmt_drop;
    unsigned cmt_depth;
    unsigned cmt_mute_depth;   /* 0 = not muted; else the muting region's depth */
    /* [EMIT-VERB] THE BYTES A MUTED REGION DISCARDED, and the reason this
     * field exists is a MEASURED defect rather than symmetry. `emit_vm.c`'s
     * entry-shape AUTO rung compares `job->vmsb.len` — RAW emitted source
     * bytes, comments included — against `VM_INLINE_CHAIN_MAX_BYTES`, so a
     * comment-free program is SMALLER and five of the corpus's 3,517
     * compiling artifacts crossed the 4,096-byte knee under `-fno-comments`,
     * taking rung `forward` where the default takes `plain`. That is emitted
     * CODE moving over a comment switch, which is the one thing this axis
     * promises never to do.
     *
     * So every LENGTH-BASED DECISION reads `pcrec_sb_len_uncut` instead: the
     * length the buffer WOULD have had with comments on. The gate is then
     * size-neutral by construction rather than by a threshold's luck, and
     * the separate question — whether a size term should price comment bytes
     * at all — stays open with its own measurement instead of being answered
     * as a side effect (D77). */
    size_t   cmt_dropped;
    /* [MEMFN] RQ-3 (D155 item 9 + addendum 2; docs/design/memfn/
     * integration.md §R4.9.2.4) THE GUARDED-BYTES RECORD, the SIMD mirror of
     * `cmt_dropped`. The kit brackets every byte it writes under a CPU-level
     * guard (`simd_open`/`simd_close` on its sink, pcrec_sb_simd_open/
     * _close here). SIMD-on text is the SIMD-off text with whole lines
     * INSERTED, which the subtraction of the bracketed bytes accounts for,
     * and a few pieces REPLACED, which `simd_instead` below accounts for;
     * the two together give the SIMD-off length. So every length DECISION reads the buffer through
     * `pcrec_sb_len_decide`/`pcrec_sb_size_decide`, never `len` and never
     * `pcrec_sb_len_uncut`, and `-fmemfn-simd` can move no rung, no ladder
     * step, no cap and no stamp value. `simd_guarded` counts UNCUT bytes
     * (written plus comment-muted, `pcrec_sb_len_uncut`'s unit) so the
     * subtraction is exact under `-fno-comments` too; `simd_size` is the
     * WRITTEN bracketed text's breakdown, the caps' unit. `simd_at`/
     * `simd_at_uncut` are the open bracket's start (text offset, uncut
     * length) while `simd_open` is true. Brackets never nest.
     *
     * `simd_instead` (K264) is THE REPLACED PIECES' record: text that stands
     * in for SIMD-off text of another length counts as THAT text. Each piece
     * adds the SIMD-off bytes it stands for, less its own where no bracket
     * already took them out (signed: a piece may be the longer one). Three
     * writers, `pcrec_sb_simd_close_as` (a bracketed piece),
     * `pcrec_sb_count_as` (any other written piece) and
     * `pcrec_sb_count_moved` (text moved into a bracket); CODE bytes only, so
     * it corrects the caps' total and never prose or tables. The stamped guarded count does
     * not read it: that is what was written, not what it stands for. */
    ptrdiff_t     simd_instead;
    bool          simd_open;
    size_t        simd_at, simd_at_uncut;
    size_t        simd_guarded;
    PcrecEmitSize simd_size;
    /* [ENTRY-TABLE] E1 (compound_entries.md §3.0 I5) THE PART-LAYOUT MARKS'
     * BYTES: every byte a part-layout mark wrote (`pcrec_sb_layout_mark`),
     * which the layout render replaces after every length decision. The
     * decision views subtract it, so no rung, ladder step, cap or stamp can
     * read layout text. Marks are code bytes, never inside a comment, a
     * table or a SIMD bracket, so the subtraction is exact. */
    size_t        layout_bytes;
    /* [FINDALL-NEXT] I1 (findall_iter.md §6.4) THE SCAFFOLD RECORD, the same
     * subtraction for a second reason: the find-all iterator's fixed text
     * (the shared block's `rx_iter`, `<prefix>_next` and its static steps,
     * the residuals' forwarders and the search entry's prologue wrapper) is
     * emitted inside a SCAFFOLD bracket, so no length decision -- an entry
     * knee, a size term, a cap or its quoted figure -- reads it. Not a SIMD
     * byte: it is never stamped. Same unit and rules as the SIMD record;
     * the two brackets never nest in each other. */
    bool          scaf_open;
    size_t        scaf_at, scaf_at_uncut;
    size_t        scaf_guarded;
    PcrecEmitSize scaf_size;
} StrBuf;

/* The rows a listing hook writes (`PcrecFactsHook`), a buffer a section, on the
 * heap. The caller of `pcrec_compile_driver` owns the one it passes and frees
 * it; a successful compile appends the shipped artifact's rows to it, a failed
 * one nothing. */
enum { PCREC_LISTING_SECTIONS = 6 };
struct PcrecListing {
    StrBuf      sec[PCREC_LISTING_SECTIONS];
    const void *ud;     /* the hook's own input, set by the caller */
};

/* [K155] A SCRATCH builder over arena `a` (see StrBuf.ar): the one
 * constructor for a StrBuf that is not the Job's and lives inside a compile.
 * Its text (`p`) is arena-owned and stays valid until the arena is freed, so
 * a finished scratch text needs no copy to outlive the function that built
 * it. Diagnoses through `a->cx` as the heap form does through `.cx`. */
static inline StrBuf pcrec_sb_scratch(Arena *a)
{
    return (StrBuf){ .cx = a->cx, .ar = a };
}

/* [ARENA-SCOPES] SCOPED LIFETIMES (docs/design/arena_scopes.md). A SCOPE is
 * a mark in an arena's registry; what a scope owns (a heap block, a heap
 * StrBuf, a child arena) is released at its close, newest first, or by the
 * arena's teardown when a refusal longjmps past it, so nothing strands. The
 * handle is the client's, by value, and never escapes its function (L4).
 * Rules, each checked: scopes on one arena close innermost first and once
 * (every handle-taking call checks the handle against the innermost open
 * mark and its generation stamp, L1); every scope a function opens it closes
 * on every RETURN (L2; a successful attempt ends with none open); allocating
 * into an outer level, the attempt arena's blocks included, is legal (L3);
 * no scope opens on a child arena (L5). A violation is an internal-error
 * refusal (an abort on a detached arena). */
typedef struct { Arena *a; LEnt *mark; uint64_t gen; } Scope;
Scope   pcrec_scope_open(Arena *a);
void    pcrec_scope_close(Scope *s);
void   *pcrec_scope_malloc(Scope *s, size_t n);          /* a HEAP entry */
void   *pcrec_scope_calloc(Scope *s, size_t n, size_t sz);
/* Releases one HEAP entry of the INNERMOST scope early (L6). */
void    pcrec_scope_free(Scope *s, void *p);
/* A zeroed heap StrBuf (`.cx` = the arena's) freed at the close. */
StrBuf *pcrec_scope_sb(Scope *s);
/* A zeroed child arena (`.cx` = the arena's; no block until first use)
 * freed at the close. */
Arena  *pcrec_scope_arena(Scope *s);
/* Closes every scope of `a` opened above `mark` (an earlier value of
 * `a->open`; NULL = every open scope), innermost first: the recovery
 * frame's scope row (`pcrec_frame_land`, src/core/frame.c). A `mark` that is
 * not on the open chain is an internal error. */
void    pcrec_scope_unwind_to(Arena *a, const LEnt *mark);
/* L2 at a successful attempt's end: an open scope is an internal error. */
void    pcrec_scope_check_closed(Arena *a);
/* READ-ONLY, for tests/core/alloc_check.c's W7 only: is a scope open on `a`. */
bool    pcrec_arena_open_p(const Arena *a);
/* A HEAP slot (holding NULL) that lives, and is freed, with the arena: a
 * heap result a callee returns is stored into it the moment it exists, so no
 * refusal can fall between its birth and its owner. Taken before the result
 * exists (the one step that can fail); refused while a scope is open (L7). */
void  **pcrec_arena_hold(Arena *a);
/* The one error-channel read: every refusal or nomem made through an
 * Arena's or a StrBuf's `.cx` in arena.c and sb.c takes its Ctx from it, and
 * every allocating entry that holds a channel calls it unconditionally
 * (`pcrec_arena_alloc`, `rec_take`, `sb_grow` past its capacity return,
 * `pcrec_sb_take`, `pcrec_sb_render_prefix`), so a use through a LENT Ctx is
 * counted whether or not it fails (D-7; the scanner's scope). NULL (a
 * detached arena) is legal and counts nothing. The count covers ALLOCATING
 * uses only (it is read after the part returns; a refusal longjmps first):
 * the refusal-only half is covered by the scanner's seam rule "seam types
 * carry no outer channel". The `sb->cx` refusals in vm_stmt.c and enc.c read
 * the Ctx directly: outside the count. */
Ctx    *pcrec_err_chan(Ctx *cx);
/* [K163] THE LENT PAIR (D-7), called by compound.c `walk_part` only, around
 * a nested part compile: while lent, `pcrec_err_chan` counts each use of
 * `cx`'s channel (counted, never failed); `pcrec_ctx_unlend` ends the window
 * and returns the count, which the caller refuses at its own point when
 * nonzero. Neither allocates. */
void     pcrec_ctx_lend(Ctx *cx);
unsigned pcrec_ctx_unlend(Ctx *cx);
/* READ-ONLY, for tests/core/alloc_check.c's W7 only: is `cx` lent (NULL: no). */
bool     pcrec_ctx_lent_p(const Ctx *cx);

/* The two comment CLASSES, decided at the emission site (D112 item 2).
 * ESSENTIAL is provenance and the embedder's contract — what the file IS and
 * what it MATCHES — and is emitted under every setting. NON-ESSENTIAL is
 * everything else ("most all"), and is the SEAM a future levels axis would
 * subdivide; levels would never touch ESSENTIAL, and nobody builds them until
 * a need is measured (D77). */
typedef enum { PCREC_CMT_ESSENTIAL = 0, PCREC_CMT_NONESSENTIAL = 1 } PcrecCmtClass;

/* Set the buffer's comment POLICY. Called once per artifact buffer; a buffer
 * nobody calls it on emits every comment, which is what every non-artifact
 * StrBuf in this tree wants. */
void pcrec_sb_comments(StrBuf *sb, bool on);

/* Open / close a comment REGION. Every byte appended between them is comment
 * text, and a NON-ESSENTIAL region's bytes are discarded when the policy says
 * so. Balanced, nestable, and cheap enough to wrap a single trailing comment.
 * The gate sits in `pcrec_sb_putc`/`pcrec_sb_puts`/`pcrec_sb_vprintf` — the three primitives
 * every other append in this file is built on — so it cannot be bypassed by a
 * helper, present or future. */
void pcrec_sb_cmt_open(StrBuf *sb, PcrecCmtClass klass);
void pcrec_sb_cmt_close(StrBuf *sb);

/* The length this buffer would have had with comments ON — `len` plus every
 * byte a muted region discarded. THE ONE READER RULE: any decision or stamp
 * that compares an emitted LENGTH against a threshold uses this, never `len`,
 * so the comment axis cannot move it. `len` stays the truth about what was
 * written and is what `pcrec_sb_take`, the caps' own comment-excluded scan and
 * every consumer of the finished text read. */
size_t pcrec_sb_len_uncut(const StrBuf *sb);

/* [MEMFN] RQ-3 the SIMD bracket (see StrBuf.simd_guarded). `open` and `close`
 * bound one CPU-guarded region; each sits at a line boundary, brackets never
 * nest, and a violation is an internal-error refusal. `splice` appends one
 * finished buffer to another WITH its guarded record, the one way a
 * scratch buffer holding kit text reaches the artifact. */
void pcrec_sb_simd_open(StrBuf *sb);
void pcrec_sb_simd_close(StrBuf *sb);
/* K264 THE REPLACED PIECE (StrBuf.simd_instead), "this text stands in for
 * that one; count that one": `simd_close_as` closes a bracket whose text
 * stands for `off` SIMD-off code bytes (a plain close stands for none), and
 * `count_as` makes the unbracketed code bytes written since `at` (a
 * `pcrec_sb_len_uncut` taken before them) count as `off` bytes;
 * `count_moved` counts `off` SIMD-off code bytes that left their place for a
 * bracket elsewhere (a header line moved ahead of the region), so no written
 * text stands for them where they were. Every piece pcrec can see whose
 * SIMD-on text differs from its SIMD-off text goes through one of the three;
 * one piece of the kit's does not yet (K264). */
void pcrec_sb_simd_close_as(StrBuf *sb, size_t off);
void pcrec_sb_count_as(StrBuf *sb, size_t at, size_t off);
void pcrec_sb_count_moved(StrBuf *sb, size_t off);
void pcrec_sb_splice(StrBuf *dst, const StrBuf *src);
/* [FINDALL-NEXT] the SCAFFOLD bracket (StrBuf.scaf_guarded): the same rules
 * as the SIMD bracket (line boundaries, no nesting, never inside a SIMD
 * bracket), its bytes subtracted by both decision views and never stamped. */
void pcrec_sb_scaffold_open(StrBuf *sb);
void pcrec_sb_scaffold_close(StrBuf *sb);
void pcrec_sb_scaffold_putc(StrBuf *sb, char ch);

/* THE DECISION VIEW, and THE ONE READER RULE that supersedes the one above:
 * any decision or stamp that compares an emitted LENGTH against a threshold
 * reads `pcrec_sb_len_decide` (= `pcrec_sb_len_uncut` minus the guarded
 * bytes, an open bracket's included, each replaced piece counted as the
 * SIMD-off text it stands for), and the size caps, which classify the
 * text, read `pcrec_sb_size_decide` (the text's measure minus the guarded
 * text's). Both read the ONE record, so neither the comment axis nor the
 * SIMD switch can move a decision. */
size_t        pcrec_sb_len_decide(const StrBuf *sb);
PcrecEmitSize pcrec_sb_size_decide(const StrBuf *sb);
/* [ENTRY-TABLE] E1 (compound_entries.md §3.0 I5): appends a PART-LAYOUT
 * MARK -- the placeholder lead byte, `L`, and two hex digits of `id` (a
 * PcrecEntry; `PCREC_ENTRY_N` is the stamp lines' mark), plus a newline when
 * `line` -- and counts its bytes in `layout_bytes`, which both decision views
 * subtract: no length decision reads layout text. Refused inside a SIMD
 * bracket. */
void          pcrec_sb_layout_mark(StrBuf *sb, unsigned id, bool line);

/* [ART-SIZE] the caps' text measure (moved from compile.c for RQ-3, so the
 * bracket can measure its own text in the base tier). `open_out`, when
 * non-NULL, is set when the text ends inside a comment or a table. */
PcrecEmitSize pcrec_emit_size_measure(const char *src, size_t len, bool *open_out);

/* [FLAG-ACCESS] THE OPTION WORD'S ONE READ SITE. Every question put to
 * `pcrec_options.flags` -- "is this bit set", "which of these bits are set",
 * "the word without these bits" -- goes through the four functions below and
 * nowhere else; the representation (today one `uint64_t`, each key a
 * `PCREC_BIT(n)` of `lib/pcrec.h`) is therefore named HERE and in the
 * `PCREC_*` key macros only. Two words, a bitset or a separate deny set is a
 * change to this block (plus the key macros' encoding), not to the ~60 sites
 * that ask. `make test-flagaccess` refuses a raw `flags & PCREC_X` read
 * anywhere else under src/ and cli/.
 *
 * A KEY is a `lib/pcrec.h` option macro (or an OR of them, or a table's
 * `deny` column, which is the same value) -- the axis rows of
 * `src/core/axes.def` name exactly these tokens, and compile.c's
 * static asserts check that each is a single bit, so the accessor's "any of"
 * reading is only ever exercised on a multi-bit key by a caller that wrote
 * the OR. Writes (`|=`, `&= ~`) are the CLI's and the compiler's own
 * construction of the word and are NOT behind this block.
 *
 *   pcrec_flags_has      any bit of `key` set in the word `flags`
 *   pcrec_opt_has        the same, on an options struct
 *   pcrec_flags_masked   the subset of `flags` selected by `key`
 *   pcrec_flags_without  `flags` with `key` cleared */
/* FLAG-ACCESS-BEGIN (tests/core/flag_access_check.py exempts this block only) */
static inline bool pcrec_flags_has(uint64_t flags, uint64_t key)
{
    return (flags & key) != 0;
}
static inline bool pcrec_opt_has(const pcrec_options *opt, uint64_t key)
{
    return pcrec_flags_has(opt->flags, key);
}
static inline uint64_t pcrec_flags_masked(uint64_t flags, uint64_t key)
{
    return flags & key;
}
static inline uint64_t pcrec_flags_without(uint64_t flags, uint64_t key)
{
    return flags & ~key;
}
/* [FLAG-DEMOTE] F18 (map 2): EVERY PUBLIC KEY of lib/pcrec.h, OR-ed. The
 * driver masks the caller's word with it at intake, so a FREED bit an old
 * caller still sets is ignored and never echoed in `rx_info.flags`.
 * tests/core/flag_access_check.py holds its operands equal to the key set
 * it parses from lib/pcrec.h (two writings, compared). */
#define PCREC_FLAGS_KNOWN \
    (PCREC_CASELESS | PCREC_EMIT_MAIN | PCREC_NO_CAPTURES | PCREC_TRACE | \
     PCREC_NO_PREFILTER | PCREC_FORCE_PREFILTER | \
     PCREC_NO_ALTCLS_MERGE | PCREC_NO_ALTCLS_FACTOR | \
     PCREC_NO_SPLICE_CALLS | \
     PCREC_NO_TIERED_ENTRY | PCREC_NO_OFFSET_SKIP | \
     PCREC_NO_SIZE_TERM | PCREC_NO_PREFILTER_COLLAPSE | \
     PCREC_FORCE_PREFILTER_COLLAPSE | PCREC_NO_SCAN_EDGE | \
     PCREC_NO_STARTPOS_GUARD | \
     PCREC_NO_COMMENTS | PCREC_FORCE_COMMENTS | \
     PCREC_NO_REQ_BYTE | PCREC_NO_REQ_RUN | \
     PCREC_NO_RUN_PREFILTER | PCREC_NO_LIT_RUN | PCREC_UCP | \
     PCREC_NO_CLS_KIT | PCREC_NO_HYB_RESEED | \
     PCREC_NO_CLS_PACK | PCREC_FORCE_UTF_CHECK | PCREC_FORCE_STARTPOS_ALIGN | \
     PCREC_SIZE_CAP_REFUSE | \
     PCREC_NO_REQ_RUN_FOLD | PCREC_NO_REQ_HANDOFF | \
     PCREC_NO_START_SET | PCREC_NO_MEMFN_SIMD | PCREC_FORCE_MEMFN_SIMD | \
     PCREC_NO_REV_END | PCREC_NO_LANDMARK_WALK | \
     PCREC_NO_LONG_LOOKAROUND_DFA | PCREC_NO_VM_FREE_SEARCH | \
     PCREC_NO_ONE_PASS_CARET)
/* [FLAG-DEMOTE] what an evaluator reads: the public word and the internal
 * key set, passed together (map 1.2 C). */
typedef struct { uint64_t flags; PcrecXSet x; } PcrecDenies;
/* Does the pair deny a row whose public cell is `deny` and internal cell
 * `xdeny`? Either hit denies. */
static inline bool pcrec_denied(PcrecDenies d, uint64_t deny, PcrecXKey xdeny)
{
    return pcrec_flags_has(d.flags, deny) || pcrec_xset_has(d.x, xdeny);
}
/* Can any caller or writer deny a row with these two cells? */
static inline bool pcrec_row_deniable(uint64_t deny, PcrecXKey xdeny)
{
    return deny != 0 || xdeny != NULL;
}
/* [FLAG-DEMOTE] ONE deny-write record (map 1.3), shared by the size-cap
 * ladder's rows and the tune dial's positions: the public bits it ORs into
 * the word and the internal keys it adds to the attempt's set. */
typedef struct { uint64_t flags_or; PcrecXSet xdeny_or; } PcrecDenyWrite;
/* Applies a deny write: ORs, never assigns (a caller's own denial stays). */
static inline void pcrec_deny_write_apply(uint64_t *flags, PcrecXSet *x,
                                          const PcrecDenyWrite *w)
{
    *flags |= w->flags_or;
    x->xbits |= w->xdeny_or.xbits;
}
/* FLAG-ACCESS-END */

/* [EMIT-VERB] (D111) the optimization-axis table's own resolution rule —
 * deny, then force, then `src/core/axes.def`'s `default_state`. General over
 * every row; see its definition in src/core/compile.c. */
bool pcrec_axis_on(uint64_t flags, uint64_t deny, uint64_t force);

void  pcrec_sb_putc(StrBuf *sb, char c);
void  pcrec_sb_puts(StrBuf *sb, const char *s);
void  pcrec_sb_printf(StrBuf *sb, const char *fmt, ...)
      __attribute__((format(printf, 2, 3)));
void  pcrec_sb_vprintf(StrBuf *sb, const char *fmt, va_list ap)
      __attribute__((format(printf, 2, 0)));
char *pcrec_sb_take(StrBuf *sb);                /* transfer ownership, resets sb; NULL: out of memory */
/* What a listing that ran out of memory says, in `err` or on the CLI. */
#define PCREC_LISTING_NOMEM "out of memory building this listing"
char *pcrec_sb_take_err(StrBuf *sb, pcrec_error *err);   /* NULL fills `err` */
/* An allocation failure met while `sb`'s text was being built, by `sb` or by
 * something it renders: diagnosed (no return) with a Ctx, else `StrBuf.oom`. */
void  pcrec_sb_nomem(StrBuf *sb);
/* Fails `dst` where `src` failed (`StrBuf.oom`). */
void  pcrec_sb_carry_oom(StrBuf *dst, const StrBuf *src);
void  pcrec_sb_free(StrBuf *sb);
/* [ARENA-SCOPES] R1 (D-6) Moves `src`'s text storage into `dst`, frees
 * `dst`'s old storage and leaves `src` empty: a whole-artifact rewrite built
 * in a fresh heap buffer replaces the one it rewrote with no copy. `dst` and
 * `src` must be DISTINCT buffers (adopting a buffer into itself empties it).
 * Heap to heap only; a scratch (`.ar`) buffer on either side is an internal-error
 * refusal (an abort on a detached buffer). The other StrBuf records
 * (`layout_bytes`, the brackets) stay the caller's (RM-1). */
void  pcrec_sb_adopt(StrBuf *dst, StrBuf *src);

/* ---- THE TEXT LAYER ([REVW.1] wave 1; D108) -----------------------------
 *
 * DATA IN, TEXT OUT. Every function below takes VALUES and appends TEXT; none
 * of them reads the live walk, the `Ctx` or a machine. That is D108's
 * non-foreclosure rule, and it is what lets a future back-end fed from a
 * deserialized IR call this same layer unchanged.
 *
 * TWO ESCAPE VOCABULARIES, ONE IMPLEMENTATION, AND THEY ARE NOT
 * INTERCHANGEABLE. Both protect a line-oriented frame and both share the
 * `\xNN` tail that was written twice before this pair existed
 * (`syntax_dump.c`'s `put_text` and `rxt_source.c`'s `put_escaped`):
 *
 *   pcrec_sb_text  — protects the FRAME ONLY. A byte below 0x20, and 0x7f, goes out
 *              as `\xNN`; every printable byte, BACKSLASH INCLUDED, passes
 *              through. This is `--explain`'s vocabulary and every registry
 *              TSV dump's, whose `syntax` column is literally `\d` and whose
 *              contract (docs/spec/table_contract.md §2¶5) says only that a
 *              field never contains a TAB.
 *   pcrec_sb_field — the `.rxt` format's own SUBJECT escape: `\\ \t \n \r` and then
 *              pcrec_sb_text's tail. Round-trippable, because it doubles the
 *              backslash; `tests/harness/driver.c`'s decode() is the reader.
 *
 * DO NOT swap one for the other. Measured 2026-09-18: 150 data rows across
 * `--list-syntax`/`--list-axes`/`--list-limits`/`--list-definitions`/
 * `--list-families` carry a raw backslash, so pcrec_sb_field at a registry dump is
 * a contract break and not insurance. */
void pcrec_sb_text (StrBuf *sb, const char *s);              /* NUL-terminated */
void pcrec_sb_textn(StrBuf *sb, const char *s, size_t n);    /* n bytes, may not be */
void pcrec_sb_field(StrBuf *sb, const char *s);

/* A THIRD VOCABULARY, and it protects something the two above do not: USER-
 * DERIVED BYTES WRITTEN INTO EMITTED C TEXT -- the pattern, a substitution
 * template, a name, a literal run. `n` bytes of `s` are appended in the
 * frame `ctx` names, and this is the ONE function that does it ([EMIT-BIDI]:
 * four near-copies existed, and the one that drifted put a raw U+200F into a
 * comment). It is not `pcrec_sb_text` with another case: the reader is the
 * artifact's own C compiler, not a TSV consumer, so the escape set is the
 * one the C standard fixes and not one this project chooses.
 *
 * The shared core: printable ASCII passes through, everything else goes out
 * BY NUMBER -- so the emitted text is pure ASCII in every frame, which is
 * what keeps `-Wbidi-chars` (and any reader's terminal) quiet. What differs
 * per frame is a small declared table in sb.c (the rows, then the numeric
 * spelling), read first-match.
 *
 *   PCREC_CTEXT_COMMENT        inside a block comment. A star-slash or
 *                              slash-star pair is split (a close would end
 *                              the comment; an open trips -Wcomment under
 *                              -Werror), judged against the PREVIOUS source
 *                              byte so each byte is consumed exactly once.
 *                              Numbers are `\xNN`.
 *   PCREC_CTEXT_COMMENT_QUOTED the same, for an example shown inside double
 *                              quotes in a comment: `"` and `\` are also
 *                              numbered so the quoted text reads unambiguously
 *                              (a readability choice layered on, not a
 *                              safety one).
 *   PCREC_CTEXT_STRING         the BODY of a `"..."` literal (quotes are the
 *                              caller's). `"` `\` and `?` are backslash-
 *                              escaped (`?` always, so no pair this function
 *                              writes can begin a trigraph). Numbers are
 *                              fixed three-digit OCTAL: a hex escape swallows
 *                              every hex digit that follows (`\x0a` before a
 *                              literal `b` is ONE character, 0xab), an octal
 *                              escape takes at most three digits (C11
 *                              6.4.4.4) and so cannot glue.
 *
 * Newline, tab and CR are `\n` `\t` `\r` in all three. A NULL `s` writes
 * nothing.
 *
 * ONE MORE READER: a DIAGNOSTIC that echoes a value the user wrote (the
 * `code-header` and `callout` shape refusals) goes through
 * PCREC_CTEXT_COMMENT too, so a control byte AND a non-ASCII byte (a bidi
 * control, the match_api.md §11.9¶3 reason) reach the terminal by number;
 * no second escaper. */
typedef enum {
    PCREC_CTEXT_COMMENT,
    PCREC_CTEXT_COMMENT_QUOTED,
    PCREC_CTEXT_STRING
} PcrecCtext;
void pcrec_sb_ctext(StrBuf *sb, const unsigned char *s, size_t n, PcrecCtext ctx);
/* That echo of the value `v`: `pcrec_sb_echo` writes `v` quoted and escaped
 * into an empty detached buffer, and `pcrec_sb_echoed` reads it for the
 * message. A buffer that ran out of memory reads as a note that the value is
 * not shown, never as an empty value (K99). The caller frees `sb` after. */
void pcrec_sb_echo(StrBuf *sb, const char *v);
const char *pcrec_sb_echoed(const StrBuf *sb);

/* `n` names joined by `sep`. Cannot truncate, cannot reorder, cannot drop —
 * which is the whole reason it exists; see enabled.c/enc.c for the bounded
 * joins that could do all three. A NULL name contributes nothing but still
 * takes its separator, so the join's shape reports the array's. */
void pcrec_sb_join(StrBuf *sb, const char *sep, const char *const *names, size_t n);

/* One TSV record: `ncell` fields through pcrec_sb_text, TAB-joined, newline-
 * terminated. The COUNT is the point — a row emitted with a different number
 * of fields than its header declares is the defect the table contract's own
 * integrity rule (consumer rule 3) exists to catch, and a cell array a reader
 * can count is what makes it checkable at the call site. */
void pcrec_sb_row(StrBuf *sb, const char *const *cells, size_t ncell);

/* ---- THE FRAGMENT ([REVW.2] wave 2 stage 3; lens 10 item 1; D108) -------
 *
 * Formatted text in ARENA-OWNED storage sized EXACTLY to the result, so
 * TRUNCATION IS IMPOSSIBLE BY CONSTRUCTION rather than by a per-site size
 * argument that somebody has to get right. This is the retirement primitive
 * for the emitters' `char NAME[N]; snprintf(NAME, sizeof NAME, ...)` idiom —
 * the class K38 is the recorded miscompile of, where a long `-p` prefix ran a
 * derived identifier off the end of a hand-sized buffer and the emitted C was
 * a sentence that stopped mid-word.
 *
 * WHAT THE CALLER GETS. A pointer into the compile's arena: never freed by
 * the caller, dies with the arena, and valid for the whole compile — which
 * is what makes it safe to hand straight to `pcrec_sb_printf`'s `%s` at a site far
 * below the one that built it, the thing a stack buffer could not do.
 *
 * ON ALLOCATION FAILURE it routes through `pcrec_ctx_nomem` via the arena's own
 * `.cx`, exactly as `pcrec_arena_alloc` does (coding_guide.md §1.1: a library must
 * not `abort()` its caller), or to the arena's landing where it has one
 * (`pcrec_arena_run`).
 *
 * D108, and it is why the parameter is an `Arena *` and not a `Vm *`, a
 * `Ctx *` or a `Job *`: DATA IN, TEXT OUT. It reads no walk and no machine,
 * so a back-end fed from a deserialized IR calls it unchanged.
 *
 * NOT FOR EVERY FRAGMENT. A buffer whose EMPTY value is load-bearing (the
 * emitters' `char tr[N] = ""` conditionally-filled trace inserts, whose
 * emptiness is a byte-identity contract) becomes `const char *tr = "";` plus
 * a conditional assignment — the same shape, but the `""` default is the
 * point and calling this would not express it. */
const char *pcrec_sb_fragf(Arena *a, const char *fmt, ...)
      __attribute__((format(printf, 2, 3)));

/* The same, for a caller that already holds a `va_list` — i.e. any varargs
 * ADAPTER that supplies the arena from something of its own (`emit_vm.c`'s
 * `vm_rolef` takes it from `Vm.cx`). Without this, such an adapter has no way
 * to reach the primitive and is forced back onto the fixed buffer this pair
 * exists to retire. `pcrec_sb_fragf` is a two-line wrapper over it, so there is one
 * implementation and not two. The caller still owns `ap` and must `va_end` it. */
const char *pcrec_sb_fragfv(Arena *a, const char *fmt, va_list ap);

/* The same storage, for the one DERIVED SPELLING this tree needs more than
 * once: `s` uppercased. It is the artifact's `-p` prefix in the macro
 * namespace — `<PREFIX>_NCAPS` and every stamp below — and it used to be
 * computed by `emit_dfa.c`'s `prefix_upper` into a `char upper[80]` on
 * `GenNames` which `emit_vm.c` then `memcpy`d into a second `char up[80]` on
 * `Vm`: one derivation, two hand-sized buffers, one of them a copy of the
 * other. Now it is one derivation into arena storage that both fields point
 * at, which is learnings.md §3's one-derivation rule applied to a name.
 *
 * NOT `sb_name(a, prefix, suffix)`. Lens 10 item 2 proposes this alongside a
 * `<prefix>_<suffix>` joiner, and the joiner is NOT built: `pcrec_sb_fragf(a,
 * "%s_%s", p, s)` already is it, at every site, with no name to learn. Only
 * the CASE TRANSFORM is a derivation somebody could get differently. */
const char *pcrec_sb_upper(Arena *a, const char *s);

/* The first occurrence of `needle` (`n` bytes, not empty) in [p, end), or
 * NULL: what a loop over a long text's occurrences asks again from each hit.
 * It reads no further than its answer. `strstr` may not: AddressSanitizer's
 * takes the length of the whole rest first, which made such a loop quadratic
 * (K158). */
const char *pcrec_text_find(const char *p, const char *end, const char *needle,
                            size_t n);

/* ---- [K79] THE PREFIX IS RENDERED, NOT EMITTED ---------------------------
 *
 * The emitters never see the caller's `-p` prefix. `compile_driver` hands
 * them this fixed two-byte PLACEHOLDER as `opt->prefix` (and `pcrec_sb_upper`
 * of it as the upper spelling), and `pcrec_sb_render_prefix` rewrites every
 * placeholder to the real spelling on the FINISHED text, after every
 * decision has been made. So every length an emitter or the driver measures
 * — the entry-shape knee, the size term's trigger, ladder and caps — is the
 * text at a CANONICAL prefix length, and no selection can read the caller's
 * name for the matcher: the same pattern gets the same artifact under every
 * prefix, spelled differently (K79; docs/spec/limits.md "size limits and the
 * prefix").
 *
 * WHY A PLACEHOLDER AND NOT A CORRECTION AT EACH DECISION. Several hundred
 * sites put the prefix into text, through `%s`, fragments and derived names;
 * counting them back out at each decision is a second spelling of the
 * emission that a new site silently escapes. The placeholder is the general
 * form: a decision added later is prefix-free by construction.
 *
 * WHY THESE BYTES. Two bytes, so an artifact at the default `-p rx` is
 * byte-identical to what it was before the placeholder existed. The lead
 * byte \x01 never reaches emitted text any other way — every pattern- or
 * caller-derived byte outside printable ASCII is escaped at its emission
 * site (`pcrec_sb_ctext`, the class and
 * word renderers), and the one text that must stay as written, the header's
 * name in `#include "..."`, which C gives no escapes, goes through
 * `pcrec_sb_verbatim` — and the second byte is a LETTER so that `toupper`
 * maps the lower spelling onto the upper one: `\x01q` -> `\x01Q`, with no
 * special case in `pcrec_sb_upper` or any other case transform.
 *
 * THE ONE SEAM IT CREATES: a placeholder that passes through an ESCAPER is
 * escaped and never rendered. A validated prefix is a C identifier and
 * needs no escaping, so a site that writes the prefix inside a string
 * literal writes it raw (`rx_info.name`'s default is the one such site). */
#define PCREC_PREFIX_LEAD        '\x01'
#define PCREC_PREFIX_PLACEHOLDER "\x01q"
#define PCREC_PREFIX_LITERAL     '.'     /* after a lead byte: that byte is the caller's */

/* Appends the caller's `s` so that `pcrec_sb_render_prefix` gives exactly its
 * bytes, a lead byte among them. For text no escape can spell. */
void pcrec_sb_verbatim(StrBuf *sb, const char *s);

/* Rewrites every placeholder in `sb` (`\x01q` -> `prefix`, `\x01Q` -> the
 * prefix uppercased, `toupper` per byte as `pcrec_sb_upper` does). Returns
 * false, leaving `sb` untouched, if a lead byte is followed by anything else
 * — a raw \x01 that reached the text by another route, which the caller
 * reports as an internal error rather than rendering around. */
bool pcrec_sb_render_prefix(StrBuf *sb, const char *prefix);

/* The same rewrite into a fixed buffer, truncating: for a diagnostic's
 * `pcrec_error.msg`, which has no StrBuf and no way to grow. */
void pcrec_render_prefix_msg(char *msg, size_t cap, const char *prefix);

/* ---- [VAR] M1: THE EXPANSION GRAMMAR (src/core/varexp.c) -----------------
 *
 * `${ [!] selector [ operator word ] }`, parsed ONCE and shared by both
 * consumers — a variable inside a PATTERN (module `vars`) and a variable
 * inside a REPLACEMENT template (module `subst-pcrec`, not built).
 * docs/design/variables_and_replace/variables_common.md §1 owns the grammar; §1.1's table is the
 * list of forms that are here and the list of forms that are declined, each
 * with its own reason.
 *
 * ONE PARSER, ONE VALUE MODEL, TWO CONSUMERS — and the ONE place the two
 * differ is not in this file at all (§1.3): a bare selector resolves in the
 * VAR scope in a pattern and in the GROUP scope in a replacement, which is a
 * question about what EXISTS at each expansion point, not about syntax. The
 * tree below carries the selector and the `!`; who it names is the
 * consumer's. */

/* Which operator a reference carries. The COLON is deliberately NOT part of
 * this enum: `:-` and `-` are ONE operator under two emptiness rules
 * (variables_common.md §2.2 — the `:` folds EMPTY in with UNSET), so it is a
 * `bool` beside this and not four more enumerators. */
typedef enum {
    VXOP_NONE = 0,   /* `${name}`                — the value itself */
    VXOP_DEFAULT,    /* `${name-w}` `${name:-w}` — the word when unset       */
    VXOP_ALT,        /* `${name+w}` `${name:+w}` — the word when SET         */
    VXOP_REQUIRE     /* `${name:?w}`             — refuse the call when unset */
} VarExpOp;

typedef struct VarExp VarExp;

/* One piece of an operator's WORD: either a literal byte run or a NESTED
 * expansion. Exactly one of `lit`/`nest` is non-NULL. Literal runs are
 * coalesced by the parser, so a word with no nesting is ONE piece however
 * many escapes it carries. */
typedef struct {
    const unsigned char *lit;      /* literal bytes, or NULL if `nest` */
    size_t               litlen;
    const VarExp        *nest;     /* nested `${...}`, or NULL if `lit` */
} VarWord;

/* One `${...}` reference. Arena-owned, immutable once parsed.
 *
 * `at` is the PATTERN OFFSET of the `$`, carried for the same reason every
 * other parse-resolved node carries one: a diagnostic about this reference
 * must point at the reference and not at wherever the analysis noticed it. */
struct VarExp {
    const char    *name;          /* NUL-terminated selector */
    VarExpOp       op;
    bool           colon;         /* the ':' that folds EMPTY in with UNSET */
    bool           explicit_var;  /* the leading `!` — `${!name}` (D121: BOTH
                                   * spellings are accepted in a pattern and
                                   * mean the same thing there; the flag is
                                   * kept so the render is faithful and so the
                                   * replacement side can read it) */
    const VarWord *word;          /* NULL when `op == VXOP_NONE` */
    size_t         nword;
    size_t         at;
};

/* A refusal this grammar raised, RETURNED rather than thrown: `varexp.c`
 * takes an `Arena *` and nothing else (D108's data-in/text-out rule), so the
 * caller — the doorway that alone knows its own diagnostic conventions —
 * decides how a refusal is reported. `msg` is always a static string. */
typedef struct {
    size_t      at;     /* pattern offset of the offending byte */
    const char *msg;    /* NULL iff the parse succeeded */
} VarExpErr;

/* Parse the `${...}` whose `$` sits at `text[*pos]`, advancing `*pos` one
 * past the closing `}`. Returns NULL with `*err` filled and `*pos` untouched
 * on refusal. */
const VarExp *pcrec_varexp_parse(Arena *a, const char *text, size_t n,
                                 size_t *pos, VarExpErr *err);

/* Render `x` back to its CANONICAL spelling, arena-owned. Canonical rather
 * than verbatim — the source's own escapes are re-derived from the bytes —
 * which is what makes it a statement about the PARSE rather than about the
 * input text, and therefore usable both as `--emit-ir`'s listing value and as
 * the grammar's own unit check (tests/core/varexp_check.c). */
const char *pcrec_varexp_render(Arena *a, const VarExp *x);


/* ---- THE STAMP ([REVW.2] wave 2, EP2 step 10 / lens 1 X8; D108) ---------
 *
 * ONE artifact stamp line: `#define <UPPER>_<NAME> <value>`, newline-
 * terminated. `<UPPER>` is the artifact's uppercased `-p` prefix, which the
 * caller holds already (`GenNames.upper`, `Vm.up`) and which is therefore a
 * PARAMETER rather than re-derived here — the same reason
 * `pcrec_emit_dfa_stamps` states for its own `upper` parameter.
 *
 * WHAT THIS BUYS, and it is not the line count. D94 rules the abi re-pin
 * site list is "every reader of the number, FOUND BY GREP". The stamp NAMES
 * are half of what such a sweep has to find, and before this pair they were
 * 73 bespoke format strings across two files, each spelling the `#define `,
 * the `%s_`, the separator and the newline again. They are now literal
 * arguments in a fixed position of two functions, which a grep can enumerate.
 *
 * THE VALUE IS A FORMAT, NOT A TYPE, and that is deliberate. A stamp's value
 * is EMITTED C, so its spelling is part of the contract: `0x%xu` and
 * `%lluULL` and `%lldLL` and `((ptrdiff_t)PCREC_ERR_STEPS)` are not four
 * renderings of a number, they are four C tokens with four meanings to the
 * compiler that reads the artifact. A typed `sb_stamp_int(…, long long)`
 * would have to drop the suffix and the radix, which is why lens 1's
 * proposed int/bool pair is NOT built: it covers 9 of this file's 37 value
 * stamps and silently changes the emitted text of the rest.
 *
 * `namew` LEFT-PADS THE NAME FIELD to that many columns (0 = no padding),
 * because two stamp families in `emit_vm.c` align their value column and the
 * alignment is emitted bytes like any other (coding_guide.md §3.1).
 *
 * D108: DATA IN, TEXT OUT. A `StrBuf *` and three values; no `Ctx`, no walk,
 * no machine — so a back-end fed from a deserialized IR stamps identically. */
void pcrec_sb_stampf (StrBuf *c, const char *upper, const char *name,
                const char *valfmt, ...)
      __attribute__((format(printf, 4, 5)));
void pcrec_sb_stampwf(StrBuf *c, const char *upper, const char *name, int namew,
                const char *valfmt, ...)
      __attribute__((format(printf, 5, 6)));
/* The string-valued stamp, which OWNS THE QUOTING: `#define <UPPER>_<NAME>
 * "<value>"`. Its own vocabulary question — whether a stamp value may contain
 * a byte that needs escaping — has one answer today (every value is a
 * compiler-chosen word from a fixed set) and one home if it ever gains
 * another, which is the point of it not being 11 separate `\"%s\"` formats. */
void pcrec_sb_stamp_str(StrBuf *c, const char *upper, const char *name,
                  const char *value);
/* K264 the string-valued stamp whose value moves with the CPU target: writes
 * `value`, and every length decision counts the line as if it held `off`, the
 * SIMD-off compile's value (StrBuf.simd_instead). */
void pcrec_sb_stamp_str_simd(StrBuf *c, const char *upper, const char *name,
                             const char *value, const char *off);
/* The same line in two halves, for a value the caller streams into `c`
 * itself: `open` writes up to the value and returns where it begins, `close`
 * ends the line and records it. The stamp filter does not see such a value. */
size_t pcrec_sb_stamp_open(StrBuf *c, const char *upper, const char *name, int namew);
void   pcrec_sb_stamp_close(StrBuf *c, const char *upper, const char *name, size_t at);

/* ---- THE DECISION RECORD (docs/dev/guide/architecture.md register row 7a)
 *
 * Every stamp the primitives above write into a buffer whose `.cx` is a
 * compile is also a row of that compile's `Job.decs`, in the order the
 * finished artifact carries them: `--emit-facts`' `decisions` section lists
 * the rows and reads no emitted text. Names and values hold the prefix
 * placeholder, as the text does until its last step.
 *
 * Three groups of stamps are written late, over a mark in the text (the
 * part-layout pair, the memfn kit's lines, the knowledge stamps). The mark's
 * writer calls `pcrec_dec_mark`, and its render writes the stamps between
 * `pcrec_dec_at_mark` and `pcrec_dec_at_end`, so their rows land at the
 * mark's place too. */
typedef struct PcrecDecision {
    const char           *stamp;   /* the macro's whole name; NULL: a mark */
    const char           *value;   /* its replacement text as written */
    struct PcrecDecision *next;
} PcrecDecision;
typedef enum {
    PCREC_DEC_LAYOUT = 0,   /* `pcrec_part_stamp_mark` */
    PCREC_DEC_MEMFN,        /* `pcrec_emit_memfn_mark` */
    PCREC_DEC_KNOWLEDGE,    /* `pcrec_emit_ks_mark`, the DEFINE mark */
    PCREC_DEC_NMARKS
} PcrecDecMark;
/* Adds a row at the cursor (the strings live as long as the compile). */
void pcrec_dec_note(Ctx *cx, const char *stamp, const char *value);
/* Does the record hold the artifact's own stamp `<PREFIX>_<name>` with the
 * string value `str`? A compound's rows for its parts have other names. */
bool pcrec_dec_is_str(Ctx *cx, const char *name, const char *str);
void pcrec_dec_mark(Ctx *cx, PcrecDecMark m);
void pcrec_dec_at_mark(Ctx *cx, PcrecDecMark m);
void pcrec_dec_at_end(Ctx *cx);

/* ---- AST ---- */

/* [M6.4.2 / SR-8] Forward declaration: `Ast.reg` (below) points at the
 * registry row whose producer built the node. The full definition is far
 * down this file; the AST only ever holds the pointer. */
typedef struct RegRow RegRow;

typedef enum {
    A_CLASS,   /* byte class (literals normalized to singleton classes) */
    A_CAT,     /* l r */
    A_ALT,     /* l | r  (l is preferred branch) */
    A_REP,     /* l{rmin,rmax}, rmax == -1 for unbounded; greedy flag */
    A_EMPTY,   /* matches empty string */
    A_EOL,     /* $ and \Z : end of subject or before a final \n */
    /* [UCP] U2 (ucp_design.md §2.2) THE CONTEXT ASSERTION: a zero-width
     * node carrying a code-point SET `C` (`u.ctx.iv`/`n`) and a TRUTH
     * FUNCTION (`u.ctx.fn`) over the two booleans (prev ∈ C, next ∈ C), with
     * "absent" (start/end of subject) reading as NOT in `C`. It is `\b`/`\B`
     * generalized — [M6.2] wave B's two kinds, A_WORDB/A_NWORDB, retired into
     * it — and every lookaround whose body's LANGUAGE is a set of single
     * characters reaches it by recognition (src/opt/ctxnode.c):
     *
     *     \b      A_CTX(W, prev XOR next)      (?<=C)  A_CTX(C, prev)
     *     \B      A_CTX(W, prev XNOR next)     (?<!C)  A_CTX(C, NOT prev)
     *     (?=C)   A_CTX(C, next)               (?!C)   A_CTX(C, NOT next)
     *
     * ONE KIND FOR ALL SIX, because every consumer asks the same question of
     * each: it is zero-width, it reads the byte (character) on either side,
     * and the DFA carries it on the class axis (src/ir/dfa.c's context-set
     * list and atoms) with no notion of which spelling produced it. The fn is
     * DATA (`CTXFN_*`), never a kind: a consumer that needed to know the
     * spelling would be the special case this node exists to remove.
     *
     * THE SET IS CODE POINTS, and an engine reads it byte-wise only where
     * every member is one byte of the encoding (§2.3) —
     * `pcrec_ctx_set_bytes` is that precondition, and it is CHECKED at every
     * site that turns the set into bytes.
     *
     * [DD-11.5] Since part 2 the function reads an ABSENT side too (9 cells,
     * src/core/ctxfn.def), and since P2e (D168 addendum 3) `^`/`\A` and `\z`
     * are rows of it with an empty set: SUBJECT_START and SUBJECT_END, the
     * former kinds A_BOL and A_END. What those kinds told an analysis is now
     * the row's CLASS, `pcrec_ctx_class(n)` (below `struct Ast`):
     * `CTX_PIN_START` (the match position is offset 0), `CTX_PIN_END` (it is
     * `n`), or `CTX_CONTEXT`. An analysis that must know switches on it with
     * no `default:`, so a new class is a compile error there exactly as a new
     * kind is (mrl.c's rule); the class is derived from the grid, never
     * written by a producer. `\z` is still not `$` under an option: `$`/`\Z`
     * stays A_EOL (it holds at `n-1` before a final newline too), and `\G`
     * stays A_GSTART (a runtime position). */
    A_CTX,
    /* [M6.2 wave D] `\G` — the FIRST MATCHING POSITION, i.e. the `startpos`
     * the match call was given (`docs/spec/match_api.md` §3.1;
     * assertions_design.md §4). A third kind on D62's principle, and the
     * cleanest instance of it in the module: `\G` is not `\A` under an
     * option, it is a test against a RUNTIME value where `\A`'s is the
     * compile-time constant 0. The two coincide only when `startpos == 0`,
     * which is why a pattern that confuses them passes every test written at
     * the default startpos — the whole reason this module's corpus carries
     * `ms`/`ns` cells.
     *
     * Zero-width and NOT REPEATABLE, measured against libpcre2 10.46 by this
     * wave: `\G*` `\G+` `\G?` `\G{2}` `a\G*` are all error 109 and `(\G)*`
     * compiles to (0,0) — `\A`/`\z`/`\b`'s shape exactly, so this kind joins
     * parse.c's existing rejection and group-wrap sites rather than earning a
     * rule of its own. `[\G]` is error 107, so the row keeps
     * RF_CLASS_INVALID.
     *
     * No option reaches this node: `\G` is an absolute position test like
     * `\A`/`\z`, unaffected by every option. */
    A_GSTART,
    /* [M6.2 wave E] `\K` — RESET THE REPORTED START of the match to here
     * (assertions_design.md §6). The module's last construct, and the only
     * one that is not an assertion at all: every other kind in this block
     * answers a QUESTION about the position and can fail; this one always
     * succeeds, consumes nothing, and has a SIDE EFFECT.
     *
     * THAT IS WHY IT IS VM-ONLY, and the reason is narrower than the phrase
     * "the DFA cannot do it" suggests (R30 E7). The reported start it writes
     * is a property of the WINNING PATH, and pcrec's DFA state is a
     * priority-ordered SET of NFA states which does not carry the path. A
     * tagged DFA (Laurikari) recovers exactly such positions with registers
     * on transitions; pcrec's is not one and this wave does not propose
     * making it one, so the door is closed BY CHOICE and is recorded as such
     * rather than as a theorem. `src/parse/registry.c`'s row has said
     * `VM_ONLY` since before there was a producer; `src/opt/select_engine.c`
     * is where that finally has teeth.
     *
     * ITS EFFECT ON THE LANGUAGE IS NOTHING, and that is load-bearing twice
     * over: `src/ir/nfa.c` lowers it to N_EPS, so the capture-erased
     * prefilter DFA built for `a\Kb` is the machine `ab` builds, and the
     * prefilter's span start — the PRE-`\K` start — is exactly what the
     * hybrid needs to bound the search with (§6.3 rule 1).
     *
     * Zero-width and NOT REPEATABLE, measured against libpcre2 10.46 by this
     * wave: `\K*` `\K+` `\K?` `\K{2}` `a\K*` are all error 109 and `(\K)*`
     * compiles to (0,0) — `\A`/`\z`/`\b`/`\G`'s shape exactly, so this kind
     * joins `pcrec_is_bare_anchor` rather than earning a rule of its own.
     * `[\K]` is error 107, so the registry row keeps RF_CLASS_INVALID.
     *
     * No option reaches this node. */
    A_KRESET,
    /* [M4.5b] capturing group `(l)`, group number in `capno`.
     *
     * D31 ruled the group erasure STAYS, on a MEASURED compile-time cost, and
     * engine_m4.md §11.3 records that the VM nonetheless needs SOME node to
     * know where to emit a capture write. Both hold at once because this node
     * is BORN ONLY WHEN CAPTURES ARE REQUESTED (`Ctx.want_caps`, i.e. neither
     * --no-captures nor a capture-free pattern) and because every consumer
     * other than the VM emitter treats it as TRANSPARENT — see ast_bare() in
     * src/ir/nfa.c. So:
     *   - a capture-free pattern's AST is byte-identical to D31's, always;
     *   - `--no-captures` reproduces D31's AST for ANY pattern;
     *   - the prefilter NFA/DFA built for a capture pattern is the SAME
     *     machine the capture-ERASED pattern builds (engine_m4.md §6.1's
     *     STRUCTURAL erasure half, preserved by construction rather than by a
     *     second lowering — §11.3's "two lowerings from one parse" mitigation,
     *     obtained without copying the tree).
     * That is also what makes §5.4's byte-identity gate hold by construction
     * instead of by inspection. */
    A_CAP,
    /* [M6.4.2] `(?>X)` — the ATOMIC GROUP, and the possessive quantifier
     * suffixes `X*+ X++ X?+ X{n,m}+`, which parse to `A_ATOMIC(A_REP(X))`
     * (PCRE2's own definition; atomic_groups_design.md §3.2 RULE 1, measured
     * on 18 spelling pairs / 47 cells including 28 whose iteration can end in
     * two places).
     *
     * A KIND AND NOT A FIELD, on D62's own principle — node KINDS encode
     * STRUCTURE, node FIELDS encode parse-resolved MODIFIER STATE. Atomicity
     * is not a modifier: it changes the LANGUAGE (`(?>a*)a` matches nothing
     * where `a*a` matches), it changes the BACKTRACKING (choice points that
     * would have been retried are discarded), and it BRACKETS a body. Two
     * further supports, both measured by the design lane:
     *
     *   - `src/opt/revdet.c:226`'s `rd_node` CLEARS `Ast.u.rep.possessive` on the
     *     reversed copy the emitter walks, so a module that stored its
     *     semantics in that field would have them silently deleted on a
     *     revdet-approved body (design §6.5). A kind survives the copy.
     *   - adding an `AKind` produces FIFTEEN `-Wswitch` diagnostics across six
     *     files, each one a pass that must say what it does with an atomic
     *     group; adding a struct FIELD produces zero
     *     (`assertions_measurements/probes/probe_wswitch_alarm.sh`, re-run).
     *
     * IT IS A CUT, and the cut is the whole semantics: at the moment the body
     * first succeeds, every choice point the body created is discarded, so the
     * group can never be re-run with a different answer. The VM already had
     * that operation — `vm_cut`, built for [ENG-BREP]'s possessification — and
     * this kind needs no new VM primitive, because the no-trail-rewind
     * invariant `vm_cut` relies on is INDEPENDENT of the §2.2 proof that
     * licenses today's cuts (design §3.1, CUT-INV).
     *
     * `l` is the body; `r` is unused. `Ast.u.rep.possessive` is NEVER written for
     * this construct (design §3.2 RULE 2): that field keeps its meaning as
     * possessify's deniable optimisation mark, so `--harness=no-possessify` cannot
     * become a miscompiler and a copy constructor cannot delete a language
     * feature. The emitter's "is this A_REP under an atomic lift" question is
     * THREADED context (`vm_cuts(a, under_atomic)`), never a stored flag —
     * D67's corollary, because a flag describing a parent the free discharge
     * deleted goes stale.
     *
     * VM-ONLY, per its registry row's mask, and the `engines`/`reg` stamp
     * below is how that reaches src/opt/select_engine.c. A DFA cannot
     * implement it: subset construction keeps every alternative alive, which
     * is exactly the NON-atomic semantics, so `src/ir/nfa.c` lowers the body
     * TRANSPARENTLY and the capture-erased prefilter answers for the UNCUT
     * language — a strict superset. That is sound for the prefilter's
     * rejection and its span START and NOT for its span END, which is why
     * `src/gen/emit_vm.c`'s MRL ceiling is switched off on a cut-bearing
     * artifact (design §4, 114 measured cells of silent match loss without
     * it). The full cut construction (Berglund et al.) is CHARTERED for the
     * `[ENG-CUT]` plan row, not built. */
    A_ATOMIC,
    /* [M6.5.2] A BACKREFERENCE — `\1`, `\g{-1}`, `\k<name>`, `(?P=name)`.
     * Compare the subject at the cursor against the text some earlier group
     * captured, AT THIS INSTANT of the backtracking state
     * (docs/design/backrefs_design.md §3).
     *
     * A KIND AND NOT A FLAG ON `A_CLASS`, on D62's own principle: node KINDS
     * encode STRUCTURE. Everything else pcrec compiles is a 256-bit bitmap or
     * a position predicate; a backreference is neither. It consumes a VARIABLE
     * number of bytes decided at MATCH time, which no `A_CLASS` can express,
     * and it is the reason this module needs a new emitted operation and the
     * encoding seam's SECOND residual entry (design §4).
     *
     * `refs`/`nrefs`/`caseless` below are its payload; `l` and `r` are unused.
     *
     * ITS MINIMUM WIDTH IS 0 and `src/opt/mrl.c` already said so before this
     * kind existed ("Lookaround, backreferences and `(*ATOMIC)` have no
     * producers today; when they gain one, each contributes 0 here until
     * someone measures otherwise"). A referenced group can publish an EMPTY
     * capture, so 0 is exact rather than conservative — and `pcrec_nullable` must
     * answer TRUE for the same reason, or a nullable quantifier body loses its
     * empty-iteration guard and the artifact hangs (design §3.2 property 5).
     *
     * VM-ONLY, per the twelve registry rows that produce it, and the
     * `engines`/`reg` stamp above is how that reaches
     * `src/opt/select_engine.c`. A DFA cannot implement it at all: a
     * backreference is not a regular construct, and the capture-erased
     * approximation APPROACH §2 names is not even a sound SUPERSET once the
     * referenced group holds an assertion or an atomic/possessive operator
     * (design §7.2, measured). That is why a backref-bearing pattern gets NO
     * prefilter — `EngineFit.prefilter` is forced false — rather than a
     * filtered one. */
    A_BREF,
    /* [M6.6.2] `(?=X)` `(?!X)` `(?<=X)` `(?<!X)` and their non-atomic
     * spellings `(?*X)` `(?<*X)` `(*napla:X)` `(*naplb:X)` — A LOOKAROUND:
     * run the body as a SUB-MATCH, keep the VERDICT and throw the POSITION
     * away (docs/design/lookaround_design.md §3.1).
     *
     * ONE KIND AND NOT FOUR (or eight), design §3.1(a). The measured argument
     * for a kind over a flag is `assertions_design.md`'s — a new AKind
     * enumerator raises a build diagnostic where a struct field raises none —
     * and that argument says AT LEAST one kind, not four. Four would put three
     * of them at the mercy of a `case` written for the first, which is the
     * failure the alarm exists to prevent, one level in. So: one kind, and
     * D62's own principle governs the rest — node KINDS encode structure, node
     * FIELDS encode parse-resolved state. The measured budget for THIS
     * enumerator was taken before it was added: 23 `-Wswitch` sites in 10
     * files ([M6.6.2] wave A's dummy-enumerator run, which counted 24 with
     * the width analysis's own new arm included).
     *
     * `l` is the body; `r` is unused. The payload is `u.look` below, and D62
     * control 3's obligation comes WITH those fields: an analysis that
     * pattern-matches `case A_LOOK:` and does not read `.neg` reproduces
     * possessify.c's pre-D62 bug and no compiler diagnostic will say so.
     * Design §9.3 makes that three sabotage rows rather than a comment.
     *
     * ITS MINIMUM AND MAXIMUM WIDTH ARE BOTH 0, and 0 BECAUSE IT WAS CHECKED
     * rather than because it was inherited (design §3.1(d)). A LOOKAHEAD
     * inspects bytes ahead of the cursor and consumes none; a LOOKBEHIND's
     * bytes are BEHIND the cursor, and `pcrec_minw` (bytes) and the character
     * analyses `pcrec_cwmax` and `pcrec_lbw_lo`/`_hi`/`_hs` all count what is still to be
     * CONSUMED. `pcrec_nullable` must answer TRUE for the same fact,
     * or a quantified lookaround loses its empty-iteration guard — and design
     * §2.6 measured that quantified lookaround SHIPS (all fourteen forms
     * compile in both oracles, and the empty-iteration cells terminate).
     *
     * VM-ONLY, per the six registry rows that produce it, and the
     * `engines`/`reg` stamp below is how that reaches
     * `src/opt/select_engine.c`. A DFA cannot implement it today: `src/ir/nfa.c`
     * lowers it to an EPSILON, i.e. the prefilter is built from the
     * lookaround-ERASED pattern, which is a sound SUPERSET (design §5.3:
     * L(P) is a subset of L(erase(P)) at every position) — sound for the
     * prefilter's rejection and its span START, and NOT for its span END,
     * which is why the MRL window ceiling is dropped on a lookaround-bearing
     * artifact exactly as it is on a cut-bearing one (design §5.6). The
     * general DFA construction is CHARTERED as `[ENG-LOOK]`, not built, and
     * design §5.7 records Frank's ruling that NO one-character fold ships
     * anywhere in the meantime. */
    A_LOOK,
    /* [DD-14] `(?1)` `(?+2)` `(?-1)` `(?0)` `(?R)` `(?&name)` `(?P>name)`
     * `\g<1>` `\g'1'` `\g<name>` — A SUBROUTINE CALL: run another group's
     * pattern here, and put the capture state back on the way out
     * (docs/design/subroutines_design.md §4.1).
     *
     * ONE KIND FOR ALL TEN SPELLINGS (design §4.1(a)). The spelling is not a
     * semantic difference: §2.1's discriminator — does the construct RE-RUN
     * the group's pattern, or compare against the TEXT it captured — is the
     * same for all ten, §2.3's relative forms compute to an absolute number
     * inside the port, and §2.4's zero family is just `target == 0`.
     * `Ast.reg` (above) already carries the producing `RegRow` for the
     * diagnostics and for D65, so the spelling is recoverable without a
     * field of its own.
     *
     * IT IS NOT A_BREF, AND THE FIELD THAT WOULD HAVE BEEN SHARED IS THE
     * TELL. `A_BREF.u.bref.refs[]` is a SET because a *reference* to a
     * duplicated name resolves at MATCH time to the first member that is
     * set; a CALL to a duplicated name runs the FIRST DECLARATION,
     * statically, and never retries into the run (design §3.4(c),
     * MEASURED on 10.46). Reusing `refs[]` here would make one field mean
     * two things and would invite an emitter to write the else-if chain
     * `backrefs_design.md` §8.3 designed for the other construct.
     *
     * `l` AND `r` ARE BOTH UNUSED. The callee is NOT a child: it is
     * `u.call.body`, a pointer to a subtree that lives at its own lexical
     * position elsewhere in the same tree. THAT MAKES IT THE AST'S FIRST
     * `Ast*` -> `Ast*` BACK EDGE, and design §4.4 states the rule every
     * walker in this compiler now lives under:
     *
     *     A WHOLE-TREE PREDICATE MUST NOT FOLLOW `.body`.
     *
     * It already visits the callee at the callee's own lexical position, so
     * following the edge is REDUNDANT as well as NON-TERMINATING — on
     * `(a(?1))` a bare `const Ast *` walker with no visited set recurses for
     * ever and HANGS THE COMPILER, which no answer-comparison test can
     * detect because there is no answer. A SUBTREE-RELATIVE analysis, one
     * whose answer for a call genuinely is the callee's, goes through
     * `src/opt/callgraph.c`'s memoised SCC fixpoint instead (§4.4a).
     *
     * ITS MINIMUM WIDTH IS THE CALLEE'S, and that is a FIXPOINT, not a
     * recursion: design §4.4b's Kleene iteration from infinity downward over
     * the SCC condensation, with `minw == infinity` meaning "this callee
     * matches nothing", which is a LEGAL compile (`^(a(?1)b)$` compiles on
     * 10.46 and matches nothing). `pcrec_nullable`'s `A_CALL` arm reads the
     * same fixpoint's answer (`minw != 0`, published by `callgraph.c` since
     * K69), because a bare `const Ast *` signature cannot express a
     * fixpoint.
     *
     * A CALL TARGET MUST JOIN THE MARKED SET (design §4.3): a call names a
     * group exactly as a reference does, so `pcrec_bref_mark` marks
     * `u.call.target` or `--no-captures` deletes group 1's `A_CAP` out from
     * under `(a)(?1)`. The mark is NOT transitive and needs no fixpoint —
     * a call from inside group 1 to group 3 is an `A_CALL` NODE IN THE TREE,
     * so the whole-tree walk reaches it wherever it sits.
     *
     * VM-ONLY (design §8.1). A DFA cannot implement it: a subroutine call is
     * not a regular construct once it is recursive, and `src/ir/nfa.c`'s
     * capture-erased approximation is NOT even a sound superset here
     * (§8.2), which is why a call-bearing pattern gets NO prefilter rather
     * than a filtered one — wave E's one line in `src/opt/select_engine.c`.
     * Wave G revisits `nfa.c` with §8.3's bounded approximation.
     *
     * D62 CONTROL 3'S OBLIGATION COMES WITH THE PAYLOAD (`u.call` below):
     * an analysis that pattern-matches `case A_CALL:` and does not read
     * `.body` treats a call as an OPAQUE ZERO-WIDTH ATOM — which is SOUND
     * for a decline and WRONG for a descent. Design §9.3 makes that three
     * sabotage rows rather than a comment. */
    A_CALL,
    /* [VAR] `${name}` `${!name}` `${name:-word}` and the rest of
     * `variables_common.md` §1.1's operator table — A CALLER VARIABLE: match
     * the bytes the CALLER supplied for this name, at this position
     * (docs/design/variables_and_replace/variables_pattern.md §1).
     *
     * IT IS `A_BREF` WITH THE SPAN SOURCE SWAPPED, and that sentence is the
     * whole design (design §1.2). A backreference reads a `(start, end)` pair
     * out of the VM's own `slot_values[]`; a variable reads a `(p, len)` pair
     * the entry wrapper resolved from `ctx->vars` before the match began.
     * Everything downstream of "here is a start and a length" — the encoding
     * seam call, the LENGTH return that a length-changing caseless fold
     * needs, the work charge on a partial compare — is `vm_bref`'s and is
     * reused unchanged.
     *
     * THE ONE DIFFERENCE TO STATE IN EVERY ANALYSIS THAT MEETS IT: an
     * `A_BREF`'s bytes are a slice of the SUBJECT, so they are at least IN
     * the text being matched; an `A_VAR`'s bytes are not in the subject at
     * all and have no relationship to it. Nothing in the tree currently
     * relies on the weaker `A_BREF` property, which is why every analysis
     * arm below is `A_BREF`'s own — but an analysis that ever starts to rely
     * on it must not inherit this kind into that reasoning.
     *
     * `l` AND `r` ARE BOTH UNUSED; the payload is `u.var` below.
     *
     * ITS MINIMUM WIDTH IS 0 AND ITS MAXIMUM IS UNBOUNDED. 0 is EXACT, not
     * conservative: a caller may supply an EMPTY value (`variables_common.md`
     * §2.2's EMPTY state, `p != NULL && len == 0`), so `${v}` genuinely
     * matches the empty string then — and `pcrec_nullable` must answer TRUE for
     * the same reason, or a nullable quantifier body loses its
     * empty-iteration guard and the artifact hangs. Unbounded is exact too:
     * the value's length is a MATCH-time quantity, which is the identical
     * property `pcrec_cwmax`'s `A_BREF` arm already answers
     * `PCREC_W_UNBOUNDED` for.
     *
     * VM-ONLY, per its one registry row, and the `engines`/`reg` stamp is how
     * that reaches `src/opt/select_engine.c`. A DFA cannot implement it at
     * all: determinization cannot see bytes that do not exist until the call
     * (`(${v}|ab)c` cannot be determinized without them), which is
     * `[FEAT-VAR]` (a)'s own placement problem, DEFERRED by Frank's
     * 2026-09-23 charter. AND — unlike engine selection, which the registry
     * row settles for free — THE PREFILTER DECLINE IS ITS OWN MECHANISM:
     * `src/ir/nfa.c` has no lowering for this kind, so a prefilter build that
     * walked one would reach that file's loud internal error. `has_var` in
     * `src/opt/select_engine.c` is what stops it, joining `has_bref` and
     * `has_call` (design §3; the D6 panel's MECH-B1). */
    A_VAR,
    /* [CLS-TREE] S3 THE WIDE CLASS (docs/design/cls_tree_design.md §2.1):
     * a code-point class the ENCODING spells in more than one code unit,
     * made by the encoding lowering (`src/opt/lower_enc.c`) and nowhere else,
     * so no pass above `pcrec_lower_enc` ever sees one.
     *
     * TWO REPRESENTATIONS OF ONE SET, ON PURPOSE AND FOR NOW: `u.wcls` holds
     * the code-point set (cpset's sorted, disjoint, non-adjacent invariant)
     * and `l` holds the BYTE CHILD — exactly the lowered alternation that sat
     * in this slot before the kind existed. S3 is implement-then-replace:
     * EVERY reader walks the child, so every artifact is byte-identical, and
     * later stages move readers off the child one at a time; the child is
     * deleted when none is left. `r` is unused.
     *
     * READING THE SET AS BYTES IS r54 E1. The set is reachable only through
     * `pcrec_wcls_set` (kind-checked), and `pcrec_cls_bits`/`_widen`/`_single`
     * refuse this kind by name, because a set confined to U+0080..U+00FF
     * (`é`) renders as a clean 32-byte bitmap of the WRONG bytes, which no
     * range check can see (docs/dev/cls_s3_reader_inventory.md §4).
     *
     * A SPINE WALKER SEES THROUGH IT (`pcrec_ast_seethru`): a lowered class at
     * the head of an `A_CAT` spine used to unroll INTO the spine (`éabc`
     * flattens to five byte elements, and `pcrec_lit_run` reads a five-byte
     * run), and a wrapper that stopped that would move artifacts. */
    A_WCLASS,
    /* [INLINE-C] stage 1b A CALLOUT SITE (docs/design/inline_c/inline_c.md §1;
     * module `callouts`, [M4-CALLOUTS] step 2): the engine calls an
     * `rx_matchfn` here, with a read-only view of the subject, the position
     * and every group, and routes its return through the call-site return
     * table (`src/gen/callsite_rows.h`). Every `(?C` spelling parses to this
     * one kind; the payload is `u.callout` below.
     *
     * WHAT IT IS TO EVERY PASS is its attribute row, picked PER NODE by its
     * width class (`pcrec_ast_row`): a CHECK (the default) adds no text and
     * a `consume` site any text, and both are OPAQUE to a path reader, so no
     * pass may prune a path a site could see (the P7 witness: `(\d+)`
     * possessified before a check moves its answer). It READS every group:
     * a site's view holds the pattern's whole capture array, so every group
     * joins the one marked set (publish-at-close, the `--no-captures` keep
     * set).
     *
     * VM-ONLY, by its registry row's stamp; the hybrid's prefilter declines
     * a callout pattern outright at stage 1b (`pf_admits`). `l`/`r` are
     * unused. */
    A_CALLOUT,
    /* [CHECKERS] U7b AN EXACT SPAN (docs/design/checkers/span_row.md; module
     * `bool-ops`): `A & B & ~C`. `l` is the LEFT OPERAND A, which alone says
     * what text is matched; the filters are `u.span->f[0..n)`, each a body
     * that must (`&`) or must not (`& ~`) match exactly the stretch A took.
     *
     * WHAT IT IS TO EVERY PASS. A fact about the TEXT (widths, nullability,
     * first and last sets, runs) is the left operand's: the node's language
     * is a subset of A's. A fact about which constructs are PRESENT (the kind
     * mask, group offsets, the marked set) reads every filter too. The first
     * path through A is not enough: a filter may reject it, so whatever is
     * proved from "the preferred path wins" must stop here. An `&`-bearing
     * pattern runs on the DFA only, so no VM emitter meets the kind. */
    A_BOOL
} AKind;

/* [DD-14] HOW AN `A_CALL`'s CALLEE REACHES THE ARTIFACT (design §6.2/§6.3).
 * DECIDED BY `src/opt/callgraph.c` FROM THE SCC CONDENSATION, never by the
 * parser: the parser does not have the graph, and "is the target in a cycle"
 * is the eligibility question.
 *
 * The two are NOT two spellings of one lowering — design §6.1 measured that
 * "emit the body once with two linkages" collapses when it is written out —
 * so a pattern may carry both, node by node, and §9.2's SPLICE-vs-LINKAGE
 * `A == B` control over the whole corpus is what holds them to one language. */
typedef enum {
    /* INLINE THE CALLEE'S SUBTREE AT THE CALL SITE. Only legal when the
     * target is NOT in a cycle with this call (a spliced recursive call is
     * an infinite emitter) and the size budget allows it. Wave G. */
    CALL_SPLICE,
    /* EMIT THE CALLEE ONCE AS AN ADDRESSABLE REGION AND JUMP TO IT, with the
     * return label in the RESUME FRAME (§5.1: the frame IS the call record —
     * §5.2 derives, and §5.9's prototype REPRODUCES, the clobber bug a
     * separate `call_stack[]` array has). The default and the only linkage
     * that can express recursion. Wave B+C. */
    CALL_LINKAGE
} CallLink;

/* [INLINE-C] stage 1b WHO A CALLOUT SITE CALLS: the binding rows of
 * docs/design/inline_c/inline_c.md §1.4, first match. Row 1 (`code`, an embedded
 * segment) arrives with module `code-c` at stage 2. */
typedef enum {
    CO_NAME = 1,   /* `(?C"name")`: rx_callout_<name> */
    CO_NUM,        /* `(?C)`, `(?Cn)`: rx_callout_<n> */
    /* [INLINE-C] stage 2 row 1 (`code`): an EMBEDDED SEGMENT, ``(?C`c:
     * ...`)`` (module `code-<lang>`). pcrec writes its
     * function and a file-local binding `<prefix>__code<seg>_ref` in the
     * artifact; the site calls it through that binding like every other
     * row (ONE CALL FORM, Frank 2026-10-27). */
    CO_CODE
} CalloutBind;

/* [INLINE-C] stage 1b one site's binding row (`pcrec_callout_binding`,
 * src/parse/mod_callouts.c), the one answer every reader takes: `symbol` the
 * name the header declares (`is_extern`), `callee` the call's function
 * expression, `user` the view's `user` expression. Arena text. */
typedef struct {
    const char *symbol;
    const char *callee;
    const char *user;
    bool        is_extern;
} PcrecCalloutBinding;

/* [INLINE-C] stage 3 one composed definition's wrapper, as the sites pass
 * reads it (Ctx.defwraps). */
typedef struct PcrecDefWrap {
    int                  no;
    struct Ast          *body;
    const struct RxtDef *def;
    int                  ncallouts;
} PcrecDefWrap;

/* [INLINE-C] stage 1b a site's FIRING CLASS (inline_c.md §1.10): how many
 * times it can fire within one attempt, derived from structure alone. The
 * ordinal is the table's row order and the listing token is
 * `pcrec_callout_class_name`. */
typedef enum {
    CO_CLASS_ONCE_PER_MATCH = 1,   /* <= 1 fire per attempt, a pass IS the match */
    CO_CLASS_ONCE_PER_START,       /* <= 1 fire per attempt */
    CO_CLASS_REPEATED              /* may fire more than once per attempt */
} CalloutClass;

/* [M5.0 stage 1] ONE CODE-POINT INTERVAL, inclusive at both ends
 * (docs/design/utf8_design.md §2.2). The `A_CLASS` payload is a sorted,
 * disjoint, NON-ADJACENT list of these — `lo[i] <= hi[i] < lo[i+1] - 1` — and
 * that invariant is what keeps every consumer simple: a union is a merge, "is
 * this a single character" is `n == 1 && iv[0].lo == iv[0].hi`, and set
 * equality is list equality, so two spellings of one set cannot produce two
 * different artifacts (§2.7.2's second argument against symbolic negation).
 *
 * WHY INTERVALS AND NOT A WIDER BITSET (§2.2): a bitset over 0x110000 code
 * points is 136 KB per class node, and the measured interval counts for the
 * Unicode property classes M5 is heading for are 44 to 770.
 *
 * `unsigned` and not a code-unit type: this is a CODE POINT, whose universe is
 * the ENCODING's (`PcrecEnc.max_cp` — 0xFF for `byte`, 0x10FFFF for `utf8`),
 * never a byte and never a width. */
typedef struct { unsigned lo, hi; } PcrecCpRange;

/* [UCP] U2, [DD-11.5] part 2: A_CTX's truth functions are the rows of ONE
 * declared 9-cell table, src/core/ctxfn.def (docs/design/kit_notes/ctx_span.md §4.2).
 * Bit `3p + q` is the answer when the previous character is `p` and the next
 * is `q`, each 0 (out of the set), 1 (in it) or 2 (absent: no character).
 * The value is derived from the grid; the row's stated HEX must agree. */
#define CTXFN_GRID(a, b, c, d, e, f, g, h, i)                                 \
    ((a) << 0 | (b) << 1 | (c) << 2 | (d) << 3 | (e) << 4 | (f) << 5 |        \
     (g) << 6 | (h) << 7 | (i) << 8)
enum {
#define CTXFN_ROW(name, hex, a, b, c, d, e, f, g, h, i, cls, side, join, neg, role) \
    CTXFN_##name = CTXFN_GRID(a, b, c, d, e, f, g, h, i),
#include "core/ctxfn.def"
#undef CTXFN_ROW
};
#define CTXFN_ROW(name, hex, a, b, c, d, e, f, g, h, i, cls, side, join, neg, role) \
    _Static_assert(CTXFN_##name == (hex), "ctxfn.def row " #name ": the grid "  \
                   "and its stated value disagree");
#include "core/ctxfn.def"
#undef CTXFN_ROW

/* [DD-11.5] P2e (D168 addendum 3) THE CLASS of a context function: what an
 * ANALYSIS needs to know about a context node, as a closed set an analysis
 * switches on with no `default:`. A PIN is a function that passes exactly at
 * one subject edge whatever the neighbours are: its grid is the absent row
 * (START: no previous character, offset 0) or the absent column (END: no
 * next character, offset n) and nothing else. Every other function is
 * CONTEXT, which tells an analysis nothing about where a match starts or
 * ends.
 *
 * DERIVED FROM THE GRID, by equality with the pin's grid, and NOT from the
 * three predicates: "reads absent prev and no membership" also holds for
 * the complement, `(?<=[\s\S])` ("there IS a previous character", grid
 * 1,1,1, 1,1,1, 0,0,0 = 0x03F), which is no pin, and a predicate
 * composition would have called it one. The row's written CLASS column is a
 * statement the build checks against this derivation, HEX's shape. */
typedef enum { CTX_CONTEXT, CTX_PIN_START, CTX_PIN_END } CtxClass;
#define CTXFN_GRID_PIN_START CTXFN_GRID(0, 0, 0, 0, 0, 0, 1, 1, 1)
#define CTXFN_GRID_PIN_END   CTXFN_GRID(0, 0, 1, 0, 0, 1, 0, 0, 1)
#define CTXFN_CLASS_OF(fn)                                                    \
    ((fn) == CTXFN_GRID_PIN_START ? CTX_PIN_START                            \
     : (fn) == CTXFN_GRID_PIN_END ? CTX_PIN_END : CTX_CONTEXT)
#define CTXFN_ROW(name, hex, a, b, c, d, e, f, g, h, i, cls, side, join, neg, role) \
    _Static_assert(CTXFN_CLASS_OF(CTXFN_##name) == CTX_##cls, "ctxfn.def row " \
                   #name ": the written class " #cls " is not the one its "   \
                   "grid derives");
#include "core/ctxfn.def"
#undef CTXFN_ROW

/* The three per-row predicates, COMPUTED from the bits and never written as
 * columns (ctxfn.def's header says why). Each compares two lines of the grid:
 * `cell(p, q)` is bit `3p + q`. */
static inline unsigned ctxfn_cell(uint16_t fn, unsigned p, unsigned q)
{ return (fn >> (3u * p + q)) & 1u; }
/* The absent row differs from the out row: some next value passes or fails
 * differently when there is no previous character than when it is not in C. */
static inline bool ctxfn_reads_absent_prev(uint16_t fn)
{
    for (unsigned q = 0; q < 3; q++)
        if (ctxfn_cell(fn, 2, q) != ctxfn_cell(fn, 0, q)) return true;
    return false;
}
/* One answer of the scan-choice table (src/opt/scan_choice.h): the first row
 * that applies, and the row taken, the first that applies and is not denied. */
struct PcrecScanRow;
typedef struct {
    const struct PcrecScanRow *wants;
    const struct PcrecScanRow *takes;
} PcrecScanPick;
/* Is a node a BOT-family node, the routing's own per-node predicate: `\G`
 * (`gstart`), or a context (`ctx`) whose truth function reads "no previous
 * character" (`^`, `\A`, `(?m)^`)? ONE predicate, asked by three walks: the
 * NFA's (`pcrec_nfa_has_start_anchor`) and the AST's two
 * (`start_anchor_visit`, src/ir/nfa.c, behind `pcrec_start_anchor_of`; the
 * scan forecast's `tree_holds`, src/opt/scan_choice.c), so "has a start
 * anchor" has one definition. */
static inline bool pcrec_bot_node(bool gstart, bool ctx, uint16_t fn)
{
    return gstart || (ctx && ctxfn_reads_absent_prev(fn));
}
/* The absent column differs from the out column. */
static inline bool ctxfn_reads_absent_next(uint16_t fn)
{
    for (unsigned p = 0; p < 3; p++)
        if (ctxfn_cell(fn, p, 2) != ctxfn_cell(fn, p, 0)) return true;
    return false;
}
/* The in row differs from the out row, or the in column from the out column:
 * the function asks a membership question of some side. */
static inline bool ctxfn_reads_membership(uint16_t fn)
{
    for (unsigned k = 0; k < 3; k++)
        if (ctxfn_cell(fn, 1, k) != ctxfn_cell(fn, 0, k) ||
            ctxfn_cell(fn, k, 1) != ctxfn_cell(fn, k, 0)) return true;
    return false;
}
/* [VLOOKBEHIND] One lookbehind branch's width in CHARACTERS, an EXACT range
 * (`pcrec_lbw_lo`, `pcrec_lbw_hi`): `lo == hi` is a one-length branch, `lo <
 * hi` a varying one (vlookbehind.md §5.2). */
typedef struct { int lo, hi; } LookWidth;

/* [CHECKERS] U7b one filter of an A_BOOL: `& body`, or `& ~body` when `neg`. */
typedef struct {
    struct Ast *body;
    bool   neg;
    size_t at;          /* the pattern offset of its `&`, or of a leading `~` */
} AstFilter;

/* [CHECKERS] U7b A_BOOL's payload (span_row.md "Tree"), out of line (K154).
 * The parser's first form can be HEADLESS (`~B`, `~B & ~C`: `l` is then an
 * A_EMPTY standing in for the missing operand); `pcrec_bool_finish`
 * (src/parse/mod_boolops.c) flattens such a chain into the node it filters
 * and refuses the rest, so no pass after the parse meets one. */
typedef struct {
    AstFilter *f;       /* the filters, in pattern order */
    int        n;
    size_t     at;      /* the first `&`, or the `~` of a lone complement */
    bool       headless;/* no operand consumes text (parser's first form) */
    size_t     flag_at; /* where an inline flag was found in force around the
                         * chain (row 2), (size_t)-1 for none */
    bool       flat;    /* another chain's operands were taken into `f`: a
                         * group around the first of them has lost the rest */
} AstSpan;

/* [INLINE-C] stage 1b A_CALLOUT (docs/design/inline_c/inline_c.md §1.1).
 *
 * `bind` picks the callee from the binding rows (§1.4): a NAMED
 * binding is `rx_callout_<name>`, a NUMBERED one `rx_callout_<num>`;
 * either way an `extern const rx_callout_ref` the artifact declares
 * and the user defines. `name` (arena, NUL-terminated, a C
 * identifier with no `__`) is read for `CO_NAME` only, `num`
 * (0..255) for `CO_NUM` only.
 *
 * `consume` is the WIDTH CLASS: false is `W_PRED` (a check: the
 * callee returns 0 or -1, and a positive return traps), true is
 * `W_ANY` (any length, the `consume` attribute). `once` is the
 * user's compiler-checked promise of §1.10 (firing class 1 or 2).
 *
 * `site` is the 1-based textual order among the pattern's sites, and
 * `at` the site's pattern offset (the listing's and the `once`
 * diagnostic's). `fclass`/`tail`/`why` are the FIRING CLASS (§1.10),
 * derived once on the parsed tree by `pcrec_callout_classify`
 * (src/opt/callout.c) before any optimization pass: `fclass` is a
 * CalloutClass, `why` the arena reason text the listing prints. */
typedef struct {
    CalloutBind bind;
    const char *name;
    int         num;
    bool        consume;
    bool        once;
    int         site;
    size_t      at;
    int         fclass;
    bool        tail;
    const char *why;
    /* [INLINE-C] stage 2 `CO_CODE` only (inline_c.md §1.1, §3):
     * `lang` the registered language tag ("c"); `text`/`textlen`
     * the DECODED code bytes (arena, NUL-terminated: PCRE2's
     * doubled delimiters undone);
     * `seg` the 1-based textual order among the pattern's code
     * segments (the generated function is `<prefix>__code<seg>`);
     * `code_at` the pattern offset of the code's first byte, and
     * `code_exact` true when every code byte is the pattern byte
     * at its offset (no doubled delimiter undone), so `code_at`
     * maps the segment onto its source line and column. */
    const char *lang;
    const char *text;
    size_t      textlen;
    int         seg;
    size_t      code_at;
    bool        code_exact;
    /* [INLINE-C] stage 3 (review 2026-10-27-r1-ic2 F38) WHERE THE
     * SEGMENT'S TEXT LIVES, carried on the node rather than read
     * off the target: `src`/`srclen` the pattern text `code_at`
     * indexes (a definition's own, inside a definition), and
     * `file`/`line`/`col`/`esc` that text's source as
     * PcrecEmitIn's `code_*` fields describe the target's.
     * `headers`/`nheaders` the `code-header` lines of a REACHED
     * file the segment came from (NULL/0: the target's own, in the
     * emit input), and `chain` the reach graph's edges that bring
     * the file in (the reviewer's provenance, §5.6). */
    const char *src;
    size_t      srclen;
    const char *file;
    size_t      line;
    size_t      col;
    bool        esc;
    const PcrecCodeHeader *headers;
    int         nheaders;
    /* [INLINE-C] stage 3 THE DEFINITION-SITE VIEW (inline_c.md
     * §1.9): a site inside a composed definition sees the
     * DEFINITION's groups, numbered as the definition numbers
     * them. `view_n` is that view's `ncap` (the definition's group
     * count plus one) and `view_map[k]` the caller-space group
     * number of the definition's group k (`view_map[0]` 0); 0
     * `view_n` is the caller's own view. `view_names` the
     * definition's named groups, numbers in the definition's own
     * space, for its `RX_G_<name>` macros. Written by the composer
     * once the definition's numbers are assigned. */
    int         view_n;
    const int  *view_map;
    const struct NamedGroup *view_names;
    /* [INLINE-C] stage 3 the reviewer's view (§5.6), written by
     * the code port: `trust` "local", "pinned" or the refusal a
     * build would raise (a `code_review` compile records it
     * instead), `flag` a refused character the same way (NULL:
     * none), and the reach graph and file a reached segment's
     * provenance chain is read from (NULL: local). */
    const char *trust;
    const char *flag;
    const struct RxtReach *reach;
    const char *reach_real;
} AstCallout;

/* [DD-13b.W1.3] THE RETENTION PLAN of one delivering call, out of line
 * (`u.call.deliver`, NULL on every plain call) so a plain call does not carry
 * it (K154). `site` is the site name, or the sentinel `"*"` for the flat
 * import, written by the call port. The rest is filled by the composer
 * (src/parse/rxt_compose.c) and read by the emitter at the delivering site's
 * RETURN path. `n` pairs: the callee's own hidden slot `from[i]` is copied
 * into the caller's site slot `to[i]`, as a TRAILED write, BEFORE the ordinary
 * restore puts the callee's slots back.
 *
 * THE COPY IS PER SITE AND SO ARE THE DESTINATIONS: two delivering calls of
 * one definition under two site names are two scopes with two slot sets,
 * which is exactly why the destination cannot be a property of the callee.
 * A plain call copies nothing and costs nothing (D87 rule 5, held at the
 * emitter). */
typedef struct {
    const char *site;
    int         n;
    const int  *from;
    const int  *to;
} AstDeliver;

typedef struct Ast Ast;
struct Ast {
    /* ---- COMMON FIELDS ----------------------------------------------------
     *
     * [D70] Everything here is read or written for structurally UNRELATED
     * kinds, measured by the migration survey (src/core/NOTES.md, "The D70
     * ownership survey"). A field belongs here only because the survey put it
     * here; the default home for anything per-kind is the union below. */
    AKind    k;

    /* NOT A REPEATABLE ITEM (R20/SPEC-1). PCRE2 error 109's other half: a
     * quantifier after this node is an error rather than a repetition of it.
     * It cannot be derived from `k`, which is the whole reason it is a field
     * — a bare option run produces A_EMPTY, and A_EMPTY is ORDINARILY
     * quantifiable (`()*` and `(a|)*` both compile in libpcre2, measured).
     * The arena zeroes, so every node that does not say otherwise is
     * repeatable, which is the safe default.
     *
     * WHY IT IS NOT "produces no atom": the genuinely-lexical constructs
     * produce no atom either and are TRANSPARENT — libpcre2 compiles
     * `a\Q\E*` and `a(?#c)*`, letting the quantifier reach back to the `a`.
     * A bare option run does not: `a(?i)*` is err 109 at the quantifier.
     * That measured boundary is what this flag marks, and both sides of it
     * are pinned in tests/reject/.
     *
     * [D70] CROSS-KIND, so it stays common. It is WRITTEN on A_EMPTY (a bare
     * option run, src/parse/mod_modifiers.c), never propagated: a group
     * whose body is one is repeatable (K124): `pcrec_wrap_bare_anchor` clears it
     * at every group's `)`; and it is READ off an atom of ANY kind by
     * src/parse/parse.c's quantifier check. No union member could hold it. */
    bool     not_repeatable;

    /* K275: this node IS a lookaround as the pattern wrote it, so a quantifier
     * that lands on it follows PCRE2's assertion rule (an unlimited maximum
     * becomes minimum + 1). WRITTEN by `pcrec_look_lower` on whatever node it
     * returns (a lowered lookbehind is an A_CTX, so the KIND cannot say it),
     * cleared by `pcrec_wrap_bare_anchor` at every group's `)` (`(?:(?=a))+`
     * repeats a group, not an assertion), READ only by `p_rep`. */
    bool     look_item;

    /* [CHECKERS] U7b the anchor resolver's summary of this node's text
     * (`EDGE_*`, src/opt/span.c), for its two passes over an `&` program and
     * nothing else. CROSS-KIND: it is stored on a node of every kind, because
     * recomputing it per level is quadratic in the nesting. In the padding
     * after `not_repeatable`, so no node grew. */
    unsigned char edge;

    Ast     *l, *r;

    /* [M6.4.2 / SR-8, D67] THE PRODUCING ROW — the registry row whose port
     * built this node, or NULL for every node the BASE grammar built.
     *
     * D67's shape is "every AST node produced by an RS_MODULE row carries its
     * row's `engines` mask, STAMPED BY THE PRODUCER at construction", and this
     * is that stamp spelled as a POINTER TO THE ROW rather than as a copy of
     * the mask, for the reason this whole registry exists (D24): a copied mask
     * is a SECOND HOME for a registry fact, and the two can drift. The row is
     * also where `why`'s TEXT has to come from — D67 says `why_pos`/`why` come
     * from "the first DFA-excluding node's ROW" — so a mask alone would have
     * needed a second stamp beside it anyway. `pcrec_ast_engines()` below is
     * the one reader, and it is the only thing that may interpret this field.
     * FOR AN A_LOOK the stamp carries the NAME and OFFSET only: its engines
     * are its lowering row's mask (read by the `look-row` row,
     * src/opt/select_engine.c), and an unstamped A_LOOK is a loud internal
     * error at the engine verdict, not a node claiming both engines.
     *
     * NULL MEANS ANY_ENGINE, which is D67 contract note 2's requirement that a
     * FORGOTTEN STAMP FAIL IN THE UNSOUND DIRECTION: the arena zeroes, so a
     * producer that forgets to stamp yields a node claiming both engines, and
     * what catches that is the generic tripwire in
     * tests/registry/registry_check.c (every VM_ONLY row with a producer must
     * refuse `--engine=dfa` by name), not a lucky default.
     *
     * A DISCHARGE MUST NOT LET ITS OUTPUT INHERIT THE DISCHARGED NODE'S STAMP
     * (D67 contract note 3): the discharged node is not copied, its
     * replacement's NEW nodes are born NULL/ANY_ENGINE, and nodes copied from
     * the body keep their own stamps — copying a `\K` must keep forcing. The
     * free discharge (src/opt/atomic.c) is deletion-shaped and satisfies this
     * trivially; `[ENG-CUT]` inherits the rule. Sabotage row S97. */
    const RegRow *reg;

    /* [K110] THE SOURCE OFFSET OF THE STAMP, in the USER's pattern: the byte
     * index `pcrec_ast_stamp` was handed with `reg` (the `(?<=` it opens, the
     * `+` of a possessive suffix). It travels on the node, so every rewrite
     * that keeps the node keeps the offset, and every rewrite that deletes the
     * node (the free atomic discharge, a spliced call) takes the offset with
     * it -- which is what a parse-time `first-wins` counter could not do, and
     * why `RX_ENGINE_WHY` named a construct the tree no longer carried at an
     * offset belonging to another. Without a `reg` it is meaningful on the
     * kinds whose producer writes it: a group, an anchor, a context node.
     * `engine_why`'s offset is the surviving DFA-excluding node's own. */
    size_t        reg_at;

    /* ---- [D70] THE PER-KIND PAYLOAD UNION ---------------------------------
     *
     * D70 (Frank, 2026-08-23): the per-kind fields — existing AND new — live
     * in a TAGGED UNION of per-kind payload structs, keyed by `k` above.
     * `n->u.rep.rmin` carries its ownership in its name, and the accretion of
     * one more top-level field per new module stops here.
     *
     * THE RULE, and it is the decision's operative clause: NO MODULE MAY ADD A
     * NEW TOP-LEVEL PER-KIND FIELD. A new kind adds a union MEMBER. A field
     * joins the common block above only when a survey MEASURES it cross-kind,
     * and the survey is recorded (src/core/NOTES.md) so the next author
     * inherits the measurement rather than repeating the guess.
     *
     * IT IS NOT A CHECKING MECHANISM. C does not police union member access:
     * reading `u.rep.rmin` on an A_CLASS node compiles, and hands you class
     * bitmap bytes. The union buys READING and CONTAINMENT, not enforcement,
     * so D62's discipline governs exactly as before — parse-resolved state,
     * per-field comments, per-field sabotage rows.
     *
     * THE DISCIPLINE THE UNION ADDS, and it is the one rule a writer must
     * carry: A WRITER MAY TOUCH `u.<payload>` ONLY UNDER A KIND CHECK THAT
     * OWNS IT, and a GENERIC COPY OR SANITISE HELPER — one that runs for
     * kinds it does not enumerate — MUST GUARD rather than write
     * unconditionally. The reason is measured rather than stylistic: the D70
     * migration survey found exactly two unconditional per-kind writes on
     * generic paths, and both are now kind-guarded.
     *
     *   - `src/opt/revdet.c`'s `rd_node` cleared A_REP's `revbody`/
     *     `possessive` on EVERY kind it copies. Through `u.rep` that lands on
     *     `u.cls.bits` — `possessive` at `+49` is bitmap byte 9 (`0x48`-`0x4F`)
     *     and `revbody` at `+56..+63` is bitmap bytes 16-23 (`0x80`-`0xBF`) —
     *     so a reversed A_CLASS node loses those bytes. MEASURED on the
     *     unguarded build: the backward walk's class tests become an all-zero
     *     bitmap and the LAST ITERATION'S CAPTURES come back UNSET
     *     (`((H)|I){3}J` on "HHHJ" reports groups unset where both oracles
     *     give (2,3)(2,3)), with the whole-match span unchanged — which is
     *     why only a capture-aware check sees it.
     *   - `src/parse/mod_assertions.c`'s multiline pin ran for all eight of
     *     that port's kinds, harmless only because five of them have no
     *     payload YET.
     *
     * Before the union both writes were merely DEAD; after it, the first is a
     * clobber and the second is a clobber waiting for its payload.
     *
     * THE ARENA ZEROES THE WHOLE ALLOCATION, union included, so every "the
     * arena zeroes, so ..." argument in the comments below still holds
     * verbatim: a node nothing wrote reads as all-zero through whichever
     * member its kind selects. */
    union {
        /* [M5.0 stage 1] A_CLASS: a set of CODE POINTS as sorted, disjoint,
         * non-adjacent intervals (docs/design/utf8_design.md §2.2). It was a
         * 256-bit membership bitmap through [M6.6]; the widening is what lets
         * one representation carry both `[a-z]` and `\p{L}`, and §2.2's second
         * bullet is why the bitmap did not SURVIVE ALONGSIDE it — two
         * representations means two code paths in every consumer and a
         * predicate deciding which.
         *
         * THE BITMAP STILL EXISTS, one layer down, and `pcrec_cls_bits` below
         * is the ONLY thing that makes one. Every byte-tier consumer — the NFA
         * builder's `N_CLASS` states, the VM emitter's interned class tables —
         * wants 32 bytes, and gets them by RENDERING this list at a point in
         * the pass chain where the encoding lowering guarantees every interval
         * is confined to `0..0xFF`. Reading these two fields AS a bitmap is
         * r54 E1's silent miscompile and is why `bits` is gone rather than
         * renamed: the read that committed it no longer type-checks.
         *
         * `iv` IS ARENA-ALLOCATED AND THE NODE DOES NOT OWN IT. Two nodes may
         * share one list (a copy constructor copies the pointer), which is
         * sound because nothing mutates a published list — every producer
         * builds into a `PcrecCpSet` and publishes once.
         *
         * THE ARENA'S ZERO IS `{NULL, 0}`, THE EMPTY CLASS, which is what the
         * all-zero 32-byte bitmap also meant, so every "the arena zeroes, so
         * ..." argument in this header survives the re-layout unchanged
         * (§2.2.3).
         *
         * `branches` is the number of alternation branches rule M folded
         * into this class at its position (src/opt/altnf.c), 0 for a class
         * as written; read it through `pcrec_cls_branches`. It is a fact for
         * the VM island's size comparison, which counts the chain the fold
         * replaced (src/gen/emit_vm.c, review r5 altcode EMIT-3); no answer
         * reads it, so a pass that copies a node and changes its set leaves at
         * worst a stale speed estimate. */
        struct { const PcrecCpRange *iv; int n; int branches; } cls;

        /* [CLS-TREE] S3 A_WCLASS: the code-point set, `cls`'s own
         * representation, published by the lowering from the `A_CLASS` it
         * replaced. A DISTINCT MEMBER so that no reader of `u.cls` names it by
         * accident; read it through `pcrec_wcls_set` only. The byte child is
         * `l`. */
        struct { const PcrecCpRange *iv; int n; } wcls;

        /* A_REP:`l{rmin,rmax}`, rmax == -1 for unbounded. */
        struct {
            int         rmin, rmax;
            bool        greedy;
            /* [ENG-BREP] POSSESSIFIED (A_REP only). Set by src/opt/possessify.c when
             * the eng_brep_design.md §2.2 rule proves that no retreat into this loop
             * can ever produce a match the PREFERRED path does not, so the emitter
             * owes it no resume frames and no giveback.
             *
             * IT IS AN ANNOTATION, NOT A SPELLING. `a{2,4}` and a possessified
             * `a{2,4}` match the same strings by construction — that is the whole
             * claim — so every consumer other than src/gen/emit_vm.c ignores this
             * field, exactly as they ignore A_CAP. In particular src/ir/nfa.c lowers
             * A_REP by replication regardless (§2.8), which is why the prefilter DFA
             * is unchanged and why possessification is a run-time and emitted-size
             * win rather than a compiler-time one.
             *
             * The arena zeroes, so a node nothing analysed keeps its machinery — the
             * sound default, and the reason `--harness=no-possessify` is byte-identity-safe:
             * denying the pass leaves every node in the state it was born in. */
            bool        possessive;
            /* [ENG-BREP] REVERSE-DETERMINISTIC (A_REP only). Set by src/opt/revdet.c to
             * the body's REVERSED AST when engine_m4.md §2.5's rung applies, and left
             * NULL otherwise — so this one field is BOTH the verdict and the artifact
             * the emitter needs, and the three sites that must agree about the rung
             * (vm_cost_rep, vm_count_slots, vm_rep) read one field instead of each
             * re-deciding. Ast.u.rep.possessive's precedent, one rung down.
             *
             * The reversed body is what the emitted backward walk matches: it recovers
             * the previous iteration boundary for a retreat and, per §3.4's corrected
             * derivation, the LAST iteration's captures. Reversal is A_CAT children
             * swapped, recursively; every other node kind reverses to itself.
             *
             * Same annotation-not-a-spelling rule as `possessive`: it changes the
             * emitted machinery and never what the quantifier matches, so every
             * consumer other than src/gen/emit_vm.c ignores it. The arena zeroes, so a
             * node nothing analysed keeps its machinery, which is what makes
             * `--harness=no-revdet` byte-identity-safe. */
            const Ast  *revbody;
            /* [INLINE-C] 1b THE QUANTIFIER'S PATTERN OFFSET, its blame byte
             * (`p_rep`'s `cx->pos - 1`: the `*`, `+` or `?`, or a brace
             * form's closing `}`). `at_known` is true only on a repeat the
             * base grammar parsed: a repeat a definition or a rewrite built
             * has no source text, and its zeroed `at` is not an offset.
             * Read by the callout `once` refusal (src/opt/callout.c), which
             * names the construct that breaks the promise. */
            size_t      at;
            bool        at_known;
            /* [VLOOKBEHIND] stage 2 (vlookbehind.md §6.2.1, ruling G1): a
             * DEFINITION-ONLY `{0}` node, whose body is never matched where
             * it is written and exists to be called or referenced. A fact
             * about the node, not a test of DEFINE's shape. WRITTEN by every
             * builder of such a node (`pcrec_rcport_define`, rxt_compose.c's
             * definitions injection); kept by every pass that copies a node
             * (`*r = *a`). READ by the lookbehind length rule only: libpcre2
             * skips a DEFINE body in a lookbehind's length and checks a `{0}`
             * body, so the bound (`hs`) counts a marked node 0 and the edge
             * walks do not enter it. The arena zero is the `{0}` idiom's own
             * answer. Not emitted: no artifact byte reads it. */
            bool        defonly;
        } rep;

        /* [INLINE-C] 1b A_ALT: the pattern offset of the `|` this node was
         * built at, `at_known` as on `u.rep` (a rewrite's alternation has
         * none). Read by the callout `once` refusal. */
        struct { size_t at; bool at_known; } alt;

        /* A_CAP: 1-based capturing group number. */
        struct { int no; } cap;

        /* [UCP] U2 A_CTX: the context set (code points, sorted disjoint
         * intervals — A_CLASS's own representation) and the truth function,
         * a row of src/core/ctxfn.def's 9-cell table (bit `3p + q`). A row
         * that reads no membership (`^`/`\A`'s SUBJECT_START, `\z`'s
         * SUBJECT_END) carries the empty set (`iv` NULL, `n` 0). */
        struct {
            const PcrecCpRange *iv;
            int                 n;
            uint16_t            fn;
            /* SPELLED AS AN ESCAPE ANCHOR (`\b`/`\B`, `^`/`\A`/`\z`, a `(?m)`
             * anchor), so PCRE2's grammar
             * makes it not directly quantifiable (`\b*` is error 109) while
             * a lookaround-born node is (`(?=a)*` compiles) —
             * `pcrec_is_bare_anchor`'s one reader. Parse-resolved spelling
             * state, D62's field rule; no engine reads it. */
            bool                anchor;
            /* THE LOOKAROUND AS WRITTEN, for a NON-ATOMIC lookaround the
             * parse turned into this node (`(?*a|b)`): the `A_LOOK` the
             * pattern spelled, kept off the tree so no pass walks it. Only
             * `pcrec_callout_sites` reads it, so the `once` rule sees the
             * pattern as written (a rewrite must not hide a construct the
             * user can read). NULL on every other context node. */
            const struct Ast   *written;
        } ctx;

        /* A_EOL carries NO payload. Until [DD-11.5] it and A_BOL shared a
         * multiline field (D62); the parser now resolves `(?m)` into
         * the choice of NODE — `(?m)^`/`(?m)$` are A_CTX rows of
         * src/core/ctxfn.def — so no analysis can match `case A_EOL:` and
         * forget a field (ctx_span.md §4.4, D62 addendum). Since P2e a plain
         * `^`/`\A` is an A_CTX row too (SUBJECT_START). */

        /* A_BREF: the backreference payload. */
        struct {
            /* [M6.5.2] A_BREF ONLY — the CANDIDATE GROUP NUMBERS, ascending, and how
             * many. Filled by the END-OF-PARSE resolution pass (design §5.3), which is
             * the one site that knows both the whole-pattern group count and every
             * declaration of a duplicated name.
             *
             * A SET EVEN WHEN IT HAS ONE ELEMENT, deliberately. A reference to a
             * DUPLICATED name (`(?J)`, design §8) resolves at MATCH time against a run
             * of groups whose numbers are not contiguous — `(?J)(?<a>x)(q)(?<a>y)`
             * gives the name `a` the numbers 1 and 3 — so the emitted shape is an
             * else-if chain over the run in ascending number, taking the first member
             * that is SET. Carrying the set uniformly means `nrefs == 1` is the SAME
             * emitted code path with the chain length at one, rather than a second,
             * rarer, less-tested path.
             *
             * `Ast.u.cap.no` is NOT reused for this: on an `A_CAP` it means "this node IS
             * group k", a different fact, and overloading it would make two facts
             * compete for one field. */
            const int  *refs;
            int         nrefs;
            /* [M6.5.2] A_BREF ONLY — is the compare CASELESS? D62's principle again:
             * node FIELDS encode PARSE-RESOLVED MODIFIER STATE, set from the scoped
             * `(?i)` state in force AT THE BACKREFERENCE, never re-derived downstream.
             *
             * MEASURED (backrefs_design.md §4, axis B): the caselessness is the option
             * in force at the REFERENCE, not at the group. `^(a)(?i:\1)$` matches
             * "aA"; `^(?i:(a))\1$` does not; `^((?i)a)\1$` does not.
             *
             * IT CANNOT FOLD AWAY AT PARSE TIME the way `(?m)`'s sibling
             * `cx->mods->caseless` does for a class (D23): there is no bitmap to widen,
             * because the operand is subject text not known until the match runs. So
             * this field selects WHICH residual seam entry the emitter calls
             * (`$_span_match` or `$_span_match_caseless`) — two entries chosen at emit
             * time, never one entry with a runtime flag, which is D18/D23's rule that
             * an option compiles away.
             *
             * ANY ANALYSIS THAT PATTERN-MATCHES `case A_BREF:` AND DOES NOT READ THIS
             * FIELD reproduces src/opt/possessify.c's pre-D62 bug, and no compiler
             * diagnostic will say so — D62 control 3's accepted residual, covered here
             * and by sabotage row S106. */
            bool        caseless;
            /* [K94] IS UCP IN FORCE AT THE REFERENCE? Read where `caseless` is
             * (mod_backrefs.c) and consulted only with it: it picks which
             * caseless seam entry the emitter calls when the encoding has a
             * distinct UCP one (`PCREC_ENCE_SPAN_CASELESS_UCP`), because
             * emit-side code reads no `cx->mods` (D108). */
            bool        ucp;
        } bref;

        /* [VAR] A_VAR: the caller-variable payload. */
        struct {
            /* THE PARSED EXPANSION (src/core/varexp.c), shared verbatim with
             * the replacement-side consumer: one grammar, one tree, two
             * consumers (variables_common.md §1.3). It carries the selector,
             * the operator, the colon and the operator's WORD; who the
             * selector NAMES is the consumer's question, and in a pattern
             * there is no match yet, so it is always the caller's variable
             * (§1.3, and D121 ruling Q4 accepts both `${v}` and `${!v}` here
             * for that reason). */
            const VarExp *exp;
            /* THE ARTIFACT'S OWN INTERNAL INDEX for this reference's
             * selector, assigned at end of parse by `pcrec_vars_resolve` over
             * `Ctx.var_names`, and NEVER something a caller writes — under
             * Frank's 2026-09-23 by-name ruling (variables_common.md
             * §3.1-§3.2) the caller passes NAMES and the artifact resolves
             * them itself, once per entry call. Two references to one name
             * share a slot, which is what makes `${v}-${v}` compare the same
             * span twice (design §9 Q4). */
            int           slot;
            /* IS THE COMPARE CASELESS? `A_BREF.u.bref.caseless`'s rule, one
             * kind over, and for the identical reason: there is no bitmap to
             * widen at parse time (D23) because the operand is not known
             * until the match runs, so this field selects WHICH residual seam
             * entry the emitter calls (`$_var_match` or
             * `$_var_match_caseless`) rather than setting a runtime flag.
             * D62: read from the scoped `(?i)` state in force AT THE
             * REFERENCE, never re-derived downstream.
             *
             * ANY ANALYSIS THAT PATTERN-MATCHES `case A_VAR:` AND DOES NOT
             * READ THIS FIELD reproduces possessify.c's pre-D62 bug, and no
             * compiler diagnostic will say so — D62 control 3's accepted
             * residual, covered here and by this module's sabotage rows. */
            bool          caseless;
            bool          ucp;       /* [K94] `bref.ucp`'s rule, one construct over */
        } var;

        /* [M6.6.2] A_LOOK: the lookaround payload — THREE FLAGS AND A WIDTH
         * TABLE, i.e. FIVE parse-resolved fields (design §3.1(a')). Every one
         * of them is D62 state: resolved by the parse hook at the position
         * that knows, never re-derived downstream.
         *
         * D70 IS WHY THIS IS A UNION MEMBER AND NOT FIVE MORE TOP-LEVEL
         * FIELDS, and design §3.1's own sketch (which wrote them as
         * `look_behind`, `look_neg`, ...) is superseded in SPELLING and not in
         * content. In particular `int look_widths[]` was sketched as a
         * FLEXIBLE ARRAY MEMBER and is an arena `const int *` here: a flexible
         * array cannot live in a union, cannot be preceded by another member,
         * and would make `sizeof(Ast)` a lie for the zeroing arena that
         * allocates every node at one fixed size. */
        struct {
            /* DIRECTION — false = lookahead, true = lookbehind.
             * WRITTEN by the parse hook (src/parse/mod_lookaround.c, wave
             * B+C for the three `(?=`-side tails, wave D for the three `<`
             * tails). READ by `vm_look` (src/gen/emit_vm.c) and by nothing
             * else — the whole one-reader argument §3.1(a) rests on. Sabotage
             * row S-LA15 ignores it and emits the lookahead shape for a
             * lookbehind. */
            bool        behind;
            /* POLARITY — true = the body must FAIL for the assertion to hold.
             * WRITTEN by the parse hook, READ by `vm_look`. Sabotage row
             * S-LA14 ignores it, and every negative cell goes red. This is the
             * field D62 control 3 names: `case A_LOOK:` without `.neg` is
             * possessify.c's pre-D62 bug in a new construct. */
            bool        neg;
            /* ATOMICITY — true for `(?=` `(?!` `(?<=` `(?<!`, false for
             * `(?*` `(?<*` `(*napla:` `(*naplb:`. It is the whole difference
             * between the two families (design §2.2): the atomic forms commit
             * to the body's FIRST success, the non-atomic ones can be
             * re-entered. WRITTEN by the parse hook, READ by `vm_look`, which
             * emits the shape MINUS the cut when it is false (§3.6).
             * Sabotage row S-LA16 ignores it and always emits the cut. */
            bool        atomic;
            /* THE WIDTH TABLE — the [lo, hi] character range of each
             * TOP-LEVEL branch of the body, in branch order, for a
             * LOOKBEHIND; NULL for a lookahead. Arena-allocated (see the D70
             * note above). [VLOOKBEHIND] stage 1: a pair, not one `int`; a
             * branch with `lo < hi` VARIES and takes the candidate loop.
             *
             * COMPUTED AT PARSE TIME AND STORED, design §3.1(c), for the
             * reason `Ast.u.bref.caseless` is: the REFUSAL in §2.5 has to
             * happen in the module's parse hook — a body pcrec will not
             * compile must be rejected with a pattern OFFSET, not discovered
             * by the emitter — and once the hook has computed the widths,
             * recomputing them downstream is a second derivation that can
             * disagree with the first. The lookbehind width entries
             * `pcrec_lbw_lo`/`_hi`/`_hs` (src/opt/mrl.c; CHARACTERS, the unit
             * 10.46 measures lookbehind length in) are what the judging walk
             * computes them WITH, and both ends must be EXACT: a loose end turns a one-length branch into
             * a varying one (other bytes, and the 255 cap applied where
             * libpcre2 applies none). WRITTEN by the judging walk
             * (src/parse/mod_lookaround.c, at either timing), READ by `vm_look_behind`, the count and cost passes and
             * `pcrec_look_reach_chars` (the lowering row's reach column). Sabotage row S-LA11.
             *
             * [DD-14.LB] `NULL` ON A LOOKBEHIND MEANS **PENDING** (not yet
             * judged), and that is this field's one extra state rather than a
             * second field. Every lookbehind is recorded so (`at` below); the
             * hook judges an OUTERMOST one whose body holds no reference and
             * no call at its close, and every other waits: a body with a
             * reference or a call reads the group table, which
             * `pcrec_callgraph_build` builds over the FINAL tree, and a nested
             * one is judged in its outermost's walk ([VLOOKBEHIND] stage 2).
             * `pcrec_postresolve` (src/opt/postresolve.c) then fills the
             * waiting ones in or refuses. THE THREE STATES ARE DISJOINT AND
             * EXHAUSTIVE: `!behind` -> NULL and `nbranch == 0` (a lookahead
             * has no width rule); `behind && widths` -> resolved; `behind &&
             * !widths` -> pending, `nbranch` already correct. `vm_look_behind`
             * ctx_fails on the pending shape, which is what makes a DELETED
             * post-resolution pass a loud internal error rather than a NULL
             * dereference (sabotage row S-LB1). */
            const LookWidth *widths;
            /* how many entries `widths` holds — the body's top-level branch
             * count, which is `AltInfo.nbr` (PARSE-1) for the body parse.
             * WRITTEN and READ with `widths`; the two are one fact — EXCEPT
             * in the pending state above, where the hook knows the branch
             * count (the parse just produced it) and not the widths, which is
             * exactly why the deferred pass needs nothing but this node. */
            int         nbranch;
            /* [DD-14.LB] THE ASSERTION'S OWN PATTERN OFFSET — the `at` the
             * parse hook was dispatched on, i.e. the offset of the construct's
             * opening `(`. WRITTEN by the parse hook for EVERY A_LOOK, READ by
             * the judging walk when it refuses (the hook's or
             * `pcrec_postresolve`'s), and by its pending driver's ascending
             * order.
             *
             * IT EXISTS BECAUSE `Ast` CARRIES NO POSITION OF ANY KIND
             * (PARSE-1's own note), and a deferred refusal with no offset
             * would be the tier-2 regression D26 forbids: the refusals judged
             * at parse point at the assertion, and the
             * deferred one must point at the same byte or the two timings
             * would be observably different diagnostics for one rule. It is
             * written UNCONDITIONALLY rather than only when pending, because
             * "the offset this construct was parsed at" is a fact about every
             * lookaround and a conditionally-valid field is a field a later
             * reader gets wrong. */
            size_t      at;
            /* [CHECKERS] THE LOWERING ROW that built this node
             * (`pcrec_look_rows`, src/parse/ctxnode.c; checkers.md §2.1):
             * WRITTEN by the row's own action for every A_LOOK it builds,
             * READ ONLY through `pcrec_look_row_of` and then by its columns
             * (the CHARACTERS reach, `pcrec_look_reach_chars`; the engine
             * verdict's `look-row`; the machine builder's erase,
             * `pcrec_look_erased`), never by its position in the table. A
             * POINTER to the row, not the design's index + 1: NULL is the
             * arena's UNDECIDED all the same, and the accessor fails loudly on
             * it at the first reader in pass order (the reach raise). */
            const struct PcrecLookRow *row;
        } look;

        /* [DD-14] A_CALL: the subroutine-call payload — ONE RESOLVED TARGET,
         * ONE SHARED BODY, ONE LINKAGE AND ONE SLOT WRITE SET (design §4.1).
         * The first two are D62 parse-resolved state; the last three are
         * DERIVED ANALYSIS, and design §4.1(d) is explicit that the split is
         * deliberate — `save`/`nsave`/`link` are a fixpoint over the call
         * graph and the parser does not have the graph, so they belong where
         * possessify's and mrl's results belong, not in the parse hook.
         *
         * NOTHING PRODUCES AN `A_CALL` YET. Wave A2 lands the kind and the
         * walker arms with NO producer; the parse hook, the resolver and
         * `src/opt/callgraph.c` are wave B+C's. Every field below therefore
         * names the wave that will first WRITE it, and the arena zeroes, so a
         * node nothing wrote reads `target == 0`, `body == NULL`,
         * `link == CALL_SPLICE`, `nsave == 0`, `save == NULL`. */
        struct {
            /* THE GROUP NUMBER TO RUN. `0` IS NOT "unset": it is THE ROOT —
             * `(?R)`, `(?0)`, `\g<0>`, `\g'0'` — and design §2.4 MEASURED
             * that the root INCLUDES THE ANCHORS (`^(a(?R)?b)$` on "aabb"
             * matches, `\A`/`\z` inside a callee re-assert at the same
             * absolute positions, §3.4(e2)), so this is deliberately a
             * NUMBER and not a pointer to an `A_CAP`.
             *
             * AN INT AND NOT A SET, and that is the field that distinguishes
             * this construct from `A_BREF` (design §4.1(b)): §3.4(c) MEASURED
             * that a call by NAME to a `(?J)` duplicated name runs the FIRST
             * DECLARATION, statically, and does not retry into the run, while
             * a REFERENCE to the same name resolves at match time against the
             * whole run. One number, resolved once.
             *
             * WRITTEN by the end-of-parse resolution pass (wave B+C's
             * `PEND_CALL` rule in `pcrec_bref_resolve`, design §4.2) — the one
             * site that knows both the final group count and every
             * declaration of a duplicated name. The four ports
             * (`pcrec_rcport_num`/`_rel`/`_name` in `src/parse/mod_recursion.c`
             * and `pcrec_brport_g`'s `<`/`'` arms, wave D) only record a
             * `PendingRef`; relatives are already absolute by then, and
             * `(?+0)`/`(?-0)` are the port's own error 126.
             * READ by `pcrec_bref_mark` (`src/opt/atomic.c`, §4.3 — the ONE
             * reader that exists in this wave), by `src/opt/callgraph.c` and
             * by `vm_emit`'s `RX_CALL` site. */
            int         target;
            int         nsave;      /* |W|: see `save` below */
            /* THE RESOLVED CALLEE SUBTREE. SHARED, NEVER OWNED — it is the
             * same `Ast *` that hangs at the callee's own lexical position
             * in this tree, so it is NEVER deep-copied and NEVER freed
             * through this pointer, and a generic copy helper that FOLLOWS
             * it duplicates the callee (src/core/NOTES.md's D70 survey
             * records what each one does).
             *
             * THIS POINTER IS THE AST'S FIRST BACK EDGE and design §4.4's
             * rule governs every reader: A WHOLE-TREE PREDICATE MUST NOT
             * FOLLOW IT — it would recurse for ever on `(a(?1))` and hang the
             * compiler, and it is redundant anyway because the callee is
             * visited at its own lexical position. A SUBTREE-RELATIVE
             * analysis goes through `src/opt/callgraph.c`'s memoised SCC
             * fixpoint. The arms in this wave are where that rule was applied
             * site by site.
             *
             * RESOLVED ONCE AND STORED, `A_BREF.u.bref.refs`'s rule
             * (§4.1(c)): four independent derivations of "which subtree does
             * this call run" would be four chances to disagree.
             * WRITTEN by the same end-of-parse pass as `target` (wave B+C).
             * READ by `callgraph.c`, `pcrec_nullable`, `vm_cost`,
             * `vm_count_slots`, `vm_emit` and — ONLY once
             * `lookaround_design.md` §11 wave A has built it, P13 measured it
             * has not — the character width pair. */
            const Ast  *body;
            /* HOW THE CALLEE REACHES THE ARTIFACT — `CALL_SPLICE` (inline the
             * subtree here) or `CALL_LINKAGE` (jump to one emitted region and
             * return). WRITTEN by `src/opt/callgraph.c` from the SCC
             * condensation and a size budget (design §6.3), NEVER by the
             * parser, which does not have the graph. READ by `vm_emit`, and
             * by `src/ir/nfa.c` in wave G (a SPLICEABLE call has an exact
             * finite lowering; a recursive one does not, §8.3).
             * The arena zeroes to `CALL_SPLICE`, which is the WRONG default
             * in the unsound direction for a recursive callee — so wave B+C
             * sets this for EVERY node before the emitter runs, and wave G's
             * eligibility rule is what may downgrade it. */
            CallLink    link;
            /* [DD-13b.W1.3, D89 addendum point 3] IS THIS CALL A DELIVERING
             * ONE, and under what SITE NAME. The call family is three
             * (addendum 3 closed it):
             *
             *   `(?&name)`        plain — capture-transparent, delivers
             *                     nothing. PCRE2's own meaning (D26), and
             *                     D87 rule 5's zero-cost default.
             *   `(?&site=name)`   deliver `name`'s exports under the scope
             *                     `site`; rows are named `site.group`.
             *   `(?&=name)`       the same with the definition's own name as
             *                     the site.
             *   `(?&*=name)`      deliver them FLAT into the caller's own
             *                     scope; rows are named as exported, and a
             *                     clash with a caller group or another flat
             *                     import is a refusal by name.
             *
             * `delivers` IS WRITTEN ON EVERY `A_CALL`, true and false alike,
             * before selection runs — N3's rule. The arena zero is the
             * UNSOUND direction here: a missed write reads "not delivering",
             * which is delivery that quietly does not happen, and no check
             * downstream can tell it from a site the author never declared.
             * This is `link`'s own situation and gets `link`'s own answer.
             *
             * The site name and the plan are `deliver`'s. */
            bool        delivers;
            bool        cwmax_known;    /* with `cwmax` below */
            bool        nonnullable;    /* with `minw` below */
            /* The plan of a delivering call; NULL exactly when `delivers` is
             * false. */
            AstDeliver *deliver;
            /* `nsave` is |W| — HOW MANY SLOTS THE RETURN RESTORES, and `save`
             * is the ascending list of their INDICES. W is the CALLEE REGION's SLOT
             * WRITE SET: EVERY slot family any node in the callee's
             * transitive body can write, NOT just the captures. Design
             * §5.3a's rule, and it is the row this design has had REFUTED
             * TWICE — the capture-only version lost `SLOT_GROUP<n>_PENDING`
             * (two LOST MATCHES) and `SLOT_CUT_MARK<n>` (six FALSE MATCHES,
             * §5.3b) — so "the captures" is the answer that is measured
             * WRONG, not merely incomplete.
             *
             * SLOTS 0 AND 1 ARE EXCLUDED BY CONSTRUCTION: §3.4(b) MEASURED
             * that `\K` is NOT restored by a return, so the pair of indices
             * that carry it must survive the restore.
             *
             * THE INDICES ARE THE CALLEE REGION'S OWN (design §4.4c). W
             * derived from the LEXICAL occurrence names the LEXICAL copy's
             * slots, and under `CALL_LINKAGE` the emitted callee region's are
             * different numbers — a restore written against the wrong indices
             * is §5.3b's axis-C miscompile arriving by a second route.
             * Counted PER EMITTED INSTANCE (§5.7).
             *
             * WRITTEN by the VM emitter (`vm_publish_saves`, emit_vm.c).
             * Arena-allocated, ascending, shared by a cycle's regions. READ by
             * `vm_emit`'s save/restore emission and charged by `vm_cost` as
             * `2*nsave` of trail. NULL ON AN INLINED CALL (its target has no
             * region): there only `nsave` is set, the splice's own block. */
            const int  *save;
            /* [DD-14 wave B+C] THE THREE DERIVED FACTS A BARE `const Ast *`
             * WALKER CANNOT COMPUTE, cached ON THE NODE rather than in a memo
             * the walker would need a context to reach.
             *
             * WHY ON THE NODE. `pcrec_minw` and `pcrec_nullable` (both
             * src/opt/mrl.c) are bare `const Ast *` walkers with no `Ctx`
             * parameter, so "read callgraph.c's memo" has exactly two
             * spellings: change every call site's signature, or put the memo
             * in a FILE-STATIC — and a file-static is a mutable global, which
             * [TS-1]/[TS-3] test against directly (two threads compiling
             * different patterns at once). The node is the one place both
             * walkers already have in hand and that is private to one compile.
             *
             * EVERY ONE IS WRITTEN SO THE ARENA'S ZERO IS THE SOUND ANSWER,
             * because a walker may legitimately run BEFORE the fixpoint does
             * (`pcrec_minw` is called from src/opt/possessify.c, which runs
             * inside `pcrec_select_engine`, before the graph exists):
             *
             *   `minw`        0 — the least width this callee can consume.
             *                 Zero is `pcrec_minw`'s own SAFE direction (an
             *                 under-estimate prunes less and can never delete
             *                 a live position), so an un-run fixpoint costs
             *                 pruning and never a match.
             *   `nonnullable` false — i.e. "assume NULLABLE". The polarity is
             *                 INVERTED for exactly this reason, and it is the
             *                 whole content of the field's name: `pcrec_nullable`
             *                 answering true is what EMITS the empty-iteration
             *                 guard, so `false` keeps the guard and a wrong
             *                 answer costs a redundant guard, while the other
             *                 polarity's zero would DROP the guard and hang
             *                 the emitted matcher on `(?&g)*` with a nullable
             *                 callee (§2.6). Its published value is
             *                 `minw != 0` (K69: the LEAST fixpoint).
             *   `nsave`/`save` 0/NULL — restore nothing, which is a
             *                 miscompile, and is why they are NOT arena-zero
             *                 safe and why `pcrec_emit_vm` fills them for
             *                 every node before it emits a byte.
             *
             * `cwmax` WAS `maxw` (bytes) UNTIL [M5.0] STAGE 2 RE-AIMED THE
             * FIXPOINT INTO CHARACTERS (utf8_design.md §5.6.2/§5.6.3) — its
             * reader then, module `lookaround`'s fixed-width rule, wanted
             * the number 10.46 measures lookbehind length in (CHARACTERS,
             * §5.6's table: `(?<=[a\x{3b1}])x` compiles at MAXLOOKBEHIND 1),
             * and under `byte` the two units coincide so every published
             * value is numerically what `maxw` published. The paragraph that
             * argued for the pair shape is kept because it is still exactly
             * right: `pcrec_cwmax`'s safe direction is the OPPOSITE of
             * `minw`'s, so a plain `long long cwmax` whose arena
             * zero is `0` would be its SILENT MISCOMPILE — an under-estimated
             * maximum lets a variable-width branch through the lookbehind
             * rule as fixed, which on a NEGATIVE lookbehind is a false match.
             * That is why it is TWO fields and not one: `cwmax_known` is the
             * arena-zero-safe half, exactly as `nonnullable`'s inverted
             * polarity is, and `pcrec_cwmax`'s arm reads `cwmax` ONLY
             * through it.
             *
             * ITS READERS are the global `pcrec_cwmax` (src/facts/endwin.c,
             * startanch.c, and the column's own recurrence). Since
             * [VLOOKBEHIND] stage 2 the lookbehind rule reads the GROUP
             * TABLE instead (`PcrecGroupTab`, references followed), never
             * this field; the character MINIMUM `cwmin` that sat beside it
             * retired with that move.
             *
             *   `cwmax`      the callee's greatest width in CHARACTERS,
             *                VALID ONLY when `cwmax_known`.
             *                `PCREC_W_UNBOUNDED` is a legal value and is the
             *                fixpoint's answer for every callee in a cycle
             *                and every callee that can reach one.
             *   `cwmax_known` false — i.e. "answer PCREC_W_UNBOUNDED". The
             *                arena's zero is the SOUND direction for this
             *                pair for the reason above, so a walker that
             *                legitimately runs before the fixpoint sees the
             *                pre-memo behaviour.
             *
             * WRITTEN by `src/opt/callgraph.c`'s two opaque columns (`minw` —
             * BYTES, the MRL prune's, and `nonnullable` read off it since
             * K69; `cwmax`/`cwmax_known`), through each target's site list,
             * and by
             * `src/gen/emit_vm.c` (`save`/`nsave`, whose SLOT
             * INDICES are the emitter's own layout and exist nowhere else).
             * `minw` (bytes) and the character pair are TWO FACTS for TWO
             * consumers, numerically equal under `byte` — see mrl.c's header
             * for why a unit-parameterised single walk was declined. */
            long long   minw;
            long long   cwmax;
        } call;

        /* [INLINE-C] A_CALLOUT: the payload is OUT OF LINE (`AstCallout`,
         * above), allocated with the node by `node` (src/parse/parse.c), so
         * the widest and rarest payload does not size every node (K154).
         * A copied node shares it, so no pass leaves TWO LIVE nodes on one
         * payload: every writer runs before a pass that copies a callout node
         * for good, and `co_seal_same`'s copies (src/opt/callout.c) go back to
         * the nodes they came from. During that survey a check site is an
         * A_EMPTY whose `u.callout` is NULL. */
        AstCallout *callout;

        /* [CHECKERS] U7b A_BOOL: the filters, out of line for K154's reason.
         * A copied node shares them. */
        AstSpan *span;
    } u;
};

/* [CHECKERS] U7b: `it` over every filter of the A_BOOL `node`, in pattern
 * order. */
#define PCREC_FILTER_EACH(it, node)                                           \
    for (AstFilter *it = (node)->u.span->f, *it##_end_ = it + (node)->u.span->n; \
         it < it##_end_; it++)

/* [K154] ONE NODE PER PATTERN CHARACTER AND ONE PER CONCATENATION, so this
 * size is most of a long pattern's compile memory: a payload wider than the
 * union's widest goes out of line, as `callout` and `call.deliver` do. */
_Static_assert(sizeof(void *) != 8 || sizeof(Ast) <= 96,
               "Ast grew: put the new payload out of line (K154)");

/* The delivery plan of call node `a`: an empty plan for a plain call. */
static inline AstDeliver pcrec_call_deliver(const Ast *a)
{
    return a->u.call.deliver ? *a->u.call.deliver : (AstDeliver){ NULL, 0, NULL, NULL };
}

/* [DD-11.5] P2e the CLASS of context node `n` (an A_CTX): `CTX_PIN_START`
 * for `^`/`\A`, `CTX_PIN_END` for `\z`, `CTX_CONTEXT` for every other row.
 * Derived from the node's truth function (CTXFN_CLASS_OF), never stored, so
 * no producer can build a node whose class disagrees with its grid. */
static inline CtxClass pcrec_ctx_class(const Ast *n)
{
    return CTXFN_CLASS_OF(n->u.ctx.fn);
}

/* Sets bit `c` in the 256-bit membership map `b`. */
static inline void cls_set(uint8_t *b, unsigned c)      { b[c >> 3] |= (uint8_t)(1u << (c & 7)); }
/* True iff bit `c` is set in the 256-bit membership map `b`. */
static inline bool cls_has(const uint8_t *b, unsigned c){ return (b[c >> 3] >> (c & 7)) & 1u; }

/* ---- FNV-1a 32-bit fold (L3-F3, 2026-09-17 code review) ----------------
 * The published FNV-1a constants were open-coded at 9 sites in two files
 * (src/ir/dfa.c's state-interning `dhash`, and src/opt/minimize.c's
 * signature hash until [DFA-MIN-FAST] B2 removed it: minimization no longer
 * hashes) with nothing naming the algorithm. Both folded to the same
 * init/xor/multiply shape; this pair is that shape, not a new one — the
 * arithmetic and evaluation order are unchanged, so this is byte-preserving
 * (neither hash's VALUE reaches an emitted artifact: dfa.c's own comment
 * says the hash picks a probe sequence, never a state number). A caller
 * needing a salted term (dfa.c's per-class-view salt) still open-codes the
 * xor/multiply around `fnv1a_32_mix` — the salt is not part of FNV-1a and
 * must not be folded into this pair. */
/* Returns the FNV-1a 32-bit offset basis (2166136261), the fold's initial
 * accumulator value -- see the banner above. */
static inline uint32_t fnv1a_32_init(void) { return 2166136261u; }
/* One FNV-1a 32-bit step: xor `v` into `h`, then multiply by the FNV prime
 * (16777619); no salting -- a caller needing a salted term does that
 * arithmetic itself, per the banner above. */
static inline uint32_t fnv1a_32_mix(uint32_t h, uint32_t v) { h ^= v; return h * 16777619u; }

/* ---- [M5.0 stage 1] THE CODE-POINT INTERVAL SET (src/core/cpset.c) --------
 *
 * The `A_CLASS` payload's builder and its readers. `cpset.c`'s header carries
 * the whole account — what the representation is, why the builder is
 * arena-backed, and why `pcrec_cls_bits` is the only thing in the compiler
 * that makes a 32-byte bitmap out of a class node. Design:
 * docs/design/utf8_design.md §2.2, §2.1.4, §2.7.1.
 *
 * THE BUILDER IS WRITE-ONLY AND THE PAYLOAD IS READ-ONLY, and keeping them
 * two types is what makes that a compiler-checked fact rather than a
 * convention: a producer accumulates into a `PcrecCpSet` and `publish`es once,
 * and a published `const PcrecCpRange *` can be shared by two nodes because
 * nothing can mutate it in place. */
typedef struct {
    Arena        *ar;
    PcrecCpRange *iv;
    int           n, cap;
} PcrecCpSet;

void pcrec_cpset_init(PcrecCpSet *s, Arena *ar);
/* Union one CLOSED interval in, restoring sorted/disjoint/non-adjacent. */
void pcrec_cpset_add(PcrecCpSet *s, unsigned lo, unsigned hi);
void pcrec_cpset_remove(PcrecCpSet *s, unsigned lo, unsigned hi);
/* `iv` must itself be sorted, disjoint and non-adjacent. */
void pcrec_cpset_add_set(PcrecCpSet *s, const PcrecCpRange *iv, int n);
/* Counts one fold link the fold walk looked at into the work record. */
void pcrec_cpset_visit(const PcrecCpSet *s);
/* The builders' work record, under `PCREC_WALK_TRACE` (`pcrec_walk_trace`). */
void pcrec_cpset_work(const Ctx *cx);
/* The bridge from the byte-tier `pcrec_cls_*[32]` tables (§2.2.2): those
 * tables survive AS BYTES for `\b`'s own consumers and become interval
 * literals for the `\w`/`\W` PRODUCER rows, both rendered from one source. */
void pcrec_cpset_add_bits(PcrecCpSet *s, const unsigned char bits[32]);
/* `negate(S) = [0, max_cp] \ S`, the universe read from the ENCODING. */
void pcrec_cpset_complement(PcrecCpSet *s, unsigned max_cp);
bool pcrec_cpset_has(const PcrecCpSet *s, unsigned c);
int pcrec_cpset_first(const PcrecCpRange *iv, int n, unsigned lo, int *steps);
void pcrec_cpset_publish(PcrecCpSet *s, Ast *a);

/* THE RENDER HELPER (§2.1.4) — the SOLE path from a class node to a 32-byte
 * bitmap, for the six consumer sites BELOW the encoding lowering. Refuses, by
 * `pcrec_ctx_fail`, a node carrying a code point above 0xFF: that is r54 E1's silent
 * miscompile turned into a diagnosed internal error at the site that would
 * have committed it, and §13 obligation 5 is why it is a `pcrec_ctx_fail` and not an
 * `assert`. */
void pcrec_cls_bits(Ctx *cx, const Ast *a, uint8_t out[32]);
/* The same render for the three analyses ABOVE the lowering (§2.5.1's DECLINE
 * rows), which see code points and must not refuse: a node reaching outside
 * the byte range widens to ALL BYTES, the sound direction for both callers'
 * disjointness tests. */
void pcrec_cls_bits_widen(Ctx *cx, const Ast *a, uint8_t out[32]);
/* "Exactly one code point, and it is a byte?" — the code point, or -1. */
int  pcrec_cls_single(Ctx *cx, const Ast *a);
/* The alternation branches rule M folded into class `a` (1 for a class as
 * written), and its setter for the fold's union node. */
int  pcrec_cls_branches(Ctx *cx, const Ast *a);
void pcrec_cls_set_branches(Ctx *cx, Ast *a, int branches);
/* [OPT-LITSCAN] S4 P2 (litscan_s4.md §1.2): is `iv[i..j]` exactly ONE
 * AND-mask cube over the domain [base, base+w)? On success
 * `((x - base) & *care) == *val` is membership for every `x` in that domain.
 * The ONE definition of the byte cube: clskit passes a section's own span,
 * the run facts the absolute byte domain (`base` 0, `w` 256). */
bool pcrec_cube_of(const PcrecCpRange *iv, int i, int j,
                   unsigned base, unsigned w, unsigned *care, unsigned *val);
/* The byte-domain reader: class `a`'s byte set as one cube (K, T) over all
 * 256 bytes, false when it is not one; a singleton is K = 0xFF, a caseless
 * letter K = 0xDF. */
bool pcrec_cls_cube(Ctx *cx, const Ast *a, unsigned char *K, unsigned char *T);
/* [CLS-TREE] S3: the three above refuse an `A_WCLASS` by `pcrec_ctx_fail`, a
 * KIND check and not a range check — see the kind's own comment. This is the
 * one spelling that reaches an `A_WCLASS`'s code-point set, and it refuses
 * any other kind the same way. */
const PcrecCpRange *pcrec_wcls_set(Ctx *cx, const Ast *a, int *n);
/* The loud answer of a walk that can never meet an `A_WCLASS` and would read
 * its SET if it did: a pass above the lowering, or one over a revdet body the
 * lowering leaves byte-level (docs/dev/cls_s3_reader_inventory.md §10 D-1).
 * `who` names the walk in the internal-error text. */
void pcrec_wcls_misplaced(Ctx *cx, const char *who) __attribute__((noreturn));
/* The node a spine walker treats as sitting in slot `a`: an `A_WCLASS`'s byte
 * child, else `a` itself. A lowered class at the head of an `A_CAT` spine
 * unrolled INTO that spine before S3 wrapped it, and every walker that
 * flattens a spine below the lowering descends through this so it still
 * does; `ast_bare`'s group erasure (src/ir/nfa.c) is the precedent. */
static inline const Ast *pcrec_ast_seethru(const Ast *a)
{
    while (a->k == A_WCLASS) a = a->l;
    return a;
}
/* [OPT-LITSCAN] S2a: the emission-contiguous literal run at element `j` of a
 * flattened concatenation — its length (0 below two bytes), bytes to `out`
 * when non-NULL. The one definition every VM reader of a run asks. */
int  pcrec_lit_run(Ctx *cx, const Ast *const *el, int n, int j, unsigned char *out);

/* ---- NFA (priority Thompson) ---- */

typedef enum {
    N_CLASS,   /* consume one byte in cls, goto t1 */
    N_SPLIT,   /* epsilon: try t1 first (higher priority), then t2 */
    N_EPS,     /* epsilon: goto t1 */
    N_EOL,     /* assert end-of-subject or before-final-\n, goto t1 */
    /* [UCP] U2 A_CTX, goto t1: `cls` is the context set's BYTE image (exact
     * by `pcrec_ctx_set_bytes`' precondition) and `ctxfn` its truth function
     * (CTXFN_*). src/ir/dfa.c's closure evaluates it from TWO bits of the
     * context ATOMS — the set's membership bit in the atom of the byte on the
     * LEFT and in the atom of the byte on the RIGHT, in subject order, which
     * make_state's one direction mapping supplies, each side three-valued
     * (out, in, absent) where the row reads absent. `\b`/`\B` are two of its
     * rows ([M6.2] wave B's N_WORDB/N_NWORDB, retired into it) and since
     * [DD-11.5] so are `(?m)^`/`(?m)$` (wave C's multiline kinds, retired
     * into it: src/core/ctxfn.def's MLINE_BOL/MLINE_EOL) and `^`/`\A`/`\z`
     * (the start/end-of-subject kinds N_BOT/N_END, retired into it at P2d:
     * SUBJECT_START/SUBJECT_END, rows that read no set, only an absent
     * side). */
    N_CTX,
    /* [M6.2 wave D] `\G`, goto t1. An ABSOLUTE POSITION TEST like `\A` — it
     * reads no byte and needs no class axis — but against a value that is not
     * known until the match call: `pos == startpos` where `\A` is `pos == 0`.
     *
     * In src/ir/dfa.c that makes it a THIRD closure bit beside `bot_ok` and
     * `eol_ok`/`end_ok`, and a SECOND family of interior start states
     * (`Dfa.s1g[]`), because "this attempt begins at `startpos`" is a
     * start-state property exactly as "this attempt begins at offset 0" is.
     * It never survives a consumed byte — after one transition `pos >
     * startpos` unconditionally — so the worklist closes every successor with
     * the bit clear and mid-pattern `\G` (`a\Gb`) dies in the closure with no
     * special case (assertions_design.md §4.2). */
    N_GSTART,
    /* [K50] "this position is a CHARACTER BOUNDARY of the artifact's
     * encoding", goto t1. The gate `pcrec_nfa_wrap_unanchored` puts in front of the
     * pattern on the self-loop's own re-entry, so that the positions the
     * ENGINE generates are exactly the encoding's boundaries.
     *
     * IT IS `(?m)$`'s SHAPE, not a new mechanism. `(?m)$` is "end of
     * subject, or the byte to the RIGHT is a newline"; this is "end of
     * subject, or the byte to the RIGHT is one this encoding may start a
     * character at". One `end_ok` read, one class-axis read, no direction and
     * no second byte — strictly simpler than `N_WORDB`, which needs both
     * sides.
     *
     * NO NODE OF THIS KIND EXISTS UNDER AN ENCODING THAT PLACES NO
     * RESTRICTION, which is what `byte` is: `PcrecEnc.start_cls` is NULL
     * there, the wrap builds its pre-K50 two-state shape, and every byte
     * artifact is unmoved. A gate whose class were every byte would be a
     * tautology and the builder does not emit tautological assertions. */
    N_CSTART,
    /* [UCP] U3 consume ONE CHARACTER, goto t1: an ASCII byte in `cls`, a
     * whole non-ASCII character whose code point is in `wiv`/`wn`, or (when
     * `bot`) one ill-formed byte, the ⊥ rule (ucp_design.md §3.5). Built only
     * by an ISLAND machine's NFA (`NfaLower.island`), whose every
     * non-ASCII consumer is one of these and whose `N_CLASS` states are
     * ASCII-only; no byte-level NFA holds one. */
    N_WCHAR,
    N_ACCEPT,
    /* [CHECKERS] U2 a CHECKER ROW's node (docs/design/checkers/checkers.md §3.1),
     * goto t1: epsilon-like, it consumes nothing. `chk` indexes the build's
     * checker list; the entry's `side` says which text the checker reads
     * relative to THIS machine's direction (consumed: a lookbehind forward, a
     * lookahead reverse; upcoming: the other two, the one place direction
     * appears in the NFA, as `sides_of` is for N_CTX; span: the stretch
     * between two of these nodes, in either direction), its `pol` whether the
     * node holds when the checker accepts or when it does not. `role` says
     * which end of a span the node is (`ChkRole`). Built only in a build whose
     * record says `look = PRODUCT` (`NfaLower`): one per lookaround whose
     * lowering row hosts it as checker components, two per lowered copy of an
     * `A_BOOL` ([CHECKERS] U7c, `nfa_span`). Placed last so no earlier kind's
     * value moves. */
    N_CHK,
    /* [ENG-TDFA] a MARK, goto t1: a tracked group opens or closes here
     * (docs/design/dfa_engine/tag_design.md section 1). It consumes nothing,
     * asks nothing, and is met only in a finish's NFA (`NfaLower.marks`);
     * `capmark` says which mark it is. */
    N_MARK
} NKind;

/* [CHECKERS] U2 an `N_CHK`'s side and polarity (checkers.md §3.1). */
/* [CHECKERS] U7c SPAN: the checker of an exact span's filter (`A & B`), read
 * over the stretch between its START and TEST nodes, so it has neither a
 * consumed nor an upcoming side and means the same in both directions. */
typedef enum { CHK_CONSUMED, CHK_UPCOMING, CHK_SPAN } ChkSide;
typedef enum { CHK_HOLDS_IN, CHK_HOLDS_OUT } ChkPol;

/* [CHECKERS] U7a an `N_CHK`'s ROLE (span_row.md "The mechanism"): the one
 * node a lookaround lowers to, where its checker is read or its obligation
 * added (CROSS, zero), or one end of an exact span: START adds the checkers
 * of one owning node, TEST judges them. A span role stands exactly on a
 * CHK_SPAN entry (`pcrec_build_dfa`'s entry scan holds it), and `chk` is then
 * the FIRST of the owner's `AstSpan.n` consecutive entries. */
typedef enum { CHK_CROSS, CHK_START, CHK_TEST } ChkRole;

/* [CHECKERS] U2 the CASE MARK of a class edge (checkers.md §5.1): where
 * its case behaviour came from. The first value (zero) is UNRECORDED, never
 * OPEN: no writer exists before U8, so every edge carries it today, and its
 * consumer (the place-walk, U9) fails loudly on it. Ordinal. */
typedef enum { CASE_UNRECORDED, CASE_OPEN, CASE_FILE, CASE_OWN } CaseMark;

/* [CHECKERS] U2 the `look` member of a build's lowering record
 * (`NfaLower`, below): how a lookaround hosted in the DFA as checker
 * components lowers in that build. */
typedef enum {
    NFA_LOOK_ERASE,     /* a checker-hosted lookaround lowers to epsilon */
    NFA_LOOK_PRODUCT    /* ... to an `N_CHK` (the product, §3.1) */
} NfaLook;

/* [CHECKERS] U2 THE BUILD's LOWERING RECORD (docs/design/checkers/checkers.md
 * §3.1, ARCH S26): one record per NFA build CALL SITE, naming how the
 * variant constructs lower in that build. Four members:
 *
 *  - the END MARK's tails (D164 B3, endmark.md §R.2): the tail `$`/`\Z` nodes
 *    (`tails[0..ntails)`, the `end_mark` fact's) build `body`, the tail `T`
 *    read off `\Z`'s definitions row (`pcrec_eol_tail`), with every byte it
 *    consumes marked `NState.tail`; `ntails == 0` builds none (every site
 *    but the rev-end marked builds'). Then the PAIR construction
 *    (`pcrec_nfa_mark_distances`) gives each thread its distance.
 *  - `look`: how a lookaround whose lowering row hosts it in the DFA as
 *    CHECKER COMPONENTS lowers here: ERASE (an epsilon, a superset, today's
 *    lowering and the one every OPTIONAL machine §3.10 declines builds) or
 *    PRODUCT (an `N_CHK` over the build's checker list). Only a row whose
 *    DFA host is the checker reads it (`pcrec_look_erased`); for every other
 *    row the member changes nothing.
 *  - `island` ([UCP] U3; r147/r153 ISLAND-VARIANT, the third variant as a
 *    member, not a builder): an ISLAND build, every `A_WCLASS` one
 *    `N_WCHAR` over its code points and every `A_CTX` whole (ucp_design.md
 *    §3.1), so every DFA built from it is character-stepped.
 *
 *  - `present`: the machines built from this NFA carry the context row
 *    "a character stands before" (`ctx_rows[]`, src/ir/dfa.c), so a start
 *    anchor is read at every position, in both directions. Decided by the
 *    driver's fork (the scan-choice row's cell) for the forward NFA already
 *    built, and handed on to every later build of the attempt; false in the
 *    constant records.
 *
 *  - `marks` ([ENG-TDFA]): NULL on every build but a finish's. There it is
 *    indexed by group number: 0 for a group that lowers to its body alone
 *    (every group of every other build), else 1 + the group's place among the
 *    tracked ones, and the group lowers to `N_MARK`, body, `N_MARK`. A
 *    spliced call's copy of a group never has marks: a call leaves the
 *    caller's groups as they were.
 *
 * Each build site states its record (§3.1's build-site table); none is
 * defaulted. ONE builder reads it (`pcrec_build_nfa`), and the build keeps
 * a copy (`Nfa.lower`), so a later reader (the checker build's "the host's
 * record minus `look`", checkers.md §3.3) reads the record, never a
 * constant. */
typedef struct NfaLower {
    const struct Ast *const *tails;
    int                      ntails;
    const struct Ast        *body;
    NfaLook                  look;
    bool                     island;
    bool                     present;
    const int               *marks;
} NfaLower;

/* [CHECKERS] U2b a CHECKER (checkers.md §3.3): one lookaround body's
 * minimized DFA, CONSTRUCTION-LOCAL (arena-owned for the host build, never
 * emitted or walked on its own: its states fold into the product's
 * identity). Its own byte classes (`clsmap`, `ncls`; they refine the host's
 * alphabet, §3.5), `n` states, `tr[q * ncls + class]` the next state or -1
 * (dead, absorbing), `acc[q]` nonzero when state q accepts, `start` the
 * state before any byte (-1: the body matches nothing). The form (SUFFIX
 * Σ*·X for a consumed side, ANCHORED X for an upcoming one) and the body's
 * direction are the host build's, fixed when it was built
 * (`pcrec_build_min_dfa`, src/opt/dfamemo.c). */
typedef struct PcrecChkMachine {
    int      n, start, ncls;
    uint8_t  clsmap[256];
    int     *tr;
    uint8_t *acc;
    /* [CHECKERS] U2c-3 the body's REACH in BYTES, `w_c` (checkers.md
     * §3.2 item 4): the longest byte string the body matches, from its own
     * NFA (`pcrec_width_walk`), -1 when unbounded. Past `reach` bytes a
     * SUFFIX checker's state depends only on the last `reach` bytes, which
     * is what the projection and the priming window read. */
    int      reach;
} PcrecChkMachine;

/* [CHECKERS] U3 step 3d-A the emitted priming walk's SHAPE, first match
 * over `prime_walk_rows[]` (src/ir/dfa.c; checkers.md step 3d-A): FOLD a
 * one-class table whose row after k bytes is k for every k <= `before`
 * (`row = min(k, before)`, no table read); SYNC some class synchronizing
 * (scan back for its latest byte in the window, walk on from its row);
 * WALK the plain window walk. Named on `PCREC_DFA_BUILD_TRACE`'s priming
 * line as `prime=fold|sync|walk`. */
typedef enum { PCREC_PRIME_FOLD, PCREC_PRIME_SYNC, PCREC_PRIME_WALK,
               PCREC_PRIME_NSHAPES } PcrecPrimeWalk;

/* [CHECKERS] U2b one entry of a build's CHECKER LIST (checkers.md §3.1):
 * the body its machine recognizes, its side and polarity (the ONE home of
 * both: an `N_CHK` carries its index and role, r153 SIDE-POL-TWO-HOMES), and the
 * checker machine, filled by the build site before the subset construction
 * reads it (`pcrec_build_min_dfa`), once per entry.
 * [CHECKERS] U7a its IDENTITY is the pair (`owner`, `operand`): the AST node
 * that owns the body and the body's place among that node's operands
 * (span_row.md "Checker identity"; a lookaround owns one body, operand 0).
 * Never the body: one body under two polarities is two entries. `owner` is
 * also a CONSTRUCTION back-pointer: an obligation or `gchk` component names
 * its entry, so during construction its construct (and its `reg_at`) is
 * reachable. It is not a source-origin record that
 * survives minimization: that is answered by on-demand replay
 * (checkers.md's carried-items table, ORIGIN-LOST, trigger U7/S24). */
typedef struct {
    const struct Ast      *owner;
    int                    operand;
    struct Ast            *body;
    uint8_t                side, pol;    /* `ChkSide`, `ChkPol` */
    const PcrecChkMachine *m;
} PcrecChk;

/* [CHECKERS] U2c-3 THE PRIMING TABLE of one direction (checkers.md §3.6):
 * a DFA over UNPROJECTED tuples of the build's CONSUMED-side checker states
 * (one component per consumed checker, in checker-list order), rooted at the
 * start tuple (row 0: nothing consumed), its transitions each component's
 * own step. Machine-independent (it reads the checker list and the
 * direction only), so ONE table per `Nfa` serves every machine built over it;
 * each machine selects its start state through its own START-INDEX COLUMN
 * (`Dfa.seedcol`, `pcrec_dfa_seed_of`). Built by `pcrec_prime_walk`
 * (src/ir/dfa.c) at its own build-site row; arena-owned. `before` is the
 * window the run-time priming steps (the widest consumed checker's reach in
 * bytes, -1 unbounded). */
typedef struct PcrecPrime {
    int      nrows, ncons, ncls;
    uint8_t  clsmap[256];
    int     *tr;       /* [row * ncls + class] the next row */
    int     *tup;      /* [row * ncons] the row's checker states */
    int      before;
    /* [CHECKERS] r161 COMPLEXITY-3 the projection's walk table (dfa.c
     * `near_table`, checkers.md §3.2 item 4): per NFA state `s`, the
     * consumed-side slots whose `N_CHK` it reaches in fewer than `w_c`
     * bytes, `near_slot[near_off[s] .. near_off[s + 1])`. Per Nfa, like the
     * table. */
    const int *near_off, *near_slot;
    /* [CHECKERS] U3 step 3d-A the walk's two short-circuits, FACTS of the
     * table computed once with it (`prime_walk_facts`, src/ir/dfa.c):
     * `sync[q]` the row every row steps to on class q when q's column of
     * `tr` is one row for every row (q SYNCHRONIZING), else -1; `walk` the
     * shape the one emitted walk takes (`PcrecPrimeWalk`). */
    const int *sync;
    PcrecPrimeWalk walk;
} PcrecPrime;

const char *pcrec_prime_walk_name(PcrecPrimeWalk w);

typedef struct {
    NKind   k;
    uint8_t cls[32];
    int     t1, t2;
    uint8_t loop;        /* star/plus loop-entry split */
    uint8_t exit_is_t2;  /* which edge leaves the loop (greedy: t2) */
    uint16_t ctxfn;      /* N_CTX only: its CTXFN_* truth function */
    /* D164 B3 the match-end mark (docs/design/endmark.md §R.1.2, §R.2): `tail`
     * on an N_CLASS consumed by a LOWERED `$`/`\Z` tail, where each byte adds
     * one to the thread's mark distance; `dist` on an N_ACCEPT, the distance
     * the accept reports (the closure records bit `dist`). Both 0 on every
     * machine built without the mark (a record with no tails). */
    uint8_t tail;
    uint8_t dist;
    /* [CHECKERS] U2 `mark`: an N_CLASS's case mark (`CaseMark`), lowered
     * from its class's AST mark (UNRECORDED until U8's writer, so zero on
     * every machine today). `chk`: an N_CHK's index into the build's
     * checker list, the ONE home of its row: side and polarity are read
     * from `Nfa.chks[chk]` (r153 SIDE-POL-TWO-HOMES: the node's own copies
     * were written by one writer and read beside the entry's, unchecked). */
    uint8_t mark;       /* a `CaseMark`; readers switch on `(CaseMark)st->mark` */
    uint8_t role;       /* an N_CHK's `ChkRole`; zero on every other kind */
    /* One cell for three kinds, each read on its own kind alone; zero on the
     * rest. Three cells made the state 80 bytes, not 72, and `a{8000}` 3.5 %
     * dearer to compile (r416 F6). */
    union {
        int chk;        /* an N_CHK's, above */
        int opens;      /* on an N_EPS of a finish's NFA: 1 + the loop head whose
                         * body it enters without passing the head (`X+` over one
                         * body); 0 on every other N_EPS */
        int capmark;    /* an N_MARK's mark: 2 * the group's place among the
                         * tracked ones, + 1 for its close */
    };
    /* [UCP] U3 an island machine's NON-ASCII set: the code points an
     * `N_WCHAR` consumes as whole characters, or the set an `N_CTX` reads
     * (its ASCII part is `cls`). The interval list is the AST's own (shared,
     * never copied); NULL/0 on every byte-level state. `bot`: an `N_WCHAR`
     * also consumes one ill-formed byte (the unanchored wrap's loop only). */
    const PcrecCpRange *wiv;
    int     wn;
    uint8_t bot;
} NState;

typedef struct {
    NState *st;
    int     n, cap;
    int     start;
    /* [OPT-K] THE ANCHORED START — the state a match's OWN first byte is read
     * from, as opposed to `start`, which for an ENG_UNANCH machine is the
     * lowest-priority self-loop `pcrec_nfa_wrap_unanchored` puts in front of it.
     *
     * IT IS A FIELD AND NOT A SHAPE TEST. `docs/design/offset_k_skip.md` §3
     * needs to walk the pattern's own prefix, and the alternative — "the start
     * is a SPLIT whose t2 is an all-bytes N_CLASS looping back to it" — is a
     * second statement of `pcrec_nfa_wrap_unanchored`'s construction that a change
     * to the wrap would silently invalidate. `pcrec_build_nfa` sets it equal
     * to `start`, so an UNWRAPPED machine (ENG_ATTEMPT's, and the reverse
     * machine) answers correctly without anyone having to remember to. */
    int     anch_start;
    /* [OPT-REVEND] L0 THE ERASURES THIS BUILD APPLIED (`NFA_ERASED_*`,
     * docs/design/locate_finish.md §1.2, LR-G3): each arm of the lowering
     * that WIDENS the machine's language past the pattern's records itself
     * here — a lookaround erased to epsilon, an atomic group made
     * transparent, a counted repeat collapsed. Exactness is then a RECORDED
     * fact of the machine, `erased == 0`, rather than a list of known
     * erasures a reader must keep in step with the lowering
     * (asked by name, `pcrec_scan_says`). Reset by each build. */
    unsigned erased;
    /* [CHECKERS] r153 ISLAND-VARIANT the build's LOWERING RECORD
     * (`NfaLower`), copied by each build: `lower.island` ([UCP] U3: non-ASCII
     * text is consumed only by `N_WCHAR`, whole characters, and context sets
     * keep their non-ASCII members, so every DFA built from it is
     * character-stepped) and `lower.look` (a construction input the DFA memo
     * keys, src/opt/dfamemo.c) are its members, read here; the checker build
     * reads the whole record (checkers.md §3.3). Its `tails`/`body` point
     * into the attempt's AST. */
    NfaLower lower;
    /* K179 the NFA's machine is OPTIONAL (a build input, `pcrec_build_nfa`'s
     * last argument): its state-cap crossing is a plain refusal with no
     * [SEL-1] record (`decline_kinds[]`, row `nfa-states`). */
    bool optional;
    /* [CHECKERS] U2 the build's CHECKER LIST length: the number of checker
     * entries it made (checkers.md §3.1), the ONE definition. A checker's
     * SPAN pair is two `N_CHK` nodes for one entry, so the node count is not
     * `nchk`; the invariant is `nchk != 0` iff some state is `N_CHK`
     * (asserted at `pcrec_build_dfa`'s entry scan). Zero on every build until
     * the product row is admitted; a non-zero list makes the DFA build bypass
     * the memo (§3.2 item 6). Reset by each build. `chks[0..nchk)` the list
     * itself (arena; `chkcap` its capacity), written by nfa.c's checker arm. */
    int nchk;
    PcrecChk *chks;
    int chkcap;
    /* [CHECKERS] r195 R1-1: the (owner, operand) -> entry index over
     * `chks[]`, an open-addressing table (arena; `chkmapcap` slots, a power
     * of two, each 0 or entry index + 1), so the per-copy lookup of a hosted
     * node is O(1) rather than a scan of the list. Written by nfa.c's
     * checker arm alone; reset with `nchk`. */
    int *chkmap;
    unsigned chkmapcap;
    /* [CHECKERS] U2c-3 this NFA's PRIMING TABLE (`PcrecPrime`), built once
     * by the first machine build over it that has a consumed-side checker
     * (`pcrec_build_min_dfa`); NULL before that and on every NFA without
     * one. Reset by each NFA build, with the checker list. */
    const PcrecPrime *prime;
} Nfa;

/* [OPT-REVEND] L0 the erasure kinds `Nfa.erased` records (src/ir/nfa.c). A
 * relaxation added later (a backreference, a variable, a call in a cycle,
 * locate_finish.md §7.1) adds its bit in the arm that applies it. */
enum {
    NFA_ERASED_LOOK   = 1u << 0,   /* a lookaround lowered to epsilon */
    NFA_ERASED_ATOMIC = 1u << 1,   /* an atomic group lowered transparently */
    NFA_ERASED_COUNT  = 1u << 2,   /* a counted repeat collapsed (X{m,n} -> X{min(m,1),}) */
    /* [INLINE-C] 1b a callout site lowered by its width class (a check to
     * epsilon, a `consume` site to any bytes): a relaxation, since a vetoing
     * site removes paths the machine keeps (inline_c.md §1.8) */
    NFA_ERASED_CALLOUT = 1u << 3
};

/* ---- [INLINE-C] stage 1a THE PER-KIND ATTRIBUTE ROW (src/core/kindrow.def;
 *      docs/design/inline_c/inline_c.md §1.8) ----
 *
 * One row of kind-level facts per `AKind`, read by the pass families that
 * used to decide them arm by arm: the text/width readers read `text`, the
 * path-pruning readers `path`, the marked set `reads`, the prefilter
 * lowering `erase`, the never propagation `never` (`pcrec_never_by_row`
 * below; today the split derivation, src/opt/derive.c). The column meanings are kindrow.def's header. A reader
 * whose answer depends on the node or its context keeps its code and reads
 * the row for the kind-level part; the arm inventory of which readers read
 * which column is docs/dev/lanes/ic1a_report.md. */
typedef enum { KTEXT_ZERO, KTEXT_OWN, KTEXT_ANY } KindText;
typedef enum { KPATH_TRANSPARENT, KPATH_GATE, KPATH_OPAQUE } KindPath;
typedef enum { KREADS_NONE, KREADS_REFS, KREADS_TARGET, KREADS_ALL } KindReads;
typedef enum { KNEVER_NO, KNEVER_ANY, KNEVER_EVERY, KNEVER_BODY, KNEVER_NODE } KindNever;
typedef struct {
    KindText  text;
    KindPath  path;
    KindReads reads;
    unsigned  erase;   /* the NFA_ERASED_* bit its lowering records; 0 exact */
    KindNever never;   /* how its never bit follows from its children's */
} KindRow;

/* THE ROWS ARE IN AKind ORDER: each row's position is asserted, so the table
 * reads like the enum and a misplaced row names itself. */
enum {
#define KIND_ROW(kind, text, path, reads, erase, never) KIND_ROW_AT_##kind,
#include "core/kindrow.def"
#undef KIND_ROW
    KIND_ROW_COUNT
};
#define KIND_ROW(kind, text, path, reads, erase, never)                       \
    _Static_assert((int)(kind) == (int)KIND_ROW_AT_##kind, "core/kindrow.def: " \
                   "the row for " #kind " is not at its AKind position");
#include "core/kindrow.def"
#undef KIND_ROW

/* The row of kind `k`. The switch is built from kindrow.def with -Wswitch
 * raised to an ERROR here, so a kind without a row fails to compile in every
 * translation unit (and a duplicated row is a duplicate case label): the
 * table is complete by construction, and together with the position
 * assertions above its row count is the kind count. */
#pragma GCC diagnostic push
#pragma GCC diagnostic error "-Wswitch"
static inline KindRow pcrec_kind_row(AKind k)
{
    switch (k) {
#define KIND_ROW(kind, text, path, reads, erase, never)                       \
    case kind: return (KindRow){ KTEXT_##text, KPATH_##path, KREADS_##reads,    \
                                 (erase), KNEVER_##never };
#include "core/kindrow.def"
#undef KIND_ROW
    }
    /* unreachable for a valid kind; the row every reader treats as unknown */
    return (KindRow){ KTEXT_ANY, KPATH_OPAQUE, KREADS_NONE, 0, KNEVER_NODE };
}
#pragma GCC diagnostic pop

/* The row node `a` reads. Per NODE, not per kind, so a kind whose rows differ
 * by a node field has one place that picks: A_CALLOUT's width class
 * (inline_c.md §1.8), where a `consume` site's TEXT is ANY (the callee may
 * consume bytes between its neighbours) and a check's is its kind row's ZERO;
 * and A_LOOK's NEVER, NO for a negative lookaround (a negative lookaround of
 * a never body always holds) where the kind row's is BODY. Every other kind
 * has one row. */
static inline KindRow pcrec_ast_row(const Ast *a)
{
    KindRow r = pcrec_kind_row(a->k);
    if (a->k == A_CALLOUT && a->u.callout->consume) r.text = KTEXT_ANY;
    if (a->k == A_LOOK && a->u.look.neg) r.never = KNEVER_NO;
    return r;
}

/* `pcrec_ctx_fail` is declared with the other Ctx entries further down;
 * repeated here because `pcrec_never_by_row` below calls it. */
void pcrec_ctx_fail(Ctx *cx, size_t pos, const char *fmt, ...)
     __attribute__((noreturn, format(printf, 3, 4)));

/* Whether a node can NEVER match, from its row's NEVER column and its
 * children's never bits: `any` (some child is never) and `every` (every child
 * is; a one-child kind passes its body's bit as both; a leaf passes false
 * for both). The never family's ONE propagation (span_arms §14.3 D-9). A
 * NODE row has no row answer: its reader keeps the node's own code and never
 * asks here, so reaching here with one is a loud internal error. */
static inline bool pcrec_never_by_row(Ctx *cx, KindNever n, bool any, bool every)
{
    switch (n) {
    case KNEVER_NO:    return false;
    case KNEVER_ANY:   return any;
    case KNEVER_EVERY: return every;
    case KNEVER_BODY:  return every;
    case KNEVER_NODE:
        pcrec_ctx_fail(cx, 0, "internal error: a NODE row reached the never "
                       "propagation; its reader keeps the node's own code");
    }
    return every;   /* unreachable: -Wswitch */
}

/* ---- [OPT-K] the offset-k walk and selection bounds (src/facts/kset.c; the
 *      selection is the kit's window family, memfn/src/window.c, since
 *      prefix_k.c retired at D172 S2 commit 6) ---- */

/* How far past offset 0 the walk looks. It is a WALK bound and not a tuning
 * knob: past ~two dozen bytes a fixed-width prefix is vanishingly rare and
 * the frontier has almost always either accepted or fanned out. The k-SET
 * cap below is the one that bounds emitted work.
 *
 * How many (offset, byte-set) tests one skip may carry — the k-set cap. Four
 * is the note's §4.6: the third and fourth verify are already below the
 * model's noise on every corpus pattern, and each one is emitted text and a
 * branch on the candidate path.
 *
 * [LIM-1] (D90, 2026-08-30): both generated from src/core/limits.def, the
 * single derivation `pcrec --list-limits` dumps — values unchanged (24, 4). */
#define PCREC_LIMIT_INTERNAL_H(name, value, unit, kind, override, anchor, desc, default_name) \
    enum { name = (value) };
#include "core/limits.def"
#undef PCREC_LIMIT_INTERNAL_H

/* [CHECKERS] r147 CAP-NARROWED's general form: EVERY limits.def row's ID,
 * so a table naming a limit names its row (`PCREC_LIMIT_ID(PCREC_MAX_...)`)
 * rather than a narrowed copy of it, and reads it through ONE accessor,
 * `pcrec_limit_value` (src/core/limits.c). Generated from the full row
 * macro, so a new row has an ID with no edit here. */
#define PCREC_LIMIT(name, value, unit, kind, override, anchor, desc, home) \
    PCREC_LIMID_##name,
typedef enum {
#include "core/limits.def"
    PCREC_LIMID_N_
} PcrecLimitId;
#undef PCREC_LIMIT
#define PCREC_LIMIT_ID(name) PCREC_LIMID_##name
/* MEASURED (make strict): gcc's enum-widening extension picks an UNSIGNED
 * underlying type for PCREC_MINW_MAX's enumerator (1LL << 40 exceeds
 * UINT_MAX, and gcc's "smallest sufficient type" rule prefers unsigned for
 * a non-negative value out of int range) — every comparison and arithmetic
 * use across this tree (mrl.c, callgraph.c, emit_vm.c) assumes `long long`,
 * so `-Wsign-compare` fires at all eleven of them. One correction, at
 * generation, rather than a cast repeated at every use site: rebinding the
 * name to a cast of itself is standard C's self-referential-macro rule
 * (C11 6.10.3.4) — the inner occurrence is not re-expanded, so it resolves
 * to the ENUM CONSTANT the include above just declared, cast once. The
 * 2^40 value is still spelled exactly once, in limits.def; this is a TYPE
 * fix, not a second numeric source. PCREC_W_UNBOUNDED (below) is unaffected
 * by construction — it is already only ever a macro alias of this name. */
#define PCREC_MINW_MAX ((long long)PCREC_MINW_MAX)

/* ---- DFA (priority subset construction) ---- */

/* [UCP] U2 (ucp_design.md §2.4) THE CLASS AXIS IS A PER-MACHINE TABLE OF
 * CONTEXT SETS, and a byte's context is its ATOM.
 *
 * [M6.2] waves B/C and K50 built the axis as a fixed partition of FOUR named
 * values — UPC_PLAIN / UPC_WORD / UPC_NL / UPC_NOSTART — read off a priority
 * if-chain over two global sets and one encoding set. That was exact only
 * because the three sets were DISJOINT ("a newline is not a word character").
 * A_CTX brings arbitrary sets, several per machine, and they need not be
 * disjoint: `(?<=\$)\d+(?:\.\d{2})?\b` reads `{$}` and `\w`, a vowel
 * lookbehind beside `\b` reads V ⊂ W, and the if-chain would silently
 * collapse V∩W into W. So the axis is now DATA:
 *
 *   - `Dfa.ctx[]`, the machine's ORDERED list of distinct context sets
 *     (src/ir/dfa.c's contributor table fills it: every A_CTX set in NFA
 *     order, then the newline set, then the encoding's non-start set);
 *   - a byte's ATOM is its membership vector over that list, bit i for entry
 *     i; `Dfa.atomvec[]` holds the realized vectors SORTED, so atom 0 is the
 *     empty vector — "in no set", which is also what an ABSENT side (start or
 *     end of subject) reads as;
 *   - `upc_of_class` is a table read of `Dfa.catom[]`, and every per-context
 *     array (`DState.up[]`, `Dfa.s1u[]`/`s1g[]`) is indexed by atom.
 *
 * THE OLD FOUR ARE THE ATOMS OF THE LIST {word, newline, non-start} — vectors
 * 0, 1, 2, 4 in that sorted order — so a machine whose list is exactly that
 * (or any prefix-preserving subset of it) interns the same states in the same
 * order and emits the same tables; the identity gate over every class-axis
 * artifact is the check (ucp_design.md §6 U2). Overlap is handled by
 * construction: V∩W, W∖V, V∖W and neither are four atoms.
 *
 * `UPC_PLAIN` keeps its name as atom 0. `PCREC_MAX_CTX_ATOMS` (limits.def)
 * bounds the realized count; a machine over it is declined, never
 * truncated. */
enum { UPC_PLAIN = 0 };


/* One closure of a pre-set under one class-axis context. */
typedef struct {
    int     *list;     /* priority-ordered N_CLASS state ids (arena) */
    int      nlist;
    uint8_t  accept;   /* match ends here */
    /* [CHECKERS] U2b (checkers.md §3.2 items 1, 5) two columns a
     * checker-free machine leaves zero/NULL, so its bytes cannot move:
     * `pay[i]`, the PAYLOAD id of thread `list[i]` (its pending obligations
     * and, on a tentative accept, the bytes read since it: dfa.c's payload
     * table; NULL when every thread's payload is the empty one), and
     * `adist`, the distance in BYTES of the accept `accept` reports (the
     * match ended `adist` bytes before this position; forward the first
     * certain accept in priority order, reverse the least). Read outside
     * dfa.c through `pcrec_dfa_view_adist` (PR-4's accessor). */
    int     *pay;
    int      adist;
    /* [CHECKERS] r153 REV-EDGE (checkers.md §3.4, "The EDGE ACCEPT"):
     * the accept this view reports at the reverse walk's TERMINATION at
     * subject position 0, where every pending (lookbehind) obligation
     * resolves as if its checker died. 0 = the same as (`accept`, `adist`),
     * the value on every forward and every checker-free machine, so their
     * bytes cannot move; else 1 + the edge distance. Read only through
     * `pcrec_dfa_view_edge`. */
    int      edge;
} DView;

/* [CHECKERS] r154 ACCEPT-TWO-HOMES THE ONE ORDER of a view's accept
 * OUTPUT (checkers.md §3.2 item 5): `accept`, then `adist`, then the EDGE
 * ACCEPT, as stored; 0 = the same output. The intern table (dfa.c's
 * `view_same`) and minimization's initial partition (src/opt/minimize.c)
 * both key on it, so a new accept member joins here, once, and both see it.
 * An all-zero view is the "accepts nothing" key. */
/* [CHECKERS] u2efix (r164 R-4) the accept output's POSITION members alone:
 * the distance and the EDGE accept, for a reader that compares the accept
 * value its own way (scanedge.c's `member_ok`) and the positions here. */
static inline int pcrec_dview_dist_cmp(const DView *a, const DView *b)
{
    if (a->adist != b->adist) return a->adist < b->adist ? -1 : 1;
    if (a->edge != b->edge) return a->edge < b->edge ? -1 : 1;
    return 0;
}

static inline int pcrec_dview_accept_cmp(const DView *a, const DView *b)
{
    if (a->accept != b->accept) return a->accept < b->accept ? -1 : 1;
    return pcrec_dview_dist_cmp(a, b);
}

/* True when the view accepts anything: its output differs from the all-zero
 * "accepts nothing" key, by the order above (r155 ACCEPT-2: read by
 * minimization's filter and the never-match walk behind
 * `pcrec_dfa_accepts_nowhere` (K178), so no accept member is listed by hand
 * at either). */
static inline bool pcrec_dview_accepts(const DView *v)
{
    const DView none = {0};
    return pcrec_dview_accept_cmp(v, &none) != 0;
}

/* ... and THE ONE HASH of it, view `u`'s salted mix into `h`; the product
 * members join only where nonzero, so a checker-free machine's probe
 * sequences are the pre-product ones. The salt is not part of FNV-1a and
 * stays open-coded (fnv1a_32_mix's header says why). */
static inline uint32_t pcrec_dview_accept_hash(uint32_t h, const DView *v, int u)
{
    h = fnv1a_32_mix(h, (uint32_t)v->accept + 0x9e37u + (uint32_t)u * 0x2545u);
    if (v->adist) h = fnv1a_32_mix(h, (uint32_t)v->adist);
    if (v->edge) h = fnv1a_32_mix(h, (uint32_t)v->edge + 0x7f4au);
    return h;
}

typedef struct {
    /* [M6.2 wave B, generalized in wave C] THE CLASS VIEWS — the SAME pre-set
     * closed once per class-axis context (assertions_design.md §3.5/§3.6).
     * `up[UPC_PLAIN]` is the base view every pre-wave site meant by "the
     * state's list" and "the state's accept bit".
     *
     * They are SECOND LISTS rather than second interned states, and that is
     * the one structural choice worth understanding before editing anything:
     *
     *   - `eolvar`/`endvar` are POSITION views: they apply at two positions
     *     out of n, so an indirection through a per-state table costs nothing
     *     and an interned variant state is the natural spelling.
     *   - a class view is decided by the byte at EVERY position, and the
     *     class of that byte is already in a register for the transition
     *     lookup. Interning it as a variant state would put a second table
     *     read on the hot path for a choice the transition row can BAKE IN.
     *
     * So `tr[c]` is built from `up[upc_of_class(c)]`, and the only thing left
     * over is the ACCEPT bit — which is why §3.6's class-indexed accept table
     * exists and nothing else does. Every view's accept equals
     * `up[UPC_PLAIN].accept` on every state of a machine with no `\b` and no
     * `(?m)$` (there is no context node to gate, so the closures
     * coincide), so that table is not emitted and the artifact does not move.
     *
     * The OTHER half of the context — the class of the byte already CONSUMED
     * — is not a field at all. It is carried implicitly: two pre-sets that
     * differ in it close differently wherever it matters, so they intern
     * apart, and where it does not matter they intern together, which is the
     * merge a separate field would have to forbid. */
    DView   *up;       /* [UCP] U2: `Dfa.natoms` views, indexed by atom (arena) */
    int      eolvar;   /* EOL-variant state (the eol_ok=true closure of the same
                          pre-set: correctly priority-pruned accept + threads),
                          used at EOL positions; -1 = identical to this state */
    /* [M6.2 wave A] END-variant state: the (eol_ok, end_ok) = (T,T) closure,
     * used at `pos == n` only. -1 means "IDENTICAL TO THE EOL VIEW" — NOT
     * "identical to this state", and the difference is the whole of R30 E3.
     * The chain a consumer must walk is therefore two links:
     *     view(st, pos == n) = endvar >= 0 ? endvar
     *                        : eolvar >= 0 ? eolvar : st
     * Canonicalizing against the base instead would make every eol-differing
     * state of every `$`-bearing pattern intern a live endvar, and a
     * `\z`-free pattern's artifact would stop being byte-identical — the
     * exact opposite of the zero-regression property this convention buys.
     * tests/codegen/run_endvar_identity.sh is the check that says so. */
    int      endvar;
    /* [CHECKERS] U2b the GLOBAL checker vector `gchk` (checkers.md §3.2
     * item 4): the interned tuple of the consumed-side checkers' states, part
     * of the state's identity; 0 on a machine with no consumed-side checker
     * (and the start tuple on one with). Construction-only, and NOT zeroed
     * by minimization in general (r153 GCHK-ZERO-CLAIM): only a rebuild that
     * merges states (`nparts < n`) starts from zeroed storage; a machine of
     * at most one state, one with no merge, and an unminimized one keep
     * their tuples. No reader after construction exists; U2c's priming
     * reader must not rely on either value. */
    int      gchk;
    /* [CHECKERS] U2d THE PHASE AND THE SWITCH (checkers.md §3.9), present
     * only on a REVERSE machine with an UPCOMING-side checker (a lookbehind):
     * `phase` is part of the state's identity (PCREC_PHASE_ADMIT, the zero
     * every other machine's states carry, or PCREC_PHASE_RESOLVE: below
     * `search_from`, where no new accept may be made); `twin` is the switch
     * `SW`, a labelled PARTIAL transition from an ADMIT state to its RESOLVE
     * twin, encoded 1 + the twin's index, 0 = no switch (STOP: the twin is
     * the dead state, or the state is RESOLVE, or the machine has no phase).
     * Both are minimization inputs (the phase in the initial partition,
     * `SW` a label) and both survive it. Read through `pcrec_dfa_phase` /
     * `pcrec_dfa_twin`. */
    uint8_t  phase;
    int      twin;
    int     *tr;       /* [ncls] target dfa state or -1 = dead (arena) */
    /* [ENG-TDFA] RF-4 THE OPERATIONS OF A STEP: per cell of `tr`, the id of
     * the operation list the step runs, 0 = none (arena; NULL = no step of
     * this state runs one, which is every state of every machine but a
     * finish). Read through `pcrec_dfa_step_op` alone. The one site that
     * merges states keeps it (src/opt/minimize.c); the others refuse a machine
     * that has one: the scan-edge pass (`pcrec_dfa_has_ops`; its edge would run
     * a chain's steps without their lists) and the memo (`Dfa.org`). */
    int     *op;
    /* [ENG-TDFA] per cell of `tr`, the step's ORIGIN RECORD (`PcrecOrigins`);
     * NULL on every machine but a finish, whose slot analysis is its one
     * reader. Arena. */
    int     *org;
    /* [ENG-TDFA] a finish's FINAL READINGS once it has registers
     * (src/opt/mark_regs.c), in place of accepts: the id of what the marks are
     * where the walk ends here, by the class of the byte at the end, then where
     * that is the text's last newline (`ncls`), then at the text's end (`ncls` +
     * 1); -1: it does not end here so. The minimizer never merges two states
     * whose readings differ. NULL on every other machine. Arena. */
    int     *read;
    /* [OPT-5] THE SCAN EDGE (src/opt/scanedge.c, docs/spec/tuning.md S2.18).
     * A maximal run of states that differ only in HOW MANY bytes of one fixed
     * class SET have been counted is collapsed into ONE edge on the run's head,
     * and the emitter writes it as an address-only-dependent bounded scan loop
     * instead of `span` data-dependent table steps.
     *
     * `scan_span` IS THE PRESENCE FLAG AND ITS ZERO IS "NO EDGE". A
     * class-shaped presence flag would have made "class 0" the default,
     * which is a live class on every machine. Both `DState` constructors give
     * that zero: src/opt/minimize.c's rebuild `calloc`s, and src/ir/dfa.c's
     * `make_state` `memset`s — the LATTER was added by this row and is a bug
     * fix, because `Dfa.st` is REALLOC'd and every other field of a state
     * happens to be assigned unconditionally. A field a state may
     * legitimately NOT have is the first one that notices. Its other two
     * values:
     *   > 0   count at most this many bytes, then the state is `scan_next`
     *   -1    UNBOUNDED (the state's own class-S self-loop: `*` and `+`)
     *
     * The other fields are meaningless when `scan_span == 0` and are not
     * read there. When a BOUNDED edge exists, `tr[c]` is set to -1 (dead) for
     * every class `c` in `scan_set` and those cells are NEVER READ: the
     * emitter runs the scan before the step, and the scan consumes every byte
     * of the set's classes the bound allows, so the step can only ever be
     * reached on a byte of some class OUTSIDE the set. See the pass's own
     * header for the whole argument, which is what licenses DELETING the
     * run's interior states from the table. Read the set through
     * `pcrec_scan_has`; one class is the set of size one ([SCANEDGE-SET]). */
    int      scan_span;
    uint8_t  scan_set[32];  /* the byte CLASSES the scan counts (bit per class id) */
    int      scan_next;  /* the state after `scan_span` bytes (-1 == dead) */
    /* [OPT-5] THE PERIOD OF THE COUNTED SEQUENCE, and it is 1 on every edge
     * this compiler builds (manager ruling R3, 2026-08-31, from Frank's
     * "isn't a loop over a static string just a memcmp: `(?:ab){1,100}`").
     * The general shape is a chain whose advance classes CYCLE with period
     * k — k singleton classes being a STRING, whose body is a counted loop
     * of constant-length compares — and `scan_set` is that sequence's
     * element 0.
     *
     * THE FIELD IS HERE AND THE SEQUENCE IS NOT, which is the honest half of
     * the ruling's own "if a period field genuinely complicates STEP 1, skip
     * it and say so". A period-k edge needs k CLASSES, which is an arena
     * array plus a length on a `DState` that is `realloc`'d at a fixed size,
     * and every reader of `scan_set` would change shape for a producer that
     * does not exist (D77). What this field buys at zero cost is that the
     * criterion's OUTPUT is already a periodic sequence rather than a single
     * class baked into the representation: period-k is then a criterion
     * extension plus a new axis-I body object, and the refusal stays clean
     * either way — a chain whose mid-period states disagree about their exit
     * target is not scan-shaped and takes the ordinary walk. Every emitter
     * site asserts it is 1 rather than assuming it. */
    int      scan_period;
} DState;

/* [ENG-TDFA] RF-4 the operation list the step of state `st` on cell `c`
 * runs, 0 = none: the one read of `DState.op`. A reader that takes a
 * self-loop for a stay asks `pcrec_dfa_stays_same` on a machine that can
 * have one. */
static inline int pcrec_dfa_step_op(const DState *st, int c)
{
    return st->op ? st->op[c] : 0;
}

/* Is byte class `cls` one of the classes state `st`'s scan edge counts? */
static inline bool pcrec_scan_has(const DState *st, int cls)
{
    return st->scan_span != 0 && (st->scan_set[cls >> 3] >> (cls & 7) & 1);
}

/* [OPT-5] `PCREC_MAX_SCAN_EDGES` — how many scan edges one machine may carry
 * — is NOT declared here. It is a `limits.def` row (home INTERNAL_H, D90),
 * generated by the X-macro include above, exactly as `PCREC_OFSK_MAX_SET`'s
 * own per-artifact emitter budget is. It has to be one number because the
 * PASS spends it (src/opt/scanedge.c, taking the longest chains first) and
 * the EMITTER's fixed array is sized by it (src/gen/emit_dfa.c) — an emitter
 * array one short of what the pass chose would silently drop an edge whose
 * states the pass had already deleted. */

/* [UCP] U2 one entry of a machine's context-set list (`Dfa.ctx[]`). `row` is
 * the contributor-table row (src/ir/dfa.c) that put the set there — ONE row:
 * since [DD-11.5] retired the newline row, no set is read by two rows — which
 * is what the non-start reader finds its entry by and what the
 * reference-build knob filters on. */
typedef struct {
    const char *name;     /* the contributor row's name ("ctx", "nostart") */
    const char *desc;     /* one line: what this set is */
    int         row;      /* the contributor row that put this set here */
    uint8_t     bits[32]; /* the set's byte image */
    /* [UCP] U3 an island machine's set in code points (NULL/0 elsewhere, and
     * on the `nostart` row, whose non-ASCII membership is the ⊥ rule's) */
    const PcrecCpRange *iv;
    int         niv;
} PcrecCtxSet;

/* [CHECKERS] U2c-3 a machine's DECLINE FACTS (checkers.md §3.10), each one
 * derivation stored with the machine and read by the reader whose hazard it
 * names, never a stand-in:
 *   resolves      the build has an UPCOMING-side checker: on the reverse
 *                 machine, a RESOLVE phase below `search_from` (rev-end)
 *   dist_accepts  some RUN-reachable accepting view carries `adist != 0`
 *                 (view-aware, K174): the match end is not the accepting
 *                 position (cover's walk depth)
 * The third, `primed` (its start depends on more than the byte before: the
 * seed and reseed sites), is the start-index column's and is read off it
 * (`pcrec_dfa_primed`, r161: the machine fact, not the checker list's).
 * All false on every checker-free machine. */
typedef struct {
    bool resolves, dist_accepts;
    /* [NEVER-MATCH] K178 no RUN-reachable view accepts (the same walk as
     * `dist_accepts`, from the live starts: an infeasible start-index cell
     * is no start). Derived on EVERY machine at the build, before any pass
     * rewrites `tr`; read through `pcrec_dfa_accepts_nowhere`. False = no
     * proof, so a zeroed record claims nothing. */
    bool accepts_nowhere;
    /* D164 B3 THE TIE FACT (endmark.md §R.1.2): on a tagged REVERSE machine,
     * some RUN-reachable view accepts at two mark distances (the same walk
     * again: K261). Derived at the build, before any pass rewrites `tr`;
     * minimization keeps it (it merges only states of equal accept output).
     * False elsewhere. */
    bool ties;
    /* [CHECKERS] U2e-2 r175 ANSWERS-2: on a `resolves` machine, the
     * population `dist_accepts` is a fact about, per state: 1 where a
     * REVERSE run reads that state as a view (`pcrec_dfa_edge_views`).
     * Written by `pcrec_build_min_dfa` on the minimized machine, BEFORE any
     * pass rewrites `tr` (the scan-edge pass deletes a chain's interior
     * from the table, and the walk over `tr` would then miss the chain's
     * members); read by the emitter's edge guard, fold and table. NULL
     * elsewhere. Arena. */
    const uint8_t *edge_read;
    /* [CHECKERS] U3 3d-B R-2 `s0-fresh` (`pcrec_dfa_s0_fresh`): on a PRIMED
     * forward machine, every reachable configuration whose state is `s0`
     * has `s0` as its fresh primed start. Written by `pcrec_build_min_dfa`
     * after the machine's last minimization and before any pass rewrites
     * `tr`; false = no proof (a zeroed record claims nothing). */
    bool s0_fresh;
    /* r208 FACT-1: `s0_fresh` is false because the walk's bound was exceeded
     * (`pcrec_dfa_s0_fresh_over_budget`), not because a configuration failed;
     * read by the trace (`s0_fresh=budget`) and product_check only. */
    bool s0_fresh_budget;
} PcrecDfaFacts;

typedef struct {
    DState  *st;       /* heap (realloc'd) */
    int      n, cap;
    int      ncls;     /* number of byte equivalence classes */
    uint8_t  clsmap[256];
    uint8_t  rep[256]; /* representative byte per class id */
    int      s0;       /* start state where there is no context byte at all */
    /* [M6.2 wave B, generalized in wave C] MECHANISM 4's seed
     * (assertions_design.md §3.8): the INTERIOR start states, one per
     * class-axis context of the byte the walk has already passed —
     * `s[startpos-1]` for the forward machine, `s[end]` for the reverse one.
     * `s1u[UPC_PLAIN]` is what the pre-wave code called `s1`.
     *
     * `s0` covers "there is no such byte" (start of subject for the forward
     * machine, end of subject for the reverse one), which is neither a word
     * character nor a newline, so `s0` needs no twins of its own.
     *
     * All three are the same state whenever the machine carries no assertion
     * that reads the consumed byte, because the closures then coincide and
     * intern together — which is what keeps every existing artifact's start
     * dispatch a compile-time constant. */
    int      s1u[PCREC_MAX_CTX_ATOMS];
    /* [M6.2 wave D] `\G`'s own interior start states: the SAME class-axis
     * family as `s1u[]`, closed with the `\G` bit SET (assertions_design.md
     * §4.2). The three reachable start states of that section's table are
     * therefore `s0` (`start == 0`, which implies `start == startpos` since
     * an attempt loop never runs below `startpos`), `s1g[]`
     * (`start == startpos > 0`) and `s1u[]` (`start > startpos`).
     *
     * Equal to `s1u[]` entry for entry on every machine with no N_GSTART —
     * the bit gates nothing there, so `pcrec_build_dfa` does not even close
     * the extra views and assigns the same interned ids. That is what keeps
     * every pre-wave artifact's start dispatch and `start_max` string
     * unmoved, by construction rather than by a flag test in the emitter. */
    int      s1g[PCREC_MAX_CTX_ATOMS];
    /* True when this machine was built with a CLASS AXIS that the emitter's
     * class-indexed text must serve — i.e. its context list carries an A_CTX
     * set (`\b`, a one-character lookaround) or the newline set (`(?m)^/$`).
     * The encoding's non-start set alone does NOT set it, as K50's gate never
     * did. It is the flag every emitter site that must choose between the
     * pre-wave text and the class-indexed text reads, and it is derived from
     * the context list rather than from any state's contents so the two
     * emitters cannot disagree about which shape they are in.
     *
     * Named `wordctx` through wave B, when `\b` was the only customer. */
    bool     clsctx;
    /* [UCP] U2 THE CONTEXT-SET LIST (ucp_design.md §2.4), per machine, as
     * data: `nctx` distinct sets in contributor order, each with its name and
     * one-line description so a listing is a plain read of it. Filled and
     * reset by `pcrec_build_dfa` on every build (a `Dfa` is reused). */
    int      nctx;
    PcrecCtxSet ctx[PCREC_MAX_CTX_SETS];
    /* The machine's ATOMS: `natoms` realized membership vectors over
     * `ctx[]`, sorted ascending (atom 0 is the empty vector, the absent
     * side's context), and every byte class's atom. `upc_of_class` reads
     * `catom[]`; nothing re-derives an atom from a byte. */
    int      natoms;
    uint32_t atomvec[PCREC_MAX_CTX_ATOMS];
    uint8_t  catom[256];
    /* [UCP] U3 THE ISLAND (ucp_design.md §3, T4 row 1): set when the NFA
     * holds an `N_WCHAR` or a context set with a non-ASCII member, i.e. when
     * no all-byte form is exact. Then every byte >= 0x80 is ONE class
     * (`isl_na`); a non-ASCII CHARACTER is one of `nchr` CHARACTER ATOMS, the
     * realized membership vectors (`chrvec`, bit j = in `iset[j]`) over the
     * machine's `niset` distinct non-ASCII sets, plus the two ⊥ atoms
     * (`chr_bots`: an ill-formed byte this encoding may start a character
     * at; `chr_botn`: one it may not). `chrctx[a]` is atom a's CONTEXT atom.
     * Each state's `tr[]` then has `ncls + nchr` cells: the byte classes,
     * then one target per character atom; `tr[isl_na]` is never stepped
     * (the walk decodes every byte >= 0x80) and holds PCREC_DFA_DEAD.
     * False and unread on every other machine. */
    bool     island;
    int      isl_na;
    int      niset;
    struct { const PcrecCpRange *iv; int n; } iset[PCREC_MAX_CHAR_STEP_SETS];
    int      nchr;
    uint32_t chrvec[PCREC_MAX_CHAR_STEP_ATOMS];
    uint8_t  chrctx[PCREC_MAX_CHAR_STEP_ATOMS];
    int      chr_bots, chr_botn;
    /* The non-ASCII code space as `nseg` segments: `seg_lo[t]` is segment
     * t's first code point (ascending, `seg_lo[0] == 0x80`), `seg_atom[t]`
     * its character atom (arena). The emitter's one atom lookup. */
    int             nseg;
    const unsigned *seg_lo;
    const uint8_t  *seg_atom;
    int      maxstates;/* engine-dependent cap (R1 A-3): table-mode machines
                          afford far more states than ones written as code */
    bool     raisable; /* an option raises `maxstates` (--max-dfa-states-goto): the
                        * build site's, set by `pcrec_build_min_dfa`, cleared
                        * where the table entries bind first. Chooses the
                        * refusal's text only. */
    /* [ENG-ABS] IS THIS MACHINE OPTIONAL, i.e. may the compile continue
     * without it? False on every machine the ENGINE needs — the forward and
     * reverse pair, ENG_ATTEMPT's single machine — and true only on the
     * anchored MATCH-HERE machine, which is a FORM the emitter may or may not
     * select (docs/design/dfa_engine/anchored_match_unwrapped.md §5.2).
     *
     * It is read at exactly one place: `intern`'s two "pattern too complex"
     * sites, where an optional machine RECORDS the overflow and returns
     * instead of `pcrec_ctx_fail`ing. That keeps `[SEL-1]`'s own record and both
     * diagnostics character-for-character unchanged, and it is why a pattern
     * that compiles today cannot start failing because an optional machine
     * did not fit. */
    bool     optional;
    /* [ENG-ABS] Set when an OPTIONAL machine hit a cap: by `pcrec_build_dfa`'s
     * DECLINE frame, the one writer, after the decline exit (`dfa_decline`,
     * any cap, mid-closure or not; [CHECKERS] U2c-2). The machine is then
     * partially built and must not be emitted; the emitter's
     * axis-G candidate reads this (through `Job.anchored_ok`) and selects the
     * search-and-filter fallback. Never set on a mandatory machine — that
     * path still `pcrec_ctx_fail`s. */
    bool     overflowed;
    /* D164 B3 IS EVERY ACCEPT CELL A DISTANCE SET (docs/design/endmark.md
     * §R.3): `DView.accept` holds bit d for each mark distance d that can
     * accept there, where an untagged machine holds 0/1, i.e. the set {0}.
     * Set by `pcrec_build_dfa` from its NFA (an `N_ACCEPT` with `dist > 0`
     * exists only in a machine built with the end mark lowered), so it is a
     * fact of the build, never a caller's claim; the four sites that COMPARE
     * two accepts compare values on every machine, and every other reader
     * tests truth. False on every machine a non-F2 artifact carries, which
     * the build checks (an untagged machine with a value above 1 is an
     * internal error). */
    bool     tagged;
    /* D164 B3 `mark_prio`'s PROBE (endmark.md §R.1.4): set by the caller
     * before an unpruned build of the lowered anchored machine; the build then
     * records in `prio_seen` bit c for every pre-set END closure holding two or
     * more distances whose priority-first distance is c. Read nowhere else. */
    bool     prio_probe;
    uint8_t  prio_seen;
    /* [FINDALL-NEXT] I0 THE NOTEMPTY START ROOT (findall_iter.md §3.3): set by
     * the caller before the build of the find-all iterator's retry machine.
     * Every START state is then the start closure with its ACCEPTING threads
     * removed and with no accept pruning -- the empty matches at the start
     * are rejected and every lower-priority non-empty thread continues, which
     * is "the preferred match among the non-empty ones" -- and is closed with
     * `\G` true, because the retry runs at the search's own start. Every
     * state after the first byte is the ordinary construction's. An INPUT, so
     * `pcrec_build_min_dfa`'s memo keys on it; the build never writes it. */
    bool     notempty;
    /* [CHECKERS] U2c-3 THE START-INDEX COLUMN (checkers.md §3.6), the
     * generalization of `s1u[]`: `seedcol[row * natoms + u]` is the start
     * state of a scan whose bytes before it drove the build NFA's priming
     * table (`Nfa.prime`) to `row` and whose previous byte has context atom
     * `u` (-1: dead). Row 0 is the start tuple, so row 0's entries ARE
     * `s1u[]`. `nprime` 0 and `seedcol` NULL on a machine with no
     * consumed-side checker, whose column is `s1u[]` itself. A remapped ROOT
     * of minimization and of the scan-edge pass (§3.2 item 5). Read only
     * through `pcrec_dfa_seed_of`. Arena. */
    int      nprime;
    int     *seedcol;
    /* [CHECKERS] U2c-3 THE MACHINE-FACT RECORD (checkers.md §3.10): what a
     * DECLINE reader asks of the machine, derived once by the build. */
    PcrecDfaFacts facts;
    /* [CHECKERS] r162 CHECKS-2 A TEST-ONLY LEVER: set by `pcrec_build_dfa`
     * on a checker-product build when the environment names
     * PCREC_DFA_HASH_COLLIDE, it makes every state hash to slot 0, so every
     * intern lookup probes every state and the KEY COMPARE alone keeps
     * states apart (the phase in the key: an ADMIT and a RESOLVE state of
     * equal content). product_check's `collide` pass is its one reader;
     * quadratic intern, never set on a default build. */
    bool     hash_collide;
    /* K193 the elements this machine's states hold, as `intern` charged them
     * (the step memo's size follows it), the NFA states its closures
     * visited and the open-loop chain cells they read (both printed by
     * `PCREC_DFA_BUILD_TRACE`). */
    long long stored, walked, links;
    /* K271 what the build has cost so far, in closure steps (`build_work`,
     * src/ir/dfa.c), a memo hit's the first build's: bounded on a one-pass
     * search's machine, printed by the trace on every one */
    long long work;
    /* [ENG-TDFA] a finish's origins and starts; NULL on every other machine
     * (set by the build of an NFA with marks). Arena. */
    struct PcrecOrigins *org;
    int     *tab;      /* hash table (heap) */
    size_t   tabcap;
} Dfa;

/* [ENG-TDFA] A FINISH'S ORIGINS (docs/design/dfa_engine/tag_design.md section
 * 1): where the threads of each state came from, which is data about a STEP
 * and no part of a state's identity.
 *
 * A thread of a state is an entry of one of its VIEWS. A finish reads one view
 * for each context atom of the next byte (view = the atom), one where that
 * byte is the text's last newline (`natoms`) and one at the text's end
 * (`natoms + 1`), which nothing steps from and only the accept is read of.
 * Views are kept apart here also where their lists are equal, since their
 * threads can have come by different ways. `pcrec_fin_view` gives a view's
 * list.
 *
 * A record is the target state, then for each view, for each entry and last
 * for its accept, a pair: the PLACE IN THE PRE-SET the thread started from
 * (the i-th thread of the source view that the byte moves; -1: this view does
 * not accept) and the CHAIN of marks it crossed since. Places, never source
 * threads, because equal pre-sets share one record (`step_target`'s memo).
 * Record 0 is the dead step's, a lone -1. */
typedef struct PcrecOrigins {
    bool       has_nl;      /* the pattern reads a last newline: each row has one
                             * more cell, `Dfa.ncls`, the step over it */
    int        nlcls;       /* the class of the newline */
    const int *rec, *off;   /* record r: rec[off[r] .. off[r + 1]) */
    int        nrec;
    const int *chain;       /* chain k: chain[2k] its parent, chain[2k+1] the mark
                             * crossed last; chain 0 is the empty one */
    int        nchain;
    uint8_t   *entered;     /* by state: PCREC_FIN_* */
    /* the state a walk starts in and that start's record, by the byte before
     * it: [0] none, [1 + atom]. Row 1 is the retry after an empty match, which
     * may not match empty itself; -1: no walk starts so. */
    int        start[2][1 + PCREC_MAX_CTX_ATOMS];
    int        startrec[2][1 + PCREC_MAX_CTX_ATOMS];
} PcrecOrigins;
/* How a walk enters a state: not at all (a view of another state, never a
 * walk's own), at the text's end only, or where bytes may follow. */
enum { PCREC_FIN_NEVER, PCREC_FIN_LAST, PCREC_FIN_ROW };

/* The cells of one row of `d`: its byte classes, an island's character atoms,
 * a finish's step over the last newline. */
static inline int pcrec_dfa_ncell(const Dfa *d)
{
    return d->ncls + (d->island ? d->nchr : 0) + (d->org && d->org->has_nl);
}

/* Does state `s` stay where it is on cell `cell` of its row (0 to
 * `pcrec_dfa_ncell`: a byte class, an island's character atom, or a finish's last
 * newline)? The one spelling of that question. A step INTO a state named otherwise (a start, the head of a
 * chain) is another question and does not come here. */
static inline bool pcrec_dfa_stays(const Dfa *d, int s, int cell)
{
    return d->st[s].tr[cell] == s;
}

/* The same, by a step that runs operation list `list`: what a loop over such
 * steps has to ask on a machine whose steps can write (`pcrec_dfa_step_op`). */
static inline bool pcrec_dfa_stays_same(const Dfa *d, int s, int cell, int list)
{
    return pcrec_dfa_stays(d, s, cell) && pcrec_dfa_step_op(&d->st[s], cell) == list;
}

/* View `w` (`PcrecOrigins`) of a finish's state `s`. */
static inline const DView *pcrec_fin_view(const Dfa *d, int s, int w)
{
    const DState *b = &d->st[s];
    if (w < d->natoms) return &b->up[w];
    const int e = b->eolvar >= 0 ? b->eolvar : s;
    if (w == d->natoms) return &d->st[e].up[d->catom[d->org->nlcls]];
    return &d->st[b->endvar >= 0 ? b->endvar : e].up[UPC_PLAIN];
}


/* ---- compile context ---- */

/* engine selection (D7): assertion-free patterns use the O(n) unanchored
 * forward + reverse-DFA engine with table-driven emission; patterns with
 * ^/$ stay on the per-start attempt engine (states as code) for now */
enum { PCREC_ENG_ATTEMPT, PCREC_ENG_UNANCH };

/* [M4.5b] engine_m4.md §5.1: selection's answer, computed by a PASS
 * (src/opt/select_engine.c) rather than by compile.c's old inline `if`.
 * `hosts` uses the registry's own ENGM_* vocabulary (§5.1), which is what
 * makes SR-8 a consumption rather than a new schema. */
typedef struct {
    /* ENGM_* mask: the engines that can run the pattern if its groups are no
     * reason. Without the DFA in it, something other than the groups needs the
     * VM. Read by `finisher_rows[]` and by the finish (src/opt/mark_finish.c). */
    unsigned    hosts;
    /* THE TABLE'S ROWS (`finisher_rows[]`, src/opt/select_engine.c) that finish
     * match-here and the search, and in the two fields after it their engines:
     * all four are written by its `finisher_set` alone, in selection and, where
     * the built machines move an answer, by `pcrec_finisher_settle`. NULL (and
     * 0) is unwritten. */
    const struct FinisherRow *by[2];
    unsigned    chosen;     /* exactly one ENGM_* bit: who writes the public entries and
                             * finishes a match-here */
    /* [ENG-TDFA] U4d WHO FINISHES THE SEARCH, exactly one ENGM_* bit
     * (docs/design/dfa_engine/fixcap_design.md section 4.2): `chosen`'s value,
     * or ENGM_DFA beside a VM's match-here where the artifact is a SPLIT. Read
     * by the caller's side as
     * `cand_finish_of(cx, CAND_ASK_BODY)`, by both sides as `pcrec_fit_split`. */
    unsigned    search;
    /* T3's row (`pflw_rows[]`, src/core/compile.c): the language of the VM's
     * prefilter and its reason, asked in selection (`pcrec_prefilter_language`).
     * NULL where the attempt has no forward scan, and so no prefilter. */
    const struct PflwRow *pflw;
    const char *why;        /* the forcing construct, for the stamp and F7 */
    size_t      why_pos;    /* pattern offset of it */
    bool        prefilter;  /* §6: is a DFA prefilter emitted alongside */

    /* [OPT-4] WHICH LANGUAGE THAT PREFILTER WAS BUILT FROM (K39;
     * docs/design/prefilter_count_independence.md). False = the pattern's own
     * (exact) language; true = the COUNT-COLLAPSED superset, every `A_REP`
     * with `rmin > 1 || rmax > 1` lowered as `X{min(m,1),}`.
     *
     * SELECTION DECIDES IT (`pflw`'s row, above) AND THE DRIVER WRITES IT,
     * with the machines (`src/core/compile.c`'s build gate): it says what was
     * BUILT, so an attempt whose exact build refuses was never collapsed. It
     * rides on `EngineFit` rather than on `Job` so that the emitter reads the
     * prefilter's KIND and its LANGUAGE off one struct, in one place —
     * `<PREFIX>_VM_PREFILTER` and `<PREFIX>_VM_PREFILTER_LANG` are two readers
     * of one derivation (D81).
     *
     * ITS CONSUMERS ARE THREE AND THEY MUST AGREE: the stamp, the `--emit-ir`
     * listing's `; prefilter` line, and `Vm.mrl_win` — where it joins
     * `pcrec_has_atomic`/`pcrec_has_lookaround` as a third reason the span END
     * is not an upper bound. R31 E3's finding applies unchanged: the lines
     * that BUILD the ceiling read `mrl_win` itself, so flipping this field
     * cannot leave a stamp disagreeing with a live clamp. */
    bool        prefilter_collapsed;

    /* [OPT-4] WHY THAT LANGUAGE (D81's `_WHY`; `<PREFIX>_VM_PREFILTER_LANG_WHY`).
     *
     * FRANK'S RULING B (2026-08-29): the DEFAULT builds the EXACT prefilter and
     * the collapsed language is only ever a LADDER ATTEMPT — taken when the
     * exact machine cannot be built or its artifact cannot be shipped, never
     * because a state count crossed a knee. So every collapsing value below
     * names the ATTEMPT that took it, and there is no budget value left to
     * name: `PCREC_PREFILTER_EXACT_NFA_STATES` is gone.
     *
     *   PFLW_EXACT    the pattern's own language. The default outcome.
     *   PFLW_NO_REP   no collapsible `A_REP`, so the collapsed lowering IS the
     *                 exact one. Kept distinct from PFLW_EXACT because it is
     *                 the state `-fprefilter-collapse` is HONOURED but vacuous
     *                 in, and a caller who passed the flag and got `exact`
     *                 needs to know which of the two happened.
     *   PFLW_NULLABLE [OPT-4.1] there WAS something to collapse and the
     *                 collapse was DECLINED, because the collapsed language is
     *                 nullable and a nullable filter can never dismiss a
     *                 position. Kept distinct from both values above for
     *                 PFLW_NO_REP's own reason: a caller who passed
     *                 `-fprefilter-collapse` and got `exact` needs to know
     *                 that the flag reached a POLICY, not a vacuity.
     *                 Reachable only where a prefilter still exists to stamp,
     *                 i.e. under `-fprefilter-collapse`; on a RUNG the decline
     *                 leaves no prefilter and therefore no macro at all (that
     *                 outcome is `_ENGINE_SEL "declined-nullable"`).
     *   PFLW_FORCED   `-fprefilter-collapse`: collapse wherever a collapsible
     *                 repeat exists. The only route to literal
     *                 count-INDEPENDENCE now.
     *   PFLW_SEL1     the [SEL-1] rung: a DFA build overflowed a STATE cap and
     *                 the collapsed language is what stands between this
     *                 pattern and no prefilter at all.
     *   PFLW_SIZECAP  the size rung: the EXACT artifact was refused by an
     *                 emitted-size cap, and the collapsed prefilter is what
     *                 makes it shippable. Frank's ruling B in one value.
     *
     * `prefilter_lang_why >= PFLW_FORCED` iff `prefilter_collapsed` on an
     * attempt whose machines were built (a refused exact build leaves the
     * reason written and the other not), and it is STRUCTURAL rather than agreed: both come from
     * ONE row (`pflw`), not from a re-walk of the conjuncts.
     *
     * THERE IS NO `denied` VALUE, and its absence is a measurement rather than
     * an oversight. Under ruling B `-fno-prefilter-collapse` denies the two
     * ATTEMPTS; on a pattern whose exact build succeeds it changes nothing (so
     * the honest stamp is whatever the default stamps — the byte-for-byte
     * recovery rule), and on a pattern that needed an attempt it turns a
     * compile into a REFUSAL or a prefilter into none, neither of which leaves
     * an artifact carrying this macro. A value no witness can reach is a value
     * that should not exist (the manager's "keep them witness-driven").
     *
     * `prefilter_nfa_states` is the EXACT forward NFA's size, MEASURED (D24),
     * recorded on every path. It is no longer compared against anything — the
     * knee is gone — but PFLW_SEL1 reports it, because the scale of the machine
     * the collapse avoided is the fact a reader of that value wants. */
    unsigned    prefilter_nfa_states;
    /* K179 the exact NFA was never built (an NFA-cap arrival's retry builds
     * the collapsed one directly): `prefilter_nfa_states` is then the cap it
     * crossed, a lower bound. */
    bool        prefilter_nfa_over;
    unsigned char prefilter_lang_why;

    /* [OPT-4] the emitted size that triggered PFLW_SIZECAP, and the cap it
     * exceeded, carried so the stamp can quote the comparison that caused the
     * retry. Zero on every other path. */
    unsigned long long prefilter_sizecap_bytes;
    unsigned long long prefilter_sizecap_limit;

    /* [OPT-4] HOW THIS ARTIFACT GOT ITS ENGINE, as a CLOSED VALUE SET
     * (`<PREFIX>_ENGINE_SEL`, D81; bench O-8's ask).
     *
     * WHY IT EXISTS BESIDE `why`, WHICH ALREADY SAYS SOMETHING. `why` is
     * PROSE — "capture group at pattern offset 18", "dfa overflowed: >32000
     * states at pattern offset 0" — written to be read by a person. A
     * CONSUMER cannot bucket on it: telling "auto picked the VM" from "auto
     * FELL BACK to the VM" means substring-matching English, and the
     * comparative bench had to. This is the same decision as a token.
     *
     * ONE DERIVATION, TWO READERS (D81): both come off this struct, written
     * once, by `pcrec_select_engine` (src/opt/select_engine.c),
     * from the driver's own attempt record.
     *
     * EIGHT VALUES since [OPT-4.2] (was seven since [LIM-1], six before it)
     * — `ESEL_DECLINED_NULLABLE_DEFAULT` joined as the RUNGLESS twin of
     * `ESEL_DECLINED_NULLABLE`, and it is NOT a "fell back" outcome (nothing
     * overflowed on that path; see its own placement note below) — and the
     * five fallback values are each "fell back" with a different outcome,
     * which is exactly the distinction `why` cannot carry. */
    unsigned char engine_sel;
    /* [DEC-FALLBACK] the T2 row (`pf_admits[]`, src/opt/select_engine.c)
     * the admission took (B4: the table IS the decision). Never NULL after
     * `prefilter_decision`. Its readers: the `--emit-ir` listing's
     * `prefilter` line (the `list`/`note` cells, when `prefilter` is off),
     * the attribution walk (the `esel` cell) and the trace's `admit`
     * record. */
    const struct PfAdmit *pf_admit;
    /* [ENG-TDFA] RF-2 the `captures` row's ONE recorded verdict: the row
     * (`forces_captures`) states it at each of its own exits, and
     * `pcrec_select_engine` copies it here from the row's record. Its
     * readers, none of which re-derives it: `finisher_rows[]`, the refusals
     * its rows give (`refuse_dfa`, the `&` refusal's captures row,
     * `island_refusals[]`; all in src/opt/select_engine.c), the finish's
     * `pattern_declines[]`, `--emit-ir`'s refusal text (K188), and the DFA success writer's fill
     * (`group_fill_rows[]`, src/gen/emit_dfa.c). */
    unsigned char caps_verdict;
    /* The scan-choice table's row (src/opt/scan_choice.h), written once by
     * the driver's fork on the attempt's forward NFA; NULL before the fork and
     * where the artifact has no DFA scan. Read through `pcrec_scan_choice_of`. */
    const struct PcrecScanRow *scan_row;
    /* `hosts` lacks the DFA, and no construct of the pattern excludes it: an
     * earlier attempt of this compile passed a limit with it. */
    bool        dfa_over_limit;
} EngineFit;

/* [ENG-TDFA] RF-2 `EngineFit.caps_verdict`'s value set. Zero is UNWRITTEN,
 * never an answer: a zeroed fit or a skipped write is refused as an internal
 * error by every reader, so it cannot tell a live pattern "no capture slots"
 * (the no-silent-defaults rule; r231 F1). */
enum {
    CAPV_UNWRITTEN, /* the row has not recorded a verdict: a reader refuses it */
    CAPV_NONE,   /* the artifact promises no capture slots (no groups, or --no-captures) */
    CAPV_DEAD,   /* it promises slots and none can ever be set: the DFA can report them */
    CAPV_FIXED,  /* every slot that can be set is a constant from the match's start or
                  * end: a DFA that finishes writes them by addition
                  * (`finisher_rows[]`' `addition` and `split`) */
    CAPV_MOVING, /* a slot must be tracked, and the finish of a DFA search can track
                  * each such slot by a second walk (src/opt/mark_finish.h;
                  * `finisher_rows[]`' `group-step`) */
    CAPV_LIVE    /* a slot must be tracked and only the VM can: no row of
                  * `finisher_rows[]` gives such a pattern to the DFA */
};

/* Must some capture slot be tracked while matching: `v` is MOVING or LIVE. */
static inline bool pcrec_capv_tracked(unsigned char v)
{
    return v == CAPV_MOVING || v == CAPV_LIVE;
}

/* [OPT-4] `EngineFit.engine_sel` — `<PREFIX>_ENGINE_SEL`'s closed value set.
 * Ordered so `>= ESEL_OVERFLOWED_DFA && <= ESEL_DECLINED_NULLABLE` reads "a
 * DFA build overflowed a STATE cap and this compile fell back", which is the
 * bucket the bench actually wants. [LIM-1] (2026-08-30) added
 * `ESEL_SIZE_CAP_RETRY` OUTSIDE that range on purpose — its own cap is the
 * emitted-SIZE one (`compile_driver`'s CR_SIZECAP rung), not a DFA state
 * cap, so folding it into the contiguous range above would make the
 * existing range test lie about what overflowed. A consumer wanting
 * "any fallback occurred, of any kind" now tests `>= ESEL_OVERFLOWED_DFA`
 * (unbounded above, since this is the last value); one wanting
 * specifically "a DFA state cap overflowed" needs the bounded range.
 *
 * [OPT-4.2] (2026-08-31) `ESEL_DECLINED_NULLABLE_DEFAULT` IS PLACED
 * IMMEDIATELY AFTER `ESEL_SELECTED`, BELOW BOTH RANGES ABOVE, AND THAT
 * PLACEMENT IS DELIBERATE RATHER THAN AN APPEND. Unlike every value from
 * `ESEL_OVERFLOWED_DFA` on, nothing overflowed on this path: it is an
 * ORDINARY auto-selected (or `--engine=vm`) compile that built no prefilter
 * because the pattern's own EXACT language is nullable, a policy decision
 * with no cap behind it at all. Placing it inside — or numerically above —
 * the bounded `ESEL_OVERFLOWED_DFA..ESEL_DECLINED_NULLABLE` range would
 * break that range's own stated meaning; placing it above `ESEL_SIZE_CAP_
 * RETRY` (i.e. appending it, [LIM-1]'s own precedent) would ALSO satisfy
 * the unbounded "any fallback occurred" test above for a value that is not
 * one — the exact silent-misclassification shape ESEL_DECLINED_NULLABLE's
 * own comment already tells this list to keep watching for. Renumbering
 * five sibling values to make room costs nothing outside this file: no
 * generated artifact ever carries one of these ints — every reader goes
 * through `pcrec_engine_sel_name()`'s STRING, never the raw ordinal (the
 * abi-ritual precedent this row followed: see src/gen/NOTES.md's
 * "[OPT-4.1] ADDED THE SIXTH" note — a VALUE, not scaffolding, no `abi`
 * bump either time). */
enum {
    ESEL_FORCED                    = 0,  /* the caller named --engine=vm/dfa */
    ESEL_SELECTED                  = 1,  /* auto chose on the AST; nothing overflowed */
    /* [OPT-4.2] a NON-fallback outcome, placed here so it is excluded from
     * BOTH invariants below: the bounded "a DFA state cap overflowed" range
     * and the unbounded "any fallback occurred" test. See the placement
     * note above the enum. */
    ESEL_DECLINED_NULLABLE_DEFAULT = 2,
    /* everything from here is a FALLBACK after a DFA build overflowed a cap */
    ESEL_OVERFLOWED_DFA       = 3,  /* the DFA was to be the ENGINE; no prefilter survives */
    ESEL_OVERFLOWED_PREFILTER = 4,  /* the VM was already chosen; its prefilter was dropped */
    ESEL_COLLAPSED_PREFILTER  = 5,  /* [SEL-1]'s rung: a prefilter SURVIVED, count-collapsed */
    /* [OPT-4.1] a [SEL-1] OR [OPT-4] SIZE rung OFFERED and DECLINED: the
     * collapsed language is nullable, so the rescue would have shipped a
     * filter that can never dismiss. No prefilter survives — the artifact is
     * the pre-rung one — and this value is the difference between "the
     * collapsed machine overflowed/refused too" (ESEL_OVERFLOWED_DFA /
     * ESEL_SIZE_CAP_RETRY's own absence) and "the collapse was refused on
     * purpose". [LIM-1] (2026-08-30) WIDENED ITS REACH: it used to be
     * reachable ONLY from the [SEL-1] rung ("the SIZE rung's own decline
     * stays `selected`" was this comment's own claim, and it was WRONG the
     * moment the SIZE rung's own outcome got a value of its own below — a
     * SIZE-rung nullable decline was silently indistinguishable from an
     * ordinary `selected` compile, exactly the K35 shape this whole macro
     * exists to prevent). Both rungs' declines now read this value.
     * [OPT-4.2] added this value's RUNGLESS twin, `ESEL_DECLINED_NULLABLE_
     * DEFAULT` above — kept SEPARATE rather than folded in here, because the
     * two answer different questions about different populations (a rung
     * OFFERED and REFUSED a rescue vs. an ordinary compile that never had a
     * rung to begin with) and merging them would be the identical K35 shape
     * this paragraph already once fixed. */
    ESEL_DECLINED_NULLABLE    = 6,
    /* [LIM-1] (D90, 2026-08-30) THE SIZE RUNG'S OWN SUCCESS, FOLDED IN FROM
     * [LIM-1]'s brief. Before this value existed, a [OPT-4] SIZE-rung
     * rescue that SURVIVED (the collapsed prefilter shipped) stamped
     * `"selected"` — indistinguishable from an ordinary compile that never
     * hit any cap at all, so a consumer bucketing on this macro alone (the
     * bench's own O-10 use) could not tell "this artifact is smaller only
     * because the emitted-size cap forced a retry" from "nothing unusual
     * happened". `docs/spec/limits.md` §3.3's own [OPT-4] section already
     * named the gap without a fix: "the SIZE rung's own decline is not this
     * value... the route stays `selected`" was true of the DECLINE only,
     * and was silently ALSO being read as true of the rung's SUCCESS,
     * which this value corrects.
     *
     * [K53-SELRETRY] (2026-09-10) THE REACHABILITY CLAUSE WIDENED, AND IT WAS
     * NEVER PART OF THE MEANING. It used to read "Reachable ONLY from
     * `collapse_reason == CR_SIZECAP` (src/core/compile.c) with a prefilter
     * that survived", which described the one rung the driver had. The value
     * means what its name says — an emitted-SIZE cap forced a retry and the
     * retry succeeded — so the OPTIONAL-CONTRIBUTOR DROP LADDER
     * (`Ctx.size_drop_rung != SDR_NONE`) reads it too, rather than minting a
     * second home for one event.
     *
     * [K59-PREMUL] (2026-09-17) THE DROP LADDER GAINED A SECOND RUNG, AND
     * THE TABLE BELOW IS NO LONGER "MUTUALLY EXCLUSIVE BY ENGINE" FOR ALL
     * THREE ROWS — only [OPT-4]'s VM-hybrid collapse is exclusive against
     * the other two; rungs 1 and 2 of the drop ladder BOTH require the DFA
     * engine and MAY co-occur on one artifact (`Ctx.size_drop_rung`'s own
     * ordinal — "every contributor up to and including this rung"). WHICH
     * contributor (or contributors) a retry dropped is still answered by
     * the artifact's own axis stamps, combined rather than singly:
     *
     *   | rung | engine | what the artifact stamps |
     *   |---|---|---|
     *   | [OPT-4] prefilter collapse | VM hybrid | `_DFA_PREFILTER` set, `_PREFILTER_LANG_WHY "count-collapsed"` |
     *   | [K53-SELRETRY] anchored drop | DFA | `_DFA_MATCH "search-filter"` (unaffected: `_DFA_TABLE`) |
     *   | [K59-PREMUL] premul drop | DFA | `_DFA_TABLE` "indexed"/"mixed" where it would otherwise read "premultiplied" (unaffected: `_DFA_MATCH`, unless rung 1 ALSO fired) |
     *   | [PF-DROP] prefilter drop | VM hybrid | `_VM_PREFILTER "none"` with `_VM_PREFILTER_WHY "size cap retry, hybrid N > CAP"` (D135; may follow the [OPT-4] collapse on one compile) |
     *
     * A DFA-engine artifact reading this value with BOTH `_DFA_MATCH
     * "search-filter"` and `_DFA_TABLE` off "premultiplied" had both rungs
     * fire; either alone identifies which one did. `tests/codegen/
     * run_tune_dial.sh`'s ladder arm asserts the combination live rather
     * than only claiming it (K59's own disposition note).
     *
     * Witnesses: tests/resource's `(a|b){1,30000}` cell for the first row,
     * `\p{L}` under `-e utf8 --features unicode-props` for the second,
     * `[^\p{C}\p{M}\p{P}]` under the same axes for the third (K59's own
     * filed repro — refuses at every position but `--tune=-2`/bare
     * `--harness=no-premul-table` before this rung; compiles at every position
     * after). */
    ESEL_SIZE_CAP_RETRY       = 7,
    /* [CHECKERS] U3 step 3 (D206) `fit_rungs[]`'s `decline-product`: a
     * compile whose lookaround the DFA hosted crossed a limit and shipped the
     * compile without the lookaround DFA (limits.md §3.3.4a). APPENDED, so
     * both range tests above keep their meaning; it outranks every other
     * row's value (`FitCells.attrib_first`). */
    ESEL_DECLINED_LOOK_DFA    = 8
};

/* [OPT-4] `EngineFit.prefilter_lang_why`. Ordered so that everything from
 * `PFLW_FORCED` up is a collapsing outcome: see the invariant stated above. */
enum {
    PFLW_EXACT    = 0,
    PFLW_NO_REP   = 1,
    /* [OPT-4.1] a NON-collapsing outcome, so it sits BELOW the boundary: the
     * collapse was asked for and refused. Placing it above `PFLW_FORCED`
     * would break the `>= PFLW_FORCED iff prefilter_collapsed` invariant the
     * emitter's cross-check rides on. */
    PFLW_NULLABLE = 2,
    /* everything from here collapses */
    PFLW_FORCED   = 3,
    PFLW_SEL1     = 4,
    PFLW_SIZECAP  = 5
};

/* [OPT-4] `Ctx.collapse_reason` — WHICH ladder attempt asked for the collapsed
 * prefilter on this pass. `CR_NONE` on the default attempt and on every
 * attempt that is not a collapse retry. Maps 1:1 onto the two `PFLW_*` rung
 * values, which is the point: the driver decides, the stamp reports. */
enum {
    CR_NONE    = 0,
    CR_SEL1    = 1,   /* a DFA state cap overflowed ([SEL-1]'s rung) */
    CR_SIZECAP = 2    /* an emitted-size cap refused the exact artifact */
};

/* [K53-SELRETRY] `Ctx.size_drop_rung` — THE OPTIONAL-CONTRIBUTOR DROP LADDER.
 *
 * K53: a machine the design calls OPTIONAL was refusing patterns that compile
 * without it. `docs/design/dfa_engine/anchored_match_unwrapped.md` §2/§5.2 promises "an
 * overflow is a selection outcome, never a diagnostic", and `build_anchored_
 * dfa` (src/core/compile.c) keeps that promise for the SUBSET-ELEMS budget
 * (an optional overflow declines and writes no `Ctx.dfa_overflowed`,
 * src/ir/dfa.c `decline_arrival`). It could not
 * keep it for the emitted-BYTES budget, because that cap is applied to the
 * whole artifact AFTER all three machines have been emitted — at which point
 * the only instrument that can act is the driver's retry loop, which is what
 * this ordinal drives.
 *
 * A RUNG MEANS "EVERY CONTRIBUTOR UP TO AND INCLUDING THIS ONE IS DROPPED",
 * so rungs compose. `SDR_MAX` is the ladder's own bound, and it is what makes
 * the whole mechanism cost at most one extra attempt per rung however many
 * caps a pattern manages to exceed.
 *
 * WHAT MAY JOIN IT. A contributor belongs here only if dropping it is
 * ANSWER-PRESERVING (it is a form axis, not a language one), OBSERVABLE in
 * the artifact's own stamps, and SMALLER — the three properties the anchored
 * machine has and that make its loss strictly better than a refusal.
 *
 * [K59-PREMUL] THE ORDER OF THE TWO-RUNG LADDER IS RULED, NOT MEASURED
 * (Frank, 2026-09-17): APPEND. `SDR_NO_ANCHORED` stays rung 1, undisturbed
 * for its own population; the premultiplied DFA table (`PCREC_NO_PREMUL_
 * TABLE`, K59) is rung 2, tried only when rung 1 declined to fire — whether
 * because it already fired and the artifact is STILL over the cap, or
 * because THIS artifact never had a contributor for it to drop (a caller's
 * own explicit `--harness=no-anchored-dfa`, or the anchored machine's own STATE cap
 * overflow, both independent of this ladder). Both rungs MAY fire on one
 * artifact, which the ordinal shape already buys ("every contributor up to
 * and including this one"). Unlike rung 1, rung 2 needs no new gate at a
 * build site: `PCREC_XKEY(PREMUL_TABLE)` is already a `pcrec_options.flags`
 * bit the emitter's own candidate list filters on (`--harness=no-premul-table`,
 * `src/gen/emit_dfa.c`'s `dfa_premul`), so the rung is spelled as the flag
 * itself — OR it into the driver's `defo.flags` for every attempt from here
 * on, exactly as `[OPT-DIAL]`'s `--tune=-2` already does at driver entry.
 * That is also what makes an explicit `--harness=no-premul-table` from the CALLER
 * a naturally INELIGIBLE case rather than a second code path: the flag is
 * already set, the rung's own OR adds nothing, and the eligibility test
 * says so. There is no explicit FORCE spelling (`-fpremul-table`) to check
 * against — `docs/spec/tuning.md` §2.13 and `lib/pcrec.h`'s own comment:
 * deny-only, "there is one table form per machine and the compiler picks
 * it, so there is nothing to address and nothing to force" — so the
 * explicit-beats-rescue exclusion a force flag would need is vacuous today,
 * not merely unbuilt; if one is ever added, rung 2's eligibility test needs
 * the same conjunct `-fprefilter` gets against `[OPT-4]`'s own rung. */
enum {
    SDR_NONE        = 0,
    /* [ENG-ABS]'s optional anchored match-here machine. Its loss costs
     * `<prefix>_match` the [OPT-2] speed-up and no answer; `RX_DFA_MATCH`
     * reads `search-filter` instead of `unwrapped`, and `RX_ENGINE_SEL`
     * reads `size-cap-retry`. */
    SDR_NO_ANCHORED = 1,
    /* [K59-PREMUL] the premultiplied DFA transition table (every machine's,
     * forward and reverse and the anchored one if it survived rung 1): its
     * loss costs the scan its [OPT-3] per-byte speed-up (measured ~1.27x on
     * scan-bound subjects, docs/dev/opt3_dfa_scan_measurement.md) and no
     * answer; `RX_DFA_TABLE` reads `"indexed"`/`"mixed"` instead of
     * `"premultiplied"` on whichever machine(s) it would otherwise have
     * applied to, and `RX_ENGINE_SEL` reads `size-cap-retry`, exactly as
     * rung 1's own stamps do (the two are not mutually exclusive by engine
     * the way rung 1 and [OPT-4]'s VM-hybrid collapse rung are — see
     * `ESEL_SIZE_CAP_RETRY`'s own comment). Scoped to the DFA engine only
     * (`Job.fit.chosen == ENGM_DFA`, `compile_driver`'s own conjunct): a VM
     * hybrid's embedded prefilter table can ALSO be premultiplied, but
     * extending the rung there would let it re-enter the VM's own size-term
     * ladder mid-ladder with no measured need to justify the interaction —
     * D77, wait for one. */
    SDR_NO_PREMUL   = 2,
    /* [PF-DROP] (D135) the VM HYBRID'S PREFILTER. Its loss costs the search
     * the prefilter's candidate skipping — every start position is tried by
     * the VM itself — and no answer (the prefilter is a filter; §6.1's
     * exactness claim). The LAST rung because it is the dearest one
     * measured (docs/dev/lanes/pfdrop_report.md §2). Scoped to the VM
     * engine, so on a VM artifact rungs 1 and 2 were never applicable and
     * "up to and including" drops only this one. `RX_VM_PREFILTER` reads
     * `"none"`, `RX_VM_PREFILTER_WHY` names the rung, and `RX_ENGINE_SEL`
     * reads `size-cap-retry`. After a DFA overflow, whose retry can keep a
     * count-collapsed prefilter, it is offered only once every `--tune`
     * position was refused (`fit_prefilter_applies`, K278). */
    SDR_NO_PREFILTER = 3,
    SDR_MAX         = 3
};

/* ---- [DEC-FALLBACK] the fallback tables' shared cells (refactor B) ----
 *
 * docs/design/dec_fallback.md §1. The ladder table T1 (`fit_rungs[]`,
 * src/core/compile.c) and the prefilter admission table T2 (`pf_admits[]`,
 * src/opt/select_engine.c) carry the stamp TOKENS as cells. What lives here
 * is the part a reader OUTSIDE the table's own file reads: T1's token
 * payload (`FitCells`, read through the fired record by the attribution walk
 * and by `VM_PREFILTER_WHY`'s site) and T2's row (read by `ENGINE_SEL` and by
 * the `--emit-ir` listing).
 *
 * B2 BUILT THEM BESIDE THE OLD DERIVATIONS AND SWITCHED NO READER; B3-B5
 * switched the readers, one table per commit. B3 made T1 the recovery
 * point's dispatch, B4 made T2 the admission and the listing's `prefilter`
 * line, and B5 made every token a cell read: `ENGINE_SEL` (the attribution
 * walk), `VM_PREFILTER_LANG_WHY` (T3), `UNROLL_K_WHY` (T4) and
 * `VM_PREFILTER_WHY` (the fired row's `pfwhy`). The trace build's
 * both-derivations oracle went with the last old derivation (B5).
 *
 * PASS and ROLE are NAMED cells, outside every value range they sit beside,
 * so no cell means "pass" by being 0 (memory `pcrec-no-silent-defaults`).
 * ROLE is one cell with two spellings, keyed on the latched
 * `Ctx.dfa_was_engine`: `overflowed-dfa` or `overflowed-prefilter`. */
enum {
    ESEL_PASS = ESEL_DECLINED_LOOK_DFA + 1, /* this row attributes nothing here */
    ESEL_ROLE                              /* the [SEL-1] role: overflowed-dfa/-prefilter */
};
enum { PFLW_PASS = PFLW_SIZECAP + 1 };     /* this row sets no collapse language */

/* `FitCells.esel`'s two halves: the cell the attribution walk reads when the
 * FINAL prefilter survived, and when it did not (§1.2's `{kept, off}`). */
enum { FIT_KEPT, FIT_OFF };

/* A T1 row's token payload (§1.2): its `ENGINE_SEL` cells, the
 * `VM_PREFILTER_LANG_WHY` value the collapse it sets builds (T3's `rung` row
 * projects it), and the `VM_PREFILTER_WHY` format it stamps (NULL: none). */
typedef struct {
    unsigned char esel[2];   /* [FIT_KEPT]/[FIT_OFF]: an ESEL_* value, ESEL_PASS or ESEL_ROLE */
    unsigned char pflw;      /* a PFLW_* value, or PFLW_PASS */
    const char   *pfwhy;     /* a `"…%llu > %llu"` format over the carried size-cap figures */
    /* [CHECKERS] U3 step 3 the ROW'S STAMP OUTRANKS THE WALK: the
     * attribution walk returns the FIRST fired row carrying it ahead of the
     * admission row and the latest ladder row (`fit_attrib_walk`). At most
     * one row sets it (`fit_tables_selfcheck`); an omitted trailing member
     * of a positional initializer is false, so no other row states it. */
    bool          attrib_first;
} FitCells;

/* [DEC-FALLBACK] B6: A ROW'S `--list-axes` CELL (§4.2). The three fallback
 * axes `engine-route`, `size-term` and `prefilter-lang` are listed by
 * projecting the tables' `axlist` columns through `pcrec_fb_list_row`, so the
 * listing cannot state a candidate the tables do not have. A cell carries
 * today's order, candidate name (which is also the stamp value), deny/force
 * bits, the CLI spelling of a lever that is not a flags bit, and `desc`,
 * VERBATIM from the hand table it replaced: B6 is byte-identical, and the
 * wrong descs (F-B2's, `size-cap-retry`'s) are B7's to correct. `axis` NULL:
 * the slot lists nothing. */
typedef struct {
    const char *axis;
    int         order;
    const char *name;
    uint64_t    deny, force;
    const char *cli;
    const char *desc;
} FbList;

/* The `i`th (from 0) candidate of fallback axis `axis`, which is the cell
 * whose `order` is `i + 1` in whichever table row carries it; NULL past the
 * last. Defined in src/core/compile.c over T1/T3/T4 and, through
 * `pcrec_pf_admits_list_row`, T2 and the `forced`/`selected` ends. */
const FbList *pcrec_fb_list_row(const char *axis, int i);
/* [DEC-FALLBACK] B7: A TABLE ROW AS A LISTED CANDIDATE. T1 (`fit_rungs[]`) and
 * T2 (`pf_admits[]`) are also listed whole, one candidate per ROW, as the
 * `fallback` and `prefilter-admit` axes (registry.md §6): `pcrec_fit_table_row`
 * / `pcrec_pf_admit_table_row` fill the `i`th (from 0) row's name, caller
 * deny bit and a `desc` GENERATED from the row's own cells (no prose beside
 * the row to drift), and return false past the last. */
typedef struct {
    const char *name;
    uint64_t    deny;
    char        desc[1024];
} FbTabRow;
bool pcrec_fit_table_row(int i, FbTabRow *out);
bool pcrec_pf_admit_table_row(int i, FbTabRow *out);
/* A row that lists nothing says so (an omitted `axlist` is a compiler
 * warning, not a silent empty cell). */
#define FB_NO_LIST { { NULL, 0, NULL, 0, 0, NULL, NULL } }
/* T2's half (src/opt/select_engine.c): the cell for (`axis`, `order`) among
 * the admission rows and the attribution walk's two ends. `*nmatch`, when
 * not NULL, gains the number of cells that matched, for the self-check. */
const FbList *pcrec_pf_admits_list_row(const char *axis, int order, int *nmatch);

/* T2's inputs, gathered once by `prefilter_decision` (§1.4). The two
 * nullability facts are NOT here: a row asks `pcrec_fact_nullable` or
 * `pcrec_fact_empty_admits` itself, where it decides on it. Which of the two
 * the admission CONSUMED (an ask marks the fact used, and `--emit-facts`
 * lists that) is `prefilter_decision`'s up-front ask, not the rows'. */
typedef struct {
    Ctx     *cx;
    unsigned kinds;            /* the E1 kind mask (PF_KIND_*) */
    bool     would_prefilter;  /* VM chosen and not `--engine=vm` */
    bool     force_on;         /* `-fprefilter` */
    bool     force_off;        /* `-fno-prefilter`, the [PF-DROP] rung's OR'd bit included */
} PfAdmitSel;

/* T2's verdict cell: the row decides the prefilter off or on, or hands the
 * decision to `would_prefilter` (the default row). 0 is UNSTATED, which the
 * self-check refuses. */
typedef enum { PFV_UNSTATED, PFV_OFF, PFV_ON, PFV_DEFAULT } PfVerdict;

/* One row of T2, the prefilter admission (§1.4): the first row that applies
 * decides `fit.prefilter`, names the `--emit-ir` `prefilter` value and
 * prose and gives the admission's `ENGINE_SEL` cell. */
typedef struct PfAdmit {
    const char *name;
    bool      (*applies)(const PfAdmitSel *s);
    PfVerdict   verdict;
    /* the listing value when the verdict is OFF; a verdict ON lists `yes` /
     * `yes-collapsed` whatever the row. NULL only on a row whose verdict is
     * always ON. */
    const char *list;
    unsigned char esel;        /* an ESEL_* value, or ESEL_PASS */
    /* the listing's prose beside `list`, a `"…%s…"` format over the carried
     * overflow cap name (`Ctx.dfa_overflow_why`; a row without the
     * conversion ignores it). NULL exactly where `list` is. */
    const char *note;
    /* the `--list-axes` cell this row carries, if any (B6) */
    FbList      axlist[1];
} PfAdmit;

#ifdef PCREC_CAND_TRACE
/* [DEC-FALLBACK] a trace-build INVARIANT's failure (§1.9: a `once` row
 * fired twice, an illegal fired sequence, the attempt bound exceeded, ...):
 * one `CANDORACLE` line on stderr naming the check, what was found, what
 * the invariant requires and the site, then `abort()` (trace build only;
 * the prefix is the one [START-TABLE]'s trace-build checks print). It
 * carried B2's both-derivations oracle too, until B5 deleted the last old
 * derivation. Defined in src/core/compile.c. */
void pcrec_fit_invariant_fail(const char *what, const char *got,
                              const char *want, const char *site)
    __attribute__((noreturn));
/* The NAME of the T1 row whose token payload `c` is (a `Ctx.fit_seq` entry),
 * for the trace's `attrib` record. Defined in src/core/compile.c. */
const char *pcrec_fit_cells_row_name(const FitCells *c);
/* T2's own structural self-check, run by compile.c's `fit_tables_selfcheck`. */
void pcrec_pf_admits_selfcheck(Ctx *cx);
#endif

/* [PATFACTS] the pattern-facts record's CONSUMER header: types and
 * accessors, never a derivation (docs/design/patfacts/design.md §4.2.1). */
#include "facts/facts.h"
#include "core/findings.h"
/* [MEASURE-SET] M0 the measures kind's document type (`KsMeasSet`), read
 * by `Job.meas` below; libc-only, like core/ksrc.h. */
#include "core/ks_measures.h"

/* [MEASURE-SET]/[K113] What a compound part's compile reads instead of
 * resolving again: the walking attempt's RESOLVED knowledge sources, so P
 * and its parts can never read two of either (docs/spec/measures.md §5¶8).
 * The measurement set, its stamp text and the kit view its art is handed
 * (`Job.meas`, `meas_stamp`, `mf_ms`); the analysis chain and the analysis
 * object (`Job.find.chain`, `Job.analysis`). One channel for both: a new
 * resolved source joins this struct, not a parallel parameter. Each lives
 * in the walking attempt's arena, which outlives the part's compile. */
struct PcrecMeasInherit {
    const KsMeasSet *set;
    const char *stamp;
    const struct mf_measures *kit;
    const PcrecFindChain *chain;
    const struct mf_analysis *analysis;
};

/* `ReqRun` and `ReqSet` — the necessary-run and necessary-set facts' value
 * types — live in src/facts/facts.h with the record that carries them
 * ([PATFACTS] step 3.0). */

/* ---- [OPT-K] the offset-k skip ----
 *
 * The walk it reads is the `kset_walk` fact (`KsetWalk`, src/facts/facts.h;
 * derived in src/facts/kset.c). WHICH offsets it tests is the memfn kit's
 * window family's (D172 S2 commit 6: memfn/src/window.c's A-model/C-model,
 * prefix_k's selection transcribed; window_site.md §3.2), read off its
 * phase-1 reply; pcrec states the walk and nothing chosen. */

/* D164 B3 THE `rev-end` WALK's FORM: the rows of `revend_forms[]`
 * (src/gen/emit_dfa.c; docs/design/endmark.md §R.1), in table order.
 * `RF_UNASKED` is zero so a fresh `Job` holds it: the table is asked only on
 * an `end_pin = eol` body whose LOCATE row is `rev-end`. */
typedef enum {
    RF_UNASKED = 0,
    RF_DENIED,      /* F0: --harness=no-rev-end-onewalk: today's two-seed walk */
    RF_ONE_SEED,    /* F1: no tie possible: one seed chosen by the last byte */
    RF_TAGGED,      /* F2: the lowered machines, one walk, the distance set */
    RF_TWO_SEED,    /* F3: can consume a final newline, cannot tie */
    RF_OVERFLOW     /* F4: otherwise (a lowered build declined) */
} RevendForm;

/* D164 B3 `mark_prio` (endmark.md §R.1.4): which distance leftmost-first
 * priority picks wherever several accept, over the unpruned anchored machine
 * of the lowered NFA. Asked only on F2. */
typedef enum {
    MP_UNASKED = 0,
    MP_NONE,        /* no reachable END closure holds two distances */
    MP_CONST,       /* one recorded value, `Job.mark_prio_c` */
    MP_STATE        /* more than one (or the probe's cap overflowed) */
} MarkPrio;

/* [ENTRY-TABLE] E1 ONE PART's record in the part-layout tables (src/gen/
 * part_layout.c; docs/design/compound_entries.md §3.4): a SUBJECT (a static
 * part a control can lay out) or an OWNED function (an owner writes its
 * attribute; listed, never laid out). Built at the render, from facts the
 * emission recorded. */
typedef struct {
    PcrecEntry e;            /* its row in the entry table */
    signed char cls;         /* PCREC_PART_* class, or -1: owned */
    unsigned char callers;   /* distinct calling functions, owned
                                always_inline callers folded in */
    unsigned char rank;      /* PcrecEdgeRank: its hottest in-edge */
    bool copyable;           /* gcc can copy its body: today the job-wide
                                `!uncopyable` below (a compound part: its
                                own compile's), never a per-entry fact */
    unsigned char row;       /* the part table's row that fired (index) */
    unsigned char layout;    /* PCREC_PART_AUTO/_SHARED/_INLINE written,
                                or 0: the head as emitted (P1, P2) */
} PcrecPlPart;

/* [ENTRY-TABLE] E1 THE PART-LAYOUT STATE of one attempt (src/gen/
 * part_layout.c). The artifact table resolves on the first ask; the marks
 * the emitters write are rendered after every length decision (I5). */
typedef struct {
    bool resolved;           /* the artifact table ran this attempt */
    bool t3;                 /* row T3 fired: subjects carry marks and the
                                part table lays them out */
    signed char why;         /* PL_WHY_* stamped, or -1 */
    bool rank_set;           /* the threshold came from `measured` */
    int residual, rank;      /* the resolved controls (pcrec_options' */
    uint32_t classes;        /* own encoding), after rows K..T2 */
    unsigned char arow[3];   /* the artifact rows that fired, in order */
    int narow;
    bool stamp_marked;       /* the stamp mark was written */
    int nparts;
    PcrecPlPart part[PCREC_ENTRY_N];   /* at most one record per entry row */
    unsigned owned_inline;   /* PcrecEntry bits an OWNER makes always_inline
                                (folded into their callers for `callers`) */
    bool uncopyable;         /* the attempt's `^`/`\G` search keeps label
                                addresses (a list of words, state_code.c's row
                                `table`). Not set for the other bodies of the
                                writer: `__groups`, whose callers never copy
                                it, and a `__find`/`__span` body. A
                                JOB-WIDE fact, not per entry, and no computed
                                goto of the VM sets it. Exact while every
                                subject is the attempt's one DFA body
                                ([ENTRY-TABLE] F5: per entry at the first
                                VM-bodied or `find` subject) */
    unsigned char er[PCREC_ENTRY_N][PCREC_ENTRY_N]; /* the shape's derived
                                edges, PcrecEdgeRank + 1, 0 = no edge */
} PcrecPartLayout;

/* How long a subject an artifact carries, 0 where it has no limit: the stamped
 * `subject_ceiling`, and the same by the per-byte cost alone. */
typedef struct {
    long long stamp, per_byte;
} SubjectReach;

typedef struct {
    /* heap-held so longjmp cleanup sees consistent pointers */
    Nfa    nfa;      /* forward NFA (unanchored-wrapped for ENG_UNANCH) */
    Nfa    rnfa;     /* reversed-pattern NFA (ENG_UNANCH only) */
    Dfa    dfa;      /* forward DFA */
    Dfa    rdfa;     /* reverse DFA, non-pruning (ENG_UNANCH only) */
    /* [ENG-ABS] THE MATCH-HERE MACHINE (ENG_UNANCH only): the SAME subset
     * construction over the SAME `nfa`, rooted at `nfa.anch_start` — the
     * pattern's own first state, which `pcrec_nfa_wrap_unanchored` deliberately
     * leaves addressable — so it is the forward machine WITHOUT the
     * start-anywhere self-loop. `<prefix>_match` runs it from `ctx->pos` and
     * needs no reverse pass, because the start is the question rather than an
     * answer. docs/design/dfa_engine/anchored_match_unwrapped.md §2/§3. */
    Dfa    adfa;
    /* [FINDALL-NEXT] I1 THE RETRY MACHINE (findall_iter.md §3.3): the anchored
     * construction over the plain `nfa` rooted at `nfa.anch_start` with the
     * NOTEMPTY start root (`Dfa.notempty`). Built on a DFA artifact whose
     * reported span can be empty (`pcrec_fact_reports_empty`), where it is the
     * iterator's only correct retry, so it is MANDATORY: an overflow is the
     * DFA engine's like any machine's. Built where THE RETRY TABLE's winner
     * needs it (`PCREC_ITER_NEEDS_NEDFA`). */
    Dfa    nedfa;
    /* [ENG-ABS] Did that machine BUILD, on an artifact whose `_match` this
     * emitter writes? The emitter's axis-G `unwrapped` candidate is exactly
     * this predicate; false selects the search-and-filter fallback. */
    bool   anchored_ok;
    /* [REQRUN-VM] Did this attempt EMIT a VM-side handoff row: the attempt
     * loop's (`handoff-attempts[-entry]`, `handoff-attempts-unbounded`) or the
     * hybrid prefilter's re-entry?
     * Written by the emitter at the text it writes, or by the size stop
     * for an attempt it stops before that text; the size-cap ladder's
     * `drop-handoff` row applies only where it is true. */
    bool   req_handoff_vm;
    /* [RUN-POS-SET] K139: did this attempt EMIT an alternation island? Written
     * by the VM emitter beside the `VM_ALT_ISLANDS` stamp; the size-cap
     * ladder's `drop-islands` row applies only where it is true. */
    bool   vm_islands;
    /* D164 B3 THE `rev-end` WALK's FORM (docs/design/endmark.md §R.1), asked
     * once per compile by the driver after the three machines are built
     * (`pcrec_revend_form`). The four bools are the rows' inputs, written by
     * the driver: `nl_last` off TODAY's reverse machine, before anything is
     * replaced; then whether the lowered machines were built, all fit, and
     * whether the tagged one carries a tie (§R.1.2). `mark_prio` and its
     * constant are F2's FINISH fact (§R.1.4). */
    RevendForm revend_form;
    /* the walk of one start at a time has a step of PCREC_WORDLIST_MIN_WAYS ways or more
     * that does not jump by a table: `walker-tables`' input (fit_rungs[], core/compile.c) */
    bool walk_untabled;
    bool   revend_nl_last, revend_built, revend_fit, revend_tie;
    MarkPrio mark_prio;
    int    mark_prio_c;
    /* D164 B3 the tail `T` the mark's lowering consumes (`pcrec_eol_tail`,
     * lowered), its one first byte (-1 where its first-byte set is not one
     * byte, or `T` is unusable), and its width `L`, the distance domain 0..L.
     * Read by the form rows and the walk; written once by the driver. */
    const struct Ast *revend_tail;
    int    revend_tail_byte, revend_maxd;
    /* D164 B3 the machines NOT live: the lowered set while it is being
     * built and on any decline, today's set once F2 swapped the lowered set
     * in (one lowering per artifact, D164 add. 4). Heap-held like the live
     * set, so `job_cleanup` frees both; `xprio` is `mark_prio`'s probe. */
    Nfa    xnfa, xrnfa;
    Dfa    xdfa, xrdfa, xadfa, xprio;
    /* [LANDWALK] THE LANDMARK MACHINE ML (docs/dev/lanes/p1build_report.md,
     * design rev 3): the reverse machine of the CONCAT-PREFIX CUT P·L of the
     * pattern's top-level concatenation at the walk's chosen landmark L,
     * built (`lmnfa`, reused for the prefix elements' NFAs while the
     * admission runs) by the driver where every PRE row of `lmwalk_conj[]`
     * holds, after the forward, reverse and anchored machines are final.
     * OPTIONAL: an overflow is the `machine` row's decline (`lm_built`
     * false), never a refusal. Heap-held like the live set, freed by
     * `job_cleanup`. */
    Nfa    lmnfa;
    Dfa    lmdfa;
    /* [ENG-TDFA] the FINISH (src/opt/mark_finish.c): the NFA with a mark node at
     * each edge of a moving group, and its machine. Built only where the DFA
     * writes such groups or a listing is asked for, after every other machine;
     * empty otherwise. A limit declines it. Heap-held like the live set, freed by `job_cleanup`. */
    Nfa    fnfa;
    Dfa    fdfa;
    bool   lm_built;
    /* K233 WHICH TRANSITION-TABLE ENCODINGS THE SCAN'S MACHINES WERE WRITTEN
     * IN (`DFA_TR_*` bits, src/gen/emit_dfa.c), recorded by the two writers of
     * such a table and compared with the stamped `<PREFIX>_DFA_TABLE` value
     * (`dfa_table_said`, NULL: not stamped) at the artifact's end
     * (`dfa_table_stamp_check`). */
    unsigned dfa_tr_written;
    const char *dfa_table_said;
    /* [CHECKERS] U2b the CHECKER BUILDS' scratch (checkers.md §3.3):
     * each checker of a product build is built here (`pcrec_build_min_dfa`,
     * src/opt/dfamemo.c) and copied out into the compile's arena as a
     * `PcrecChkMachine` before the next; heap-held like the machines above,
     * freed by `job_cleanup`, so a refusal mid-build strands nothing. */
    Nfa    chknfa;
    Dfa    chkdfa;
    /* the tree the gate read (the driver's `root`, NULL before the gate) */
    struct Ast *lm_root;
    int    engine;   /* PCREC_ENG_*: which DFA SHAPE (unanch/attempt) */
    EngineFit fit;   /* [M4.5b] which ENGINE (dfa/vm), and why */
    /* [OPT-ALTCLS] D46 stamp source, filled by src/opt/altcls.c BEFORE
     * select_engine/emission ever run (docs/dev/plan.md's interaction note:
     * the pass runs before possessify/MRL/counter). Counts, not booleans,
     * for the same reason RX_VM_RUNGS is a mask rather than a scalar: a
     * pattern can carry more than one mergeable/factorable alternation and a
     * boolean would collapse that. Read by BOTH emitters (this pass touches
     * the AST before either engine is built, unlike possessify/revdet's
     * VM-only marks), so the stamp macro lives in the SHARED prologue
     * (pcrec_emit_prologue), not in emit_vm.c alone. Zero under
     * `-fno-altcls-merge`/`-fno-altcls-factor` by construction: the deny
     * checks sit at the top of the functions that would otherwise increment
     * these, so a denied build's stamp is indistinguishable from "nothing to
     * merge/factor here" — the same "no trace" rule possessify's denial
     * follows. The UTF-8 lowering's box merges (the same owner, the same
     * `-fno-altcls-merge`) are NOT counted here ([RUN-POS-SET] stage 1):
     * the program bytes and the tables already record them. */
    int    altcls_merges;    /* stage 1: alternation runs folded into one class */
    int    altcls_factored;  /* stage 2: alternation runs prefix-factored */
    /* [M6.5.2] WHICH ENCODING RESIDUAL ENTRIES THIS ARTIFACT NEEDS — an OR of
     * PCREC_ENCE_* (src/enc/enc.h). `PCREC_ENCE_NEXT_POS` is always in it
     * (docs/spec/match_api.md §3.1 promises that entry unconditionally); the
     * two backreference entries are added by the VM emitter as it emits them,
     * so the mask is DISCOVERED BY EMITTING rather than predicted by a second
     * walk — the same discipline the class pool and the cursor local already
     * follow, and the reason the prologue is written after the program body.
     *
     * A backref-free artifact therefore carries exactly the residual text it
     * always did, which is what makes §11.3's byte-identity gate hold for the
     * seam as well as for the engine. */
    unsigned enc_mask;
    StrBuf csb, hsb;
    /* The attempt's decision stamps as rows, in the artifact's order
     * (`PcrecDecision`): the first row, the row the next one goes in after
     * (NULL: at the head), and the late groups' places. */
    PcrecDecision *decs, *dec_at, *dec_mark[PCREC_DEC_NMARKS];
    /* [M4.5b] the VM emitter's scratch buffer for the matcher's BODY. It is
     * Job-owned rather than a local in pcrec_emit_vm for one reason: the body
     * must be produced BEFORE the text that precedes it (the class pool, the
     * cursor local, RX_NSTATE are all discovered by emitting), and any
     * pcrec_ctx_fail during that emission longjmps out — a stack-local StrBuf would
     * leak its heap buffer on exactly the path the sanitizer battery checks. */
    StrBuf vmsb;
    /* [M4.5c] the emitted-program LISTING (DD-8, engine_m4.md S10), filled
     * only when Ctx.want_ir is set. Job-owned for vmsb's reason. */
    StrBuf irsb;
    /* [ART-SIZE] the VM emitter's two SCRATCH buffers, Job-owned for vmsb's
     * reason and found the same way: r42's S3 fix gave `vmsb` an early stop,
     * so an attempt stopped for its size longjmps out from INSIDE the emission —
     * and the union battery's LeakSanitizer axis caught the two function-local
     * StrBufs that were live at that moment (the span-loop's inline test text
     * and a class description in the listing), 2 x 256 B on the R1 witness.
     * A scratch buffer is RESET (len = 0) at each use and never freed by its
     * user; `job_cleanup` frees both on every path. */
    StrBuf scr_test, scr_desc;
    /* [M4.7b/K7] Strings taken out of the three buffers above and not yet
     * handed to the caller — Job-owned for exactly that window, so an
     * allocation failure between two takes frees rather than strands them.
     * NULL at every other moment; see compile_driver's tail. */
    char *out_c, *out_h, *out_ir;
    /* [ART-SIZE] The emitted VM node count this run produced — `Vm.nlabel`,
     * published here at the end of `pcrec_emit_vm` because the size term's
     * ladder needs it and `Vm` is emitter-local. It is the SAME number
     * `--emit-ir`'s "program N labels" line prints, so the two cannot drift.
     * 0 on a DFA artifact, which has no VM nodes. */
    int vm_emitted_nodes;
    /* [ART-SIZE] The rung bitmask this run emitted (`Vm.rungs`, the same value
     * `<PREFIX>_VM_RUNGS` stamps). The size term reads ONE bit of it: the
     * COUNTER rung's. `K` is the counter rung's chunking factor and affects
     * NOTHING else, so a pattern whose artifact never took that rung cannot
     * change size at any K, and running the ladder on it is provably wasted
     * work. Bit 4 (0x10) — kept in step with emit_vm.c's `vm_rung_bit[]` by
     * the same contract `<PREFIX>_VM_RUNGS`'s own block states. */
    unsigned vm_rungs;
    /* K207 what a size refusal of this VM attempt asks of the count pass, set
     * by `vm_plan` before its first refusal. `vm_unroll_helps`: some repeat
     * would be written in fewer copies at `K` = 1, the fewest any factor gives.
     * `vm_nodes_fit`: no limit but the two byte limits is known to be crossed,
     * so raising those would let this attempt ship. */
    bool vm_unroll_helps, vm_nodes_fit;
    /* [ART-SIZE] THE ARTIFACT'S DECLARED CAPACITY, published for the size
     * term's ladder the same way and for a sharper reason than the two above.
     * These are the exact values `rx_info`'s `.frame_capacity` and
     * `.subject_ceiling` carry (D44.1: what the artifact ENFORCES, learnable
     * without triggering PCREC_ERR_FRAMES), captured per attempt.
     *
     * MEASURED, and this is why the fields exist: `K` is answer-identical in
     * the LANGUAGE and NOT in the DEPTH an artifact reaches. `^(a(?1)?b)$`
     * stamps `subject_ceiling` 512 at the default K and 341 at K=1 — a
     * smaller K raises the per-iteration frame need, so the same default
     * budgets carry a shorter subject. A compiler-chosen K that turns a
     * MATCH into a frames give-up is an answer change no flag asked for, so
     * `size_term_choose` treats a rung that would LOWER either number as not
     * a candidate at all (docs/design/artifact_size_term.md §3.3a). An
     * explicit `--unroll=K` may still lower it: that is the caller's own
     * choice, and `docs/spec/limits.md` says so.
     *
     * Sentinels are the emitter's: `frame_capacity` -1 = unbounded,
     * `subject_ceiling` 0 = no ceiling (a limit under one byte is 1, K209).
     * BOTH mean "no bound" and therefore compare as +infinity, never as zero:
     * a rung that declares a ceiling where the default declared none has
     * LOWERED it. */
    long long vm_frame_capacity;
    SubjectReach vm_subject_ceiling;
    /* [K64] Whether this attempt's VM program never pushes a resume frame —
     * `!Vm.has_push`, the value `<PREFIX>_VM_FRAMELESS` stamps, published by
     * `vm_plan_entry` BEFORE `pcrec_emit_prologue` runs (unlike the three
     * fields above, which are published at the end of `pcrec_emit_vm`)
     * because the pre-check admission (`req_admit`, src/gen/emit_dfa.c) is
     * asked in the prologue and reads it: a frameless program cannot
     * backtrack, so its one attempt is linear. Meaningless on a DFA artifact
     * and never read there. */
    bool vm_frameless;
    /* [PATFACTS] THE PATTERN-FACTS RECORD (src/facts/facts.h): the start
     * anchor, the end window and the necessary set/run/byte, each derived
     * ONCE per attempt on its first ask, behind one accessor per fact. Zeroed
     * with the `Job` (one `calloc` per attempt), so the retry ladder resets
     * it for free. Read ONLY through `pcrec_fact_*` — never a member. */
    PatFacts pf;
    /* [FINDINGS] B1: this attempt's findings consumption record and memo
     * (src/core/findings.h; design §6.4). Per ATTEMPT, like every field
     * here, so the stamp reports what the final attempt asked. */
    PcrecFindRec find;
    /* [MEMFN] R4c the memfn kit's per-attempt state (src/gen/memfn_sites.c):
     * the attempt's `mf_art`, begun at its first ask and ended by the stamp
     * pass, so a size-ladder re-emission starts clean (integration.md §14.0,
     * §14.8); and the pre-check site the search entry's define point
     * described for its use point (src/gen/emit_dfa.c's `struct MemfnPre`),
     * NULL where none. */
    struct mf_art *mf;
    const struct MemfnPre *mf_pre;
    /* [XARCH-DEV] U3 the CPU target's REGION (src/gen/memfn_targets.c,
     * `pcrec_emit_target_open`/`_close`): open now; the attempt's end
     * refuses one left open. Whether a region is written at all is
     * `pcrec_memfn_target_has_region` (the field that cached it lost its
     * last reader at P1 and was dropped, R-48 unit N3). */
    bool region_open;
    /* [KIT-VERIFY] U1 Z2 this attempt's `cover` decision (src/gen/known.h's
     * `PcrecCover`: the `cover_conj[]` walk, the records it read and the
     * kit's class for the REPORT description), memoized on first ask, NULL
     * before it. */
    struct PcrecCover *cover;
    /* [LANDWALK] this attempt's landmark-walk ADMISSION (`PcrecLmwalk`,
     * src/gen/lmwalk.c: the `lmwalk_conj[]` walk over the candidates, the
     * chosen landmark and the counterfactual NEXT read it priced against),
     * memoized on first ask, NULL before it. */
    struct PcrecLmwalk *lmwalk;
    /* [WINDOW-E1] this attempt's analysis object (memfn.h's `mf_analysis`,
     * window_contract.md §3.1), built ONCE, eagerly, by `compile_driver`
     * right after the chain resolves (`pcrec_memfn_analysis_build`), and
     * handed to `mf_art_begin`; NULL for a Job no attempt built. */
    const struct mf_analysis *analysis;
    /* [MEASURE-SET] M0 this attempt's LOADED measurement set (src/core/
     * measures.c's `pcrec_meas_resolve`, right after the analysis chain;
     * docs/design/measure_sets.md §3.4) and its stamp text `id@rev:digest16`,
     * both NULL when nothing was named and the build has no default. LOADED
     * is not CONSULTED: `meas_consulted` is the memfn kit's `consulted`
     * (R-MS2), read at this attempt's `mf_art_end`, and only a consulted set
     * is stamped (§3.5). `mf_ms` is the view the kit's art is handed
     * (R-MS1), built eagerly beside `meas` by `pcrec_memfn_measures_build`.
     * A compound part takes all three from its walk (`PcrecEmitIn.meas`). */
    const KsMeasSet *meas;
    const char *meas_stamp;
    bool meas_consulted;
    const struct mf_measures *mf_ms;
    /* [MEMFN] R17-a the VM hat's FIND, defined above `<searchfn>_run`
     * (`pcrec_emit_vm_start_define`) for its entry and retry seeks
     * (src/gen/emit_dfa.c's `struct MemfnFind`); NULL where none. */
    const struct MemfnFind *mf_vmhat;
#ifdef PCREC_CAND_TRACE
    /* [MEMFN] R17-b' B2 the class the start-search readers consumed per
     * site, which the site's define is held to (src/gen/emit_dfa.c's
     * `struct CandAsked`, trace build only); NULL until the first ask. */
    struct CandAsked *cand_asked;
#endif
    /* Whether the prologue declared `<string.h>` (`pcrec_emit_prologue`):
     * every header the kit's text needs must be one it declared (§14.8). */
    bool string_h;
    /* [EMIT-ENTRIES] the linkage closure (src/gen/entries.c): PcrecEntry
     * bits EXPORTED and kept STATIC; every other entry is OMITTED. Written
     * once per attempt by `pcrec_entry_shape`, before the first entry;
     * `entry_shaped` says it has been. */
    unsigned entry_exported, entry_static;
    /* [U3 3d-C] the public matcher entries another emitted function calls,
     * each written once as its static twin `<prefix>__<name>`
     * (`pcrec_entry_twinned`); same mask as the two above. */
    unsigned entry_twin;
    bool entry_shaped;
    /* [COMPOUND] E0c: each entry's combinator on this attempt's shape, from
     * its `entry_rows[]` row (PcrecEntryComb + 1; 0 where the entry has no
     * row on the shape). Read only through `pcrec_entry_comb`. */
    unsigned char entry_comb[PCREC_ENTRY_N];
    /* [FINDALL-NEXT] the entries whose row on this shape is a search BODY
     * (EF_BODY), as PCREC_ENTRY_BIT; read through `pcrec_entry_is_body`. */
    unsigned entry_body;
    /* [COMPOUND] the compound this attempt emits in place of the plain
     * artifact's engine and entries (compound.md §A.3, §A.5), or NULL: the
     * walk's record, owned here (`job_cleanup` frees it with its texts). */
    struct PcrecCompShell *comp_shell;
    /* [COMPOUND] the kit's `MEMFN_FORMS` value as this attempt stamped it
     * (arena; NULL before the stamps render): a part's, for its compound's
     * union (src/gen/stamp_kinds.c's parts-union kind). */
    const char *memfn_forms;
    /* [ENTRY-TABLE] E1 the part-layout state (src/gen/part_layout.c). */
    PcrecPartLayout pl;
    /* [UCP] U3 (review r4 ucpu3 EMIT-1) the artifact's FILE-SCOPE TABLE
     * POOL (src/gen/tblpool.c): every table a machine reads by content, so
     * an identical one is emitted once and shared. Arena entries; `tbl_out`
     * counts those already emitted. */
    struct PcrecTbl *tbl_head;
    int tbl_n, tbl_out;
    /* [ENG-TDFA] the finish this artifact writes its moving groups with, over
     * `fdfa` (src/opt/mark_finish.h); NULL: it writes none. Arena. */
    const struct PcrecMarkFinish *finish;
    size_t finish_len;   /* the bytes of its text in this artifact */
} Job;

/* [UCP] U3 THE TABLE POOL (src/gen/tblpool.c; review r4 ucpu3 EMIT-1): a
 * table an artifact reads, by CONTENT -- C element type and values. Any
 * machine's emitter asks `pcrec_tbl_ref` for its table under the name it
 * would give it and gets back the pool's name for that content: its own on
 * first sight, the first asker's when an identical table is already pooled.
 * `pcrec_tbl_emit` writes every table pooled since its last call at file
 * scope, so a table is defined once, before every function that reads it.
 * `pcrec_tbl_done`, at the artifact's end, refuses one that pooled a table
 * it never emitted (a reference nothing defines), never a silent copy. */
const char *pcrec_tbl_ref(Ctx *cx, const char *name, const char *type,
                          const int *v, int n);
void pcrec_tbl_emit(Ctx *cx, StrBuf *c);
void pcrec_tbl_done(Ctx *cx);
/* The smallest C element type that holds every value of `v[0..n)`
 * (`unsigned char`, `short` or `int`), for a pooled table's `type`. */
const char *pcrec_tbl_type(const int *v, int n);

/* [M6.3] module `named-groups` — see Ctx.named_groups below for the full
 * rationale. Arena-owned: `name` is a NUL-terminated copy made at
 * declaration time, and the node itself is never freed individually. */
typedef struct NamedGroup {
    const char         *name;
    int                 number;   /* the group's capture number, 1-based */
    /* [DD-13b.W1.3] WHICH SCOPE DECLARED THIS NAME: NULL for the pattern's
     * own — the PRIMARY's — and the DEFINITION's name for a row the composer
     * injected. It is `rx_group_entry.ref`'s value, the column D61 reserved
     * and emitted as a literal `NULL` until this step (`emit_dfa.c`).
     *
     * IT IS ALSO THE SORT KEY'S LEADING TERM, and that is an ABI contract
     * rather than a nicety: `match_api.md` §5.4 documents `nnames` as the
     * entries in `groups[]` and gives a caller a bsearch that walks a name
     * RUN. If injected rows sorted AMONG the primary's while `nnames`
     * counted only the primary's, a caller could miss its own name or land
     * on a library's private group. Sorting `(ref-is-NULL, name, number)`
     * makes the primary's rows a genuine PREFIX, so `nnames` keeps its
     * meaning and the §6 algorithm is correct unchanged over
     * `groups[0..nnames)` forever (w1_impl §2.7's B4, the manager's ruling). */
    const char         *scope;
    /* [DD-13b.W1.3, manager 2026-09-03 19:1x] WHICH SCOPE THE NAME LIVES IN,
     * and it is a SEPARATE question from which definition the group came
     * from. The two used to be one field, and a FLAT import is exactly the
     * case that separates them: `(?&*=name)` puts the exported groups in the
     * CALLER's own scope — that is the form's whole purpose — while they still
     * came from a library and a consumer may reasonably want to know it.
     *
     *   caller scope (`false`)   the pattern's own named groups AND flat
     *                            imports. These form the `nnames` PREFIX, in
     *                            name order, so `match_api.md` §5.4's shipped
     *                            bsearch finds a flat import unchanged.
     *   site scope (`true`)      a `site.group` row from a delivering call.
     *                            Above `nnames`; reached by the qualified
     *                            name.
     *
     * `scope` above keeps its meaning — the DEFINITION the group came from,
     * NULL only for the pattern's own — so a flat import carries both: caller
     * scope AND a non-NULL `ref`. Keying the sort on `scope != NULL` instead
     * would push flat imports out of the prefix and break the one property
     * §6's algorithm depends on.
     *
     * THE UNSOUND DIRECTION IS `false`, so the composer writes it explicitly
     * on every row it creates: a site row that missed the write would be
     * counted by `nnames` and a caller's bsearch could land on a library's
     * private group, which is D87 rule 2 violated at the artifact tier. The
     * parser's own declarations are caller scope and the arena zero is both
     * correct and sound for them. */
    bool                site_scoped;
    struct NamedGroup  *next;
} NamedGroup;

/* The groups of one parsed text by name: `at` maps a name to its index in
 * `run`, and a run is that name's group numbers in ascending order, which is
 * the order they are declared in. Every declaration adds to it
 * (src/parse/mod_named_groups.c), so a duplicate is one lookup and a
 * reference reads its name's run (`pcrec_bref_resolve`, which gives every
 * reference to one name the SAME array). Zero-initialised is empty. */
typedef struct { int *v; int n, cap; } PcrecNameRun;
typedef struct {
    PcrecNames    at;
    PcrecNameRun *run;
    size_t        cap;
    size_t        probes;   /* slots inspected (PCREC_WALK_TRACE) */
} PcrecGroupNames;

/* [M6.5.2] module `backrefs` — ONE PENDING REFERENCE, recorded by whichever
 * spelling produced it and resolved once at END OF PARSE
 * (docs/design/backrefs_design.md §5.3).
 *
 * WHY DEFERRED AT ALL. PCRE2's rule 2 makes `\1`..`\9`'s VALIDITY a
 * whole-pattern question — `\1(a)` compiles, the group is AFTER the escape —
 * and the relative and by-name forms need the final count and the complete set
 * of declarations too (`\g{+1}(a)` is legal; a duplicated name's run is not
 * complete until the pattern ends). One deferred list gives three properties
 * at once: forward references (§3.5) are legal BY CONSTRUCTION rather than by
 * an exception, there is exactly ONE site that decides what "group k exists"
 * means so the numeric, relative and by-name spellings cannot disagree, and
 * the dupnames run resolution (§8.3) happens where every declaration is
 * already known.
 *
 * RULE 3 IS THE EXCEPTION AND MUST STAY ONE: the backref-vs-OCTAL decision for
 * a multi-digit run beginning 1-7 is made AT the escape from `Ctx.ncap`'s
 * count SO FAR, because deferring it would let a later group retroactively
 * turn an octal literal into a backreference. `\10(a)..(j)` is the measured
 * boundary — octal 010, not a reference to group 10.
 *
 * Arena-owned and threaded like `NamedGroup`; `name` is an arena copy. */
/* [DD-14 wave B+C] WHICH RULE THE RESOLVER APPLIES (subroutines_design.md
 * §4.2). ONE LIST AND ONE PASS, not a second list beside it: the pass's whole
 * justification is that it is the ONE site that knows both the final group
 * count and every declaration of a duplicated name, and that is as true of a
 * subroutine call as of a backreference.
 *
 * THE TWO RULES DIFFER IN THE NAME ARM AND NOWHERE ELSE:
 *
 *   PEND_BREF  by number: that group. by NAME: the whole RUN of groups with
 *              that name, ascending — the emitted chain picks the first SET
 *              member at MATCH time (§8.3 of backrefs_design.md).
 *   PEND_CALL  by number: that group, one number. by NAME: the FIRST
 *              DECLARATION with that name, STATICALLY, whether or not it is
 *              set, and a call never retries into the later members —
 *              MEASURED on 10.46 across all four by-name call spellings
 *              (subroutines_design.md §3.4(c)): under DUPNAMES,
 *              `^(?:(?<a>x)|q)(?<a>y)(?&a)$` matches "qyx" and refuses "qyy",
 *              while the `\k<a>` REFERENCE does the opposite.
 *
 * THE ZERO CASE IS NOT A THIRD DIFFERENCE. `(?R)`/`(?0)`/`(?00)` target the
 * AST ROOT, which always exists, so the port answers them itself and queues
 * NOTHING — see `src/parse/mod_recursion.c`'s header. A number that reaches
 * this list is therefore out of range at 0 for BOTH kinds, which is what keeps
 * `(a)(?-2)` (a relative offset computing to zero) an error-115 rather than a
 * silent `(?R)`. */
typedef enum { PEND_BREF, PEND_CALL } PendKind;

typedef struct PendingRef {
    Ast                *node;    /* the A_BREF whose `refs` this fills in, or
                                  * the A_CALL whose `target`/`body` it does */
    PendKind            kind;
    /* An absolute group number, read only when `name` is NULL. It may be ZERO
     * OR NEGATIVE: `\g{-1}` at a count of zero computes 0, and whether a
     * number names a group is the ONE question this list defers. Splitting
     * that check between the port and the resolver would be the second home
     * §5.3 exists to prevent — and it was a real defect, not a hypothetical:
     * it made the `\g` row's own `syntax` refuse at the port, so D65's
     * built-status column called a construct this module BUILDS `unbuilt`. */
    int                 number;
    const char         *name;    /* NULL selects `number`; else resolve this */
    size_t              at;      /* pattern offset the diagnostic points at */
    const char         *what;    /* the spelling, for that diagnostic */
    /* [DD-13b.W1.3] THE COMPOSER'S KEY. True when `pcrec_bref_resolve` left
     * this by-NAME `PEND_CALL` unresolved because a DEFINITION SET was in
     * scope (`Ctx.defer_file_refs`) — i.e. it may be a FILE reference, and
     * the composer owns it. Written EXPLICITLY on every pass through the
     * resolver, in both arms, never left to the arena zero: N3's rule, and
     * here the unsound direction is the same one — a missed write reads
     * "not deferred", the composer skips the reference, and the call reaches
     * `callgraph.c` with `target == 0`, which is `(?R)`'s value and three
     * other situations' (w1_impl §2.5's deleted carve-out).
     *
     * THE `PEND_BREF` NAME ARM IS NEVER DEFERRED. A caller's `\k<w>` must
     * not see a library's `w` (D87 rule 2; w1_impl §2.7's three-walker
     * table), so it keeps today's refusal at today's offset. */
    bool                deferred;
    struct PendingRef  *next;
} PendingRef;

typedef struct PcrecFrame PcrecFrame;

/* K207 WHICH LIMIT refused an attempt for its size, and by how much: the facts
 * of the one diagnostic, kept so that `compile_driver` can write it again at
 * the end of the compile with the advice that is then known to help. EVERY
 * refusal a smaller unroll factor could avoid records one. */
typedef enum {
    SIZE_REF_NONE = 0,
    SIZE_REF_CODE,       /* PCREC_MAX_VM_EMIT_CODE_BYTES */
    SIZE_REF_SOURCE,     /* PCREC_MAX_EMIT_BYTES */
    SIZE_REF_NODES,      /* PCREC_MAX_VM_NODES */
    SIZE_REF_PRODUCT,    /* PCREC_MAX_VM_REPLICATION_PRODUCT */
    SIZE_REF_COPIES,     /* PCREC_MAX_VM_REPEAT_COPIES */
    SIZE_REF_SLOTS,      /* the save slots of inlined calls, `VM_SLOTS_MOST` */
    SIZE_REF_CELLS       /* PCREC_MAX_ATTEMPT_DFA_CELLS */
} SizeRefKind;
typedef struct {
    SizeRefKind        kind;
    bool               stopped;      /* `n` is a lower bound */
    bool               code, source; /* the byte limits to raise, for the first two kinds */
    unsigned long long n, cap;
    bool               groups;       /* it is over by the walk for its moving groups:
                                      * without groups it would fit */
} SizeRefusal;

struct Ctx {
    Arena                arena;
    /* [XARCH-DEV] U3 the compile's one CPU target, derived once per attempt
     * (`pcrec_memfn_target_derive`, src/gen/memfn_sites.h's type) and read
     * through `pcrec_memfn_target`; NULL before. */
    const struct PcrecCpuTarget *cpu_target;
    /* the price in which the memfn kit compares search positions,
     * MF_PRICE_CYCLES or (under `--memfn=no-pair-price`) MF_PRICE_RATE: the
     * kit's own answer, asked once per attempt (`pcrec_memfn_price_derive`)
     * and read through `pcrec_search_price`; 0 before. */
    int                  search_price;
    /* [CHECKERS] U3 step 3d-A which sides' priming walk `prime_pool_emit`
     * emitted (index 0 forward, 1 reverse; src/gen/emit_dfa.c): the seed
     * site's call is checked against THIS record, not against the
     * predicate that decided the emission (r205 R-13 (c)). */
    bool                 prime_walk_emitted[2];
    const char          *pat;
    size_t               patlen;
    size_t               pos;      /* parser cursor */
    int                  depth;    /* parser group-nesting depth (bounded) */
    /* [M4-QUOTING] module `quoting`'s lexer-mode flag (design's own words,
     * RF_LEXICAL's comment above: "a TOKENIZER MODE, not an atom"). True
     * from a NON-EMPTY `\Q` through its `\E` (or true end of pattern, the
     * unterminated case) -- an EMPTY `\Q\E` never sets it, because it is
     * fully transparent and never reaches p_atom/p_class at all (xskip/
     * cls_skip dissolve it before either is called; see parse.c). While
     * true, p_atom and p_class's main loop read raw bytes literally instead
     * of dispatching through the ordinary switch/registry doorway -- the
     * ONLY state this flag changes. `cat_ends`/`xskip`/`cls_skip` are the
     * three places that must close it on `\E` (or true end) BEFORE deciding
     * whether a cat/class item boundary has been reached; see their own
     * comments in parse.c for why the close has to happen there and not
     * inside the quoted-byte reader itself. */
    bool                 in_quote;
    /* [UCP] The end of the ACCEPTED leading run of start-of-pattern options
     * (`(*UTF)`, `(*UCP)`), 0 before any. PCRE2 allows a RUN of them —
     * `(*UTF)(*UCP)` in either order — and a start-of-pattern verb is valid
     * exactly when it begins where this run ends (mod_verbs.c). Written only
     * by the port that accepts one of those verbs. */
    size_t               optrun_end;
    /* SCOPED PARSE STATE (PARSE-1; widened to a struct at MOD-0.5c, the
     * D31-note's "expect a struct, not more bools"). Seeded at parse entry
     * and saved/restored around every BODY-CARRYING group, because that is
     * where PCRE2 restores it: measured 17/17 against libpcre2 10.46,
     * `(?i)` set anywhere inside a group stays in force to the end of THAT
     * group — it leaks across sibling alternation branches, `(a(?i)b|c)d`
     * matching `Cd` — and is restored at the immediately-enclosing `)`, not
     * the outermost one. A top-level `(?i)` is never restored. A BARE option
     * run `(?i)` deliberately escapes its own paren pair's restore — it is an
     * option-setting construct spelled with parens, not a group with a body —
     * which is why the save/restore lives on p_group_body's body-parsing
     * tail, not unconditionally in p_group (the placement IS the scope rule).
     *
     * `opt` is const and caller-owned, so it CANNOT hold this: a module doing
     * D29's "set parse state, parse body, restore" has nothing to set.
     * Module `modifiers`' port (mod_modifiers.c) is the only writer.
     *
     * [M6.2 wave A] IT IS AN OPAQUE POINTER, AND THAT IS THE POINT
     * (assertions_design.md §8.2/§8.6, D62). The invariant is: *scoped
     * modifier state is resolved AT PARSE TIME, onto the node; no post-parse
     * pass reads it.* That was a sentence someone had to remember, and the
     * one pass that forgot — src/opt/possessify.c, reading
     * `cx->mods.multiline` at verdict time, i.e. the parser's END-OF-PATTERN
     * state — was a shipped miscompile waiting for `(?m)` to be accepted.
     * `ParseMods` is now defined ONLY in `src/parse/parse_mods.h`, so this
     * member is an INCOMPLETE TYPE everywhere else: a future analysis in
     * src/opt/, src/ir/, src/gen/ or cli/ that tries to consult it does not
     * produce a subtly wrong verdict, it fails to compile. The enforcement is
     * what stops the invariant decaying; a future `(?X)` modifier physically
     * cannot be consulted after the parse.
     *
     * NULL until `pcrec_parse_mods_init` runs. Every Ctx that can reach a
     * parser or a doorway port calls it — see that function. */
    /* [ART-SIZE] What the size term decided, set by compile_driver before the
     * FINAL emission and read by the stamp block (D81: a selection fact is
     * stamped whether or not it fired, so `size_term_why` is never NULL on a
     * VM artifact). It is computed in the DRIVER and not in the emitter
     * because only the driver has seen the whole ladder — an emitter run knows
     * its own K and nothing about the alternatives it was chosen over. */
    const char          *size_term_why;
    ParseMods           *mods;
    /* THE RUNNING CAPTURE COUNT (MOD-0.1, design §18.1 as Frank resolved
     * it: there is NO scanner). Incremented at p_group_body's capturing-`(`
     * hook — group numbers are assigned by opening-paren order, so the
     * count AT a point in the parse is what PCRE2's multi-digit
     * octal-vs-backref rule consults (`\12` is a backreference iff the
     * RUNNING count >= 12, else octal; the TOTAL is irrelevant there). The
     * count at END of parse is the whole-pattern total, which is what
     * validates `\1`..`\9` — deferred resolution: module `backrefs` records
     * pending references and checks them against the final value, and its
     * pending list lands WITH that module (a list nothing can write is
     * unexercised structure, D33 §9.3 / D24's recorded loss — the judgment
     * is in the 2026-08-11 journal entry). Today the count feeds
     * `--count-groups`, the external channel tests/spec_mod0/check02
     * compares against libpcre2's CAPTURECOUNT and err-115 boundary. */
    unsigned             ncap;
    /* [M4.5b] Does this compile want capture OFFSETS out of the matcher?
     * engine_m4.md §5.3: the selection input is the requested OUTPUT, not the
     * presence of a `(`. Seeded from PCREC_NO_CAPTURES at compile entry and
     * read at exactly one place, p_group_body's capturing-`(` hook, which is
     * what makes "--no-captures reproduces today's AST" true by construction
     * rather than by a later erasure pass. Cleared for pcrec_count_groups'
     * describe stop and the syntax-query surfaces, which never emit. */
    bool                 want_caps;
    /* [M4.5c] Produce the emitted-program listing alongside the artifact
     * (DD-8's `--emit-ir`). A QUERY, not a generation axis: it changes what
     * pcrec REPORTS, never a byte of what it emits — which is why it lives on
     * Ctx rather than in pcrec_options, and why the listing is rendered from
     * the emitter's own event stream instead of from a second walk. */
    bool                 want_ir;
    /* [ENG-BREP] the possessification pass's own census, set by
     * pcrec_possessify on every call (SET, not accumulated).
     * `poss_total` counts A_REP nodes in the SOURCE tree, which is the only
     * quantifier population comparable with eng_brep_design.md §2.6's — the
     * emitter's rung marks count a replicated body's copies once EACH, so a
     * census read off those measures replication as much as it measures
     * quantifiers. Reported in --emit-ir's header; nothing else reads it. */
    int                  poss_marked, poss_total;
    /* [ART-POSS-ARMS] which possessify ARM a positive verdict needed, as
     * `PCREC_POSS_ARM_*` bits — SET by pcrec_possessify on every call, read
     * by src/gen/emit_vm.c's `<PREFIX>_VM_POSS_ARMS` stamp (§8.5). */
    unsigned             poss_arms;
    /* Pattern offset of the FIRST capturing `(`, or SIZE_MAX if none — the
     * engine_why stamp's `why_pos` (§5.5). */
    size_t               first_cap_pos;
    /* [M6.2 wave E] Pattern offset of the FIRST `\K`, or SIZE_MAX if none.
     *
     * IT IS THE DIAGNOSTIC'S SOURCE AND NOT THE VERDICT'S, deliberately.
     * `forces_kreset` (src/opt/select_engine.c) answers "does this AST carry
     * an A_KRESET" by WALKING THE TREE, because that is the honest question —
     * the reported start is path-dependent exactly when such a node exists,
     * and a parse-time counter would keep saying VM after a future rewrite
     * deleted the node. This field only supplies the `engine_why` stamp's
     * offset, which the AST has no room for (no node carries a source
     * position). It is read ONLY when the walk already found a node, so it
     * cannot be stale in the direction that matters. */
    /* [UTF-VALID] LB: PCRE2's `max_lookbehind` FACT, the number of
     * CHARACTERS `<prefix>_valid_upto` steps back from `startpos` before it
     * validates (docs/design/utf_valid_design.md §1.4, measured on 10.46).
     *
     * A PARSE-TIME RUNNING MAX, as it is in PCRE2, with ONE WRITER PER
     * CONSTRUCT and no walk: `\A`, `\b` and `\B` raise it to 1
     * (src/parse/mod_assertions.c), and a lookbehind raises it to its widest
     * branch in characters (src/parse/mod_lookaround.c — wherever its
     * judging walk settles the width table: at parse time for an OUTERMOST
     * body with no reference and no call, at `pcrec_postresolve` for a
     * deferred one).
     * It is NOT derivable from the tree afterwards, which is why it is not a
     * fact accessor: `\A` and `^` are one node (the SUBJECT_START row) and
     * only `\A` counts, a one-character lookbehind becomes an A_CTX node, and
     * a DEFINE body PCRE2 counts may be dropped. Nesting does not accumulate (a `\b`
     * inside a lookbehind is a max, not a sum), and dead code counts —
     * PCRE2's own rule, copied rather than the true reach, because a larger
     * LB would refuse subjects PCRE2 accepts. `[[:<:]]`/`[[:>:]]` count 1 in
     * PCRE2 and are not built here (src/parse/ext.c refuses them); their
     * producer raises this when it lands. */
    int                  lb_max;   /* writers: `pcrec_lb_raise`; readers outside the parser: `pcrec_lb_max` */
    /* [M4.7b/K7] Running total of NFA-state-list ELEMENTS interned by the
     * subset construction, across every machine this compile builds (forward
     * and reverse are charged to one budget because they are both live at
     * once). This is the compile's dominant memory term and the one nothing
     * bounded — see PCREC_MAX_SUBSET_ELEMS in limits.h for the growth law and
     * the number. Charged through src/ir/dfa.c's `subset_charge` alone, which
     * a checker's finished table also pays (`pcrec_subset_charge`). */
    long long            subset_elems;
    /* [CHECKERS] r162 (u2c3fix follow-up) THE CHECKER-READ COUNT: every
     * tuple-slot examination a closure's checker read makes (src/ir/dfa.c
     * `slot_live`, the one place a slot is examined), summed over the
     * compile. An instrument, read by tests/core/product_check.c's READ
     * RATIO row (a deterministic operation count in place of a CPU ratio);
     * gates nothing. A read that bypassed `slot_live` would not count. */
    long long            chk_reads;
    /* [CHECKERS] r300 F2 what the payload edits cost (src/ir/dfa.c `pay_edit`):
     * the members walked by the edits made and not remembered, summed over the
     * compile, the members put in one at a time (`obl_insert`), and the most
     * edits one machine remembered. Instruments, read by
     * tests/bool_ops/span_check.c's `edits` pins; they gate nothing. */
    long long            pay_cells, pay_inserts;
    int                  pay_kept;
    /* [OPT-RETRY-REUSE] The compile's machine memo (src/opt/dfamemo.c),
     * owned by `compile_driver` and lent to every attempt; NULL = none, and
     * `pcrec_build_min_dfa` then builds exactly as the two calls it wraps. */
    struct DfaMemo      *dfa_memo;
    /* [WINDOW-E1] F-5 (D167 addendum 3): the queries the compile's EARLIER
     * attempts consulted (a bit per `PCREC_FQ_*` row), owned by
     * `compile_driver` and lent to every attempt like `dfa_memo`; each
     * attempt's end (`job_cleanup`) ORs its own asks in, and the knowledge
     * stamp reads it, so the stamp is the union over the compile's attempts.
     * NULL outside `compile_driver` (no earlier attempt). */
    unsigned            *find_union;
    /* [MEASURE-SET] M0 the same union for the measurement set (§3.5): true
     * once any attempt's kit read consulted it; owned by `compile_driver`,
     * ORed by `job_cleanup`, NULL outside `compile_driver`. */
    bool                *meas_union;
    /* [SEL-1] (2026-08-28) `auto`'s DFA-cap-overflow contract (plan row
     * [SEL-1]): a `--engine=auto` compile whose DFA build overflows a cap
     * falls back to the VM instead of refusing, and an auto-selected
     * prefilter whose DFA overflows is dropped. The FORCE forms
     * (`--engine=dfa`, `-fprefilter`) stay do-or-die, unchanged.
     *
     * THE GENERAL MECHANISM: the DFA build reports "over budget" as a
     * RESULT the selector's existing fixpoint consumes, not as a special
     * case at the `pcrec_ctx_fail` site. There is exactly one FAIL recovery point in
     * a compile (`compile_driver`'s `setjmp`; an optional DFA build's DECLINE
     * frame receives only its declines, src/core/frame.c), so the fallback is
     * a ONE-SHOT RETRY of the whole pipeline rather than a second recovery
     * point wrapped around the DFA build — `src/core/compile.c`'s retry
     * loop is the only place that decides to retry, and
     * `src/opt/select_engine.c`'s `forces_dfa_overflow` is the only place
     * that reads these fields.
     *
     * `dfa_overflowed` and `dfa_overflow_why` are WRITTEN only by
     * `decline_arrival`'s MANDATORY arm (src/ir/dfa.c; every cap incl. the NFA
     * state cap, K179, is a row of `decline_kinds[]`), immediately before its
     * refusal's `longjmp` (an optional decline writes neither, r160 F-1) — plain fields on `Ctx` rather than arena text,
     * because the retry decision runs in `compile_driver` AFTER
     * `job_cleanup`'s `pcrec_arena_free` has already run on the failed attempt.
     * `dfa_disabled` is the retry's own INPUT, seeded true only on the
     * second (and last) pass compile_driver runs after an eligible
     * overflow: `forces_dfa_overflow` treats it exactly like a VM_ONLY
     * registry row (excludes ENGM_DFA in the one pass over `analyses[]`), and
     * the prefilter derivation drops the prefilter under it too, but on the
     * count-collapsed rescue rung — a retry's own exact DFA build
     * would be the IDENTICAL construction that just overflowed, so
     * attempting it again would cost a second refused build the plan row's
     * cost bound (at most one refused build dearer than `--engine=vm`)
     * forbids. See PCREC_DFA_OVERFLOW_WHY_LEN (limits.h) for the buffer's
     * sizing. */
    bool                 dfa_disabled;
    /* [UCP] U3 SELECTION'S VERDICT that this pattern takes the
     * character-stepped DFA (the `island` row of src/opt/select_engine.c,
     * T4 row 1): written by `pcrec_select_engine` on every attempt, read by
     * the driver (src/core/compile.c builds island NFAs on it, and offers
     * no [SEL-1] retry: the VM cannot read the set). */
    bool                 island_route;
    /* [CHECKERS] U3 step 1 PRODUCT-NODE-RECORD (checkers.md U3 step 1,
     * r193 F2 ruling 1; r170 ruling 3 (a)): THE ATTEMPT's PRODUCT RECORD,
     * written where the lowering row is recorded (src/parse/ctxnode.c
     * `look_build_look`, on every A_LOOK whose row hosts the DFA as a
     * checker), read by the askers of "is there a product node" (engine
     * selection's island exclusion, `attempt-look`, the ONE WHY walk) in
     * place of their whole-AST walks. `first`: the earliest (least
     * `reg_at`) product node; `first_lb`: the earliest product LOOKBEHIND.
     * NULL = none. The attempt is PRODUCT-BEARING exactly when `first` is
     * set (the size policy's one meaning). Per attempt by construction: the
     * driver zeroes the Ctx and parses again on every attempt. Read through
     * `pcrec_look_product_first`/`_lb`. */
    struct {
        const struct Ast *first;
        const struct Ast *first_lb;
        /* [CHECKERS] U3 step 3 THE LATCHED DFA CONJUNCT (checkers.md U3
         * "PRODUCT-BEARING HAS ONE MEANING", r194 F5): the DFA finishes the
         * attempt's search, which is then built from the product. Written ONCE
         * where selection writes the fit (src/opt/select_engine.c) and never
         * recomputed from `job->fit.search`: `pcrec_finisher_settle` moves that
         * after the machines are built, and must not make an attempt
         * product-bearing. */
        bool              dfa;
    } product;
    /* [CHECKERS] U3 step 3 SITE B (checkers.md U3 "The decline"): the
     * running count of table cells this attempt's MANDATORY machines
     * interned (a state's `ncls`, + `nchr` on an island; a priming row's
     * `ncls`), counted at `intern` and the priming row loop (src/ir/dfa.c),
     * tested against PCREC_MAX_LOOKAROUND_DFA_CELLS only on a
     * product-bearing attempt. The trace's `acells`. */
    long long            look_cells;
    /* [CHECKERS] U3 step 3 SITE A ran on this attempt (the lower bound over
     * the first mandatory NFA's checker entries, src/opt/dfamemo.c). */
    bool                 look_lb_done;
    /* [CHECKERS] U3 step 3 THE LAST MANDATORY DECLINE ARRIVAL, as DATA
     * (`decline_arrival`, src/ir/dfa.c, beside `dfa_overflowed`): its
     * `decline_kinds[]` row and argument, so `pcrec_decline_render` renders
     * its WHY under any prefix and `pcrec_decline_site` names it, without
     * parsing `dfa_overflow_why` (u9's first step). */
    struct {
        bool        set;
        int         kind;
        long long   limit, limit2;
        const char *what;
    } decline;
    /* [ENG-TDFA] the last limit an OPTIONAL build crossed, by the same exit: its
     * row (-1: none) and its value, for `pcrec_decline_limit_text`. Cleared by
     * the one build that says it to the user (src/opt/mark_finish.c). */
    struct {
        int         kind;
        long long   limit;
        const char *what;
    } crossed;
    /* [CHECKERS] U3 step 3 the declined lookaround DFA's WHY on the retry
     * (seeded by `compile_driver` from the `decline-product` row's carry
     * when that row fired; "" otherwise), read by selection's
     * `look-declined` row (src/opt/select_engine.c). */
    char                 look_decline_why[PCREC_DFA_OVERFLOW_WHY_LEN];

    /* [OPT-4] WHY THIS ATTEMPT IS BUILDING THE COLLAPSED PREFILTER, or
     * `CR_NONE` if it is not. Ruling B's whole selector: the collapse is never
     * chosen by measuring the pattern, only by an ATTEMPT the driver decides to
     * make after something has already failed.
     *
     * ONE FIELD RATHER THAN A BOOL PER RUNG, because the two rungs differ only
     * in what failed and what the stamp should say, and a second bool would be
     * a second thing to keep in step with the first. `compile_driver` sets it;
     * `pcrec_prefilter_language` reads it as "force the collapse" and for the
     * reason `_LANG_WHY` gives; the build gate asks it only whether the exact
     * NFA is the machine that crossed the NFA cap (K179). */
    unsigned char        collapse_reason;   /* CR_* */

    /* [OPT-4] set at the emitted-size cap's own `pcrec_ctx_fail` sites, immediately
     * before the refusal, so `compile_driver` can tell a size refusal from
     * every other `pcrec_ctx_fail` that arrives at the same `setjmp`. This is
     * `dfa_overflowed`'s shape exactly, and for the same reason: there is ONE
     * recovery point in this compiler, so a rung that wants to act on a
     * particular failure has to label it where it happens. */
    bool                 size_cap_refused;
    unsigned long long   size_cap_bytes;    /* what the artifact measured */
    unsigned long long   size_cap_limit;    /* what it exceeded */
    /* K151, K196 THE SIZE STOP: the lower bounds of code and of source past
     * which an attempt stops emitting (0 only in the check build, which
     * completes every attempt), and whether this attempt stopped, there or at
     * the VM node limit (`size_stopped_nodes`). `size_rung_past_nodes`: a rung
     * of the unroll ladder run this attempt belongs to was within the node
     * limit, whatever else refused it (`compile_driver` keeps it).
     * `size_ask_nodes`: a default attempt under `--size-cap=refuse`, which is
     * refused past the node limit instead of being answered by the ladder, so
     * the count pass says so before a byte limit can stop the attempt. */
    unsigned long long   size_stop_code, size_stop_total;
    bool                 size_stopped, size_stopped_nodes, size_rung_past_nodes;
    bool                 size_ask_nodes;
    SizeRefusal          size_ref;          /* K207: what the final diagnostic says */
    struct PcrecWideMade *wide_made;   /* the lowering's byte trees (lower_enc.c, K260) */
#ifdef PCREC_SIZE_FLOOR_CHECK   /* a test build's record (compile_driver) */
    bool                 size_floor_asked, size_floor_handoff;
    unsigned long long   size_floor_max, size_floor_total_max;
#endif

    /* [K53-SELRETRY] WHICH RUNG OF THE OPTIONAL-CONTRIBUTOR DROP LADDER THIS
     * ATTEMPT IS (`SDR_*` below), and the retry's own INPUT in exactly
     * `dfa_disabled`/`collapse_reason`'s sense: never derived from the
     * pattern, only ever set by `compile_driver` on an attempt it decides to
     * make after a size cap has already refused.
     *
     * IT IS AN ORDINAL AND NOT A BOOL BECAUSE THE MECHANISM IS A LADDER WITH
     * ONE RUNG BUILT, not a switch for one machine. A rung's value means
     * "every contributor up to and including this one is dropped", so a
     * second rung composes with the first rather than replacing it. What the
     * second rung's ARRIVAL owes — and this row deliberately does not decide,
     * having nothing to decide it on (D77) — is the ORDER: rungs must be
     * ordered by what dropping each costs the artifact at run time, cheapest
     * first, and that is a measurement per contributor, not a property this
     * enum can assert. */
    unsigned char        size_drop_rung;    /* SDR_* */
    /* [OPT-REVEND] L2 (LR-S12) did the ladder's `drop-anchored` row FIRE on
     * this compile (its bit in the fired record)? `build_anchored_dfa`'s one
     * reader of the drop, in place of the ordinal: the row is skipped where
     * the drop would GROW the member set (a `rev-end` tie), and a later rung
     * must not drop the machine the skipped one kept. */
    bool                 anchored_dropped;
    /* D164 B3 did the ladder's `drop-end-mark` row FIRE on this compile? The
     * driver's form decision reads it in place of building the lowered
     * machines: the `rev-end` walk keeps today's form (endmark.md §R.5). */
    bool                 end_mark_dropped;
    /* [REQRUN-VM] did the ladder's `drop-handoff` row FIRE on this compile?
     * The VM-side handoff rows read it and decline: the attempt loop's three
     * `req-use` rows and the hybrid prefilter's re-entry (`Job.req_handoff_vm`
     * names what they emit). A DFA artifact's handoff is untouched. */
    bool                 req_handoff_dropped;
    /* K177 did the ladder's `decline-dfa-size` row FIRE on this compile? Then
     * `dfa_disabled` is the DFA's SIZE, not an overflow: `dfa_overflow_why`
     * carries the refused figures, and a DFA drop rung may have fired before
     * it (`esel_of`'s premise check excludes this case). Its prefilter
     * admission row is `overflow-drop`, whose listing `--emit-ir` never
     * shows here: it refuses a DFA-chosen pattern before any size exists. */
    bool                 dfa_size_declined;

    /* [OPT-4] ON THE ATTEMPT THAT OVERFLOWED, was the DFA to be the ENGINE?
     * Seeded by `compile_driver` alongside `dfa_disabled` and meaningful only
     * when that is true. It is the one fact separating
     * `ESEL_OVERFLOWED_DFA` from `ESEL_OVERFLOWED_PREFILTER`, and it cannot be
     * recovered on the retry: by then the DFA is excluded from selection
     * outright, so every fallback attempt reports `chosen == ENGM_VM` whatever
     * the first attempt wanted. Recorded where it is still true, carried like
     * `dfa_overflow_why` and for the same reason. */
    bool                 dfa_was_engine;
    /* The rows of `finisher_rows[]` a late no of an earlier attempt of this run
     * struck, one bit a row (`pcrec_finisher_strike`): selection passes them
     * over. Seeded by `compile_driver`; each run starts with none. */
    unsigned             finisher_struck;
    /* The caller's `--tune` position, what `<PREFIX>_TUNE` says. `opt->tune`
     * is the position whose cells this attempt reads: another one only in a
     * later run of a compile refused for its size (`TUNE_RETURN`,
     * src/core/compile.c), which `tune_returned` marks and `<PREFIX>_ENGINE_SEL`
     * says. */
    int                  tune_asked;
    bool                 tune_returned;
    /* This run of the compile may not search in one pass where today's compile
     * does not: an earlier run did and passed a limit. Written by
     * `compile_driver`; read by the compound walk, for its parts. */
    bool                 one_pass_denied;
    /* This run's caller can hold an artifact that lost its match-here machine
     * (`CompileRun.may_hold`). Written by `compile_driver`; read where a
     * one-pass run loses that machine. */
    bool                 may_hold;
    /* What this run has to say of its artifact, malloc'd text
     * (`CompileRun.says`); the compound walk hands it to the parts. */
    char               **says;
    /* The first NFA is being built and the forecast says the one-pass search:
     * a limit crossed there is met by a one-pass run, though no row is
     * recorded yet. Written by the driver in front of that build; read by
     * `pcrec_scan_moved` until the fork records the row. */
    bool                 one_pass_foreseen;
    /* [DEC-FALLBACK] B2 THE FIRED RECORD (docs/design/dec_fallback.md §1.3):
     * the token payload of every ATTRIBUTING T1 row fired so far on this
     * compile, in FIRING order (each fires at most once), seeded by
     * `compile_driver` from its own record the way `collapse_reason` is. The
     * attribution walk reads it backwards (§1.7) and `VM_PREFILTER_WHY`'s
     * site reads the `pfwhy` cell. Grown by `fit_record` since B3. */
    const FitCells *const *fit_seq;
    int                  fit_nseq;
    /* [CHECKERS] U2 the site of the build in progress (set by
     * `pcrec_build_min_dfa`), read only by `pcrec_build_trace_refused`. */
    const char          *build_site;
    /* K271 the `Dfa.work` and `Dfa.walked` of the machine that declined last,
     * for that line */
    long long            declined_work, declined_walked;
    bool                 dfa_overflowed;
    char                 dfa_overflow_why[PCREC_DFA_OVERFLOW_WHY_LEN];
    /* [LIM-2] N1: true iff THIS overflow is the auto-route work-budget
     * fallback (PCREC_MAX_AUTO_DFA_ELEMS) rather than a hard cap
     * (PCREC_MAX_SUBSET_ELEMS, the two state-count caps). Set ONLY at
     * dfa.c's new check, alongside `dfa_overflowed`/`dfa_overflow_why` and
     * with the same "written on the mandatory arm only, read only by the
     * retry" discipline. `compile_driver` reads it once, at the same point it
     * reads `dfa_was_engine`, to decide whether the one-line stderr note
     * belongs on a successful fallback -- a hard-cap overflow's own
     * successful fallback prints nothing new, exactly as it does today. */
    bool                 dfa_overflow_is_budget;
    /* K179 nonzero iff THIS overflow is the NFA state cap (`decline_kinds[]`'s
     * `nfa-states` row, src/ir/dfa.c): the limit crossed. The exact NFA is the
     * machine that just crossed it, so the retry's collapse rung builds the
     * count-collapsed NFA directly (src/core/compile.c). Same discipline as
     * `dfa_overflow_is_budget`; `compile_driver` latches and seeds it. */
    long long            dfa_overflow_nfa_cap;
    /* [DD-14 wave B+C] THE CALL GRAPH, or NULL for a call-free pattern.
     * Built by `pcrec_callgraph_build` (src/opt/callgraph.c) AFTER every
     * rewriting pass and before emission — see that function's declaration for
     * why the position is load-bearing rather than convenient. Arena-owned and
     * opaque. Its readers: the emitter (src/gen/emit_vm.c), the splice bound
     * (src/ir/nfa.c) and src/opt/lower_enc.c's assert; it stays NULL for a
     * call-free pattern even when the group table below exists. */
    struct CallGraph    *callgraph;
    /* Selection's forecast of the scan-choice table (src/opt/scan_choice.h),
     * made before an NFA exists. WRITER: `pcrec_scan_choice_bound`, once an
     * attempt. READERS: `pcrec_scan_may_attempt` and the fork's comparison. */
    PcrecScanPick        scan_bound;
    /* [VLOOKBEHIND] stage 2 THE GROUP TABLE (`PcrecGroupTab`, declared with
     * the width entries), or NULL when the pattern has neither a call nor a
     * deferred lookbehind. WRITER: `pcrec_callgraph_build`, the only one.
     * READERS, through the accessor `pcrec_group_table`: the judging walk
     * (src/parse/mod_lookaround.c, at `pcrec_postresolve`) and the lookbehind
     * entries (src/opt/mrl.c, by parameter). */
    const PcrecGroupTab *grouptab;
    /* [VLOOKBEHIND] stage 2: how many lookbehind bodies the parser is inside
     * right now. A lookbehind closing at depth 0 is OUTERMOST and is judged
     * there (or deferred); a nested one waits for its outermost's walk
     * (vlookbehind.md §6.2.2 step 5). Written only by module `lookaround`'s
     * port, around its body parse. */
    int                  lb_open;
    /* [M6.3] module `named-groups`: every DECLARED (name, group-number)
     * pair, threaded as an arena-allocated singly linked list in
     * declaration (opening-paren) order — `named_groups` is the head,
     * `n_named_groups` its length. This is a LEXICAL fact about the
     * pattern text, the same tier `ncap`/`ngroups` already are (recorded
     * whether or not `want_caps` is set — a --no-captures build still
     * knows a group's NAME, it simply delivers no caps[] slot for it), so
     * it is populated unconditionally by the module's parser port
     * (src/parse/mod_named_groups.c) and left NULL/0 by every pattern with
     * no named group. src/gen/emit_dfa.c's emit_info_def reads it once, at
     * the end of parse, to build the SORTED `rx_group_entry` array
     * docs/spec/match_api.md §5.4 promises (sort key: strcmp on the name —
     * PCRE2's own PCRE2_INFO_NAMETABLE is sorted exactly this way,
     * measured directly in tests/probes/probe_named_groups.c, which is
     * this decision's evidence). */
    NamedGroup          *named_groups;
    unsigned             n_named_groups;
    PcrecGroupNames      group_names;   /* the same groups, by name */
    /* [DD-13b.W1.3] THE PRIMARY'S OWN CAPTURE COUNT, frozen by the composer
     * immediately before its first sub-parse; `ncap` above then keeps
     * running as definitions are injected above it.
     *
     * `rx_info.ngroups` emits THIS and `RX_NCAPS` emits `ncap + 1` (D61,
     * format_design §2.7): a composed artifact's `ngroups` counts the TARGET
     * pattern's own groups and the definitions' slots sit above it, so a
     * caller's `1..ngroups` means what it always did while `RX_NCAPS` may
     * move when a library changes.
     *
     * ON EVERY NON-COMPOSED COMPILE IT EQUALS `ncap` BY CONSTRUCTION —
     * `compile_driver` seeds it from `ncap` whether or not the composer runs
     * — which is what makes the identity gate's comparison (A) a real check
     * of this change rather than a tautology. */
    unsigned             ncap_primary;
    /* [DD-13b.W1.3] THE DEFINITION SET this compile may draw from, or NULL.
     * Non-NULL only on the `--source` path (`pcrec_compile_defs`); a plain
     * `pcrec_compile` leaves it NULL and the composer returns its argument
     * unchanged, so nothing about a today's compile moves. */
    const struct RxtDefs *defs;
    /* [REVW.3] THE COMPOSER HOOK, or NULL. `compile_driver` calls it at the
     * one position the composer has always run at, and `pcrec_compile`
     * leaves it NULL — so `compile.o` names no `rxt_*` symbol and a
     * matcher-only consumer of `libpcrec.a` does not drag the `.rxt` tier
     * in through the pipeline driver. `src/core/compile_defs.c` is the only
     * translation unit that sets it, to `pcrec_rxt_compose`, and `cli/main.c`
     * is the only thing that pulls that object in.
     *
     * IT IS A HOOK AND NOT A WEAK SYMBOL: a weak definition is a linker
     * trick standing in for a structural fact, and ld64 and GNU ld do not
     * spell it the same way (lens 6 §1.4). Setting it costs the same test
     * `cx.defs` already cost — `compile.c:715-724` already recorded that the
     * composer path is inert whenever `defs` is NULL, which is every entry
     * but this one — so no artifact moves. */
    PcrecComposeFn       compose;
    /* [DD-13b.W1.3] DECIDED (6): defer an unresolved BY-NAME `PEND_CALL`
     * instead of refusing it, because it may name a DEFINITION rather than a
     * group. Set from `defs != NULL` at compile entry and read at exactly one
     * place, `pcrec_bref_resolve`'s call-by-name arm.
     *
     * IT IS A FLAG ON `Ctx` AND NOT A CHANGE TO `pcrec_parse_info`, on
     * purpose: that is the ONE parse entry point, shared by
     * `--count-groups`, `--explain` and the built-status probe, and making it
     * composition-aware would put a FILE-level concern inside the parser. */
    bool                 defer_file_refs;
    /* [M6.5.2] module `backrefs`: every reference this pattern made, in
     * REVERSE declaration order (prepended, like `named_groups` above), and
     * how many. Resolved in one pass by `pcrec_bref_resolve` at the end of
     * `pcrec_parse_info`. NULL/0 for every pattern with no backreference,
     * which is what makes the whole mechanism cost a backref-free compile
     * nothing. */
    PendingRef          *pending_refs;
    unsigned             n_pending_refs;
    /* [VAR] module `vars`: THE DISTINCT SELECTORS this pattern mentions, in
     * FIRST-MENTION order, and how many. Filled by `pcrec_vars_resolve` at
     * the end of `pcrec_parse_info`, which is the one place that has seen
     * every reference — including the ones nested inside another reference's
     * operator WORD, which a per-node walk at the doorway would miss.
     *
     * FIRST-MENTION ORDER IS THE CONTRACT, not an implementation detail: it
     * is the order `<PREFIX>_VAR_<NAME>` indexes are assigned in and the
     * order `rx_info.vars` lists names in, so a caller reading that table
     * and a reader of the emitted source see one order. NULL/0 for every
     * pattern with no variable, which is what makes the whole mechanism cost
     * a var-free compile nothing. */
    const char         **var_names;
    unsigned             n_vars;
    PcrecNames           var_name_at;   /* a name -> its index in `var_names` */
    /* [VAR] THE DISTINCT EXPANSIONS, keyed by CANONICAL RENDERING, in
     * first-mention order — a SECOND table beside the names above, and the
     * two genuinely count different things rather than one fact twice.
     *
     * `${v}` and `${v:-d}` name ONE variable and have TWO answers: bare
     * refuses when the slot is unset, the default form substitutes. So the
     * caller-facing table (`rx_info.vars`, `<PREFIX>_NVARS`) is keyed by
     * NAME, and the artifact's own resolved `(p, len)` table is keyed by
     * EXPANSION — which is what `Ast.u.var.slot` indexes. Two references
     * spelled identically share a slot, which is why the key is the render
     * rather than the node.
     *
     * NULL/0 for every pattern with no variable.
     *
     * `var_exp_keys[i]` is `var_exps[i]`'s canonical rendering, rendered
     * ONCE when the expansion is interned and read by every later lookup:
     * re-rendering each earlier expansion per new one retained E(E+1)/2
     * scratch renders in the arena (review r96 COST-1). Same length and
     * growth as `var_exps`; `var_exp_at` maps a rendering to its index. */
    const VarExp       **var_exps;
    const char         **var_exp_keys;
    unsigned             n_var_exps;
    PcrecNames           var_exp_at;
    /* WHY THIS ATTEMPT FAILED, written by `pcrec_ctx_raise` before its jump, so
     * `compile_driver`'s landing can tell a failure that is no verdict on the
     * pattern (`FIT_L_BROKEN`) from a refusal, ahead of every rung's own
     * eligibility test and of the `[ART-SIZE]` ladder's "this K is out" catch
     * (K60, D109). Per attempt with nothing to reset: `Ctx cx` is a loop-local
     * zeroed at the top of every attempt. What limit was crossed is separate
     * (`size_cap_refused`, `dfa_overflowed`). */
    PcrecCause           cause;
    /* [ARENA-SCOPES] D-7 THE LENT CHANNEL ([K163]): true while a nested part
     * compile runs under this Ctx (`pcrec_ctx_lend`/`pcrec_ctx_unlend`,
     * compound.c `walk_part` only), and the uses of this Ctx's error channel
     * counted meanwhile by `pcrec_err_chan` (an ALLOCATION through an Arena
     * or a StrBuf whose `.cx` is this Ctx, made from inside the inner
     * compile's recovery point; a refusal-only use longjmps before the
     * count is read and is covered by the scanner's seam rule instead).
     * The count is `chan_uses - lent_base`: `pcrec_err_chan` bumps
     * `chan_uses` on EVERY use, lent or not (one add on the hot path, no
     * flag read, lane f4flag), and `pcrec_ctx_lend` snapshots it into
     * `lent_base`. WRITTEN and READ by arena.c only; zeroed per attempt by
     * the same memset as `cause`. */
    bool                 lent;
    uint64_t             chan_uses;
    uint64_t             lent_base;
    /* The interval sets' work this attempt (src/core/cpset.c): builder
     * operations, and the intervals they compared plus one each, plus one per fold
     * link looked at. A count for the growth
     * witness (`pcrec_cpset_work`); no decision reads it. */
    int                  cpset_ops;
    long long            cpset_steps;
    /* [REL-1.11] THE PER-COMPILE ENABLED FEATURE SET. Resolved ONCE by
     * `compile_driver` from `pcrec_options.features` (NULL = the CLI's own
     * bare-invocation default, `pcrec_default_features`), via the PURE
     * `pcrec_enabled_resolve_spec` — no global write, which is what makes
     * two concurrent `pcrec_compile()` calls asking for different
     * `--features` values safe under D19 (see `pcrec_feature_enabled`'s own
     * comment above for the full argument). Every doorway reached from a
     * real compile reads THIS field, never the process-global mask in
     * src/parse/enabled.c — that global keeps its OTHER customers
     * (--probe-ask/--count-groups/--list-source, --list-syntax's
     * built-status probe) exactly as it was; their own throwaway `Ctx`es
     * seed this field from `pcrec_enabled_mask()` instead (see
     * src/dump/syntax_dump.c). `enabled_label`/`enabled_modules` are
     * `emit_feature_comment`/`emit_feature_macros`'s own copy of D37's
     * self-describing artifact stamp, sized exactly like the global's own
     * buffers (enabled.c). */
    unsigned             enabled_features;
    char                 enabled_label[24];
    char                 enabled_modules[512];
    jmp_buf              jb;
    /* [CHECKERS] U2c-2 THE INNERMOST RECOVERY FRAME (`PcrecFrame`, below;
     * src/core/frame.c): the stack every landing arms and lands through.
     * `compile_driver`'s FAIL frame (its buffer is `jb` above) is the bottom;
     * an optional DFA build's DECLINE frame sits above it while the build
     * runs, and `--emit-facts`' force loop arms a FAIL frame per forced ask
     * (r163 R-7). `pcrec_ctx_fail`/`pcrec_ctx_nomem` raise to the innermost
     * frame that receives them (`pcrec_frame_raise`); NULL where no frame is
     * armed (a throwaway Ctx's doorway: the raise falls back to `jb`). */
    PcrecFrame          *frame;
    /* [CHECKERS] r163 R-2 THE OPEN SUB-PARSES (`ParseSave`, below), newest
     * first: each holds the parse context its sub-parse swapped out, so the
     * recovery frame's `parse-context` row can put the context back when a
     * jump skips the sub-parse's own restore. NULL while no sub-parse runs. */
    struct ParseSave    *psave;
    pcrec_error         *err;
    const pcrec_options *opt;
    /* [FLAG-DEMOTE] the attempt's INTERNAL deny keys (map 1.1, r241 F5):
     * built by the driver once per attempt from the lever, the dial and the
     * size-cap ladder. It lives HERE and never on `opt`, so every `cx->opt`
     * swap (a facts view, a sub-parse, a recovery frame) leaves it alone.
     * Read through `pcrec_cx_xhas` / `pcrec_cx_denies`. */
    PcrecXSet            xdeny;
    /* [K79] the CALLER's `-p` prefix. `opt->prefix` is the placeholder
     * (PCREC_PREFIX_PLACEHOLDER) on every emitting compile; this is what
     * `pcrec_sb_render_prefix` and `pcrec_ctx_fail`'s render of an internal
     * error put back. The default options' prefix on the describe route
     * (`pcrec_count_groups`), which renders nothing. */
    const char          *user_prefix;
    /* [EMIT-ENTRIES] the driver-tier emission input (PcrecEmitIn above), or
     * NULL: the default request. Read only through `pcrec_entry_linkage`. */
    const PcrecEmitIn   *emit_in;
    /* [COMPOUND] THE STAMP FILTER (compound.md §A.7): when set, every stamp
     * the primitives write (`pcrec_sb_stampf` and its siblings, any buffer
     * whose `.cx` is this compile) is handed to it with its formatted value,
     * and it answers the value to write, NULL keeping it. A compound's shell
     * sets `pcrec_stamp_compound_filter` (src/gen/stamp_kinds.c): a
     * pattern-level stamp keeps P's value, a machine-level one takes its
     * declared compound value, an unclassified one is an internal error. */
    const char *(*stamp_filter)(Ctx *cx, const char *name, const char *value);
    /* [COMPOUND] `<PREFIX>_COMPOUND`'s value on this attempt ("none", a row
     * name, "forced-off"), set by `compile_driver` from the walk; NULL reads
     * "none". */
    const char          *comp_stamp;
    /* [COMPOUND] the arrival label of an emitted-size refusal of an
     * ASSEMBLED compound: `fit_rungs[]`' `drop-compound` row reads it. */
    bool                 comp_assembled;
    /* [INLINE-C] 1b the number of callout sites (A_CALLOUT nodes) the parse
     * built: the port counts, `pcrec_callout_sites` numbers them 1..n in
     * textual order, and a pattern with none skips every callout pass and
     * emits nothing callout-shaped (the identity gate's zero movers). */
    int                  ncallouts;
    /* [INLINE-C] 1b the sites by number, `[1..ncallouts]`, written by
     * `pcrec_callout_sites`: the stamps' binding list and the listing's
     * `callouts` section read them. */
    const Ast          **callout_nodes;
    /* [INLINE-C] stage 2 the number of embedded code segments the parse
     * built (`CO_CODE` sites): the port numbers each `seg` 1..n. */
    int                  ncodesegs;
    /* [INLINE-C] stage 2 the definition whose text the composer is parsing
     * right now (src/parse/rxt_compose.c `rc_bind`), or NULL while the
     * target's own pattern is parsed. The code port reads it: code inside a
     * definition read from another file is REACHED code (inline_c.md §5.2,
     * §5.4 row 3) and is refused before pins. */
    const struct RxtDef *code_def;
    /* [INLINE-C] stage 3 the composed definitions' WRAPPERS (group `no`,
     * the body under it, the definition, its callout-site count), written
     * by the composer: the sites pass visits a definition's sites through
     * the calls that reach it (inline_c.md §1.9). */
    const struct PcrecDefWrap *defwraps;
    int                  ndefwraps;
    /* [CHECKERS] U7b the number of A_BOOL nodes. The parse counts the ones it
     * builds, the target's and every inserted definition's; from the tree
     * check on it is the number in the tree, written with `span` below. 0
     * skips the finishing pass, the tree check and the resolver, so a pattern
     * without `&` pays one test each. */
    int                  nbools;
    /* [CHECKERS] U7b THE SPAN RECORD (span_row.md "Record"): the attempt's
     * earliest A_BOOL by pattern offset, NULL when the tree has none. Written
     * by the tree check (src/opt/span.c), and again by a pass that copies or
     * drops such a node (`pcrec_span_record`); every later question ("is
     * there an `&`?", "at which offset?") reads this one field. */
    const Ast           *span;
    Job                 *job;
};

/* The index in `cx->defwraps` of the inserted definition whose wrapper is
 * group `no`, or -1. Wrappers are numbered above the pattern's own groups. */
static inline int pcrec_defwrap_of(const Ctx *cx, int no)
{
    if (no > (int)cx->ncap_primary)
        for (int i = 0; i < cx->ndefwraps; i++)
            if (cx->defwraps[i].no == no) return i;
    return -1;
}

/* FLAG-ACCESS-BEGIN ([FLAG-DEMOTE] the attempt's key set, read off `Ctx`) */
/* Does the attempt deny internal key `k`? The direct reader (map 1.2 B). */
static inline bool pcrec_cx_xhas(const Ctx *cx, PcrecXKey k)
{
    return cx && pcrec_xset_has(cx->xdeny, k);
}
/* The attempt's whole deny pair for an evaluator (NULL cx: all zero). */
static inline PcrecDenies pcrec_cx_denies(const Ctx *cx)
{
    PcrecDenies d = { 0, { 0 } };
    if (cx) { d.flags = cx->opt ? cx->opt->flags : 0; d.x = cx->xdeny; }
    return d;
}
/* FLAG-ACCESS-END */

/* [CHECKERS] U2e-2 R3: the compile's harness levers (NULL on every shipped
 * compile: `PcrecEmitIn.harness` is the harness entry's alone). */
static inline const PcrecHarnessOptions *pcrec_harness_of(const Ctx *cx)
{
    return cx->emit_in ? cx->emit_in->harness : NULL;
}

/* [KIT-VERIFY] U1 Z2 is this compile the harness lever's `--harness=kit-proof`
 * (PcrecHarnessOptions.kit_proof)? Read only by the KITPROOF trace record
 * (the lever changes no byte). False on every shipped compile. */
static inline bool pcrec_kit_proof_routed(const Ctx *cx)
{
    return pcrec_harness_lever_on(pcrec_harness_of(cx), LEVER_KIT_PROOF);
}

/* The price pcrec's estimates of the kit's search position are asked in
 * (`pcrec_find_pos_cost`'s `price`), so that the estimate and the
 * kit's pick part under neither spelling of the switch. A read before intake
 * derived it is refused, never answered with a presumed price. */
static inline int pcrec_search_price(Ctx *cx)
{
    if (cx->search_price == 0)
        pcrec_ctx_fail(cx, 0, "internal error: the price of a search was read "
                       "before it was derived");
    return cx->search_price;
}

/* [UTF-VALID] Raises `Ctx.lb_max` (PCRE2's `max_lookbehind` fact) to `n`
 * characters: the one spelling of the running max its writers share. */
static inline void pcrec_lb_raise(Ctx *cx, int n)
{
    if (n > cx->lb_max) cx->lb_max = n;
}

/* [UTF-VALID] The pattern's declared lookbehind length in characters
 * (`Ctx.lb_max`, PCRE2's `max_lookbehind`): the one read for every reader
 * outside the parser, so the field's storage stays the parser's own. */
static inline int pcrec_lb_max(const Ctx *cx)
{
    return cx->lb_max;
}

/* [M6.2 wave A] `Ctx.mods`' type is DELIBERATELY INCOMPLETE HERE (§8.6): the
 * definition lives in src/parse/parse_mods.h and nothing outside src/parse/
 * includes it, so "no post-parse pass reads cx->mods" is a compile error
 * rather than a review finding. Seed it before any parse or doorway call. */
void pcrec_parse_mods_init(Ctx *cx);         /* src/parse/parse.c */

/* [CHECKERS] r163 R-2 A SUB-PARSE's saved PARSE CONTEXT: every Ctx field the
 * parser reads or writes as its running state, as it stood before the
 * sub-parse swapped in another text (`\Z`'s definition, src/parse/
 * definitions.c; an `.rxt` definition, src/parse/rxt_compose.c), and the
 * sub-parse's own options. ONE spelling of the swap for both, and arena
 * memory, never a stack frame: `Ctx.opt` points at `subopt` while the
 * sub-parse runs, and a jump that skips the sub-parse's return must leave
 * nothing pointing into a dead frame. `pcrec_parse_sub_enter` pushes one
 * (on `Ctx.psave`), `pcrec_parse_sub_leave` restores and pops it on the
 * normal return; the recovery frame's `parse-context` row (src/core/
 * frame.c) restores and pops every record above its mark on a jump. */
typedef struct ParseSave {
    struct ParseSave    *outer;
    const char          *pat;
    size_t               patlen, pos, optrun_end;
    int                  depth, lb_open;
    bool                 in_quote;
    unsigned             ncap, enabled_features;
    ParseMods           *mods;
    const pcrec_options *opt;
    NamedGroup          *named_groups;
    unsigned             n_named_groups;
    PcrecGroupNames      group_names;   /* the same groups, by name */
    PendingRef          *pending_refs;
    unsigned             n_pending_refs;
    const struct RxtDef *code_def;
    pcrec_options        subopt;
} ParseSave;

/* Puts `s`'s saved context back into `cx`: the one restore, read by
 * `pcrec_parse_sub_leave` and by the frame's row. */
static inline void pcrec_parse_ctx_restore(Ctx *cx, const ParseSave *s)
{
    cx->pat = s->pat;
    cx->patlen = s->patlen;
    cx->pos = s->pos;
    cx->optrun_end = s->optrun_end;
    cx->depth = s->depth;
    cx->lb_open = s->lb_open;
    cx->in_quote = s->in_quote;
    cx->ncap = s->ncap;
    cx->enabled_features = s->enabled_features;
    cx->mods = s->mods;
    cx->opt = s->opt;
    cx->named_groups = s->named_groups;
    cx->n_named_groups = s->n_named_groups;
    cx->group_names = s->group_names;
    cx->pending_refs = s->pending_refs;
    cx->n_pending_refs = s->n_pending_refs;
    cx->code_def = s->code_def;
}

/* Starts a sub-parse of `pat` (src/parse/parse.c): saves the context, sets
 * the cursor to the text's start at depth 0 outside any quote, and swaps in
 * a copy of the caller's options whose flag word is `flags`. Everything else
 * (the capture count, the group lists, the feature set, the code port's
 * definition) is the caller's to set after, and then the caller seeds the
 * scoped modifiers (`pcrec_parse_mods_init`, which reads the swapped flags
 * and the feature set). `pcrec_parse_sub_leave` restores the saved context. */
void pcrec_parse_sub_enter(Ctx *cx, const char *pat, uint64_t flags);
void pcrec_parse_sub_leave(Ctx *cx);

/* PARSE-1: what `p_alt` reports about the alternation it just parsed.
 *
 * WHY THIS IS A STRUCT AND NOT AN `int`. The measured requirement is a branch
 * COUNT — conditionals are error 127 above 2 top-level branches and
 * `(?(DEFINE)` is error 154 above 1 — but `pcrec_ctx_fail(cx, pos, ...)` takes a
 * POSITION as a required argument, so a module cannot RAISE that error with a
 * count alone. D26 puts pinning pcrec's own offsets against pcrec's own
 * convention in tier 2; only chasing PCRE2's specific number is tier 3. And a
 * per-branch position is not recoverable after the fact: `Ast` has no position
 * field of any kind, so a design that leaves the AST alone forecloses it
 * unless `p_alt` reports it. One `size_t` at the site that already touches
 * `cx->pos` costs the same as the count.
 *
 * `nbr` counts TOP-LEVEL branches, so it is 1 for an alternation-free body and
 * never 0. `last_bar` is the offset of the LAST `|` p_alt consumed, or
 * SIZE_MAX when there was none — the offending separator for a
 * "too many branches" diagnostic. */
typedef struct {
    int    nbr;
    size_t last_bar;
} AltInfo;

void pcrec_ctx_fail(Ctx *cx, size_t pos, const char *fmt, ...)
     __attribute__((noreturn, format(printf, 3, 4)));
/* The exit of a site that DECLINES the form it was asked to build
 * (PCREC_CAUSE_DECLINED): the one failure of a compound's part that its walk
 * reads as an answer. `pcrec_ctx_fail` raises an internal error or a refusal,
 * by its text, and in a part both fail the whole compile. */
void pcrec_ctx_decline(Ctx *cx, size_t pos, const char *fmt, ...)
     __attribute__((noreturn, format(printf, 3, 4)));
/* The same exit with the cause stated. */
void pcrec_ctx_raise(Ctx *cx, PcrecCause cause, size_t pos, const char *fmt, ...)
     __attribute__((noreturn, format(printf, 4, 5)));

/* [M4.7b/K7] The ONE diagnostic for a failed allocation on the compile path,
 * so every such site reads the same and none of them has to invent wording.
 * It is ONE message on purpose: naming which internal table could not grow
 * would tell a caller nothing they can act on, and the two things they CAN do
 * — shrink the pattern, or raise the limit — are the same whichever it was.
 *
 * `pos` is 0 (whole-pattern) at every site: an allocation failure is a property
 * of the pattern's total cost, not of a byte in it. */
void pcrec_ctx_nomem(Ctx *cx) __attribute__((noreturn));
/* K234 The compile's refusal of a file it could not read for `why` (an
 * `errno`), `said` naming the file and the reason: like a failed allocation,
 * which it is for ENOMEM, the compile's answer in every attempt and never a
 * rung's or a trial's. */
void pcrec_ctx_unread(Ctx *cx, int why, const char *said) __attribute__((noreturn));

/* K151 REFUSES EARLY when `code` or `total`, LOWER BOUNDS on the bytes of code
 * and of C source this attempt's artifact would hold, is past three times its
 * limit, so a pattern a limit refuses never pays for the text it is refused
 * for (docs/spec/limits.md §8.1). Each must be PROVABLY no more than what the
 * finished text would measure. */
void pcrec_size_floor(Ctx *cx, unsigned long long code, unsigned long long total);

/* Would `pcrec_size_floor` refuse on this much code? For a pass that must
 * reach the refusal without first building what it is about. */
bool pcrec_size_past_stop(const Ctx *cx, unsigned long long code);

/* Refuses this attempt for a VM program of at least `nodes` nodes, past
 * `PCREC_MAX_VM_NODES`: a SIZE refusal, so the unroll ladder and the size rows
 * answer it (docs/spec/limits.md §8.4). */
void pcrec_size_stop_nodes(Ctx *cx, long long nodes) __attribute__((noreturn));

/* Refuses this attempt for a DFA of `cells`, past `PCREC_MAX_ATTEMPT_DFA_CELLS`,
 * before any of it is written: a SIZE refusal, answered by the rows that give
 * the machine up or make it smaller. */
void pcrec_size_stop_cells(Ctx *cx, unsigned long long cells, unsigned long long cap)
    __attribute__((noreturn));

/* Refuses this attempt because its plan already counts `n` of what `kind`
 * names (`SIZE_REF_PRODUCT`, `_COPIES`, `_SLOTS`), past that kind's limit. A
 * smaller unroll factor may still fit, so the ladder is asked (K207). `pos` is
 * the diagnostic's pattern offset. */
void pcrec_size_stop_count(Ctx *cx, SizeRefKind kind, long long n, size_t pos)
    __attribute__((noreturn));

/* [CHECKERS] U2c-2 THE RECOVERY FRAME (docs/design/checkers/checkers.md §3.11, "The
 * ONE decline exit"; decisions.md D109 addendum, which quotes the owner's
 * frame-unwind direction of 2026-12-03 in full). A FRAME is one landing of a
 * non-local exit inside a compile ATTEMPT: its `jmp_buf`, its KIND, the
 * frame below it, and the MARK of every per-attempt registry a jump to it
 * can skip, taken when it is armed. The registries are ONE declared table
 * (`unwind_rows[]`, frame.c): a row is a mark, an unwind-to-mark and the
 * frame kinds it applies to, so no landing carries cleanup code of its own.
 * Heap a jump can skip is forbidden by construction (it is Dfa- or
 * Job-owned, a scope entry, or arena), so the rows are the state a jump
 * strands: the arena's scopes and (DECLINE frames only) its top, the Ctx
 * and Job fields an attempt raises around a window (`cx->opt`, the build
 * site, the facts' quiet depth and arms, the open sub-parses' context) and,
 * in a trace build, the candidate predicate stack, its quiet depth and the
 * running conjunct.
 *
 * WHICH FRAME RECEIVES AN EXIT is ONE declared table too (r160 U1, r163
 * R-7; `frame_receives[]`, frame.c): a raise walks from the innermost frame
 * outward and lands in the first frame that RECEIVES its exit, passing the
 * frames that PASS it; a frame that REFUSES it is an internal error.
 *
 *   FAIL     receives `pcrec_ctx_fail`/`pcrec_ctx_nomem`: `compile_driver`'s,
 *            armed per attempt on `cx.jb`, and `--emit-facts`' per forced
 *            ask (src/facts/facts.c), whose landing marks that one fact
 *            `absent` and RESUMES the loop at the next;
 *   DECLINE  receives only the declines of an OPTIONAL construction
 *            (`dfa_decline`'s table, src/ir/dfa.c), and PASSES a failure:
 *            armed by `pcrec_decline_framed` (src/ir/dfa.c) around a body
 *            of an optional machine (its build, the NFA's priming walk
 *            under its host's frame, or a finish whole). Never a refusal or an allocation
 *            failure (K60's class, D109 addendum).
 *
 * `pcrec_frame_arm` takes the marks and pushes the frame; `pcrec_frame_land`
 * unwinds every row that applies to the frame's kind to its mark (newest row
 * first) and makes the frame the innermost again, discarding any frame the
 * jump skipped (a stale arm), running the rows with the frame already
 * popped so a raising row goes outward and the landing never re-enters
 * itself (r165 R-3); `pcrec_frame_pop` is the normal exit (out of
 * order: internal error); `pcrec_frame_raise` is the ONE jump. Landings
 * OUTSIDE an attempt are out of the mechanism by construction: the three
 * `syntax_dump.c` doorways and the unit-test drivers own a one-shot Ctx that
 * dies at their landing and arm no frame (FRAME-DOORWAYS); a failure there
 * raises to `Ctx.jb`. */
typedef enum { PCREC_FRAME_FAIL, PCREC_FRAME_DECLINE, PCREC_FRAME_KINDS } PcrecFrameKind;
/* The exits a raise carries (the rows of `frame_receives[]`). */
typedef enum { PCREC_EXIT_FAIL, PCREC_EXIT_DECLINE, PCREC_EXIT_N } PcrecExit;
enum {
    PCREC_UNWIND_ARENA_TOP,   /* the arena's top (DECLINE frames; unwound last) */
    PCREC_UNWIND_SCOPES,      /* the arena's open scopes (`Arena.open`) */
    PCREC_UNWIND_LAND,        /* the arena's landing (`Arena.land`) */
    PCREC_UNWIND_OPT,         /* `Ctx.opt`, swapped around a world's fill */
    PCREC_UNWIND_BUILD_SITE,  /* `Ctx.build_site`, set around a DFA build */
    PCREC_UNWIND_FACTS_QUIET, /* `PatFacts.quiet`, raised around a quiet walk */
    PCREC_UNWIND_FACTS_ARMS,  /* `PatFacts.arms_seen`, swapped per derivation */
    PCREC_UNWIND_PARSE,       /* `Ctx.psave`, the open sub-parses' context */
#ifdef PCREC_CAND_TRACE
    PCREC_UNWIND_CAND,        /* [CAND-PATH-READS] the predicate stack + quiet */
#endif
    PCREC_UNWIND_N
};
/* One row's mark: two words, each row's own meaning (frame.c). */
typedef struct { uintptr_t a, b; } PcrecMark;
struct PcrecFrame {
    jmp_buf        *jb;
    PcrecFrameKind  kind;
    PcrecFrame     *outer;
    PcrecMark       mark[PCREC_UNWIND_N];
    bool            landing;   /* its rows are running (r165 R-3: no re-entry) */
};
void pcrec_frame_arm(Ctx *cx, PcrecFrame *f, jmp_buf *jb, PcrecFrameKind kind);
void pcrec_frame_land(Ctx *cx, PcrecFrame *f);
void pcrec_frame_pop(Ctx *cx, PcrecFrame *f);
void pcrec_frame_raise(Ctx *cx, PcrecExit e) __attribute__((noreturn));
void pcrec_frame_decline(Ctx *cx) __attribute__((noreturn));

/* ---- syntax construct registry (D24 / SR-1) ----
 *
 * ONE declarative home per non-base construct. Before this table a single
 * construct's identity lived in up to five places (esc_modules[],
 * esc_char_value's switch, the (?X ternary chain, tests/reject/, the
 * compliance report); `\v` shipped wrong because the first two disagreed ten
 * lines apart with nothing enforcing that they agree.
 *
 * The table describes constructs OUTSIDE the base tier only. Base syntax
 * (literals, `.`, classes, quantifiers, `|`, `(...)`, `^`, `$`, and the plain
 * character escapes \n \t \r \f \a \e \xHH) stays in parse.c and never
 * consults the registry. MEASURED 2026-08-10 (R6): that makes the base tier
 * CHEAP, not lookup-free — `[abc]` costs one lookup at the class-bracket
 * doorway and three for a typical class-heavy pattern, while `(?:` costs zero
 * because parse.c answers it before the registry. SR-5 must guard the measured
 * property, not the claimed one.
 *
 * Rows are pure `static const` data. A runtime-mutable registry is rejected
 * because it would be file-scope mutable state in the compiler, which D19's
 * "usable FROM threads" property forbids. Note what actually guards that:
 * D19's COMPILER-side property is audited by hand, NOT mechanized — TS-1 scans
 * emitted output only and would not notice a mutable global added here.
 *
 * Per-compile SELECTION of flavour and feature mask is the DESIGN (D24), not
 * the present tense: pcrec_options carries no flavour or enablement field, and
 * nothing outside tests/registry/ reads the feature/flavour/engine columns. */

typedef enum {
    RK_ESC,           /* doorway 1: after '\'             — one byte decides */
    RK_GROUP,         /* doorway 2: after '(?'            — one byte decides */
    RK_VERB,          /* doorway 3: after '(*'            — a NAME decides   */
    RK_CLASSBRACKET,  /* doorway 4: after '[' in a class  — one byte decides */
    /* [M6.4.2] NOT A DOORWAY — the one kind in this enum that no lookup on
     * the parse path ever consults, and that is deliberate rather than an
     * omission.
     *
     * The possessive quantifier suffixes (`a*+` `a++` `a?+` `a{n,m}+`) are
     * QUANTIFIER SUFFIXES, not atoms: they are recognised by `p_rep` in
     * src/parse/parse.c, after `try_quant` has already accepted the
     * quantifier. This file's header records the exemption and its reason —
     * inventing a doorway for them would cost the BASE tier a registry lookup
     * on every quantifier — and that reason is preserved exactly: no doorway
     * consults this kind, `pcrec_registry_find` is never called with it, and
     * the parse path is byte-for-byte what it was.
     *
     * THE ROWS EXIST FOR THE DUMP. Without them `--list-syntax` and the
     * generated index in docs/pcre2_compliance.md would say `(?>...)` is BUILT
     * and say NOTHING AT ALL about `*+ ++ ?+ {n,m}+`, so a reader could not
     * tell "not implemented" from "not in the table" — a D26 tier-2
     * (RECOGNITION) discoverability defect. `registry.c` already carries the
     * precedent for a row that "exists so the table is complete for the dump"
     * (`(?:`, which the base grammar answers before the registry is reached).
     *
     * WHAT IT COSTS, because a fifth kind raises NO `-Wswitch` alarm — every
     * `RegKind` switch in the tree carries a `default:`, MEASURED at 28 files
     * offered / 28 clean / 0 diagnostics
     * (atomic_groups_measurements/probes/probe_rk_alarm.sh). The exposure is
     * therefore the hardcoded kind ARRAYS and the enumerations-by-CALL, which
     * no compiler and, before [M6.4.2], no check could see. All of them are
     * enumerated in atomic_groups_design.md §7.4 (eleven sites), and
     * `tests/registry/registry_check.c`'s per-kind check now reads the
     * `--list-syntax` OUTPUT — the only formulation that can see an omission
     * from one of those arrays at all, since iterating RK_COUNT over
     * registry.c would share a source with what it checks. */
    RK_QUANTSUFFIX,
    /* [DD-11.1] manager ruling, 2026-08-29: `RK_QUANTSUFFIX`'s own precedent
     * ("NOT A DOORWAY" — see its own comment above), applied a second time.
     * `^`, `$` and the plain capturing group `(...)` are base grammar with
     * NO doorway at all — parsed directly in `p_atom`/`p_group_body`,
     * unlike the literal escapes (which route through the real `\`
     * doorway even when answered before reaching the registry) — so they
     * had NO `RegRow` home to attach `RegRow.definitions` (D85) to. Named
     * `RK_BARE` rather than `RK_ANCHOR`: `(...)` is not an anchor, and the
     * kind is for "a base-grammar construct with no doorway" generally,
     * not for anchors specifically. Same discipline as `RK_QUANTSUFFIX`:
     * `pcrec_registry_find`/`arbitrate` are NEVER called with it, the rows
     * exist for the DUMP and for D85's definitions machinery, and every
     * site enumerating `RegKind`s explicitly needs a new arm — grep
     * `RK_QUANTSUFFIX` across the tree for the site list this addition
     * used to find them all (docs/design/atomic_groups_design.md §7.4 is
     * the precedent's own worked example of what "every site" means). */
    RK_BARE,
    RK_COUNT
} RegKind;

/* Which module owns the construct. A mask, not an index: `(?<` is genuinely
 * two constructs sharing one byte (lookbehind and named group). */
enum {
    FEAT_CLASSES       = 1u << 0,
    FEAT_ASSERTIONS    = 1u << 1,
    FEAT_BACKREFS      = 1u << 2,
    FEAT_UNICODE_PROPS = 1u << 3,
    FEAT_QUOTING       = 1u << 4,
    FEAT_MISC          = 1u << 5,
    FEAT_LOOKAROUND    = 1u << 6,
    FEAT_NAMED_GROUPS  = 1u << 7,
    FEAT_ATOMIC_GROUPS = 1u << 8,
    FEAT_COMMENTS      = 1u << 9,
    FEAT_CALLOUTS      = 1u << 10,
    FEAT_BRANCH_RESET  = 1u << 11,
    FEAT_CONDITIONALS  = 1u << 12,
    FEAT_RECURSION     = 1u << 13,
    FEAT_MODIFIERS     = 1u << 14,
    FEAT_VERBS         = 1u << 15,
    /* MOD-0.3a (2026-08-12): `(?[...])` split out of `classes` the day the
     * classes producers began — an enabled module must never still refuse a
     * construct while naming itself, and set-operation classes are real
     * work `classes` does not contain. The registry row's own comment had
     * reserved this call for whoever implemented the doorway. */
    FEAT_EXTENDED_CLASSES = 1u << 16,
    /* [VAR] module `vars`: `${name}` in a PATTERN, whose bytes the caller
     * supplies per call. The REPLACEMENT-side consumer is NOT this module —
     * it rides D38's already-named `subst` / `subst-extended` / `subst-pcrec`
     * (variables_common.md §7 Q6, ruled). */
    FEAT_VARS             = 1u << 17,
    /* [UCP] module `ucp` (docs/design/ucp_design.md §1.2, D130): the
     * `(*UCP)` verb, the `--ucp` axis and the `(?a…)` letters' UCP meaning.
     * Also owns `(*UTF)`/`(*UTF8)`, which restate `--encoding=utf8`. An
     * encoding may IMPLY it (`PcrecEnc.implied_features`, O-71). */
    FEAT_UCP              = 1u << 18,
    /* [INLINE-C] stage 2 module `code-c` (docs/design/inline_c/inline_c.md §2, §5):
     * embedded C in a pattern, ``(?C`c: ...`)``. Its rows
     * carry RF_INVOKER_ONLY: no `features` text grants it and `all` does not
     * contain it; only `--allow-code=c` / `pcrec_options.allow_code` does
     * (`pcrec_code_grant_resolve`, src/parse/enabled.c). One bit per
     * registered language (src/parse/codelang.def). */
    FEAT_CODE_C           = 1u << 19,
    /* [FEAT-FAMILIES] module `match-start-reset`: `\K`, split out of
     * `assertions` (Frank 2026-11-06) before the first family freeze, so no
     * frozen member's accepted language can lose `\K` to a later split.
     * Every other `assertions` construct asks a question of the position;
     * `\K` writes the reported start and is VM-only. */
    FEAT_MATCH_START_RESET = 1u << 20,
    /* [CHECKERS] U7b module `bool-ops` (docs/design/checkers/span_row.md,
     * D214): `A&B` and `A&~B` over one stretch of text. Its rows carry
     * RF_BY_NAME (only its own name enables it) and RF_OFF_PLAIN (off, `&`
     * and `~` are ordinary characters). */
    FEAT_BOOL_OPS          = 1u << 21
};

/* Flavour: which construct a byte MEANS. Exactly one today, by design — D18's
 * earn-its-axis rule applied to the front end. SR-7 adds the rest; the column
 * exists now so a second flavour REBINDS A ROW instead of adding a branch
 * inside a handler. */
enum { FLAV_PCRE2 = 1u << 0 };

/* Engine capability: which engine the construct can LOWER to. NOT a parsing
 * question — `\1` parses fine and simply cannot become a DFA. NOTHING CONSUMES
 * THIS COLUMN YET; it turns on at SR-8, when M4's VM gives the parser a second
 * engine to choose between. Until then the values are recorded DESIGN INTENT,
 * not measured behaviour, and no test may assert on them beyond well-formedness. */
enum {
    ENGM_DFA = 1u << 0,   /* the shipped DFA engines (ENG_UNANCH, ENG_ATTEMPT) */
    ENGM_VM  = 1u << 1    /* the backtracking VM (M4, not built) */
};

/* Does this attempt carry a FORWARD SCAN: is the DFA the engine, or does the
 * VM get a prefilter? The one spelling of the driver's build condition for
 * the forward machine (`Job.dfa`), so where it is true the machine is built
 * and where it is false it never will be. Meaningful once `Job.fit` is
 * written. */
static inline bool pcrec_job_has_forward_scan(const Job *j)
{
    return j->fit.chosen == ENGM_DFA || j->fit.prefilter;
}

/* [ENG-TDFA] U4d Is the artifact a SPLIT: the DFA finishes its search and the
 * VM its match-here. Both halves are read, so an artifact the DFA writes whole
 * (the settle moves one there late) is none. */
static inline bool pcrec_fit_split(const EngineFit *f)
{
    return f->chosen == ENGM_VM && f->search == ENGM_DFA;
}

/* Decides the language the VM's prefilter is built from, into `fit->pflw` and
 * `fit->prefilter_lang_why` (src/core/compile.c, beside its table). */
void pcrec_prefilter_language(Ctx *cx, EngineFit *fit);
/* Is that language the count-collapsed one, looser than the pattern's own?
 * Asked where there is a prefilter. */
bool pcrec_prefilter_collapses(const EngineFit *fit);

/* THE FINISHER'S TABLE (`finisher_rows[]`, src/opt/select_engine.c), as its
 * readers outside selection ask it. */
/* Does a row that finishes an entry write the groups by the second walk? */
bool pcrec_finisher_walks(const EngineFit *f);
/* The bit of the row that finishes the search, for `Ctx.finisher_struck`, or 0:
 * that row may not be struck, or none was written yet. */
unsigned pcrec_finisher_strike(const EngineFit *f);
/* Asks the table's `built` rows, once the attempt's machines are final, and moves
 * who finishes where one applies above the standing row. */
void pcrec_finisher_settle(Ctx *cx);

typedef enum {
    RS_BASE,      /* implemented today, by the base grammar */
    RS_MODULE,    /* known and unimplemented; `module` names what would implement
                     it. A complete, tested outcome — not a stub */
    RS_REJECTED   /* PCRE2 rejects it too, so agreement IS compliance and there
                     is no module to name (POSIX collating elements) */
} RegStatus;

/* D65 (2026-08-21, ratifying docs/design/registry_built_status_memo.md): a
 * THIRD axis, orthogonal to RegStatus (is this base grammar?) and Roadmap
 * (will a module ever implement it?) — has the OWNING module's producer
 * actually landed for THIS construct. Deliberately not a fourth RegRow
 * field: `pcrec_construct_built_status()` (src/dump/syntax_dump.c) DERIVES
 * it, per row, by driving the row's own `syntax` through a gate-forced-open
 * doorway call — the same reason ext.c's UNBUILT macro comment gives for
 * not adding "a second built column somebody would have to keep in sync
 * with the ports". PCREC_BUILT_NA is the answer for RS_BASE/RS_REJECTED
 * rows (the question does not arise); PCREC_BUILT_DEFECT is a row whose
 * own well-formed `syntax` produced neither a clean answer nor the
 * enabled-but-unbuilt refusal shape — a registry defect, never a status,
 * which tests/registry/registry_check.c asserts never happens rather than
 * silently rendering. PCREC_BUILT_NOMEM is no answer at all: the probe ran out
 * of memory, and a listing that asks is refused, never printed without it. */
typedef enum {
    PCREC_BUILT_NA = 0,
    PCREC_BUILT_YES,
    PCREC_BUILT_NO,
    PCREC_BUILT_DEFECT,
    PCREC_BUILT_NOMEM
} PcrecBuiltStatus;

/* The stable substring both ext.c's UNBUILT macro (which renders it) and
 * pcrec_construct_built_status (which recognises it) key on, so a reworded
 * refusal cannot silently stop being classified — one define, not two
 * copies of the sentence (D65's memo, "Risks and the check-design
 * question"). */
#define PCREC_UNBUILT_MARKER "is enabled but"

/* Which diagnostic the construct produces. Kept as data so SR-2's dispatch is
 * a mechanical substitution and byte-identity is provable. */
typedef enum {
    RD_NONE,          /* compiles; no diagnostic */
    RD_MODULE,        /* the doorway's template + `module` */
    RD_MODULE_OCTAL,  /* atom form only: "\N (backreference/octal) requires ..." */
    RD_FIXED          /* `msg`, verbatim */
} RegDiag;

/* K14 / D34 item 1 (design §17.2): a fact about pcrec's ROADMAP, orthogonal to
 * `status` (which is a fact about PCRE2). "requires module 'X'" renders ONLY
 * for ROADMAP_PLANNED; a ROADMAP_NEVER construct is real, refused, and names
 * NO module — these are exactly the constructs docs/pcre2_compliance.md marks
 * OUT-OF-SCOPE, and compliance_section.py asserts prose <=> column in BOTH
 * directions so the survey stays the independent home that caught K14 (the
 * one-source direction is CHECKED, not generated — R14/C2-F8).
 *
 * Zero is deliberately NOT a legal published value: it means "unset" on a
 * row registry_check requires to carry one, and "inherit the row's value" on
 * a VerbName. The legal pairings (registry_check enforces them): RS_BASE
 * rows carry ROADMAP_NONE (the question does not arise for supported
 * syntax); RS_MODULE rows carry PLANNED or NEVER; RS_REJECTED rows carry
 * NEVER (PCRE2 rejects it too, so there is nothing a module could ever
 * implement — the pairing is required, not a choice). */
typedef enum {
    ROADMAP_NONE = 0,
    ROADMAP_PLANNED,
    ROADMAP_NEVER
} Roadmap;

/* MOD-0.1 slice 2 (design §18.3 as ruled, plus SPEC-MOD0's findings A and C):
 * is the construct a legal quantifier target? Populated FROM libpcre2
 * (`a<syntax>*` per row — the sweep is /var-reproducible via
 * tests/spec_mod0/check10, whose oracle recomputes every verdict on every
 * run), never reasoned from documentation.
 *
 *   QF_YES      `a<syntax>*` compiles and the `*` quantifies the construct
 *   QF_NO       err 109 — a real construct that is not a quantifier target
 *               (-family assertions, (?C), bare option-settings... ) OR a
 *               construct PCRE2 rejects outright, whose quantified form
 *               cannot compile either
 *   QF_FORM     the row's FAMILY spans both verdicts and the row cannot say:
 *               option-run rows resolve bare-vs-`:body` in the producer, and
 *               the verb row resolves PER NAME (QV_* below) — `a(*ACCEPT)*`
 *               compiles while `a(*FAIL)*` is 109 with identical table forms
 *               (SPEC-MOD0 finding C)
 *   QF_LEXICAL  quantifying the syntax creates NO quantifier for the
 *               construct at all: `\E`/`(?#)` are transparent (the `*` binds
 *               the PRECEDING atom) and `\Q` literalises it (`a\Q*` compiles
 *               but the star is a literal — SPEC-MOD0 finding A: a bare
 *               "yes" there would be false)
 *   QF_NONE     unset; legal only on RS_BASE rows */
typedef enum {
    QF_NONE = 0,
    QF_YES,
    QF_NO,
    QF_FORM,
    QF_LEXICAL
} QuantFact;

/* The verb row's per-name resolution of QF_FORM. QV_NOT_ASKABLE: the
 * unquantified form itself does not compile (start-of-pattern-only options
 * away from position 0 have no askable cell), which is a THIRD outcome, not
 * a "no" — folding it into no would be wrong (SPEC-MOD0's sweep: 18 yes /
 * 6 no / 26 not-askable over the 50 names). */
typedef enum {
    QV_NOT_ASKABLE = 0,
    QV_YES,
    QV_NO
} QuantVerb;

enum {
    /* RF_CLASS_BASE (1u << 0) RETIRED at MOD-0.3d: "inside a class this
     * byte is BASE syntax" became the row's own BASE class port (ExtPort
     * .base + SCALAR/FN data — one home, and the value is oracle-tied by
     * check_class_ports where the flag was a bare assertion). The bit is
     * left unassigned so an old build's dump and a new one cannot alias. */

    /* A DELIMITER-PAIR construct: the selector byte opens it only when the
     * matching `<sel>]` appears later in the pattern, and the character class's
     * OWN opening bracket can serve as its `[`. Both halves are true of exactly
     * the POSIX collating rows and false of `[:...:]`, which is why one flag
     * carries them: `[.a.]` is an error at offset 0 while `[:alpha:]` is an
     * ordinary five-character class, and `[[.]` compiles because nothing closes
     * the pair. Measured against libpcre2 10.46, not inferred. If a third row
     * ever needs one half without the other, split the flag — the two
     * behaviours coincide here, they are not the same statement. */
    RF_CLASS_DELIM = 1u << 1,

    /* The text between the delimiters is a NAME from a known set, and a name
     * outside it is NOT this construct — PCRE2 says "unknown POSIX class name"
     * rather than routing it anywhere. Exactly one row carries this today
     * (`[[:alpha:]]`), and it is the class-bracket doorway's half of the same
     * over-promise Q1 removed at `(*`: without it pcrec answered "requires
     * module 'classes'" for all 12531 candidate names where libpcre2 has 14,
     * so its answer did not depend on the name at all (R8/C4-7). */
    RF_CLASS_NAMED = 1u << 2,

    /* PCRE2 forbids this construct INSIDE a character class, permanently — no
     * option, no version, no future in which `[\A]` means anything (error 107,
     * or 71 for `\N`). So the in-class doorway must NOT name a module for it:
     * module `assertions` will implement `\A`, and will never implement
     * `\A`-in-a-class, because that is not a construct. Same defect as
     * `(*NOTAVERB)` and `[[:foo:]]`, at the third doorway (R9/SPEC-classes-F1).
     *
     * Distinct from a BASE class port, which says the byte is BASE syntax in a class
     * and the doorway is never entered (`[\b]` is backspace). This says the
     * doorway IS entered and the answer is a refusal that promises nothing. */
    RF_CLASS_INVALID = 1u << 3,

    /* RF_OPTION_RUN (1u << 4) RETIRED at MOD-0.5b: it told ext.c "validate the
     * whole run before trusting this row" for the twelve GROUP_OPT rows. Since
     * MOD-0.2's recogniser+rank arbitration already asks each row a row-local
     * question and falls through to the kind's catch-all when a row declines,
     * the same fact now lives in the row's own `recognise` field —
     * pcrec_registry_option_run_recognise (src/parse/mod_modifiers.c), whose
     * own comment records why it is a MARKER rather than the check itself,
     * and see ext.c for where the real check moved (not far: the same call,
     * gated on identity instead of a bit). The bit is left unassigned so an
     * old build's dump and a new one cannot alias — the RF_CLASS_BASE
     * precedent above. */

    /* The LEXICAL row kind (MOD-0.1 slice 4, design §13.3): the construct is
     * a TOKENIZER MODE, not an atom — `\Q...\E` turns raw bytes into literal
     * character tokens, `\E` alone is the measured no-op, `(?#...)` is a
     * lexer discard. When built, it is built in the lexer; a LEXICAL row
     * has NO class port and NO AST port ever — not "not yet", by design,
     * since the mode transition IS the producer — and it gates like any
     * producer: disabled -> terminal at the token with the row's existing
     * vocabulary.
     *
     * [M4-QUOTING] TWO OF THE THREE ROWS ARE BUILT NOW, and this paragraph's
     * old claim ("this flag changes no behaviour today") is true only of
     * the third. `\Q`/`\E` (module `quoting`) are built in exactly the shape
     * this paragraph describes: `esc_atom`'s own quote-mode dispatch and the
     * `xskip`/`cls_skip`/`cat_ends` boundary-transparency extensions
     * (src/parse/parse.c), gated on `pcrec_feature_enabled(FEAT_QUOTING)`
     * with the module disabled reproducing the pre-landing refusal
     * byte-for-byte. `(?#...)` (module `comments`) remains exactly as
     * described — refusing with its exact string, RF_LEXICAL changing no
     * behaviour for that one row until it lands the same way.
     *
     * MEMBERSHIP IS MEASURED, not asserted: §13.3(d)'s criterion is the same
     * fact the `quant` column carries as QF_LEXICAL, so registry_check
     * requires RF_LEXICAL <=> QF_LEXICAL in both directions and a fourth
     * lexical construct is FOUND (by check10's sweep) rather than assumed
     * away. NOT base grammar: base is never refused and never toggleable;
     * these rows are both (`--without=quoting` must refuse `\Q`). */
    RF_LEXICAL = 1u << 5,

    /* [M6.6.2 wave F / D71 item 3] AN INDEX ROW: it describes a SPELLING for
     * the index layer and is NEVER elected by `pcrec_registry_arbitrate`. The
     * one place that skips it is the arbitration loop itself (registry.c), so
     * a row carrying this bit cannot reach any doorway's dispatch by any path.
     *
     * WHY THE BIT EXISTS AT ALL, because "just do not add such a row" was the
     * alternative and D71 item 3 is the ruling that rejected it: the dispatch
     * and the index answer DIFFERENT QUESTIONS ("which row fires" vs "what
     * does PCRE2's surface look like") and were conflated by row=construct.
     * The twelve `(*` alpha lookaround spellings are the first population
     * where the two genuinely part: they are real, distinct PCRE2 spellings a
     * user writes and the compliance index owes a line for, and NONE of them
     * is selected by a byte — the `(*` doorway dispatches on a NAME through
     * mod_verbs.c's VerbName tables (D25/Q1), so an alpha row has no
     * byte-keyed dispatch identity to keep. R6 stands for every other row.
     *
     * `tail` ON SUCH A ROW IS ITS NAME, and that is the literal reading of
     * the field's own contract ("the bytes that must FOLLOW `sel` for this
     * row to apply") at a doorway whose selector is REG_SEL_ANY: after `(*`,
     * the bytes that must follow for `(*pla:a)`'s row to apply really are
     * `pla`. It is how mod_verbs.c's `pcrec_registry_verb_name_row` finds the
     * row for a scanned name, and it is NOT read by the lookup path (the
     * default recogniser never runs for a row arbitration skips).
     *
     * registry_check asserts BOTH halves: every RF_INDEX row has a `tail` and
     * a `family`, and no (kind, sel, text) arbitration anywhere returns one. */
    RF_INDEX = 1u << 6,

    /* [COMPOUND] THE ATTEMPT-SCOPE COLUMN (docs/design/compound.md §B.8;
     * compound_callout_alignment.md §10.5): the construct OBSERVES OR CHANGES
     * THE ATTEMPT SEQUENCE, so a compound, whose controller runs the
     * pattern's attempts as separate calls, must decline it
     * (`pcrec_ast_crosses_attempts`, admission A3). TWO GROUPS state it and
     * stay distinguishable, so a ruling on one relabels it without renaming
     * the column: the CALLOUT rows (`GROUP_XA_CALLOUT`, registry.c), declined
     * for now under D163 add. 6 Q2's purity contract, and the attempt-
     * crossing backtracking VERBS, (*COMMIT) (*SKIP) (*PRUNE) (*THEN), which
     * are ROADMAP_NEVER and refused at parse, so no node carries them yet; a
     * verb producer stamps its node with a row of its own group stating this
     * column per name. A new row states it here. */
    RF_CROSSES_ATTEMPTS = 1u << 7,

    /* [INLINE-C] stage 2 THE GRANT COLUMN (docs/design/inline_c/inline_c.md §5.1):
     * the row's module is INVOKER-ONLY. A row without the flag is `any`: a
     * `features` text anywhere (a block, a config, a `pcrec` line,
     * `--features`, `pcrec_options.features`) and the named sets may enable
     * it. With the flag, the module is outside `all` and every named set,
     * its name is REFUSED in every `features` text, and only the invoker's
     * own grant enables it (`--allow-code`, `pcrec_options.allow_code`),
     * through a separate mask the feature resolver cannot set
     * (src/parse/enabled.c). Every row of one module carries the same value
     * (registry_check asserts it). The `code-<lang>` rows carry it. */
    RF_INVOKER_ONLY = 1u << 8,

    /* [CHECKERS] U7b BY NAME ONLY (span_row.md, "How it is enabled"): the
     * row's module is outside `all` and every named set, and any `features`
     * text may still enable it by its own name (`all,bool-ops`). The one
     * difference from RF_INVOKER_ONLY, whose name a features text refuses;
     * both are read by the one mask that `all` and the named sets subtract
     * (`outside_sets_mask`, src/parse/enabled.c). A MODULE fact: every row of
     * one module carries the same value (registry_check asserts it). */
    RF_BY_NAME = 1u << 9,

    /* [CHECKERS] U7b OFF MEANS PLAIN: with the row's module off, `syntax` is
     * ordinary text (each character matches itself) and is not refused. Every
     * other RS_MODULE row refuses by name when its module is off. Such a row
     * has no refusal to word: its `diag` is RD_NONE and its `expect` cell is
     * empty. */
    RF_OFF_PLAIN = 1u << 10
};

#define REG_SEL_ANY (-1)      /* catch-all row; last row for its kind */

/* src/parse/ext.c — the four doorways out of the base grammar (SR-2). Each is
 * called only after parse.c's own switch has declined, so a base-tier pattern
 * reaches none of them.
 *
 * THE CLAIM IS RETURNED, NOT RAISED (MOD-0.1, D33 §5 — the load-bearing
 * change). A doorway's terminal answer used to be a `pcrec_ctx_fail`, which longjmps
 * past the caller; the three `noreturn` attributes that stood here were
 * today's truth and the design's obstacle, because a caller that never sees
 * the claim can never override it — the endpoint rule (D33 §6, K12) needs to
 * see "something claimed" BEFORE the construct's own diagnostic fires. So a
 * doorway now RETURNS an ExtResult and the caller passes it to
 * pcrec_ext_finish, the ONE epilogue that renders a refusal (one epilogue, so
 * D33 §8's "two missing doorway epilogues" cannot be missing). This also
 * retires K11's undefined behaviour: both escape call sites invoked a
 * value-flow through `noreturn` declarations, and a returning doorway
 * corrupted or crashed depending on register allocation; under the value
 * contract the flow is defined C at every site.
 *
 * THE PRODUCING VALUES EXIST SINCE MOD-0.3b AND NOTHING CONSTRUCTS THEM
 * YET: slice 1 lands the vocabulary and the port DATA unwired, so
 * EXT_SCALAR / EXT_MEMBERS / EXT_NODE are unreachable until the classes
 * producers wire in (slices 2-3), and pcrec_ext_finish's wall reports any
 * premature arrival as an internal error. D33 §9.3's obligation — every
 * EXT_* outcome carries a probe that is false the day before — is
 * discharged AT WIRING by the tests/classes/ corpus pins, written first and
 * watched failing (the FIX-3 pattern); until then the exercisable subset is
 * still refusals only, which byte-identity asserts. The call sites in
 * parse.c end in a loud internal-error wall after the epilogue, so a
 * producing port must extend the handling VISIBLY there rather than being
 * silently discarded (the PARSE-1 fallthrough defect, made structurally
 * impossible).
 *
 * "Returns normally" carries NO meaning on its own — the meaning is in the
 * VALUE, which is what keeps the two doorway contracts distinct (the concern
 * parse.c's PARSE-1 note records): the class-bracket doorway declines with
 * EXT_NOT_MINE and the cursor unchanged; the `(?` doorway can never decline
 * (its catch-all is REJECTED), so EXT_NOT_MINE from it is a registry defect
 * the wall reports. */
typedef enum {
    EXT_NOT_MINE = 0,   /* no construct here; cursor unchanged; caller
                           carries on. Only the class-bracket doorway can
                           produce it today. */
    EXT_REFUSAL,        /* a claim that terminates the compile: `msg`/`at`
                           carry the diagnostic, formatted AT CLAIM TIME so it
                           outlives the handler (D33 §5's representability
                           requirement), fired by pcrec_ext_finish. */
    /* The PRODUCING claims (D33 §5's full vocabulary, landed MOD-0.3b,
     * unconstructable until the classes producers wire in): */
    EXT_SCALAR,         /* one code point in `scalar` — the ONLY shape legal
                           as a range endpoint (D33 §6). `\b` in a class. */
    EXT_MEMBERS,        /* a byte-set the caller ORs into the class under
                           construction: `node` is an A_CLASS whose cls[]
                           holds the members. `[\d]`, `[[:alpha:]]`. */
    EXT_NODE            /* a finished subtree the caller splices in at atom
                           position: `\d` outside a class. */
} ExtWhat;

/* THE ASK CONTRACT (MOD-0.1, design §15/§18.2 as Frank ruled it): a doorway
 * is asked at one of three `want` levels, and there is NO `may` capability
 * axis — the fifth-session ruling collapsed it, with the revisit trigger
 * recorded: a terminal answer REQUIRED to depend on a full sub-parse while
 * its module is disabled reintroduces the axis.
 *
 *     WANT_CLAIM     is this yours, and what shape (consumer: arbitration)
 *     WANT_VERDICT   the right terminal answer, whatever it costs
 *     WANT_RESULT    the produced set/node
 *
 * THE CURSOR RULE, the load-bearing line: cx->pos moves ONLY under
 * WANT_RESULT. Below RESULT a doorway may inspect the pattern without limit
 * — the verb-name scan, the option run and the delimiter-pair scan are all
 * bounded row-local reads VERDICT is entitled to — but must leave cx->pos
 * byte-identical, and VERDICT never recurses into the pattern grammar.
 * tests/spec_mod0's check06 measures this over every registry row through
 * the CLI probe channel (`--probe-ask`), which reports the real cursor
 * before and after a single doorway call.
 *
 * THE GATE (§5.4/§15) demotes `want` by exactly one step — RESULT ->
 * VERDICT — for a row whose module is not enabled, and FLOORS at VERDICT: a
 * disabled module still owes its diagnostic, so nothing ever demotes to
 * CLAIM (silence where a message is owed). The enabled set is EMPTY today,
 * so every ask from parse.c (always WANT_RESULT — the real parse wants the
 * construct) is answered at VERDICT, which is why ExtResult's vocabulary is
 * all refusals. ext.c's demotion is unconditional for exactly that reason;
 * the enabled-set slice replaces it with the membership test (check07's
 * subject), and `pcrec_ext_class_pair_opens` below is the one ask that
 * bypasses `want` — it IS the CLAIM-shaped question as a predicate. */
typedef enum { WANT_CLAIM = 0, WANT_VERDICT, WANT_RESULT } ExtWant;

typedef struct RegRow RegRow;

typedef struct {
    ExtWhat what;
    size_t  at;         /* EXT_REFUSAL: offset the diagnostic points at */
    /* EXT_REFUSAL: the exact text — a string constant, or formatted into the
     * compile's arena by `pcrec_ext_msgf`; never NULL on a refusal, and read
     * on no other outcome. A POINTER and not the `char msg[256]` it was,
     * because ExtResults sit in every frame of the parser's group recursion:
     * the inline array made a lookaround nest cost 2,480 bytes per level, the
     * pointer 736 ([DD-10] lane dd10b; limits.md §3.10). The 256-byte cut
     * the array implied is kept by `pcrec_ext_msgf`, so a deferred format
     * still truncates exactly as pcrec_ctx_fail does. */
    const char *msg;

    /* §16.3(e)'s verdict-shape payload, exercisable subset (the K12 endpoint
     * slice). TRUE only on a refusal for a construct pcrec can CERTIFY is
     * SET-shaped and PCRE2-accepted for EVERY form that reaches the row: the
     * ten char-type escapes (the construct IS its selector byte — syntax
     * "\X"; the measured class_expect covers all forms) and the bracket
     * doorway's KNOWN POSIX names (the 14-name table validated the body).
     * The range logic overrides such a refusal with PCRE2's verdict —
     * "invalid range in character class", err-150's analogue — at an
     * endpoint (§16's step 4). Body-dependent rows (\p, \N{U+}, ...) are
     * NEVER marked: pcrec cannot certify 150 for an arbitrary body
     * ([0-\p{Foo}] is PCRE2 147, not 150), so their module promise stands —
     * the deliberate boundary pinned in tests/reject/ and recorded in the
     * 2026-08-11 journal entry. */
    bool    ep_set_certain;
    /* class-bracket claims only: offset just past the construct's closing
     * "X]" — where a low endpoint's range dash would sit. */
    size_t  end;
    /* The level the ask was actually ANSWERED at, after the gate — the §5.4
     * demotion made observable (the probe channel prints it; nothing on the
     * compile path reads it, which byte-identity asserts). WANT_RESULT here
     * means THE GATE WAS OPEN — the row's module is in the enabled set
     * (slice 9); on a refusal it distinguishes "gate open, port missing"
     * (D33's NULL-port refusal) from "gate closed" (verdict-level demotion).
     * With the default empty enabled set it is never `result`, which cli
     * case10 pins. A decline is a claim-level answer (zero-init). */
    ExtWant answered_at;

    /* Production payloads (MOD-0.3b; read only for the matching `what`,
     * zero/NULL otherwise — designated initializers leave them so): */
    int     scalar;     /* EXT_SCALAR: the code point */
    Ast    *node;       /* EXT_MEMBERS: A_CLASS whose cls[] the caller ORs in;
                           EXT_NODE: the subtree the caller splices */

    /* THE ELECTED ROW (MOD-0.7 slice 2) — which row the doorway DISPATCHED
     * on. Nothing on the compile path reads it; `--explain` does, and cli
     * case11 asserts it per row.
     *
     * THE CONTRACT IS A BICONDITIONAL: **NULL if and only if the doorway
     * answered WITHOUT a row.** R20/MOD07-4 found the reverse direction false
     * in two of the three cases this comment already named, because both
     * failing paths STAMP AT LOOKUP and then answer somewhere the lookup's
     * result plays no part:
     *
     *   unknown escape              the lookup found nothing. NULL, always.
     *   class-bracket, no row       the lookup found nothing. NULL, always.
     *   class-bracket, pair never   a row WAS found and the delimiter scan
     *     closes                    then rejected it. Cleared at the DECLINE.
     *   `(?` at end of pattern      c2 == -1 aliases REG_SEL_ANY, so the
     *                               catch-all is found by an accident of the
     *                               sentinel and the branch walks past it.
     *                               Cleared in that branch.
     *
     * A path that answers without consulting the row must clear the stamp
     * where it answers, not rely on the lookup having failed. The two that
     * did not made `--explain` assert elections that never happened.
     *
     * IT IS NOT "THE ROW THAT WROTE THE MESSAGE", and the distinction is
     * measured rather than pedantic: for `(?iZ)` the elected row is the `i`
     * GROUP_OPT row while the text is the catch-all row's, because the
     * option-run grammar rejected the run (ext.c's option-run branch). Both
     * facts are true and `--explain` prints them as two fields.
     *
     * WHY IT EXISTS AT ALL, with the number: 13 registry rows share their
     * rendered atom diagnostic with a sibling in the same bucket (10 of the
     * `(?-N)` family, 3 of the `(?<` lookarounds), so a check comparing TEXT
     * — which is what registry_check's check_table_to_parser does — cannot
     * tell which of them answered. Identity can. See docs/design/design_notes_mod07.md
     * §5.3.
     *
     * STAMPED IN EXACTLY ONE PLACE PER DOORWAY: each public `pcrec_ext_*`
     * is a thin wrapper that calls the answering body with an out-parameter
     * and writes this field on the single return. A return added inside a
     * doorway later cannot forget it. */
    const RegRow *row;
} ExtResult;

/* A row's PRODUCING PORTS (design Part II §4/§14; D33 §5). One per position
 * — `aport` answers atom position, `cport` answers class position — because
 * the two positions of one construct genuinely differ in PCRE2 (\12 at 12
 * groups: backref at atom, octal in class — §14.1's measured table). The
 * KIND is the single home of "can this row produce here":
 *
 *   PORT_NONE    atom: the row refuses with its own diagnostic, exactly as
 *                every row does today.
 *                class: PERMANENTLY INVALID at class position — NULL's one
 *                meaning (§14.3, R14-verified mode-invariant). When the
 *                RF_CLASS_* flags retire (slice 3) this replaces them.
 *   PORT_SCALAR  one code point, as DATA: `\b` -> 0x08 (base scalar), and
 *                the literal fallbacks `\g \k \8 \9` -> their own letters
 *                (§14.3 — the K13 semantics, produced instead of asserted).
 *   PORT_SET     a 256-bit membership bitmap, as DATA (32 bytes): the ten
 *                char-type escapes and the POSIX names. Bitmaps are
 *                GENERATED from libpcre2 censuses, never hand-typed, and
 *                PC-4 re-measures them against the live oracle (the PC-3
 *                pattern; a libpcre2 version bump is a re-measurement
 *                event, D26 addendum).
 *   PORT_FN      a bounded row-local scan for shapes data cannot carry (the
 *                octal re-read `[\12]`, the POSIX name lookup): §18.2's
 *                VERDICT legality — may read its own body, never recurses
 *                into the pattern grammar. Signature is provisional until
 *                its first caller wires in (slice 2/3); the FIELD exists now
 *                so every macro initialises the whole port once.
 *
 * Ports are DATA about production; they carry no diagnostic and no module
 * fact (those stay on the row — R11/M5's rule that a handler must not be a
 * second home for tier-2 facts). */
typedef enum { PORT_NONE = 0, PORT_SCALAR, PORT_SET, PORT_FN } PortKind;

/* (`typedef struct RegRow RegRow;` moved ABOVE ExtResult at MOD-0.7 slice 2 —
 * ExtResult.row needs the name, and ExtResult is defined first.) */
typedef ExtResult (*ExtPortFn)(Ctx *cx, const RegRow *rw, ExtWant want,
                               size_t at, size_t from);

typedef struct {
    PortKind             kind;
    /* MOD-0.3d: TRUE for a port whose semantics are PCRE2 BASE FACTS the
     * gate must never touch — `\b`-in-class is backspace and `[\12]` is
     * octal WHATEVER is enabled (§14.3: "\b's class port is base (never
     * gated) and its AST port is 'assertions'" — the per-port feature
     * split that makes the C5 miscompile unrepresentable). A module's own
     * producing ports carry false and answer only through an open gate. */
    bool                 base;
    int                  scalar;  /* PORT_SCALAR: the code point.
                                     PORT_SET: the NEGATE flag — nonzero
                                     means the produced set is the exact
                                     256-bit complement of `set` (\D \S \W
                                     \H \V, and \N's not-newline). Only
                                     POSITIVE tables are stored; the
                                     complement law is asserted by the
                                     emitting probe for every pair. */
    const unsigned char *set;     /* PORT_SET: 32 bytes, bit b of set[b>>3] */
    ExtPortFn            fn;      /* PORT_FN */
} ExtPort;

#define NO_PORT { PORT_NONE, false, 0, NULL, NULL }

/* module `classes` (MOD-0.3c) — src/parse/mod_classes.c. The tables are
 * GENERATED from libpcre2 censuses by tests/probes/probe_cls_bits.c
 * (--emit writes src/parse/cls_bits.inc; the provenance header names the
 * version); PC-4 re-measures produced sets against the live oracle. */
extern const unsigned char pcrec_cls_digit_esc[32], pcrec_cls_space_esc[32],
    pcrec_cls_word_esc[32], pcrec_cls_hspace[32], pcrec_cls_vspace[32],
    pcrec_cls_newline[32],
    pcrec_cls_px_alnum[32], pcrec_cls_px_alpha[32], pcrec_cls_px_ascii[32],
    pcrec_cls_px_blank[32], pcrec_cls_px_cntrl[32], pcrec_cls_px_digit[32],
    pcrec_cls_px_graph[32], pcrec_cls_px_lower[32], pcrec_cls_px_print[32],
    pcrec_cls_px_punct[32], pcrec_cls_px_space[32], pcrec_cls_px_upper[32],
    pcrec_cls_px_word[32],  pcrec_cls_px_xdigit[32];
/* The context ATOM byte class `c` carries: a table read of `Dfa.catom[]`.
 * Declared here rather than in src/ir/dfa.c because BOTH emitters ask it —
 * the accept table, the seed table and ENG_ATTEMPT's per-state arms all have
 * to agree with the subset construction about which view a class selects.
 *
 * Exact rather than a sample because `eqclasses` refined the partition by
 * every set on the machine's context list, so every byte of a class has the
 * same membership vector ([UCP] U2, ucp_design.md §2.4 — this replaced the
 * fixed word/newline/non-start if-chain). */
static inline int upc_of_class(const Dfa *d, int c)
{
    return d->catom[c];
}

/* The GENERATED name->bits map for the POSIX named classes: emitted by
 * probe_cls_bits.c --emit as part of cls_bits.inc, so the PAIRING of a
 * name to its table is the same artifact as the measurement that produced
 * the table — never a hand-written line (R16's lower/upper swap lived in
 * exactly such a line; this deletes the species). posix_names[] in
 * registry.c stays the separate home of EXISTENCE and ATTRIBUTION (does
 * PCRE2 have the name; whose module is it), which PC-3 measures — two
 * different questions, two homes, one check tying their name sets. */
typedef struct {
    const char          *name;
    const unsigned char *bits;
} PcrecClsNamed;
extern const PcrecClsNamed pcrec_cls_posix_map[];
extern const size_t        pcrec_cls_posix_map_n;

/* The POSIX named-class producer (the `:` row's PORT_FN). */
ExtResult pcrec_clsport_posix(Ctx *cx, const RegRow *rw, ExtWant want,
                              size_t at, size_t from);
/* module `assertions` ([M6.2] wave A) — src/parse/mod_assertions.c. ONE atom
 * port for `\A`/`\Z`/`\z`, dispatching on the elected row's own `sel`.
 * `\b` `\B` `\G` `\K` and `(?m)` are recognised by the same module and have
 * NO producer yet: with the module enabled they refuse by their own name
 * through ext.c's UNBUILT epilogue, never as "requires module 'assertions'"
 * (which would be a lie once it is enabled) and never as unknown. */
ExtResult pcrec_asrtport_atom(Ctx *cx, const RegRow *rw, ExtWant want,
                              size_t at, size_t from);
/* The octal class producer (MOD-0.3d) — the `\0`..`\7` rows' BASE PORT_FN,
 * in parse.c: base grammar's own rule migrated to the seam (FIX-3's measured
 * semantics — selector digit + up to two more octal digits, <= \377, PCRE2
 * err 151 above with the ran-out offset). */
ExtResult pcrec_clsport_octal(Ctx *cx, const RegRow *rw, ExtWant want,
                              size_t at, size_t from);
/* src/parse/parse.c — build an A_CLASS from a 32-byte membership bitmap,
 * applying the caseless fold BEFORE the optional negation (the OS-1/D23
 * order rule: both orders produce case-closed sets and only behaviour can
 * tell them apart — see cls_casefold's comment). The ONE constructor every
 * set-producing port uses, so the fold rule cannot be forgotten per site. */
Ast *pcrec_ast_node(Ctx *cx, AKind k);   /* bare-kind ctor for module TUs */
/* src/parse/parse.c — a left-nested `kind` spine (`A_CAT` or `A_ALT`) as an
 * array, and back: the one flattener and builder for the shape
 * `PCREC_SPINE_EACH` walks (review r5 altcode SLOT-2). `pcrec_spine_flatten`
 * stores the elements left to right in pattern text and returns their count
 * (a root of another kind is one element). `pcrec_spine_build` rebuilds the
 * spine parse.c itself builds, so nothing downstream can tell a rebuilt spine
 * from a parsed one; `n == 0` is `A_EMPTY` for `A_CAT` and a caller error for
 * `A_ALT`. */
int  pcrec_spine_flatten(Ctx *cx, const Ast *root, AKind kind, Ast ***out);
Ast *pcrec_spine_build(Ctx *cx, AKind kind, Ast *const *arr, int n);
/* [UCP] U2 a context-assertion node (A_CTX) over a published set. */
Ast *pcrec_ast_ctx(Ctx *cx, const PcrecCpRange *iv, int n, uint16_t fn);
/* [DD-11.5] P2e a subject PIN (`^`/`\A`: CTXFN_SUBJECT_START, `\z`:
 * CTXFN_SUBJECT_END) as the context node: no set, spelled as an anchor. */
Ast *pcrec_ast_pin(Ctx *cx, uint16_t fn);

/* [CHECKERS] THE ONE LOWERING TABLE of a lookaround (src/parse/ctxnode.c;
 * docs/design/checkers/checkers.md §2.1, widened from [UCP] U2's T3): ordered
 * first-match rows, walked by `PCREC_FIRST_ROW`; each row is DATA (name, deny
 * flag, one-line predicate, its test) plus its ACTION record (what it builds)
 * and its per-host columns, read off a built node through
 * `pcrec_look_row_of`, never by position. Rows `ctx-node` and `lookaround`;
 * `product` (U2) and `end-mark` (U4) join with the units that admit them,
 * with their host and reach values. */
typedef enum {
    LOOK_BUILD_CTX,     /* replaces the lookaround with an A_CTX */
    LOOK_BUILD_LOOK     /* builds the A_LOOK, stamped and carrying its row */
} PcrecLookAct;
/* What runs the node on the DFA. The erase a build records is DERIVED from
 * this column (`pcrec_look_erased`), never declared. */
typedef enum {
    LOOK_DFA_CTX,       /* the A_CTX the row builds */
    LOOK_DFA_NONE,      /* excluded: the DFA erases it */
    /* [CHECKERS] U2b CHECKER COMPONENTS (checkers.md §3): under a
     * PRODUCT record the node lowers to an `N_CHK` over the build's checker
     * list, under ERASE to an epsilon. No row of `pcrec_look_rows[]` names
     * it yet (the `product` row is U2c's), so only a caller that points a
     * node at its own row reaches it (tests/core/product_check.c). */
    LOOK_DFA_CHECKER
} PcrecLookDfaHost;
/* [CHECKERS] U2e the `product` row's admission (checkers.md §6.1), the ONE
 * home of "this body can be a checker" (ADMISSION-COPY): a capture-free,
 * assertion-free, cut-free, reference-free body whose every repeat is
 * bounded. The checker build ASSERTS the recorded row and keeps only a
 * structural invariant over the NFA kinds. */
bool pcrec_look_product_body_ok(const Ast *body);
/* What runs the node on the VM. */
typedef enum {
    LOOK_VM_CTX,        /* the A_CTX the row builds */
    LOOK_VM_INLINE      /* `vm_look`/`vm_look_behind`, today's inline code */
} PcrecLookVmHost;
/* The CHARACTERS reach before the position (PCRE2's `max_lookbehind`, the
 * value `pcrec_lb_raise` takes), as a function of the node. [CHECKERS]
 * U2e-2 R4: the "two BYTES columns" this comment once reserved are RETIRED
 * (checkers.md (b), r167 D5): the byte reach depends on the encoding's
 * lowering of the body, so it is measured on the BUILT checker
 * (`PcrecChkMachine.reach`) and folded per side by `pcrec_nfa_side_reach`;
 * this column stays the character reach, known at the port. */
typedef enum {
    LOOK_REACH_ONE,     /* one character (a lookbehind) */
    LOOK_REACH_WIDTHS   /* the widest branch of the width table, 0 pending */
} PcrecLookReach;
/* What a row's test fills when it admits: the context node's set. */
typedef struct {
    PcrecCpSet set;
} PcrecLookEvidence;
/* The lookaround the port parsed, handed to the row action: the body, the
 * three flags, the offset and dispatching registry row (the stamp's NAME and
 * OFFSET carrier, K110), and `nbranch`. There is no width-table input: every
 * lookbehind is PENDING at lowering and the judging walk settles the table,
 * so the A_LOOK action writes `widths = NULL`. */
typedef struct {
    Ast             *body;
    bool             behind, neg, atomic;
    size_t           at;
    const RegRow    *rw;
    int              nbranch;
} PcrecLookIn;
typedef struct PcrecLookRow {
    const char       *name;
    uint64_t          deny;
    const char       *applies_desc;
    bool            (*applies)(Ctx *cx, const Ast *body, PcrecLookEvidence *ev);
    PcrecLookAct      act;
    PcrecLookDfaHost  dfa_host;
    PcrecLookVmHost   vm_host;
    unsigned          mask;    /* ENGM_* the node admits (the engine verdict's `look-row`) */
    PcrecLookReach    reach;
    /* [CHECKERS] U3 step 2 (r193 F1): a flag KEY under which the row is
     * TRANSPARENT exactly as under `deny`: a caller's force of a route the
     * row's DFA host contradicts (`PCREC_FORCE_PREFILTER` on the `product`
     * row: a forced VM hybrid keeps the lookaround on the VM). 0: none. */
    uint64_t          yields_to;
    /* [FLAG-DEMOTE] an internal key that denies the row (NULL: none); a
     * row is denied by `deny` or by this. Last, so positional rows keep
     * their cells. */
    PcrecXKey         xdeny;
} PcrecLookRow;
extern const PcrecLookRow pcrec_look_rows[];
extern const int pcrec_look_nrows;
/* The node the first admitting, undenied row builds for the lookaround `in`
 * (an A_CTX, or the A_LOOK carrying its row). */
Ast *pcrec_look_lower(Ctx *cx, const PcrecLookIn *in);
/* The lowering row an A_LOOK records, the ONE read of its `row` field; a loud
 * internal error on a node with none (a skipped writer) or on a non-A_LOOK. */
const PcrecLookRow *pcrec_look_row_of(Ctx *cx, const Ast *a);
/* True when `a` is a lookaround whose recorded lowering row hosts the DFA as
 * a checker product (`LOOK_DFA_CHECKER`): the ONE per-node product test
 * (r168b F6), read by engine selection's rows and the checker build. */
bool pcrec_look_is_product(Ctx *cx, const Ast *a);
/* [CHECKERS] U3 step 1 PRODUCT-NODE-RECORD: the attempt's earliest product
 * node (the product-bearing bit) and earliest product lookbehind, NULL =
 * none; the record `look_build_look` writes (`Ctx.product`). */
static inline const Ast *pcrec_look_product_first(const Ctx *cx) { return cx->product.first; }
static inline const Ast *pcrec_look_product_first_lb(const Ctx *cx) { return cx->product.first_lb; }
/* [CHECKERS] U3 step 3 THE PRODUCT-BEARING BIT (checkers.md U3, the size
 * policy's one meaning): the attempt bears a BUDGETED lookaround product, one
 * with an older artifact to fall back to: a lookaround the DFA hosts is
 * recorded AND the attempt's latched engine choice is the DFA. Sites A, B and
 * C and `decline-product` read it. A program with an `&` has no artifact to
 * fall back to, so none answers yes here, whatever lookarounds stand beside
 * the `&` (span_row.md "Size and limits"). */
static inline bool pcrec_look_product_bearing(const Ctx *cx)
{
    return cx->product.first && cx->product.dfa && !cx->span;
}
/* [CHECKERS] U7a DOES THE ATTEMPT BEAR ANY CHECKER, the wider question: a
 * lookaround product or an `&` (`Ctx.span`), whether or not a budget applies.
 * The driver holds it to the finished NFA's own checker list (compile.c): a
 * checker the attempt's records do not know was budgeted and explained as if
 * the pattern had none. */
static inline bool pcrec_checker_bearing(const Ctx *cx)
{
    return cx->product.dfa && (cx->product.first || cx->span);
}
/* The CHARACTERS reach of an A_LOOK, read through its row's column. */
int pcrec_look_reach_chars(Ctx *cx, const Ast *look);
/* [M6.4.2 / SR-8, D67] THE STAMP, and the ONE call that applies it.
 *
 * A module's producer calls this on every node it creates, with the row it was
 * dispatched on and the pattern offset it blames. Two things happen in one
 * statement, which is why it is a function and not an assignment: `Ast.reg` is
 * set (so `pcrec_ast_engines` can consult the row's `engines` mask, and so
 * `select_engine.c` can name the construct), and — for a row that EXCLUDES the
 * DFA — `Ast.reg_at` records the offset ON THE NODE ([K110]). Doing both here
 * is what stops the offset and the row from being recorded at different
 * moments and drifting, and a node that survives a rewrite keeps its offset.
 *
 * A PRODUCER THAT FORGETS TO CALL IT yields nodes claiming BOTH engines, which
 * is the UNSOUND direction on purpose (D67 contract note 2) -- EXCEPT for an
 * A_LOOK, whose unstamped node is a loud internal error at the engine verdict
 * (plant S3719). What catches the rest
 * is `tests/registry/registry_check.c`'s generic tripwire — every VM_ONLY row
 * with a producer must refuse `--engine=dfa` BY NAME — not a lucky default. */
void pcrec_ast_stamp(Ast *a, const RegRow *rw, size_t at);
/* [M6.2 wave D] The BARE ANCHOR rule, one home, four readers (parse.c's
 * quantifier rejection and group wrap, mod_modifiers.c's `(?i:...)` port,
 * mod_named_groups.c's declaring port). See src/parse/parse.c for the
 * measured rule and for the drift that made it one function. */
bool pcrec_is_bare_anchor(const Ast *a);
Ast *pcrec_wrap_bare_anchor(Ctx *cx, Ast *body);
Ast *pcrec_ast_class_from_bits(Ctx *cx, const unsigned char bits[32],
                               bool negate);
/* [M5.0 stage 3] The same constructor for a set that arrives as SORTED
 * intervals rather than as 32 bytes — module `unicode-props`' generated
 * property tables. It INTERSECTS the set with the encoding's universe (a set
 * operation, not the refusal `\x{...}` gives for naming an absent code point)
 * and applies NO case fold: a caseless property escape is a SPAN SUBSTITUTION
 * the caller has already made, not an ASCII widening. parse.c's comment at
 * the definition carries both measurements. */
Ast *pcrec_ast_class_from_iv(Ctx *cx, const PcrecCpRange *iv, int n,
                             bool negate);
/* [M6.5.2] One byte as an atom, with the caseless fold applied — the same
 * one-constructor rule as the line above, for module TUs that produce a
 * CHARACTER rather than a set (module `backrefs`' octal readings). */
Ast *pcrec_ast_char(Ctx *cx, unsigned c);

/* [M6.5.2] THE ASCII CASE-FOLD PARTITION AS ONE OBJECT — src/core/fold.c,
 * where the full account lives. `pcrec_ascii_fold[c]` is c's case PARTNER, or
 * c itself when it has none. `cls_casefold` derives its class widening from
 * it, and `tests/backrefs/fold_agreement_check.c` asserts the SHIPPED
 * `$_span_match_caseless` residual entry induces the identical partition over
 * all 65,536 byte pairs. Two spellings of one fact, with a mechanism between
 * them instead of a comment (R32 E8; sabotage row S116). */
extern const unsigned char pcrec_ascii_fold[256];

/* [M5.0 stage 4] THE ENCODING'S CASE-FOLD RELATION (DD-1, utf8_design.md §4).
 *
 * A caseless class is a class the fold has already been applied to — D23's
 * rule, unchanged — and stage 4's only change is that WHICH fold is a question
 * asked of the encoding rather than a constant. It has to be: under `utf8` a
 * caseless `[a-z]` matches U+212A and U+017F (§4.2c, MEASURED), while under
 * `byte` it must not match 0xC9 for 0xE9, because libpcre2's own 8-bit non-UTF
 * build folds exactly the 52 ASCII letters and nothing else (§4.5, MEASURED).
 * So the ASCII fold is not a SUBSET of the Unicode one that a clamp could
 * recover — the two disagree on Latin-1 — and each encoding names its own.
 *
 * `partners` is a FUNCTION and the two instances walk different data, which is
 * `src/opt/lower_enc.c`'s `LowerOps` shape one seam over: the alternative is
 * an `if (enc == UTF8)` inside `cls_casefold`, which is exactly what stage 2
 * removed from the lowering. The contract is narrow on purpose — the walk is
 * over the RELATION's domain and never over `in`, so a caseless `[\x{0}-
 * \x{10FFFF}]` costs the table's size and not the set's.
 *
 * `PcrecFoldLink` is a CYCLIC next-member link: following `next` from any
 * member of a fold class visits every member once and returns. That is the
 * representation because folding is a CLOSURE and not a pairing (§4.2a):
 * `k`/`K`/U+212A is one class of three, and a partner map cannot say so.
 * `pcrec_ascii_fold` is the degenerate case where every class has two members,
 * so it IS its own cyclic link table and needs no second spelling. */
typedef struct { unsigned cp, next; } PcrecFoldLink;

typedef struct {
    const char *name;
    /* Add to `out` every fold partner of every member of `in`. Reads `in`,
     * never writes it; writes `out`, never reads it. The caller unions the
     * two afterwards, so no partner can seed another partner — the fixpoint
     * is one step by construction rather than by the relation happening to
     * be an involution. */
    void (*partners)(const PcrecCpSet *in, PcrecCpSet *out);
} PcrecFold;

extern const PcrecFold pcrec_fold_ascii;        /* the 52 ASCII letters */
extern const PcrecFold pcrec_fold_ucd_simple;   /* Unicode simple folding */
extern const PcrecFold pcrec_fold_latin1;       /* [UCP] ucd-simple within Latin-1 */
/* [K94] `c`'s Latin-1 fold class named by its least member; what the byte
 * backend's UCP caseless span compare folds subject bytes by (fold.c). */
unsigned pcrec_fold_latin1_rep(unsigned c);

/* [UCP] What KIND of contribution a class set is, which is what the fold
 * table (T2, src/parse/parse.c's `fold_rows`) selects a fold relation by
 * (ucp_design.md §0.1 T2). */
typedef enum {
    CLS_LITERAL,        /* a literal or range written in the pattern */
    CLS_NAMED_BYTES,    /* a named byte set: \d \w \s, a POSIX bracket */
    CLS_PROPERTY,       /* a \p set — unicode-props picked its own span */
    CLS_UCP_SET,        /* a UCP set (mod_ucp.c), fold-closed or not */
    CLS_UCP_SET_INERT   /* a UCP set that is fold-INERT ([:lower:]/[:upper:]) */
} ClsContrib;

/* [UCP] The one set-to-A_CLASS constructor every producer ends in: folds `s`
 * by the relation T2 selects for `kind`, complements within the encoding's
 * universe when `negate` (fold BEFORE negate), publishes. */
Ast *pcrec_ast_class_from_cpset(Ctx *cx, PcrecCpSet *s, ClsContrib kind,
                                bool negate);

/* [DD-11.1] THE REPLACEMENT/DEFINITION TABLE (D85, docs/design/
 * definitions_table.md, r43-revised). For a row whose construct stands for
 * another construct expressible in CORE syntax (D85's own words) under some
 * option scope, `RegRow.definitions` (below) points at a small `static
 * const` array of `RegDef` rows: an ORDERED list, first-applicable-wins,
 * terminated by `DEFK_END` rather than carrying a parallel count (the
 * `family` field's own precedent: one new fact on the row, not a second
 * home for its size). NULL for the ~100 rows with nothing to say — the
 * D82-bound-3 shape `family` already has.
 *
 * THE PREDICATE IS A TAG, NOT A STORED CALLABLE (manager ruling, r43,
 * folding K1/K2/K3/K9 of docs/dev/reviews/2026-08-29-r43-dd11-definitions.md).
 * A stored `bool (*)(const Ctx *)` was measured NOT to close the gap it was
 * meant to (K1: `Ctx.mods` already compiles as an opaque pointer everywhere,
 * so there was no type hazard to avoid) and to WEAKEN containment instead
 * (K2: a stored callable is reachable from any TU holding a `Ctx *`, which
 * is every TU downstream of `src/parse` — the deref lives in the CALLEE, not
 * in the type). `DefTag` is a CLOSED ENUM evaluated by exactly ONE
 * exhaustive no-default `switch` in `src/parse/definitions.c`
 * (`pcrec_def_tag_applies`, `mrl.c`'s discipline: a new tag with no arm is a
 * compile error) — containment by CONSTRUCTION, checked by a grep (K2's
 * fix) rather than asserted by a type that did not enforce it. */
typedef enum {
    DEF_ALWAYS,          /* the row's only entry, or its unconditional tail */
    DEF_MULTILINE,       /* cx->mods->multiline true at the construct */
    DEF_NOCAP,           /* cx->mods->nocap true at the construct */
    /* [UCP] UCP semantics are active at the construct AND its PCRE2
     * ASCII-restriction family is not restricted (ucp_design.md §1.4, D130
     * Q5) — one tag per family, because `(?aD)/(?aS)/(?aW)/(?aP)/(?aT)` each
     * restrict exactly one (MEASURED, [O]). `_T` is `[:digit:]`/`[:xdigit:]`,
     * which `aP` restricts too: its predicate is UCP ∧ ¬aP ∧ ¬aT. */
    DEF_UCP_D,           /* \d \D */
    DEF_UCP_S,           /* \s \S */
    DEF_UCP_W,           /* \w \W \b \B */
    DEF_UCP_P,           /* the POSIX classes but the digit pair */
    DEF_UCP_T,           /* [:digit:] [:xdigit:] */
    DEF_ENCODING_UTF8,   /* the encoding's universe is Unicode's (`max_cp`);
                          * `\h \H \v \V` read it ([K72]) */
    DEF_NEWLINE_CONV,    /* a non-LF newline convention is active — NO
                          * PRODUCER YET (D64, parked); same shape */
    DEF_LIB_NAME_BOUND   /* [LIB]/[DD-13b]: the name is bound in the
                          * compile's definitions/library input — NO
                          * PRODUCER YET; same shape */
} DefTag;

/* DEFK_END terminates a `definitions` array (no parallel count, see above).
 * DEFK_STR is a bodyless construct's core-syntax TEXT, parsed and spliced at
 * the occurrence — the SAME convention `RegRow.syntax` already uses ("a
 * pattern that PROBES this construct" is itself a valid pcrec pattern), so
 * `--list-definitions` prints it verbatim. DEFK_BUILDER is an OPERAND-taking
 * construct (the possessive suffix, `(?n)`) whose definition needs the
 * caller's own AST subtree spliced in, which no string convention here
 * expresses without inventing a placeholder syntax nothing else uses.
 *
 * DEF_IDENTITY (manager ruling, 2026-08-29, folding the identity question):
 * the row's own PRIMITIVE form — "already core", no substitution — is an
 * EXPLICIT entry, never the ABSENCE of one. D85's own text calls the
 * identity "the last row [that] always applies", which makes it a ROW by
 * the note's own reading; the alternative (`pcrec_def_resolve` returning
 * NULL as the identity signal) is ABSENCE-AS-DISCRIMINATOR, the exact
 * hazard [DD-13]'s stamp design already ruled out (a missing entry reads
 * identically to a forgotten one). No `str`, no `builder` — there is
 * nothing to splice, the occurrence's own shipped lowering IS the
 * definition. `--list-definitions` prints `applies=identity` FROM THIS
 * KIND, never by inference. Carries `tag == DEF_ALWAYS` (it is always the
 * unconditional TAIL of its list) so `pcrec_def_resolve`'s ordinary
 * first-applicable-wins walk needs no special case for it.
 *
 * DEFK_TEXTFN (manager ruling, 2026-08-29, folding the operand-
 * parameterized question): the GENERAL shape for "a binding parameterized
 * by text at the occurrence" — `\cX`, bare `\x`/`\x{}`, `\o{}`, octal/`\0`,
 * `\N{U+}` today; [DD-13b]'s [LIB] name-bound rows reuse it later
 * (parameterized by the name), which is why it is a third KIND and not a
 * one-off. `str` here is not a splice-ready core-syntax string (there is
 * no such fixed string when the operand varies) — it is a human-readable
 * TEMPLATE for `--list-definitions`'s `definition` column (e.g. `\cX ≡
 * \x{X ^ 0x40}`). `textfn` is the actual definition: given the operand
 * text at the occurrence, it returns the core AST — and it MUST call the
 * EXISTING decoder (`esc_char_value` and friends, src/parse/parse.c/
 * pcrec_esc_char_value_export below) rather than re-implement the
 * decoding, so there is exactly one decode site regardless of how many
 * `DefKind`s can reach it. [DD-11.3]'s self-oracle samples `textfn` over a
 * representative operand set per row (all 256 for `\x`, letters/
 * punctuation for `\c`, boundary code points for `\N{U+}`, the octal edge
 * cases) rather than a single string, since no ONE operand could stand for
 * the row the way a fixed `DEFK_STR` value does. */
/* DEFK_SET ([UCP], ucp_design.md §1.4): a SET-VALUED definition — a code-point
 * set composed from existing tables (`set`, a `PcrecSetDef`) and built at the
 * occurrence under the compile's encoding (clamped to its universe) by the
 * one set producer (`pcrec_setdef_class`, src/parse/mod_ucp.c). `str` is the
 * set's core-syntax spelling under `utf8`, for the dump; the definitions check
 * ties the two. It exists because `[:lower:]`'s UCP definition is `\p{Ll}`
 * FOLD-INERT, which no string can say (`(?i)\p{Ll}` folds), and because a set
 * the byte universe clamps (`\x{ff10}` under `byte`) has no byte-legal
 * spelling. */
typedef enum { DEFK_END, DEFK_STR, DEFK_BUILDER, DEF_IDENTITY, DEFK_TEXTFN, DEFK_ROW, DEFK_SET } DefKind;

/* [UCP] A composed code-point set: the union of `terms` — each a
 * unicode-props BARE-namespace name (normalised, e.g. "ND") or, with `prop`
 * NULL, the range [lo, hi] — complemented over Unicode when `complement`.
 * `fold_inert` is T2's `inert` row (§1.3 rule 1: UCP `[:lower:]`/`[:upper:]`
 * are added unfolded under `(?i)`). Data, so `--list-definitions` and the
 * definitions check read what the producer builds. */
typedef struct PcrecSetTerm { const char *prop; unsigned lo, hi; } PcrecSetTerm;
typedef struct PcrecSetDef {
    const char         *name;
    bool                complement;
    bool                fold_inert;
    const PcrecSetTerm *terms;
    int                 nterms;
} PcrecSetDef;

/* A DEFK_BUILDER's `builder` takes the body the construct would otherwise
 * wrap or number, and returns the CORE-syntax equivalent — e.g. the
 * possessive suffix's `body` is the already-built `A_REP` node and the
 * builder wraps it in `A_ATOMIC`; `(?n)`'s `body` is the group's inner AST
 * and the builder is the IDENTITY (no `A_CAP` wrapper — `(?:X)` never gets
 * one either — NOTE this is `pcrec_def_build_identity`, an ordinary
 * DEFK_BUILDER function operating on a BODY, unrelated to the `DEF_IDENTITY`
 * KIND above, which marks a whole RegDef entry with no body at all; the
 * `(?n)`-scoped capturing-group row carries BOTH, in the same list, for
 * its two different option states). [DD-11.5] is what would call these for
 * REAL lowering; today they exist so the structural check
 * (`pcrec_ast_all_core`) can invoke one in isolation and confirm its
 * OUTPUT is core-set vocabulary.
 *
 * A DEFK_BUILDER's `str` is a TEMPLATE (manager ruling, r43-second-round,
 * 2026-08-29), exactly as DEFK_TEXTFN's already is below — one placeholder
 * convention, `X` for the operand (the quantifier bounds spelled as in the
 * construct: `X{n,m}+ ≡ (?>X{n,m})`) — so `--list-definitions` stops
 * printing the fixed literal `<builder>` for these rows, which said nothing
 * about what the builder DOES. [DD-11.3]'s self-oracle INSTANTIATES the
 * template over a small body set (`a`, `(a)`, `[ab]`, `a|b`, `\d+`) to
 * produce a real Pattern B and compares BEHAVIOUR against the builder's own
 * output (and against libpcre2) — a builder that drifts from its stated
 * template shows up as a disagreeing cell, never as an AST-equality
 * assertion (D77: no measured need for AST-structural-equality
 * infrastructure this tree does not otherwise have). The template is the
 * builder's STATED CONTRACT; the builder function stays the production
 * mechanism — one fact, two readers (dump, self-oracle), same as `str`'s
 * other two duties below. */
typedef Ast *(*DefBuilderFn)(Ctx *cx, Ast *body);

/* A DEFK_TEXTFN's `textfn` takes the operand TEXT at the occurrence
 * (`operand`/`len`, NOT NUL-terminated — pattern text never is) and the
 * live `Ctx` (needed to build an AST node, `pcrec_ast_node`/`pcrec_ast_char`
 * and friends all take one), and returns the core AST. It is a pure
 * function of (operand, cx) — no scanning, no cursor movement, since the
 * occurrence has already been scanned by the time a definition is asked
 * for (structural-check/self-oracle callers hand it a slice they chose,
 * never a live parse position). */
typedef Ast *(*DefTextFn)(const char *operand, size_t len, Ctx *cx);

/* DEFK_ROW (manager ruling, r43-second-round, 2026-08-29): an entry that
 * CHAINS to ANOTHER ROW's own resolution rather than restating a fact that
 * row already carries — "an alias row defines to the row it aliases, never
 * to the alias's own expansion; one fact, one row." `str` holds the target
 * row's `syntax` (never the target's OWN definition text) — `family`'s own
 * reference-by-syntax-string idiom (`mod_lookaround.c`'s `la_kind`),
 * generalised past ONE `RegKind` via `pcrec_registry_row_by_syntax`
 * (registry.c), since a chain may cross kinds (`$`, RK_BARE, chains to
 * `\Z`, RK_ESC — `family` itself never needs to, so it stayed
 * single-kind). `pcrec_def_resolve` (definitions.c) does not return a
 * DEFK_ROW entry to its caller: it WALKS THROUGH it, recursively resolving
 * the target row under the SAME `Ctx` — this is D85's "expandable" table
 * property made concrete, and it is why `$`'s non-multiline fact
 * (`(?=\n?\z)`) lives in exactly one row (`\Z`'s) even though two
 * constructs alias it. A row named by a DEFK_ROW entry that does not exist,
 * or whose own resolution loops back here, is a registry DEFECT — resolved
 * by `pcrec_registry_row_by_syntax` returning NULL / by a depth bound, both
 * asserted loudly by the resolver, never silently — exactly `la_kind`'s
 * own dangling-reference contract, one level over. */

typedef struct RegDef {
    DefKind      kind;
    DefTag       tag;      /* meaningless when kind == DEFK_END */
    const char  *str;      /* DEFK_STR: the definition itself.
                            * DEFK_TEXTFN, DEFK_BUILDER: a human-readable
                            * TEMPLATE for the dump, never spliced or
                            * parsed (DEFK_BUILDER's own comment above has
                            * the placeholder convention).
                            * DEFK_ROW: the TARGET row's `syntax` — a
                            * reference, never the target's own definition
                            * text (its comment above has the chaining
                            * rule). NULL otherwise (DEF_IDENTITY,
                            * DEFK_END). */
    DefBuilderFn builder;  /* DEFK_BUILDER only */
    DefTextFn    textfn;   /* DEFK_TEXTFN only */
    /* DEFK_STR only, optional (NULL everywhere else): for a row whose
     * ENTRIES are keyed by an OPERAND (a name) rather than by an
     * option-scope tag -- the 14-name POSIX class family is today's only
     * user (r43-third-round follow-up, team-lead ruling 2026-08-29) -- the
     * entry's own name text ("alpha", "digit", ...). `pcrec_def_resolve`'s
     * ordinary first-applicable-wins walk cannot select a NAMED entry
     * (there is no DefTag for "alpha" vs "digit"), so this field exists
     * for the TWO callers that need to pick a SPECIFIC entry rather than
     * the walk's first answer: `--list-definitions` prints
     * `[[:alpha:]] ≡ [A-Za-z]` per entry instead of the row's fixed
     * `syntax` example, and [DD-11.3]'s self-oracle instantiates the row's
     * real construct with the name (`[[:%s:]]`) to get 14 real cells
     * instead of a first-wins skip. Appended at the END of the struct so
     * every existing positional initializer in registry.c still COMPILES
     * with this field defaulting to NULL (C's aggregate-init zero-fill
     * rule) — but `-Wextra`'s `-Wmissing-field-initializers` still flags
     * every 5-field literal, so `make strict` DID need every one updated
     * to a trailing `, NULL` (a mechanical pass, 46 lines, no field values
     * changed) — a lesson for the next field added here: "compiles" and
     * "compiles clean under strict" are different claims. */
    const char  *operand;
    /* DEFK_SET only (NULL everywhere else): the composed set the producer
     * builds. Appended LAST for `operand`'s reason (every positional
     * initializer gained a trailing `, NULL`, mechanically). */
    const PcrecSetDef *set;
} RegDef;

/* src/parse/definitions.c */
bool pcrec_def_tag_applies(DefTag tag, const Ctx *cx);
const RegDef *pcrec_def_resolve(const Ctx *cx, const RegRow *rw);
/* D164 B3 the end mark's tail `T`: `plain(Y)` of `\Z`'s definitions row
 * `(?=Y)`, sub-parsed (src/parse/definitions.c), or NULL where the row is not
 * such a lookahead. The tree is the parser's; the caller lowers it. */
const struct Ast *pcrec_eol_tail(Ctx *cx);
const char *pcrec_def_tag_name(DefTag tag);
bool pcrec_ast_is_core(AKind k);
bool pcrec_ast_all_core(const Ast *a);
Ast *pcrec_def_build_atomic(Ctx *cx, Ast *body);     /* the possessive family */
Ast *pcrec_def_build_identity(Ctx *cx, Ast *body);   /* (?n) */
/* DEFK_TEXTFN implementations — each calls the existing base-tier decoder
 * rather than re-decoding; src/parse/definitions.c's own header names the
 * one call site each reaches. */
Ast *pcrec_def_text_cx(const char *operand, size_t len, Ctx *cx);      /* \cX */
Ast *pcrec_def_text_hex(const char *operand, size_t len, Ctx *cx);     /* \xHH, \x{HHHH} */
Ast *pcrec_def_text_octal(const char *operand, size_t len, Ctx *cx);   /* \o{OOO}, \NNN, \0 */
Ast *pcrec_def_text_unicode(const char *operand, size_t len, Ctx *cx); /* \N{U+HHHH} */
/* The values behind them, Ctx-free, shared with the substitution-template
 * parser (src/parse/definitions.c): a digit run's value in base 8 or 16 (-1
 * when empty or not digits, saturated at 0x7FFFFFFF), and `\cX`'s byte. */
long pcrec_esc_digits_value(const char *s, size_t len, int base);
int  pcrec_esc_ctrl_value(int x);

/* Field groups are ordered identity / ownership / selection / outcome / doc.
 * `feature` and `module` are ADJACENT on purpose: they are two halves of one
 * fact, and registry.c's M_* macros emit them as a pair so a row cannot carry
 * a feature bit that disagrees with the module name it prints. */

struct RegRow {
    RegKind     kind;
    int         sel;       /* the deciding byte, or REG_SEL_ANY */
    /* The bytes that must FOLLOW `sel` for this row to apply, or NULL for "any"
     * (SR-9, docs/design/design_registry_selectors.md §7). Since MOD-0.2 the lookup
     * engine never interprets this field: it is the PARAMETER of
     * pcrec_recognise_tail_default — a row's recogniser answers when its tail
     * is a prefix of the text, and `rank` (below) elects among answering rows,
     * which is what makes a tailed row beat the same byte's tail-less fallback
     * and `\N{U+` beat `\N{`. SR-9's longest-tail-wins produced identical
     * answers over the whole probe space (261,193-probe scaffold + a
     * 5,247-comparison behavioural differential) and was retired.
     *
     * WHY A SECOND KEY RATHER THAN A STRING SELECTOR (§2, which R6 rejected with
     * measurements): one byte still decides the DOORWAY, and only a handful of
     * constructs need more. Making every selector a string would turn the
     * base-tier class lookup from 3 rows into ~31 and silently narrow the
     * 255-byte sweep; this keeps both exactly as they were.
     *
     * IT IS A LITERAL PREFIX, NOT A PATTERN. `(?-` followed by a digit is a
     * relative subroutine call and followed by a letter is an option setting,
     * so that construct needs ten rows ("0".."9") rather than one "\d" — which
     * is deliberate: a tail nobody has to interpret cannot be interpreted
     * wrongly, and the ten-row digit family is a shape this table already has
     * twice (`(?0)`..`(?9)` and `\0`..`\9`). */
    const char *tail;
    const char *syntax;    /* how it is written — also a valid probe pattern,
                              which is what lets the conformance test cover new
                              rows without being edited */

    unsigned    feature;   /* FEAT_* mask; 0 for RS_BASE/RS_REJECTED */
    const char *module;    /* module name AS IT APPEARS IN DIAGNOSTICS, or NULL */

    unsigned    flavours;  /* FLAV_* mask */
    unsigned    engines;   /* ENGM_* mask — design intent, unconsumed today.
                              [M4.7a] SR-8: consultation deliberately NOT
                              built ahead of a producer (D18/OS-0/D53); the
                              tripwire in tests/registry/registry_check.c
                              (check_engine_capability_tripwire) asserts
                              every VM_ONLY-masked RS_MODULE row has no
                              wired producer, so wiring the first one fails
                              loudly and names SR-8 as the thing to build
                              first. */

    RegStatus   status;
    RegDiag     diag;
    const char *msg;       /* RD_FIXED only, else NULL */
    /* The diagnostic when the CLASS'S OWN bracket is the opener (`[:alpha:]`
     * rather than `[[:alpha:]]`). NULL — every row but one — means the row
     * behaves identically in both positions.
     *
     * It exists because ONE row's outcome genuinely changes KIND with position,
     * measured against libpcre2 10.46: `[[:alpha:]]` is a POSIX class PCRE2
     * SUPPORTS, so pcrec owes "requires module 'classes'"; `[:alpha:]` is an
     * error PCRE2 will never accept, so promising a module there is a lie no
     * module can make true. The two collating rows do NOT need it — `[.a.]`
     * and `[[.a.]]` are both error 113, same text, both positions.
     *
     * This is a TIER 2 distinction under D26 (is a module promised?), not a
     * tier 3 one (what does the sentence say), which is why one extra field
     * buys it and a fifth doorway kind is not needed. */
    const char *open_msg;
    unsigned    flags;     /* RF_* */

    const char *note;      /* one-line PCRE2 semantics (SR-3/SR-4 render this) */

    /* LAST on purpose: every macro-built row initialises these explicitly,
     * and a longhand row that forgets one gets the zero value, which
     * registry_check flags on any non-base row rather than silently reading
     * as a claim. */
    Roadmap     roadmap;
    QuantFact   quant;

    /* MOD-0.1 slice 3 (design §14.4 as R14-corrected): the row's
     * CLASS-POSITION EXPECTATION — what `[<syntax>]` does under libpcre2,
     * two-valued and libpcre2-observable:
     *
     *   "err N"      the class does not compile; N is PCRE2's error number
     *   "char 0xNN"  it compiles and denotes exactly this one byte
     *   "set N"      it compiles and denotes N of the 256 byte values
     *
     * Populated FROM libpcre2 (tests/probes/probe_class_expect.c, 8-bit,
     * options = 0), cross-validated against the independent SPEC-MOD0
     * measurement, and re-verified against a live oracle run by
     * tests/spec_mod0/check04 — never reasoned from documentation.
     *
     * NULL on the 56 group/verb rows, and ONLY there: `(` inside a class is
     * an ordinary member, so those constructs cannot reach a class position
     * and a value would be an invented fact (§4.4's objection). The 41 esc
     * and 3 class-bracket rows must each carry one; registry_check enforces
     * both directions and the vocabulary. */
    const char *class_expect;

    /* MOD-0.2 (design §2.2 as adopted at D32 §§2-4, kept by Part II §14.4):
     * row SELECTION is recogniser + rank, not tail interpretation. Both
     * fields sit after the explicitly-initialised block and are ZERO-
     * DEFAULTED on purpose: 78 rows are alone in their bucket, and a
     * meaningful rank there would be an invented fact (D32 §3 — rank only
     * means anything between clashing recognisers).
     *
     * `rank` is a LOCAL TIEBREAK inside one (kind, sel) bucket, in three
     * tiers:
     *
     *     0   the bucket's fallback, and every row that never clashes
     *    25   a tailed row — beats the fallback; the single-byte tails
     *         within one bucket are mutually exclusive, so equal rank
     *         among them can never produce two ANSWERS
     *    70   the longer half of the table's one prefix-related tail pair
     *         (`\N{U+` over `\N{`) — the only place two tailed
     *         recognisers both answer
     *
     * The VALUES are arbitrary; only the ordering within a clashing set is
     * a fact. (R11 recovered D30's 0/25/40/70 draft mapping; the 40 tier is
     * deliberately not reproduced — `\N{` clashes only with the fallback
     * below it and `\N{U+` above it, so the tailed tier serves it.) Do not
     * add a global rank sweep as a permanent check: R11/M3 measured one
     * redundant with the per-row syntax check in all 5,632 probes. The
     * defect rank CAN carry — two answering rows at the winning rank — is
     * detected at dispatch (pcrec_registry_arbitrate) and floored as
     * exercised by registry_check's arbitration-liveness counter.
     *
     * `recognise` answers "is the text at the tail position my construct's
     * proper form?" — POSITIVE and LOCAL (D32 §2): it recognises its own
     * form and knows nothing about sibling rows (the bare `\N` row
     * answering "always" is CORRECT; elimination is rank's job). NULL
     * means pcrec_recognise_tail_default with this row's `tail` as its
     * parameter — after MOD-0.2 that default is the ONLY reader of `tail`
     * on the lookup path ("tail survives only as the parameter of a
     * tail_default recogniser"). The signature deliberately receives the
     * row's tail and NOTHING ELSE of the row (R11/M5): a recogniser that
     * could read its row would be a second, uncheckable home for tier-2
     * facts like the module name. */
    int  rank;
    bool (*recognise)(const char *at, size_t avail, const char *tail);

    /* MOD-0.3b: the two producing ports (full doc on ExtPort above). Every
     * macro initialises BOTH explicitly — -Wextra's missing-field-initializers
     * is the enforcement, the same property MOD-0.2 measured for rank and
     * recognise. Unwired in slice 1: nothing on the compile path reads them
     * until the classes producers land, which byte-identity asserts. */
    ExtPort aport;   /* atom position */
    ExtPort cport;   /* class position */

    /* [M6.6.2 wave F] D71 ITEM 3's `family` FIELD — THE INDEX LAYER's ONLY
     * NEW FACT, and it is deliberately a bare string rather than a table.
     *
     * WHAT IT HOLDS: the FAMILY's CANONICAL SYNTAX — the spelling the index
     * prints for the whole group. NULL means "this row is its own family",
     * which is every row but the twelve alpha spellings today, and the index
     * renders such a row exactly as it always has.
     *
     * WHY THE CANONICAL SYNTAX IS ITSELF THE GROUPING KEY. The alternative
     * was a family NAME plus a separate `RegFamily` table carrying the
     * canonical syntax and the resolver rule, and that table would be a
     * SECOND HOME for a string the rows already hold (D24). Members of a
     * family are the rows whose `family` compares equal; the family's
     * canonical syntax IS that key; and the resolver rule — how a member
     * resolves to the family's construct — is the member row's own `note`,
     * which every row already carries and which registry_check requires to be
     * non-empty. So the field adds one fact and stores it once.
     *
     * FOR A FAMILY WHOSE CANONICAL SPELLING IS ALSO A MEMBER (this wave's
     * six: `(?=...)` is both the family key and the syntax of the primary
     * row), the primary keeps `family == NULL` and the ALIASES point at its
     * `syntax`. That is not two homes for the same string: the primary owns
     * the string, and an alias holds a REFERENCE to it that
     * `tests/registry/registry_check.c` resolves and fails loudly on if it
     * dangles. src/parse/mod_lookaround.c's `la_kind` resolves the very same
     * reference to reach the primary's three `u.look` flags, so the alias
     * cannot disagree with its primary about what it means.
     *
     * FOR A FAMILY WITH NO SUCH MEMBER — recursion's `(?1)`..`(?9)`, whose
     * index line D71 spells `(?N)` and which is no row's own syntax — the key
     * is simply a family-level spelling and every member carries it,
     * including the one an unwary reader would call the "first". That is the
     * shape the next customer joins in: give all ten digit rows
     * `family = "(?N)"` and `\g<1>`/`\g'1'` theirs, change nothing else, and
     * the index collapses them with `built` ANDed across the members. Their
     * dispatch identity — ten byte-keyed rows, R6 — is untouched, which is
     * what D71 item 3 means by "rows keep their byte-keyed dispatch identity".
     *
     * LAST IN THE STRUCT, after the ports, for the reason the roadmap/quant
     * block gives one field group up: every macro in registry.c initialises
     * it explicitly, so a macro that forgot it is a -Wextra
     * missing-field-initializer rather than a silent NULL that reads as a
     * claim ("this row is its own family") nobody wrote. */
    const char *family;

    /* [DD-11.1] D85's replacement/definition table, NULL for a row with
     * nothing to say (same shape and same reason as `family` above — see
     * the type comment before `struct RegRow` for the placement rationale
     * and the r43 predicate-representation ruling). LAST for the identical
     * -Wextra reason `family` states. */
    const RegDef *definitions;
};

/* [M6.4.2 / SR-8] The engines mask a node contributes to the pattern-wide AND.
 * ONE reader of `Ast.reg`, so "an unstamped node claims both engines" is
 * written once rather than at every consultation site. Not asked for an
 * A_LOOK: its engines are its lowering row's mask (the engine verdict's
 * `look-row`, src/opt/select_engine.c); its stamp names it. */
static inline unsigned pcrec_ast_engines(const Ast *a)
{
    return a->reg ? a->reg->engines : (ENGM_DFA | ENGM_VM);
}

/* [L1-X2, 2026-09-17 code review] THE GENERIC PRE-ORDER WHOLE-TREE VISIT —
 * the ONE shape shared by every walk that visits every node with no rewrite
 * and no thread. `src/opt/callgraph.c`'s `cg_walk` and
 * `src/opt/postresolve.c`'s `pr_walk` were this same function twice: same
 * kinds stop, same kinds descend through `->l`, same spine loop, same
 * pre-order `f(ud, a)` call. `src/opt/NOTES.md` used to justify the
 * duplication as house style ("what varies is which edges they follow") —
 * true of `revdet.c`/`possessify.c`/`select_engine.c`/`altcls.c`, which
 * rebuild, thread FOLLOW, or reverse, and false of this pair, which follow
 * identical edges. Those four keep their own descent; this is the other
 * one, merged.
 *
 * ITERATIVE on `A_CAT`/`A_ALT` SPINES (D10/DD-10/K20): a flat concatenation
 * is as long as the PATTERN, not as deep as its nesting, and this project
 * has segfaulted its own compiler on a 20,000-character literal for want of
 * exactly this discipline. Recursion is bounded by NESTING depth only.
 *
 * DOES NOT FOLLOW `u.call.body`, the AST's one back edge — design §4.4's
 * rule: following it is a non-terminating compile on `(a(?1))`, and it is
 * also redundant, since a callee is visited at its own LEXICAL position by
 * this same walk regardless. Both callers of this function run BEFORE the
 * call graph binds `.body`, when it is still NULL, so the decline is
 * load-bearing rather than merely correct. (r195 EQUIV-4: that was the two
 * original callers; the engine selector's record-binding visit runs AFTER the
 * call graph binds `.body`, where the non-follow is what keeps `(a(?1))` from
 * looping.) */
typedef void (*AstVisit)(void *ud, const Ast *a);

/* Iterative pre-order visit over the AST, bounded by NESTING depth rather than
 * pattern length (the CAT/ALT-spine loop above): calls `f` at every node,
 * follows `.l` for single-child kinds, walks both spine branches for CAT/ALT,
 * and deliberately never follows `.call.body` -- see the design note above for
 * why. */
static inline void pcrec_ast_visit(const Ast *a, AstVisit f, void *ud)
{
    for (;;) {
        f(ud, a);
        switch (a->k) {
        case A_CLASS: case A_EMPTY: case A_EOL:
        case A_CTX: case A_GSTART: case A_KRESET:
        case A_BREF:
        /* [VAR] A_VAR IS A LEAF LIKE A_BREF: its bytes come from the
         * caller, not from a subtree, and `l`/`r` are unused. The operator's
         * WORD is a VarExp, not an Ast, so there is nothing here to descend
         * into either. */
        case A_VAR:
        /* [INLINE-C] 1b a callout site is a leaf: its callee is outside the
         * pattern, and `l`/`r` are unused. */
        case A_CALLOUT:
        /* THE BACK EDGE STOPS HERE — see this function's header. */
        case A_CALL:
            return;
        case A_CAP: case A_REP: case A_ATOMIC: case A_LOOK:
        /* [CLS-TREE] S3: its byte child is visited, which is what this
         * walk saw in that slot before the kind existed. */
        case A_WCLASS:
            a = a->l;
            continue;
        /* [CHECKERS] U7b every operand: the filters, then the left operand. */
        case A_BOOL:
            PCREC_FILTER_EACH(e, a) pcrec_ast_visit(e->body, f, ud);
            a = a->l;
            continue;
        case A_CAT: case A_ALT: {
            const AKind k = a->k;
            const Ast *t = a;
            for (; t->k == k; t = t->l) pcrec_ast_visit(t->r, f, ud);
            a = t;
            continue;
        }
        }
        /* No `default:` — mrl.c:18-24's rule: a node kind added after this
         * function was written must be a compile error here, not a silent
         * skip. */
        return;
    }
}

/* src/parse/registry.c */
const RegRow *pcrec_registry(RegKind k, size_t *n);

/* ---- [VAR] module `vars` (src/parse/mod_vars.c) ------------------------ */

/* Is the `$` just consumed the start of a `${...}` reference? Purely
 * LEXICAL — it does not consult the feature mask, because a recogniser must
 * not depend on what is switched on (extension_design.md §12). */
bool pcrec_vars_is_doorway(const Ctx *cx);

/* Parse the `${...}` whose `$` is at `at` and return its `A_VAR`, leaving
 * `cx->pos` one past the closing `}`. Refuses (never returns) on a gate miss
 * or a grammar error. */
Ast *pcrec_vars_atom(Ctx *cx, size_t at);

/* Assign every `A_VAR` its internal slot and fill `Ctx.var_names`. Called
 * once at END OF PARSE, beside `pcrec_bref_resolve`. */
void pcrec_vars_resolve(Ctx *cx, Ast *root);

/* [CHECKERS] U7b module `bool-ops` (src/parse/mod_boolops.c). One `&` chain
 * while `p_and` (parse.c) reads it: its operands in pattern order. */
typedef struct {
    AstFilter *op;
    int        n, cap;
    size_t     amp;       /* the first `&`, (size_t)-1 before one */
    size_t     flag_at;   /* AstSpan.flag_at */
} BoolChain;
/* Whether `&` and `~` are operators in this parse. */
bool pcrec_bool_on(const Ctx *cx);
bool pcrec_bool_flags_moved(const Ctx *cx);
void pcrec_bool_add(Ctx *cx, BoolChain *c, Ast *body, bool neg, size_t at);
/* The A_BOOL of a finished chain (possibly headless). */
Ast *pcrec_bool_node(Ctx *cx, const BoolChain *c);
/* Flattens chains and refuses rows 1 and 2, at the end of the parse. */
void pcrec_bool_finish(Ctx *cx, const Ast *root);

/* The tree check (rows 3 to 7; writes `Ctx.span`) and the anchor resolver
 * (row 8). A tree hook of `compile_driver` (src/opt/span.c). Returns `root`,
 * rewritten in place. */
Ast *pcrec_span_tree(Ctx *cx, Ast *root);
/* Writes `Ctx.span` and `Ctx.nbools` from tree `root`: what a pass that
 * copied or dropped an A_BOOL calls when it is done. */
void pcrec_span_record(Ctx *cx, const Ast *root);
/* Internal error unless the record describes tree `root`. */
void pcrec_span_verify(Ctx *cx, const Ast *root);
/* A place: the node, and the inserted definition whose text its offset
 * indexes (`Ctx.defwraps`), or -1 for the pattern itself. */
typedef struct { const Ast *a; int def; } SpanHit;
/* The first node of `root` for which `test` holds: the pattern's own text
 * before any definition's, then the smaller offset. `.a` NULL: none. */
typedef bool (*SpanTest)(Ctx *cx, const Ast *a, const void *ud);
SpanHit pcrec_first_in_text(Ctx *cx, const Ast *root, SpanTest test, const void *ud);
/* The definition a hit stands in, NULL for the pattern's own text. */
const struct RxtDef *pcrec_hit_def(const Ctx *cx, SpanHit h);
/* Refuses an `&` program with `msg` and `more` at offset `at`, which is into
 * the text of definition `def` where there is one: the message then names it. */
_Noreturn void pcrec_span_refuse(Ctx *cx, const struct RxtDef *def, size_t at,
                                 const char *msg, const char *more);
/* Refuses `--engine=dfa` for a pattern whose groups the DFA cannot report, about
 * the first group at no fixed place: `why` completes the sentence
 * (src/opt/select_engine.c). */
_Noreturn void pcrec_refuse_groups(Ctx *cx, const Ast *root, const char *why);
/* The one-byte newline set of the convention in force (parse.c). */
const unsigned char *pcrec_newline_set(const Ctx *cx);

/* Does this tree contain an `A_VAR`? The third whole-tree predicate in
 * `prefilter_decision`'s hand-written set (`has_bref`/`has_call`'s shape). */
bool pcrec_has_var(const Ast *root);
bool pcrec_has_callout(const Ast *root);   /* [INLINE-C] 1b, mod_callouts.c */

/* [VAR] The trailing `vars, nvars` pair as PARAMETER text or as ARGUMENT
 * text, or `""` on an artifact that mentions no variable — one derivation
 * for both emitters, because a second spelling of "which entries take the
 * pair" is exactly the drift that makes a declaration and its definition
 * disagree. Defined in src/gen/emit_dfa.c beside the entry declarations it
 * serves. */
const char *pcrec_vars_param_text(Ctx *cx);
const char *pcrec_vars_arg_text(Ctx *cx);
/* [DD-11.1] the CROSS-KIND syntax lookup a `DEFK_ROW` chain resolves through
 * (below) — `family`'s own resolution idiom (mod_lookaround.c's `la_kind`),
 * generalised past ONE `RegKind`: `family` only ever names another `RK_GROUP`
 * row, but a chain may cross kinds (`$`, `RK_BARE`, chains to `\Z`, `RK_ESC`).
 * Matches `syntax` by exact string equality across every kind `RK_COUNT`
 * enumerates; NULL means no such row (a dangling reference — the caller's
 * job to fail loudly on, exactly as `la_kind`'s own NULL does). */
const RegRow *pcrec_registry_row_by_syntax(const char *syntax);
/* `at` points at the byte AFTER the doorway's selector byte and `avail` is how
 * many bytes remain there, so a row's `tail` can be compared without the caller
 * knowing any row exists. Passing avail = 0 asks the tail-less question and is
 * what a truncated pattern supplies — a row whose tail cannot fit does not
 * match, which is why `(?P` at end-of-pattern falls to the bare-`P` row rather
 * than reading past the end. */
const RegRow *pcrec_registry_find(RegKind k, int sel, const char *at, size_t avail);
/* The default recogniser (MOD-0.2): answers when `tail` is a prefix of
 * at[0..avail), and always when the row has no tail (the bucket's fallback —
 * D32 §2's "positive and local"). A NULL `at` is the tail-less question
 * exactly as it was under SR-9. */
bool pcrec_recognise_tail_default(const char *at, size_t avail, const char *tail);
/* Does this row's recogniser answer for the text? The engine's own dispatch
 * predicate, exposed so checks count answers with the same code the
 * arbitration runs — one source, no drift (R15). */
bool pcrec_registry_row_answers(const RegRow *r, const char *at, size_t avail);
/* The MOD-0.2 engine behind pcrec_registry_find: every sel-matching row's
 * recogniser runs, the highest-ranked ANSWERING row wins, and two answers at
 * the WINNING rank set *ambiguous — the D32 §2 defect, which the escape and
 * group doorways report as an internal error rather than resolving silently.
 * `ambiguous` may be NULL for callers that only want the row. */
const RegRow *pcrec_registry_arbitrate(RegKind k, int sel, const char *at,
                                       size_t avail, bool *ambiguous);

/* src/parse/mod_modifiers.c — module `modifiers` (MOD-0.5b), moved out of
 * registry.c WITH the measured grammar block that establishes it (the
 * probes-and-code-together rule; see the file's own header for why). */
/* Is `at[0..avail)` a valid PCRE2 inline option run — the text starting at the
 * byte after `(?`, up to and including its `)` or `:` terminator? The grammar
 * is measured against libpcre2; see mod_modifiers.c. */
bool pcrec_registry_option_run_ok(const char *at, size_t avail);
/* The twelve GROUP_OPT rows' `recognise` field (retires RF_OPTION_RUN). A
 * MARKER, not the check itself — always answers true, identically to the
 * tail-less default — so ext.c can key off `r->recognise == this pointer`
 * instead of a flag; see its own comment for why it does not run
 * pcrec_registry_option_run_ok directly. */
bool pcrec_registry_option_run_recognise(const char *at, size_t avail,
                                         const char *tail);
/* The twelve GROUP_OPT rows' atom-port producer (MOD-0.5c): parses the
 * validated run at `from` (the SELECTOR byte — the run includes it),
 * applies the per-letter deltas to cx->mods or refuses per letter, and for
 * the `:` terminator parses the body through pcrec_parse_body under the
 * new state. Returns EXT_NODE with `end` past the construct's `)`; the
 * cursor is returned UNMOVED (check06). Only called at a post-gate
 * WANT_RESULT on a run pcrec_registry_option_run_ok accepted — which
 * includes the RECOGNISED-MALFORMED runs (the err-194 shapes) this port
 * exists to diagnose. */
ExtResult pcrec_modport_optrun(Ctx *cx, const RegRow *rw, ExtWant want,
                               size_t at, size_t from);

/* src/parse/mod_named_groups.c — module `named-groups` ([M6.3]). The FIRST
 * producer wired onto a registry row whose `engines` mask had excluded
 * ENGM_DFA (tests/registry/registry_check.c's check_engine_capability
 * tripwire is tuned to that event) — resolved by RECLASSIFYING the three
 * declaring rows' `engines` to ANY_ENGINE rather than by building SR-8's
 * general lowering-time consultation: a named group's AST is an ordinary
 * A_CAP node, indistinguishable from a plain numbered group's, so the
 * EXISTING generic capture-forcing rule (src/opt/select_engine.c's
 * `forces_captures` and `finisher_rows[]`: a promised group that a match can set
 * is a reason for the VM, unless a row lets the DFA write it) treats it as it would a numbered group,
 * and a `--no-captures` build compiles it on the DFA exactly
 * as it would a plain group. See docs/dev/decisions.md's [M6.3] entry. */
ExtResult pcrec_ngport_declare(Ctx *cx, const RegRow *rw, ExtWant want,
                               size_t at, size_t from);

/* src/parse/mod_atomic_groups.c — module `atomic-groups` ([M6.4.2]). The
 * `(?>...)` group port: parses the body and returns an A_ATOMIC node STAMPED
 * with the row (SR-8/D67, `Ast.reg`). It is the SECOND VM_ONLY producer, and
 * the one the engine-capability tripwire was written to fire for a second time
 * and then be replaced by — see src/opt/select_engine.c's generic
 * `forces_registry` analysis, which is SR-8 as D55 specified it.
 *
 * The possessive SUFFIXES share this module and this node kind but NOT this
 * port: `X q+` desugars to `A_ATOMIC(A_REP(X))` at src/parse/parse.c's own
 * quantifier site, which is where the `+` is recognised. Their registry rows
 * (RK_QUANTSUFFIX) exist for the DUMP and are what parse.c stamps FROM, so the
 * mask and the `why` text still have exactly one home. */
ExtResult pcrec_agport_atomic(Ctx *cx, const RegRow *rw, ExtWant want,
                              size_t at, size_t from);

/* src/parse/mod_callouts.c — module `callouts` ([INLINE-C] stage 1b,
 * [M4-CALLOUTS] step 2). The `(?C` port: reads a well-formed numbered or
 * named callout (`pcrec_callout_extent_scan`), its binding name and
 * attributes, and returns an A_CALLOUT node stamped with the row. Where a
 * site may stand, its firing class and the `once` check are the
 * post-parse pass's (`pcrec_callout_sites`, src/opt/callout.c). The two
 * recognisers are the module row's (well-formed) and the malformed row's
 * (its exact complement), so a malformed `(?C` is refused as malformed in
 * every module state (inline_c.md §2.4, D17). */
ExtResult pcrec_coport_callout(Ctx *cx, const RegRow *rw, ExtWant want,
                               size_t at, size_t from);
/* The attribute grammar's one home (§2.2): applies the `sep`-separated
 * list `s`/`n` to callout node `a`; NULL, or the refusal text (unknown,
 * repeated, empty -- an empty list included -- or `verify`, refused by name
 * until stage 4). */
const char *pcrec_callout_attrs(Ctx *cx, Ast *a, const char *s, size_t n,
                                char sep);
/* The one shape reader of a numbered callout's declaration, `N<sep>ATTRS`,
 * for the `.rxt` `callout` line (sep ' ') and `--callout` (sep ':'). */
bool pcrec_callout_decl_read(const char *v, char sep, PcrecCalloutDecl *d);
/* A site's binding row (inline_c.md §1.4): see PcrecCalloutBinding. */
PcrecCalloutBinding pcrec_callout_binding(Ctx *cx, const Ast *a);
bool pcrec_callout_recognise(const char *at, size_t avail, const char *tail);

/* src/parse/mod_code.c — modules `code-<lang>` ([INLINE-C] stage 2): ONE
 * LANGUAGE ROW of src/parse/codelang.def (its columns, in its order), the
 * table's accessors, and the tagged `(?C` row's port (``(?C`c: ...`)``):
 * reads the tag and attributes, decodes the code, refuses bidi controls,
 * control bytes and reached code, and returns an A_CALLOUT with `bind`
 * CO_CODE. */
typedef struct {
    const char *tag;
    unsigned    feature;
    const char *module;
} PcrecCodeLang;
const PcrecCodeLang *pcrec_code_langs(size_t *n);
const char          *pcrec_code_describe_grant(void);
unsigned             pcrec_code_describe_mask(void);
const char          *pcrec_code_header_check(const char *lang, const char *hdr);
/* src/gen/emit_code.c — the C text a code segment becomes (inline_c.md §3):
 * the span helpers (in every callout artifact's surface), each segment's
 * prototype and file-local binding (before the VM function), and the
 * segment block (LAST in the `.c`). */
/* [INLINE-C] stage 3 a code segment's source position: its file, its line
 * and, when its bytes map one to one onto the line, its column (0 otherwise),
 * which the `#line` the artifact writes and the `--list-callouts` source column
 * both read. */
typedef struct {
    const Ast  *node;           /* the segment; NULL: the tree no longer holds it */
    const char *file;
    size_t      line, col;
} PcrecCodeAt;
/* How far one source has been read, so that its segments, asked in order, read
 * it once (src/gen/emit_code.c). */
typedef struct {
    const char *src;
    size_t at, bol, newlines;   /* read up to here; its line's first byte; lines before it */
    bool uneven;                /* a tab or a non-ASCII byte on that line so far */
    long long read;             /* WALKWORK codepos: bytes read */
} PcrecCodePos;
/* Every code segment's position, at its number (1 to `Ctx.ncodesegs`), in the
 * compile's arena. All are found together: segment order visits each source
 * once, and site order can alternate between two and read them again. */
const PcrecCodeAt *pcrec_code_segments(Ctx *cx);
void pcrec_emit_span_helpers(StrBuf *sb);
void pcrec_emit_code_protos(Ctx *cx, StrBuf *c);
void pcrec_emit_code_block(Ctx *cx, StrBuf *c);
/* src/parse/enabled.c: the invoker's code grant, a language list -> the
 * `code-<lang>` modules' FEAT_* mask (inline_c.md §5.1). 0, or -1 + err. */
int pcrec_code_grant_resolve(const char *spec, unsigned *mask_out, char *err,
                             size_t errsz);
const PcrecCodeLang *pcrec_code_lang_by_tag(const char *tag, size_t len);
const PcrecCodeLang *pcrec_code_lang_by_feature(unsigned feature);
ExtResult pcrec_codeport(Ctx *cx, const RegRow *rw, ExtWant want, size_t at,
                         size_t from);
bool pcrec_callout_malformed_recognise(const char *at, size_t avail,
                                       const char *tail);
/* The RK_QUANTSUFFIX row for a quantifier spelled by its own selector byte
 * (`*`, `+`, `?` or `{`), for parse.c's desugaring to stamp from. NULL is a
 * registry defect and the caller says so rather than shipping an unstamped
 * node — src/parse/mod_atomic_groups.c. */
const RegRow *pcrec_atomic_suffix_row(int quant_byte);

/* [M6.6.2] src/parse/mod_lookaround.c — module `lookaround`. THE ONE PORT ALL
 * SIX ROWS DISPATCH THROUGH (design §8.1): `(?=...)` `(?!...)` `(?*...)` and
 * the three `(?<` tails `=` `!` `*`. It returns an `A_LOOK` node whose three
 * `u.look` flags it resolves from the row's own `sel`/`tail` — the six
 * constructs differ in NOTHING ELSE — stamped with the row (SR-8/D67).
 *
 * ONE PORT AND NOT SIX, because a second one would be a second place the
 * `<`-tail split is decided; and that split is exactly how D65's `built`
 * column moves in two waves rather than one. At [M6.6.2] wave B+C the port
 * ACCEPTS the three lookahead tails and DECLINES the three `<` tails at
 * `WANT_RESULT` (the "gate open, port missing" refusal
 * `pcrec_construct_built_status` reads), so three rows read `built` and three
 * read `unbuilt`; wave D deletes the decline when the back-step seam entry
 * lands. See the file's header for what wave D changes and what it does not.
 *
 * IT ALSO OWNS §2.7's `\K` CHECK — an `A_KRESET` anywhere in a lookaround
 * body is a parse-time refusal, recursively through nested groups and nested
 * lookarounds, matching libpcre2's default (err 199). */
ExtResult pcrec_laport_group(Ctx *cx, const RegRow *rw, ExtWant want,
                             size_t at, size_t from);

/* [UCP] module `ucp`'s verb ports (src/parse/mod_ucp.c): `(*UTF)`/`(*UTF8)`
 * accepted as a restatement under a Unicode encoding and refused by the row's
 * own sentence otherwise. */
ExtResult pcrec_ucpport_utf(Ctx *cx, const RegRow *rw, ExtWant want,
                            size_t at, size_t from);
ExtResult pcrec_ucpport_ucp(Ctx *cx, const RegRow *rw, ExtWant want,
                            size_t at, size_t from);
/* [UCP] the composed UCP sets the definitions table's DEFK_SET entries name,
 * and their one producer: `pcrec_setdef_build` builds a set clamped to the
 * encoding's universe; `pcrec_setdef_class` returns its A_CLASS. */
extern const PcrecSetDef pcrec_ucp_set_digit, pcrec_ucp_set_space,
    pcrec_ucp_set_pspace, pcrec_ucp_set_word, pcrec_ucp_set_alpha,
    pcrec_ucp_set_alnum, pcrec_ucp_set_lower, pcrec_ucp_set_upper,
    pcrec_ucp_set_cntrl, pcrec_ucp_set_blank, pcrec_ucp_set_xdigit,
    pcrec_ucp_set_punct, pcrec_ucp_set_graph, pcrec_ucp_set_print,
    pcrec_ucp_set_hspace, pcrec_ucp_set_vspace;
void pcrec_setdef_build(Ctx *cx, const PcrecSetDef *d, PcrecCpSet *s);
Ast *pcrec_setdef_class(Ctx *cx, const PcrecSetDef *d, bool negate);
/* [UCP] the POSIX row's per-NAME resolution: the first applicable entry
 * whose `operand` is `name` (definitions.c). */
const RegDef *pcrec_def_resolve_operand(const Ctx *cx, const RegRow *rw,
                                        const char *name, size_t len);

/* [DD-14.LB] MODULE `lookaround`'s HALF OF THE DEFERRED WIDTH RE-CHECK — the
 * §2.5 fixed-width rule, asked a SECOND TIME, at a second TIMING.
 *
 * THE RULE STAYS IN THE MODULE AND THE TIMING LIVES IN THE PASS:
 * `pcrec_postresolve` knows WHEN the group table exists; this module's
 * implementation owns the rest (the pending lookbehinds' collection and
 * ascending ORDER, the judging walk, the refusal sentences), in one driver
 * both timings call. A pass that inlined the rule would be a SECOND
 * derivation of the rule for the hook's to disagree with — the failure
 * `u.look.widths` is stored to prevent one level down.
 *
 * `_pending` answers "is this lookbehind not yet JUDGED": true exactly for
 * an `A_LOOK` that is a lookbehind whose `widths` is still NULL. A refusal
 * at either timing renders with the hook's own wording, BYTE FOR BYTE (the
 * doorway epilogue `pcrec_ext_finish` is itself `pcrec_ctx_fail(cx, at, "%s",
 * msg)`, so the two paths render identically by construction and not by
 * transcription). */
bool pcrec_lookaround_width_pending(const Ast *a);
/* [VLOOKBEHIND] stage 2 THE JUDGING WALK's postresolve entry
 * (vlookbehind.md §6.2.2): judges every lookbehind still pending in the
 * final tree `root`, in ASCENDING `u.look.at`, with the group table — each
 * walked in libpcre2's written order, meeting and judging the lookbehinds on
 * the way — and fills each `u.look.widths`, or refuses (`pcrec_ctx_fail`)
 * at the offset of the INNERMOST lookbehind being walked. It is the parse
 * hook's own pending driver run at the later timing (r146 STRUCTURE-6), and
 * a no-op that allocates nothing when nothing is pending. */
void pcrec_lookaround_judge_pending(Ctx *cx, Ast *root);
/* Does `root`'s tree hold a lookbehind still pending (one
 * `pcrec_lookaround_judge_pending` would judge)? O(N); the describe route's
 * early-stop ask (compile_driver). */
bool pcrec_lookaround_any_pending(const Ast *root);

/* K123: splits a lookbehind body into its `nbr` TOP-LEVEL branches, written
 * order, into `out[0..nbr-1]`. `nbr` (the parse's `AltInfo.nbr`, stored as
 * `u.look.nbranch`) is AUTHORITATIVE: exactly `nbr - 1` `A_ALT` spine nodes
 * are peeled and whatever is left is the first branch, which may itself be
 * an `A_ALT` — a non-capturing or scoped group `(?<=(?:ab|cd))x` parses to
 * a bare alternation, indistinguishable by kind from the spine. The one home
 * of the split: the width rule and `vm_look_behind` both read it. */
void pcrec_lookbehind_branches(Ctx *cx, const Ast *body, int nbr,
                               const Ast **out);

/* [M6.5.2] src/parse/mod_named_groups.c — THE GROUP-NAME GRAMMAR, one home.
 *
 * Scans a subpattern name at `p[i..n)`: a leading ASCII letter or `_`, then
 * letters, digits and `_`, at most PCREC_MAX_GROUP_NAME bytes. Returns the
 * length (0 on a name that does not start), and sets `*why` to a
 * pcrec-authored diagnostic when the scan fails.
 *
 * IT IS SHARED BECAUSE IT IS ONE PCRE2 FACT WITH FOUR READERS. The declaring
 * port owns it, and module `backrefs`' three by-name reference spellings
 * (`\k<n>` `\k'n'` `\k{n}`, `\g{n}`, `(?P=n)`) must agree with it EXACTLY —
 * a reference whose name grammar is narrower than the declaration's cannot
 * name a group that exists, and one that is wider accepts a spelling PCRE2
 * refuses. That is the drift `pcrec_is_bare_anchor` was made one function for,
 * one construct later. */
size_t pcrec_group_name_scan(Ctx *cx, const char *p, size_t n, size_t i,
                             const char **why);

/* The group-name CHARACTER rule both name grammars read (the scan above and
 * the subst template's, src/parse/subst_template.c): 1 if code point `cp`
 * is a name character (`first`: in the leading position), 0 if not, -1 when
 * the unicode-props table it reads is missing. Ctx-free, so the template
 * parser (no Ctx) reads the same rule. */
int pcrec_group_name_cp(unsigned cp, bool first);

/* [M6.5.2] src/parse/mod_backrefs.c — module `backrefs`, the four producing
 * ports and the end-of-parse resolution pass. Design:
 * docs/design/backrefs_design.md, panel-approved at R32.
 *
 * FOUR PORTS, ONE NODE KIND. `pcrec_brport_digit` is the ten digit rows'
 * atom-position producer and owns PCRE2's octal disambiguation (§5) — it is
 * the ONLY one that can produce something OTHER than an `A_BREF`, because
 * rules 1 and 3 make `\0` and a re-read multi-digit run an ordinary character.
 * The other three are pure reference producers. Every one of them RECORDS a
 * pending reference rather than resolving it (see `PendingRef`). */
ExtResult pcrec_brport_digit(Ctx *cx, const RegRow *rw, ExtWant want,
                             size_t at, size_t from);
ExtResult pcrec_brport_g(Ctx *cx, const RegRow *rw, ExtWant want,
                         size_t at, size_t from);
ExtResult pcrec_brport_k(Ctx *cx, const RegRow *rw, ExtWant want,
                         size_t at, size_t from);
ExtResult pcrec_brport_pname(Ctx *cx, const RegRow *rw, ExtWant want,
                             size_t at, size_t from);

/* [DD-14 wave B+C] src/parse/mod_recursion.c — module `recursion`, the three
 * SUBROUTINE-CALL ports at the `(?` doorway. Design:
 * docs/design/subroutines_design.md §4.2's port table.
 *
 *   pcrec_rcport_num   `(?1)`..`(?9)` and their multi-digit continuations,
 *                      `(?0)`, `(?R)` — and §2.4a's LEADING-ZERO rule, which
 *                      is why this port re-reads the whole digit run from the
 *                      selector byte instead of trusting `rw->sel`.
 *   pcrec_rcport_rel   `(?+N)`, `(?-N)`, with the leading-zero and
 *                      relative-zero rules.
 *   pcrec_rcport_name  `(?&name)`, `(?P>name)`.
 *
 * The FOURTH doorway of §4.2's table — `\g<...>` / `\g'...'` — had no port
 * through wave B+C: those two rows carried `NO_PORT` and refused through
 * ext.c's ENABLED-BUT-UNBUILT epilogue, which is what kept their D65 `built`
 * column honest until wave D. mod_recursion.c's closing note records why the
 * brief's "one decline branch in pcrec_brport_g" turned out to be unreachable
 * code, and what wave D wired instead: both rows' `aport` now points at
 * `pcrec_brport_g` itself (src/parse/mod_backrefs.c), which gained `<`/`'`
 * arms that call back into `pcrec_call_node`/`pcrec_call_by_name` below. */
ExtResult pcrec_rcport_num(Ctx *cx, const RegRow *rw, ExtWant want,
                           size_t at, size_t from);
ExtResult pcrec_rcport_rel(Ctx *cx, const RegRow *rw, ExtWant want,
                           size_t at, size_t from);
/*   pcrec_rcport_define  `(?(DEFINE)...)` — D71 item 4. NOT a call: it is the
 *                        DEFINITION half, lowered as the `{0}`-callee shape
 *                        (an `A_REP` with rmin == rmax == 0 over the body,
 *                        the node `(?:BODY){0}` already produces) plus
 *                        the DEFINITION-ONLY mark `u.rep.defonly`, which
 *                        only the lookbehind length rule reads ([VLOOKBEHIND]
 *                        stage 2); no emitting pass reads it. Its row
 *                        is tailed `DEFINE)` on the `(?(` doorway and is the
 *                        one row in this module that is NOT VM_ONLY — see
 *                        the port's own header for the measurement. */
ExtResult pcrec_rcport_define(Ctx *cx, const RegRow *rw, ExtWant want,
                              size_t at, size_t from);
ExtResult pcrec_rcport_name(Ctx *cx, const RegRow *rw, ExtWant want,
                            size_t at, size_t from);
/* [DD-14 wave D] Exported so `pcrec_brport_g`'s `<`/`'` arms (module
 * `backrefs`, the shared `\g` doorway, P3) build a PEND_CALL through this
 * file's own root/queue rule and FIRST-DECLARATION name rule instead of a
 * second copy of either. See mod_recursion.c's closing note. */
Ast *pcrec_call_node(Ctx *cx, const RegRow *rw, size_t at, bool is_relative,
                     int number, const char *name, const char *what);
ExtResult pcrec_call_by_name(Ctx *cx, const RegRow *rw, ExtWant want,
                             size_t at, const char *body, size_t blen,
                             size_t end, const char *what);

/* THE END-OF-PARSE PASS (§5.3), called from `pcrec_parse_info` and nowhere
 * else. Two jobs, in this order:
 *
 *   1. RESOLVE every pending reference against the final group count and the
 *      complete set of name declarations, filling each `A_BREF`'s `refs`
 *      array; a reference to a group that does not exist raises pcrec's own
 *      error-115-class diagnostic at the recorded offset.
 *   2. Under `--no-captures` ONLY, DELETE the `A_CAP` wrapper of every group
 *      no reference names, and return the possibly-new root.
 *
 * WHY (2) IS A DELETION AND NOT A CONSTRUCTION. Under `--no-captures` the
 * pre-[M6.5] parser built no `A_CAP` at all (`parse.c`'s capturing-`(` hook),
 * so a backreference had nothing to read — measured by R32 E6, which is why
 * §6.3 rules that a REFERENCED group keeps its internal slots and reports
 * none. Deciding at the `(` which groups will be referenced needs a lexical
 * pre-scan the project ruled out (`Ctx.ncap`'s comment: "the pre-scan is
 * dead"), and a forward reference makes the question unanswerable there in
 * principle. So the parser now builds the wrapper for every numbered group and
 * this pass removes the ones nothing reads. For a pattern with NO
 * backreference that deletes ALL of them, so the tree — and therefore the
 * emitted C — is what it has always been, BY CONSTRUCTION rather than by
 * inspection. That identity is what `tests/codegen/run_backref_identity.sh`
 * gates, `--no-captures` arm included. */
Ast *pcrec_bref_resolve(Ctx *cx, Ast *root);

/* Does this tree carry a backreference? Read by src/opt/select_engine.c, which
 * forces `EngineFit.prefilter` OFF for such a pattern (§7.1): the
 * backref-ERASED approximation a prefilter DFA would be built from is not a
 * sound superset once the referenced group holds an assertion or an
 * atomic/possessive operator, and even where it IS a superset its leftmost
 * SPAN differs from the true one on a large fraction of subjects — measured,
 * §7.2 — so the exact anchored window `engine_m4.md` §6.1's hybrid needs
 * cannot be had. Also read by module `lookaround`'s parse hook
 * ([VLOOKBEHIND] stage 2, vlookbehind.md §6.2.2): an outermost lookbehind
 * whose body holds a backreference (or a call) is DEFERRED to postresolve,
 * where the group table exists. src/opt/atomic.c, beside the other two
 * tree predicates. */
bool pcrec_has_bref(const Ast *a);

/* THE MARKED SET (§3.2.4): `mark[g]` becomes true for every group number some
 * `A_BREF` in this tree can resolve to — the UNION of every node's `refs`,
 * which for a by-name reference over a duplicated name is EVERY member of the
 * run and not merely the member a given match resolves to (R32 re-check E13:
 * §8.3's chain reads them all at match time, so an unmarked member would be
 * read under write-on-traverse and re-admit E1 through it).
 *
 * A marked group is the one that pays for publish-at-close — a third slot and
 * a third trailed write per traverse — and an unmarked one emits exactly the
 * two writes it always did. `mark` has `ncap + 1` entries and the caller
 * zeroes it. src/opt/atomic.c. */
void pcrec_bref_mark(Arena *ar, const Ast *a, bool *mark, int nmark);

/* [DD-14] Does this tree carry a SUBROUTINE CALL? `pcrec_has_bref`'s sibling,
 * in the same file and for the same reason (subroutines_design.md §4.3).
 *
 * IT DOES NOT FOLLOW `Ast.u.call.body` — design §4.4's rule for every
 * whole-tree predicate: the callee is visited at its own lexical position
 * anyway, and following the back edge would not terminate on `(a(?1))`.
 *
 * NO CALL SITE IN THIS WAVE. Its consumer is wave E's one line in
 * src/opt/select_engine.c, which forces `EngineFit.prefilter` OFF for a
 * call-bearing pattern (design §8.2: erasure is NOT a superset here, and §8.3
 * measured 21x-350x for the alternative). Declared and defined now because
 * wave A2 is the wave that owns the tree predicates; wired when there is a
 * producer that can make it answer anything but false. */
bool pcrec_has_call(const Ast *a);
/* [DD-14 wave G] `pcrec_has_call`'s narrowing: is there a call that is still a
 * JUMP? Reads `u.call.link`, so it is meaningful only AFTER
 * `pcrec_callgraph_build` — a SPLICED call has an exact finite lowering and is
 * neither structurally VM-only (§8.1) nor a bar to the prefilter (§8.2/§8.3);
 * a LINKED one is both. See src/opt/atomic.c for the full argument. */
bool pcrec_has_linked_call(const Ast *a);
/* [DD-14 wave G] Can any emitted code WRITE a capture slot? `A_REP{0,0}` emits
 * nothing and a subroutine call is capture-transparent (design §3.1), so a
 * group reached only through those can never leave a visible capture — it is
 * still COUNTED and still reported UNSET, exactly as PCRE2 reports it, but it
 * does not need the capture-recording engine. The whole-subtree form's one
 * reader is src/opt/callout.c (a lookaround body's liveness); the pattern's
 * answer is the kind mask's `live_capture` bit, derived from the
 * `group_offsets` fact (src/facts/groups.c) over the SAME per-node arms
 * (`pcrec_live_arm`); src/opt/atomic.c has the argument. */
bool pcrec_has_live_capture(const Ast *a);
/* What one node contributes to the liveness walk above (fixcap_design.md
 * section 2.3): `GROUP` an `A_CAP` (live where reached); `DELIVERS` a
 * delivering call (its `deliver` slots are live); `PRUNE` an `A_REP{0,0}`
 * (nothing below emits code); `BODY` descend `l`; `SPINE` an `A_CAT`/`A_ALT`
 * spine, every element; `OPERANDS` an `A_BOOL`: `l` and every filter;
 * `NONE` a leaf or a capture-transparent call. The
 * per-node arms both walkers share (`pcrec_has_live_capture`, the
 * `group_offsets` fact), so the fact's `dead` and the walk cannot disagree. */
typedef enum {
    PCREC_LIVE_NONE,
    PCREC_LIVE_GROUP,
    PCREC_LIVE_DELIVERS,
    PCREC_LIVE_PRUNE,
    PCREC_LIVE_BODY,
    PCREC_LIVE_SPINE,
    PCREC_LIVE_OPERANDS
} PcrecLiveArm;
PcrecLiveArm pcrec_live_arm(const Ast *a);

/* [DD-14 wave B+C] THE CALL GRAPH (src/opt/callgraph.c). Opaque and
 * arena-owned; `cx->callgraph` is NULL for a call-free pattern, which is what
 * keeps such a pattern's compile byte-identical to what it was before this
 * module.
 *
 * WHERE IT RUNS IS LOAD-BEARING, NOT CONVENIENT. It must run AFTER every pass
 * that REBUILDS a node — `pcrec_altcls` (which allocates a fresh `A_CAP` over
 * a merged class) and `pcrec_discharge_atomic` (which splices an `A_ATOMIC`
 * out) — because it is the only writer of `Ast.u.call.body`, and a `.body`
 * captured before those passes names a subtree that is no longer in the tree.
 * Under `CALL_LINKAGE` that would emit the callee REGION from the stale
 * subtree and the LEXICAL occurrence from the new one: two programs for one
 * group, with §4.4c's slot indices and §5.3's `W` computed over whichever was
 * handed over. Wave A2 found the hazard (commit 513de65); the file's own
 * header carries the full argument and the two witnesses. It must equally run
 * BEFORE emission, since the emitter reads `.body`, `link` and `minw`.
 *
 * WHAT IT DOES, for a pattern with a call: binds `.body` for every call from
 * the FINAL tree; sets `link = CALL_LINKAGE` on every node (§6.3 — the
 * arena's `CALL_SPLICE` is the wrong default in the unsound direction, a
 * spliced recursive call being an infinite emitter); decides splice/link;
 * and fills the two OPAQUE columns with ONE loop (`cg_loop`): §4.4b's `minw`
 * and [DD-14.LB]'s `cwmax` (characters), its MIRROR IN EVERY SENSE
 * INCLUDING THE ONE THAT MATTERS (it descends from `PCREC_W_UNBOUNDED` where
 * `minw` descends from `PCREC_MINW_MAX`, because over-estimating is
 * `pcrec_cwmax`'s free direction and under-estimating is its miscompile),
 * each published onto the `A_CALL` sites. And ([VLOOKBEHIND] stage 2) it
 * builds THE GROUP TABLE (`cx->grouptab`) for a pattern with a call OR a
 * deferred lookbehind, with the FOLLOWED column (`lo`/`hi`/`hs`, references
 * and calls as edges, the same loop saturating its cycles) when a
 * lookbehind waits for it. A pattern with neither a call nor a deferred
 * lookbehind returns after one scan, `cx->callgraph` and `cx->grouptab`
 * NULL; a call-free one with a deferred lookbehind gets the table and no
 * graph. The `cwmin` fixpoint is retired (its reader reads the table's
 * `lo`).
 *
 * IT ASKS NO MODULE'S QUESTION. Wave B+C's draft re-asked module
 * `lookaround`'s §2.7 `\K` refusal here, and MEASUREMENT deleted the check
 * (PCRE2's `\K` rule is LEXICAL — see this file's own standing note, and
 * `tests/recursion/kreset.rxt`). The graph-needing checks that DID survive
 * live in `pcrec_postresolve` below, which is a separate pass so that
 * "build the graph" and "enforce somebody's rule with it" stay separate
 * jobs. */
void pcrec_callgraph_build(Ctx *cx, Ast *root);

/* [DD-14.LB] THE POST-RESOLUTION CHECKS — src/opt/postresolve.c. The pass for
 * every rule that (a) must refuse a pattern AT A PATTERN OFFSET and (b) cannot
 * be decided until the call graph exists.
 *
 * IT IS A GENERAL MECHANISM WITH ONE CUSTOMER TODAY (module `lookaround`'s
 * lookbehind judging), not a fold of that customer. The shape it generalises is a TIMING gap, and the gap is
 * structural rather than incidental: a module's parse hook is the only place
 * in this compiler that holds a pattern offset, and `Ast` carries no position
 * of any kind (PARSE-1), so a rule that needs the graph has nowhere to raise
 * its diagnostic from — unless the hook RECORDS the offset on the node and a
 * later pass reads it back. Every future rule of that shape (§6.3's splice
 * eligibility, a variable-length lookbehind follow-on, a call inside a
 * construct some module has not met yet) is the same three moves, so the
 * pass owns the TIMING and each module owns its own RULE (module
 * `lookaround`'s includes the collection and the order, in one driver its
 * parse hook calls too).
 *
 * ORDER IS PART OF THE CONTRACT: the recorded constructs are judged in
 * ASCENDING PATTERN OFFSET, so a pattern with two offending lookbehinds
 * refuses at the FIRST, which is what the parse hook would have done and what
 * every other diagnostic in this compiler does; a lookbehind the walk of an
 * earlier one MEETS is judged inside that ascending step (vlookbehind.md
 * §6.2.2). A visit order would have reported whichever the tree spine
 * reached first, which for a left-nested `A_CAT` is the LAST one written.
 *
 * IT RUNS AFTER `pcrec_callgraph_build` AND BEFORE THE MACHINE BUILDS, and it
 * is a NO-OP for a pattern that recorded nothing — no lookbehind waiting
 * for the group table (one visit, no allocation) — which is what keeps such
 * a pattern's compile byte-identical to what it was before this pass
 * existed. It is NOT a no-op for every call-free pattern: `(a)(?<=\1)x`
 * records a lookbehind and is judged here with the group table. */
void pcrec_postresolve(Ctx *cx, Ast *root);

/* [M5.0] THE ENCODING LOWERING (src/opt/lower_enc.c) — the AST→AST rewrite that
 * turns CODE-POINT classes into a tree the byte tier can express. Its position
 * in `compile.c`'s pass chain is derived from three ordering constraints and
 * is a REVIEWABLE FACT rather than an implementation detail
 * (docs/design/utf8_design.md §2.1.2, §13 obligation 4); the file's header
 * carries the derivation and the call site restates which constraints it
 * satisfies. Returns the (possibly new) root, which `compile.c` PUBLISHES. */
Ast *pcrec_lower_enc(Ctx *cx, Ast *root);
/* K260: an internal error where a byte tree that equal wide classes share was
 * written to after the lowering built it. Asked at the end of an attempt. */
void pcrec_lower_shared_check(Ctx *cx);
/* [M5.0 stage 2] Decode ONE pattern character at byte offset `at`, per the
 * compile's encoding; `*len` gets its byte length (>= 1). Under `byte` this
 * is the byte itself; under `utf8` a full decode that `pcrec_ctx_fail`s on
 * ill-formed pattern text (truncation, bad lead, overlong, surrogate,
 * above U+10FFFF). Lives in lower_enc.c — the one place that knows how an
 * encoding spells a character — and is the parser's literal reader for any
 * byte >= 0x80 (utf8_design.md §2.7). */
unsigned pcrec_pat_char(Ctx *cx, size_t at, int *len);
/* [RUN-POS-SET] The canonical split of a code-point set into the compile
 * encoding's boxes (byte-range sequences, ascending, before any merge): the
 * lowering's own splitter, for the VM island's set reading
 * (src/opt/lower_enc.c). `*nb` gets the box count. */
Ast **pcrec_lower_boxes(Ctx *cx, const PcrecCpRange *iv, int n, int *nb);

/* The graph's readers, for `src/gen/emit_vm.c`, which owns the one fixpoint
 * the emitter runs — `W`'s (a set of SLOT INDICES, which exist nowhere but
 * the emitter's own layout). Targets are ASCENDING and `0` means THE ROOT. */
int         pcrec_callgraph_ntargets(const struct CallGraph *cg);
int         pcrec_callgraph_target(const struct CallGraph *cg, int i);
const Ast  *pcrec_callgraph_body(const struct CallGraph *cg, int i);
int         pcrec_callgraph_index(const struct CallGraph *cg, int target);
/* Is target `i` in a cycle (§6.3's splice eligibility, §4.4b's cycle test)? */
bool        pcrec_callgraph_cyclic(const struct CallGraph *cg, int i);
/* Are distinct targets `i` and `j` in one cycle? They then reach the same
 * set. One cycle's targets are consecutive in the order below. */
bool        pcrec_callgraph_same_cycle(const struct CallGraph *cg, int i, int j);
/* The targets of `i`'s cycle, `i` among them, and their count; `i` alone when
 * it is in none. */
const int  *pcrec_callgraph_cycle(const struct CallGraph *cg, int i, int *n);
/* The k-th target in callees-first order, a target's largest callee last
 * (cycles in any order inside). */
int         pcrec_callgraph_order(const struct CallGraph *cg, int k);
/* Target `i`'s distinct direct callees, ascending, and their count. There is
 * no "i reaches j" table (it was targets squared, K151): a reader that needs
 * everything `i` reaches walks these rows from `i`. */
const int  *pcrec_callgraph_callees(const struct CallGraph *cg, int i, int *n);
/* [DD-14 wave G] Does every call site naming target `i` SPLICE (design §6.3)?
 * The per-node answer is `Ast.u.call.link`; this is the same fact addressed by
 * region index, which is what the emitter needs to decide whether to emit a
 * SHARED REGION for `i` at all — a target with no linked site has no region,
 * no entry label, no exit label and no second `goto *`. */
bool        pcrec_callgraph_spliced(const struct CallGraph *cg, int i);
/* [VLOOKBEHIND] stage 2: the group table's accessor (`Ctx.grouptab`, NULL
 * when the pattern has neither a call nor a deferred lookbehind) and its
 * region-root lookup by group number (the `A_CAP`; the tree for 0; NULL for a
 * group with no region). The parse layer's judging walk reads the table
 * through these and the lookbehind entries' parameter, never its layout.
 * (K127's `pcrec_callgraph_lookbehind_recurses` retired into that walk.) */
const PcrecGroupTab *pcrec_group_table(const Ctx *cx);
const Ast  *pcrec_group_root(const PcrecGroupTab *tab, int g);
/* The table's highest group number (0 for a NULL table): the size of a
 * per-group array a reader keys by group number (r146 STRUCTURE-8). */
int         pcrec_group_count(const PcrecGroupTab *tab);

/* src/parse/mod_uprops.c — module `unicode-props` (MOD-0.6 phase 2). No
 * producer: `\p`/`\P` always REFUSE, but with a REFINED, load-bearing-offset
 * split between "malformed shape" and "well-formed, unrecognised name" —
 * see the file's own header for the full account, docs/design/design_notes_mod06.md
 * for the design, and D33 §9's obligation this discharges (an EXT_* outcome
 * exists here only in the sense that the refusal text/offset changed;
 * SCALAR/MEMBERS/NODE remain unreachable for this module until a producer
 * lands, exactly as MOD-0.3b's own comment on ExtWhat describes). */
/* The `\p`/`\P` rows' `recognise` field — a MARKER, not the check itself
 * (mirrors pcrec_registry_option_run_recognise): both rows are alone in
 * their bucket, so this always answers true, identically to the tail-less
 * default. Its only purpose is POINTER IDENTITY: ext.c keys off
 * `r->recognise == pcrec_registry_uprops_recognise` to hand off to
 * pcrec_modport_uprops instead of the generic RD_MODULE fallback text. */
bool pcrec_registry_uprops_recognise(const char *at, size_t avail,
                                     const char *tail);
/* The \p/\P body scanner AND, since [M5.0] stage 3, its PRODUCER (see
 * mod_uprops.c's header for the algorithm, the tables and their measured
 * basis). Called DIRECTLY from pcrec_ext_escape — not through
 * r->aport/r->cport, which stay NO_PORT on both rows — keyed on the
 * recogniser marker above.
 *
 * IT IS THE ONE FUNCTION IN THIS HEADER THAT IS NOT AN `ExtPortFn`, and stage
 * 3 is where that stopped being an accident. The port block ext.c runs below
 * the marker fires only at post-gate WANT_RESULT, and this function must also
 * answer at WANT_VERDICT, must answer for a MALFORMED body at any level, and
 * must answer differently at the two POSITIONS — so wiring it as a port would
 * leave three of its four jobs on a second path. `in_class` is the parameter a
 * port could not have carried: it selects EXT_MEMBERS over EXT_NODE, exactly
 * as ext.c's own PORT_SET branch does for the byte-set rows. */
ExtResult pcrec_modport_uprops(Ctx *cx, const RegRow *rw, ExtWant want,
                               bool in_class, size_t at, size_t from);

/* THE UNICODE PROPERTY TABLES are `src/parse/ucd_tables.h`'s interface
 * (`pcrec_ucd_find`, `_contains`, `_row_*`, `_unicode_version`); that module
 * alone knows how they are stored. */

/* ---- doorway 3's NAME tables (Q1) --------------------------------------
 *
 * The other three doorways are decided by a BYTE and a RegRow can carry the
 * whole answer. `(*` is decided by a NAME, and until Q1 pcrec had no name
 * table at all: one catch-all row answered "requires module 'verbs'" for every
 * name, including names PCRE2 does not have. That was a live over-promise —
 * `(*NOTAVERB)` was told a module would implement it — and it made an external
 * name differential impossible, because pcrec's answer did not depend on the
 * name. See docs/dev/decisions.md D25.
 *
 * THESE ARE NOT RegRows, deliberately. A RegRow names a module, a feature bit,
 * an engine mask and a diagnostic template; fifty verb rows would repeat one
 * module fifty times and carry fifty hand-written notes nobody has measured —
 * the fiction SR-1 refused to write. A VerbName answers exactly one question,
 * "does PCRE2 have this name and in which forms", and EVERY BIT OF IT IS
 * VERIFIED against libpcre2 by tests/registry/pcre2_check.c (PC-3). Nothing
 * here is asserted; it is all recorded measurement.
 *
 * PCRE2 keeps TWO tables and picks between them by the CASE of the name's
 * first byte, with a different "not recognized" error for each. Measured
 * against libpcre2 10.46 with options = 0 (no PCRE2_UTF, no PCRE2_UCP):
 * `(*accept)` is error 195 and `(*Accept)` is error 160. */
enum {
    VF_BARE     = 1u << 0,  /* (*NAME)                                       */
    VF_ARG      = 1u << 1,  /* (*NAME:arg) with a non-empty arg              */
    VF_EMPTYARG = 1u << 2,  /* (*NAME:)                                      */
    VF_EQNUM    = 1u << 3,  /* (*NAME=digits), at least one digit            */

    /* The argument is a SUBPATTERN, not a name run, so the doorway does not
       require a `)` to be present: `(*pla:x` is PCRE2 error 114 "missing
       closing parenthesis" (the name WAS recognised) while `(*ACCEPT:x` is
       error 160 (it was not). One bit, two measured behaviours. */
    VF_GROUPARG = 1u << 4,

    /* Valid only at the very start of the pattern: `a(*CR)` is error 160.
       PCRE2 allows a RUN of these (`(*UTF)(*CR)` compiles); pcrec's rule is
       offset 0 exactly — see pcrec_ext_verb for why that is currently
       equivalent and what would change it. */
    VF_ATSTART  = 1u << 5
};

typedef struct {
    const char *name;      /* exact, case-sensitive                          */
    unsigned    forms;     /* VF_* mask: the forms libpcre2 ACCEPTS          */

    /* A form outside `forms` normally produces the table's generic "not
       recognized" message, because that is what PCRE2 produces. `(*MARK)` and
       `(*MARK:)` are the measured exception (error 166), so the row carries
       its own message and the mask of forms it applies to. Both NULL/0 for
       every other name. */
    unsigned    own_forms;
    const char *own_msg;

    /* ROADMAP_NONE = inherit the RK_VERB row's value (PLANNED — module
     * `verbs`). Set explicitly on the names the compliance survey marks
     * OUT-OF-SCOPE; disposition is a PER-NAME fact because RK_VERB is one
     * row for ~50 names spanning both values (design §17.2, R14/C2-F5:
     * `(*COMMIT)` is NEVER while `(*pla:...)` is a lookaround in verb
     * spelling). */
    Roadmap     roadmap;

    /* Meaningful only through the RK_VERB row's QF_FORM (see QuantFact). */
    QuantVerb   quant;
} VerbName;

typedef struct {
    const char     *unknown_msg;  /* PCRE2's wording for a name not in `rows` */
    const VerbName *rows;
    size_t          n;
} VerbTable;

/* Defined in src/parse/mod_verbs.c since MOD-0.4 (the migration test), moved
 * WITH the verb_upper/verb_lower/verb_tables data and their measurement
 * provenance comments — was src/parse/registry.c until this move. */

/* The table PCRE2 would consult for a name whose first byte is `first`. Never
 * NULL: every byte selects one of the two. */
const VerbTable *pcrec_registry_verb_table(int first);
/* Exact lookup within that table, or NULL. */
const VerbName  *pcrec_registry_verb_find(const VerbTable *t,
                                          const char *name, size_t len);
/* Iteration for tests and for --list-verbs; `which` is 0 (the upper table) or
 * 1 (the lower one), matching the order docs and dumps present them in. */
const VerbTable *pcrec_registry_verb_tables(int which);
/* [M6.6.2 wave F] THE NAME's OWN ROW, or NULL when the name has none — which
 * is every verb except the twelve `(*` alpha lookaround spellings, and NULL
 * is what makes the `(*` doorway row the default (design §8.2's "everything
 * else inherits").
 *
 * DESIGN §8.2 ASKED FOR AN OPTIONAL MODULE/FEATURE PAIR ON THE VerbName; this
 * is that recommendation in the form ASK 3's own ruling made available. Frank
 * ruled YES to a REGISTRY ROW for each of the twelve, and a row already
 * carries the module and the feature AS A CHECKED PAIR (registry.c's `M_*`
 * macros exist so a row cannot print one module while carrying another
 * module's bit). Copying that pair onto the VerbName as well would be a
 * second home for it (D24) needing a mechanism to keep the two equal, so the
 * name resolves to the ROW instead — which is strictly more than the pair,
 * since the row also carries the port, the syntax, the engines mask and the
 * roadmap the doorway now reads. Defined in registry.c beside the rows,
 * because it reads `tail` AS A NAME and only those rows license that reading. */
const RegRow *pcrec_registry_verb_name_row(const char *name, size_t len);

/* The POSIX class-bracket NAME table, for RF_CLASS_NAMED rows — a THIRD
 * schema beside RegRow and VerbName, on D25's reasoning: a POSIX name answers
 * "does PCRE2 have this name" plus, since MOD-0.3a, WHOSE construct it is —
 * because two of the sixteen are not character classes at all. `[[:<:]]` and
 * `[[:>:]]` are zero-width word-boundary assertions, so their honest module
 * is `assertions` (the module `\b`'s own row carries), not the doorway's
 * `classes`; the split is data here, never a special case at a call site. */
typedef struct {
    const char *name;              /* case-sensitive; exactly one spelling */
    bool        whole_class_only;  /* legal ONLY as the class's entire content:
                                      `[[:<:]]` compiles, `[x[:<:]]`,
                                      `[^[:<:]]`, `[[:<:]a]` do not (R9/C3-4);
                                      also unnegatable — `[[:^<:]]` is err 130 */
    unsigned    feature;           /* FEAT_* of the module that will produce it */
    const char *module;            /* that module's name, for diagnostics */
} PosixName;

/* `name` may carry a leading `^` (`[[:^alpha:]]` is a real construct; a
 * whole-class-only name never negates). Returns true if PCRE2 has it;
 * `pcrec_registry_posix_unknown_msg` is what to say when not. */
bool        pcrec_registry_posix_known(const char *name, size_t len);
bool        pcrec_registry_posix_whole_class_only(const char *name, size_t len);
const char *pcrec_registry_posix_unknown_msg(void);
/* Exact lookup (no `^` handling — strip it first), or NULL. */
const PosixName *pcrec_registry_posix_find(const char *name, size_t len);
/* Iteration, for tests and --list-verbs' sibling checks. */
const PosixName *pcrec_registry_posix_names(size_t *n);

/* src/parse/ext.c — the four doorways out of the base grammar (SR-2). The
 * doorway VOCABULARY (ExtWhat / ExtWant / ExtResult and its contract doc)
 * moved above RegRow when MOD-0.3b embedded ports in rows — the dependency
 * inverted; the doorway FUNCTIONS stay here, except `pcrec_ext_verb` (MOD-0.4,
 * the migration test): it moved to src/parse/mod_verbs.c WITH the `(*`
 * doorway's VerbName tables and accessors, keeping this file's exact
 * signature — parse.c's call site did not change. See mod_verbs.c's header
 * for why the move needed no new port/recognise wiring. */

/* THE SHARED GATE and THE SHARED REFUSAL EPILOGUE MACRO, below, are the two
 * pieces of doorway machinery `pcrec_ext_verb` still needs after MOD-0.4's
 * move — promoted from `static`/file-local so mod_verbs.c can call/use them
 * too, with exactly one definition each (ext.c keeps the definitions; the
 * full rationale comments live there, not duplicated here). */
/* Demotes RESULT to VERDICT for a row whose module is not enabled, floors at
 * VERDICT. See ext.c's own comment on the definition for the full ASK-contract
 * rationale. `enabled_mask` is the CALLER's own resolved feature mask
 * ([REL-1.11] — `Ctx.enabled_features` for every real doorway call; a bare
 * `pcrec_enabled_mask()` read for the process-global query surfaces that
 * predate a compile-scoped mask, see enabled.c's own header). */
ExtWant pcrec_ext_gate(unsigned enabled_mask, const RegRow *r, ExtWant want);

/* A refusal's text, formatted at claim time into `cx`'s arena and cut at
 * `pcrec_error.msg`'s size, so it truncates exactly where pcrec_ctx_fail's own
 * format would. Every formatted `ExtResult.msg` comes from here (REFUSE and
 * the hand-built refusals alike); a constant text is assigned as is. */
const char *pcrec_ext_msgf(Ctx *cx, const char *fmt, ...)
    __attribute__((format(printf, 2, 3)));

/* Format a refusal at claim time and return it — relies on the enclosing
 * doorway naming its gated ask level `want` and its context `cx`, exactly as
 * ext.c's comment on REFUSE's original site documents. */
#define REFUSE(atpos, ...) do {                                              \
        ExtResult res_ = { .what = EXT_REFUSAL, .at = (atpos),               \
                           .msg = pcrec_ext_msgf(cx, __VA_ARGS__),           \
                           .answered_at = want };                            \
        return res_;                                                         \
    } while (0)
/* [L3-F5] the base grammar and seven parenthesized-construct doorways/modules
 * all raise this EXACT refusal, and that is by design: `pcrec_parse_body`
 * stops at a construct's terminator without consuming it, and the CALLER
 * consumes its own `)` and raises its own diagnostic because it alone knows
 * which construct is unterminated (parse.c's comment at its own site has the
 * full contract). What varies is WHO raises, never the wording — measured,
 * 2026-09-17 code review: eight sites carried the identical hand-typed
 * string. One #define stops them drifting; parse.c:1404's own contract
 * comment used to (wrongly) call this a two-message situation. */
#define PCREC_MISSING_CLOSE_PAREN_MSG "missing closing ) for group"
/* THE ENABLED-BUT-UNBUILT REFUSAL, promoted out of ext.c at [M6.6.2] when a
 * SECOND consumer arrived (src/parse/mod_lookaround.c's wave B+C tail
 * decline) — `pcrec_ext_gate`'s move at MOD-0.4, one construct later, and for
 * that move's reason: one definition rather than a second copy of the
 * sentence. The full rationale for the DIAGNOSTIC lives at ext.c's arm and is
 * deliberately not duplicated here.
 *
 * IT READS `r` FROM THE ENCLOSING SCOPE, exactly as `REFUSE` reads `want`, and
 * that convention is the price of both macros being macros: the includer must
 * name the dispatching `const RegRow *` `r`. `PCREC_UNBUILT_MARKER` is inside
 * the format on purpose — it is the substring `pcrec_construct_built_status`
 * keys on to recognise this shape from outside (D65), so a reword that lost it
 * would silently stop a construct being classified `unbuilt`. */
#define UNBUILT(pos, fmt, ...) \
    REFUSE((pos), "module '%s' " PCREC_UNBUILT_MARKER " " fmt \
           " is not implemented yet", r->module, ##__VA_ARGS__)
/* A row whose diag value does not belong to its kind is a registry defect,
 * not a pattern error — see REFUSE above; the wording is deliberately not a
 * "requires module" diagnostic since nothing a caller writes can produce it. */
#define BAD_ROW(at, what) \
    REFUSE((at), "internal error: malformed registry row for " what)

/* The ONE epilogue: renders a refusal via pcrec_ctx_fail (byte-identical to the
 * pre-epilogue diagnostics — same format results, same offsets), returns
 * normally on EXT_NOT_MINE. Every doorway call in parse.c is followed by
 * exactly this call. */
void pcrec_ext_finish(Ctx *cx, const ExtResult *r);

ExtResult pcrec_ext_escape(Ctx *cx, ExtWant want, int c, bool in_class,
                           size_t at);
ExtResult pcrec_ext_group(Ctx *cx, ExtWant want, int c2, size_t at);
ExtResult pcrec_ext_verb(Ctx *cx, ExtWant want, size_t at);
/* The one doorway that can DECLINE: `[` is an ordinary class member most of
 * the time, so EXT_NOT_MINE means "no construct here" and the caller carries
 * on with member parsing. (Its R5-era history — a bool return no path could
 * make true, then `void` — is resolved by the value contract: the decline is
 * IN the value now, and a future "consumed, carry on" outcome extends
 * ExtWhat where both call sites' walls force it to be handled.)
 *
 * `at_content_start` says the construct begins at the FIRST byte of the class's
 * content — no member before it and no `^`. It exists for `[[:<:]]` and
 * `[[:>:]]`, which libpcre2 recognises ONLY as a class's entire content
 * (R9/C3-4); every other POSIX name works in any position. */
ExtResult pcrec_ext_class_bracket(Ctx *cx, ExtWant want, int c2, size_t at,
                                  size_t from, bool at_class_open,
                                  bool at_content_start);

/* True when a `[X...X]` construct really opens at `from` with delimiter `c2` —
 * K4's scan as a predicate, for callers that must ASK rather than diagnose.
 * Used by the range-endpoint check: PCRE2 makes `[0-[:digit:]]` error 150, and
 * pcrec used to read the `[` as a literal and emit a matcher (R9/SPEC-FA).
 * Lives in scans.c since slice 9. */
bool pcrec_ext_class_pair_opens(Ctx *cx, int c2, size_t from);

/* src/parse/scans.c — the ALWAYS-LIVE extent scans (design §12; slice 9).
 * Pure over (pat, patlen) on purpose, named per check01's discovery
 * convention, and their TU must never link the enabled-set symbols below —
 * the linker is the check's oracle. */
bool   pcrec_class_delim_extent_scan(const char *pat, size_t patlen, int c2,
                                     size_t from, size_t *close_at);
/* True iff `at` points at a `{` whose body is quantifier-SHAPED by
 * try_quant's grammar (values unchecked — err-104/105 bodies are shaped).
 * Two load-bearing callers by design: try_quant's pre-test and the `\N{`
 * row's recogniser. See the scan's own comment. */
bool   pcrec_brace_quant_shape(const char *at, size_t avail);
size_t pcrec_verb_name_extent_scan(const char *pat, size_t patlen,
                                   size_t nstart);
/* [INLINE-C] 1b the `(?C` shape: true iff `at` (the byte after the `C`)
 * holds one of PCRE2's well-formed callout spellings through its `)`; on
 * true `*out` (may be NULL) carries the parts, offsets relative to `at`.
 * The two `(?C` rows' recognisers and module `callouts`' port share it. */
typedef struct {
    bool   string;    /* a delimited string; false: a number */
    int    num;       /* the number, 0..255 (`(?C)` is 0) */
    size_t str;       /* the string's first byte (after the opening delimiter) */
    size_t rawlen;    /* its length as written (doubled delimiters doubled) */
    char   close;     /* the closing delimiter */
    size_t end;       /* just past the closing `)` */
} PcrecCoScan;
bool   pcrec_callout_extent_scan(const char *at, size_t avail, PcrecCoScan *out);
/* [INLINE-C] stage 2 the string's decode (a doubled `close` is one byte) into
 * `dst` (n + 1 bytes); the decoded length; `*exact` (may be NULL) true when
 * nothing was undoubled. Both `(?C` string ports share it. */
size_t pcrec_callout_string_decode(const char *raw, size_t n, char close,
                                   char *dst, bool *exact);
/* [INLINE-C] stage 2 embedded code's always-live scans (inline_c.md §2.2;
 * scans.c): the code TAG shape `tag(,attr)*:` (the `:`'s offset, or 0), and
 * the tagged `(?C` row's recogniser for one language. */
size_t pcrec_code_tag_extent_scan(const char *s, size_t n, const char *tag);
bool   pcrec_code_tagged_recognise(const char *at, size_t avail,
                                   const char *tag);

/* src/parse/enabled.c — the enabled feature set (slice 9): one home,
 * process-wide, written once by the CLI's --features before any compile.
 *
 * [REL-1.11] (2026-09-21) `pcrec_options.features` PROMOTED a library
 * channel (D20's own "promote later if a caller wants one" — the row this
 * is), and D19 (thread-safety, docs/dev/decisions.md) is why the promotion
 * did NOT simply make `pcrec_compile` call `pcrec_enabled_set_spec` on
 * every call: that would make the global a per-call WRITE from every
 * concurrent `pcrec_compile`, exactly the TOCTOU hazard D19 exists to rule
 * out (one thread's install racing another's read mid-parse). Instead
 * `pcrec_feature_enabled`/`pcrec_ext_gate` take an EXPLICIT mask, never
 * read one implicitly, and `Ctx.enabled_features` (below) is
 * `compile_driver`'s own per-call, purely-local resolution of
 * `pcrec_options.features` via `pcrec_enabled_resolve_spec` — no global
 * write, so two concurrent `pcrec_compile()` calls with different
 * `--features` values cannot race. The global below is UNCHANGED and
 * stays the mechanism for its OTHER customers, none of which goes through
 * `pcrec_compile`: the CLI's own `--probe-ask`/`--count-groups`/
 * `--list-source`/`--explain` query surfaces (cli/main.c installs it once,
 * before mode dispatch, exactly as before) and `--list-syntax`'s
 * built-status probe (src/dump/syntax_dump.c's save/force/restore dance).
 * See docs/dev/lanes/libfeat_report.md for the full design note. */
bool     pcrec_feature_enabled(unsigned enabled_mask, unsigned featmask);
unsigned pcrec_enabled_mask(void);
int      pcrec_enabled_set_spec(const char *spec, char *err, size_t errsz);
/* The modules only their own name enables (RF_BY_NAME); "all" lacks them, so
 * a caller that forces every gate open adds this mask. */
unsigned pcrec_by_name_mask(void);
/* The first by-name module on which features list `spec` and the enabled set
 * `mask` disagree, or NULL; `*named` says that `spec` is the one naming it. A
 * member of `spec` that is no such module is skipped, an unknown name too. */
const char *pcrec_by_name_differs(const char *spec, unsigned mask, bool *named);
/* [REL-1.11] THE PURE RESOLVER: parses `spec` into a mask/label/rendered
 * module list with NO global write at all — `pcrec_enabled_set_spec`
 * above is now a two-line caller of this plus the global install, so
 * there is exactly one place the spec vocabulary (`all`/`none`/a D37
 * named set/a comma list) is parsed. `label_out`/`modules_out` are sized
 * by the caller (`pcrec_enabled_set_spec` and `compile_driver` both use
 * the global's own 24/512 — see enabled.c); on failure `err` gets the
 * SAME wording `pcrec_enabled_set_spec` gives (the CLI's `--features:`
 * prefix stays a caller-side concern, so its stderr text is unchanged). */
int pcrec_enabled_resolve_spec(const char *spec, unsigned *mask_out,
                                char *label_out, size_t label_sz,
                                char *modules_out, size_t modules_sz,
                                char *err, size_t errsz);
/* D37 (docs/dev/decisions.md): the currently-installed set's own NAME
 * ("std1", "all", "none", or "explicit" for a hand-written module list)
 * and its EXPANDED module list (comma-separated, rendered from the mask —
 * never NULL, "" when nothing is enabled). Filled by pcrec_enabled_set_spec
 * at spec-parse time; src/gen reads both at emission time to stamp the
 * artifact (D37's reproducibility promise). Returned strings point at
 * static storage — do not free. */
const char *pcrec_enabled_set_label(void);
const char *pcrec_enabled_set_modules(void);
/* D37's bare-default MAPPING POINT: the one place "no --features flag"
 * resolves to a named value from --features' own vocabulary. Stays "none"
 * through [STD1] phase A on purpose — see enabled.c's own comment on this
 * constant before changing it. */
extern const char *const pcrec_default_features;

/* ---- [DD-13b.W23.1] the `.rxt` format's SCHEMA (src/parse/rxt_schema.c)
 *
 * THE FORMAT'S RULES AS DATA. `src/parse/rxt_schema.def` is the table — one
 * row per (scope, line-kind), the ten columns of
 * docs/design/dd13_format/format_design.md §2.25.2 — and this is its type
 * vocabulary. The parser WALKS it (rxt_source.c), `--list-schema` PRINTS it
 * (schema_dump.c): ONE derivation, two readers, so a dump that disagrees
 * with the parser is not expressible. Read the `.def`'s own header before
 * adding a row; read format_design §1.2.1 before touching `opens_group`,
 * `value`/`children` or the `tree` child value, which are the three
 * STRUCTURE-LAYER PARAMETERS and whose effects are stated there and
 * nowhere else. */
typedef enum {
    RXT_SCOPE_FILE,        /* the head's file-level declarations           */
    RXT_SCOPE_BLOCK,       /* a pattern block's own lines                  */
    RXT_SCOPE_CONFIG,      /* the indented body of `config <name>`         */
    RXT_SCOPE_BUNDLE,      /* [FINDINGS] B0: an `analysis <name>` bundle   */
    RXT_SCOPE_DATA,        /* a bundle's kind block (`freq`) body          */
    RXT_SCOPE_PROVENANCE,  /* a `provenance` sub-block's attributes        */
    RXT_SCOPE_VARIANT,     /* a `variant <testee>` sub-block's attributes  */
    RXT_SCOPE_NSCOPES
} RxtSchemaScope;

typedef enum {
    RXT_VAL_NONE, RXT_VAL_TOKEN, RXT_VAL_INT, RXT_VAL_LINE, RXT_VAL_PROSE,
    RXT_VAL_LIST, RXT_VAL_PAIR, RXT_VAL_SUBJECT, RXT_VAL_CASE,
    RXT_VAL_QUALIFIED, RXT_VAL_RAW, RXT_VAL_OPT_INT
} RxtValueShape;

/* The four real cases: takes nothing indented; takes BYTES (the indented
 * lines ARE this line's value); takes structurally-parsed lines with no
 * scope and no rows (§2.27's `ext` — STRUCTURE-LAYER PARAMETER 3, the OPEN
 * SUBTREE); takes schema-checked lines in a named scope. */
typedef enum {
    RXT_CH_NONE, RXT_CH_PROSE, RXT_CH_TREE,
    RXT_CH_CONFIG, RXT_CH_BUNDLE, RXT_CH_DATA, RXT_CH_PROVENANCE,
    RXT_CH_VARIANT
} RxtChildren;

typedef enum {
    RXT_CARD_ONE, RXT_CARD_AT_MOST_ONE, RXT_CARD_REPEAT, RXT_CARD_ACCUMULATE
} RxtCardinality;

typedef enum { RXT_SRC_FORMAT, RXT_SRC_FILE } RxtRowSource;
typedef enum { RXT_VB_PCREC, RXT_VB_ALL_READERS, RXT_VB_NONE } RxtValidatedBy;

/* §2.25.3's SEVEN kinds. `cross-scope` is NOT among them — its only
 * customer left with D99's withdrawal of `provides`, and the membership
 * rule that admits a kind only when a production needs it must drop one
 * when no production does, or it is not a rule but a ratchet. Adding an
 * eighth is one enumerator plus one arm of `pcrec_rxt_constraint_name`'s
 * `default:`-less switch, which is a COMPILE ERROR at exactly the site
 * that must handle it (`src/opt/mrl.c:39-45`'s stated house rule). */
typedef enum {
    RXT_C_REQUIRED,
    RXT_C_REQUIRED_IF,
    RXT_C_FORBIDDEN_IF,
    RXT_C_EXACTLY_ONE_OF,
    RXT_C_CLOSED,
    RXT_C_UNIQUE_BY,
    RXT_C_FUNCTIONAL_BINDING,
    RXT_C_NKINDS
} RxtConstraintKind;

typedef struct {
    RxtSchemaScope        scope;
    const char     *kind;
    RxtValueShape   value;
    int             opens_group;
    RxtChildren     children;
    RxtCardinality  cardinality;
    const char     *constraints;   /* `;`-separated, each `<kind> [arg…]` */
    RxtRowSource    source;
    RxtValidatedBy  validated_by;
    int             wave;
} RxtSchemaRow;

/* THE WAVE THIS BUILD IMPLEMENTS. A row whose `wave` exceeds it is
 * RECOGNISED and refused BY NAME as NOT IN THIS BUILD — never as an unknown
 * token, which is K14's shape (sending a reader hunting a typo in a word
 * that is in the spec). One home, so the "not in this build" list is
 * derived rather than hand-kept. */
#define PCREC_RXT_WAVE_BUILT 23

/* RESERVED — a word the format OWNS with no production behind it in any
 * build, which is a different answer from "a later wave builds it". It is
 * spelled as a `wave` value rather than as an eleventh column because the
 * two facts a reader wants are the same two: the keyword is real, and this
 * build will not parse it. One line of insurance against the day a change
 * to this format is not additive; nothing today is. */
#define PCREC_RXT_WAVE_RESERVED 999

/* The whole table, and its COMPILE-TIME row total. The total is what stops
 * a check that iterates `--list-schema`'s rows from being satisfied by a
 * truncated dump: a check whose population is defined by the thing it
 * checks agrees with a dropped row by construction (w23_impl DECIDED (12)).
 * `--list-schema` prints it and tests/rxtsource/ asserts rows == total. */
const RxtSchemaRow *pcrec_rxt_schema_rows(size_t *n);
size_t              pcrec_rxt_schema_nrows(void);

/* The lookup the parser's dispatch walk IS. NULL when no row exists for
 * (scope, kind) — which is the "unknown token in this scope" refusal, and
 * is a different answer from a row whose wave is above this build's. */
const RxtSchemaRow *pcrec_rxt_schema_row(RxtSchemaScope scope, const char *kind,
                                         size_t klen);

/* THE THREE STRUCTURE-LAYER PARAMETERS (format_design §1.2.1), each ONE
 * column read and no predicate: a generic reader FETCHES them rather than
 * hard-coding them, which is what `--list-schema`'s three row-set queries
 * are. Parameter 1 (`opens_group`) has no accessor -- its two readers
 * (`rxt_schema.c`, `schema_dump.c`) read `r->opens_group` directly.
 * Parameter 2 is the PAIR — `value: prose` AND `children: prose` —
 * because reading `value` alone would leave a corrupted `children` with no
 * detector anywhere (S-R5's plant (b)). */
int pcrec_rxt_schema_prose_region(const RxtSchemaRow *r);
int pcrec_rxt_schema_open_subtree(const RxtSchemaRow *r);

/* The scope a row's CHILDREN live in, for `children: <a named scope>`.
 * RXT_SCOPE_NSCOPES for `none`/`prose`/`tree`, none of which is a scope. */
RxtSchemaScope pcrec_rxt_schema_child_scope(const RxtSchemaRow *r);
/* The scope a GROUP's members live in — the one mapping the table does not
 * carry, and the `.def`'s own header says why. */
RxtSchemaScope pcrec_rxt_schema_group_scope(RxtSchemaScope opener_scope);

/* Column renderings, shared by the dump and by every diagnostic that names
 * a scope — so a refusal and the dump cannot disagree about what a scope is
 * called. `pcrec_rxt_constraint_name` is the ONE exhaustive site. */
const char *pcrec_rxt_scope_name(RxtSchemaScope s);
const char *pcrec_rxt_scope_context(RxtSchemaScope s);
const char *pcrec_rxt_scope_noun(RxtSchemaScope s);
/* The opener set as a scope-free query — structure-layer parameter 1. */
const RxtSchemaRow *pcrec_rxt_schema_opener(const char *kind, size_t klen);
const char *pcrec_rxt_value_name(RxtValueShape v);
const char *pcrec_rxt_children_name(RxtChildren c);
const char *pcrec_rxt_cardinality_name(RxtCardinality c);
const char *pcrec_rxt_row_source_name(RxtRowSource s);
const char *pcrec_rxt_validated_by_name(RxtValidatedBy v);

/* Walks a row's `constraints` column. Returns 1 and fills `*k`/`*arg`/
 * `*arglen` per clause, 0 at the end; a clause naming no kind in the switch
 * above is an internal defect and returns -1 rather than being skipped. */
int pcrec_rxt_constraint_next(const char **cur, RxtConstraintKind *k,
                              const char **arg, size_t *arglen);

/* `--list-schema` (src/dump/schema_dump.c): the table above as TSV, under
 * docs/spec/table_contract.md. Caller frees. */
char *pcrec_rxt_schema_tsv(void);

/* ---- [DD-13b.W1] the `.rxt` SOURCE file (src/parse/rxt_source.c) -------
 *
 * THE ONE HEAD PARSER's types. `--source` must resolve `lib`/`name`/
 * `target`/`config` before it can compile anything, so pcrec reads the
 * file's HEAD; the harness keeps its own BODY parsers and is TOLD where
 * the body starts (`--list-source`'s `line` column). See
 * docs/design/dd13_format/w1_impl.md §1.1 for the seam ruling and §1.8
 * for the dump's contract, docs/spec/rxt_format.md for the format.
 *
 * ONE ROW TYPE. A `lib`, a `target`, a `config` and a `pattern` block are
 * each (kind, name, value, settings, a list), and the dump prints them in
 * FILE ORDER — which separate per-kind arrays cannot express without a
 * further structure to interleave them. So one discriminated row, in file
 * order, and typed lookup is a filter over it. W1.2's target BUILD and
 * W1.3's composer are what would earn a definition-shaped record with
 * fields a row has no place for; D77 says that is when to add one. */
typedef enum {
    RXT_DECL_LIB,          /* `lib "path"` / `lib <store>`   — value      */
    RXT_DECL_TARGET,       /* `target p = def [with c,...]`  — name/value */
    RXT_DECL_CONFIG,       /* `config c [from a,b]` + body   — name       */
    RXT_DECL_DESCRIPTION,  /* file-level `description`       — value      */
    RXT_DECL_PATTERN,      /* a pattern BLOCK                — value=text */
    /* [DD-13b.W23.3a] `include "path"` — value=path AS WRITTEN (quotes
     * kept, `lib`'s own convention), name=the RESOLVED REAL PATH. UNLIKE
     * every row above, resolving this one touches the filesystem AT PARSE
     * TIME rather than at `pcrec_rxt_source_resolve` — the deliberate
     * exception `w23_impl.md` §1.10.2 rule 2 states: `--list-source` is
     * the ONLY call legs B and C ever make, so a resolution only
     * `--source` could see would leave them nothing to read. */
    RXT_DECL_INCLUDE,
    /* [DD-13b.W23.4] the four remaining head ROW kinds `format_design`
     * §2.24 names ("New head ROW kinds — the existing 'kind carries the
     * declaration name' rule"), ONE ROW PER LINE exactly as `lib`'s own
     * REPEAT cardinality already prints one row per `lib` line. */
    RXT_DECL_VOCABULARY,   /* `vocabulary <key> <v…>` — name=key,
                             * value=the escaped member list             */
    RXT_DECL_ORACLE,       /* file-level `oracle <ref>` — value          */
    RXT_DECL_TAG,          /* file-level `tag <item>{,<item>}` — value   */
    RXT_DECL_USE,          /* file-level `use <config-list>` — value     */
    /* [FINDINGS] B0 (docs/design/findings/design.md §3.1): `analysis
     * <name>` opens a BUNDLE — name=the bundle name, value=its bundle-scope
     * `include <other>` AS WRITTEN (empty with none). A bundle's `include`
     * is NOT an RXT_DECL_INCLUDE row: that kind is the head's path splice. */
    RXT_DECL_ANALYSIS,
    /* [INLINE-C] stage 2 file-level `code-header <lang> <header>`
     * (inline_c.md §3.3) — name=the language, value=the header operand AS
     * WRITTEN (`"octet.h"` or `<stdint.h>`). */
    RXT_DECL_CODE_HEADER
} RxtDeclKind;

typedef struct {
    RxtDeclKind kind;
    size_t      line;         /* 1-based line of the declaration/block    */
    const char *name;         /* target prefix / config name / block name */
    const char *value;        /* lib path-ref, target definition, prose,
                               * or — on a pattern row — the pattern text
                               * REST-OF-LINE VERBATIM (it may hold a TAB) */
    const char *description;  /* a pattern block's own `description`      */
    const char *flags;        /* `flags` letters                          */
    const char *features;     /* `features` module list                   */
    int         features_only;/* the block wrote `features only` (M14)    */
    const char *encoding;
    const char *engine;       /* "vm" | "dfa"                             */
    /* [OPT-DIAL] the `tune` directive's value AS WRITTEN — the ordinal or
     * one of the five aliases, kept verbatim so `--list-source` reports what
     * the author typed rather than a normalisation of it. NULL when unset. */
    const char *tune;
    long        budget_steps; /* -1 when unset — 0 is a legal budget      */
    long        budget_frames;
    const char *with_list;    /* target's `with` config list, as written  */
    const char *from_list;    /* config's `from` config list, as written  */
    const char *pcrec_raw;    /* config's `pcrec` raw flag text           */
    /* [DD-13b.W1.3] a pattern block's `export` list AS WRITTEN — the
     * definition's own declared interface (D89 addendum point 2). NULL means
     * the block declared none, which is the DEFAULT and means nothing is
     * exported. Validated as a `config-list` here; whether each name is a
     * group the definition declares is the COMPOSER's question, asked where
     * the sub-parse's `named_groups` is in hand. */
    const char *exports;
    /* [INLINE-C] 1b a pattern block's `callout N ATTRS` lines, each value
     * AS WRITTEN, newline-joined in source order (REPEAT, `tags`' shape);
     * NULL with none. A BLOCK fact only: no config composes it. */
    const char *callouts;
    /* [DD-13b.W23.4] THREE APPENDED PATTERN-ROW COLUMNS (format_design
     * §2.24). `tags` ACCUMULATES every `tag` line's items, comma-joined in
     * source order — `tag`'s own cardinality is REPEAT, so a block may
     * carry several, and one column serving all of them is `pcrec_raw`'s
     * own accumulate-by-join precedent (config scope, above) applied to a
     * block-scoped repeatable line. `oracle` is the block's own
     * `oracle <ref>` value, AT_MOST_ONE, or NULL for "no override" (the
     * file-level `oracle` row, if any, is a SEPARATE head row — this
     * column reports the block's own line and nothing it inherits). `esc`
     * is non-NULL exactly when the block opened with `pattern-esc` rather
     * than `pattern` (both spellings deliver the same decoded `value`;
     * this is the marker that disambiguates which was WRITTEN). */
    const char *tags;
    const char *oracle;
    const char *esc;
    /* [INLINE-C] stage 2 a `pattern` row's value's 1-based COLUMN on its
     * line, for a code segment's `#line` padding (inline_c.md §3.1); 0 when
     * the text before it holds a TAB, and on a `pattern-esc` row. */
    size_t      col;
    /* [FINDINGS] B2: a CONFIG row's own `analysis <name>` (AT_MOST_ONE),
     * or NULL; composed by `cfg_merge`'s later-wins like `engine`. */
    const char *analysis;
    /* [MEASURE-SET] M0: a CONFIG row's own `measures <set>` (AT_MOST_ONE),
     * or NULL; composed exactly as `analysis` is. */
    const char *measures;
    /* [INLINE-C] stage 3 an `include`/`lib` row's PIN (inline_c.md §5.3):
     * `pin` the `sha256 <hex64>` value as written (either case), or NULL
     * for an unpinned line; `written` the whole value as written, path and
     * pin, which is what `--list-source` reports (the row's `value` stays
     * the path the resolver reads). `file` is the source an `include` row
     * names: a fragment, or the entry file itself on a line that includes it
     * back. */
    const char *pin;
    const char *written;
    struct RxtSource *file;
    /* A CONFIG row: the last config walk that took it (`RxtSource.cfg_walks`
     * counts them; 0 is none). */
    size_t      taken;
} RxtRow;

/* [DD-13b.W23.4] THE FOUR `#section` RECORD TYPES (format_design §2.24).
 * `--list-source` at W1 reports only `RxtRow` — one row per head
 * declaration and per pattern block. W23.3 taught leg A to RECOGNISE
 * `provenance`/`variant`/`ext`/the eight case kinds; it deliberately
 * stored nothing beyond validation (§2.2's step boundary: "W23.3 touches
 * no dump SHAPE"). These four are what W23.4 accumulates so the dump can
 * report them: one array per section, on `RxtSource`, in FILE ORDER
 * (`format_design` §2.24's own "row order is source order" rule for aux
 * generalises to every section — nothing here is ever sorted). Every
 * field is a `const char *` (never a numeric type) so an absent field is
 * NULL with no numeric sentinel to collide with a real value that
 * happens to equal it (`g -1 -1`'s own `RX_UNSET` spelling is exactly
 * such a collision-prone value). */

typedef struct {
    size_t      line;          /* the `provenance` line itself              */
    size_t      block_line;    /* the owning pattern/`freq` block's line     */
    const char *block_name;    /* that block's own `name`, or NULL           */
    const char *source, *url, *ref, *retrieved, *license, *license_note,
               *fidelity, *adaptation, *attribution, *bytes, *sha256;
    /* [FINDINGS] B2: for an analysis DATA block's provenance, that block's
     * kind and line (the `block_*` fields above name its bundle); NULL/0
     * for a pattern block's. */
    const char *data_kind;
    size_t      data_line;
} RxtProv;

typedef struct {
    size_t      line;          /* the `variant <testee>` line itself         */
    size_t      block_line;
    const char *block_name;
    const char *testee;
    const char *kind, *text, *groups, *note, *unsupported;
} RxtVariant;

/* [DD-13b.W23.4] one row per CASE-kind line (`m`/`n`/`ms`/`ns`/`mc`/`gu`/
 * `g`/`gp`), including one wrapped inside an `under` line. Every CASE-kind
 * value is `validated_by: none` (`check_value_shape`'s own CASE arm) — the
 * dump performs no file I/O and checks neither a subject's bytes nor its
 * `sha256`'s syntax (`docs/spec/rxt_format.md`'s "Named subjects" section)
 * — so this is a STRUCTURAL split of the documented grammar and never a
 * second validator: a shape a field's own reader does not recognise leaves
 * that field NULL rather than refusing the line (§2.2: "W23.4 adds no
 * production and no refusal"). */
typedef struct {
    size_t      line;
    size_t      block_line;
    const char *block_name;
    const char *kind;          /* "m"/"n"/"ms"/"ns"/"mc"/"gu"/"g"/"gp"       */
    const char *under;         /* the qualifying convention, or NULL         */
    const char *startpos;      /* decimal text; NULL for g/gp, which have no
                                 * startpos of their own                     */
    const char *subject_form;  /* "inline" | "file" | NULL (g/gp)            */
    const char *subject;       /* the quoted text AS WRITTEN, or the file's
                                 * bare path (§2.24's own "escaped text or
                                 * path") — NULL for g/gp                    */
    const char *subject_id;    /* the `@file:`'s own `as <id>`, or NULL      */
    const char *sha256;        /* the `@file:`'s own `sha256 <hex>`, or NULL */
    const char *start, *end;   /* decimal, or the literal "-1" pair (g/gp's
                                 * own RX_UNSET spelling); NULL where the
                                 * kind's grammar has no such field          */
    const char *count;         /* `mc`'s own `<n>`, else NULL                */
    const char *giveup;        /* `gu`'s own code word, else NULL            */
    const char *slot;          /* `g`/`gp`'s own `<slot>`, else NULL         */
    const char *route;         /* the `frames-buffer=` route live at this
                                 * line, always set ("default" initially)    */
} RxtCase;

/* [DD-13b.W23.4] one row per LINE of an `ext` tree, opener included
 * (format_design §2.24's three normative facts at 3.4.1: the opener line
 * gets a row and IS the block's identity; row order is source order,
 * guaranteed; every value is its own line's token remainder). `depth` 0 is
 * the `ext <consumer>` line itself; `parent_line` is empty (0) only for
 * that opener row. */
typedef struct {
    size_t      line;
    size_t      block_line;    /* empty (0) at FILE scope                    */
    const char *block_name;    /* empty (NULL) at FILE scope                 */
    const char *consumer;      /* the `ext` line's own namespace token       */
    size_t      depth;
    const char *key;           /* the line's first token                    */
    const char *value;         /* the line's token remainder, verbatim,
                                 * escaped — empty for a bare key            */
    size_t      parent_line;   /* 0 for the depth-0 opener row itself        */
} RxtAux;

/* [FINDINGS] B1: one `serves <query> when <encs> via <derivation>` line of
 * a data block, as validated (docs/design/findings/design.md §2.4). `encs`
 * is the `when` list as written, comma-joined. */
typedef struct {
    const char *query, *encs, *via;
} RxtServe;

/* [FINDINGS] B1: one DATA block of an `analysis` bundle — its kind, the
 * bundle it belongs to, its `serves` lines and its counts. A `freq` block's
 * `counts` holds 256 entries, zero where the block has no row (its key is a
 * byte); a `cpfreq` block's rows are `cps`, ascending by code point, and its
 * `counts` is NULL ([FINDINGS] B5). Every count is <= PCREC_MAX_FIND_COUNT,
 * checked at the row. */
typedef struct {
    size_t              line;      /* the kind keyword's own line */
    const char         *bundle;    /* the owning bundle's name */
    const char         *kind;      /* "freq" or "cpfreq" */
    RxtServe           *serves;
    size_t              nserves, servecap;
    unsigned long long *counts;
    PcrecFindCp        *cps;
    size_t              ncps, cpcap;
    /* [FINDINGS] B2: the block's declarations as written (NULL where
     * absent), for `--list-analysis`; read by no compile. */
    const char         *encoding, *question, *reader, *analyzer;
    /* [WINDOW-E1] its `provenance` stanza's `source`, `bytes` and
     * `fidelity` as written (NULL where absent), copied onto the block when
     * the stanza closes: what a query's provenance is read from
     * (`PcrecFindTblBlock.prov_*`, D162 add. 4). */
    const char         *prov_source, *prov_bytes, *prov_fidelity;
} RxtFindBlock;

typedef struct RxtSource RxtSource;
typedef struct RxtFrags RxtFrags;
struct RxtSource {
    const char *path;
    RxtRow     *rows;
    size_t      nrows, rowcap;
    /* Row index by name, one namespace each: named blocks, `config`s, target
     * prefixes. The parser adds a row when it names it. */
    PcrecNames  block_rows, config_rows, target_rows;
    PcrecNames  include_rows;   /* by the included file's real path */
    size_t      cfg_walks;      /* `with` lists composed so far (`RxtRow.taken`) */
    /* [DD-13b.W23.4] the four `#section` arrays, growable exactly as `rows`
     * is (see `row_push`'s own shape) and arena-owned with it. */
    RxtProv    *provs;    size_t nprovs,    provcap;
    RxtVariant *variants; size_t nvariants, variantcap;
    RxtCase    *cases;    size_t ncases,    casecap;
    RxtAux     *auxes;    size_t nauxes,    auxcap;
    /* [FINDINGS] B1: every data block of every bundle, in file order. */
    RxtFindBlock *fblocks; size_t nfblocks, fblockcap;
    /* THE SEAM'S ONE NUMBER: the 1-based line of the FIRST `pattern` row,
     * which is where the head ends and run.sh starts its own per-line
     * loop. 0 means the file has no pattern block at all — a legal shape
     * (a pure library file), and DISTINCT from a failed call, which
     * returns NULL and a diagnostic instead. */
    size_t      first_pattern_line;
    /* [DD-13b.W1.3] THE `lib` CLOSURE'S OTHER FILES, parsed by
     * `pcrec_rxt_source_resolve` and OWNED HERE so their arenas — which
     * hold the definition TEXT the composer parses — outlive the resolve
     * call and die with this source. W1.2 resolved a `lib` as far as
     * EXISTENCE and read nothing; a definition set needs the contents, and
     * a child's pattern text cannot be copied into this arena without
     * copying a file's worth of strings for a set that may reference two
     * of them. Freed recursively by `pcrec_rxt_source_free`. */
    RxtSource **kids;
    size_t      nkids, kidcap;
    /* [INLINE-C] stage 3 the `include` fragments read for this file, each
     * once (src/parse/rxt_source.c), so a fragment's blocks, its digest and
     * its own `include` rows all come from the one read whose digest the pin
     * is checked against (inline_c.md §5.5: one read). Owned here; NULL in a
     * fragment and in a `lib` file sharing another file's set. */
    RxtFrags    *frags;
    bool         failed;       /* its own lines refused; a fragment only */
    pcrec_error *refusal;      /* that refusal, when it refuses the entry */
    const char  *real;         /* its real path, once in a reach graph */
    const char  *dir;          /* the real path of the directory it is spelled in, once
                                * a line of it needed that (`line_dir`) */
    const struct RxtReach *walked;   /* the reach graph holding its lines */
    /* the walk in progress over the files: the one this was reached from and
     * the next row to look at. One walk runs at a time. */
    RxtSource   *up;
    size_t       cur;
    /* [INLINE-C] stage 3 SHA-256 of this file's bytes exactly as the parse
     * read them, 64 lowercase hex digits; "" in buffer mode. */
    char        sha256[65];
    Arena       arena;
};

/* [DD-13b.W1.3] The definition-name -> C-prefix mapping, with ONE home
 * because the duplicate-prefix refusal is stated over it: `-` and `.`
 * become `_`, every other byte is copied. Not injective on purpose (`a-b`
 * and `a.b` both give `a_b`), which is what the refusal is for. `dst` must
 * hold `strlen(name) + 1`; the result is truncated to `dstsz` and always
 * NUL-terminated. */
void pcrec_rxt_prefix_from_name(const char *name, char *dst, size_t dstsz);

/* [DD-13b.W23.3] `pattern-esc`'s DECODER — the format's own subject escape
 * vocabulary (`\" \\ \n \t \r \f \v \xHH`) and NO SECOND VOCABULARY. `v` is
 * the quoted text INCLUDING its quotes; the decoded bytes are arena-copied
 * into `*out`. Returns -1 with a sentence in `err` (never a `pcrec_error`:
 * the caller owns the file:line framing). `\x00` is refused BY NAME citing
 * K9 — the compile entry takes no pattern length, so a NUL-bearing pattern
 * would compile as its prefix and report success.
 *
 * ONE DECODER, THREE CALLERS: the `--pattern-esc` CLI flag, `--source` and
 * `--list-source`, so a bash-side `printf %b` approximation (a SECOND escape
 * set, drifting by construction) is never needed anywhere. */
int pcrec_rxt_decode_escaped(const char *v, Arena *a, const char **out,
                             char *err, size_t errsz);

/* Parses `path`. NULL on failure with `err` filled — every diagnostic
 * names the FILE, the LINE and the CONSTRUCT. `*why` (NULL: not asked) is 0, or
 * the `errno` for which the file, or one it includes, could not be read: a
 * caller that does anything with a failed parse but report `err` must ask, or
 * it takes that for an answer about the file. Free with the call below. */
RxtSource *pcrec_rxt_source_parse(const char *path, pcrec_error *err,
                                  int *why);
/* [FINDINGS] B1: the same parse over `text[0..len)` in NO-FILESYSTEM mode
 * (a `lib` or `include "…"` line is refused: a buffer opens nothing) — the
 * embedded findings store's reader. `name` is what diagnostics cite. */
RxtSource *pcrec_rxt_source_parse_buf(const char *name, const char *text,
                                      size_t len, pcrec_error *err, int *why);
void       pcrec_rxt_source_free(RxtSource *src);
/* `--list-source`: the file AS WRITTEN, one row per declaration and per
 * block, in file order, under docs/spec/table_contract.md. Caller frees. */
char      *pcrec_rxt_source_tsv(const RxtSource *src);

/* ---- [DD-13b.W1.3] THE DEFINITION SET — the composer's input ----------
 *
 * ONE definition: a `name`d pattern block, wherever in the `lib` closure it
 * was declared. This is the "definition-shaped record with fields a row has
 * no place for" `RxtRow`'s own header said W1.3 would earn (D77): a row is
 * a LINE in one file, a definition is a NAME with a text, a scope and a
 * provenance, and the composer needs the second.
 *
 * `file`/`line` are PROVENANCE and they are the supply for the third state
 * w1_impl §2.2 gives `first_cap_pos` and `Ast.reg_at` — a diagnostic
 * raised inside a definition names the definition's own file and line
 * rather than an offset into a pattern the author never wrote. */
typedef struct RxtDef {
    const char        *name;      /* the block's `name`, FILE namespace     */
    const char        *pattern;   /* the block's pattern text, verbatim     */
    unsigned long long flags;     /* the block's own `flags`, RESOLVED      */
    /* [DD-13b.W1.3, Q-W4] the block's own `encoding` AS WRITTEN, or NULL.
     * A definition does NOT inherit the target's config, so a definition
     * that states an encoding has stated something — and a composed
     * artifact has exactly ONE encoding (D58 makes it a per-PATTERN
     * scalar), so an encoding that differs from the target's is a thing
     * the format CANNOT honour. It is REFUSED at bind time rather than
     * ignored: a silent ignore is a population nobody counts. */
    const char        *encoding;
    /* [CHECKERS] U7b the block's own `features` list AS WRITTEN, or NULL. The
     * artifact's list decides how a definition is read; one that disagrees
     * on a by-name module is REFUSED at bind time, as `encoding` is, since
     * such a module off gives a character a plain meaning in silence. */
    const char        *features;
    /* [DD-13b.W1.3, D89 addendum point 2] the definition's DECLARED
     * INTERFACE — its `export` list as written, or NULL for none, which is
     * the default. The list says what MAY be delivered; a DELIVERING CALL
     * decides what IS (addendum 4(1)). A name here that the definition does
     * not declare as a group is refused at bind time, naming both. */
    const char        *exports;
    const char        *file;      /* the file this block was read from      */
    size_t             line;      /* its `pattern` line in that file        */
    /* [INLINE-C] stage 3 for a code segment's `#line` (F38: a definition's
     * segment names its OWN source, never the target's): the pattern's
     * column (RxtRow.col) and its `pattern-esc` marker (RxtRow.esc). */
    size_t             col;
    const char        *esc;
    /* [INLINE-C] stage 3 the reach graph's key for `file` (its real path),
     * and the `code-header` lines of `file`'s head (inline_c.md §3.3: a
     * file that contributes a code segment contributes its headers). */
    const char        *file_real;
    const PcrecCodeHeader *code_headers;
    int                ncode_headers;
} RxtDef;

/* The closure: this file's named blocks, then each `lib` file's,
 * transitively, in `lib` declaration order, deduplicated BY RESOLVED PATH
 * so a diamond is read once and a cycle terminates. Arena-owned by the
 * `RxtSource` that produced it. */
/* [INLINE-C] stage 3 THE REACH GRAPH (inline_c.md §5.4, §5.5): one edge
 * per `include`/`lib` line read for a build, from the file that writes the
 * line to the file it reaches. Nodes are REAL paths (`from_real`/`to_real`),
 * so two spellings of one file are one node and a file reached by two
 * chains is one node with two incoming edges (T7); `from` is the writing
 * file's path as read and `to` the line's path reference AS WRITTEN, for
 * diagnostics. `digest` is SHA-256 of the
 * bytes the read of `to` that this edge's parse made, the value the pin is
 * checked against. The root is the LOCAL file. */
typedef struct {
    const char *from, *from_real;
    size_t      line;
    const char *kind;        /* "include" | "lib" */
    const char *pin;         /* as written, or NULL: an unpinned line */
    const char *to, *to_real;
    const char *digest;      /* NULL: the target could not be read whole */
    const struct RxtSource *file;   /* an `include` line's file; NULL on a
                                     * `lib` line and when its lines refused */
    size_t      next;        /* the writing file's next line, or SIZE_MAX */
    size_t      tail;        /* on its first line: its last one so far */
} RxtReachEdge;

typedef struct RxtReach {
    const char   *root_real;
    RxtReachEdge *e;
    size_t        n, cap;
    PcrecNames    from_at;   /* a writing file's real path -> its first edge */
    PcrecNames    unpinned;  /* a file -> the edge `pcrec_rxt_reach_unpinned` names */
    bool          judged;    /* `unpinned` holds the whole graph's answer */
} RxtReach;

/* The reach graph of `src`'s own `include` lines, verified (every pin against
 * its file's digest), arena-owned by `src`; the resolver builds the one that
 * has the `lib` lines too. NULL with `err` naming the first pin that does not
 * match, both digests and the line, or out of memory. */
RxtReach *pcrec_rxt_reach_fragments(RxtSource *src, pcrec_error *err);
/* §5.4 row 4 and T7's every-chain rule: NULL when every chain from the
 * root to the node `real` is pinned on every line (the root itself
 * included), else the first unpinned line of the first failing chain, in
 * declaration order. */
const RxtReachEdge *pcrec_rxt_reach_unpinned(const RxtReach *g,
                                             const char *real);
/* Every file's chain of lines in `g`, found by one search, in `a`. */
const struct RxtChains *pcrec_rxt_reach_chains(Arena *a, const RxtReach *g);
/* A chain of lines from the root to `real` into `path` (at most `max`
 * edges), root first: the first chain holding an unpinned line when one
 * exists (the one a build refuses), else the first chain. Returns its
 * length; 0 for the root itself. */
size_t pcrec_rxt_reach_chain(const struct RxtChains *ch, const char *real,
                             const RxtReachEdge **path, size_t max);
/* The fragment `real` that `g`'s `include` lines reach, or NULL. */
const RxtSource *pcrec_rxt_frag_by_real(const RxtReach *g, const char *real);

typedef struct RxtDefs {
    const RxtDef *v;
    size_t        n;
    /* A call's identifier (a definition's name through
     * `pcrec_rxt_prefix_from_name`) to the FIRST index in `v` deriving it;
     * `next_same[i]` is the next index deriving the same one as `v[i]`, or
     * SIZE_MAX. Built once, when the closure is. */
    PcrecNames    by_ident;
    size_t       *next_same;
    /* [INLINE-C] stage 3 the closure's reach graph (includes and libs),
     * verified at resolve: what the code port asks whether a definition's
     * file is reached through pins only. */
    const RxtReach *reach;
    /* [FINDINGS] B2: the FILE this closure is rooted at — stop S1 of every
     * analysis chain its targets resolve (design §4.1: the compiling file
     * itself, never its `lib` closure). A property of the file for the same
     * reason the closure is. */
    const RxtSource *file;
} RxtDefs;

/* The `flags`-letter -> flags-word mapping, with ONE home so a letter
 * cannot mean one thing on a target and another on a definition. Returns 0,
 * or -1 with `*bad` set to the offending letter. */
int pcrec_rxt_flags_from_letters(const char *letters, unsigned long long *out,
                                 char *bad);

/* ---- [DD-13b.W1.2] RESOLUTION: from rows AS WRITTEN to artifacts ------
 *
 * `--list-source` reports the file AS WRITTEN and resolves nothing. This is
 * the other half: what `--source` needs before it can call `pcrec_compile`
 * even once. It answers three questions the rows alone do not —
 *
 *   WHICH ARTIFACTS. The `target` rows, in file order; or, when the file
 *   declares none and holds exactly ONE UNNAMED block, the implicit
 *   `target rx` (Frank, format_design §6.4's compatibility default). A file
 *   with no `target` and anything else is a LIBRARY and builds NOTHING —
 *   zero targets, exit 0, no diagnostic (format_design §6.1: "a library
 *   ships nothing by itself").
 *
 *   FROM WHICH BLOCK. A `target`'s definition name is a block's `name`,
 *   which lives in the FILE namespace (w1_impl DECIDED (7)). W1.2 has no
 *   composer and reads no `lib` file, so a name this file does not declare
 *   is a tier-2 refusal naming the name AND the `lib` chain searched.
 *
 *   UNDER WHICH SETTINGS. Two composition mechanisms, and conflating them
 *   would make `with` order-sensitive in the way r44-sem M15 rejected
 *   (w1_impl §1.5): `with c1, c2` composes CONFIGS by one flat later-wins
 *   rule (and `from` is the same rule one level down, materialised once at
 *   parse); the resulting config then composes against the BLOCK's own
 *   directives by the PER-KIND table — `features` UNION unless the block
 *   wrote `features only`, everything else MORE-SPECIFIC-WINS, i.e. the
 *   block.
 *
 * The result is arena-owned by `src` and dies with it. */
typedef struct {
    const char *prefix;        /* the target's symbol prefix (`-p`)         */
    const char *name;          /* the block's `name`, or the prefix when the
                                * block is unnamed — never NULL, which is
                                * Frank's §6.3 rule stated as a type         */
    const char *pattern;       /* the block's pattern text, verbatim        */
    size_t      line;          /* the `target` row's line (the block's, for
                                * the implicit target)                       */
    size_t      block_line;    /* the pattern block's own line              */
    /* the composed settings; NULL / -1 mean "the compiler's own default" */
    const char *flags;
    const char *features;
    int         features_only;
    const char *encoding;
    const char *engine;
    /* [OPT-DIAL] the composed `tune` value as written, or NULL. The CLI
     * resolves it to an ordinal; this side keeps the author's spelling so a
     * conflict diagnostic can quote the file's own text. */
    const char *tune;
    long        budget_steps, budget_frames;
    const char *pcrec_raw;     /* every composed `pcrec` line's text, in
                                * composition order, space-joined — re-parsed
                                * by the CLI's OWN option parser, so a flag
                                * cannot mean one thing on the command line
                                * and another in a `config` block (§1.5)     */
    /* [FINDINGS] B2: the composed config's `analysis` NAME (later-wins, one
     * scalar — design §3.2), or NULL when no config names one; and the line
     * of the config that supplied it (0 with none). The CLI's `--analysis`
     * only FILLS a NULL here, never replaces it (D123-8 item 2). */
    const char *analysis;
    size_t      analysis_line;
    /* [MEASURE-SET] M0: the composed config's `measures` value and the line
     * of the config that supplied it, on `analysis`' rule exactly. */
    const char *measures;
    size_t      measures_line;
    /* [INLINE-C] 1b the block's `callout` lines (RxtRow.callouts), read by
     * the CLI into the compile's numbered-callout declarations. */
    const char *callouts;
    /* [INLINE-C] stage 2 the block's pattern COLUMN (RxtRow.col) and its
     * `pattern-esc` marker (RxtRow.esc), for a code segment's `#line`. */
    size_t      pattern_col;
    const char *pattern_esc;
    /* [DD-13b.W1.3] the file's whole definition closure, shared by every
     * target of one source (it is a property of the FILE, not of a target).
     * Never NULL — a file with no named block gets an empty set, so the
     * composer has ONE thing to test and not two. */
    const RxtDefs *defs;
} RxtTarget;

/* Resolves `src` into 0..N targets. Returns 0 on success (`*nout` may be
 * 0 — a library file), -1 with `err` filled on a refusal. `libdirs`/`nlib`
 * are the `--lib-path` list, used for two things and no third: resolving a
 * `lib` row's path (existence only — a `lib` file's DEFINITIONS are W1.3's
 * composer, not this) and naming the chain that was searched in the "no such
 * definition" refusal. */
int pcrec_rxt_source_resolve(RxtSource *src,
                             const char *const *libdirs, size_t nlib,
                             RxtTarget **out, size_t *nout,
                             pcrec_error *err);


/* =========================================================================
 * THE DECLARATIONS, GROUPED BY DEFINING LAYER ([REVW.3] wave 3, lens 6's L5)
 *
 * From here to the end of the file, every declaration is filed under the
 * LAYER THAT DEFINES IT, in the tree's own layer order:
 *
 *   core(base) -> enc -> parse -> ir -> opt -> gen -> driver -> dump
 *
 * This is a REORDERING and nothing else. No declaration was added, removed,
 * reworded or moved to another file, and every comment travelled with the
 * declaration it documents — which is the whole point: this header's prose
 * is the tree's densest `why` documentation, not rot, and a split that
 * separated a comment from its declaration would destroy more than it
 * bought (lens 6 §3).
 *
 * WHY GROUP AND NOT SPLIT. `internal.h` is included by 52 of the tree's ~55
 * `.c` files and only 14.2% of what it declares is defined in `src/core/` at
 * all, which is what makes a cross-layer CALL generate no cross-layer
 * INCLUDE and leaves `include_backedges.tsv` reading 0 against a measured 30
 * call-level back-edges. The real repair is a per-layer header split
 * (`parse.h`, `opt.h`, `gen.h`, `ir.h`) and it is DEFERRED: it costs an
 * `#include` edit in all 52 consumers and belongs to its own round with its
 * own budget. Grouping first makes that round a CUT rather than a SURVEY.
 *
 * SO: a new declaration goes in ITS OWN LAYER'S GROUP, not at the end.
 * ========================================================================= */

/* ---- core (BASE) -- defined under src/core/, or in this header -------
 *
 * The bottom tier: everything depends on it and it depends on nothing.
 * `pcrec_startgate_needed` is defined in THIS header rather than in a
 * `.c`, which is why it is filed here and not with its two callers. */

/* [K50-NULLGATE] IS A BOUNDARY GATE ON ENGINE-INVENTED START POSITIONS NEEDED
 * FOR THIS PATTERN AT ALL? ONE derivation, read by the consumers that decide
 * which positions are ATTEMPTED (`src/gen/emit_dfa.c`'s offset-0 rule and
 * ENG_ATTEMPT `continue`). The unanchored machine's gate node asks the
 * narrower `pcrec_startgate_node_needed` below ([K237]).
 *
 * THE ARGUMENT, and it is a proof rather than a heuristic. A reported match
 * that CONSUMES a byte begins on a byte the encoding admits as a character
 * start — that is exactly what a backend's `start_cls` asserts — so the
 * pattern's own first-byte test already refuses every mid-character start.
 * The gate can therefore only ever matter for a match that consumes NOTHING.
 * Hence: THE GATE IS NEEDED IFF THE PATTERN IS NULLABLE. For a non-nullable
 * pattern it is not merely unnecessary, it is REDUNDANT with a test the
 * machine already performs.
 *
 * WHY THE PREDICATE IS AT THIS LEVEL AND NOT THE MACHINE'S. The sharper
 * question — does any attempt-entry state accept without consuming, in any
 * class context — is answerable, by `state_acc_any` over the unanchored DFA's
 * start closure, and it would keep the gate off `\b` (a continuation byte is
 * no word character on either side). It is NOT USABLE AS THE PREDICATE:
 * `pcrec_nfa_wrap_unanchored` runs only inside `src/core/compile.c`'s
 * ENG_UNANCH branch, so an ENG_ATTEMPT pattern has no gate node and
 * no unanchored start closure at all, while the ENG_ATTEMPT `continue` — the
 * site carrying the measured cost — reads no machine state whatsoever. A
 * machine-level predicate could narrow one engine and would leave the other
 * to a second derivation of one fact.
 *
 * THE SOUND DIRECTION IS ALREADY RIGHT AND IS NOT A COINCIDENCE.
 * `pcrec_minw` under-estimates by design (`src/opt/mrl.c`), so this
 * OVER-reports nullable, so it OVER-builds the gate: when the analysis is
 * uncertain the artifact keeps K50's behaviour exactly. The failure direction
 * is a slower artifact, never a wrong answer.
 *
 * IT IS NOT THE EMPTY-SUBJECT PROBE, which is unsound here: a
 * context-dependent zero-width pattern can answer nomatch on the empty
 * subject and still accept mid-character. `pcrec_minw` answers 0 for `A_LOOK`
 * unconditionally, so `(?<=x)` reads nullable and KEEPS its gate.
 *
 * THE FACT IT READS is the pattern-facts record's E1 `nullable`
 * (src/facts/widths.c: `pcrec_minw(root) == 0` and nothing else), the one
 * derivation [OPT-4.1]'s prefilter decline reads too; this accessor names the
 * GATE's question so its two call sites share one answer. */
static inline bool pcrec_startgate_needed(Ctx *cx)
{
    return pcrec_fact_nullable(cx);
}

/* [K237] DOES THE UNANCHORED MACHINE NEED THE GATE NODE (N_CSTART)? A
 * narrower question than the one above: the node only ever refuses a match
 * that consumes nothing at a position whose next byte no character starts
 * with, and a pattern whose every empty path holds only before an ASCII byte
 * or at the end (`$|a`) has no such match. Without the node the machine does
 * not split its start state on the next byte, so its start prefilter
 * survives. The offset-0 rule and ENG_ATTEMPT's skip keep
 * `pcrec_startgate_needed`: they also decide which positions are ATTEMPTED,
 * which a give-up can observe. */
static inline bool pcrec_startgate_node_needed(Ctx *cx)
{
    return pcrec_fact_nullable_before_high(cx);
}

/* [K50] The caller-startpos boundary guard, emitted by src/gen/emit_dfa.c and
 * called from BOTH emitters — one derivation, four call sites. Emits nothing
 * under an encoding that restricts no position, and nothing under
 * `-fno-startpos-guard`. See the function's own comment. */
/* [OPT-ENDWIN] Raises `posvar` to `lenvar - end_window` where the
 * analysis proved every match must begin there or later; emits nothing where
 * it declined. Under a one-attempt request it answers NOMATCH there instead
 * of raising. ONE text for both engines' search entries — src/gen/emit_dfa.c
 * carries the underflow guard's argument and the soundness sentence. */
void pcrec_emit_end_window_clamp(Ctx *cx, StrBuf *c, const char *indent,
                                 const char *posvar, const char *lenvar);
/* [FIND-MINW] Answers NOMATCH when fewer than `w` bytes lie in
 * `[posvar, lenvar)`, `w` being the WIDTH row's proven minimum match width.
 * ONE text for both engines' search entries (src/gen/emit_dfa.c). */
void pcrec_emit_min_width_check(StrBuf *c, const char *indent, const char *posvar,
                                const char *lenvar, long long w);
/* [OPT-REQBYTE] Answers NOMATCH when `[posvar, lenvar)` does not contain the
 * byte the analysis proved every match must carry; emits nothing where it
 * found none. ONE text for both engines' search entries — src/gen/emit_dfa.c
 * carries the NULL-subject obligation and the soundness sentence.
 *
 * [K82] RETURNS THE EXPRESSION the body's ONE start site reads: `posvar`, or
 * `"handoff_position"` where the `req-use` table's `handoff` row applies and
 * the pre-check's candidate was kept as the scan start
 * (docs/design/literal_scan/litscan_k82h.md §2.1). Every caller passes it to that site
 * and to nothing else: a `\G` keeps reading `posvar`. */
const char *pcrec_emit_req_byte_check(Ctx *cx, StrBuf *c, const char *indent,
                                      const char *posvar, const char *subjvar,
                                      const char *lenvar);
/* [OPT-LITSCAN] S1 step 6: the file-scope search blocks the run form of that
 * pre-check calls (`<prefix>_reqrun`, the one run part since R-38 K38-2). Every
 * search-entry emitter that calls `pcrec_emit_req_byte_check` calls this at
 * file scope above the entry; it emits nothing where no run pre-check is. */
void pcrec_emit_req_run_blocks(Ctx *cx, StrBuf *c);
/* [REQRUN-VM] Does the VM hybrid's inlined prefilter re-enter the handoff?
 * Then its blocks are defined above the prefilter (the DFA emitter's call)
 * and the VM's search loop does not define them again. */
bool pcrec_req_site_in_prefilter(Ctx *cx);
/* Does this VM artifact carry a VM-side handoff row (`Job.req_handoff_vm`)?
 * Answered from the selections, so it may be asked before the text exists. */
bool pcrec_req_handoff_in_vm(Ctx *cx);
/* [REQRUN-VM] The VM attempt loop's re-entered handoff, written after a
 * failed attempt's advance and before the start-set seek, at `indent` plus
 * one level: the whole run re-found from `attempt_position` where the kept
 * hit is behind it (none: `return 0;`), then `attempt_position` raised to
 * the hit less K where that is ahead. Emits nothing where the `req-use`
 * table's `handoff-attempts` row does not apply. */
void pcrec_emit_req_attempt_reentry(Ctx *cx, StrBuf *c, const char *indent);

/* [START-SET] THE FIND (`PcrecFind`, `pcrec_emit_find`): declared in
 * src/gen/memfn_sites.h since [MEMFN] M4, beside the kit sites it describes
 * (its site id is a DELEG_SITES row). */
/* [START-SET] stage 2, THE VM HAT (src/gen/emit_dfa.c): the candidate
 * table's VM-route row name (`<PREFIX>_VM_START_SCAN`'s value, "none" on a
 * DFA artifact or a hybrid), and the seek that row writes into
 * `<prefix>_search_run` before the first attempt (`entry`) or after a failed
 * one — nothing where the row is `none`. One selection, read by both. */
const char *pcrec_vm_start_scan_name(Ctx *cx);
void pcrec_emit_vm_start_seek(Ctx *cx, StrBuf *c, const char *p,
                              const char *ind, bool entry);
/* [MEMFN] R17-a the VM hat's define point (setfind.md §11.1): at file scope
 * above `<searchfn>_run`, beside the run pre-check's blocks, it DEFINES the
 * seek's one FIND site with the storage stem `stem` (`<searchfn>_run_pf`)
 * where the VM route selects a seek, and records it on the Job
 * (`mf_vmhat`) for both seeks; nothing where the row is `none`. */
void pcrec_emit_vm_start_define(Ctx *cx, StrBuf *c, const char *p, const char *stem);

/* [MEMFN] R4a′ (src/gen/memfn_stamps.c): the mark both engines write where
 * the kit's `<PREFIX>_MEMFN_FORMS`/`_MEMFN_LIBC` lines go, and the driver's
 * finishing pass that renders them over it (once per attempt, after the
 * engine emitter, before the size measurement). */
void pcrec_emit_memfn_mark(StrBuf *c);
/* One byte for a human-read legend: printable ASCII quoted, else a number
 * (src/gen/emit_dfa.c); also the memfn sink's `legend_byte` op. */
void pcrec_emit_legend_byte(StrBuf *c, int b);
void pcrec_memfn_stamps_render(Ctx *cx);
/* [WINDOW-E1] RP (window_contract.md §3.7.3a, src/gen/memfn_stamps.c): the
 * second mark kind, a KNOWLEDGE-stamp mark. The `rx_info` writer puts one
 * where `#define <PREFIX>_FINDINGS` goes and one where `.findings = …`
 * goes; the finishing pass renders both after `mf_art_end`, the one render
 * point of the knowledge stamps. */
typedef enum { PCREC_KS_MARK_DEFINE, PCREC_KS_MARK_INIT } PcrecKsMark;
void pcrec_emit_ks_mark(StrBuf *c, PcrecKsMark m);
/* The two lines those marks stand for, `value` being the stamp's text
 * (src/gen/emit_dfa.c, the `rx_info` writer's own spelling of them). */
void pcrec_emit_findings_line(Ctx *cx, StrBuf *c, PcrecKsMark m, const char *value);
/* [MEASURE-SET] M0 the `<PREFIX>_MEASURES` / `.measures = …` pair, written
 * right after the findings pair at the same two marks (measure_sets.md §3.5). */
void pcrec_emit_measures_line(Ctx *cx, StrBuf *c, PcrecKsMark m, const char *value);
/* [XARCH-DEV] P1: resolves the CPU target set the flag word and the
 * `-fmemfn-simd=` list text select and checks it (every token through the
 * kit's parser, one family, one member for now). 0, or 1 with the refusal
 * text in err[0..n) — the kit's own where the kit refused. The CLI calls it
 * at option parse, `pcrec_compile` before any pass. */
int pcrec_memfn_simd_check(uint64_t flags, const char *list, char *err, size_t n);
/* [XARCH-DEV] U3: derives the compile's one CPU target onto `Ctx.cpu_target`
 * (src/gen/memfn_targets.c), once per attempt before anything reads it. */
void pcrec_memfn_target_derive(Ctx *cx);
uint32_t pcrec_memfn_art_includes(Ctx *cx);   /* the kit art's MF_INC_* facts */
/* [MEMFN] RQ-1: validates `opt->memfn` (the `--memfn=` string) with the
 * kit's `mf_opts_check` and refuses the compile with the kit's own text. */
void pcrec_memfn_opts_check(Ctx *cx);
/* Asks the kit which price it compares searches in (`Ctx.search_price`), once per
 * attempt, after the string was checked and before any fact is derived. */
void pcrec_memfn_price_derive(Ctx *cx);
/* [WINDOW-E1] Builds this attempt's analysis object into `Job.analysis`
 * (src/gen/memfn_sites.c): every findings query's offer mapped onto the
 * kit's `mf_analysis`, its invariant checked. Called by `compile_driver`
 * once per attempt, right after `pcrec_find_resolve`; records no ask and
 * refuses nothing a reader's ask would not. */
void pcrec_memfn_analysis_build(Ctx *cx);
/* [MEASURE-SET] Builds the measurement-set view this attempt's kit art is
 * handed into `Job.mf_ms` (src/gen/memfn_sites.c): a part's inherited view,
 * else the harness lever's set, else the `kit.` rows of `Job.meas`. Called
 * by `compile_driver` once per attempt, right after `pcrec_meas_resolve`. */
void pcrec_memfn_measures_build(Ctx *cx);
/* [K50]/[UTF-VALID] The caller-startpos entry prologue: the startpos-guard
 * axis's value (refuse / nothing / align) and then the `-futf-check`
 * precheck, at the four sites that take a caller's position. `anchored`
 * picks the align form: a search seeks, a match-here entry answers -1. */
void pcrec_emit_startpos_guard(Ctx *cx, StrBuf *c, const char *indent,
                               const char *posvar, const char *subjvar,
                               const char *lenvar, bool anchored);
/* [UTF-VALID] Is the subject check emitted in this artifact (the flag, on an
 * encoding with ill-formed byte strings)? src/gen/emit_dfa.c. */
bool pcrec_utf_check_on(Ctx *cx);
/* [FINDALL-NEXT] Does the caller-position prologue above write anything on
 * this artifact (a search's, unanchored)? Where it does not, a search entry
 * has nothing the find-all iterator skips, so it stays one function and the
 * iterator calls it (findall_iter.md §2.2). src/gen/emit_dfa.c. */
bool pcrec_startpos_prologue_on(Ctx *cx);
/* [K73] What a site does when offset 0 is not a character start: a search
 * SEEKs the next start, an anchored match-here entry answers NOMATCH, an
 * attempt loop SKIPs the attempt. See `pcrec_emit_start_zero`. */
typedef enum {
    PCREC_START0_SEEK,
    PCREC_START0_NOMATCH,
    PCREC_START0_SKIP,
    /* [K82] the SIBLING MODE: the same predicate advancing `posvar` to the
     * next character start from wherever it is, not only from offset 0, and
     * for every pattern, nullable or not (the handoff's round-up,
     * docs/design/literal_scan/litscan_k82h.md §1.4 (e)). Bounded by the predicate's own
     * `>= len` clause and by nothing else. */
    PCREC_START0_ROUNDUP
} PcrecStart0;
/* [K73] The offset-0 start rule, emitted by src/gen/emit_dfa.c and called
 * from BOTH emitters — one derivation over the backend's start predicate.
 * Emits nothing under an encoding that restricts no position, or for a
 * pattern that cannot match empty. Unconditional in `-fno-startpos-guard`. */
void pcrec_emit_start_zero(Ctx *cx, StrBuf *c, const char *indent,
                           const char *posvar, const char *subjvar,
                           const char *lenvar, PcrecStart0 act);

/* [OPT-DIAL] THE DIAL'S PINNED POLICY TABLE (src/core/tune.c, which is its
 * ONE home; the contract is docs/spec/tuning.md §5).
 *
 * ONE ROW PER POSITION. Every value cell uses 0 as the EM-DASH SENTINEL —
 * "the dial does not touch this axis at this position" — and each consuming
 * SITE resolves the sentinel against its own built-in default, so this type
 * does not become a second home for `PCREC_SIZE_TERM_THRESHOLD`,
 * `VM_INLINE_CHAIN_MAX_BYTES` or the materiality bar. */
typedef struct {
    int         pos;                  /* −2..+2, PCREC_TUNE_* */
    const char *token;                /* the closed five-token set; the stamp's value */
    int         size_term_bar;        /* [ART-SIZE] ladder materiality bar, PERCENT */
    long long   size_term_threshold;  /* [ART-SIZE] ladder trigger, emitted CODE bytes */
    long long   vm_inline_chain_max;  /* [CC-DIFF] VM entry-chain size term, bytes */
    PcrecDenyWrite deny;              /* what the position DENIES (public + internal) */
    /* [ENTRY-TABLE] E1 the part-layout PRESETS (docs/spec/tuning.md §5.4):
     * the control values this position supplies where the caller set none,
     * in `pcrec_options`' own encoding (0 = the em-dash: no preset). */
    int         part_residual;        /* PCREC_PART_UNSET/_AUTO/_SHARED/_INLINE */
    int         part_inline_rank;     /* PCREC_PART_RANK_* */
    uint32_t    part_layout;          /* one PCREC_PART_* slot per class */
} PcrecTuneRow;

bool                pcrec_tune_valid(int tune);

const char         *pcrec_tune_token(int tune);

int                 pcrec_tune_parse(const char *s, int *out);

/* [REVW.4] wave 4 (L2-L2-7): the dial's five mnemonic aliases as one
 * comma-separated menu, rendered from TUNE_TABLE. D103 makes `tune.c` the
 * dial's one home, and the CLI's own `--tune` diagnostic used to hand-type
 * the same five words — a second spelling of a table that already exists.
 * `pcrec_enc_names`' shape exactly, bound and all. */
void                pcrec_tune_names(char *buf, size_t cap);

/* [REVW.4] wave 4 (L2-L2-7): the `vm_entry_shape` rung names, the one home
 * both `src/gen/emit_vm.c`'s stamp ladder and `cli/main.c`'s menu read. */
const char         *pcrec_vm_entry_shape_name(int shape);
void                pcrec_vm_entry_shape_names(char *buf, size_t cap);

int                 pcrec_tune_size_term_bar(int tune);

long long           pcrec_tune_size_term_threshold(int tune);

long long           pcrec_tune_vm_inline_chain_max(int tune);

PcrecDenyWrite      pcrec_tune_deny(int tune);

/* [ENTRY-TABLE] E1 the position's part-layout PRESET cells, in
 * `pcrec_options`' own encoding; 0 is the em-dash (no preset value). */
int                 pcrec_tune_part_residual(int tune);
int                 pcrec_tune_part_inline_rank(int tune);
uint32_t            pcrec_tune_part_layout(int tune);


/* ---- enc -- defined under src/enc/ -----------------------------------
 *
 * The encoding seam publishes through its OWN header, `enc/enc.h`, so
 * nothing is declared here today. The group is kept rather than omitted
 * so the order above reads complete and a future `enc` declaration has a
 * place to go. */


/* ---- parse -- defined under src/parse/ ------------------------------*/

/* ---- [DD-13b.W1.3] THE COMPOSER (src/parse/rxt_compose.c) --------------
 *
 * Binds every FILE reference the parse deferred, injecting each named
 * definition into the caller's tree as `A_REP{0,0}(A_CAP{base}(body))` —
 * the shape `(?(DEFINE)…)` already desugars to (`mod_recursion.c:418`), so
 * no downstream pass gains a line for it.
 *
 * WHERE IT RUNS IS FORCED FROM BOTH SIDES (w1_impl §2.1): AFTER
 * `pcrec_parse`, because it needs the caller's `ncap`, `named_groups` and
 * resolved references; BEFORE `pcrec_callgraph_build` absolutely, because
 * that pass is the only writer of `u.call.body` and is driven from
 * `u.call.target` over the FINAL tree; and before `pcrec_altcls` so an
 * injected definition gets the same optimization every other subtree gets.
 *
 * A NO-OP WHEN `cx->defs` IS NULL OR EMPTY, by an early return — every
 * artifact pcrec emits without `--source` is byte-identical to before this
 * file existed, which is what the identity gate's comparison (A) checks.
 *
 * Returns the (possibly new) root. Refuses through `pcrec_ctx_fail` exactly as
 * every other parse-tier pass does. */
Ast *pcrec_rxt_compose(Ctx *cx, Ast *root);

/* ---- [FINDINGS] B2 ANALYSIS RESOLUTION (src/parse/rxt_find.c) ----------
 *
 * `pcrec_find_chain_build` turns a bundle NAME into the chain a compile reads
 * its rates from (docs/design/findings/design.md §4.3): S1 `s1` (may be
 * NULL), S2 each `-I` directory of the NULL-terminated `dirs` (may be NULL),
 * S3 the store, `include_next` on a self-include, the built-in `default` as
 * the terminal by identity. `name` NULL gives `[default]`. Every link is
 * COPIED into `a`. Returns 0, or -1 with `err` filled; `notes` prints §9's
 * non-fatal notes (an `-I` file that falls through) to stderr.
 *
 * `pcrec_find_resolve` is the compile's caller: it takes S1 from
 * `analysis_source` (parsed in the no-filesystem mode) or the `--source`
 * file (`cx->defs->file`), builds the chain into this attempt's
 * `Job.find.chain`, and refuses through `pcrec_ctx_fail`. `notes` is true on
 * the first attempt only, so a retry prints nothing twice. */
int  pcrec_find_chain_build(Arena *a, const char *name, const RxtSource *s1,
                            const char *const *dirs, bool notes,
                            PcrecFindChain *out, pcrec_error *err);
void pcrec_find_resolve(Ctx *cx, bool notes);

/* ---- [MEASURE-SET] M0 the measurement set (src/core/measures.c;
 * docs/design/measure_sets.md §2-§3, docs/spec/measures.md). The kind's own
 * parse, checks and views are src/core/ks_measures.c's (libc-only).
 *
 * `pcrec_meas_find` resolves `ref` (`NAME`, `NAME@REV` or a FILE, by
 * spelling alone: the kind row's `name-else-file`) over the `-I` list `dirs`
 * (stop S2, `DIR/<NAME>.measures.tsv`, the file's header id equal to NAME)
 * and the embedded store (S3), applying §3.3's (id, rev) shadow rule to a
 * set read from a file; `ref` NULL is the build's DEFAULT (the `idk` class's
 * `DEFAULTS` row), and `out->set` stays NULL when the build has none.
 * `out->stop` names where it landed. Every allocation is `a`'s. 0, or -1
 * with `err` filled.
 *
 * `pcrec_meas_resolve` is the compile's caller (`pcrec_options.measures`/
 * `measures_dirs`), once per attempt, into `Job.meas`/`meas_stamp`; it
 * refuses through `pcrec_ctx_fail`. A compound part resolves nothing: it
 * takes its walk's (`PcrecEmitIn.meas`). The store accessors serve the listing
 * and the checks: entry `i` of `pcrec_meas_store_count()`, its `<id>@<rev>`
 * name, its pre-parse and its embedded TEXT (both cell-less), and the
 * committed file's cell count; `pcrec_meas_default_for` is the class a set
 * is the default of, or "". */
typedef struct {
    const KsMeasSet *set;
    const char      *stop;
} PcrecMeasHit;
int pcrec_meas_find(Arena *a, const char *ref, const char *const *dirs,
                    PcrecMeasHit *out, pcrec_error *err);
void pcrec_meas_resolve(Ctx *cx);
size_t pcrec_meas_store_count(void);
const char *pcrec_meas_store_name(size_t i);
const KsMeasSet *pcrec_meas_store_set(size_t i, const char **text, size_t *len);
size_t pcrec_meas_store_file_cells(size_t i);
const char *pcrec_meas_default_for(const KsMeasSet *set);

/* ---- [KNOW-SRC] the knowledge kinds' ROWS (src/parse/ks_analysis.c,
 * src/parse/ks_lib.c) and their TABLE (src/core/ksrc_kinds.c, the library
 * tier; docs/design/measure_sets.md rev 3 §9.2). The resolver they drive is
 * src/core/ksrc.h's, which includes nothing of this header. `pcrec_ks_kind`
 * is the table's lookup by kind name, NULL for no such kind. */
extern const KsKind pcrec_ks_analysis;
extern const KsKind pcrec_ks_lib;
/* [KNOW-SRC] K3: the analysis kind's ITEM handle, what its two views
 * (`write_canonical`/`write_decoded`, §9.6) read: the parse a bundle was
 * read from and the bundle's name (a compiling file may define several). */
typedef struct {
    const RxtSource *src;
    const char      *bundle;
} PcrecKsAnalysisItem;
extern const KsKind *const pcrec_ks_kinds[];
const KsKind *pcrec_ks_kind(const char *name);

int pcrec_hexval(int c);   /* src/parse/parse.c — the one hex-digit decode site */

Ast *pcrec_parse(Ctx *cx);                          /* src/parse/parse.c */

Ast *pcrec_parse_info(Ctx *cx, AltInfo *info);      /* PARSE-1; info may be NULL */

/* PARSE-1: the MODULE CALLBACK. Parses a nested body and stops AT its
 * terminator without consuming it — the caller consumes its own `)` and owns
 * its own unterminated-construct diagnostic. Do NOT hand a module
 * pcrec_parse_info instead: that one requires end-of-pattern and ctx_fails on
 * `)`. info may be NULL. */
Ast *pcrec_parse_body(Ctx *cx, AltInfo *info);


/* ---- ir -- defined under src/ir/ ------------------------------------*/

/* [OPT-4] `collapse` builds the COUNT-COLLAPSED language — every counted
 * repeat lowered as `X{min(m,1),}` — and is true ONLY where this machine's
 * sole customer is the VM hybrid's prefilter (docs/design/
 * prefilter_count_independence.md §3). It also RESETS `nfa->n`, so the same
 * `Nfa` can be measured exact and then rebuilt collapsed in place. */
/* [UCP] U3 T4 row 1's fact: does `root` hold a context set this encoding
 * cannot express byte by byte, so that no all-byte DFA is exact? The first
 * such `A_CTX` (its `reg_at` is the diagnostic's offset), or NULL. */
const Ast *pcrec_island_needed(Ctx *cx, const Ast *root);
/* Does node `a`, an `A_CTX`, read a set this encoding cannot express byte by
 * byte? The test `pcrec_island_needed` asks of every node (src/ir/nfa.c). */
bool pcrec_island_node(const Ctx *cx, const Ast *a);
/* [UCP] U3 the leftmost start anchor of `root` (`\G`, `^`, `\A`,
 * `(?m)^`: what `pcrec_nfa_has_start_anchor` finds in an NFA), or NULL. Selection's
 * `island` row reads it (src/opt/select_engine.c). */
const Ast *pcrec_start_anchor_of(const Ast *root);
/* The records of a build that lowers no end-mark tail: by its `look`, and
 * the island build's (ERASE: 6.1's island row excludes the product). */
extern const NfaLower pcrec_nfa_lower_erase;
extern const NfaLower pcrec_nfa_lower_product;
extern const NfaLower pcrec_nfa_lower_island;
void pcrec_build_nfa(Ctx *cx, Ast *root, Nfa *nfa,  /* src/ir/nfa.c */
                     bool reverse, bool collapse, const NfaLower *lower,
                     bool optional);
/* K179 the NFA state cap's arrival, one row of src/ir/dfa.c `decline_kinds[]`
 * (never returns); `optional` is the NFA's machine's. */
void pcrec_nfa_cap_decline(Ctx *cx, bool optional, long long limit)
    __attribute__((noreturn));
/* [CHECKERS] U3 step 3 SITE A's arrival (src/ir/dfa.c): the lower bound
 * `lb` crossed the cells budget `limit`; the `lookaround-cells` row of
 * `decline_kinds[]`, mandatory, never returns. */
void pcrec_look_lb_decline(Ctx *cx, long long limit, long long lb)
    __attribute__((noreturn));
/* Adds `n` to the attempt's element count (`Ctx.subset_elems`) for machine
 * `d` and declines `d` over either element limit (src/ir/dfa.c): the cells of
 * a checker's table, which stays to the attempt's end (src/opt/dfamemo.c). */
void pcrec_subset_charge(Ctx *cx, const Dfa *d, long long n);
/* [ENG-TDFA] src/ir/dfa.c's interned-tuple table (`IdTab`) for a pass outside
 * it: equal tuples of ints get one id, from 0 in order of arrival, each new one
 * charged by its length to `d`'s budget. Arena. `pcrec_tuples` gives them all:
 * tuple i is the cells `(*off)[i]` .. `(*off)[i + 1]`. */
typedef struct PcrecTuples PcrecTuples;
PcrecTuples *pcrec_tuples_open(Ctx *cx, const Dfa *d);
int pcrec_tuple_id(PcrecTuples *t, const int *v, int len);
const int *pcrec_tuples(const PcrecTuples *t, const int **off, int *n);
/* Runs `body(cx, arg)`, work on machine `d`, so that a limit it crosses
 * declines `d` (false) instead of refusing the compile, where `optional`;
 * a mandatory one runs bare (src/ir/dfa.c). */
bool pcrec_decline_framed(Ctx *cx, Dfa *d, bool optional,
                          void (*body)(Ctx *, void *), void *arg);
/* Renders the attempt's recorded decline arrival (`Ctx.decline`) as its
 * row's WHY with `prefix` in place of "dfa overflowed: " into `buf`; ""
 * when none was recorded. */
void pcrec_decline_render(const Ctx *cx, char *buf, size_t n, const char *prefix);
/* The recorded arrival's site for the `decline=product` trace line: "lb"
 * or "cells" for the lookaround budget's own arrivals, else the
 * `decline_kinds[]` row's name; NULL when none was recorded. */
const char *pcrec_decline_site(const Ctx *cx);
/* The limit the last optional build crossed (`Ctx.crossed`), as a clause: its
 * value, what it counts and the option that raises it, where one does. An
 * internal error where none was crossed. */
const char *pcrec_decline_limit_text(Ctx *cx);
/* The erase bit a build records for a node lowered by `row` under the
 * build's record `lower` (checkers.md §2.1, "the erase column is DERIVED"):
 * from the row's DFA-host column and the record's `look`. Every host today
 * lowers the node to an epsilon, a superset, so `NFA_ERASED_LOOK` whatever
 * `lower` says; the checker host (U2's mechanism) is the one host whose
 * erase the record decides. No `default:`, so the new host is a -Wswitch
 * decision (mrl.c:18-24's rule). */
static inline unsigned pcrec_look_erased(const PcrecLookRow *row,
                                         const NfaLower *lower)
{
    switch (row->dfa_host) {
    case LOOK_DFA_CTX:
    case LOOK_DFA_NONE:
        return NFA_ERASED_LOOK;
    case LOOK_DFA_CHECKER:   /* the one host whose erase the record decides */
        switch (lower->look) {
        case NFA_LOOK_ERASE:   return NFA_ERASED_LOOK;
        case NFA_LOOK_PRODUCT: return 0;
        }
    }
    return NFA_ERASED_LOOK;
}
/* D164 B3 the thread distance as NFA state (endmark.md §R.1.2): rebuilds
 * `nfa` in place as its reachable pairs (state, d), d in 0..maxd, where a
 * `tail` byte steps d by one and each N_ACCEPT reports its pair's d
 * (`NState.dist`). `start` and `anch_start` map to their d = 0 pairs.
 * Returns the largest d reached, or -1 (the machine unusable) where a tail
 * byte would pass `maxd`. */
int pcrec_nfa_mark_distances(Ctx *cx, Nfa *nfa, int maxd);

/* [CHECKERS] U2e the wrap's GATE, an input (checkers.md §3.1): COMPILE is
 * the artifact's, decided by the compile's own
 * `pcrec_startgate_node_needed` and self-checked against the NFA it wraps;
 * NONE builds no character-boundary gate and checks nothing, the checker
 * build's, whose suffix machine is stepped only at the character boundaries
 * of valid input (a body's encoding cannot begin mid-character). */
typedef enum { PCREC_WRAP_GATE_COMPILE, PCREC_WRAP_GATE_NONE } PcrecWrapGate;
void pcrec_nfa_wrap_unanchored(Ctx *cx, Nfa *nfa, PcrecWrapGate gate);   /* lowest-priority start self-loop */

/* Does `nfa` hold a start anchor: `^`, `\A`, `(?m)^` or `\G`? A fact, not a
 * route: which scan such a pattern takes is src/opt/scan_choice.h's. */
bool pcrec_nfa_has_start_anchor(const Nfa *nfa);
/* Does `nfa` hold a `\G`, the one start anchor that names the caller's start? */
bool pcrec_nfa_has_gstart(const Nfa *nfa);
/* [CHECKERS] U2e-2 R4 (checkers.md (b) "Reads", r167 D5): THE BYTE REACH of
 * one side of a product build: the widest `side` checker's
 * `PcrecChkMachine.reach` (measured on the BUILT body, so a fact of the
 * encoding's lowering), -1 when one is unbounded, 0 with none. The ONE fold
 * per side: the priming walk's `before` (CHK_CONSUMED); CHK_UPCOMING has
 * no src reader since the resolve floor was deleted (lane u2e2b5, r173b
 * NETS-1; product_check's R4 agreement check reads it). Not the CHARACTER reach (`pcrec_look_reach_chars`): two questions. */
int pcrec_nfa_side_reach(const Nfa *nfa, ChkSide side);

/* [ENG-ABS] `root` and `optional` are PARAMETERS rather than a second
 * construction. `root` used to be `nfa->start` implicitly; every call site now
 * states which start state its machine is rooted at, which is the whole of
 * what makes the anchored MATCH-HERE machine a parameter of this function and
 * not a copy of it. `optional` is documented on `Dfa.optional`. */
void pcrec_build_dfa(Ctx *cx, Nfa *nfa, Dfa *dfa,   /* src/ir/dfa.c */
                     bool prune, bool reverse, int maxstates, int maxcells,
                     int root, bool optional);

/* [NEVER-MATCH] the machine-level never-match proofs (src/ir/dfa.c): no
 * run-reachable view accepts; the unanchored pair admits no match. */
bool pcrec_dfa_accepts_nowhere(const Dfa *d);
/* [CHECKERS] U2b PR-4's accessor pair (checkers.md §3.2 item 5): view
 * `u` of state `s` accepts (truth), and the distance in bytes its accept
 * reports (0 on every checker-free machine). Every reader of `adist` goes
 * through these from its first line. */
bool pcrec_dfa_view_accept(const Dfa *d, int s, int u);
int  pcrec_dfa_view_adist(const Dfa *d, int s, int u);
/* [CHECKERS] r153 REV-EDGE the EDGE ACCEPT of view `u` of state `s`
 * (checkers.md §3.4): the distance its accept reports when read at the
 * reverse walk's termination at subject position 0, or -1 for no accept
 * there. Equals `accept ? adist : -1` on every machine without the column. */
int  pcrec_dfa_view_edge(const Dfa *d, int s, int u);
/* [CHECKERS] U2e-2 r175 ANSWERS-2: marks every view a REVERSE run of `d`
 * can read in `read` (`d->n` bytes, zeroed by the caller): the population
 * `dist_accepts` is a fact about (src/ir/dfa.c). `pt` is the build NFA's
 * priming table (`Nfa.prime`), whose rows decide which start-index cells a
 * run can start in (K178). */
void pcrec_dfa_edge_views(Ctx *cx, const Dfa *d, const PcrecPrime *pt,
                          uint8_t *read);
/* [CHECKERS] U2d the reverse machine's two phases (checkers.md §3.9;
 * `DState.phase`) and the switch's accessors: the phase of state `s`, and
 * the RESOLVE twin `SW` takes `s` to, -1 = STOP (no twin: dead, a RESOLVE
 * state, or a machine without the phase). */
enum { PCREC_PHASE_ADMIT, PCREC_PHASE_RESOLVE };   /* ADMIT is the zero */
static inline int pcrec_dfa_phase(const Dfa *d, int s) { return d->st[s].phase; }
static inline int pcrec_dfa_twin(const Dfa *d, int s) { return d->st[s].twin - 1; }
/* [ENG-TDFA] RF-4 true when some step of `d` runs an operation list */
bool pcrec_dfa_has_ops(const Dfa *d);
bool pcrec_dfa_pair_matches_nothing(const Dfa *fd, const Dfa *rd);
/* [CHECKERS] U2c-3 the START-INDEX COLUMN's one accessor (checkers.md
 * §3.6): the start state of `d` for priming row `row` (0 when the build has
 * no consumed-side checker, or when nothing was consumed) and previous-byte
 * context atom `u`; -1 = dead. A row out of range is an internal error. */
int  pcrec_dfa_seed_of(Ctx *cx, const Dfa *d, int row, int u);
/* [FLIP-LOSSES] arch RM-1 THE SEED-IMAGE ITERATOR: every start cell of `d`,
 * one per call of `pcrec_dfa_seed_iter_next`: each context atom `u` in
 * turn, and for it every start-index column row (`pcrec_dfa_seed_rows`,
 * read through `pcrec_dfa_seed_of`), then, when the caller opted in, the
 * `\G` family's cell `s1g[u]` (reported at row 0, `gstart` set) when built by
 * `pcrec_dfa_seed_iter_g`. ORDER is atom-major, the `\G` cell after its
 * atom's rows: precondition (8)'s message names the first failing cell in
 * this order; diagnostic only, bound by no check. Every cell is yielded, dead
 * ones (`state < 0`) included: a filter (live, dead, reachable) is the
 * caller's, never the iterator's.
 *     for (PcrecSeedIter it = pcrec_dfa_seed_iter(d);
 *          pcrec_dfa_seed_iter_next(cx, d, &it); ) ... it.state ...
 * `u`, `row`, `state` and `gstart` are the yielded cell; `k`, `rows` and
 * `with_g` are the cursor's own: do not read or write them. `d` in `_next`
 * must be the machine given to the constructor (`rows` is cached from it). */
typedef struct {
    int  u, row, state;
    bool gstart;
    int  k, rows;
    bool with_g;
} PcrecSeedIter;
PcrecSeedIter pcrec_dfa_seed_iter(const Dfa *d);
PcrecSeedIter pcrec_dfa_seed_iter_g(const Dfa *d);   /* plus the `\G` cells */
bool pcrec_dfa_seed_iter_next(Ctx *cx, const Dfa *d, PcrecSeedIter *it);
/* [CHECKERS] U2c-3 the machine-fact record's readers (`PcrecDfaFacts`). */
/* `primed`: some start-index column row past 0 differs from row 0 (a
 * constant column is not primed, whatever the checker list holds). */
bool pcrec_dfa_primed(const Dfa *d);
static inline bool pcrec_dfa_resolves(const Dfa *d) { return d->facts.resolves; }
static inline bool pcrec_dfa_dist_accepts(const Dfa *d) { return d->facts.dist_accepts; }
/* [CHECKERS] U2e ACCEPT-UNIFORM (checkers.md's carried row): true when
 * state `st`'s accept OUTPUT (accept, `adist`, the EDGE accept: the one
 * compare `pcrec_dview_accept_cmp`) is the same under every class view, so
 * it does not depend on the next byte. The one home of the question the
 * scan-edge pass (`class_invariant`) and the stay skip (`state_acc_varies`)
 * both ask: on a product machine `adist` can differ per view while
 * `accept` agrees. */
static inline bool pcrec_dstate_accept_uniform(const Dfa *d, const DState *st)
{
    for (int u = 1; u < d->natoms; u++)
        if (pcrec_dview_accept_cmp(&st->up[u], &st->up[0]) != 0) return false;
    return true;
}
/* [CHECKERS] U2e THE DECLINE READERS (checkers.md §3.10, "DECLINE is a
 * machine FACT, read by every site"): each site whose form is exact only
 * on a machine WITHOUT a hazard names itself here, and `decline_rows[]`
 * (src/ir/dfa.c) declares which member of the machine-fact record that
 * hazard is. A site asks `pcrec_dfa_site_declines(d, SITE)` of the machine
 * its form runs, never a fact of its own choosing (rev 2 read `primed` for
 * rev-end and cover, the wrong member for both). */
typedef enum {
    PCREC_DSITE_RESEED,        /* a NEXT form that RE-SEEDS mid-subject (`reseeds`) */
    PCREC_DSITE_WINDOW_RESEED, /* the window offer's RESEED alternative */
    PCREC_DSITE_PINNED,        /* RECOVER `pinned`: every live seed accepts */
    PCREC_DSITE_LANDING,       /* RECOVER `landing`: an unseeded machine (L3) */
    PCREC_DSITE_SCAN_HEAD,     /* a seed may head a scan edge (over-answers) */
    PCREC_DSITE_REV_END,       /* LOCATE `rev-end`: a walk with no RESOLVE phase */
    PCREC_DSITE_COVER_ENTRY,   /* LOCATE `cover` C6: one entry row from `s1u[]` */
    PCREC_DSITE_COVER_ACCEPT,  /* LOCATE `cover` C5: the walk depth is the end */
    PCREC_DSITE_LANDMARK,      /* [CHECKERS] U2e-2 R5: the landmark verify (adfa),
                                  at its BUILD gate (`pcrec_lmwalk_admits`) */
    PCREC_DSITE_HAT_RESEED,    /* [CHECKERS] U3 3d-B: the DFA hat's one-byte reseed
                                  (`dfa_reseed_exact`, a premise) */
    PCREC_DSITE_N
} PcrecDeclineSite;
/* True when the site's form must not run on `d`: the machine has the
 * hazard `decline_rows[site]` declares. */
bool pcrec_dfa_site_declines(const Dfa *d, PcrecDeclineSite site);
/* The site's row name, for traces and checks. */
const char *pcrec_dfa_site_name(PcrecDeclineSite site);
/* [CHECKERS] U2e a DEAD cell in the start-index column (checkers.md §3.10's
 * dead-start row): some priming row's start state for some context atom is
 * dead. False on a machine with no column (its column is `s1u[]`, which the
 * emitter's seed-table readers ask themselves). */
bool pcrec_dfa_seedcol_has_dead(const Dfa *d);
/* [CHECKERS] u2efix (r164 R-6) the start-index column's rows a start is
 * read from: `nprime` on a primed machine, else 1. `> 1` is "the start
 * depends on more than the byte before"; the one spelling of it. */
int  pcrec_dfa_seed_rows(const Dfa *d);
/* [CHECKERS] U3 step 1 SEED-FACT-ACCESSORS (r189 F4): the seed facts, one
 * home each (src/ir/dfa.c), read by the emitter and known.c.
 * `needs_seed`: the one-byte family `s1u[]` varies over context atoms;
 * `needs_gseed`: the `\G` family `s1g[]` differs from `s1u[]`;
 * `boundary_start`: a boundary `s0` other than the interior one;
 * `start_beyond_seed`: boundary_start, or primed;
 * `start_from_context`: needs_seed || start_beyond_seed;
 * `interior_seeded`: needs_seed || primed (an interior start's context). */
bool pcrec_dfa_needs_seed(const Dfa *d);
/* [CHECKERS] U3 3d-B R-1: does a NEXT row's restart WRITE the scan's state
 * (a reseed at the landing)? The ONE predicate of the four sites that must
 * agree on it: the reseed's own guard, the candidate landing, and the two
 * mirrors of precondition (8) (src/gen/emit_dfa.c). */
bool pcrec_dfa_reseed_writes(const Dfa *d);
/* [CHECKERS] U3 3d-B R-2 the machine fact `s0-fresh` of a primed forward
 * machine over its priming table (src/ir/dfa.c, the walk and its charge);
 * computed once at `pcrec_build_min_dfa`, stored in `PcrecDfaFacts`. */
bool pcrec_dfa_s0_fresh(Ctx *cx, const Dfa *d, const PcrecPrime *pt);
bool pcrec_dfa_s0_fresh_over_budget(Ctx *cx, const Dfa *d, const PcrecPrime *pt);
bool pcrec_dfa_needs_gseed(const Dfa *d);
bool pcrec_dfa_gseed_varies(const Dfa *d);
bool pcrec_dfa_boundary_start(const Dfa *d);
bool pcrec_dfa_start_beyond_seed(const Dfa *d);
bool pcrec_dfa_start_from_context(const Dfa *d);
bool pcrec_dfa_interior_seeded(const Dfa *d);
/* [CHECKERS] u2efix (r164 R-1) every interior start dead: no start-index
 * column cell (every row, every context atom; `s1u[]` on a machine with no
 * primed column) is live. The "every start dead" question's one home. */
bool pcrec_dfa_interior_dead(const Dfa *d);
bool pcrec_dfa_starts_only_at_0(Ctx *cx, const Dfa *d, const PcrecPrime *pt);
/* [CHECKERS] U2c-3 THE PRIMING WALK (checkers.md §3.6; its build-site row
 * `pcrec_bs_priming_*`, src/opt/dfamemo.c): writes `nfa->prime`, the
 * priming table of `nfa`'s consumed-side checkers (each already built; NULL
 * when none is consumed-side) with the projection's walk table, its rows
 * capped at `maxrows` and rows x classes at `maxcells`, each row tested AT
 * INTERNING. It runs for HOST machine `host` and an overflow declines with
 * the host's kind through the one decline exit (r161 IDENTITY-1): a
 * mandatory host refuses the compile, an OPTIONAL one declines (returns
 * false, `host->overflowed` set, `nfa->prime` left NULL), whatever order
 * the builds over the Nfa run in. */
bool pcrec_prime_walk(Ctx *cx, Nfa *nfa, int maxrows, int maxcells,
                      Dfa *host, bool optional);

/* The value `DState.tr[]` carries for "dead" (no successor). [CHECKERS]
 * U2c-2: no longer what `intern` returns to an overflowed optional machine
 * (an overflow leaves the build through its decline frame); the island
 * machine's never-stepped non-ASCII byte column (dfa.c) still holds it. */
enum { PCREC_DFA_DEAD = -1 };

/* [DFA-MIN-FAST] PR-1 THE PARTITION-REFINEMENT PRIMITIVE (src/ir/partition.c;
 * docs/design/dfa_engine/min_fast.md §"The primitive", contract clauses (a)-(e) in the
 * file's header). A refinable partition of the elements 0..n-1 over
 * `pcrec_partition_words(n)` ints the caller owns. Invariant: no block is
 * empty, so nb <= n. */
typedef struct {
    int  n, nb;          /* elements; blocks in use */
    int *elem, *loc;     /* elements grouped by block; each element's position */
    int *blk;            /* each element's block */
    int *first, *past;   /* each block's [first, past) range in elem */
    int *nmark, *touched; int ntouched;   /* marks per block; blocks with marks */
} PcrecPartition;

size_t pcrec_partition_words(int n);   /* ints of storage for n elements AND n blocks */
void   pcrec_partition_init(PcrecPartition *p, int n, int *storage);   /* one block */
void   pcrec_partition_mark(PcrecPartition *p, int e);   /* IDEMPOTENT until the next split */
void   pcrec_partition_split(PcrecPartition *p);
void   pcrec_partition_refine_by(PcrecPartition *p, const int *members, int k);   /* mark all, split */
int    pcrec_partition_canon(const PcrecPartition *p, int *out);   /* blocks ranked by LOWEST element; returns the count */

/* The coarsest partition of 0..n-1 that refines `init` and is stable under
 * the labelled PARTIAL function given as m transitions (tail, label, head);
 * labels are opaque ints 0..nlabel-1 the caller interns, an unused one makes
 * no cord. Its RESULT assumes at most one transition per (tail, label); any
 * input whose ids are in range (init[e] < ninit, label[t] < nlabel, tail[t]
 * and head[t] < n) is memory-safe; an out-of-range id is a heap overflow and
 * is NOT checked (one caller, ids in range by construction). Writes the canonical numbering; allocates from `sc`,
 * the caller's innermost open scope. */
typedef struct {
    int n;  const int *init;  int ninit;   /* initial block of each element, 0..ninit-1 */
    int m;  const int *tail, *label, *head;  int nlabel;
} PcrecRefineIn;
int pcrec_refine_coarsest(Scope *sc, const PcrecRefineIn *in, int *block_of);

/* The one strongly-connected-components primitive (src/ir/scc.c): fills
 * `comp[]` (n cells) component by component, successors first, and
 * `coff[0..count]` (n + 1 cells) with each component's start, over the CSR
 * edges `eoff[0..n]`/`edst`; returns the count. */
int pcrec_scc(Ctx *cx, int n, const int *eoff, const int *edst, int *comp, int *coff);

/* The work record of one finished walk (src/core/compile.c): under
 * `PCREC_WALK_TRACE` (stderr; unset or `0` writes nothing) one
 * `WALKWORK <walk> n=<states> steps=<states expanded>` line. A count, so the
 * growth witness that reads it (tests/resource) needs no clock. */
void pcrec_walk_trace(const char *walk, int n, long long steps);
/* Is that trace on? For a caller with several lines to print. */
bool pcrec_walk_traced(void);


/* ---- opt -- defined under src/opt/ ----------------------------------*/

void pcrec_minimize_dfa(Ctx *cx, Dfa *dfa);         /* src/opt/minimize.c */

/* [OPT-RETRY-REUSE] THE MACHINE MEMO (src/opt/dfamemo.c). The driver's retry
 * ladders re-run the whole pipeline per rung, and most rungs change nothing
 * a machine is built from — dropping the optional anchored machine, the
 * premultiplied table layout, the VM's unroll K. So the build is memoized
 * ACROSS ATTEMPTS, keyed by its inputs: `pcrec_build_min_dfa` is
 * `pcrec_build_dfa` + `pcrec_minimize_dfa` (the latter skipped on an
 * optional machine that overflowed), and when `cx->dfa_memo` already holds a
 * machine built from an identical NFA, parameters, option fields and prior
 * `subset_elems`, it restores that machine into `dfa` instead — the same
 * bytes, and the same `subset_elems` charge. Every later pass (scan edge,
 * emission) runs fresh on it. The memo's storage is its own arena, freed by
 * `pcrec_dfa_memo_free` when the compile ends. */
typedef struct DfaMemoEnt DfaMemoEnt;
typedef struct DfaMemo {
    Arena       arena;   /* every entry, keys and machines both */
    DfaMemoEnt *head;
} DfaMemo;
/* [CHECKERS] U2 THE BUILD-SITE TABLE (docs/design/checkers/checkers.md §3.1,
 * r133 BOUNDS-11 (a)): ONE declaration per `pcrec_build_min_dfa` call site
 * (the `mark_prio` probe's `pcrec_build_dfa` is driver-local, §3.3) of
 * what the build reads besides its NFA — prune and direction, the STATE CAP
 * the build is charged to, and whether the machine is MANDATORY (an
 * overflow is the artifact's overflow: `--engine=auto` declines to the VM,
 * `--engine=dfa` refuses) or OPTIONAL (an overflow is recorded on
 * `Dfa.overflowed` and the machine DECLINES). `next` is PROSE naming what
 * runs instead, for a human and the docs: no code reads it, and the "named
 * next row" form (an outcome column with a target row) waits for its first
 * reader (r147 NEXT-PROSE, D77). Its one rule, `next` set iff `optional`,
 * is checked at `pcrec_build_min_dfa`'s entry.
 * A new machine role adds an object here, never a hand argument at its call
 * site. Each object is named; no reader takes a position. */
typedef struct {
    const char   *name;      /* the site, as `PCREC_DFA_BUILD_TRACE` names it */
    /* the LIMIT COLUMNS (r147 CAP-NARROWED, checkers.md's LATER-ROWS-FIT
     * (iii)): each names a limits.def row by ID, read through
     * `pcrec_limit_value` (its raise-only override included) */
    PcrecLimitId  cap;       /* the build's states */
    PcrecLimitId  cells;     /* its states x classes (table entries) */
    bool          prune, reverse, optional;
    const char   *next;      /* an optional machine's decline, as prose (unread) */
    bool          memo;      /* may the machine memo store and restore it */
} PcrecBuildSite;
extern const PcrecBuildSite pcrec_bs_search, pcrec_bs_attempt, pcrec_bs_reverse,
    pcrec_bs_match_here, pcrec_bs_retry, pcrec_bs_revend_forward,
    pcrec_bs_revend_reverse, pcrec_bs_revend_match_here, pcrec_bs_landmark,
    pcrec_bs_checker_forward, pcrec_bs_checker_reverse,
    pcrec_bs_priming_forward, pcrec_bs_priming_reverse,
    pcrec_bs_finish_attempt, pcrec_bs_finish_search;
/* The value of limits.def row `id` for this compile: its built-in value, or
 * the compile's raise-only override where the row has one (`pcrec_options`'
 * field, 0 = the built-in). A row read by ID is declared in src/core/
 * limits.c's reader table; reading an undeclared one is an internal error. */
uint64_t pcrec_limit_value(Ctx *cx, PcrecLimitId id);
/* The same value as a signed count for a `long long` comparison, SATURATED at
 * LLONG_MAX rather than cast: a raise-only override of 2^63 or more asks for
 * "as large as the count can express", never a wrap to a negative budget
 * (r197 F1; `build_limit`, src/opt/dfamemo.c, is the `int` twin). Every
 * `long long` reader of a limit row reads this, never a cast of the above. */
long long pcrec_limit_count(Ctx *cx, PcrecLimitId id);
/* Does `o` set a raise-only `max_*` field (src/core/raise_only.def) below
 * its built-in? If so, writes the malformed-option message to `msg` and
 * answers true; the library refuses such a compile before any attempt
 * (limits.md §3.3.2¶1, match_api.md §8.2¶2; r197 F1b). */
bool pcrec_raise_only_check(const pcrec_options *o, char *msg, size_t n);
/* `PCREC_DFA_BUILD_TRACE`'s `refused` line: a MANDATORY build's overflow
 * leaves through `pcrec_ctx_fail`, so it is printed at the refusal record,
 * before the exit (an after-call hook never runs). */
void pcrec_build_trace_refused(const Ctx *cx);
/* [CHECKERS] U3 step 3 the trace's attempt marker and the driver's
 * `decline=product` line (src/opt/dfamemo.c; env-gated like the rest). */
void pcrec_build_trace_attempt(int attempt);
void pcrec_build_trace_decline(const char *site);
/* Builds and minimizes `d` over `nfa` rooted at `root` as `site` declares,
 * through the memo. */
void pcrec_build_min_dfa(Ctx *cx, const PcrecBuildSite *site, Nfa *nfa,
                         Dfa *dfa, int root);
void pcrec_dfa_memo_free(DfaMemo *m);
/* [ENG-TDFA] `--harness=finish-listing`: builds the finish of `root`'s moving
 * groups and writes it, or why there is none, to standard error
 * (src/opt/mark_finish.c). */
void pcrec_mark_finish_listing(Ctx *cx, Ast *root);
/* Gives the attempt the finish its artifact holds (`Job.finish`), where the DFA
 * is to write moving groups; nothing where it is not. A pattern whose finish is
 * declined is refused, and as a part of a compound declines the part. */
void pcrec_mark_finish_attach(Ctx *cx, Ast *root);

/* [OPT-5] THE SCAN-EDGE PASS (src/opt/scanedge.c). Runs on EVERY machine,
 * immediately after `pcrec_minimize_dfa` on that machine: it needs the
 * canonical state set, and nothing after it rebuilds a `DState`. It reads
 * `PCREC_NO_SCAN_EDGE` itself, so a denied build is byte-for-byte the
 * compiler that shipped before this row.
 *
 * [OPT-EDGE] STEP 1.1 — `prefilter_reseeds` IS PRECONDITION (8)'s INPUT, and
 * it is a parameter rather than something the pass derives because the answer
 * belongs to the EMITTER: it is axis B's own selection for this machine, asked
 * through `pcrec_dfa_scan_state_written` below. Every caller states it, and
 * the two that pass a constant say why at the call.
 *
 * [OPT-VEDGE] `end_is_exit` is the machine's DIRECTION fact the pass needs:
 * true where the walk ends at `pos == n` and never steps from an END view
 * (the forward search and anchored match-here machines), false for the
 * reverse walk, which starts there and steps from the view. */
void pcrec_scanedge_dfa(Ctx *cx, Dfa *dfa, bool prefilter_reseeds, bool end_is_exit);

/* [OPT-5 STEP 2] IS THIS STATE'S ACCEPT INDEPENDENT OF POSITION AND OF THE
 * UPCOMING BYTE? — scan-edge preconditions (2) and (3), and the start-pinned
 * search's P2, which are the same question asked by two passes. ONE
 * derivation, two readers: `src/opt/scanedge.c`'s chain membership and
 * `src/gen/emit_dfa.c`'s axis-J predicate both call this, never a local copy
 * (memory `pcrec-general-mechanisms-not-special-cases`). Stricter than STEP
 * 2's soundness needs on purpose — see the definition's own comment. */
bool pcrec_state_view_invariant(const Dfa *d, const DState *st);  /* src/opt/scanedge.c */

/* ---- [OPT-ALTCLS] alternation->class normalization (docs/dev/plan.md) ---- */

/* Runs immediately after parse and before EVERYTHING downstream (engine
 * selection, possessify/revdet/mrl, both machine builds, both emitters) --
 * the plan row's interaction note: post-merge/post-factor shapes must be
 * what those analyses see, not the alternation spelling. Returns the
 * (possibly rewritten) root; the original tree is never mutated in place and
 * the caller must PUBLISH the return value, because stage 1/2 both change
 * tree SHAPE rather than annotate existing nodes. Self-gated on
 * PCREC_NO_ALTCLS_MERGE/PCREC_NO_ALTCLS_FACTOR (cx->opt->flags), so a denied
 * build's cx->job->altcls_merges/altcls_factored stay at 0 -- the same
 * "no trace" rule possessify.c's --harness=no-possessify follows. */
Ast *pcrec_altcls(Ctx *cx, Ast *root);               /* src/opt/altcls.c */

/* [RUN-POS-SET] THE ALTERNATION OWNER (src/opt/altnf.c;
 * docs/design/alt_normal_form.md §3.3): rewrites the branch list `br[0..n)`,
 * in preference order, by the rules `rules` names and returns the new count, the
 * list rewritten in place. Exact and preference-keeping (§3.2's adjacency
 * test gates every branch it moves); allocates only new nodes; reads no
 * option (a denied rule is the caller's to leave out). `*st`, when non-NULL,
 * is ADDED to: the lists (the given one and every rest or head list the
 * procedure recursed into) in which rule M folded at least once, and the
 * rule-P and rule-S factorings made (the altcls stamps' units, §5 2b). */
typedef struct {
    bool merge;    /* rule M, sibling merge */
    bool prefix;   /* rule P, prefix factoring */
    bool suffix;   /* rule S, suffix factoring */
} PcrecAnfRules;
typedef struct {
    int merge_lists;
    int factored;
} PcrecAnfStats;
int pcrec_altnf(Ctx *cx, Ast **br, int n, PcrecAnfRules rules, PcrecAnfStats *st);

/* ---- [M4.5b] the VM engine (docs/design/backtracking_vm/engine_m4.md) ---- */

/* engine_m4.md §5.1: per-pattern engine selection as a PASS, run after parse
 * and before machine construction. Fills cx->job->fit, and ctx_fails with the
 * §5.6/D44.6 refusal when --engine conflicts with what the pattern needs. */
void pcrec_select_engine(Ctx *cx, Ast *root);        /* src/opt/select_engine.c */

/* ---- [ENG-BREP] possessification (docs/design/eng_brep_design.md §2) ---- */

/* The §2.2 rule as a pass: mark every A_REP for which no retreat into the loop
 * can produce a match the preferred path does not. A REWRITE, not an analysis
 * that returns a verdict (§2.8) — it does not observe that the loop needs no
 * frames, it MAKES the quantifier one that needs none, by setting Ast.u.rep.possessive
 * for src/gen/emit_vm.c to act on.
 *
 * ONE CALL IS THE WHOLE PASS: no verdict reads a mark, so a second call over
 * the same tree would mark nothing.
 *
 * Runs only for a VM artifact and only when the pass is allowed — see the call
 * site in pcrec_select_engine, which owns both conditions. */
void pcrec_possessify(Ctx *cx, Ast *root);           /* src/opt/possessify.c */

/* §2.2's "X admits a unique iteration" — (U1) one-unambiguous, (U2)
 * prefix-free, and non-nullable, decided on the body's position (Glushkov)
 * automaton — exported from possessify.c because the REVERSE-DETERMINISTIC rung
 * needs the identical predicate on the identical construction and a second
 * implementation of a rule that carries three measured refutations is the
 * worst possible place for this project to keep two sources of truth.
 *
 * `pcrec_uniq_scratch` arena-allocates the position state ONCE per pass; the
 * struct is deliberately opaque here because its only property a caller needs
 * is that it is reusable. `*why` names the failing condition
 * ("nullable-body", "ambiguous-body", "two-empty-ways", "not-prefix-free",
 * "model-error") or "unique-iteration" on success. Two ways that take the same
 * text and leave a group different are refused whether or not anything reads
 * the group: this entry is not told (K266; possessify's own walk is). */
void *pcrec_uniq_scratch(Ctx *cx);                   /* src/opt/possessify.c */

bool  pcrec_uniq_iteration(void *scratch, const Ast *body, const char **why);

/* [M6.4.2] §2.2's verdict as a QUERY rather than as a MARK — the callable
 * verdict atomic_groups_design.md §5.3 (E7) asks for, and the whole reason the
 * free discharge could be narrowed to a shape that is buildable today.
 *
 * It runs THE SAME WALK `pcrec_possessify` runs — same FOLLOW accumulation,
 * same enclosing-loop term, same four conjuncts, the same lines of code — and
 * calls `fn(user, rep)` once for every `A_REP` whose verdict is POSITIVE,
 * WITHOUT writing `Ast.u.rep.possessive`. A second implementation of §2.2 is the one
 * thing this file must never grow (every conjunct in it is a measured
 * refutation of a simpler rule somebody believed), so the discharge asks
 * possessify rather than re-deriving anything.
 *
 * It sees exactly what the marking pass would: the verdict itself reads no
 * `possessive` field anywhere (P9). */
void  pcrec_poss_survey(Ctx *cx, Ast *root,
                        void (*fn)(void *user, Ast *rep), void *user);

/* [ART-POSS-ARMS] `Ctx.poss_arms`' bits, the `<PREFIX>_VM_POSS_ARMS` stamp's
 * values (docs/spec/match_api.md §6.3): A0 (a lookahead-born gate valued
 * with nothing known on its left), A1 (a gate valued by the loop's LAST
 * polarities), B (a backreference's FIRST read from its groups). */
enum {
    PCREC_POSS_ARM_A0 = 1u << 0,
    PCREC_POSS_ARM_A1 = 1u << 1,
    PCREC_POSS_ARM_B  = 1u << 2
};

/* [ART-POSS-ARMS] A context gate's S(P): the bytes whose membership in the
 * gate set `iv` some left polarity in `pmask` lets truth table `fn` pass,
 * into `out`; false = no narrowing (widen). possessify.c's arm A primitive,
 * exported for its exhaustive model check only. */
bool  pcrec_poss_ctx_admits(uint16_t fn, const PcrecCpRange *iv, int n,
                            unsigned pmask, uint8_t out[32]);

/* ---- [M6.4.2] module `atomic-groups`: the free discharge (design §5.3) --- */

/* Delete every `A_ATOMIC` whose cut is PROVABLY A NO-OP, splicing its body
 * back in, and return the (possibly new) root.
 *
 * THE CONDITION IS POSSESSIFY'S OWN §2.2 VERDICT, unchanged, and the reason
 * that is exactly right rather than merely convenient: the verdict's entire
 * content is "no retreat into this loop can produce a match the preferred path
 * does not", which is precisely "the cut deletes nothing". Ships for the
 * `A_ATOMIC(A_REP(X))` arm ONLY — the possessive spellings — because that is
 * the arm with evidence (0 violations over 532 positive-verdict patterns,
 * atomic_groups_measurements/out/free_discharge.txt); the plain-group `(?>X)`
 * arm is DEFERRED at zero measured cells (design §5.3's E7 ruling) and needs a
 * callable (U1)/(U2) predicate over an arbitrary subtree, which is strictly
 * more than the A_REP verdict above.
 *
 * RUN FROM `src/core/compile.c`'s pipeline, between `pcrec_altcls` and
 * `pcrec_callgraph_build` and therefore before engine selection ([DD-14]
 * wave G hoisted it out of `pcrec_select_engine`, which had assigned the
 * rewritten root to a LOCAL and so dropped a discharge at the very root).
 * It was never registered in the `EngineAnalysis.discharge` socket — see
 * src/opt/atomic.c for the three reasons; [TOUR-5] has since deleted that
 * socket, so the pipeline call is the only shape there is. NOT gated by
 * `--harness=no-possessify` either: the discharge is semantics-preserving by its own
 * verdict, and gating it would make an optimisation flag change which ENGINE
 * a pattern gets.
 *
 * D67 contract note 3 holds by construction: this is a DELETION, so the nodes
 * that survive are the body's own and keep their own stamps, and no new node
 * is born to inherit the discharged one's. */
Ast *pcrec_discharge_atomic(Ctx *cx, Ast *root);      /* src/opt/atomic.c */

/* [INLINE-C] 1b THE CALLOUT SITES PASS (src/opt/callout.c), run on the tree
 * as written — after the composer and the derivation hooks, before
 * `pcrec_altcls` and every optimization pass — and a no-op when the parse
 * built no site (`cx->ncallouts == 0`). It applies the numbered callouts'
 * declarations (`PcrecEmitIn.callout_decls`; a declaration naming no site
 * is refused), numbers the sites in textual order, refuses the positions
 * inline_c.md §1.9 does not support, derives each site's FIRING CLASS
 * (§1.10) and refuses a `once` site of class `repeated`. */
void pcrec_callout_sites(Ctx *cx, Ast *root);
/* The listing token of a CalloutClass (`once-per-match`, `once-per-start`,
 * `repeated`). */
const char *pcrec_callout_class_name(int fclass);

/* Does this tree carry an A_ATOMIC — i.e. a cut that survived the discharge?
 *
 * READ AT EMISSION, and it is H3's whole predicate. The capture-erased
 * prefilter is built from the UNCUT language (src/ir/nfa.c lowers an atomic
 * body transparently, which is the only sound choice for a subset
 * construction), so the prefilter's window END is NOT an upper bound on the
 * cut match's end — MEASURED at 122 refuting cells and 114 cells of live
 * silent match loss on the emitted prefilter (design §4.3). Its span START and
 * its REJECTION stay sound, so the fix is to drop the MRL ceiling only. */
bool pcrec_has_atomic(const Ast *a);                  /* src/opt/atomic.c */

/* [M6.6.2] Does this tree carry an `A_LOOK`? `pcrec_has_atomic`'s TWIN, and
 * declared beside it because it is read in the same expression, at the same
 * point, for the same reason.
 *
 * ASKED OF THE POST-DISCHARGE TREE (design §5.6(4)). The prefilter is built
 * from the lookaround-ERASED pattern (src/ir/nfa.c lowers an A_LOOK to an
 * epsilon, the only sound choice for a subset construction), so its window END
 * is NOT an upper bound on the real match's end — the identical hazard the
 * cut has, arriving through a different door. Its span START and its REJECTION
 * stay sound (L(P) is a subset of L(erase(P)) at every position, design §5.3),
 * so the fix is again to drop the MRL ceiling only.
 *
 * FLAT, not shaped: design §5.6 names the narrower "a lookaround inside an
 * alternation" predicate and rejects it — a second analysis with no
 * independent check, against a silent match loss if it is wrong anywhere. */
bool pcrec_has_lookaround(const Ast *a);              /* src/opt/atomic.c */

/* [OPT-4] Does this tree carry an `A_REP` the count-collapse would CHANGE —
 * one with `rmin > 1 || rmax > 1` (docs/design/prefilter_count_independence.md
 * §3)? The third member of the family above, and declared beside them because
 * it is the same question asked for the same consumer: which counted repeats
 * make the prefilter's machine scale with a number the filter does not need.
 *
 * IT IS THE COLLAPSE'S OWN GUARD, SPELLED ONCE. It is read as a bit of the kind
 * mask, by `pcrec_prefilter_language` (is there anything to collapse) and by the
 * prefilter's admission, and `emit_vm.c` never asks it at all — the artifact reports what was BUILT (`job->fit.prefilter_lang`),
 * not what could have been, so there is no second derivation to disagree.
 *
 * It is ASKED OF THE POST-DISCHARGE TREE like its two neighbours, and for a
 * sharper reason than symmetry: possessification rewrites `A_REP` nodes, and a
 * predicate answering about the pre-pass tree could name a repeat the builder
 * no longer sees. */
bool pcrec_has_collapsible_rep(const Ast *a);         /* src/opt/atomic.c */

/* Does any node in `a` carry `row` as its SR-8 producing stamp — i.e. did that
 * row's producer actually build something here?
 *
 * D65's built-status derivation reads this for a row that reaches NO DOORWAY
 * (RK_QUANTSUFFIX), where `doorway_route`/`doorway_call`'s `ExtResult` is not
 * available to classify on. It is the stamp itself and not a second fact, so
 * it cannot disagree with the producer; and it is what makes the derivation's
 * DEFECT verdict reachable — a row whose `syntax` does not exercise its own
 * construct parses cleanly and stamps nothing. */
bool pcrec_ast_stamped_by(const Ast *a, const RegRow *row);  /* src/opt/atomic.c */

/* ---- [ENG-BREP] the reverse-deterministic rung (engine_m4.md §2.5) ---- */

/* Mark every A_REP whose consumed run decomposes into iterations UNIQUELY and
 * RECOVERABLY FROM THE RIGHT, by setting Ast.u.rep.revbody to the body's reversed
 * AST. The emitter then owes it ONE body copy instead of `rmax` of them.
 *
 * One walk decides every quantifier: the verdict depends only on the body's
 * own shape and its nesting. Returns how many it marked, for the census line.
 *
 * Runs only for a VM artifact and only when the rung is allowed — same call
 * site and same reasoning as pcrec_possessify. */
int  pcrec_revdet(Ctx *cx, Ast *root);               /* src/opt/revdet.c */

/* The set of bytes a node can BEGIN with, over the restricted tree the rung
 * admits (non-nullable, assertion-free), exported so that the emitted backward
 * walk's byte dispatch and the analysis's own check that the dispatch is
 * well-defined read ONE computation. `out` is a 32-byte class bitmap. */
void pcrec_revdet_first(Ctx *cx, const Ast *a, uint8_t *out);  /* src/opt/revdet.c */

/* ---- [M4.6d] MINIMUM-REMAINING-LENGTH pruning (k23_design.md §4.3) ---- */

/* The least number of subject bytes any match of `a` can consume. The VM
 * emitter threads it down its own walk as a FOLLOW-MIN accumulator and turns
 * the sum into a compile-time constant per program point: a position with
 * fewer bytes left than that constant has no accepting continuation and is
 * cut before a choice point is pushed for it.
 *
 * UNDER-ESTIMATING IS ALWAYS SAFE (it prunes less); over-estimating deletes
 * real matches, silently. src/opt/mrl.c says which cases take which direction
 * and why its switch has no live default arm. */
long long pcrec_minw(const Ast *a);                  /* src/opt/mrl.c */

/* True iff the empty string is in `a`'s language: the ONE node-nullability
 * function ([PATFACTS] 3.5, design §4.3), and the E1 `nullable` fact at the
 * root. Its `A_CALL` arm reads `u.call.nonnullable`, whose arena zero answers
 * NULLABLE (safe) until `pcrec_callgraph_build` publishes it; since K69 it
 * agrees with `pcrec_minw(a) == 0` on every kind. */
bool pcrec_nullable(const Ast *a);                   /* src/opt/mrl.c */
bool pcrec_nullable_before_high(const Ast *a);       /* src/opt/mrl.c [K237] */

/* [REVW.U L5-R2] / [PATFACTS] step 3.6 (R3, lane pf36) — THE SHARED
 * SATURATING-ARITHMETIC PRIMITIVE, DECLARED SO tests/core/sat_arith_check.c
 * CAN REACH IT.
 *
 * src/opt/NOTES.md's mrl.c entry states the requirement in prose: the
 * minimum-width arithmetic saturates at PCREC_MINW_MAX, shared with the
 * emitter's follow-min accumulator, so a long enough concatenation of
 * saturated subtrees cannot overflow past the ceiling that exists to
 * prevent exactly that. Nothing checked the AGREEMENT until [REVW.U L5-R2]
 * — two sources stated the requirement, and it held only because two
 * authors happened to type the same five lines.
 *
 * ORIGINALLY SIX FUNCTIONS (three independent copies: mrl.c, callgraph.c,
 * src/gen/emit_vm.c), each `static` until L5-R2 dropped it so this file's
 * check could call the shipped functions directly rather than
 * transcribing their bodies. lens 1's X3 (docs/dev/reviews/
 * 2026-09-17-code-review.md) named the unification "pcrec_sat_add/
 * pcrec_sat_mul taking the ceiling as a parameter"; step 3.6 BUILDS TWO OF
 * THE THREE — mrl.c's and callgraph.c's copies are now ONE definition
 * (`pcrec_sat_add`/`pcrec_sat_mul`, below, declared once). NOT emitted
 * into any generated artifact — these are pcrec's OWN compile-time
 * arithmetic, so this is not an `abi` event and moves no byte any identity
 * gate reads.
 *
 * `pcrec_vm_fadd`/`pcrec_vm_fmul` (src/gen/emit_vm.c, declared further down
 * this file in the gen-tier section) are the THIRD copy and are DELIBERATELY
 * NOT retired here — design.md's step 3.6 row scopes this step to
 * mrl.c/callgraph.c, and emit_vm.c sits in a higher layer (gen) than this
 * pair's home (opt). tests/core/sat_arith_check.c's cross-family check now
 * compares this ONE primitive against `pcrec_vm_fadd`/`pcrec_vm_fmul` — two
 * independent implementations survive where three did, so the check's
 * reason for existing (an agreement nothing enforced) is unweakened. */
long long pcrec_sat_add(long long a, long long b, long long cap);  /* src/opt/mrl.c */

long long pcrec_sat_mul(long long a, long long b, long long cap);  /* src/opt/mrl.c */

/* The SATURATION ceiling every minimum-width arithmetic pins itself to. Shared
 * because the emitter's own accumulator has to hold the same ceiling the
 * analysis does — two different ceilings would let a long concatenation of
 * saturated subtrees overflow past the one that was supposed to prevent it.
 * Far above any addressable subject on purpose: a saturated bound reads as
 * "doomed", which at 2^40 remaining bytes it is.
 *
 * [LIM-1] (D90): generated earlier in this file (PCREC_PREFIX_K_MAX's own
 * limits.def include, home INTERNAL_H) — value unchanged, (1LL << 40). */

/* [M5.0 stage 2] The CHARACTER width pair — the two numbers module
 * `lookaround`'s fixed-width rule consumes at both of its timings
 * (utf8_design.md §5.6: 10.46 measures lookbehind length in CHARACTERS, and
 * the emitted back-step walks characters through the encoding seam).
 *
 * For the lookbehind rule BOTH ENDS MUST BE EXACT ([VLOOKBEHIND]
 * vlookbehind.md §5.2): an under-estimated minimum or an over-estimated
 * maximum makes a one-length branch vary (moved bytes, the 255 cap switched
 * on), and an under-estimated maximum drops the farthest candidates, the
 * silent miscompile. Where an arm cannot answer exactly the maximum rounds
 * UP to `PCREC_W_UNBOUNDED` (the rule refuses) and the minimum DOWN to 0.
 * (`pcrec_cwmax` was `pcrec_maxw`, in BYTES, until [M5.0] stage 2 re-aimed
 * the whole chain — §5.6.2; under `byte` the units coincide and nothing
 * observable moved.)
 *
 * The global maximum takes no table: a backreference is ANY (unbounded), a
 * call reads its published `cwmax`. Its readers are the call graph's
 * published `cwmax`, src/facts/endwin.c and startanch.c, and
 * tests/mrl/cwmax_check.c. The minimum is read only through the lookbehind
 * entry `pcrec_lbw_lo` below (the global `pcrec_cwmin` was deleted, r146
 * STRUCTURE-10).
 *
 * `cwmax(a) >= lo(a)` and `hi(a) >= lo(a)` (no table) for every node of every
 * tree, and that is checked rather than asserted: tests/mrl/cwmax_check.c
 * sweeps it over every node of every pattern in the whole `.rxt` corpus. */
long long pcrec_cwmax(const Ast *a);                 /* src/opt/mrl.c */

/* [VLOOKBEHIND] stage 2 THE CLAMPED PAIR (vlookbehind.md §6.2.1, "The
 * clamp's FORM"): `pcrec_sat_add`/`pcrec_sat_mul` guarded so a FINITE result
 * saturates at `PCREC_W_UNBOUNDED - 1` and only an unbounded operand gives
 * `PCREC_W_UNBOUNDED`; the product answers 0 for a zero operand first.
 * The lookbehind entries' arithmetic; tests/core/sat_arith_check.c. */
long long pcrec_wclamp_add(long long a, long long b);   /* src/opt/mrl.c */
long long pcrec_wclamp_mul(long long a, long long b);   /* src/opt/mrl.c */

/* [VLOOKBEHIND] stage 2 THE GROUP TABLE (vlookbehind.md §6.2.1): one table
 * keyed by GROUP NUMBER (0 is the whole pattern, the `(?R)` target).
 * WRITER: `pcrec_callgraph_build` (src/opt/callgraph.c), the only one, over
 * the final tree. READERS: `pcrec_postresolve`, the judging walk
 * (src/parse/mod_lookaround.c, through `pcrec_group_table` and
 * `pcrec_group_root` only, never this layout) and the lookbehind entries
 * below (src/opt/mrl.c, which read the columns).
 *
 * Its columns: the FOLLOWED column `lo`/`hi`/`hs` over the rows a deferred
 * lookbehind's width path reaches (references and calls followed; published
 * nowhere). A followed value is a BOUND ENCODING of its own: a finite value
 * clamps at `PCREC_W_UNBOUNDED - 1` and `PCREC_W_UNBOUNDED` means unbounded
 * (src/facts/facts.h [BOUND-ENCODINGS]). `row[g]`: g is a row of the
 * followed column; `settled[g]`: its values are final. The OPAQUE columns
 * `minw` and `cwmax` over the call targets (references opaque) are computed
 * by the same loop but LIVE ON THE SITES, published onto each `A_CALL`
 * (`u.call.minw`/`u.call.cwmax`) for their readers; the table holds no copy
 * (r146 STRUCTURE-3: a copy nobody read, and its arena zero for a
 * non-target was the unsound `cwmax` direction). */
struct PcrecGroupTab {
    int          ncap;
    const Ast  **root;      /* region root by group number (the A_CAP; 0: the tree) */
    unsigned char *row;     /* followed-column membership */
    unsigned char *settled; /* followed values final */
    long long   *lo, *hi, *hs;   /* the followed column, characters */
    /* What a backreference by a name of several groups reads, per member list
     * and column, once the members are final (src/opt/mrl.c `wm_bref`, K223). */
    PcrecKeyMap *bref_memo;
    Arena       *arena;
};

/* [VLOOKBEHIND] stage 2 THE LOOKBEHIND ENTRIES: a branch's least length
 * (`lo`), greatest length (`hi`) and lexical bound (`hs`) in CHARACTERS,
 * with the group table (NULL for a lookbehind settled at parse) and the
 * clamped arithmetic. `hs` counts a repeat maximum of 0 as 1 (a
 * definition-only node as 0, not entered) and a match-time length as one
 * character; it replaces `pcrec_cwmax_static`. Header: src/opt/mrl.c. */
long long pcrec_lbw_lo(const Ast *a, const PcrecGroupTab *tab);  /* src/opt/mrl.c */
long long pcrec_lbw_hi(const Ast *a, const PcrecGroupTab *tab);  /* src/opt/mrl.c */
long long pcrec_lbw_hs(const Ast *a, const PcrecGroupTab *tab);  /* src/opt/mrl.c */

/* [OPT-ANCHOR-VM] `PCREC_SANCH_*` and its renderer `pcrec_start_anchor_name`
 * are the start-anchor FACT's value vocabulary: src/facts/facts.h. */

/* [OPT-ENDWIN] `pcrec_end_window` and [OPT-REQBYTE]/[OPT-REQPOS]'s
 * walk and picks are pattern-fact DERIVATIONS: declared in
 * src/facts/facts_derive.h ([PATFACTS] step 3.0a), which only their owners
 * and the record may include. */


/* ---- gen -- defined under src/gen/ ----------------------------------*/

/* [CHK-2] `--list-axes` — THE OPTIMIZATION-AXIS REGISTRY'S FOURTH SURFACE
 * (docs/spec/registry.md). One row per (axis, candidate); `name` is the
 * candidate's stamp value where it has one, `deny` the `cx->opt->flags` bit
 * (or 0) that removes it from the emitter's own selection walk. Populated by
 * walking the SAME `DfaCand`-headed arrays `src/gen/emit_dfa.c`'s
 * selection walks read (the `DFA_SELECT` walker's lists) — never a hand-copied
 * restatement of their names and bits (docs/dev/learnings.md §3) — so a
 * candidate added to one of those lists appears in the dump with no edit to
 * the walker. The start axes are `pcrec_cand_list_row`'s, below. `cap`
 * bounds `out`; returns the number written (never more than `cap`). */
typedef struct {
    const char *name;
    uint64_t    deny;
    PcrecXSet   xdeny;   /* [FLAG-DEMOTE] the row's internal key, as a set */
} PcrecAxisCand;

size_t pcrec_dfa_axis_table_cands(PcrecAxisCand *out, size_t cap);      /* axis A */

size_t pcrec_dfa_axis_view_cands(PcrecAxisCand *out, size_t cap);       /* axis C */

size_t pcrec_dfa_axis_seed_cands(PcrecAxisCand *out, size_t cap);       /* axis D */

size_t pcrec_dfa_axis_accept_cands(PcrecAxisCand *out, size_t cap);     /* axis E */

size_t pcrec_dfa_axis_direction_cands(PcrecAxisCand *out, size_t cap);  /* axis F */


/* [OPT-5] The scan edge's two axes, and they ride the SAME generic walk as
 * the six above -- their objects are `DfaCand`-headed, so `--list-axes` and
 * the registry check see a candidate added to either list with no
 * hand-copied restatement. Axis H is the REGION decision (does this state
 * emit an edge at all) and owns `-fno-scan-edge`; axis I is the edge's
 * run-extension BODY, whose future ISA-neutral SIMD form is a new object in
 * that list and nothing else (manager rulings R1/R2). */
size_t pcrec_dfa_axis_edge_cands(PcrecAxisCand *out, size_t cap);       /* axis H */

size_t pcrec_dfa_axis_scanbody_cands(PcrecAxisCand *out, size_t cap);   /* axis I */


/* The same text into a CALLER-OWNED buffer, for a site that splices it into a
 * larger `pcrec_sb_printf` rather than appending it. Returns `buf`, which is the
 * EMPTY STRING wherever the guard is not emitted — so a `%s` at the splice
 * point contributes nothing and no call site needs its own conditional. Size
 * the buffer `PCREC_STARTPOS_GUARD_TEXT_MAX` — a `limits.def` row (home
 * INTERNAL_H, D90), expanded by this file's own include above, NOT spelled
 * here; overflow is a loud internal error, never a truncated half-guard. */
const char *pcrec_startpos_guard_text(Ctx *cx, char *buf, size_t cap,
                                      const char *indent, const char *posvar,
                                      const char *subjvar, const char *lenvar);

/* [OPT-EDGE] STEP 1.1 — WILL THIS MACHINE'S EMITTED SCAN LOOP WRITE THE STATE
 * VARIABLE FROM ANYWHERE BUT THE STEP AND THE ENTRY SEED? The pass's own
 * question, answered by the emitter's axis-B selection so that the two cannot
 * disagree about which prefilter this machine takes. `src/gen/emit_dfa.c`
 * carries the invariance argument that makes it safe to ask BEFORE the pass
 * runs, and `dfa_form_derive` checks the agreement afterwards. */
bool pcrec_dfa_scan_state_written(Ctx *cx, const Dfa *d);  /* src/gen/emit_dfa.c */

void pcrec_emit_dfa(Ctx *cx);                       /* src/gen/emit_dfa.c -> job->csb/hsb */

long long pcrec_vm_fadd(long long a, long long b);         /* src/gen/emit_vm.c */

long long pcrec_vm_fmul(long long a, long long b);         /* src/gen/emit_vm.c */

/* "This node's maximum width has no static bound" — an unbounded quantifier,
 * a backreference, or any arithmetic that ran off the top.
 *
 * IT IS DELIBERATELY THE SAME VALUE AS `PCREC_MINW_MAX`, and the reason is
 * that it must COMPOSE with `pcrec_sat_add`/`pcrec_sat_mul` (src/opt/mrl.c,
 * called with `MRL_MINW_MAX`/`PCREC_MINW_MAX` as their ceiling) rather than
 * need a check at every arm:
 *
 *   - `pcrec_sat_add(UNBOUNDED, anything, MRL_MINW_MAX)` saturates, so
 *     unbounded ABSORBS through a concatenation, which is what "unbounded"
 *     has to do;
 *   - `pcrec_sat_mul(UNBOUNDED, 0, MRL_MINW_MAX)` is 0, so an unbounded
 *     repeat of a ZERO-WIDTH body is correctly 0 (`(?:\b)*` consumes nothing
 *     however many times it runs) instead of being needlessly widened;
 *   - `pcrec_sat_mul(UNBOUNDED, k>0, MRL_MINW_MAX)` saturates, so a bounded
 *     repeat of an unbounded body stays unbounded.
 *
 * The cost of sharing the value is that a SATURATED-but-finite maxw is
 * indistinguishable from a genuinely unbounded one. That is maxw's SAFE
 * direction (it reads as "no static bound", the conservative answer) and it
 * is why the sharing is written down here rather than discovered later.
 * A consumer asks `w >= PCREC_W_UNBOUNDED`, never `w == `.
 *
 * THE LOOKBEHIND ENTRIES DO NOT SHARE THAT COST ([VLOOKBEHIND] stage 2,
 * vlookbehind.md §6.2.3): `pcrec_lbw_lo/hi/hs` compute through the CLAMPED
 * pair `pcrec_wclamp_add`/`pcrec_wclamp_mul`, where a finite result
 * saturates at `PCREC_W_UNBOUNDED - 1`. So a lookbehind past 2^40
 * characters reads as finite and over the 65535 ceiling ("more than
 * 65535"), never as unbounded. */
#define PCREC_W_UNBOUNDED PCREC_MINW_MAX

/* engine_m4.md §2: the backtracking VM as emitted specialized C. Emits the
 * whole artifact (prologue, ABI types, the DFA prefilter pair when the fit
 * says so, the VM itself, and the four entry points). */
/* [DD-14 wave B+C] `root` LOST ITS `const`, and the reason is `save`/`nsave`:
 * the emitter is the pass that WRITES them onto the `A_CALL` nodes, because
 * their values are SLOT INDICES that exist nowhere else. (It also wrote
 * `nonnullable` until K69 moved that fixpoint into src/opt/callgraph.c.)
 * Dropping the qualifier is preferred to casting it away at the write site: a
 * cast is a claim a reader has to check, and the tree is this compile's own
 * arena. */
void pcrec_emit_vm(Ctx *cx, Ast *root);              /* src/gen/emit_vm.c */

/* src/gen/emit_dfa.c, exported for emit_vm.c: the shared artifact-prologue
 * and entry-point emitters. `pcrec_emit_dfa_engine` emits ONE engine function
 * body (the same forward+reverse or attempt code pcrec_emit_dfa emits) under
 * a caller-chosen name and storage class, which is how the VM's hybrid gets
 * its prefilter without a second copy of that emitter (§6.1, §2.8's "reused
 * unchanged" table). */
typedef struct {
    const char *searchfn, *matchfn, *matchcapsfn, *infoname;
    const char *upper;      /* the prefix uppercased — pcrec_sb_upper, arena-owned */
} GenNames;

void pcrec_gen_names(Ctx *cx, GenNames *g);

/* ---- [EMIT-ENTRIES] src/gen/entries.c: linkage through the closure ------
 *
 * The facts about THIS artifact's emitted shape that decide which entry calls
 * which (compound.md §A.4's per-engine dependency edges). The emitter states
 * them once, through `pcrec_entry_shape`, before it writes any entry or
 * declaration; every later linkage answer is the closure over them. */
typedef struct {
    bool vm;            /* the VM emitter writes the entries */
    bool fwd;           /* VM: the un-suffixed entries forward to `_in` */
    bool hybrid;        /* VM: the embedded DFA search is emitted */
    bool match_own;     /* DFA: `_match` has its own body (anchored or
                         * nomatch form) and `_match_caps` calls it; else
                         * both wrap `_search` */
    bool search_match;  /* DFA: `_search` calls `_match` (a `rev-end` tie
                         * verified at its start) */
    bool utf_check;     /* the entries' prologue calls `<p>_valid_upto` */
    bool vars;          /* VM: the `_run` bodies call `<p>_var_valid` */
    bool prefilter_retry; /* VM hybrid: the attempt loop's retry re-enters
                         * the embedded search (an MRL clamp's recompute or
                         * an adaptive re-seed row), not only the entry */
    bool compound;      /* DFA: the entries are a compound's controller
                         * (src/gen/emit_compound.c) */
    bool comp_b;        /* compound: the second operand is emitted (not
                         * `never`), so the search relocates to it */
    bool comp_floor_any; /* compound: the first operand is asked on every
                         * call (`\G`), not only at offset 0 */
    bool retry;         /* the iterator retries an empty match (THE RETRY
                         * TABLE's winner is not `none`) */
    bool find;          /* the search entry (DFA: `_search`; VM: `_search_run`)
                         * is its caller-position prologue over the body
                         * `<p>__find`, which `<p>_next` runs without it: where
                         * `next` is emitted and the prologue writes anything
                         * ([FINDALL-NEXT]); else the iterator calls the entry */
    bool moving;        /* DFA: groups move, so the search body is `<p>__span`
                         * and its callers find the groups ([ENG-TDFA]) */
    bool match_span;    /* moving: `_match` is that body, kept where its match
                         * is at the caller's position */
} PcrecEntryShape;

typedef enum {
    PCREC_LINK_OMITTED,     /* not emitted: nothing requested reaches it */
    PCREC_LINK_STATIC,      /* defined `static`, declared in no header */
    PCREC_LINK_EXPORTED     /* defined and declared as today */
} PcrecLinkage;

/* States this artifact's shape and computes the closure of the compile's
 * request over the edges it enables (`Ctx.emit_in`; NULL is the default
 * request). Refuses, as an internal error, a request whose closure reaches
 * no matcher entry or keeps `info`/`main` static. */
void pcrec_entry_shape(Ctx *cx, const PcrecEntryShape *shape);
/* The entry's name in the edge listings (`search`, `search_run`, `comp_a`):
 * its emitted suffix where it has one. */
const char *pcrec_entry_name(PcrecEntry e);
/* [COMPOUND] True iff this compile renders a PART of a compound
 * (`PcrecEmitIn.part_role`). */
static inline bool pcrec_is_part(const Ctx *cx)
{
    return cx->emit_in && cx->emit_in->part_role;
}
/* True iff the emission request bounds the search to ONE attempt at
 * `search_from` (compound.md §A.5): a request field, read whatever the
 * artifact is; part mode is its first reader, not its condition. */
static inline bool pcrec_emit_one_attempt(const Ctx *cx)
{
    return cx->emit_in && cx->emit_in->bound == PCREC_PB_ONE_ATTEMPT;
}

/* `e`'s linkage under the closure `pcrec_entry_shape` computed. */
PcrecLinkage pcrec_entry_linkage(const Ctx *cx, PcrecEntry e);
/* `e`'s storage-class text for its definition: "" exported, "static "
 * kept. Only asked of an entry that is not OMITTED. */
const char *pcrec_entry_storage(const Ctx *cx, PcrecEntry e);
/* True iff `e` is emitted at all (not OMITTED). */
bool pcrec_entry_emitted(const Ctx *cx, PcrecEntry e);
/* True iff the entry request names `e` (exported or kept): answerable
 * before the shape is stated, and `pcrec_entry_emitted` for an entry no row
 * calls (`next`), which only the request can make live. */
bool pcrec_entry_requested(const Ctx *cx, PcrecEntry e);
/* True iff `e`'s row on this shape is a search BODY (entries.c's form
 * column): a scaffold head, no caller-position prologue of its own, copied
 * into its callers. */
bool pcrec_entry_is_body(const Ctx *cx, PcrecEntry e);
/* [COMPOUND] E0c: the combinator of `e`'s `entry_rows[]` row on the stated
 * shape. Asked of an entry with no row there, or before the shape is
 * stated, it fails as an internal error. */
PcrecEntryComb pcrec_entry_comb(const Ctx *cx, PcrecEntry e);
/* The residual (src/enc/) entries' masks: `pcrec_enc` ids whose entry is
 * OMITTED (to drop from the artifact's mask) and kept STATIC. */
unsigned pcrec_entry_enc_omit(const Ctx *cx);
unsigned pcrec_entry_enc_static(const Ctx *cx);
/* [U3 3d-C] ONE TWIN RULE FOR EVERY ENTRY, [FINDALL-NEXT] F-1's extended to
 * the matcher entries (docs/design/checkers/checkers.md step 3d-C): an entry another
 * emitted function calls is written ONCE as `static <prefix>__<name>`, every
 * call inside the artifact goes to that twin, and an EXPORTED one is also a
 * forwarder to it, so under `-fPIC` no call inside the artifact reaches an
 * interposable exported symbol (a PLT call); a kept one is the twin alone.
 * True iff `e` is written as its twin: a public matcher entry with a caller
 * among the emitted entries, or a residual (src/enc/) entry, which F-1 twins
 * wherever it is emitted. */
bool pcrec_entry_twinned(const Ctx *cx, PcrecEntry e);
/* THE ONE ACCESSOR: writes into `sb` the name every call inside the artifact
 * (and every definition head) uses for `e`, `<prefix>__<name>` where twinned,
 * else `<prefix>_<name>`; the twin's second `_` is `pcrec_enc_twin_mark`'s
 * scaffold byte, so a renamed reference is the length it was. */
void pcrec_entry_call_name(const Ctx *cx, StrBuf *sb, PcrecEntry e);
/* The same name as arena text, spelled by the accessor above, for a caller
 * that writes it inside an open scaffold bracket: every byte there is
 * scaffold, so the text costs a length decision what the accessor's does. */
const char *pcrec_entry_call_text(Ctx *cx, PcrecEntry e);
/* Writes `e`'s definition storage at the start of its head line: "static "
 * for a kept entry, nothing for an exported one, and for an EXPORTED TWIN
 * `static` on a scaffold line of its own (inline inside an open bracket), so
 * the head is the length it was. */
void pcrec_entry_def_storage(const Ctx *cx, StrBuf *sb, PcrecEntry e);
/* The EXPORTED spelling's member of the same family: writes `<prefix>_<name>`
 * whatever the twin rule says, for the places that name the exported symbol
 * itself (the header's declaration, a forwarder's head, `rx_info`'s record). */
void pcrec_entry_exported_name(const Ctx *cx, StrBuf *sb, PcrecEntry e);
/* True iff `e` is EXPORTED and twinned: its exported symbol is a forwarder
 * to the static twin, so the entry is written twice. */
bool pcrec_entry_forwarded(const Ctx *cx, PcrecEntry e);

/* ---- [ATTR-TABLE] THE ONE VALUE-TO-GUARDED-TEXT TABLE (src/gen/attr_text.c)
 *
 * Every writer of a function-linkage attribute (the VM entry chain, [OPT-1]'s
 * deep tier, K24's noclone, the part-layout table) keeps its own decision and
 * asks this table for the text. A value is the text's meaning; two writers
 * that write the same bytes read one value. */
typedef enum {
    PCREC_ATTR_AS_EMITTED,   /* the part layout's `as-emitted`: nothing */
    PCREC_ATTR_AUTO,         /* the part layout's `auto`: nothing */
    PCREC_ATTR_SHARED,       /* noipa, guarded, noinline under #else */
    PCREC_ATTR_INLINE,       /* inline always_inline */
    PCREC_ATTR_NONE,         /* no attribute (the VM entry's `plain` rung) */
    PCREC_ATTR_NOINLINE,     /* noinline */
    PCREC_ATTR_NOCLONE,      /* noclone, guarded, nothing under #else */
    PCREC_ATTR_UNUSED,       /* unused: a file-local nothing may read */
    PCREC_ATTR_COLD,         /* cold noinline: a rarely-run helper off the hot path */
    PCREC_ATTR_N
} PcrecAttr;
/* `a`'s text, as its writer puts it on (or above) a definition head. */
const char *pcrec_attr_text(PcrecAttr a);
/* `a`'s token and description, as the part layout's listings print them. */
const char *pcrec_attr_tok(PcrecAttr a);
const char *pcrec_attr_writes(PcrecAttr a);

/* ---- [ENTRY-TABLE] E1 THE PART-LAYOUT TABLES (src/gen/part_layout.c;
 * docs/design/compound_entries.md §3.4, §3.6; docs/spec/tuning.md §2.51)
 *
 * The artifact table (K, T1, TM, T2, then T0 or T3) resolves the three
 * controls once per attempt; under T3 every SUBJECT part's definition head
 * carries a MARK (`pcrec_part_head_mark`), and so does the stamp's place
 * (`pcrec_part_stamp_mark`). After every length decision the render builds
 * each part's record from the entry table's derived edges and the emitters'
 * facts, walks the part table (P1-P10) and replaces every mark. At T0 no
 * mark is written, so the artifact is byte-identical by construction. */
/* True iff row T3 fired: this attempt lays parts out (resolves on first
 * ask). */
bool pcrec_part_layout_active(Ctx *cx);
/* Writes `e`'s definition-head mark into `c` when `e` is a subject under
 * T3 (a part's own compile writes its shell row's mark); nothing otherwise. */
void pcrec_part_head_mark(Ctx *cx, StrBuf *c, PcrecEntry e);
/* Writes the stamp lines' mark (a line of its own) when T3 fired or a
 * decline was stamped; nothing on a part, nothing otherwise. */
void pcrec_part_stamp_mark(Ctx *cx, StrBuf *c);
/* THE RENDER: builds the records, walks the part table, replaces every
 * mark in `csb`/`hsb`. An unmatched mark or record is an internal error. */
void pcrec_part_layout_render(Ctx *cx);
/* The `--emit-facts` sections' rows for this attempt (encoding `enc`):
 * the resolved controls into `ctl`, one row per part into `parts`. */
void pcrec_part_layout_facts(Ctx *cx, StrBuf *ctl, StrBuf *parts,
                             const char *enc);
/* The tables' rows for `--list-axes`' `part-layout-table` section: row `i`
 * (false past the last) as table, id, name, conjuncts and what it writes. */
bool pcrec_part_layout_table_row(int i, const char **table, const char **id,
                                 const char **name, const char **conj,
                                 const char **writes);

/* [DD-13] `<PREFIX>_ENGINE`, the D46 family's UNCONDITIONAL selection fact:
 * one emitter for both engines so the two can never spell it differently
 * (src/gen/emit_dfa.c's own header on it; docs/spec/match_api.md §6.3's
 * (a)/(b) split). `engine` is "vm" or "dfa". */
void pcrec_emit_engine_stamp(StrBuf *sb, const char *upper, const char *engine,
                             const char *sel);

const char *pcrec_engine_sel_name(Ctx *cx);

/* [DD-13c] `<PREFIX>_DFA_SCAN` + `<PREFIX>_DFA_PREFILTER`, the DFA scan's own
 * two selection facts, emitted from ONE place for the TWO artifact kinds that
 * CONTAIN a DFA scan: a DFA artifact, and a VM HYBRID (`fit.prefilter`), whose
 * inlined `static <prefix>_prefilter` IS this emitter's scan. Values come from
 * the same `unanch_start`/`attempt_cand` derivations the loop is emitted from
 * (src/gen/emit_dfa.c's own header on it; docs/spec/match_api.md §6.3's (a)).
 * MUST NOT be called on a non-hybrid VM artifact: there is no DFA there, and
 * `job->engine`/`job->dfa` were never set (src/core/compile.c builds the pair
 * only when `fit.chosen == ENGM_DFA || fit.prefilter`). */
void pcrec_emit_dfa_scan_stamps(Ctx *cx, StrBuf *sb, const char *upper);

/* [DD-13c] Does this artifact CONTAIN a DFA scan? src/core/compile.c's own
 * build condition, `pcrec_job_has_forward_scan` (above) on `cx->job`: it is what
 * makes `job->dfa`/`job->engine` exist, so it is the guard every reader of them
 * outside the DFA emitter must ask. True on a DFA artifact and on a VM HYBRID,
 * false on a non-hybrid VM artifact. */
bool pcrec_artifact_has_dfa_scan(Ctx *cx);
/* [START-LANDING] is the RECOVER row `landing`'s first-character guard
 * emitted in this artifact's DFA body (src/gen/emit_dfa.c): the entry mask's
 * DECODE reader, asked by both emitters before their prologue. */
bool pcrec_dfa_landing_guard(Ctx *cx);

/* [OPT-REVEND] L0 THE PATH DERIVATION's NEEDS HALF (locate_finish.md §2.7),
 * asked before any machine is built: does some FINISH row routed on this
 * compile's finisher route declare machine `m` (a `CAND_M*` bit)? Today only
 * `verify-at` on the DFA route declares the anchored machine, which is what
 * src/core/compile.c's `build_anchored_dfa` reads. src/gen/emit_dfa.c. */
bool pcrec_cand_finish_needs(Ctx *cx, unsigned m);

/* [CHOICE-TIES] WHAT THE BODY'S DFA SCAN PROVES, one reader's question
 * answered: the readers and the questions are src/gen/scan_asks.def's rows,
 * the answers src/gen/emit_dfa.c's, beside the start table. False where the
 * artifact runs no DFA scan. A SPAN or NEEDS reader asked before every
 * machine is final (E5) stops the compile. A LOOSENED reader is not held to
 * it: it may ask of a FAILED attempt's `Job`. */
typedef enum {
#define PCREC_SCAN_ASK(ID, NAME, QUESTION) SCAN_ASK_##ID,
#include "gen/scan_asks.def"
#undef PCREC_SCAN_ASK
    SCAN_ASK_N
} PcrecScanReader;
bool pcrec_scan_says(Ctx *cx, PcrecScanReader who);
/* The three answers as the listings print them (docs/spec/facts_listing.md
 * §4.6): whose scan it is, whose the span is, whether a text without the
 * needed text is refused, whether a count was loosened. Static texts. */
typedef struct { const char *scan, *span, *needs, *counts; } PcrecScanTexts;
PcrecScanTexts pcrec_scan_texts(Ctx *cx);
/* `--harness=scan-ask=`'s value, READER:yes or READER:no, as the lever's word
 * (`PcrecHarnessOptions.scan_ask`), or 0 where it is neither. */
unsigned pcrec_scan_ask_parse(const char *v);

/* [OPT-REVEND] L2 THE SIZE LADDER's rev-end clause (locate_finish.md §5 L2,
 * LR-S12): does dropping the anchored machine leave a member set that is a
 * STRICT SUBSET of this compile's (the path re-derived with it unbuilt)? A
 * `rev-end` tie that loses it relocates to the composite, which needs the
 * forward machine: dropping A would GROW such an artifact. The anchored
 * machine is the one droppable machine today. src/gen/emit_dfa.c. */
bool pcrec_cand_drop_anchored_shrinks(Ctx *cx);
/* [LANDWALK] is the landmark machine ML a member of this attempt's path (its
 * body is the landmark walk)? The `drop-landmark-walk` rung's applicability. */
bool pcrec_cand_lmwalk_member(Ctx *cx);
/* [OPT-REVEND] L2.1 the generated stamp rule's ABSENCE value for start-table
 * slot `slot` (a `CandSlot`), or NULL where the slot has none: what its stamp
 * reads where the path does not ask the slot. `--list-axes` shows it as the
 * axis's absence row. src/gen/emit_dfa.c. */
const char *pcrec_cand_absence(int slot);

/* [OPT-REVEND] L2 stage 2 THE VM ENTRY's FINISH ASKS (locate_finish.md
 * §2.3, §4.3): the search entry's hand (its inlined body's SPAN, or LOWER
 * where the boundary projects it or no body exists), NOMATCH, and the
 * match-here entry's AT; `verify-at`'s VM hat must finish the search hand
 * exactly where `mrl_win` arms the window ceiling. On a split ([ENG-TDFA]
 * U4d) AT alone. src/gen/emit_dfa.c. */
void pcrec_cand_finish_vm(Ctx *cx, bool mrl_win);

/* [ENG-TDFA] U4d the priming tables of a SPLIT's search, at file scope ahead
 * of its body: its machines are the product's, so they may carry a start-index
 * column. Nothing on any other VM artifact, whose prefilter is never primed.
 * src/gen/emit_dfa.c. */
void pcrec_emit_split_prime(Ctx *cx, StrBuf *c);

/* [OPT-REVEND] L0 the LOCATE ask of an artifact with NO DFA body (a VM
 * artifact without a prefilter), once, on CAND_ROUTE_VM (locate_finish.md
 * §2.2, LR-S6): it selects `composite`, whose walk there is the VM's own
 * search body, and emits nothing. src/gen/emit_dfa.c. */
void pcrec_cand_locate_vm(Ctx *cx);

#ifdef PCREC_CAND_TRACE
/* [OPT-REVEND] L0 the trace build's PATH record, one per artifact at the end
 * of its emission: `CANDPATH <finish> <locate> <members> <asks>`, the
 * derivation's own member set and asked cells, which the census's C5 and the
 * trace-vs-asks check read. Quiet: it prints no selection record. */
void pcrec_cand_path_trace(Ctx *cx);
#endif

/* [OPT-HYB-RESEED] How often the artifact's candidate-start scan stops, in
 * ppm of subject bytes (the prior's MASS over the set it tests; 1,000,000
 * when it tests none). src/gen/emit_dfa.c. */
unsigned pcrec_dfa_cand_ppm(Ctx *cx);

/* [START-TABLE] C6 THE START AXES' `--list-axes` ROWS: the `i`th row (from
 * 0) of the one start table `cand_rows[]` (src/gen/emit_dfa.c) listed under
 * `axis` (`prefilter`, `search-start`, `req-admit`, `req-use`, `hyb-reseed`,
 * `vm-anchor-bound`, `end-window`), in table order, as DATA: the listed name
 * and order, the deny bits the listing shows (the row's own, plus the FACT
 * deny that empties the landmark it reads, start_table.md §3.7), the stamp
 * macro and value the row projects into, and its `desc`. One projection for
 * every start axis, so the listing cannot state a row the walk does not
 * have. False, and `out` untouched, past the last. */
typedef struct {
    const char *name;
    int         order;
    uint64_t    deny;
    const char *stamp;
    const char *value;
    const char *desc;
    PcrecXSet   xdeny;   /* [FLAG-DEMOTE] the internal keys the listing shows */
} PcrecCandListRow;
bool pcrec_cand_list_row(const char *axis, int i, PcrecCandListRow *out);

/* D164 B3 THE `rev-end` WALK's FORM (src/gen/emit_dfa.c's `revend_forms[]`,
 * docs/design/endmark.md §R.1): whether the table applies to this compile (an
 * `end_pin = eol` body whose LOCATE row is `rev-end`), `nl_last` off the
 * reverse machine the Job holds now, the first-match walk over the
 * `Job.revend_*` inputs, and a form's row name. */
bool        pcrec_revend_form_asked(Ctx *cx);
bool        pcrec_revend_nl_last(Ctx *cx);
RevendForm  pcrec_revend_form(Ctx *cx);
const char *pcrec_revend_form_name(RevendForm f);
/* The compile's `mark_prio` as the listings spell it: `const<c>`, `none`,
 * `state-dependent`, or `unasked`. Arena text. */
const char *pcrec_mark_prio_name(Ctx *cx);

void pcrec_emit_c_string_literal(StrBuf *sb, const char *s, size_t len);
/* [M4-SUBST] src/gen/emit_dfa.c's shared block, abi digit and comment
 * escaper, for the subst emitter (replace_design.md §R3.8). */
void pcrec_emit_rx_abi_block(StrBuf *sb);
int  pcrec_artifact_abi(void);
void pcrec_emit_comment_bytes(StrBuf *sb, const char *s, size_t len);

/* [M4-SUBST] A PARSED SUBSTITUTION TEMPLATE (src/parse/subst_template.c,
 * docs/spec/subst_api.md §2-§3): a flat item list in template order, one item
 * per PIECE, and the REFERENCE LIST, every group the template references
 * other than group 0, each once, in first-appearance order. Arena-owned. */
typedef enum {
    SUBST_LIT,     /* lit[off, off + len): a run of literal bytes, `$$` decoded */
    SUBST_GROUP,   /* `$k` / `${k}` / `$&`: group `num`, reference `ref` (-1 for group 0) */
    SUBST_NAME,    /* `$name` / `${name}`: reference `ref` */
    SUBST_VAR,     /* `${!name}`: vrefs[ref], the caller's variable */
    SUBST_SUBJECT, /* `$_`: the whole subject */
    SUBST_BEFORE,  /* `` $` ``: the subject before the match */
    SUBST_AFTER,   /* `$'`: the subject after the match */
    SUBST_COND,    /* `${n:-text}` / `${n:+set:unset}` (module subst-extended): group
                    * `num`, reference `ref`; its SET branch is the next `nset` items,
                    * its UNSET branch the `nunset` after them (nested items included) */
    SUBST_CASE     /* `\U \L \u \l \E` (module subst-extended): `num` is the event,
                    * a SubstCaseEvent; no piece of its own */
} SubstItemKind;

/* A case-forcing event, in the order of subst_api.md §2¶13's table rows. */
typedef enum { SUBST_EV_UPPER, SUBST_EV_LOWER, SUBST_EV_ONE_UPPER, SUBST_EV_ONE_LOWER,
               SUBST_EV_END, SUBST_EV_CHAR, SUBST_NEVENTS } SubstCaseEvent;

typedef struct {
    SubstItemKind kind;
    size_t        off, len;   /* SUBST_LIT: its bytes in SubstTmpl.lit */
    int           ref;
    int           num;
    size_t        nset, nunset;   /* SUBST_COND: the items of each branch */
    size_t        pset, punset;   /* SUBST_COND: the pieces of each branch (§4¶7) */
} SubstItem;

/* One row of the reference list (subst_api.md §3¶2): a name with number -1,
 * or a number >= 1 with name NULL. */
typedef struct {
    const char *name;
    int         number;
} SubstRef;

typedef struct {
    SubstItem   *items;        /* template order; a SUBST_COND's branches follow it */
    size_t       nitems;
    size_t       npieces;      /* pieces per match, the gap included (§4¶5) */
    size_t       region;       /* the top-level item the CASE REGION starts at, or nitems */
    char        *lit;          /* every literal item's bytes */
    size_t       nlit;
    SubstRef    *refs;         /* the reference list, first-appearance order */
    int          nrefs;
    const char **vrefs;        /* `${!name}` names, first-reference order */
    int          nvrefs;
    int          maxnum;       /* the highest group number, or 0 */
    bool         uses_pcrec;   /* a module `subst-pcrec` form appears */
    bool         uses_ext;     /* a module `subst-extended` form appears */
    bool         enc_bound;    /* its meaning depends on its encoding (§2¶5): a
                                * non-ASCII byte, an escape naming a code point
                                * above 0x7F or `\N{U+..}`, or case forcing */
    size_t       lit_floor;    /* parser-private: no literal joins an item below it */
} SubstTmpl;

/* Parses `s[0, n)`, read in `encoding` (PCREC_ENC_*), into `t`; `extended`
 * selects module `subst-extended` (§2¶7). Returns 0, or -1 with `err` filled
 * (`err->input` = PCREC_ERR_INPUT_TEMPLATE, `pos` a template offset). */
int pcrec_subst_parse(Arena *a, const char *s, size_t n, int encoding, bool extended,
                      SubstTmpl *t, pcrec_error *err);

/* [M4-SUBST] The subst artifact's generation options (docs/spec/subst_api.md
 * §5). `prefix` must already be acceptable (`pcrec_prefix_acceptable`);
 * `header_name` is the `.h` the `.c` includes, or NULL for one
 * self-contained `.c`; `encoding` is the template's (`-e`, PCREC_ENC_*). */
typedef struct {
    const char *prefix;
    const char *header_name;
    int         encoding;
    bool        extended;      /* module subst-extended (`--features subst-extended`) */
} PcrecSubstOptions;

/* Emits the subst artifact for `t` (src/gen/emit_subst.c): `out->c_src`, and
 * `out->h_src` when a header is named, both malloc'd; false, `out` empty,
 * when one of its texts ran out of memory (`a` running out goes to `a`'s
 * landing). */
bool pcrec_emit_subst(Arena *a, const char *tmpl, size_t len, const SubstTmpl *t,
                      const PcrecSubstOptions *o, pcrec_output *out);

/* [M4-SUBST] THE SUPPORT UNIT (src/gen/emit_subst.c, docs/spec/subst_api.md
 * §10): its whole text, malloc'd, NULL out of memory; it depends on the pcrec
 * build alone. */
char *pcrec_emit_support(void);

/* THE SUBSTITUTION-TEMPLATE COMPILER (src/core/compile.c): parse, then
 * emit. Returns 0, or -1 with `err` filled. The only caller is the CLI until
 * [IFACE-PUSH] gives the template a library entry; there is no `Ctx` on this
 * path, so a detached `StrBuf` that runs out of memory is a diagnosed refusal
 * (K99), and one from its arena goes to `subst_body`'s landing (K226). */
int pcrec_subst_compile(const char *tmpl, size_t len, const PcrecSubstOptions *o,
                        pcrec_output *out, pcrec_error *err);
/* True iff `p` is a prefix `pcrec_compile` accepts (a C identifier within
 * PCREC_MAX_PREFIX_LEN, no reserved family); else false with `why` filled. */
bool pcrec_prefix_acceptable(const char *p, char *why, size_t whysz);
/* True iff `name` (NULL: no header) can stand in `#include "..."`; else false
 * with `why` filled. */
bool pcrec_header_name_acceptable(const char *name, char *why, size_t whysz);

/* [DD-14.FB] (D71 item 2, docs/spec/match_api.md §10.4) THE CALLER-BUFFER
 * SIZING SURFACE, as five facts the emitter that knows the run state's layout
 * hands to the two places that PUBLISH them -- the artifact's header (five
 * macros) and `rx_info` (four fields). It is a struct rather than five
 * parameters because both consumers take all of them and a positional list of
 * five integers is the shape a later edit silently transposes.
 *
 * A DFA ARTIFACT PASSES THE INERT SHAPE and the surface is still emitted:
 * spec §10.4 rules the whole surface present on every artifact, with the four
 * SIZING facts reading 0 (that engine has no resume stack to size) and the
 * alignment reading 1 (every pointer satisfies it) -- a deliberate departure
 * from §6.3's VM-only rule for capacity macros, because these five are what a
 * caller needs in order to CALL the artifact and engine selection is not the
 * caller's choice. `pcrec_bufsurface_inert()` is that shape, spelled once. */
typedef struct {
    long long resume_frames;      /* stamped DEFAULT capacity, in frames */
    long long trail_frames;       /* stamped DEFAULT capacity, in entries */
    int       resume_frame_size;  /* bytes per resume frame, THIS artifact */
    int       trail_frame_size;   /* bytes per trail entry, THIS artifact */
    int       align;              /* bytes; the alignment BOTH regions need */
} BufSurface;

/* `body_memcmp`: the engine body calls `memcmp` ([OPT-LITSCAN] S2a's VM
 * literal runs), so the prologue includes `<string.h>`; false on a DFA body. */
void pcrec_emit_prologue(Ctx *cx, const GenNames *g, int ncaps,
                         const BufSurface *bs, bool body_memcmp);

void pcrec_emit_dfa_engine(Ctx *cx, const char *fn, PcrecEntry ent);

/* [M5-SEAM] the per-encoding residual DEFINITIONS (src/enc/); the
 * matching declarations ride pcrec_emit_prologue. */
void pcrec_emit_residual(Ctx *cx);
/* The encoding's `static inline` entries (enc.h's `inline_def`) the
 * artifact's mask carries, for an engine emitter to place ahead of its body. */
void pcrec_emit_residual_inline(Ctx *cx, StrBuf *sb);

void pcrec_emit_info(Ctx *cx, const GenNames *g, int engine, const char *why,
                     long long budget, long long work, long long frames,
                     long long ceiling, const BufSurface *bs);

void pcrec_emit_main(Ctx *cx, const GenNames *g);
/* The artifact's end, both engines, after `rx_info`: the CPU target region's
 * close, then the `--emit-main` driver where requested (outside the region). */
void pcrec_emit_artifact_end(Ctx *cx, const GenNames *g);


/* ---- driver -- defined in src/core/compile.c and compile_defs.c ------
 *
 * The PIPELINE DRIVER, which sits ABOVE `gen` in the layer order even
 * though its two files live under `src/core/` -- see `src/CLAUDE.md`. */

/* The `--source` compile entry: `pcrec_compile` plus a definition set.
 * INTERNAL, and deliberately not a `pcrec_options` field — D20 keeps the
 * public option surface scalar, and a definition set is a FILE's property
 * that only the `.rxt` reader can build. A library caller that wants
 * composition gets it through [LIB], not by growing this struct.
 *
 * [REVW.3] IT LIVES IN ITS OWN TRANSLATION UNIT, `src/core/compile_defs.c`,
 * and that is the whole point of the file: it is the ONE object that names
 * `pcrec_rxt_compose`, so `compile.o` names no `rxt_*` symbol and the `.rxt`
 * tier reaches a linked program only through `cli/main.c`'s own call to this
 * entry. */
int pcrec_compile_defs(const char *pattern, const pcrec_options *opt,
                       const RxtDefs *defs, const PcrecEmitIn *in,
                       pcrec_output *out, pcrec_error *err);

/* ---- [COMPOUND] derivations (src/opt/derive.c) ---------------------------
 *
 * `pcrec_derive_split_q`: [MATCH-SPLIT]'s Q -- P with its floor anchors
 * killed and pruned (compound.md §B.1). A tree-hook (PcrecComposeFn); a
 * decline refuses the compile. `pcrec_ast_crosses_attempts`: does a node
 * carry a row with RF_CROSSES_ATTEMPTS (admission A3). */
struct Ast *pcrec_derive_split_q(Ctx *cx, struct Ast *root);
bool pcrec_ast_crosses_attempts(const struct Ast *root);

/* ---- [COMPOUND] the compound tool's parts (src/core/compound.c) ----------
 *
 * docs/design/compound.md §A.1/§A.5. A PART is the unchanged pipeline run on
 * a derived input, rendered as `<prefix>__<role>` inside a compound's one
 * artifact. Its OPTIONS are the parent's with `flags_set` OR-ed in and
 * `flags_clear` masked out, its engine and bound stated, and nothing else
 * inherited by accident: every field below is stated by every part, and
 * `pcrec_comp_part_check` refuses one that is not. */

/* A derivation: an AST rewrite at the composer hook. `pcrec_derive_none` is
 * the explicit "no derivation", so a NULL pointer can only mean unstated. */
typedef struct {
    const char *name;
    PcrecComposeFn fn;      /* NULL only on `pcrec_derive_none` */
} PcrecDerive;
extern const PcrecDerive pcrec_derive_none;
extern const PcrecDerive pcrec_derive_split_q_row;   /* src/opt/derive.c */

/* A part's engine, stated: the zero value is UNSTATED, never AUTO. */
typedef enum {
    PCREC_PE_UNSTATED = 0,
    PCREC_PE_AUTO,
    PCREC_PE_DFA,
    PCREC_PE_VM
} PcrecPartEngine;

/* What the controller reads from a part: the closure's kept roots. */
#define PCREC_PART_NEED_SEARCH      (1u << 0)
#define PCREC_PART_NEED_MATCH_CAPS  (1u << 1)
#define PCREC_PART_NEED_NEXT_POS    (1u << 2)
#define PCREC_PART_NEED_VALID_UPTO  (1u << 3)
#define PCREC_PART_NEED_ALL         ((1u << 4) - 1u)

/* The longest role: a part prefix is the parent's plus `__` and the role. */
#define PCREC_PART_ROLE_MAX 3

/* A part's GROUP MAP into the compound's ONE captures array, in the parent's
 * numbering (D163 add. 3; compound.md §A.1): the pad rule and the
 * slot-coverage check are read off it. The zero value is UNSTATED, never a
 * default. Only IDENTITY is built (a part derived from the parent: callee
 * group g is caller slot g); the offset and table maps arrive with their
 * first client (client 7, a standalone sub-pattern part, on its trigger). */
typedef enum {
    CG_UNSTATED = 0,
    CG_IDENTITY
} CompGroupsKind;

typedef struct {
    CompGroupsKind kind;
} CompGroups;

typedef struct {
    const char *role;            /* 1..3 of [a-z0-9]: the part's `__<role>` */
    const PcrecDerive *derive;   /* &pcrec_derive_none, or a derivation */
    uint64_t flags_set;          /* option flags forced ON for this part */
    uint64_t flags_clear;        /* ... forced OFF */
    PcrecPartEngine engine;      /* stated, never inherited */
    PcrecEmitBound bound;        /* PCREC_PB_NONE or PCREC_PB_ONE_ATTEMPT */
    unsigned need;               /* PCREC_PART_NEED_*: what the controller reads */
    CompGroups groups;           /* the map into the one captures array */
} CompPart;

/* THE TABLE-BUILD SELF-CHECK for one part: NULL when every field is stated
 * and consistent, else the first field that is not (a static string). */
const char *pcrec_comp_part_check(const CompPart *part);

/* Compiles `pattern` as part `part` of a compound whose parent options are
 * `parent` (its `prefix` the compound's), into `out->c_src` (self-contained
 * text, no header); the part's derivation reports to `report` (or NULL).
 * Returns 0, or -1 with `err` filled: a part that crosses a limit under its
 * options DECLINES, which declines its row; any other failure is the whole
 * compile's (K235). An
 * unstated or inconsistent part is an internal-error refusal. */
int pcrec_compile_part(const char *pattern, const pcrec_options *parent,
                       const CompPart *part, PcrecDeriveReport *report,
                       pcrec_output *out, pcrec_error *err);

/* What a part's compile reports to the walk at its success: a declared
 * projection of the part's own selections (A4/A5 read it, the controller's
 * pad reads `ncaps`), never a parse of its text. */
struct PcrecPartFacts {
    bool dfa;               /* the DFA emitter wrote it (`fit.chosen`) */
    bool degraded;          /* a fallback-table row fired on its compile */
    bool end_seeded;        /* its LOCATE walk is seeded at the subject end
                               (`CandLocate.end_seeded`, the `rev-end` walk) */
    int ncaps;              /* its `<P>_NCAPS` */
    bool moving;            /* its groups move, so it has a search that reports
                               the match alone, `<P>__span` */
    bool guarded;           /* its entries refuse a mid-character position */
    bool utf_check;         /* its entries run the subject check */
    uint32_t includes;      /* the kit's header facts for its text (MF_INC_*) */
    size_t simd_guarded;    /* the CPU-guarded bytes its text carries, and */
    PcrecEmitSize simd_size;/* their caps breakdown, carried into the shell */
    ptrdiff_t simd_instead; /* K264 its replaced pieces' record, likewise */
    size_t scaf_guarded;    /* [FINDALL-NEXT] its scaffold bytes, and */
    PcrecEmitSize scaf_size;/* their breakdown, carried into the shell */
    void **hold;            /* in: the OUTER compile's arena hold that owns
                               the heap string below ([K163]; compound.c
                               `walk_part` writes it before the part compiles,
                               the part's compile_driver stores into it) */
    const char *memfn_forms;/* its `MEMFN_FORMS` value (heap, in `*hold`) */
    void **dec_hold;        /* in: a second hold, for the rows below */
    const PcrecDecision *decs;/* its decision rows, for the shell's record
                               (heap, one block in `*dec_hold`) */
    unsigned find_consulted;/* the queries any of its attempts consulted
                               (a bit per `PCREC_FQ_*` row), for the shell's
                               knowledge stamp (window_contract.md §3.7.3a) */
    bool meas_consulted;    /* [MEASURE-SET] M0 any of its attempts' kit read
                               consulted the measurement set (§3.5) */
    bool copyable;          /* [ENTRY-TABLE] E1 its search body can be copied
                               into a caller: the part compile's job-wide
                               `!Job.pl.uncopyable` (no label table) */
    size_t layout_bytes;    /* its text's part-layout mark bytes, carried
                               into the shell (StrBuf.layout_bytes) */
};

/* ---- [COMPOUND] THE ROW TABLE (src/core/compound.c; compound.md §A.1-§A.3)
 *
 * `compound_rows[]` is a first-match table at the driver tier: a client is a
 * row, its admission a LIST of named conjuncts (D163 add. 4 (b)) the walk
 * runs in table order -- every `CC_PRE` one, then the parts' compiles, then
 * every `CC_POST` one -- the first failing conjunct ending the row by `id`.
 * Its parts are `CompPart`s; its controller a COMBINATOR over them
 * (`CompComb`, written by src/gen/emit_compound.c, never by the row). */
typedef enum { CC_UNSTATED = 0, CC_PRE, CC_POST } CompPhase;

/* The controller's combinator (compound.md §A.2). Only `first-nonzero`
 * has a client; the others arrive with theirs (§D). */
typedef enum { COMB_UNSTATED = 0, COMB_FIRST_NONZERO } CompComb;

/* The walk's state, which a conjunct reads (compound.c). */
typedef struct CompWalk CompWalk;

typedef struct {
    const char *id;          /* "A1".., stable: the listing and the controls */
    const char *name;        /* the words the listing shows */
    CompPhase phase;
    bool (*holds)(CompWalk *w);
} CompConj;

typedef struct {
    const char *name;        /* stamped `<PREFIX>_COMPOUND "<name>"` */
    const CompConj *conj;
    int nconj;
    const CompPart *parts;
    int nparts;
    CompComb comb;           /* the controller: comb(parts[arg[0]], parts[arg[1]]) */
    int arg[2];
    unsigned state_words;    /* compound.md §C; 0 until [FINDALL-NEXT] */
} CompRow;

/* THE TABLES' SELF-CHECK (compound.md §A.1, §A.2): every part stated
 * (`pcrec_comp_part_check`), placed as a part by `compound_place[]` (rows
 * 1-2; row 3 is an in-Job row mis-placed), every row's conjunct list stated,
 * non-empty, unique by id and `CC_PRE` before `CC_POST`, its combinator
 * type-checked against its parts' entry types, and every group map one the
 * build has. NULL when the tables hold, else what fails (static text). */
const char *pcrec_compound_tables_check(void);
/* The same check over any row list: the unit drive's planted tables. */
const char *pcrec_compound_rows_check(const CompRow *rows, int nrows);
/* The `i`th row of `compound_rows[]`, NULL past the last (the unit drive's
 * view of the table). */
const CompRow *pcrec_compound_row(int i);
/* `compound_place[]`'s row for `part`: 1 `different-tree`, 2
 * `different-options`, 3 `erasure-only` (an in-Job row, never a part). */
int pcrec_compound_place(const CompPart *part);

/* THE WALK (compound.md §A.3): for P's plain compile `cx`, its machines
 * built and nothing emitted yet, and P's tree `root`, walks
 * `compound_rows[]` and sets `cx->job->comp_shell` to the first admitted
 * row's shell, or leaves it NULL (the plain artifact ships). A part that
 * refuses, a conjunct that fails or a row whose type check fails declines
 * the row; nothing here refuses the compile. */
void pcrec_compound_walk(Ctx *cx, const struct Ast *root);

/* THE SHELL: what the walk hands the DFA emitter when a row admits
 * (compound.md §A.5, §B.2). The emitter writes P's own prologue, stamps,
 * residuals, `rx_info` and `main` -- the compound's ONE artifact -- and in
 * place of P's engine and entries the parts' texts and the controller
 * (src/gen/emit_compound.c). Owned by `Job.comp_shell`; the shell is
 * arena, and so are the texts: each part's heap output is stored into an
 * arena hold as its compile returns (`pcrec_arena_hold`, [K155]). */
#define PCREC_COMP_MAXPARTS 2
typedef struct PcrecCompShell {
    const char *row;                          /* the admitted row's name */
    CompComb comb;
    const char *role[PCREC_COMP_MAXPARTS];    /* comb's operands, in order */
    char *text[PCREC_COMP_MAXPARTS];          /* NULL: the operand is never */
    PcrecPartFacts facts[PCREC_COMP_MAXPARTS];
    bool floor_any;     /* the first operand is asked at every position
                         * (P carries `\G`), not only at offset 0 */
    int ncaps;          /* the caller's slot count (P's `<P>_NCAPS`) */
} PcrecCompShell;

/* src/gen/emit_compound.c -- the shell's body: the parts' texts (their
 * CPU-guarded byte records carried into `csb`), ahead of the controller's
 * three matcher entries, which `pcrec_emit_entry` writes through their rows:
 * `<p>_search` by the `first-nonzero` emitter below, `<p>_match` and
 * `<p>_match_caps` by the `finish-at` emitter's PART form, which calls
 * `pcrec_emit_compound_match`. Each part call is handled by the ONE
 * call-site code table (compound.md §A.14). */
void pcrec_emit_compound_parts(Ctx *cx, const PcrecCompShell *sh);
/* The `first-nonzero` combinator's ONE emitter, as `<p>_search` (§B.2). */
void pcrec_emit_compound_search(Ctx *cx, StrBuf *c, const PcrecCompShell *sh,
                                const char *searchfn, PcrecEntry ent,
                                const char *upper);
/* The first part's one bounded attempt at `ctx->pos`, as `e` (`_match` or
 * `_match_caps`), its name by the one accessor (§B.3). */
void pcrec_emit_compound_match(Ctx *cx, StrBuf *c, const PcrecCompShell *sh,
                               PcrecEntry e, const char *upper);

/* ---- [COMPOUND] E0c THE COMBINATOR EMITTERS (src/gen/emit_comb.c;
 * docs/design/compound_entries.md §4.1, §5.1) -----------------------------
 *
 * An entry is written by its ROW's combinator emitter: `entry_rows[]` says
 * which combinator the entry is on this shape, and the engine emitter says
 * only what that combinator is built from, one member per combinator. The
 * row picks the member read; a row whose member the engine did not supply is
 * an internal error, so the table and the emitters cannot disagree in
 * silence. */

/* `forward(storage)`: how a forwarding entry binds the working storage. */
typedef enum {
    PCREC_FWD_INERT,      /* DFA `_in`: the descriptor is unused; call the
                           * un-suffixed sibling (spec §10.4) */
    PCREC_FWD_CALLER,     /* VM `_in`: a NULL descriptor IS the un-suffixed
                           * call; else bind the caller's and run `_run` */
    PCREC_FWD_OWN,        /* VM un-suffixed: bind the stamped default
                           * storage and run `_run` */
    PCREC_FWD_OWN_TIERED, /* ... on the fast tier, escalating to the deep
                           * tier on a FRAMES give-up ([OPT-1]) */
    PCREC_FWD_EMPTY       /* ... forward to `_in` through the empty
                           * descriptor (the [CC-DIFF] forward rungs) */
} PcrecFwdBind;

typedef struct {
    PcrecFwdBind bind;
    const char *frames_code;   /* OWN_TIERED: the give-up code that escalates */
    bool fast_no_compact;      /* OWN_TIERED: the run state has a trail
                                * compaction floor the fast tier sets to never
                                * (K134; the VM's `trail_gc_floor`) */
} PcrecFwd;

/* src/gen/emit_comb.c -- `forward`'s binding texts for a caller that is not
 * one of the six entries (the find-all iterator's step): the CALLER binding
 * of descriptor `d` to the local `run` at `indent`, and the OWN/OWN_TIERED wrapper
 * `name(params)` that binds its own storage and hands it to
 * `callee(runargs)` (`deepargs` on the deep tier's re-run). */
void pcrec_emit_caller_bind(StrBuf *c, const char *indent, const char *p, const char *d);
void pcrec_emit_own_binding(Ctx *cx, StrBuf *c, const GenNames *g, bool tiered,
                            const char *storage, const char *ret, const char *name,
                            const char *callee, const char *params,
                            const char *runargs, const char *deepargs,
                            const char *frames_code, bool fast_no_compact);

/* `finish-at`: which body answers `_match`/`_match_caps` -- axis G's forms
 * (the FINISH row's action) and the compound's. */
typedef enum {
    PCREC_FIN_FILTER,     /* search from `ctx->pos`, keep a match there */
    PCREC_FIN_VERIFY,     /* the anchored machine's own body (`unwrapped`) */
    PCREC_FIN_NOMATCH,    /* a body that matches nothing */
    PCREC_FIN_PART        /* a compound's first part, one attempt */
} PcrecFinForm;

typedef struct {
    PcrecFinForm form;
    const PcrecCompShell *shell;   /* PART */
} PcrecFinish;

/* What an engine emitter hands `pcrec_emit_entry`: the member for the
 * combinator(s) the entry can be on its shapes, NULL elsewhere. */
/* [FINDALL-NEXT] `iterate`: the shape of the find-all iterator's STEP
 * (src/gen/emit_iter.c). The engine writes the search body `<p>__find` and,
 * where the artifact can report an empty span, the retry `<p>__retry`; this
 * says how to call them. */
typedef struct {
    bool vm;                    /* a VM artifact: a step takes a bound run state */
    bool retry;                 /* the NOTEMPTY_ATSTART retry is emitted */
    bool vars;                  /* the search takes the caller's variables */
    PcrecFwdBind own;           /* VM: how the iterator binds its own storage
                                 * (OWN, OWN_TIERED or EMPTY, `<p>_search`'s) */
    const char *frames_code;    /* VM OWN_TIERED: the code that escalates */
    bool fast_no_compact;       /* VM OWN_TIERED: as `PcrecFwd`'s */
    bool dfa_spans;             /* the DFA success writer wrote the span the
                                 * search reports (a DFA artifact, and a VM
                                 * artifact whose search ends at the DFA's
                                 * answer): the step reads the end as that
                                 * writer stores it, `pcrec_span_slot` */
} PcrecIterText;

typedef struct {
    const PcrecFwd *fwd;            /* forward */
    const PcrecFinish *fin;         /* finish-at */
    const char *body;               /* locate-then-finish: the DFA body's name */
    const PcrecCompShell *shell;    /* first-nonzero */
    const PcrecIterText *iter;      /* iterate */
} PcrecEntryText;

/* Writes entry `e` into `csb` through its row's combinator emitter, or
 * nothing where the closure omits `e`; true iff it wrote. */
bool pcrec_emit_entry(Ctx *cx, const GenNames *g, PcrecEntry e,
                      const PcrecEntryText *t);

/* src/gen/emit_dfa.c -- the anchored match-here entry (axis G's
 * `unwrapped` form): the anchored machine's accessor block and `_match`'s
 * own body. The `finish-at` emitter's VERIFY form calls it. */
void pcrec_emit_dfa_anchored_match(Ctx *cx, StrBuf *c);

/* [ENG-TDFA] RF-3 THE ONE DFA SUCCESS WRITER's caller shape: how a success
 * site writes group 0 and fills the groups above it (`group_fill_rows[]`). Every
 * DFA success site (the search body's, both retry writers', the attempt
 * loop's, and the anchored `_match_caps` delegate's) passes one of these to
 * `pcrec_emit_dfa_success` (src/gen/emit_dfa.c); the fields are the ways the
 * sites' emitted bytes differ, nothing else.
 *
 * `guard` sets BOTH the group-0 line shape and whether the fill carries its
 * own `if (A)`. The three guard x fill combinations in use are the legal
 * ones: EACH + SEARCH (the search body's success, `emit_search_success`),
 * FILL + SEARCH (both retry writers), BLOCK + ALWAYS (the anchored
 * `_match_caps` delegate); a new site picks one of these, and a fourth
 * combination is a design question, not a value to pick. */
typedef enum {
    PCREC_SUCC_GUARD_EACH,  /* `if (A) { A[0][0] = ...; A[0][1] = ...; }` on
                             * one line, then the fill under its own `if (A)` */
    PCREC_SUCC_GUARD_FILL,  /* the two group-0 lines unguarded (A is never
                             * NULL there), the fill under `if (A)` */
    PCREC_SUCC_GUARD_BLOCK  /* one `if (A) {` block around the group-0 lines
                             * and the unguarded fill */
} PcrecSuccGuard;
typedef enum {
    PCREC_SUCC_FILL_SEARCH, /* only on the artifact's own DFA search (never the
                             * VM hybrid's prefilter) with NCAPS > 1 */
    PCREC_SUCC_FILL_ALWAYS, /* always written (a run-time no-op at NCAPS 1) */
    PCREC_SUCC_FILL_CALLER  /* never: `<p>__span`, whose callers write them */
} PcrecSuccFill;
typedef struct {
    const char    *spans;   /* the array written: `capture_spans`, ... */
    PcrecSuccGuard guard;
    PcrecSuccFill  fill;    /* the FILL GATE */
    const char    *start, *end;  /* the MATCHED span's emitted expressions: group
                                  * 0, and what a fixed group is counted from
                                  * (`start + k`, `end - k`); spliced
                                  * UNPARENTHESISED after `(ptrdiff_t)`: a
                                  * single operand, or a sum whose FIRST operand's
                                  * type already makes it ptrdiff_t
                                  * (`ctx->pos + rx_len`); parenthesising would
                                  * move emitted bytes */
    const char    *ret;     /* the `return` expression, NULL = no return */
    const char    *ind;     /* the indent of the site's first line */
    const char    *subject, *length;    /* the text and its length, for the walk
                             * that finds moving groups; NULL where the site
                             * can write none */
    bool           retry;   /* the match is one of the retry after an empty one */
} PcrecSuccess;
void pcrec_emit_dfa_success(Ctx *cx, StrBuf *c, const PcrecSuccess *s);
/* src/gen/emit_finish.c -- `<prefix>__groups`, the walk that finds the moving
 * groups of a match (`Job.finish`), and the call of it at success site `s`,
 * which leaves each edge's value in `moved[]`. */
void pcrec_emit_finish(Ctx *cx, StrBuf *c);
void pcrec_emit_finish_call(Ctx *cx, StrBuf *c, const PcrecSuccess *s, const char *ind);
/* src/gen/emit_dfa.c -- function `fn` of entry `ent`: the search `<p>__span`,
 * then the groups of its match. */
void pcrec_emit_search_groups(Ctx *cx, StrBuf *c, const char *fn, PcrecEntry ent);
/* src/gen/emit_dfa.c -- the text of one side of a group's span as that writer
 * stores it, for a reader in the same artifact. */
const char *pcrec_span_slot(Ctx *cx, const char *a, int n, bool end);

/* src/gen/emit_dfa.c -- the DFA search entry's head (K24's `noclone`, the
 * signature, P's caller-position prologue), shared with the controller. */
void pcrec_emit_search_head(Ctx *cx, StrBuf *c, const char *fn, PcrecEntry ent);
/* [FINDALL-NEXT] src/gen/emit_dfa.c -- `<p>_search` as its caller-position
 * prologue over the body `<p>__find`; and the DFA iterator's retry
 * `<p>__retry`, the notempty machine's anchored scan (Job.nedfa). */
void pcrec_emit_search_wrapper(Ctx *cx, StrBuf *c, const char *fn);
void pcrec_emit_dfa_retry(Ctx *cx, StrBuf *c);
/* [FINDALL-NEXT] src/gen/emit_iter.c -- the shared block's `rx_iter` and its
 * setters, the header's typed buffers setter and `_next` declaration, and
 * `iterate`'s one emitter (the bind, the step, `<prefix>_next`). */
void pcrec_emit_iter_abi_types(StrBuf *sb);
void pcrec_emit_iter_buffers_setter(StrBuf *sb, const char *prefix);
void pcrec_emit_next_decl(StrBuf *sb, Ctx *cx, bool batch, bool twin);
/* Does the entry request name the find-all iterator (`next` or `next_n`)? */
bool pcrec_iter_requested(const Ctx *cx);
void pcrec_emit_iterate(Ctx *cx, StrBuf *c, const GenNames *g,
                        const PcrecIterText *t);
/* [FINDALL-NEXT] src/gen/emit_iter.c -- THE RETRY TABLE: how the find-all
 * iterator retries an empty match at its position (PCRE2's NOTEMPTY_ATSTART
 * retry), one declared row per way, first match. A row's `needs` names what
 * the artifact must carry for it: the driver builds the notempty machine
 * (`Job.nedfa`) where the winner needs it, the VM emitter writes the
 * guarded matcher copy, and `<PREFIX>_ITER_RETRY` prints the winner's
 * `tok`. */
enum { PCREC_ITER_NEEDS_NEDFA = 1u << 0, PCREC_ITER_NEEDS_GUARDED = 1u << 1 };
typedef struct {
    const char *name;                   /* the row */
    const char *tok;                    /* the stamp's value: what a caller sees */
    bool      (*applies)(Ctx *cx);
    unsigned    needs;                  /* PCREC_ITER_NEEDS_* */
} PcrecIterRetryRow;
const PcrecIterRetryRow *pcrec_iter_retry_of(Ctx *cx);

/* src/gen/stamp_kinds.c -- THE STAMP CATALOGUE (compound.md §A.7): every
 * stamp an emitter writes, PATTERN-level (true of the pattern and the caller
 * contract whichever machine runs: P's value on a compound) or MACHINE-level
 * (one machine's route or strategy: its declared compound value). The
 * `Ctx.stamp_filter` a compound shell sets; an unclassified stamp is an
 * internal error. */
const char *pcrec_stamp_compound_filter(Ctx *cx, const char *name,
                                        const char *value);
/* Is `<PREFIX>_<name>` (len bytes after the prefix) a contract stamp: a
 * catalogue row not marked internal (match_api.md §6.3.1¶10)? */
bool pcrec_stamp_is_contract(Ctx *cx, const char *name, size_t len);

/* src/gen/emit_dfa.c -- [KIT-VERIFY] U1 (kit_proof.md §2.6): is the body's
 * LOCATE walk seeded at the subject end (split's A5, through the part's
 * facts)? */
bool pcrec_cand_locate_end_seeded(Ctx *cx);
/* The same compile's body route (`CandRoute`: the engine of the machine it
 * runs) and its `<P>_NCAPS`. */
int pcrec_cand_body_route(Ctx *cx);
/* [KIT-VERIFY] U1 Z2 is this compile's FINISHER route CR_DFA (`cover_conj[]`
 * C1, kit_proof.md §1.1): a DFA body whose caller-facing entries the DFA
 * emitter writes, so no group above 0 is live. */
bool pcrec_cand_finisher_dfa(Ctx *cx);
/* [COVER-CAP] the `--emit-facts` `cover` section's cells for this attempt
 * (docs/spec/facts_listing.md §4.5; src/gen/known.c): `why`, `k`,
 * `exact_len`, `sets`, read from the LAST cover decision's record (never a
 * second walk), or `unasked` where no LOCATE ask reached it. */
void pcrec_cover_listing_cells(Ctx *cx, const char *cells[4]);

/* ---- [LANDWALK] stage 1: the landmark walk (src/gen/lmwalk.c; design
 * docs/dev/lanes/p1dsg3_report.md rev 2 + p1build_report.md rev 3) ----
 *
 * THE ADMISSION of the LOCATE row `landmark-walk`, one decision per attempt
 * (memoized on `Job.lmwalk`, keyed like `pcrec_cover` on the machines it
 * read): `lmwalk_conj[]` walked over each candidate landmark, a byte class at
 * a top-level concatenation position of a one-branch pattern, with the
 * non-empty prefix P before it. The first failing row is `why` (NULL: every
 * PRE row holds; the POST row `machine` is read live, `Job.lm_built`). */
typedef struct PcrecLmwalk {
    const char   *why;          /* the first failing row's id, or NULL      */
    int           at;           /* the landmark's top-level position        */
    uint8_t       set[32];      /* the landmark's byte set L                */
    struct Ast   *pl;           /* the cut P·L (a fresh A_CAT spine)        */
    long long     margin;       /* `pcrec_landmark_margin`'s value          */
    /* the counterfactual NEXT read (`pcrec_cand_lmwalk_next_cf`): its row's
     * token, and the start set it proves (`has_set` false: every byte) */
    bool          cf_done;
    const char   *cf_tok;
    bool          cf_has_set;
    uint8_t       cf_set[256];
    /* the memo key: the machines the decision read, and whether the DFA
     * finishes the search */
    bool          key_ok, key_fin;
    const void   *key_st, *key_ast, *key_fst;
    int           key_n, key_fn;
} PcrecLmwalk;
/* TEMPORARY (D257), src/gen/known.c: does the pattern keep the forward scan
 * because it has groups to fill, the window search would take it, and no place
 * of its match admits at most two byte values? Read by the row `narrow-place` of `lmwalk_conj[]`; the row of
 * that name in `cover_conj[]` computes it. */
bool pcrec_wide_groups(Ctx *cx);
/* The decision, walked on first ask (src/gen/lmwalk.c). Reads `Job.lm_root`. */
const PcrecLmwalk *pcrec_lmwalk(Ctx *cx);
/* THE BUILD GATE (r7 FIX-4): false under the row's deny (`-fno-landmark-walk`,
 * the `drop-landmark-walk` rung's retry) BEFORE any row runs, else whether
 * every PRE row holds. The driver builds ML where it answers true. */
bool pcrec_lmwalk_admits(Ctx *cx, struct Ast *root);
/* The listing of `lmwalk_conj[]` (`--list-axes`' `landmark-walk` axis): row
 * `i`'s id and words, false past the end. */
bool pcrec_lmwalk_conj_row(int i, const char **id, const char **phase, const char **desc);
/* THE COUNTERFACTUAL NEXT READ (src/gen/emit_dfa.c; rev 2 "The NEXT read
 * cycle"): NEXT's selection for the forward DFA body in the world WITHOUT the
 * walk (`PCREC_NO_LANDMARK_WALK` set for the whole evaluation), read by
 * LOCATE through its declared edge, and the start set that row proves, asked
 * of the kit by LOCATE after NEXT's frame closed; the facts' `used` record is
 * restored (r7 FIX-5). Fills `lw->cf_*`. */
void pcrec_cand_lmwalk_next_cf(Ctx *cx, PcrecLmwalk *lw);
/* [LANDWALK] (r5 SLOT-5, U-c) THE LANDMARK MARGIN, the one primitive the
 * handoff's K admission and the walk's rarity row read: with `h` the prior's
 * mass on the landmark's hit, `m` on the start set (both ppm) and `k` the
 * bytes per hit not skipped, `(10^6 - k*h)*m - 10^6*h`; positive admits.
 * `h == 0` admits (1); `k*h >= 10^6` declines (-1). */
long long pcrec_landmark_margin(unsigned long long h, unsigned long long m, long long k);
int pcrec_dfa_ncaps(Ctx *cx);

/* src/core/compile.c — the describe route: the running capture count
 * (§18.1; the CLI's --count-groups channel), or -1 with `err` filled on the
 * same refusal pcrec_compile would give — by construction since
 * [VLOOKBEHIND] stage 2, which drives the compile's passes through
 * `pcrec_postresolve` and emits nothing. `features` is the caller's resolved
 * spec (NULL: the empty mask). Internal, like the dumps. */
int pcrec_count_groups(const char *pattern, const char *features,
                       pcrec_error *err);

/* src/core/compile.c — THE PIPELINE DRIVER'S ONE EXPORTED FACE. `compile.c`
 * holds the tree's only compile `setjmp` and one `static compile_driver`
 * behind it; `pcrec_compile` and `pcrec_emit_ir` call that directly, and
 * this is how the ONE entry that lives in another translation unit —
 * `pcrec_compile_defs`, in `src/core/compile_defs.c`, so that `compile.o`
 * names no `rxt_*` symbol ([REVW.3], lens 6's R1) — reaches it.
 *
 * It is a face and not a second pipeline: its whole body is the forward,
 * and there is still exactly one FAIL `setjmp`, one retry ladder and one
 * compile. The static function keeps its own name deliberately — see the
 * definition site for why (a bare `compile_driver` in a library's symbol
 * table, against ~30 comments across the tree that cite the driver by
 * name). `ir_out` and `compose` are never both non-NULL today and nothing
 * enforces that, because nothing needs to. */
int pcrec_compile_driver(const char *pattern, const pcrec_options *opt,
                         pcrec_output *out, pcrec_error *err, char **ir_out,
                         const RxtDefs *defs, PcrecComposeFn compose,
                         PcrecFactsHook facts_hook, PcrecListing *facts_out,
                         const PcrecEmitIn *emit_in);
/* src/core/compile.c: frees every section's rows and leaves them empty. */
void pcrec_listing_free(PcrecListing *l);

/* src/core/compile.c — [COMPOUND] the harness lever's entry (compound.md
 * §A.11): `pcrec_compile` under the harness-only options. Declared here and
 * in no header a caller includes. */
int pcrec_harness_compile(const char *pattern, const pcrec_options *opt,
                          const PcrecHarnessOptions *hopt, pcrec_output *out,
                          pcrec_error *err);

/* src/core/compile.c — [M4.5c] DD-8's `--emit-ir`: compile as usual but return
 * the VM program LISTING instead of the C. malloc'd, caller frees; NULL with
 * `err` filled on any refusal, including the honest one for a pattern that
 * does not compile to the VM at all. Internal, like the syntax dumps: the CLI
 * and the test suite are its only consumers. */
char *pcrec_emit_ir(const char *pattern, const pcrec_options *opt,
                    const PcrecEmitIn *in, pcrec_error *err);
/* [INLINE-C] src/core/compile.c: the CLI's `--pattern` compile with a
 * driver emission input (`--callout`, `--code-header`, the `#line` source). */
int pcrec_compile_in(const char *pattern, const pcrec_options *opt,
                     const PcrecEmitIn *in, pcrec_output *out,
                     pcrec_error *err);

/* src/dump/facts_dump.c — [PATFACTS] `--emit-facts`: the pattern-facts
 * record as a `docs/spec/table_contract.md` listing
 * (`docs/spec/facts_listing.md`). One ordinary compile per encoding in
 * `encs[0..nenc)` (the caller's own `-e` when `nenc` is 0), with `defs` (a
 * `.rxt` target's definition set, else NULL) composed as a compile does, rows
 * concatenated under each section. malloc'd, caller frees; NULL with `err`
 * filled when a compile refuses. `in` (NULL: none) carries what the CLI's
 * compile would pass, today the numbered callouts' declarations, so the
 * listing describes the pattern the compile builds. Internal, like
 * `pcrec_emit_ir`. */
char *pcrec_emit_facts(const char *pattern, const pcrec_options *opt,
                       const RxtDefs *defs, const PcrecEmitIn *in,
                       const int *encs, int nenc, pcrec_error *err);


/* ---- dump -- defined under src/dump/ --------------------------------*/

/* src/dump/callouts_dump.c — [INLINE-C] stage 3 `--list-callouts` (the
 * reviewer's view, inline_c.md §5.6): the listing's header, and one target's
 * rows, from a DESCRIBE + REVIEW compile of `pattern` under `defs` (its C
 * discarded). `target` fills the first column. malloc'd, caller frees; NULL
 * with `err` filled when the compile refuses. */
const char *pcrec_list_callouts_header(void);
char *pcrec_list_callouts(const char *pattern, const pcrec_options *opt,
                          const RxtDefs *defs, const PcrecEmitIn *in,
                          const char *target, pcrec_error *err);

/* src/dump/syntax_dump.c — rendering the registry as text (SR-3). Both
 * renderers return a malloc'd string the caller frees; `flavours` of 0 means
 * "no filter". These are INTERNAL on purpose: the CLI and the test suite are
 * the only consumers today, and promoting one function into lib/pcrec.h later
 * is easy in a way that un-promoting it is not. */
char *pcrec_syntax_tsv(unsigned flavours);

/* [DD-11.2] `--list-definitions`, the fifth registry surface (D85,
 * docs/design/definitions_table.md §5). Walks the same rows
 * `pcrec_syntax_tsv` does, through the same rendering helpers
 * (src/dump/syntax_dump.c), so the two dumps join on `kind`/`selector`/
 * `syntax` by construction. Takes `--flavour` exactly like `pcrec_syntax_
 * tsv` (r43 K6: an unfiltered dump would print a definition for a
 * construct `--list-syntax --flavour=X` says does not exist). */
char *pcrec_definitions_tsv(unsigned flavours);

/* D65: the built-status derivation `pcrec_syntax_tsv`'s new column reads,
 * and the same function tests/registry/registry_check.c's defect assertion
 * calls directly — one derivation, two callers, so neither can drift from
 * the other (the shape SR-4's dump/doc pairing already uses). Mutates the
 * process-global enabled set TEMPORARILY (src/parse/enabled.c) to force
 * `r`'s own module open regardless of what the process's real --features
 * installed, and restores it exactly before returning — see the function's
 * own comment for why that is safe and how the restore is exact. */
PcrecBuiltStatus pcrec_construct_built_status(const RegRow *r);

/* `--list-verbs`: the Q1 name tables, which are not RegRows and so cannot
 * appear in the TSV above. Caller frees. */
char *pcrec_syntax_verbs(void);

/* [M6.6.2 wave F] `--list-families`: D71 item 3's INDEX LAYER — one line per
 * family (the rows sharing a key; a row's key is its `family` if set and its
 * own `syntax` otherwise), with `built` ANDed over the members. A SECOND dump
 * for `--list-verbs`' reason: `--list-syntax` is per-ROW and its consumers
 * depend on that (the reject table probes every row's own `syntax`), so the
 * grouping gets its own view rather than collapsing theirs. Caller frees. */
char *pcrec_syntax_families(void);

/* [FINDINGS] B2 `src/dump/findings_dump.c` — the analysis listings
 * (docs/spec/findings.md §6, table_contract.md at birth). `--list-analyses`:
 * one row per bundle built into the library. `--list-analysis NAME`: the
 * chain this invocation resolves (S2 = `dirs`, NULL-terminated or NULL),
 * each (query, encoding)'s answer and the named bundle's own data.
 * `--list-analysis FILE`: the per-target view, `fill` being the CLI's
 * fill-only `--analysis` (or NULL). NULL with `err` filled on a refusal;
 * caller frees. */
char *pcrec_find_list_names(void);
char *pcrec_find_list_name(const char *name, const char *const *dirs,
                           pcrec_error *err);
char *pcrec_find_list_file(const char *path, const char *const *dirs,
                           const char *fill, pcrec_error *err);
/* [KNOW-SRC] K3 `--list-analysis NAME --view=V`: the analysis kind's view `V`
 * (`canonical` or `decoded`, docs/spec/findings.md §8.4/§8.5) of the bundle
 * `NAME` resolves to (link 0 of the chain `dirs` gives). NULL with `err`
 * filled on a refusal; caller frees. */
/* [MEASURE-SET] M0 `--list-measurements` (src/dump/measures_dump.c;
 * docs/spec/measures.md §6): `ref` NULL is the sets index (`view` must be
 * NULL); else the set `ref` resolves to (a NAME, NAME@REV or FILE, over the
 * `-I` list `dirs`), written by the kind row's `view` writer (`canonical`
 * when NULL, or `decoded`). Malloc'd text, or NULL with `err` filled. */
char *pcrec_meas_list(const char *ref, const char *const *dirs, const char *view,
                      pcrec_error *err);
char *pcrec_find_list_view(const char *name, const char *const *dirs,
                           const char *view, pcrec_error *err);

/* `src/dump/axes_dump.c` — renders the seven DFA layer-1 axes above plus the
 * VM/engine-selection axes (bits 4-14, and the coarse `--engine=` axis) as
 * one TSV, `docs/spec/table_contract.md`'s wire format. Caller frees. */
char *pcrec_axes_tsv(void);

/* [LIM-1] `src/dump/limits_dump.c` — renders src/core/limits.def, the
 * numeric-limits table (D90), as one TSV, table_contract.md's wire format
 * (the SIXTH surface). Caller frees.
 *
 * DECLARED IN `lib/pcrec.h`, not here ([REVW.5], lens 9's P4): it is the
 * library's numeric-limits surface, the one programmatic route a caller has
 * to a RAISE-ONLY cap's built-in default. This header includes `pcrec.h`,
 * so every internal caller still sees it; a second declaration here would be
 * a second spelling of one contract. `docs/spec/limits.md` §3.4a is the
 * contract. */

/* NULL when no construct matches the query. */
/* `--explain QUERY` (SR-3, rewritten at MOD-0.7). NULL when the query reaches
 * no doorway AND no row looks like it — the CLI turns that into exit 1 with
 * its own message. Otherwise the answer, and `*ndissent` (may be NULL) is how
 * many displayed rows FAILED the election/promise/attribution clauses: a
 * defect surfaced, which the CLI reports as exit 3, distinct from exit 1's
 * "your query could not be answered". See syntax_dump.c's own header for the
 * format and for what these clauses can and cannot dissent on.
 *
 * `err` (may be NULL, zeroed on entry) is the R20/MOD07-1 channel and it
 * DISAMBIGUATES THE NULL: empty `err->msg` is "no construct matches" as
 * before; a filled one is a doorway that RAISED — an enabled module port ran
 * a real parse of the query text and that parse failed. Both are exit 1 at
 * the CLI, with different sentences, because "your query could not be
 * answered" is not what happened in the second. */
char *pcrec_syntax_explain(const char *query, unsigned flavours, int *ndissent,
                           pcrec_error *err);

unsigned pcrec_flavour_by_name(const char *name);

/* [REVW.4] wave 4 (L2-L2-7): the two valid-value MENUS whose vocabulary is a
 * `src/dump/syntax_dump.c` table, rendered for a CLI diagnostic rather than
 * hand-typed beside it. */
void pcrec_flavour_names(char *buf, size_t cap);
void pcrec_probe_want_names(char *buf, size_t cap);

/* MOD-0.1 (§18.2): the probe channel behind `pcrec --probe-ask` — one
 * doorway call for `construct` at ask level `want_name` ("claim" /
 * "verdict" / "result"), placed exactly as parse.c would place it, reporting
 * the REAL Ctx cursor before and after. Returns a malloc'd TSV line the
 * caller frees, or NULL when the want name is unknown or the text reaches no
 * doorway. check06 (the cursor rule) compares over this surface.
 *
 * `err` as for `pcrec_syntax_explain` above: zeroed on entry, and a filled
 * `err->msg` on a NULL return is the R20/MOD07-1 case — an enabled port
 * raised rather than the caller asking a bad question. */
char *pcrec_probe_ask(const char *want_name, const char *construct,
                      pcrec_error *err);


/* [START-TABLE] C2 THE START TABLE's QUESTIONS (docs/design/start_table.md
 * §1.2): `cand_rows[]` (src/gen/emit_dfa.c) carries one block of rows per
 * slot, in this order, and `cand_select` walks one slot. The names are the
 * trace's `slot` field. */
/* [START-SET] (D148) the ROUTE a start selection is for: the ENG_UNANCH scan
 * body, a prefilter-less VM attempt loop, and since [START-TABLE] C2 the
 * ENG_ATTEMPT start loop (start_table.md §1.1 `routes`). The route of a
 * DFA-shaped body is the engine of the machine it runs, never `fit.chosen`. */
typedef enum { CAND_ROUTE_DFA = 0, CAND_ROUTE_VM, CAND_ROUTE_ATTEMPT } CandRoute;

/* [OPT-REVEND] L0 (docs/design/locate_finish.md rev 2.1 §2.2) adds the two
 * slots that bracket the eight: LOCATE, FIRST, asks which WALK produces a
 * body's result (`empty` or the `composite` the eight slots are the inside
 * of), and FINISH, LAST, asks which row finishes a caller-facing entry's
 * hand (`verify-at`, `search-from`; was `dfa_matches[]`). */
typedef enum {
    CAND_SLOT_LOCATE,     /* which walk produces this body's result? */
    CAND_SLOT_WINDOW,     /* can a match begin before n - W? (the entry, once) */
    CAND_SLOT_PRESENCE,   /* does the window hold every necessary landmark? */
    CAND_SLOT_WIDTH,      /* can the rest of the subject hold a match at all? */
    CAND_SLOT_FIRST,      /* where does the first scan begin? */
    CAND_SLOT_NEXT,       /* how is the next candidate start found? */
    CAND_SLOT_RETRY,      /* after a failed VM attempt: step or re-seed? */
    CAND_SLOT_BOUND,      /* how many start positions can match at all? */
    CAND_SLOT_RECOVER,    /* given a match END, where does it start? */
    CAND_SLOT_FINISH,     /* which row finishes this entry's hand? */
    CAND_NSLOTS
} CandSlot;

/* [OPT-REVEND] L0 THE MACHINES a start-table row's emitter RUNS
 * (`CandRow.needs[route].mach`, locate_finish.md §2.7): the forward machine
 * `job->dfa`, the reverse `job->rdfa`, the anchored `job->adfa`, the
 * ENG_ATTEMPT machine, the VM program and ([LANDWALK]) the landmark machine
 * `job->lmdfa`. The path derivation's MEMBERS are
 * the union of these over the selected rows, intersected with what the
 * compile BUILT. */
enum {
    CAND_MF   = 1u << 0,
    CAND_MR   = 1u << 1,
    CAND_MA   = 1u << 2,
    CAND_MATT = 1u << 3,
    CAND_MVM  = 1u << 4,
    CAND_ML   = 1u << 5    /* [LANDWALK] the landmark machine `job->lmdfa` */
};

/* [START-TABLE] C2 the `Vm` fields a start row's predicate reads (§2.2 WIDTH):
 * H1 reads `root_minw`, R1 `mrl_win`, R2 `nclamp`, R4 the calibrated gap of
 * the program's class (`has_push`). Filled by the VM emitter, the one caller
 * that holds a `Vm`; a selection made anywhere else carries NULL, and no
 * VM-only row is routed there. */
typedef struct CandVmFacts {
    long long root_minw;
    bool      mrl_win;
    long long nclamp;
    bool      has_push;
    unsigned  reseed_gap;
} CandVmFacts;

/* [START-TABLE] C5 THE VM EMITTER's VIEW OF THE START TABLE. `cand_rows[]`
 * and its row type live in src/gen/emit_dfa.c; the VM emitter asks the three
 * slots it owns (RETRY, WIDTH and BOUND on the VM route) through
 * `pcrec_cand_select_vm` and reads the chosen row through the accessors
 * below, each typed to one slot's payload, so a `CandRow` is opaque here. */
typedef struct CandRow CandRow;

/* THE RETRY SLOT's PAYLOAD, `CandRow.u.reseed` (was `PcrecReseedRow`'s
 * action/start/armed columns; its description is the row's `desc` since
 * [START-TABLE] C6): what the hybrid's retry does after a failed attempt,
 * and where a call's adaptive state starts. */
typedef enum { CAND_RS_A_FIXED, CAND_RS_A_ADAPT } CandRsAction;
typedef enum { CAND_RS_S_NONE, CAND_RS_S_FIRST, CAND_RS_S_CAP } CandRsStart;
typedef struct CandReseed {
    unsigned char action;   /* CAND_RS_A_*: today's retry, or the adaptive tail */
    unsigned char start;    /* CAND_RS_S_*: the calibration column a call's
                             * first step budget is read from */
    bool          armed;    /* the call starts with the step block ARMED, so
                             * its first short re-seed gap starts a block */
} CandReseed;

/* THE BOUND SLOT's PAYLOAD, `CandRow.u.bound`: which start positions can
 * match, and the text each route's loop header spells it with. A row routed
 * on both routes (`all`) carries both texts. */
typedef enum {
    CAND_ONE_NONE,   /* any position: the loop runs to the subject's end */
    CAND_ONE_ZERO,   /* every match begins at offset 0 */
    CAND_ONE_FROM    /* every match begins at the caller's startpos */
} CandOne;
typedef struct CandBound {
    unsigned char one;          /* CAND_ONE_* */
    const char   *start_max;    /* CR_ATTEMPT: `start_max`'s initializer */
    const char   *attempt_max;  /* CR_VM: the bound's declaration line, or
                                 * NULL where the loop runs to `subject_length` */
} CandBound;

/* THE WIDTH SLOT's PAYLOAD, `CandRow.u.width`: whether the search entry
 * emits the minimum-width check ([FIND-MINW]: fewer bytes left than every
 * match needs, so no match starts), and whether the width is the analysis
 * CEILING, where the VM entry spells the check with its stamp and listing
 * row (`<PREFIX>_VM_ROOT_MINW`, `--emit-ir`'s `root-minw`). */
typedef struct CandWidth {
    bool check;
    bool ceiling;
} CandWidth;

/* The first row of `slot` routed on the VM route that the compile's deny
 * mask leaves and whose predicate holds, over the `Vm` facts `vm`. Never
 * NULL on the three slots the VM asks (each ends in an undeniable fallback). */
const CandRow *pcrec_cand_select_vm(Ctx *cx, CandSlot slot, const CandVmFacts *vm);
/* The row's spelling today: the trace record's `row` and the stamp value
 * `<PREFIX>_VM_RESEED` carries. */
const char *pcrec_cand_tok(const CandRow *r);
/* The row's `--list-axes` name on `route`, or NULL where it has none. */
const char *pcrec_cand_listed(const CandRow *r, CandRoute route);
/* The chosen row's payload, one accessor per slot payload the VM reads. */
const CandReseed *pcrec_cand_reseed(const CandRow *r);
const CandBound *pcrec_cand_bound(const CandRow *r);
const CandWidth *pcrec_cand_width(const CandRow *r);

#ifdef PCREC_CAND_TRACE
/* [START-TABLE] the trace build's HIT COUNTER at a VM reader (emit_dfa.c's
 * `cand_hit`): the table's structural self-check and one `CANDROW` line naming
 * the row `r` the reader used. */
void pcrec_cand_hit_vm(Ctx *cx, CandSlot slot, const CandVmFacts *vm,
                       const CandRow *r, const char *site);
#endif

/* [START-TABLE] C1 THE SELECTION TRACE: one stderr record per start decision,
 * `CANDTRACE <slot> <route> <row> <site>`, printed where the decision returns
 * (docs/design/start_table.md §3.3 item 5). A compile-time debug knob in
 * OPTK_DEBUG's shape, OFF unless -DPCREC_CAND_TRACE; never an axis, and the
 * default build compiles no code for it (the arguments are not evaluated).
 * `row` is the chosen row's stamp/listing NAME, never a C identifier.
 *
 * `site` MUST BE A STRING LITERAL, and `"" site` makes anything else a
 * compile error in both builds: C0's experiment measured a `__func__` site
 * false-alarming a selection-neutral rename on 6,443 sequences. The sweep
 * (scripts/emit_sweep.py --trace) attaches the pattern index, arm and seq.
 *
 * A record's arguments are evaluated ONLY in the trace build, so they read
 * values the decision already computed (or a pure read of the Job): an
 * accessor asked here for the first time would mark a fact used and move
 * the trace build's emitted bytes, which C1's byte sweep exists to catch.
 * `_RECF` formats `row` from `fmt` and its arguments. */
#ifdef PCREC_CAND_TRACE
#include <stdio.h>
/* [START-TABLE] the trace build's QUIET DEPTH: nonzero while a check walks
 * `cand_select` beside the reader's own ask (since C5 the entry slots'
 * cross-route check, `cand_hit_every`; until then the C2 both-walks oracle
 * too), so a predicate that itself walks (F1 asks PRESENCE, P3 and R4 ask
 * NEXT, N12 is `attempt_cand`) prints no second record and the trace stays
 * record-for-record C1's. Trace build
 * only; the one mutable file-scope object the library would otherwise not
 * have (coding_guide §1.5), thread-local so concurrent compiles in a trace
 * build stay independent. Defined in src/gen/emit_dfa.c. */
extern _Thread_local int pcrec_cand_trace_quiet;
/* [CAND-PATH-READS] the trace build's PREDICATE STACK (emit_dfa.c's
 * `cand_applies`: the start-table slots whose predicates are running, so a
 * selection made inside one is checked as that slot's read), as a
 * recovery-frame registry: its state as a mark, and the restore to one. A
 * longjmp out of a predicate leaves the stack raised, so every landing
 * restores it to its frame's mark (the `cand-eval` row of src/core/frame.c;
 * `compile_driver`'s frame is armed with the stack at its state when the
 * attempt began). Defined in src/gen/emit_dfa.c. */
uintptr_t pcrec_cand_eval_mark(void);
void      pcrec_cand_eval_unwind_to(uintptr_t mark);
#define PCREC_CAND_TRACE_REC(slot, route, row, site)                           \
    (pcrec_cand_trace_quiet ? (void)0                                          \
     : (void)fprintf(stderr, "CANDTRACE\t%s\t%s\t%s\t%s\n", (slot), (route),  \
                     (row), "" site))
#define PCREC_CAND_TRACE_RECF(slot, route, site, fmt, ...)                     \
    (pcrec_cand_trace_quiet ? (void)0                                          \
     : (void)fprintf(stderr, "CANDTRACE\t%s\t%s\t" fmt "\t%s\n", (slot),       \
                     (route), __VA_ARGS__, "" site))
/* [DEC-FALLBACK] B1: the `admit` and `gate` records' route, the collapse
 * reason the decision ran under (dec_fallback.md §1.4's SCOPE). */
static inline const char *pcrec_cr_trace_name(int cr)
{
    return cr == CR_NONE ? "none" : cr == CR_SEL1 ? "sel1"
         : cr == CR_SIZECAP ? "sizecap" : "?";
}
#else
#define PCREC_CAND_TRACE_REC(slot, route, row, site) ((void)sizeof("" site))
#define PCREC_CAND_TRACE_RECF(slot, route, site, fmt, ...)                     \
    ((void)sizeof("" site))
#endif

#endif /* PCREC_INTERNAL_H */
