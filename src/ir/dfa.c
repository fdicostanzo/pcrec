/* Priority subset construction (leftmost-first, see docs/dev/decisions.md D3).
 *
 * A DFA state is a priority-ordered list of N_CLASS NFA states. With
 * `prune` on (forward machines), epsilon closure walks split edges in
 * preference order and stops the instant ACCEPT is reached — lower-priority
 * threads are pruned and the state is marked accepting. With `prune` off
 * (the D7 reverse machine), ACCEPT is recorded but closure continues: the
 * reverse scan must keep every thread alive to find the EARLIEST accepting
 * position (the match start), so priority pruning would be wrong there.
 *
 * `$` is handled by EOL-variant states (R1 S-C1/S-C2): on a machine with a
 * `$`, a pre-set is closed twice, once with EOL assertions blocked and once
 * passable (one without closes it once; and each distinct pre-set of a
 * transition once per build, `step_target`); when the views differ, the EOL
 * view is interned as its own state (`eolvar`) and the generated code
 * switches to it exactly at EOL positions.
 *
 * [M6.2 wave A] `\z` adds a THIRD view on the same machinery — `end_ok`,
 * true only at `pos == n`, where `$`/`\Z` are true at `n` AND before a final
 * newline. See make_state for the three-way canonicalization rule; it is the
 * one place in this file where getting the REFERENCE wrong (base instead of
 * the EOL view) costs byte-identity on every `$`-bearing pattern in the
 * corpus rather than costing correctness, which is exactly the kind of defect
 * a test suite full of correctness checks does not see.
 *
 * [M6.2 wave B] `\b`/`\B` add a fourth axis, and it is NOT a position view:
 * their truth depends on the two BYTES around the position, so the state
 * identity gains "the byte already consumed was a word character" and each
 * state gains a second closure for "the byte about to be consumed is one"
 * (`DState.up[UPC_WORD]`, `DState.wlist` in wave B's spelling). The class map
 * is refined by the word set so that bit is
 * constant inside a class, and the transition row for a class is then built
 * from the closure that class's word-ness selects — which is what keeps the
 * emitted hot path a single table read. See eqclasses, the Clo comment and
 * make_state.
 *
 * [M6.2 wave C] `(?m)` adds NO new machinery — it adds a second PROPERTY to
 * the two axes wave B built, which is why this file's diff for it is small.
 * `(?m)$` is true where the byte to the RIGHT is a newline, the axis `\b`'s
 * right-hand side already uses; `(?m)^` is true where the byte to the LEFT is
 * one, the axis `\b`'s left-hand side already uses. So the class axis stops
 * being a bool ("is a word character") and becomes the three-valued `UPC_*`
 * partition of the alphabet (see DState in core/internal.h), and the state
 * identity carries the same three values on the consumed side.
 *
 * THE ONE PLACE DIRECTION APPEARS is make_state's `reverse` mapping. `\b`'s
 * test is symmetric in its two operands, so wave B needed no notion of which
 * side was which; `(?m)$` is not symmetric — forward the byte it reads is the
 * one about to be CONSUMED, reverse it is the one already consumed — so the
 * closure names its two operands by SIDE (`left_*` / `right_*`) and exactly
 * one function maps a machine's consumed/upcoming pair onto them.
 *
 * `-DPCREC_NO_WORDCTX` compiles that axis out (no refinement, no second
 * closure, one interior start state, and the emitter reproduces the pre-wave
 * text). Same shape and same single consumer as the knob below:
 * tests/codegen/run_wordctx_identity.sh. Never defined in a shipped build;
 * under it a `\b` pattern compiles to something WRONG, which is exactly why
 * that script's control population must differ. Since [DD-11.5] it cuts
 * EVERY A_CTX set, `(?m)^`/`(?m)$`'s newline set included, so the script's
 * population is "no context-node spelling" (ctx_span.md §4.5.4, A2). A
 * second knob cut the newline set alone while it had its own contributor
 * row; it retired with that row.
 *
 * **[M6.2 REPAIR SLICE, 2026-08-19] THE KNOBS MOVED, and where a
 * knob SITS is the whole of what it is worth.** They used to PIN THE FLAG —
 * `#ifndef` around `case N_WORDB: has_word = true;` in `pcrec_build_dfa`'s
 * NFA scan — which is inside the code sabotages S71 and S76 edit. Those two
 * rows delete the flag's CONSUMER (`if (has_word) ncls = refine_by(...)`), so
 * the refinement then ran in the subject build AND in the reference build
 * (both compiled from the same sabotaged sources) and the difference
 * CANCELLED. MEASURED by this slice: with the knob anywhere but the action,
 * S71 leaves 1186/1186 `\b`-free artifacts BYTE-IDENTICAL; with it wrapping
 * the action, 1178 of 1186 differ. Each knob is now (a) a `#ifndef` around
 * the refinement ACTION in `eqclasses`, which no edit to that action's own
 * gate can cancel, and (b) a pin placed AFTER the scan loop and in front of
 * the flag's three consumers, so an edit to how the flag is COMPUTED cannot
 * cancel it either. Wave D reached the same conclusion one construct over and
 * put `-DPCREC_NO_GSTART` at the EMITTER. `\G` needed no analysis half
 * because it refines no alphabet and interns no state the emitter cannot
 * neutralize; `\b`, `(?m)` and `\z` all change the DFA ITSELF, and no
 * emitter branch can un-refine a partition.
 *
 * **[UCP] U2 MOVED THEM ONCE MORE, TO THE SAME KIND OF PLACE.** The flags are
 * gone — the class axis is the context-set LIST (see "the context-set list
 * and its atoms" below) — and the knob now sits in `ctx_entry_live`, which
 * the list's two CONSUMERS (the refinement and the atom vectors) ask. The
 * list's FILLING is where S71 now plants (it puts the word set on every
 * machine's list), and a knob there would cancel it exactly as before.
 * Because the atoms themselves now exclude a knobbed-out set, the EMITTER
 * needs no half for `\b`/`(?m)` any more: `upc_of_class` can no longer
 * answer a context the analysis did not build.
 *
 * `-DPCREC_NO_ENDVAR` compiles the third view's INTERNING out (the closure
 * still runs; `endvar` stays -1, so `dfa_has_endvar` is false and the emitter
 * reproduces the pre-wave text). **It was ALREADY at the action** — the
 * `#ifndef` wraps make_state's interning block, which is where S69's edit
 * lives — so the repair slice moved nothing here and only added the emitter
 * half; S69 is DETECTED on its gate for its documented reason. It exists for
 * exactly one consumer,
 * tests/codegen/run_endvar_identity.sh, which builds a reference compiler
 * with it and diffs emitted C over the whole corpus — the same shape
 * `-DPCREC_NO_TRIE` has served since M2.8, and for the same reason: a
 * byte-identity claim wants a reference build, not a pinned historical
 * commit. It is never defined in a shipped build.
 *
 * Byte equivalence classes are computed per machine so transition tables are
 * ncls-wide instead of 256-wide. All scratch memory is arena-owned so
 * pcrec_ctx_fail/longjmp cannot leak (R1 R-3a). */

#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "core/internal.h"
/* [K50] the encoding's character-start set: the gate's class (nfa.c) and
 * the class axis's fourth value (dfa.c) both come from the backend row. */
#include "enc/enc.h"

/* ---- byte equivalence classes ---- */

/* Refine the running partition by one byte set. Split out of eqclasses at
 * [M6.2 wave B] because the word set refines it too, and two hand copies of a
 * partition refinement is exactly the drift this project keeps recording. */
static int refine_by(Dfa *d, int ncls, const uint8_t *bits)
{
    int remap[256][2];
    for (int j = 0; j < ncls; j++) remap[j][0] = remap[j][1] = -1;
    int next = 0;
    for (int c = 0; c < 256; c++) {
        int in = cls_has(bits, (unsigned)c) ? 1 : 0;
        int *slot = &remap[d->clsmap[c]][in];
        if (*slot < 0) *slot = next++;
        d->clsmap[c] = (uint8_t)*slot;
    }
    return next;
}

/* ---- [UCP] U2 the context-set list and its atoms (ucp_design.md §2.4) ----
 *
 * THE CONTRIBUTOR TABLE. Which NFA states put which set on the machine's
 * context list, as DATA, walked in row order — so the list's ORDER is a
 * property of the table and not of a code path: every A_CTX set (NFA order,
 * deduplicated by set equality), then the encoding's non-start set, then
 * "a character stands before" where a one-pass search has a start anchor.
 *
 * [DD-11.5] THE NEWLINE ROW IS GONE. `(?m)^`/`(?m)$` are A_CTX rows of the
 * one truth table, so their newline set enters through the `ctx` row in NFA
 * order like every other context set (ctx_span.md §4.4 table B). That moves
 * the list ORDER of a machine with a `(?m)` node before another A_CTX set —
 * its atoms renumber and its per-atom tables permute, answer-identically
 * (§4.5.3, the measured list-order movers) — and nothing else. An entry
 * records the ONE row that put it there, and `ctx_same` compares rows, so two
 * rows never share one (`(?=[\x00-\xff])`'s set is `present`'s).
 *
 * Not a selection (nothing is chosen among alternatives; every applicable row
 * contributes), but a table for the same reason a selection is one: the rows
 * are listable, and a new context-reading node kind is one row rather than a
 * new flag threaded through three consumers the way `has_word`/`has_nl`/
 * `startcls` were. */
enum { CTXROW_CTX = 0, CTXROW_NOSTART = 1, CTXROW_PRESENT = 2 };

typedef struct {
    const char *name;
    const char *desc;
    /* Does state `st` of `nfa` read a set this row contributes? */
    bool (*reads)(const Nfa *nfa, const NState *st);
    /* The set it reads, for this machine's encoding `e` (may be NULL: the
     * node reads nothing this backend restricts). */
    bool (*set)(const NState *st, const PcrecEnc *e, uint8_t out[32]);
} CtxContrib;

/* A row that reads no membership (`\A`'s SUBJECT_START, `\z`'s SUBJECT_END:
 * an absent side only) contributes no set, or every machine carrying one
 * would gain an atom for a set nothing reads. */
static bool cr_ctx_reads(const Nfa *nfa, const NState *st)
{ (void)nfa; return st->k == N_CTX && ctxfn_reads_membership(st->ctxfn); }
static bool cr_ctx_set(const NState *st, const PcrecEnc *e, uint8_t out[32])
{ (void)e; memcpy(out, st->cls, 32); return true; }
static bool cr_ns_reads(const Nfa *nfa, const NState *st) { (void)nfa; return st->k == N_CSTART; }
/* The NON-start set, i.e. `start_cls`'s complement, so that "absent" (the
 * empty vector) reads as a character boundary — the right answer for the gate
 * and the one wave C's UPC_PLAIN gave it. */
static bool cr_ns_set(const NState *st, const PcrecEnc *e, uint8_t out[32])
{
    (void)st;
    if (!e || !e->start_cls) return false;
    for (int k = 0; k < 32; k++) out[k] = (uint8_t)~e->start_cls[k];
    return true;
}

/* "A character stands before": the set of every byte, on a machine of the
 * one-pass search with a node that reads "no previous character" (`^`, `\A`,
 * `(?m)^`). Every character's atom then has the bit and atom 0, the absent
 * side's empty vector, has not, so `sides_of` reads "absent" off the atom, in
 * either direction and at every position. A machine without such a node keeps
 * its atoms. */
static bool cr_pr_reads(const Nfa *nfa, const NState *st)
{ return nfa->lower.present && st->k == N_CTX && ctxfn_reads_absent_prev(st->ctxfn); }
static bool cr_pr_set(const NState *st, const PcrecEnc *e, uint8_t out[32])
{ (void)st; (void)e; memset(out, 0xff, 32); return true; }

static const CtxContrib ctx_rows[] = {
    [CTXROW_CTX]     = { "ctx", "an A_CTX set (\\b/\\B's word set, a one-character lookaround's set, (?m)^/(?m)$'s newline set)",
                         cr_ctx_reads, cr_ctx_set },
    [CTXROW_NOSTART] = { "nostart", "bytes this encoding may not begin a character at (K50's gate)",
                         cr_ns_reads, cr_ns_set },
    [CTXROW_PRESENT] = { "present", "every byte: a character stands before (the start anchors of a one-pass search)",
                         cr_pr_reads, cr_pr_set },
};
enum { CTXROW_N = (int)(sizeof ctx_rows / sizeof ctx_rows[0]) };

/* [UCP] U3 the non-ASCII part of code-point set `iv`/`n`: the index of its
 * first interval reaching 0x80 (in `*from`), and that interval's low end
 * clamped to 0x80 (`*lo0`). The part is empty when `*from == n`. */
static void nonascii_part(const PcrecCpRange *iv, int n, int *from,
                          unsigned *lo0)
{
    int i = 0;
    while (i < n && iv[i].hi < 0x80u) i++;
    *from = i;
    *lo0 = i < n && iv[i].lo < 0x80u ? 0x80u : (i < n ? iv[i].lo : 0);
}

/* [UCP] U3 do two code-point sets have the same non-ASCII members? */
static bool nonascii_same(const PcrecCpRange *a, int na,
                          const PcrecCpRange *b, int nb)
{
    int fa, fb;
    unsigned la, lb;
    nonascii_part(a, na, &fa, &la);
    nonascii_part(b, nb, &fb, &lb);
    if (na - fa != nb - fb) return false;
    if (fa == na) return true;
    if (la != lb || a[fa].hi != b[fb].hi) return false;
    for (int k = 1; k < na - fa; k++)
        if (a[fa + k].lo != b[fb + k].lo || a[fa + k].hi != b[fb + k].hi)
            return false;
    return true;
}

/* Is list entry `cs` the set (`bits`, `iv`/`niv`) contributed by row `r`?
 * Byte-level machines compare the byte image alone (iv NULL on both sides),
 * exactly as before U3; an island machine also compares the non-ASCII
 * members. Two rows' equal sets stay two entries. */
static bool ctx_same(const PcrecCtxSet *cs, const uint8_t bits[32],
                     const PcrecCpRange *iv, int niv, int r)
{
    return cs->row == r && memcmp(cs->bits, bits, 32) == 0 &&
           nonascii_same(cs->iv, cs->niv, iv, niv);
}

/* ---- [CHECKERS] U2c-2 THE ONE DECLINE EXIT (checkers.md §3.11, r159 U-6) ----
 *
 * Every cap a DFA-side build can overflow is a row of `decline_kinds[]`, and
 * every overflow calls `decline_arrival` (via `dfa_decline` for a built
 * machine, or `pcrec_nfa_cap_decline` for the NFA state cap, K179, whose NFA
 * is built before its machine exists), which reads the machine's optional/mandatory
 * split ONCE, BEFORE it writes anything: an OPTIONAL machine jumps to the
 * innermost DECLINE frame (`pcrec_frame_decline`, src/core/frame.c), which
 * `pcrec_build_dfa` armed around its build, so nothing after the overflow
 * runs and no truncated list or partition is ever observed; a MANDATORY
 * machine writes [SEL-1]'s overflow record (read only by `compile_driver`'s
 * auto retry, `forces_dfa_overflow`) and the trace's refused line, and
 * refuses through `decline_raise` (the compile's FAIL frame). So the record
 * means "the DFA ENGINE cannot compile this pattern" and nothing else: an
 * optional decline writes none (no caller unwinds one), and an internal error
 * on the optional path (`mandatory_only` met, no decline frame armed) lands in
 * the FAIL frame UNLABELLED, a refusal, never a silent DFA-to-VM retry (r160
 * F-1). A row's two render functions spell its
 * record text and its refusal once each (today's four formats, byte for
 * byte); `budget` sets `dfa_overflow_is_budget`; `mandatory_only` marks a cap
 * an optional machine never meets (its charge site tests `!d->optional`);
 * `nfa_cap` records the limit crossed in `dfa_overflow_nfa_cap` (the K179
 * arrival's retry builds the collapsed NFA directly, src/core/compile.c);
 * `unframed` marks an NFA's cap: an optional NFA is built outside every decline
 * frame, so its crossing is a plain refusal, no record, but for a finish's
 * ([ENG-TDFA]), whose frame is armed around its NFA too and which declines;
 * `noun` is what the cap counts, NULL where the arrival's `what` says it, and
 * `raise` the option that raises it, NULL where none does: the two words
 * `pcrec_decline_limit_text` puts beside the value;
 * `advice[route]` is the way out the refusal names on each `DfaRoute`, and a
 * cell left empty is a loud internal error, never a text without one (r296 F4).
 *
 * [CHECKERS] U3 step 3: a mandatory arrival is also RECORDED as data
 * (`Ctx.decline`: its row and argument), and every row's `why` takes the
 * text's PREFIX as a parameter (the record's own is "dfa overflowed: ", byte
 * for byte today's), so `pcrec_decline_render` renders the same row's text
 * under the lookaround decline's prefix: one derivation, never a parse of
 * the other's output (match_api.md §6.3.3). */
typedef struct {
    long long   limit;    /* the cap crossed */
    long long   limit2;   /* the auto budget's second value: K7's cap; the
                           * lookaround budget's figure (lower bound or count) */
    const char *what;     /* the count rows' noun; the lookaround budget's
                           * "lower bound" at site A, NULL at site B */
} DeclineArg;

/* What else could run the pattern of an over-limit machine, the column of
 * `DeclineKind.advice`: the VM; or nothing, for a character-stepped machine,
 * which the VM cannot read yet (`Ctx.island_route` offers no [SEL-1] retry
 * either), and for a program with an `&` ([CHECKERS] U7d), whose filters only
 * the DFA carries; or the VM without the machine, where the machine is the
 * prefilter `-fprefilter` demands: the VM is the engine there already. */
typedef enum { ROUTE_VM, ROUTE_ISLAND, ROUTE_SPAN, ROUTE_FORCED, ROUTE_N } DfaRoute;
static const char *const route_names[ROUTE_N] = { "vm", "island", "span", "forced" };

/* The common advice cells: the other engine where there is one; on the
 * island the ASCII word set, which is byte-expressible. ADVICE_OWN: the row's
 * text names its options itself. A cell not written (NULL) is a route the
 * row cannot be reached on, and `decline_arrival` says so if it is. */
#define ADVICE_VM     "try --engine=vm"
#define ADVICE_ISLAND "restrict the word set with (?aW)"
#define ADVICE_FORCED "drop -fprefilter"
#define ADVICE_OWN    ""

typedef struct {
    const char *name;
    bool        budget;
    bool        mandatory_only;
    bool        nfa_cap;
    bool        unframed;
    void      (*why)(char *buf, size_t n, const char *prefix, const DeclineArg *a);
    void      (*say)(char *buf, size_t n, const char *advice, const DeclineArg *a);
    const char *advice[ROUTE_N];
    const char *noun, *raise;
} DeclineKind;

/* The count caps: context sets/atoms, island sets/atoms, states. */
static void why_count(char *buf, size_t n, const char *prefix, const DeclineArg *a)
{
    snprintf(buf, n, "%s>%lld %s", prefix, a->limit, a->what);
}

static void say_list(char *buf, size_t n, const char *advice,
                     const DeclineArg *a)
{
    snprintf(buf, n, "pattern too complex for the DFA engine (more than %lld "
                   "%s on one machine; %s)", a->limit, a->what, advice);
}

static void say_states(char *buf, size_t n, const char *advice,
                       const DeclineArg *a)
{
    snprintf(buf, n, "pattern too complex for the DFA engine (>%lld states; "
             "%s)", a->limit, advice);
}

/* The table machines' state limit, which no option raises: on a program with
 * an `&` ([CHECKERS] U7d) only a smaller program helps. The `&` need not be
 * what the states go to, so the text does not say so (r309 F6). */
static void say_table_states(char *buf, size_t n, const char *advice,
                             const DeclineArg *a)
{
    if (!*advice) {     /* ADVICE_OWN: the `&` route's cell */
        snprintf(buf, n, "this pattern needs more than %lld DFA states, and "
                       "a pattern with '&' has no other engine; shorten a "
                       "counted repeat, use fewer filters, or match the part "
                       "without '&' in a pattern of its own", a->limit);
        return;
    }
    say_states(buf, n, advice, a);
}

/* K7, the subset construction's element cap. */
static void why_k7(char *buf, size_t n, const char *prefix, const DeclineArg *a)
{
    snprintf(buf, n, "%ssubset construction exceeds %lld "
             "state-set elements (K7)", prefix, a->limit);
}

static void say_k7(char *buf, size_t n, const char *advice,
                   const DeclineArg *a)
{
    snprintf(buf, n, "pattern too complex for the DFA engine (subset "
             "construction exceeds %lld state-set elements; "
             "%s)", a->limit, advice);
}

/* [LIM-2] N1, the auto route's work budget (mandatory machines only). */
static void why_auto(char *buf, size_t n, const char *prefix, const DeclineArg *a)
{
    snprintf(buf, n, "%ssubset construction exceeds %lld "
             "elements (N1 auto budget)", prefix, a->limit);
}

static void say_auto(char *buf, size_t n, const char *advice,
                     const DeclineArg *a)
{
    (void)advice;
    snprintf(buf, n, "auto-route DFA attempt exceeds the work budget "
             "(%lld state-set elements; raise with "
             "--max-auto-dfa-elems, or use --engine=dfa for the "
             "full %lld-element cap)", a->limit, a->limit2);
}

/* K179 the NFA state cap (`--max-nfa-states`): the count rows' record text
 * (noun "NFA states"); the refusal is the one the cap always gave (D26). */
static void say_nfa(char *buf, size_t n, const char *advice,
                    const DeclineArg *a)
{
    (void)advice;
    snprintf(buf, n, "pattern too large (NFA exceeds %lld states; "
                   "raise with --max-nfa-states)", a->limit);
}

/* [CHECKERS] U3 step 3 the lookaround DFA's cells budget
 * (PCREC_MAX_LOOKAROUND_DFA_CELLS): site A's lower bound (`what` "lower
 * bound") or site B's running count (`what` NULL), `limit2` the figure.
 * Mandatory only: both arrive inside a mandatory build. Its refusal is
 * reached only where `decline-product` does not take the arrival (a
 * compile no row can retry); the decline is the ordinary outcome. */
static void why_look_cells(char *buf, size_t n, const char *prefix,
                           const DeclineArg *a)
{
    snprintf(buf, n, "%s%s%lld cells > budget %lld", prefix,
             a->what ? "lower bound " : "", a->limit2, a->limit);
}

static void say_look_cells(char *buf, size_t n, const char *advice,
                           const DeclineArg *a)
{
    (void)advice;
    snprintf(buf, n, "the lookaround DFA exceeds its cells budget (%s%lld "
                   "cells > %lld; raise with --max-lookaround-dfa-cells, or "
                   "deny it with -fno-long-lookaround-dfa)",
                   a->what ? "lower bound " : "", a->limit2, a->limit);
}

/* K271 the work of a one-pass search's machine (`work_cap`). No
 * caller reads the text: the arrival ends the one-pass run, and the compile
 * runs again without that search. */
static void say_work(char *buf, size_t n, const char *advice,
                     const DeclineArg *a)
{
    snprintf(buf, n, "the one-pass search's machine costs more than %lld %s; "
             "try %s", a->limit, a->what, advice);
}

/* DK_STATES_GOTO is the state limit an option raises (`Dfa.raisable`); the
 * table machines' DK_STATES has none. */
typedef enum {
    DK_CTX_SETS, DK_CTX_ATOMS, DK_ISL_SETS, DK_ISL_ATOMS, DK_STATES,
    DK_STATES_GOTO, DK_K7, DK_AUTO, DK_NFA, DK_LOOK_CELLS, DK_WORK, DK_N
} DeclineKindId;

#define ADVICE(span) { [ROUTE_VM] = ADVICE_VM, [ROUTE_ISLAND] = ADVICE_ISLAND, [ROUTE_SPAN] = (span), \
                       [ROUTE_FORCED] = ADVICE_FORCED }
#define OWN_TEXT     { ADVICE_OWN, ADVICE_OWN, ADVICE_OWN, ADVICE_OWN }
#define FEWER        "use fewer different ones"
static const DeclineKind decline_kinds[DK_N] = {
    [DK_CTX_SETS]  = { "context-sets",  false, false, false, false, why_count, say_list,   ADVICE(FEWER) },
    [DK_CTX_ATOMS] = { "context-atoms", false, false, false, false, why_count, say_list,   ADVICE(FEWER) },
    [DK_ISL_SETS]  = { "island-sets",   false, false, false, false, why_count, say_list,
                       { [ROUTE_ISLAND] = ADVICE_ISLAND } },
    [DK_ISL_ATOMS] = { "island-atoms",  false, false, false, false, why_count, say_list,
                       { [ROUTE_ISLAND] = ADVICE_ISLAND } },
    [DK_STATES]    = { "states",        false, false, false, false, why_count, say_table_states,
                       ADVICE(ADVICE_OWN) },
    [DK_STATES_GOTO] = { "states-goto", false, false, false, false, why_count, say_states,
                       { [ROUTE_VM] = ADVICE_VM, [ROUTE_SPAN] = "raise with --max-dfa-states-goto",
                         [ROUTE_FORCED] = ADVICE_FORCED },
                       .raise = "--max-dfa-states-goto" },
    [DK_K7]        = { "k7",            false, false, false, false, why_k7,    say_k7,
                       { [ROUTE_VM]     = ADVICE_VM ", or raise with --max-subset-elems",
                         [ROUTE_ISLAND] = ADVICE_ISLAND ", or raise with --max-subset-elems",
                         [ROUTE_SPAN]   = "raise with --max-subset-elems",
                         [ROUTE_FORCED] = ADVICE_FORCED ", or raise with --max-subset-elems" },
                       .noun = "state-set elements", .raise = "--max-subset-elems" },
    [DK_AUTO]      = { "auto-budget",   true,  true,  false, false, why_auto,  say_auto,   OWN_TEXT },
    [DK_NFA]       = { "nfa-states",    false, false, true,  true,  why_count, say_nfa,    OWN_TEXT,
                       .raise = "--max-nfa-states" },
    [DK_LOOK_CELLS] = { "lookaround-cells", false, true, false, false, why_look_cells,
                        say_look_cells, { [ROUTE_VM] = ADVICE_OWN, [ROUTE_ISLAND] = ADVICE_OWN, [ROUTE_FORCED] = ADVICE_OWN } },
    [DK_WORK]      = { "one-pass-work", false, false, false, false, why_count, say_work,
                       { [ROUTE_VM] = "-fno-one-pass-caret", [ROUTE_FORCED] = "-fno-one-pass-caret" } },
};
#undef ADVICE
#undef OWN_TEXT
#undef FEWER

/* [K235] THE ONE RAISE of the table: a limit crossed is a decline, on every
 * row, so a row writes its refusal's words and never raises. A row that raised
 * for itself could refuse a pattern whose compound part crossed that limit. */
static __attribute__((noreturn)) void decline_raise(Ctx *cx, const DeclineKind *r,
        const char *advice, const DeclineArg *a)
{
    char said[sizeof ((pcrec_error *)0)->msg];
    r->say(said, sizeof said, advice, a);
    pcrec_ctx_decline(cx, 0, "%s", said);
}

/* THE decline function (above). Never returns. `optional`/`island` are the
 * machine's own facts (`Dfa.optional`, `Dfa.island`), passed by value so an
 * arrival with no `Dfa` yet (the NFA cap) uses the same exit. */
static __attribute__((noreturn)) void decline_arrival(Ctx *cx, bool optional,
        bool island, DeclineKindId k, DeclineArg a)
{
    const DeclineKind *r = &decline_kinds[k];
    const bool forced = pcrec_opt_has(cx->opt, PCREC_FORCE_PREFILTER) &&
                        cx->job && cx->job->fit.chosen == ENGM_VM;
    const DfaRoute route = cx->span ? ROUTE_SPAN : island ? ROUTE_ISLAND
                         : forced ? ROUTE_FORCED : ROUTE_VM;
    const char *advice = r->advice[route];
    if (!advice)
        pcrec_ctx_fail(cx, 0, "internal error: limit '%s' has no text for the "
                       "%s route", r->name, route_names[route]);
    if (optional) {
        if (r->mandatory_only)
            pcrec_ctx_fail(cx, 0, "internal error: an optional machine met a "
                           "mandatory-only cap (%s)", r->name);
        /* an NFA built with no decline frame armed: refuse, no record. A
         * finish's is built under one, and declines like its machine. */
        if (r->unframed && !(cx->frame && cx->frame->kind == PCREC_FRAME_DECLINE))
            decline_raise(cx, r, advice, &a);
        cx->crossed.kind = (int)k;
        cx->crossed.limit = a.limit;
        cx->crossed.what = r->noun ? r->noun : a.what;
        pcrec_frame_decline(cx);
    }
    cx->dfa_overflowed = true;
    cx->decline.set = true;
    cx->decline.kind = (int)k;
    cx->decline.limit = a.limit;
    cx->decline.limit2 = a.limit2;
    cx->decline.what = a.what;
    if (r->budget) cx->dfa_overflow_is_budget = true;
    if (r->nfa_cap) cx->dfa_overflow_nfa_cap = a.limit;
    r->why(cx->dfa_overflow_why, sizeof cx->dfa_overflow_why, "dfa overflowed: ", &a);
    if (!r->unframed)   /* an NFA build is no machine build: no site to name */
        pcrec_build_trace_refused(cx);
    decline_raise(cx, r, advice, &a);
}

static __attribute__((noreturn)) void dfa_decline(Ctx *cx, const Dfa *d,
                                                  DeclineKindId k, DeclineArg a)
{
    cx->declined_work = d->work;
    cx->declined_walked = d->walked;
    decline_arrival(cx, d->optional, d->island, k, a);
}

/* K179 the NFA state cap, declared as an arrival (src/ir/nfa.c `nst`): the
 * one table row, the one record. `optional` is the NFA's machine's. */
void pcrec_nfa_cap_decline(Ctx *cx, bool optional, long long limit)
{
    decline_arrival(cx, optional, false, DK_NFA,
                    (DeclineArg){ limit, 0, "NFA states" });
}

/* [CHECKERS] U3 step 3 site A's arrival (internal.h): the exported wrapper
 * of the one decline exit for src/opt/dfamemo.c's lower-bound pass. */
void pcrec_look_lb_decline(Ctx *cx, long long limit, long long lb)
{
    decline_arrival(cx, false, false, DK_LOOK_CELLS,
                    (DeclineArg){ limit, lb, "lower bound" });
}

/* `pcrec_decline_render` (internal.h): the recorded row's own `why`. */
void pcrec_decline_render(const Ctx *cx, char *buf, size_t n, const char *prefix)
{
    if (n) buf[0] = 0;
    if (!cx->decline.set || cx->decline.kind < 0 || cx->decline.kind >= DK_N) return;
    const DeclineArg a = { cx->decline.limit, cx->decline.limit2, cx->decline.what };
    decline_kinds[cx->decline.kind].why(buf, n, prefix, &a);
}

const char *pcrec_decline_limit_text(Ctx *cx)
{
    if (cx->crossed.kind < 0 || !cx->crossed.what)
        pcrec_ctx_fail(cx, 0, "internal error: a build was declined and no limit "
                       "says why");
    const char *raise = decline_kinds[cx->crossed.kind].raise;
    return pcrec_sb_fragf(&cx->arena, "%lld %s%s%s", cx->crossed.limit, cx->crossed.what,
                          raise ? ", " : "", raise ? raise : "");
}

/* `pcrec_decline_site` (internal.h): the trace's site vocabulary. */
const char *pcrec_decline_site(const Ctx *cx)
{
    if (!cx->decline.set || cx->decline.kind < 0 || cx->decline.kind >= DK_N)
        return NULL;
    if (cx->decline.kind == DK_LOOK_CELLS) return cx->decline.what ? "lb" : "cells";
    return decline_kinds[cx->decline.kind].name;
}

/* [CHECKERS] U3 step 3 SITE B (checkers.md U3 "The decline"): adds `n`
 * interned cells of a MANDATORY machine (an optional one adds nothing) to
 * the attempt's running count, and on a product-bearing attempt declines
 * through the `lookaround-cells` row once the count crosses
 * PCREC_MAX_LOOKAROUND_DFA_CELLS. Called at the two places cells are
 * interned, `intern` and the priming row loop; a memo restore interns
 * nothing (and a checker-bearing build bypasses the memo). */
static void look_cells_charge(Ctx *cx, bool optional, long long n)
{
    if (optional) return;
    cx->look_cells += n;
    if (!pcrec_look_product_bearing(cx)) return;
    const long long lim = pcrec_limit_count(
        cx, PCREC_LIMIT_ID(PCREC_MAX_LOOKAROUND_DFA_CELLS));
    if (cx->look_cells > lim)
        decline_arrival(cx, false, false, DK_LOOK_CELLS,
                        (DeclineArg){ lim, cx->look_cells, NULL });
}

/* Fill `d->ctx[]` from the contributor table and write each N_CTX state's
 * list index into `cbit[]` (-1 elsewhere). Too many sets declines the
 * machine (`dfa_decline`, which does not return). */
static void ctx_collect(Ctx *cx, Nfa *nfa, Dfa *d, int8_t *cbit)
{
    const PcrecEnc *e = pcrec_enc_by_id(cx->opt->encoding);
    d->nctx = 0;
    for (int i = 0; i < nfa->n; i++) cbit[i] = -1;
    for (int r = 0; r < CTXROW_N; r++) {
        for (int i = 0; i < nfa->n; i++) {
            const NState *st = &nfa->st[i];
            uint8_t bits[32];
            if (!ctx_rows[r].reads(nfa, st) || !ctx_rows[r].set(st, e, bits))
                continue;
            /* [UCP] U3 an island machine's sets are their ASCII byte image
             * plus their code points: every byte >= 0x80 is the one
             * non-ASCII class, so no set may split it, and a non-ASCII
             * character's membership is its atom's, read off `iv`. */
            const PcrecCpRange *iv = NULL;
            int niv = 0;
            if (nfa->lower.island) {
                memset(bits + 16, 0, 16);
                if (r == CTXROW_CTX) { iv = st->wiv; niv = st->wn; }
            }
            int k = 0;
            while (k < d->nctx && !ctx_same(&d->ctx[k], bits, iv, niv, r)) k++;
            if (k == d->nctx) {
                if (d->nctx == PCREC_MAX_CTX_SETS)
                    dfa_decline(cx, d, DK_CTX_SETS, (DeclineArg){
                        PCREC_MAX_CTX_SETS, 0, "context sets" });
                PcrecCtxSet *cs = &d->ctx[d->nctx++];
                cs->name = ctx_rows[r].name;
                cs->desc = ctx_rows[r].desc;
                cs->row  = r;
                memcpy(cs->bits, bits, 32);
                cs->iv   = iv;
                cs->niv  = niv;
            }
            if (r == CTXROW_CTX) cbit[i] = (int8_t)k;
        }
    }
}

/* The contributor rows a reference knob removes. Empty in every shipped
 * build. THE REFERENCE KNOB LIVES HERE, AT THE ACTION ([M6.2] repair slice's
 * rule, carried over): `-DPCREC_NO_WORDCTX` removes every A_CTX set from the
 * refinement AND from the atom vectors — the two consumers — so an edit to
 * how the LIST is filled (where sabotage S71 plants) cannot cancel in the
 * knob-built reference. tests/codegen/run_wordctx_identity.sh. */
static unsigned ctx_rows_knobbed(void)
{
    unsigned knobbed = 0;
#ifdef PCREC_NO_WORDCTX
    knobbed |= 1u << CTXROW_CTX;
#endif
    return knobbed;
}

/* Does list entry `k` take part in the class axis? True unless a reference
 * knob removed the row that contributed it. */
static bool ctx_entry_live(const Dfa *d, int k)
{
    return !(ctx_rows_knobbed() & (1u << d->ctx[k].row));
}

/* The byte-equivalence partition, refined by every N_CLASS set and then by
 * every live context set — so each class has ONE atom and `upc_of_class` is
 * exact rather than a sample. The class NUMBERING is by lowest member byte
 * whatever the refinement order (refine_by renumbers in byte order), so
 * adding the context sets as a loop rather than three gated lines moves no
 * class id.
 *
 * Wave B measured the word set's refinement at +0/+1/+2 classes over the
 * corpus: a pattern's class map already separates the bytes it names, so only
 * the catch-all of bytes it never mentions can straddle a context set. */
static void eqclasses(Nfa *nfa, Dfa *d)
{
    memset(d->clsmap, 0, 256);
    int ncls = 1;

    for (int i = 0; i < nfa->n; i++) {
        if (nfa->st[i].k != N_CLASS && nfa->st[i].k != N_WCHAR) continue;
        ncls = refine_by(d, ncls, nfa->st[i].cls);
    }
    for (int k = 0; k < d->nctx; k++)
        if (ctx_entry_live(d, k)) ncls = refine_by(d, ncls, d->ctx[k].bits);
    /* [UCP] U3 an island machine's every byte >= 0x80 is ONE class, the
     * island's entry column: no set above split it (each is ASCII-only). */
    if (d->island) {
        uint8_t hi[32];
        memset(hi, 0, 16);
        memset(hi + 16, 0xff, 16);
        ncls = refine_by(d, ncls, hi);
        d->isl_na = d->clsmap[0x80];
    }
    /* [CHECKERS] U2b THE FOURTH CALL KIND (checkers.md §3.5): each
     * checker's own byte classes, so a product state's step of every
     * checker is one fact per class, as its NFA edges' already are. None on
     * a checker-free machine (`nchk` 0), whose class ids cannot move. */
    for (int c = 0; c < nfa->nchk; c++) {
        const PcrecChkMachine *m = nfa->chks[c].m;
        for (int k = 0; k < m->ncls; k++) {
            uint8_t bits[32];
            memset(bits, 0, sizeof bits);
            for (int b = 0; b < 256; b++)
                if (m->clsmap[b] == k) bits[b >> 3] |= (uint8_t)(1u << (b & 7));
            ncls = refine_by(d, ncls, bits);
        }
    }
    d->ncls = ncls;
    for (int c = 255; c >= 0; c--) d->rep[d->clsmap[c]] = (uint8_t)c;
}

/* Membership vector of byte `b` over the live context list. */
static uint32_t ctx_vec_of_byte(const Dfa *d, unsigned b)
{
    uint32_t v = 0;
    for (int k = 0; k < d->nctx; k++)
        if (ctx_entry_live(d, k) && cls_has(d->ctx[k].bits, b)) v |= 1u << k;
    return v;
}

/* THE ATOMS: the realized membership vectors, plus the empty vector (the
 * absent side's), sorted ascending, and each class's atom. Too many atoms
 * declines the machine (`dfa_decline`). */
static void ctx_atoms(Ctx *cx, Dfa *d, const uint32_t *chrv)
{
    uint32_t seen[257 + PCREC_MAX_CHAR_STEP_ATOMS];
    int n = 0;
    seen[n++] = 0;
    for (int c = 0; c < d->ncls; c++) {
        uint32_t v = ctx_vec_of_byte(d, d->rep[c]);
        int k = 0;
        while (k < n && seen[k] != v) k++;
        if (k == n) seen[n++] = v;
    }
    /* [UCP] U3 an island machine's character atoms realize context vectors
     * of their own (a non-ASCII word character under UCP `\b`). */
    for (int a = 0; d->island && a < d->nchr; a++) {
        int k = 0;
        while (k < n && seen[k] != chrv[a]) k++;
        if (k == n) seen[n++] = chrv[a];
    }
    if (n > PCREC_MAX_CTX_ATOMS)
        dfa_decline(cx, d, DK_CTX_ATOMS, (DeclineArg){
            PCREC_MAX_CTX_ATOMS, 0, "context atoms" });
    for (int a = 1; a < n; a++)          /* insertion sort: n <= 16 */
        for (int b = a; b > 0 && seen[b - 1] > seen[b]; b--) {
            uint32_t t = seen[b]; seen[b] = seen[b - 1]; seen[b - 1] = t;
        }
    d->natoms = n;
    for (int a = 0; a < n; a++) d->atomvec[a] = seen[a];
    for (int c = 0; c < d->ncls; c++) {
        uint32_t v = ctx_vec_of_byte(d, d->rep[c]);
        int a = 0;
        while (d->atomvec[a] != v) a++;
        d->catom[c] = (uint8_t)a;
    }
    for (int c = 0; d->island && c < d->nchr; c++) {
        int a = 0;
        while (d->atomvec[a] != chrv[c]) a++;
        d->chrctx[c] = (uint8_t)a;
    }
    /* clsctx: some live entry is an A_CTX set. Not the gate's, and not
     * `present`'s: going forward only the byte BEFORE a position is asked for
     * it, so no accept varies with the next byte and no skip needs the D11
     * bound; the reverse machine's one varying accept, at offset 0, is the
     * by-class table's. */
    d->clsctx = false;
    for (int k = 0; k < d->nctx; k++)
        if (ctx_entry_live(d, k) && d->ctx[k].row == CTXROW_CTX)
            d->clsctx = true;
}

/* ---- [UCP] U3 the island's character atoms (ucp_design.md §3.1, §3.4) ----
 *
 * A character-stepped machine reads a non-ASCII character as ONE symbol:
 * which of the machine's non-ASCII sets it is in. The ATOMS are those
 * membership vectors that some code point realizes (the non-ASCII universe
 * cut at every set boundary, surrogates excluded, since a decoder never
 * yields one), plus the two ⊥ atoms of the ill-formed-byte rule (§3.5): in
 * no set, not a word character, split by whether the byte is one this
 * encoding may start a character at — the one fact K50's gate reads. */

/* An island set index's two non-index values: the set has no non-ASCII
 * member (`ISL_SET_NONE`), or holds every one (`ISL_SET_ALL`: every
 * character is in it, so it splits no atom and takes no membership bit or
 * `PCREC_MAX_CHAR_STEP_SETS` slot -- the unanchored wrap's loop set, `.`'s
 * non-ASCII part; review r4 ucpu3 ADMIT-3). */
enum { ISL_SET_NONE = -1, ISL_SET_ALL = -2 };

/* Does set `iv`/`n` hold every non-ASCII code point (surrogates aside,
 * which no decoded character is)? */
static bool nonascii_all(const PcrecCpRange *iv, int n)
{
    unsigned next = 0x80u;
    for (int i = 0; i < n; i++) {
        if (iv[i].hi < next) continue;
        if (iv[i].lo > next && !(next == 0xD800u && iv[i].lo <= 0xE000u))
            return false;
        next = iv[i].hi + 1u;
    }
    return next >= 0x110000u;
}

/* The index of the island set with `iv`/`n`'s non-ASCII members, added if
 * new; `ISL_SET_NONE`/`ISL_SET_ALL` (above). No room declines the machine
 * (`dfa_decline`). */
static int isl_set_index(Ctx *cx, Dfa *d, const PcrecCpRange *iv, int n)
{
    int from;
    unsigned lo0;
    nonascii_part(iv, n, &from, &lo0);
    if (from == n) return ISL_SET_NONE;
    if (nonascii_all(iv, n)) return ISL_SET_ALL;
    for (int j = 0; j < d->niset; j++)
        if (nonascii_same(d->iset[j].iv, d->iset[j].n, iv, n)) return j;
    if (d->niset == PCREC_MAX_CHAR_STEP_SETS)
        dfa_decline(cx, d, DK_ISL_SETS, (DeclineArg){
            PCREC_MAX_CHAR_STEP_SETS, 0, "non-ASCII character sets" });
    d->iset[d->niset].iv = iv;
    d->iset[d->niset].n  = n;
    return d->niset++;
}

/* Is code point `c` in set `iv`/`n` (sorted, disjoint intervals)? */
static bool cp_in(const PcrecCpRange *iv, int n, unsigned c)
{
    int lo = 0, hi = n - 1;
    while (lo <= hi) {
        int m = (lo + hi) / 2;
        if (c < iv[m].lo) hi = m - 1;
        else if (c > iv[m].hi) lo = m + 1;
        else return true;
    }
    return false;
}

/* Ascending order for the boundary sort. */
static int cmp_unsigned(const void *a, const void *b)
{
    unsigned x = *(const unsigned *)a, y = *(const unsigned *)b;
    return x < y ? -1 : x > y;
}

/* Fill the island sets (`wsi[i]`: NFA state i's set index, -1 if none),
 * the character atoms and each atom's CONTEXT vector over the live context
 * list (`chrv`, the input `ctx_atoms` adds to the context atoms). Too many
 * sets or atoms declines the machine (`dfa_decline`). */
static void island_atoms(Ctx *cx, Nfa *nfa, Dfa *d, int8_t *wsi,
                         uint32_t *chrv)
{
    int8_t ctxsi[PCREC_MAX_CTX_SETS];
    d->niset = 0;
    for (int i = 0; i < nfa->n; i++) {
        wsi[i] = ISL_SET_NONE;
        if (nfa->st[i].k == N_WCHAR)
            wsi[i] = (int8_t)isl_set_index(cx, d, nfa->st[i].wiv, nfa->st[i].wn);
    }
    for (int k = 0; k < d->nctx; k++) {
        ctxsi[k] = ISL_SET_NONE;
        if (ctx_entry_live(d, k) && d->ctx[k].row == CTXROW_CTX)
            ctxsi[k] = (int8_t)isl_set_index(cx, d, d->ctx[k].iv, d->ctx[k].niv);
    }

    /* The cut points: every set boundary, the surrogate gap's two ends and
     * the universe's; between two consecutive cuts every code point has one
     * membership vector. */
    int nb = 4;
    for (int j = 0; j < d->niset; j++) nb += 2 * d->iset[j].n;
    unsigned *cut = pcrec_arena_alloc(&cx->arena, (size_t)nb * sizeof(unsigned));
    int m = 0;
    cut[m++] = 0x80u; cut[m++] = 0xD800u; cut[m++] = 0xE000u; cut[m++] = 0x110000u;
    for (int j = 0; j < d->niset; j++)
        for (int t = 0; t < d->iset[j].n; t++) {
            unsigned lo = d->iset[j].iv[t].lo, hi1 = d->iset[j].iv[t].hi + 1u;
            if (lo > 0x80u && lo < 0x110000u) cut[m++] = lo;
            if (hi1 > 0x80u && hi1 < 0x110000u) cut[m++] = hi1;
        }
    qsort(cut, (size_t)m, sizeof *cut, cmp_unsigned);

    /* The SEGMENTS, kept for the emitter: `seg_lo[t]` the first code point
     * of segment t, `seg_atom[t]` its atom, so a decoded character's atom is
     * one search over `seg_lo`. The surrogate gap is a segment no decoded
     * character reaches; it carries ⊥S's index. */
    unsigned *slo = pcrec_arena_alloc(&cx->arena, (size_t)m * sizeof *slo);
    uint8_t *sat = pcrec_arena_alloc(&cx->arena, (size_t)m);
    int nseg = 0;
    d->nchr = 0;
    for (int t = 0; t + 1 < m; t++) {
        unsigned c = cut[t];
        if (c == cut[t + 1]) continue;
        slo[nseg] = c;
        sat[nseg++] = 0xFFu;
        if (c >= 0xD800u && c < 0xE000u) continue;
        uint32_t v = 0;
        for (int j = 0; j < d->niset; j++)
            if (cp_in(d->iset[j].iv, d->iset[j].n, c)) v |= 1u << j;
        int a = 0;
        while (a < d->nchr && d->chrvec[a] != v) a++;
        sat[nseg - 1] = (uint8_t)a;
        if (a < d->nchr) continue;
        if (d->nchr + 2 >= PCREC_MAX_CHAR_STEP_ATOMS)
            dfa_decline(cx, d, DK_ISL_ATOMS, (DeclineArg){
                PCREC_MAX_CHAR_STEP_ATOMS, 0, "non-ASCII character atoms" });
        d->chrvec[d->nchr++] = v;
    }
    d->chr_bots = d->nchr++;
    d->chr_botn = d->nchr++;
    for (int t = 0; t < nseg; t++)
        if (sat[t] == 0xFFu) sat[t] = (uint8_t)d->chr_bots;
    d->nseg = nseg;
    d->seg_lo = slo;
    d->seg_atom = sat;
    d->chrvec[d->chr_bots] = d->chrvec[d->chr_botn] = 0;

    /* Each atom's context vector: a valid character's is its membership in
     * each context set's island set; ⊥ is in no context set, and ⊥ of a byte
     * that may not start a character is in the non-start set. */
    for (int a = 0; a < d->nchr; a++) {
        bool bot = a == d->chr_bots || a == d->chr_botn;
        uint32_t v = 0;
        for (int k = 0; k < d->nctx; k++) {
            if (!ctx_entry_live(d, k)) continue;
            if (d->ctx[k].row == CTXROW_NOSTART) {
                if (a == d->chr_botn) v |= 1u << k;
            } else if (!bot && (ctxsi[k] == ISL_SET_ALL ||
                                (ctxsi[k] >= 0 && (d->chrvec[a] >> ctxsi[k] & 1u)))) {
                v |= 1u << k;
            }
        }
        chrv[a] = v;
    }
}

/* Does NFA state `st` (island set `si`) consume character atom `a`? */
static bool isl_consumes(const Dfa *d, const NState *st, int si, int a)
{
    if (st->k != N_WCHAR) return false;
    if (a == d->chr_bots || a == d->chr_botn) return st->bot != 0;
    return si == ISL_SET_ALL || (si >= 0 && (d->chrvec[a] >> si & 1u));
}

/* ---- epsilon closure ---- */

/* Closure visit marks. Stamping with a monotone generation makes a closure
 * cost O(states actually visited) instead of O(|NFA|): the pre-M2.8 code
 * memset both mark arrays on every call, and closure() runs once per
 * (DFA state x byte class) x2, so total work was Theta(|DFA|*ncls*|NFA|) --
 * the quadratic behind R2-A4's "200 -> 25.6 ms, 1000 -> 239 ms". */
typedef struct {
    uint32_t *mark;   /* [0,n) = seen */
    uint32_t  gen;
    int       n;
} Marks;

/* Advances the closure's generation stamp, resetting the mark array only on
 * the rare uint32 wrap -- O(1) amortized, per the comment above's O(states
 * visited) argument. */
static void marks_next(Marks *mk)
{
    if (++mk->gen == 0) {   /* wrap: stale stamps could alias, so clear */
        memset(mk->mark, 0, (size_t)mk->n * sizeof(uint32_t));
        mk->gen = 1;
    }
}

/* ---- K18: the open-loop context, and the memo keyed on it ---------------
 *
 * PCRE's empty-iteration rule is a property of the WALK'S OWN PATH: arriving
 * by epsilon at a loop entry the path is already inside means the iteration
 * in progress consumed nothing, which ENDS the loop, so the walk follows the
 * loop's EXIT edge at that priority position. The pre-K18 closure asked a
 * DIFFERENT question -- "has any path in this closure touched this state" --
 * and the two coincide only when a closure's walk is a single path. It is a
 * DFS over a branching epsilon graph, so they do not: K1 and K17 repaired the
 * arrivals that LAND on a loop entry, and K18 was the arrival that has to
 * reach one THROUGH an already-seen ordinary epsilon state, which the global
 * memo killed one hop short. Read docs/dev/known_issues.md K17 and K18
 * together, and docs/design/backtracking_vm/k18_memo_design.md §1 for the traced example.
 *
 * The repair keys the memo on (state, OPEN-LOOP CONTEXT) and re-states the
 * redirect as "this loop is OPEN on my path". BOTH halves are needed and
 * neither is sufficient: the context key alone does not terminate, and the
 * open-path redirect alone reproduces the shipped compiler's wrong answers
 * cell for cell (note §1.4, measured both ways).
 *
 * A context is an INTERNED CHAIN, and it is the open-loop stack's ONLY
 * representation: ctx 0 is the empty stack, every other ctx is (parent ctx,
 * loop-entry state). Two consequences the design note calls load-bearing:
 *
 *  - the SET is what the rule asks ("is this loop open on the path that
 *    reached it?"); the ORDERED chain is the implementation, because the
 *    redirect pops to the loop's parent. While loop nesting is proper the
 *    only open loop a walk can arrive at is the last one opened, so the
 *    question is one read of the top (`lctx_top`, which proves it), never a
 *    search (K204). The DFA_INVARIANT at `clo_walk`'s loop arrival is the
 *    standing check on the nesting, the only thing that would notice a
 *    future construct breaking it (note §2a, R23 S13).
 *  - the chain is IMMUTABLE, so a walk carries its whole open-loop stack in
 *    one int, and so does a deferred branch. The design's hardest prototype
 *    bug (R23 S3: a redirect crossing a frame boundary rewrote an ANCESTOR
 *    frame's open-loop entries and silently lost redirects) is not
 *    EXPRESSIBLE here: there is no entry to overwrite. */

/* Invariant checks that stay in the SHIPPED build. Each is a premise of a
 * TERMINATION argument (note §3) rather than a performance hint, and each
 * is O(1).
 *
 * K61 (2026-09-20): this used to be `abort()`, "this file's existing idiom
 * for a condition that cannot happen (tab_grow, intern)" -- STALE since K7
 * moved this file's allocation failures off that idiom and onto
 * `pcrec_ctx_nomem`/`pcrec_ctx_fail`, precisely so a library caller is never
 * killed. A DFA_INVARIANT failure means a future construct broke one of
 * this file's own load-bearing assumptions (proper loop nesting, or the
 * seen/emit generation lockstep) -- never a hostile PATTERN -- but "cannot
 * happen" is not a license to abort() a caller's process either: it takes
 * the SAME `pcrec_ctx_fail` exit every other "pattern too complex"/"cannot
 * happen" site in this compiler uses, so detection is unchanged (still
 * fuzzable, still corpus-catchable) and the caller now survives with an
 * ordinary -1-with-diagnostic return instead of a core dump
 * (docs/spec/match_api.md §8.1's caller-survives promise). */
#define DFA_INVARIANT(cx, cond, msg) \
    do { if (!(cond)) pcrec_ctx_fail((cx), 0, "internal error: %s", (msg)); } while (0)

/* Geometric regrow out of the ARENA rather than realloc(). Every table in
 * this section is a local of pcrec_build_dfa and intern() can pcrec_ctx_fail (i.e.
 * longjmp) straight past it, so heap ownership here would leak on the error
 * path -- the rule this file's header states as R1 R-3a. Growth is geometric,
 * so the abandoned copies total less than one live table. */
static void *arena_regrow(Arena *ar, void *old, size_t oldsz, size_t newsz)
{
    void *p = pcrec_arena_alloc(ar, newsz);
    if (oldsz) memcpy(p, old, oldsz);
    return p;
}

/* The home slot of 64-bit key `k` in a power-of-two table of `cap` slots:
 * the splitmix64 output finalizer (its published constants), so EVERY key
 * bit reaches the low bits the mask keeps.
 *
 * [OPT-CLOSURE-CTX] It replaced `(k * FNV_PRIME) >> 20`, and that was K67's
 * 466 ns per memo visit. Both keys here pack two small ints as
 * `(hi << 32) | lo`, and a multiply only carries bits UPWARD: `hi` reached
 * only product bits 32 and up (no table under 4,096 slots saw it at all),
 * and FNV's sparse prime left
 * `lo`'s contribution to bits 20.. near zero for any `lo` under ~2^20. So
 * every (state, ctx) key of a closure landed in a handful of home slots and
 * linear probing walked the cluster — `(?:\p{L}?)+ -e utf8` 26.9 s, 0.49 s
 * with this. A membership table, so no answer or emitted byte depends on it. */
static inline size_t hash_slot(uint64_t k, size_t cap)
{
    k ^= k >> 30;
    k *= 0xbf58476d1ce4e5b9ull;
    k ^= k >> 27;
    k *= 0x94d049bb133111ebull;
    k ^= k >> 31;
    return (size_t)k & (cap - 1);
}

/* ---- [CHECKERS] r153 INTERN-FAMILY THE ONE INTERNED-TUPLE TABLE ----
 *
 * An `IdTab` maps a tuple of ints to a dense id, interning it on first
 * sight, so tuple equality is one integer compare everywhere its readers
 * look. Its users are the open-loop contexts (`lctx`), the checker
 * product's payloads and its `gchk` tuples (checkers.md §3.2 items 3-4), and
 * the memos' keys (`IdMap`: the step memo, the payload edits); a new interned
 * tuple is one more `IdTab`, never a hand-written table.
 *
 * Id 0 is RESERVED in a table opened by `idtab_open`: it is the tuple that
 * interns first (the empty context, the empty payload, the start tuple). The
 * memos are not opened so, and their id 0 is an ordinary key. Ids are
 * INSERTION ORDER; the hash picks only a probe sequence, so no id, and no
 * emitted byte, depends on it. A CHARGED table's every new tuple (its length plus the
 * table's per-entry `hdr` cells) is charged through the ONE charge hook,
 * `subset_charge` (r153 CHARGE-UNTESTED), at the one place a tuple comes to
 * exist; `charged` is `Memo`'s flag, and an uncharged table (the open-loop
 * contexts, which no budget has ever counted: r158 CTX-CHARGE) charges
 * nothing. Tuples live back to back in `pool`; `off[id]` .. `off[id + 1]` is
 * tuple `id`. Arena-backed for the reason `arena_regrow` states. */
static void subset_charge(Ctx *cx, const Dfa *d, long long n);

typedef struct {
    Ctx       *cx;       /* the compile: its arena, and the charge's budget */
    const Dfa *d;        /* the machine the charge is for (its `optional`) */
    bool       charged;  /* new tuples are charged to the subset budget */
    int        hdr;      /* cells charged per tuple beyond its own length */
    int       *pool;     /* every tuple, in id order */
    size_t     pooln, poolcap;
    int       *off;      /* n + 1 starts: tuple id is pool[off[id] .. off[id+1]) */
    int        n, offcap;
    int       *tab;      /* open-addressed id table (hash_slot), -1 empty */
    size_t     tabcap;
    long long reads;     /* cells `lctx_cell` read (`Dfa.links`) */
} IdTab;

/* Tuple `id`'s first cell. */
static inline const int *idtab_at(const IdTab *t, int id)
{
    return t->pool + t->off[id];
}

/* Tuple `id`'s length. */
static inline int idtab_len(const IdTab *t, int id)
{
    return t->off[id + 1] - t->off[id];
}

/* The slot of PAIR `(a, b)` in `t`'s id table: `idtab_slot`'s fast path for
 * two-cell tuples, hashed as one packed 64-bit key (`hash_slot`) and compared
 * cell by cell with no loop. Every open-loop context is a pair, and the
 * generic FNV hash and compare loop cost the nested-loop family up to +20%
 * `instructions:u` (r158 CTX-COST); this is the base's packed-key table's
 * hash and compare, inside the one table. */
static inline size_t idtab_slot2(const IdTab *t, int a, int b)
{
    size_t i = hash_slot(((uint64_t)(uint32_t)a << 32) | (uint32_t)b, t->tabcap);
    for (;; i = (i + 1) & (t->tabcap - 1)) {
        int id = t->tab[i];
        if (id < 0) return i;
        const int *e = t->pool + t->off[id];
        if (t->off[id + 1] - t->off[id] == 2 && e[0] == a && e[1] == b) return i;
    }
}

/* The slot of tuple `v[0..len)` in `t`'s id table: the one holding its id,
 * or the empty slot it would take (FNV over the cells, `hash_slot`'s
 * finalizer so every bit reaches the mask, linear probing; a pair takes
 * `idtab_slot2`). */
static size_t idtab_slot(const IdTab *t, const int *v, int len)
{
    if (len == 2) return idtab_slot2(t, v[0], v[1]);
    uint32_t h = fnv1a_32_init();
    for (int i = 0; i < len; i++) h = fnv1a_32_mix(h, (uint32_t)v[i]);
    size_t i = hash_slot(((uint64_t)(uint32_t)len << 32) | h, t->tabcap);
    for (;; i = (i + 1) & (t->tabcap - 1)) {
        int id = t->tab[i];
        if (id < 0) return i;
        if (idtab_len(t, id) != len) continue;
        const int *e = idtab_at(t, id);
        int j = 0;
        while (j < len && e[j] == v[j]) j++;   /* short tuples: no memcmp call
                                                 * (measured: the call was 2.5%
                                                 * of `(?:\p{L}?)+`'s compile) */
        if (j == len) return i;
    }
}

/* Doubles `t`'s id table (from 64) and re-inserts every tuple. */
static void idtab_rehash(IdTab *t)
{
    t->tabcap = t->tabcap ? t->tabcap * 2 : 64;
    t->tab = pcrec_arena_alloc(&t->cx->arena, t->tabcap * sizeof(int));
    for (size_t i = 0; i < t->tabcap; i++) t->tab[i] = -1;
    for (int id = 0; id < t->n; id++)
        t->tab[idtab_slot(t, idtab_at(t, id), idtab_len(t, id))] = id;
}

/* The id of tuple `v[0..len)`, or -1 if `t` does not hold it (a table that
 * was never opened holds none). */
static inline int idtab_find(const IdTab *t, const int *v, int len)
{
    return t->tabcap == 0 ? -1 : t->tab[idtab_slot(t, v, len)];
}

/* `t->pool`'s capacity once a new tuple of `len` cells is in it: doubled
 * from 256. Asked before the insert by a table that must stay under a
 * size (the step memo), so the size it tests is the one the insert allocates. */
static size_t idtab_poolcap(const IdTab *t, int len)
{
    size_t need = t->pooln + (size_t)len, cap = t->poolcap ? t->poolcap : 256;
    while (cap < need) cap *= 2;
    return cap;
}

/* The id of tuple `v[0..len)`, interning (and charging) it if new. `v` must
 * not point into `t`'s own pool. */
static int idtab_intern(IdTab *t, const int *v, int len)
{
    if (t->tabcap == 0 || (size_t)(t->n + 1) * 2 >= t->tabcap) idtab_rehash(t);
    size_t i = idtab_slot(t, v, len);
    if (t->tab[i] >= 0) return t->tab[i];
    if (t->n + 2 > t->offcap) {
        int ncap = t->offcap ? t->offcap * 2 : 64;
        t->off = arena_regrow(&t->cx->arena, t->off, (size_t)t->offcap * sizeof(int),
                              (size_t)ncap * sizeof(int));
        t->offcap = ncap;
    }
    size_t need = t->pooln + (size_t)len;
    if (need > t->poolcap) {
        size_t ncap = idtab_poolcap(t, len);
        t->pool = arena_regrow(&t->cx->arena, t->pool, t->poolcap * sizeof(int),
                               ncap * sizeof(int));
        t->poolcap = ncap;
    }
    if (len) memcpy(t->pool + t->pooln, v, (size_t)len * sizeof(int));
    t->off[t->n] = (int)t->pooln;
    t->pooln = need;
    t->off[t->n + 1] = (int)need;
    if (t->charged) subset_charge(t->cx, t->d, (long long)len + t->hdr);
    t->tab[i] = t->n;
    return t->n++;
}

/* The id of PAIR `(a, b)`, interning (and charging) it if new: the pair
 * fast path's lookup inline at its caller, the insert `idtab_intern`'s
 * (r158 CTX-COST: the hit is the hot case, one per context push). */
static inline int idtab_intern2(IdTab *t, int a, int b)
{
    if (t->tabcap != 0 && (size_t)(t->n + 1) * 2 < t->tabcap) {
        int id = t->tab[idtab_slot2(t, a, b)];
        if (id >= 0) return id;
    }
    const int v[2] = { a, b };
    return idtab_intern(t, v, 2);
}

/* Opens `t` for machine `d` with tuple `v0[0..len0)` as the reserved id 0;
 * a `charged` table charges each new tuple `len + hdr` cells. */
static void idtab_open(IdTab *t, Ctx *cx, const Dfa *d, bool charged, int hdr,
                       const int *v0, int len0)
{
    memset(t, 0, sizeof *t);
    t->cx = cx;
    t->d = d;
    t->charged = charged;
    t->hdr = hdr;
    (void)idtab_intern(t, v0, len0);
}

/* The same table for a pass outside this file (internal.h). */
struct PcrecTuples { IdTab t; };

PcrecTuples *pcrec_tuples_open(Ctx *cx, const Dfa *d)
{
    PcrecTuples *t = pcrec_arena_alloc(&cx->arena, sizeof *t);
    t->t.cx = cx;
    t->t.d = d;
    t->t.charged = true;
    return t;
}

int pcrec_tuple_id(PcrecTuples *t, const int *v, int len)
{
    return idtab_intern(&t->t, v, len);
}

const int *pcrec_tuples(const PcrecTuples *t, const int **off, int *n)
{
    *off = t->t.off;
    *n = t->t.n;
    return t->t.pool;
}

/* A MEMO of tuples: `val[id]` is what was remembered for tuple `id` of `keys`.
 * An uncharged table, so a memo asks `idmap_room` before every put. */
typedef struct {
    IdTab keys;
    int  *val;
    int   valcap;
} IdMap;

/* An empty memo for machine `d`; its first tuple is an ordinary key. */
static void idmap_open(IdMap *m, Ctx *cx, const Dfa *d)
{
    memset(m, 0, sizeof *m);
    m->keys.cx = cx;
    m->keys.d = d;
}

/* What `m` remembers for tuple `v[0..len)`, or NULL; good until the next put. */
static inline const int *idmap_get(const IdMap *m, const int *v, int len)
{
    const int id = idtab_find(&m->keys, v, len);
    return id < 0 ? NULL : &m->val[id];
}

/* Whether `m` may keep one more tuple of `len` cells: its key pool may be as
 * large as 1/MEMO_SHARE of the elements `held` by the machine
 * (`machine_held`), so the element budget bounds a memo's memory with theirs.
 * The bound is for keys that never recur: a counted repeat's pre-sets, as long
 * as the states they become (the step memo), and the payload edits of
 * `(?:a(?=a{1,320}b))*`. What is tested is the CAPACITY the insert would
 * allocate, not the cells in use: the pool doubles and its outgrown copies
 * stay in the arena. A pool of up to MEMO_FREE cells (256 KB) is always
 * allowed: a machine of few small states can have much to save (50 loops
 * inside 100 nested ones: 53.7 G instructions without this, 4.4 G with it),
 * and every small machine goes through its memos, so every corpus row tests
 * their keys. */
#define MEMO_SHARE 16
#define MEMO_FREE  65536
static bool idmap_room(const IdMap *m, int len, long long held)
{
    const long long cap = (long long)idtab_poolcap(&m->keys, len);
    return cap <= MEMO_FREE || cap <= held / MEMO_SHARE;
}

/* Remembers `val` for tuple `v[0..len)`. */
static void idmap_put(IdMap *m, const int *v, int len, int val)
{
    const int id = idtab_intern(&m->keys, v, len);
    if (id >= m->valcap) {
        const int ncap = m->valcap ? m->valcap * 2 : 64;
        m->val = arena_regrow(&m->keys.cx->arena, m->val,
                              (size_t)m->valcap * sizeof(int),
                              (size_t)ncap * sizeof(int));
        m->valcap = ncap;
    }
    m->val[id] = val;
}

/* THE OPEN-LOOP CONTEXTS, an UNCHARGED `IdTab` of (parent, loop) pairs: the
 * context reached by opening `loop` on top of `parent`. Id 0 is the empty
 * stack, (-1, -1), opened on the first push (a pattern that never opens a
 * loop never touches it). Uncharged because no budget has ever counted
 * contexts: charging them moved the auto route's engine at the budget
 * boundary (r158 CTX-CHARGE, witness `(?:(?:a*b*)*c?){1825}d`), and that
 * re-pricing is its own ruled, measured change, not a refactor's. Interning
 * makes context equality one integer comparison, which is what lets the memo
 * key be two ints wide. */
enum { LCTX_PARENT = 0, LCTX_LOOP = 1 };

/* The context reached by opening `loop` on top of `parent`. */
static int lctx_intern(IdTab *t, int parent, int loop)
{
    if (t->n == 0) {
        const int empty[2] = { -1, -1 };
        idtab_open(t, t->cx, t->d, false, 0, empty, 2);
    }
    return idtab_intern2(t, parent, loop);
}

/* One cell of context `ctx`, counted: the walk's one read of the chain, so
 * `Dfa.links` is the work the open-loop stack costs a build (K204). */
static inline int lctx_cell(IdTab *t, int ctx, int which)
{
    t->reads++;
    return idtab_at(t, ctx)[which];
}

/* The context `ctx` was opened on top of. */
static inline int lctx_parent(IdTab *t, int ctx)
{
    return lctx_cell(t, ctx, LCTX_PARENT);
}

/* The loop `ctx` opened last, its stack top, or -1 for the empty stack.
 *
 * THE TOP IS THE ONLY OPEN LOOP A WALK CAN ARRIVE AT (K204), so this one
 * cell answers "is this loop open here" and nothing searches the chain.
 * THE PROOF rests on the NFA's shape (`frag_star`, src/ir/nfa.c): a loop
 * head L is a fresh state made before its body B(L); every dangling edge of
 * the body is patched to L and no other edge enters or leaves it, so from
 * B(L) the walk can only stay in B(L) or arrive at L; and every state is
 * made once, so two bodies are nested or disjoint and no body holds its own
 * head. By induction over the walk, the state it stands on lies in the body
 * of the loop on top of its stack, or is that head: true of the empty stack
 * a walk starts with (wherever the thread is); kept by opening a loop inside
 * that body (the walk moves into the new body); kept by the redirect (the
 * head popped lies in the next body down, or is its head); kept by a
 * deferred branch, which resumes one edge with the context that edge's
 * source held. ([ENG-TDFA] A finish's `X+` has one more edge into a body: it
 * opens the loop as the head's own does, `NState.opens`.) An open loop below the top is in no body above its own, so
 * it cannot be arrived at without first arriving at the heads above it,
 * each of which pops itself.
 *
 * THE CHECK of that premise is an ORDER: a head inside another loop's body
 * has the larger state index, so a loop arrived at is the top or lies above
 * it, and `clo_walk` asserts that at every arrival. The order holds for each
 * pass that numbers NFA states, and there are two:
 *  - the builder (`pcrec_build_nfa`; `frag_star` makes a head before its
 *    body). The unanchored wrap only appends states, none of them a loop.
 *  - `pcrec_nfa_mark_distances`, which renumbers EVERY state as a (state,
 *    distance) pair, in the order a worklist reaches them from the start. A
 *    body is entered only through its head, so the head's pair is numbered
 *    before any pair of its body with the same distance; and a body's pairs
 *    do have its head's distance, because only a tail byte changes it and no
 *    tail lies inside a repeat (`em_tails`, src/facts/endwin.c). With a tail
 *    in there, the inner head could be numbered at the new distance before
 *    the outer one. (Such a machine is declined today, before any closure:
 *    each turn of the loop can add a tail byte, so its distance passes `maxd`.)
 * A new pass that numbers NFA states has to keep the order, and joins this
 * list. */
static inline int lctx_top(IdTab *t, int ctx)
{
    return ctx > 0 ? lctx_cell(t, ctx, LCTX_LOOP) : -1;
}

/* THE GENERATION MEMO, keyed (NFA state, open-loop context, payload)
 * (r153 INTERN-FAMILY: one memo where the walk's (state, ctx) memo and the
 * product's (state, ctx, payload) memo were two). Generation-stamped, so a
 * closure resets it in O(1) exactly as the per-state mark array does. Its
 * instances: the walk's memo for NON-EMPTY contexts (payload 0 always:
 * every payload-0 key at ctx 0 is the stamp array, `seen0`), and a product
 * walk's two, the walk's for keys with a payload and the output's (ctx -1).
 * Contexts are a property of the NFA's loop nesting, so the tables are
 * per-DFA-build: re-found on every closure, not rebuilt. `charged`: its
 * growth is charged through `subset_charge` (the product's two, r153
 * CHARGE-UNTESTED); the walk's memo is not, as before this table. */
typedef struct {
    Arena    *ar;
    Ctx      *cx;       /* the charge's compile (charged instances) */
    const Dfa *d;       /* the charge's machine (charged instances) */
    bool      charged;
    uint64_t *key;      /* (state << 32) | ctx */
    uint32_t *pid;
    uint32_t *gen;
    size_t    cap;
    size_t    used;     /* live entries THIS generation */
    uint32_t  g;
} Memo;

/* Advances the memo's generation, resetting `used` and clearing the stamp
 * array only on the rare uint32 wrap. */
static inline void memo_next(Memo *m)
{
    m->used = 0;
    if (++m->g == 0) {          /* wrap: stale stamps could alias, so clear */
        if (m->cap) memset(m->gen, 0, m->cap * sizeof(uint32_t));
        m->g = 1;
    }
}

/* Open-addressed hash slot for key (k, p) in the current generation of `m`
 * (hash_slot, linear probing within this generation's live entries). */
static inline size_t memo_slot(const Memo *m, uint64_t k, uint32_t p)
{
    size_t i = hash_slot(k ^ ((uint64_t)p * 0x9e3779b97f4a7c15ull), m->cap);
    while (m->gen[i] == m->g && (m->key[i] != k || m->pid[i] != p))
        i = (i + 1) & (m->cap - 1);
    return i;
}

/* Doubles `m` (from 256), keeping this generation's keys; a charged memo's
 * new cells (a 2-word key, the payload id and the stamp per slot) are
 * charged first.
 *
 * The table MUST grow. A fixed-capacity open-addressed table whose live set
 * outgrows it does not merely slow down, it does not terminate: every slot
 * carries the current generation and none matches the key, so the probe never
 * finds a free one. The design lane's first prototype had exactly that bug and
 * it presented as a compile that ran forever at 17 nested nullable stars while
 * 16 finished instantly -- a cliff sharp enough to read as an algorithmic
 * explosion when it was a full hash table (note §7).
 *
 * Cold and out of line, so `memo_add`'s hot path carries no call frame for
 * it (r154 CHECKER-FREE-COST; measured with `memo_add` below). */
static __attribute__((noinline, cold)) void memo_grow(Memo *m)
{
    Memo nm = *m;
    nm.cap = m->cap ? m->cap * 2 : 256;
    if (m->charged) subset_charge(m->cx, m->d, 4LL * (long long)nm.cap);
    nm.key = pcrec_arena_alloc(m->ar, nm.cap * sizeof(uint64_t));
    nm.pid = pcrec_arena_alloc(m->ar, nm.cap * sizeof(uint32_t));
    nm.gen = pcrec_arena_alloc(m->ar, nm.cap * sizeof(uint32_t));  /* zeroed != g */
    for (size_t i = 0; i < m->cap; i++) {
        if (m->gen[i] != m->g) continue;
        size_t j = memo_slot(&nm, m->key[i], m->pid[i]);
        nm.gen[j] = m->g;
        nm.key[j] = m->key[i];
        nm.pid[j] = m->pid[i];
    }
    *m = nm;
}

/* true if newly inserted, i.e. (state, ctx, payload) has not been expanded
 * in this closure. Allocated on first use: a pattern that never opens a loop
 * (353 of the corpus's 555, note §2a) never touches the walk's memo at all.
 *
 * NEVER inlined (r154 CHECKER-FREE-COST, measured in instructions against
 * the two memos' base, lane u2c1): inlined into the walk it cost the
 * checker-free closure's hot loop +2.5% on `(?:\w+\s){2}\w+` (register
 * pressure on every step, memo or not); out of line with `memo_grow` cold
 * both heavy rows sit within 0.5% of the two-memo base. */
static __attribute__((noinline)) bool memo_add(Memo *m, int s, int ctx, int pid)
{
    uint64_t k = ((uint64_t)(uint32_t)s << 32) | (uint32_t)ctx;
    if (m->cap == 0) memo_grow(m);
    size_t i = memo_slot(m, k, (uint32_t)pid);
    if (m->gen[i] == m->g) return false;
    if ((m->used + 1) * 2 >= m->cap) {
        memo_grow(m);
        i = memo_slot(m, k, (uint32_t)pid);
    }
    m->gen[i] = m->g;
    m->key[i] = k;
    m->pid[i] = (uint32_t)pid;
    m->used++;
    return true;
}

/* [CHECKERS] r153 CHARGE-UNTESTED THE ONE CHARGE of the subset budget:
 * adds `n` elements to `cx->subset_elems` AND tests both element budgets
 * there, in today's order (the auto route's PCREC_MAX_AUTO_DFA_ELEMS for a
 * mandatory machine under `--engine=auto`, then K7's cap). The defect class
 * it closes is "a budget charged at one site and tested at another": the
 * product's payload, `gchk`, closure-buffer and memo growth were charged
 * where they happen but tested only at `intern`, after a closure had run,
 * so a k-optional-lookahead family allocated gigabytes before the refusal
 * (§3.11's row). Over a budget, the machine DECLINES at the charge through
 * the one decline exit (`dfa_decline`): a mandatory machine refuses, an
 * optional one jumps to its build's decline frame, mid-closure or not
 * ([CHECKERS] U2c-2), so every caller is a plain call. */
static void subset_charge(Ctx *cx, const Dfa *d, long long n)
{
    cx->subset_elems += n;
    /* [LIM-2] N1: raise-only per-compile overrides (0 = the built-in
     * default) for BOTH the hard cap below and the AUTO-only work budget
     * right after it, read through the one limit accessor (r147
     * CAP-NARROWED's general form). */
    const long long max_subset_elems =
        pcrec_limit_count(cx, PCREC_LIMIT_ID(PCREC_MAX_SUBSET_ELEMS));
    /* [LIM-2] N1 THE WORK-BUDGET FALLBACK. Same charge (`cx->subset_elems`),
     * same site, a SMALLER threshold that applies ONLY to a MANDATORY
     * machine (`!d->optional` — an optional machine's overflow already never
     * refuses, so this budget can only ever cost it nothing: the row is
     * `mandatory_only`) built under `--engine=auto` (an explicit
     * `--engine=dfa` request pays the full cap below in full: the caller
     * asked for the DFA engine specifically and accepts its cost). Checked
     * BEFORE the hard cap so an auto compile that is going to fall back to
     * the VM anyway does so at the CHEAPER threshold rather than grinding on
     * toward the more expensive one first. Default sized (docs/dev/lanes/
     * n1budget_report.md) above every corpus/bench artifact's measured
     * spend, so this is a fallback for construction the CURRENT corpus never
     * reaches, not a lowered cap on what compiles today. */
    if (!d->optional && cx->opt->engine == PCREC_ENGINE_AUTO) {
        const long long max_auto_dfa_elems =
            pcrec_limit_count(cx, PCREC_LIMIT_ID(PCREC_MAX_AUTO_DFA_ELEMS));
        if (cx->subset_elems > max_auto_dfa_elems)
            dfa_decline(cx, d, DK_AUTO, (DeclineArg){
                max_auto_dfa_elems, max_subset_elems, NULL });
    }
    /* `cx->subset_elems` is a per-COMPILE budget and is NOT rolled back by
     * the optional build's caller: the memory really was spent, and K7's
     * bound is a claim about what the construction spends. Building the
     * MANDATORY machines FIRST is what keeps this from refusing a pattern
     * that compiles today. */
    if (cx->subset_elems > max_subset_elems)
        dfa_decline(cx, d, DK_K7, (DeclineArg){ max_subset_elems, 0, NULL });
}

/* `pcrec_subset_charge` (internal.h): the one charge, for a table that
 * outlives its build. */
void pcrec_subset_charge(Ctx *cx, const Dfa *d, long long n)
{
    subset_charge(cx, d, n);
}

/* ---- [CHECKERS] U2b the checker product's tables (checkers.md §3.2) ----
 *
 * A checker-bearing build (`Nfa.nchk > 0`) widens a thread from an NFA state
 * to (NFA state, PAYLOAD) and a state from its views to (views, `gchk`). Both
 * new parts are INTERNED here, per build, in the compile's arena, so equality
 * is one integer compare everywhere the closure and `intern` look.
 *
 * THE PAYLOAD, a declared member table (§3.2 item 3); U2b's two members:
 *
 *   member | meaning                                 | merge
 *   obl    | sorted SET of pending obligations        | set union by identity
 *          | (checker, checker state); the polarity  | (a duplicate collapses);
 *          | is the checker entry's. [CHECKERS] U7c  | subsumption is U6's row
 *          | also the members of an open span, one   | (a span has one member
 *          | per filter: START adds them, TEST       | per filter, so none
 *          | judges and drops them, none is there    | merge)
 *          | at an ACCEPT                            |
 *   dist   | bytes read since a TENTATIVE accept      | none (another dist is
 *          | (0 on every non-accept thread)          | another payload)
 *
 * Id 0 is the EMPTY payload (no obligation, dist 0), the one every thread of
 * a checker-free machine carries, which is why such a machine stores no
 * payload column at all (`DView.pay` NULL). `tags`, `clos` and `verdict` join
 * as rows with their units (U5, U9, §7.5).
 *
 * `gchk`, the GLOBAL vector (item 4): one state per CONSUMED-side checker,
 * interned as a tuple; id 0 is the START tuple (every consumed checker at its
 * start: nothing consumed before the scan, the from-0 case; priming is U2c's).
 * The projection (item 4's reset of a component past its checker's reach) is
 * NOT built here: the tuple is exact without it, only larger (§3.11's
 * projection row; it lands with U2c's priming table, which needs the same
 * reach column).
 *
 * Every new payload's and tuple's cells are charged to `cx->subset_elems`
 * AT INTERNING (§3.2 items 3-4), so the element budgets `intern` tests
 * bound them like the state lists. An obligation's and a component's checker
 * index names `Nfa.chks[c].owner`, the construct it came from, during
 * construction (a back-pointer; minimization keeps no payload, so a
 * minimized state's sources are recovered by replay, checkers.md
 * ORIGIN-LOST). */

/* What an obligation's checker state says (§3.4's resolution table's middle
 * column): LIVE = still undecided. */
typedef enum { CK_LIVE, CK_ACCEPTING, CK_DEAD } ChkState;
/* What happens to the obligation, or to its thread. */
typedef enum { RS_KEEP, RS_DISCHARGE, RS_DIE } ChkResolve;

/* §3.4's OBLIGATION RESOLUTION, by (is it a span's, polarity, checker state).
 * The PEEK row (§7.5) joins with its unit.
 * [CHECKERS] U7c the SPAN line (span_row.md "The rows"): an accepting state
 * decides nothing before TEST, since the stretch may still grow, so it is
 * kept under both polarities; a dead one is final. The end-of-subject row is
 * this same line: `chk_state` reads a live state as dead there and an
 * accepting one stays, for the TEST that must stand at that position. */
static const ChkResolve chk_resolve[2][2][3] = {
    [false] = {
        /*                 CK_LIVE  CK_ACCEPTING   CK_DEAD      */
        [CHK_HOLDS_IN]  = { RS_KEEP, RS_DISCHARGE, RS_DIE       },
        [CHK_HOLDS_OUT] = { RS_KEEP, RS_DIE,       RS_DISCHARGE },
    },
    [true] = {
        [CHK_HOLDS_IN]  = { RS_KEEP, RS_KEEP,      RS_DIE       },
        [CHK_HOLDS_OUT] = { RS_KEEP, RS_KEEP,      RS_DISCHARGE },
    },
};

/* The product's tables. A payload is the `IdTab` tuple
 * (dist, c0, q0, c1, q1, ...): `dist`, then its obligations as sorted
 * (checker, checker state) pairs; `hdr` 2 keeps the per-payload charge at
 * its two bookkeeping cells beyond the tuple (an `off`, and the count the
 * length now carries). A `gchk` is the tuple of `ncons` consumed-side
 * checker states, `hdr` 0. */
enum { PAY_DIST = 0, PAY_OBL = 1 };

typedef struct {
    Ctx           *cx;
    const Nfa     *nfa;
    const Dfa     *d;          /* the machine being built: its budgets' outcome */
    int            ncons;      /* consumed-side checkers: `gchk`'s width */
    int           *slot;       /* per checker: its `gchk` component, or -1 */
    bool           upcoming;   /* some checker is UPCOMING-side */
    bool           spans;      /* [CHECKERS] U7c some checker is a span's */
    IdTab          pay;        /* the payload table */
    IdTab          gchk;       /* the `gchk` tuple table (SPARSE, below) */
    IdMap          edits;      /* the payload edits already made (`pay_edit`) */
    /* scratch for one payload or tuple under construction */
    int           *tmp;
    int            tmpcap;
    /* [CHECKERS] U2c-3 per consumed checker (by slot): its start state (a
     * sparse tuple omits a component there) and its reach `w_c` in bytes
     * (-1: unbounded, never projected) */
    int           *start_q, *wslot;
    /* [CHECKERS] U2c-3 THE PROJECTION'S WALK TABLE (checkers.md §3.2 item
     * 4, sparse), the NFA's (`PcrecPrime.near_off`/`near_slot`, built once
     * per Nfa by the priming walk, r161 COMPLEXITY-3); `keep` the
     * projection's per-slot stamps. */
    const int     *near_off, *near_slot;
    uint32_t      *keep;
    uint32_t       keepgen;
    /* [CHECKERS] r161 COMPLEXITY-2 THE EXPANDED TUPLE of the state under
     * construction (`gchk_expand`, once per make_state): slot `sl`'s
     * component is `cq[sl]` where `cqstamp[sl] == cqgen`, else its start;
     * so a closure's `N_CHK` read is an index, not a scan of the sparse
     * pairs (the scan made `(?:ab(?<=ab)){K}`'s build K^3 in CPU). */
    int           *cq;
    uint32_t      *cqstamp;
    uint32_t       cqgen;
    /* [CHECKERS] U2c-3 THE PENDING TUPLE: a step's (or a priming row's)
     * UNPROJECTED tuple, as sparse pairs, which the target's closure reads
     * (`GCHK_PENDING`) and its intern projects; never interned itself, so the
     * charge is the projected tuples' only (an unprojected tuple holds every
     * checker a byte woke, r129 D7's dense term). Its own buffer: the
     * closure's payload work reuses `tmp`. */
    int           *pend;
    int            npend, pendcap;
} Prod;

/* The `gchk` value naming `Prod.pend` (ids are >= 0). */
enum { GCHK_PENDING = -1 };

/* Checker `c`'s state `q` as the resolution table reads it; `end` reads a
 * LIVE state as dead (§3.4: at the END view a pending obligation resolves as
 * if its checker died). */
static ChkState chk_state(const Prod *pr, int c, int q, bool end)
{
    if (q < 0) return CK_DEAD;
    if (pr->nfa->chks[c].m->acc[q]) return CK_ACCEPTING;
    return end ? CK_DEAD : CK_LIVE;
}

/* Checker `c`'s next state from `q` on byte `b`; dead (-1) is absorbing. */
static int chk_step(const Prod *pr, int c, int q, unsigned b)
{
    const PcrecChkMachine *m = pr->nfa->chks[c].m;
    return q < 0 ? -1 : m->tr[(size_t)q * (size_t)m->ncls + m->clsmap[b]];
}

/* Grows the construction scratch `pr->tmp` to at least `n` ints. */
static void prod_tmp(Prod *pr, int n)
{
    if (n <= pr->tmpcap) return;
    int ncap = pr->tmpcap ? pr->tmpcap : 16;
    while (ncap < n) ncap *= 2;
    pr->tmp = arena_regrow(&pr->cx->arena, pr->tmp,
                           (size_t)pr->tmpcap * sizeof(int),
                           (size_t)ncap * sizeof(int));
    pr->tmpcap = ncap;
}

/* Payload `pid`'s distance since a tentative accept. */
static inline int pay_dist(const Prod *pr, int pid)
{
    return idtab_at(&pr->pay, pid)[PAY_DIST];
}

/* Payload `pid`'s obligation count. */
static inline int pay_nobl(const Prod *pr, int pid)
{
    return (idtab_len(&pr->pay, pid) - PAY_OBL) / 2;
}

/* The id of the payload whose obligations are `pr->tmp[PAY_OBL ..]`'s first
 * `nobl` pairs (sorted, duplicate-free) and whose distance is `dist`,
 * interning it if new (the one place a payload comes to exist). */
static int pay_make(Prod *pr, int nobl, int dist)
{
    pr->tmp[PAY_DIST] = dist;
    return idtab_intern(&pr->pay, pr->tmp, PAY_OBL + 2 * nobl);
}

/* Inserts (c, q) into the sorted pair list `tmp[0..2*n)` unless present;
 * returns the new count (the SET merge of the `obl` row). Searched from the
 * END: every caller inserts in checker order, so an insertion passes only
 * pairs of its own checker: O(k) for the k members of k checkers, up to
 * O(k * k) where one checker holds k states and a step reorders them. Each
 * call is counted: a list copied member by member shows in `pay_inserts`. */
static int obl_insert(const Prod *pr, int *tmp, int n, int c, int q)
{
    pr->cx->pay_inserts++;
    int i = n;
    while (i > 0 && (tmp[2 * i - 2] > c || (tmp[2 * i - 2] == c && tmp[2 * i - 1] > q)))
        i--;
    if (i > 0 && tmp[2 * i - 2] == c && tmp[2 * i - 1] == q) return n;
    memmove(tmp + 2 * i + 2, tmp + 2 * i, (size_t)(n - i) * 2 * sizeof(int));
    tmp[2 * i] = c;
    tmp[2 * i + 1] = q;
    return n + 1;
}

/* Resolves obligation (checker `c`, state `q`) by §3.4's table into the
 * sorted pair list `tmp[0..2*n)`: KEEP inserts it, DISCHARGE drops it.
 * Returns the new count, or -1 when the thread dies. `end` reads a LIVE
 * state as dead. The ONE home of the resolution (r153 INTERN-FAMILY), the
 * span line included; the PEEK row (§7.5) lands here once. */
static int resolve_into(const Prod *pr, int *tmp, int n, int c, int q, bool end)
{
    const PcrecChk *ce = &pr->nfa->chks[c];
    switch (chk_resolve[(ChkSide)ce->side == CHK_SPAN][ce->pol][chk_state(pr, c, q, end)]) {
    case RS_KEEP:      return obl_insert(pr, tmp, n, c, q);
    case RS_DISCHARGE: return n;
    case RS_DIE:       return -1;
    }
    /* Out of range (-Wswitch covers a missing case): fails loudly, since -1
     * is the LEGAL "thread dies" answer (r158 RESOLVE-DEFAULT). */
    pcrec_ctx_fail(pr->cx, 0, "internal error: a checker resolution cell "
                   "outside RS_KEEP/RS_DISCHARGE/RS_DIE");
}

/* The elements machine `d` holds, all of them charged to the element budget:
 * its states' lists and, with checkers (`pr`, else NULL), the payloads and
 * `gchk` tuples, which can be 70 times the lists (160 different lookaheads in
 * a counted loop: 5.3 M cells for 72 K). */
static long long machine_held(const Dfa *d, const Prod *pr)
{
    return d->stored + (pr ? (long long)(pr->pay.pooln + pr->gchk.pooln) : 0);
}

/* Does payload `pid` hold a pending member? (A thread reaching ACCEPT with an
 * obligation holds a TENTATIVE accept, §3.4; one with a span's member is an
 * internal error, `clo_accept`.) */
static bool pay_pending(const Prod *pr, int pid)
{
    return idtab_len(&pr->pay, pid) > PAY_OBL;
}

/* The payload `pid` becomes after its members resolve: each checker stepped on
 * byte `b`, or, `end`, at the END view, where a live one counts as dead (§3.4)
 * and a span's accepting one stays for its TEST; `dist` grown by `ages`. -1 =
 * the thread dies. */
static int pay_resolve(Prod *pr, int pid, unsigned b, bool end, int ages)
{
    const int nobl = pay_nobl(pr, pid);
    prod_tmp(pr, PAY_OBL + 2 * nobl + 2);
    const int *o = idtab_at(&pr->pay, pid) + PAY_OBL;
    int n = 0;
    for (int i = 0; i < nobl; i++) {
        int c = o[2 * i];
        int q = end ? o[2 * i + 1] : chk_step(pr, c, o[2 * i + 1], b);
        n = resolve_into(pr, pr->tmp + PAY_OBL, n, c, q, end);
        if (n < 0) return -1;
    }
    return pay_make(pr, n, pay_dist(pr, pid) + ages);
}

/* The payload `pid` becomes when its thread crosses the UPCOMING `N_CHK` of
 * checker `c` (§3.4; `k` is 1), or ([CHECKERS] U7c) the START of a span whose
 * `k` filters' checkers begin at `c`: each member (c + i, start) added and
 * resolved at once (an empty body accepts at its start), and, `end`, the whole
 * list then resolved at the END view. One payload for the whole list. -1 =
 * the thread dies. O(pending + k): the pending members up to the new
 * checkers' own and those above them are each copied in one block (r300 F1:
 * one insertion per member above cost lookaround patterns x1.7). */
static int pay_add(Prod *pr, int pid, int c, int k, bool end)
{
    const int nobl = pay_nobl(pr, pid);
    prod_tmp(pr, PAY_OBL + 2 * (nobl + k));
    const int *o = idtab_at(&pr->pay, pid) + PAY_OBL;
    int *tmp = pr->tmp + PAY_OBL;
    int head = 0;
    while (head < nobl && o[2 * head] < c + k) head++;
    memcpy(tmp, o, (size_t)head * 2 * sizeof(int));
    int n = head;
    for (int i = c; i < c + k; i++) {
        n = resolve_into(pr, tmp, n, i, pr->nfa->chks[i].m->start, false);
        if (n < 0) return -1;
    }
    memcpy(tmp + 2 * n, o + 2 * head, (size_t)(nobl - head) * 2 * sizeof(int));
    n += nobl - head;
    const int id = pay_make(pr, n, pay_dist(pr, pid));
    return end && n > 0 ? pay_resolve(pr, id, 0, true, 0) : id;
}

/* [CHECKERS] U7c the payload `pid` becomes at the TEST of the span whose `k`
 * filters' checkers begin at `c` (span_row.md "The rows"): each of their
 * members is judged here, where the stretch ends, and leaves the payload: the
 * thread passes an `&` member whose checker accepts and an `&~` member whose
 * checker does not, and dies (-1) on any other. An `&~` member may be missing
 * (dropped when its checker died); an `&` member may not, since its checker's
 * death ends the thread. O(pending + k). */
static int pay_test(Prod *pr, int pid, int c, int k)
{
    const int nobl = pay_nobl(pr, pid);
    prod_tmp(pr, PAY_OBL + 2 * nobl);
    const int *o = idtab_at(&pr->pay, pid) + PAY_OBL;
    int n = 0, need = 0;
    for (int i = c; i < c + k; i++) need += (ChkPol)pr->nfa->chks[i].pol == CHK_HOLDS_IN;
    for (int i = 0; i < nobl; i++) {
        const int ci = o[2 * i], q = o[2 * i + 1];
        if (ci < c || ci >= c + k) {
            pr->tmp[PAY_OBL + 2 * n] = ci;
            pr->tmp[PAY_OBL + 2 * n++ + 1] = q;
            continue;
        }
        const bool in = (ChkPol)pr->nfa->chks[ci].pol == CHK_HOLDS_IN;
        if ((chk_state(pr, ci, q, false) == CK_ACCEPTING) != in) return -1;
        need -= in;
    }
    DFA_INVARIANT(pr->cx, need == 0,
                  "the TEST of an '&' met a thread without its member");
    return pay_make(pr, n, pay_dist(pr, pid));
}

/* What can happen to a payload. Each is a function of the payload, the edit
 * and its argument: a byte (STEP, AGE: a tentative accept's own entry, whose
 * `dist` grows), nothing (END), or the first checker of a node, which fixes
 * how many it has (START, START_END: at the END view, TEST). */
typedef enum {
    PE_STEP, PE_AGE, PE_END, PE_START, PE_START_END, PE_TEST, PE_N
} PayEdit;

/* Which edits are remembered (how many: `idmap_room`). The copies of a counted body
 * share their checkers, so its r copies ask for the same few edits r * r
 * times in all, while no budget sees one (r300 F2: `(?:a?` + `&a*` 200 times
 * + `){400}` cost 21.9 G instructions, 0.3 G with this). What stays is the
 * asking: K * r * r lookups for K nodes in the body (K193).
 *  - An edit at a node, always: a closure repeats it once per copy.
 *  - A STEP, AGE or END from PAY_EDIT_MIN members: remembering a short one
 *    costs more than making it where nothing repeats. Instructions against
 *    0a1ce4af2, which had no memo: `(?:a(?=(?:a{2}){0,10}b|(?:a{3}){0,10}c))*`
 *    x1.06 at 1, x1.02 at 8, x1.00 at 16; `(?:` + `(?!aab)` 5 times +
 *    `a?){100}` x0.34, x0.36, x0.48. */
#define PAY_EDIT_MIN  8

/* The payload `pid` becomes by edit `op` with argument `arg` at a node of `k`
 * checkers (0: not at a node); -1 = the thread dies. The one way to edit a
 * payload. Exact because an edit is a function of its key: `arg` fixes `k`. */
static int pay_edit(Prod *pr, int pid, PayEdit op, int arg, int k)
{
    const int key[2] = { pid, arg * PE_N + (int)op };
    const bool kept = k > 0 || pay_nobl(pr, pid) >= PAY_EDIT_MIN;
    const int *hit = kept ? idmap_get(&pr->edits, key, 2) : NULL;
    if (hit) return *hit;
    pr->cx->pay_cells += pay_nobl(pr, pid) + k;
    int to = -1;
    switch (op) {
    case PE_STEP:
    case PE_AGE:
        to = pay_resolve(pr, pid, (unsigned)arg, false, op == PE_AGE);
        break;
    case PE_END:
        to = pay_resolve(pr, pid, 0, true, 0);
        break;
    case PE_START:
    case PE_START_END:
        to = pay_add(pr, pid, arg, k, op == PE_START_END);
        break;
    case PE_TEST:
        to = pay_test(pr, pid, arg, k);
        break;
    case PE_N:
        break;
    }
    if (kept && idmap_room(&pr->edits, 2, machine_held(pr->d, pr))) {
        idmap_put(&pr->edits, key, 2, to);
        if (pr->edits.keys.n > pr->cx->pay_kept) pr->cx->pay_kept = pr->edits.keys.n;
    }
    return to;
}

/* The payload `pid` becomes at the END view (§3.4). -1 = the thread dies. */
static int pay_end(Prod *pr, int pid)
{
    return pay_pending(pr, pid) ? pay_edit(pr, pid, PE_END, 0, 0) : pid;
}

/* The payload `pid` becomes after one byte `b`: each member's checker steps
 * and is resolved (§3.4's table); `ages` adds one to `dist` (a tentative
 * accept's own entry). -1 = the thread dies. */
static int pay_step(Prod *pr, int pid, unsigned b, bool ages)
{
    if (!pay_pending(pr, pid) && !ages) return pid;
    return pay_edit(pr, pid, ages ? PE_AGE : PE_STEP, (int)b, 0);
}

/* [CHECKERS] U7c whether payload `pid` holds a member of a span. */
static bool pay_spans(const Prod *pr, int pid)
{
    const int *o = idtab_at(&pr->pay, pid) + PAY_OBL;
    for (int i = 0, n = pay_nobl(pr, pid); i < n; i++)
        if ((ChkSide)pr->nfa->chks[o[2 * i]].side == CHK_SPAN) return true;
    return false;
}

/* [CHECKERS] U2c-3 A `gchk` IS SPARSE (r153 GCHK-DENSE, checkers.md §3.2
 * item 4): the sorted (slot, state) pairs of its components NOT at their
 * checker's start state, so id 0, the empty tuple, is the start tuple and
 * a tuple's cells (charged at interning) are its non-start components only,
 * which the projection keeps few. */

/* Expands tuple `g` (an interned id or `GCHK_PENDING`) into the per-slot
 * stamped scratch `gchk_get` reads: O(the tuple's pairs), the start
 * components untouched (their stamp is stale). Called once per make_state,
 * before its closures; the tuple is fixed for all of them. */
static void gchk_expand(Prod *pr, int g)
{
    if (++pr->cqgen == 0) {   /* stamp wrap: clear and restart */
        memset(pr->cqstamp, 0, (size_t)pr->ncons * sizeof(uint32_t));
        pr->cqgen = 1;
    }
    const int *t = g == GCHK_PENDING ? pr->pend : idtab_at(&pr->gchk, g);
    const int len = g == GCHK_PENDING ? pr->npend : idtab_len(&pr->gchk, g);
    for (int i = 0; i < len; i += 2) {
        pr->cq[t[i]] = t[i + 1];
        pr->cqstamp[t[i]] = pr->cqgen;
    }
}

/* Whether tuple slot `sl` holds a component of the tuple the current
 * make_state expanded; counted in `Ctx.chk_reads` (the read-ratio pin's
 * operation count: every slot examination goes through here). */
static bool slot_live(const Prod *pr, int sl)
{
    pr->cx->chk_reads++;
    return pr->cqstamp[sl] == pr->cqgen;
}

/* Checker `c`'s component (`c` consumed-side) of the tuple the current
 * make_state expanded (`gchk_expand`). */
static int gchk_get(const Prod *pr, int c)
{
    const int sl = pr->slot[c];
    return slot_live(pr, sl) ? pr->cq[sl] : pr->start_q[sl];
}

/* Grows the pending tuple's buffer to `n` ints. */
static void prod_pend(Prod *pr, int n)
{
    if (n <= pr->pendcap) return;
    int ncap = pr->pendcap ? pr->pendcap : 16;
    while (ncap < n) ncap *= 2;
    pr->pend = arena_regrow(&pr->cx->arena, pr->pend,
                            (size_t)pr->pendcap * sizeof(int),
                            (size_t)ncap * sizeof(int));
    pr->pendcap = ncap;
}

/* The PENDING tuple whose components are `dense[slot]` (a priming row). */
static int gchk_of_dense(Prod *pr, const int *dense)
{
    prod_pend(pr, 2 * pr->ncons);
    int n = 0;
    for (int sl = 0; sl < pr->ncons; sl++)
        if (dense[sl] != pr->start_q[sl]) {
            pr->pend[n++] = sl;
            pr->pend[n++] = dense[sl];
        }
    pr->npend = n;
    return GCHK_PENDING;
}

/* `gchk' = step(gchk, b)` per consumed-side checker (§3.4's transition),
 * UNPROJECTED: the target state projects it once its entries are known
 * (`gchk_project`). Every component steps, a start one included (a
 * checker's start is not absorbing). */
static int gchk_step(Prod *pr, int g, unsigned b)
{
    if (pr->ncons == 0) return g;
    prod_pend(pr, 2 * pr->ncons);
    const int *t = idtab_at(&pr->gchk, g);   /* a state's: interned */
    const int len = idtab_len(&pr->gchk, g);
    int j = 0, n = 0;
    for (int c = 0; c < pr->nfa->nchk; c++) {
        const int sl = pr->slot[c];
        if (sl < 0) continue;
        int q = pr->start_q[sl];
        if (j < len && t[j] == sl) { q = t[j + 1]; j += 2; }
        int q2 = chk_step(pr, c, q, b);
        if (q2 != pr->start_q[sl]) {
            pr->pend[n++] = sl;
            pr->pend[n++] = q2;
        }
    }
    pr->npend = n;
    return GCHK_PENDING;
}

/* [CHECKERS] U2c-3 THE PROJECTION (checkers.md §3.2 item 4): tuple `g`
 * with every component RESET to its checker's start where no entry of the
 * state (any of its `nv` x `natoms` views, row stride PCREC_MAX_CTX_ATOMS)
 * reaches that checker's `N_CHK` in fewer than `w_c` bytes. EXACT: a SUFFIX
 * checker's state depends only on the last `w_c` bytes (its minimized
 * Σ*·L, L at most `w_c` wide), every future crossing of its `N_CHK` comes
 * from a thread of this state and is at least `w_c` bytes away, so by then
 * the reset and the true component have read the same `w_c` bytes. The
 * entries are the state's own (the unanchored start thread among them where
 * the closure kept it). An unbounded checker is never reset. */
static int gchk_project(Prod *pr, int g, const DView *vw, int nv, int natoms)
{
    if (g == 0 || (g == GCHK_PENDING && pr->npend == 0)) return 0;
    if (++pr->keepgen == 0) {   /* stamp wrap: clear and restart */
        memset(pr->keep, 0, (size_t)pr->ncons * sizeof(uint32_t));
        pr->keepgen = 1;
    }
    for (int v = 0; v < nv; v++)
        for (int u = 0; u < natoms; u++) {
            const DView *x = &vw[(size_t)v * PCREC_MAX_CTX_ATOMS + (size_t)u];
            for (int i = 0; i < x->nlist; i++) {
                const int s = x->list[i];
                for (int k = pr->near_off[s]; k < pr->near_off[s + 1]; k++)
                    pr->keep[pr->near_slot[k]] = pr->keepgen;
            }
        }
    const int *t = g == GCHK_PENDING ? pr->pend : idtab_at(&pr->gchk, g);
    const int len = g == GCHK_PENDING ? pr->npend : idtab_len(&pr->gchk, g);
    prod_tmp(pr, len);
    int n = 0;
    for (int i = 0; i < len; i += 2)
        if (pr->wslot[t[i]] < 0 || pr->keep[t[i]] == pr->keepgen) {
            pr->tmp[n++] = t[i];
            pr->tmp[n++] = t[i + 1];
        }
    return n == len && g != GCHK_PENDING ? g
                                         : idtab_intern(&pr->gchk, pr->tmp, n);
}

/* The product tables of checker-bearing `nfa` (NULL when it bears none),
 * with the empty payload as id 0 and the start tuple as `gchk` 0. Every
 * checker must already be built (the build site's job, src/opt/dfamemo.c). */
static Prod *prod_open(Ctx *cx, const Nfa *nfa, const Dfa *d)
{
    if (nfa->nchk == 0) return NULL;
    Prod *pr = pcrec_arena_alloc(&cx->arena, sizeof *pr);
    pr->cx = cx;
    pr->nfa = nfa;
    pr->d = d;
    pr->slot = pcrec_arena_alloc(&cx->arena, (size_t)nfa->nchk * sizeof(int));
    for (int c = 0; c < nfa->nchk; c++) {
        DFA_INVARIANT(cx, nfa->chks[c].m != NULL,
                      "a checker-bearing DFA build whose checker was not "
                      "built (the build site's checker_build was bypassed)");
        const ChkSide side = (ChkSide)nfa->chks[c].side;
        pr->slot[c] = side == CHK_CONSUMED ? pr->ncons++ : -1;
        pr->upcoming |= side == CHK_UPCOMING;
        pr->spans |= side == CHK_SPAN;
    }
    prod_tmp(pr, 2 * pr->ncons > PAY_OBL ? 2 * pr->ncons : PAY_OBL);
    pr->tmp[PAY_DIST] = 0;
    idtab_open(&pr->pay, cx, d, true, 2, pr->tmp, PAY_OBL);
    idmap_open(&pr->edits, cx, d);
    /* [CHECKERS] U2c-3 the sparse tuple's per-slot facts; id 0 is the empty
     * tuple, every component at its start */
    const int ns = pr->ncons ? pr->ncons : 1;
    pr->start_q = pcrec_arena_alloc(&cx->arena, (size_t)ns * sizeof(int));
    pr->wslot = pcrec_arena_alloc(&cx->arena, (size_t)ns * sizeof(int));
    pr->keep = pcrec_arena_alloc(&cx->arena, (size_t)ns * sizeof(uint32_t));
    pr->cq = pcrec_arena_alloc(&cx->arena, (size_t)ns * sizeof(int));
    pr->cqstamp = pcrec_arena_alloc(&cx->arena, (size_t)ns * sizeof(uint32_t));
    for (int c = 0; c < nfa->nchk; c++)
        if (pr->slot[c] >= 0) {
            pr->start_q[pr->slot[c]] = nfa->chks[c].m->start;
            pr->wslot[pr->slot[c]] = nfa->chks[c].m->reach;
        }
    idtab_open(&pr->gchk, cx, d, true, 0, pr->tmp, 0);
    /* [CHECKERS] r161 COMPLEXITY-3 the projection's walk table is the
     * NFA's, built with its priming table (one per Nfa) */
    DFA_INVARIANT(cx, pr->ncons == 0 || nfa->prime != NULL,
                  "a build with a consumed-side checker and no priming "
                  "table (the build site's priming walk was bypassed)");
    if (pr->ncons) {
        pr->near_off = nfa->prime->near_off;
        pr->near_slot = nfa->prime->near_slot;
    }
    return pr;
}

/* ---- [CHECKERS] U2c-3 THE PRIMING WALK (checkers.md §3.6) ----
 *
 * The priming table is a DFA over UNPROJECTED tuples of the consumed-side
 * checkers' states: its rows are the tuples reachable from the start tuple
 * by stepping every component on the same byte, its classes the join of the
 * checkers' own byte classes. It reads the checker list and nothing of any
 * machine's threads, so one table per `Nfa` serves every machine over it,
 * and each machine's start-index column (`Dfa.seedcol`) projects a row's
 * tuple against its own start state (§3.2 item 4) when that state interns.
 *
 * THE MACHINE THE WALK'S BUDGETS ARE FOR (r161 IDENTITY-1): the walk runs
 * for a HOST build and declines with the HOST's kind, through the one
 * decline exit: a mandatory host's priming overflow refuses the compile, an
 * optional host's declines (its decline frame, `pcrec_decline_framed`), so an
 * optional build never refuses whatever order the builds over the Nfa run
 * in. Its charges and its decline name one of these two records (no states,
 * no island), indexed by the host's `optional`; read only by
 * `subset_charge` and `dfa_decline` (`optional`, `island`). */
static const Dfa prime_machine[2] = { [0] = { .optional = false },
                                      [1] = { .optional = true } };

static void near_table(Ctx *cx, const Nfa *nfa, const Dfa *pm, PcrecPrime *pt);

/* Refines `cls[0..256)` (currently `*ncls` classes) by checker `m`'s own
 * byte classes: two bytes stay together iff they shared a class AND share
 * `m`'s. `map` is scratch of at least 256 x 256 ints. */
static void prime_refine(int *cls, int *ncls, const PcrecChkMachine *m, int *map)
{
    const int w = m->ncls;
    for (int i = 0; i < *ncls * w; i++) map[i] = -1;
    int nn = 0;
    for (int b = 0; b < 256; b++) {
        int *slot = &map[cls[b] * w + m->clsmap[b]];
        if (*slot < 0) *slot = nn++;
        cls[b] = *slot;
    }
    *ncls = nn;
}

/* ---- [CHECKERS] U3 step 3d-A the priming walk's SHAPE (checkers.md step
 * 3d-A) ---------------------------------------------------------------------
 *
 * Every primed seed re-reads the `before` bytes ahead of it as a dependent
 * chain of table loads. Two facts of the table short-circuit that walk
 * where the table proves most of the window irrelevant, both EXACT against
 * the plain walk from row 0 (no premise beyond the walk's own):
 *   SYNC  a class whose column is one row for every row: the walk's row
 *         after a byte of that class does not depend on the row before, so
 *         the emitted walk scans back for the latest such byte in the
 *         window and walks on from its row (none: the plain walk);
 *   FOLD  one class, and the row after k steps from row 0 is k for every
 *         k <= `before`: the row is `min(k, before)`, k the bytes the
 *         window holds, with no table read. Bounded windows only.
 * They overlap only at `before` = 1 (a constant column steps every row to
 * one row, so FOLD's identity fails from k = 2); there FOLD wins, by the
 * table's order. Compile cost: one pass over the table's cells (SYNC) and
 * at most `before` steps, each a row of the table (FOLD). Neither is charged
 * to a budget of its own: the table was charged to
 * PCREC_MAX_LOOKAROUND_DFA_CELLS (`look_cells_charge`) and the row bound
 * when it was built, and the facts are O(nrows x ncls) over those cells and
 * O(`before`). */
static bool prime_fold_applies(const PcrecPrime *pt)
{
    if (pt->ncls != 1 || pt->before < 0 || pt->before >= pt->nrows) return false;
    for (int k = 1; k <= pt->before; k++)
        if (pt->tr[k - 1] != k) return false;
    return true;
}

/* SYNC applies when some class of the finished table is synchronizing
 * (`pt->sync[q] >= 0`, written by `prime_walk_facts` before the rows run). */
static bool prime_sync_applies(const PcrecPrime *pt)
{
    for (int q = 0; q < pt->ncls; q++)
        if (pt->sync[q] >= 0) return true;
    return false;
}

/* The shapes, first match; the LAST row (WALK, the plain window walk) is the
 * fallback `PCREC_FIRST_ROW` takes without asking, so it has no test. Each
 * row's index is its shape (`PcrecPrimeWalk`), and `shape` repeats it. */
static const struct {
    const char    *name;
    PcrecPrimeWalk shape;
    bool         (*applies)(const PcrecPrime *);
} prime_walk_rows[] = {
    [PCREC_PRIME_FOLD] = { "fold", PCREC_PRIME_FOLD, prime_fold_applies },
    [PCREC_PRIME_SYNC] = { "sync", PCREC_PRIME_SYNC, prime_sync_applies },
    [PCREC_PRIME_WALK] = { "walk", PCREC_PRIME_WALK, NULL },
};
_Static_assert(sizeof prime_walk_rows / sizeof prime_walk_rows[0] == PCREC_PRIME_NSHAPES,
               "prime_walk_rows[] has one row per PcrecPrimeWalk shape");

const char *pcrec_prime_walk_name(PcrecPrimeWalk w)
{
    return prime_walk_rows[w].name;
}

/* Writes `pt->sync` and `pt->walk` from the finished table. */
static void prime_walk_facts(Ctx *cx, PcrecPrime *pt)
{
    int *sync = pcrec_arena_alloc(&cx->arena, (size_t)pt->ncls * sizeof *sync);
    for (int q = 0; q < pt->ncls; q++) {
        const int to = pt->tr[q];
        sync[q] = to;
        for (int r = 1; r < pt->nrows && sync[q] >= 0; r++)
            if (pt->tr[(size_t)r * (size_t)pt->ncls + (size_t)q] != to) sync[q] = -1;
    }
    pt->sync = sync;
    pt->walk = PCREC_FIRST_ROW(prime_walk_rows, r, r->applies(pt))->shape;
}

/* The priming table of `nfa` (NULL: no consumed-side checker), with the
 * projection's walk table, its budgets and decline `pm`'s. */
static const PcrecPrime *prime_walk_body(Ctx *cx, const Nfa *nfa, int maxrows,
                                         int maxcells, const Dfa *pm)
{
    int ncons = 0;
    for (int c = 0; c < nfa->nchk; c++)
        ncons += (ChkSide)nfa->chks[c].side == CHK_CONSUMED;
    if (ncons == 0) return NULL;
    const PcrecChkMachine **cm =
        pcrec_arena_alloc(&cx->arena, (size_t)ncons * sizeof *cm);
    PcrecPrime *pt = pcrec_arena_alloc(&cx->arena, sizeof *pt);
    pt->ncons = ncons;
    int k = 0;
    for (int c = 0; c < nfa->nchk; c++) {
        if ((ChkSide)nfa->chks[c].side != CHK_CONSUMED) continue;
        const PcrecChkMachine *m = nfa->chks[c].m;
        DFA_INVARIANT(cx, m != NULL, "the priming walk met a checker that "
                      "was not built (the build site's checker_build was "
                      "bypassed)");
        cm[k++] = m;
    }
    /* [CHECKERS] U2e-2 R4 the consumed side's byte reach, the one fold */
    pt->before = pcrec_nfa_side_reach(nfa, CHK_CONSUMED);
    /* the classes: the join of every consumed checker's byte classes */
    int cls[256] = {0}, ncls = 1;
    int *map = pcrec_arena_alloc(&cx->arena, (size_t)256 * 256 * sizeof(int));
    for (int i = 0; i < ncons; i++) prime_refine(cls, &ncls, cm[i], map);
    uint8_t rep[256];
    bool seen[256] = {false};
    for (int b = 0; b < 256; b++) {
        pt->clsmap[b] = (uint8_t)cls[b];
        if (!seen[cls[b]]) { seen[cls[b]] = true; rep[cls[b]] = (uint8_t)b; }
    }
    pt->ncls = ncls;
    /* the build-site row's two limit columns as one row bound, as
     * `pcrec_build_dfa` combines them (`maxcells / ncell`) */
    int lim = maxrows;
    if (lim > maxcells / ncls) lim = maxcells / ncls;
    int *cur = pcrec_arena_alloc(&cx->arena, (size_t)ncons * sizeof(int));
    int *nxt = pcrec_arena_alloc(&cx->arena, (size_t)ncons * sizeof(int));
    for (int i = 0; i < ncons; i++) cur[i] = cm[i]->start;
    IdTab t;
    idtab_open(&t, cx, pm, true, 0, cur, ncons);
    /* [CHECKERS] U3 step 3 site B: each priming ROW interned is `ncls` cells */
    int counted = t.n;
    look_cells_charge(cx, pm->optional, (long long)t.n * ncls);
    int *tr = NULL;
    size_t trcap = 0;
    for (int r = 0; r < t.n; r++) {
        memcpy(cur, idtab_at(&t, r), (size_t)ncons * sizeof(int));
        for (int q = 0; q < ncls; q++) {
            for (int i = 0; i < ncons; i++) {
                const PcrecChkMachine *m = cm[i];
                nxt[i] = cur[i] < 0 ? -1
                       : m->tr[(size_t)cur[i] * (size_t)m->ncls + m->clsmap[rep[q]]];
            }
            int id = idtab_intern(&t, nxt, ncons);
            if (t.n > counted) {
                look_cells_charge(cx, pm->optional, (long long)(t.n - counted) * ncls);
                counted = t.n;
            }
            /* each ROW is tested at interning (§3.6), against both columns */
            if (id >= lim)
                dfa_decline(cx, pm, DK_STATES,
                            (DeclineArg){ lim, 0, "states" });
            size_t need = (size_t)(r + 1) * (size_t)ncls;
            if (need > trcap) {
                size_t ncap = trcap ? trcap * 2 : (size_t)ncls * 16;
                while (ncap < need) ncap *= 2;
                tr = arena_regrow(&cx->arena, tr, trcap * sizeof(int),
                                  ncap * sizeof(int));
                trcap = ncap;
            }
            tr[(size_t)r * (size_t)ncls + (size_t)q] = id;
        }
    }
    pt->nrows = t.n;
    pt->tr = tr;
    pt->tup = pcrec_arena_alloc(&cx->arena,
                                (size_t)t.n * (size_t)ncons * sizeof(int));
    for (int r = 0; r < t.n; r++)
        memcpy(pt->tup + (size_t)r * (size_t)ncons, idtab_at(&t, r),
               (size_t)ncons * sizeof(int));
    near_table(cx, nfa, pm, pt);
    prime_walk_facts(cx, pt);
    return pt;
}

/* The priming walk's call, for `pcrec_decline_framed`. */
typedef struct {
    Nfa *nfa;
    int maxrows, maxcells;
    bool optional;
} PrimeCall;

static void prime_call(Ctx *cx, void *arg)
{
    PrimeCall *a = arg;
    a->nfa->prime = prime_walk_body(cx, a->nfa, a->maxrows, a->maxcells,
                                    &prime_machine[a->optional]);
}

bool pcrec_prime_walk(Ctx *cx, Nfa *nfa, int maxrows, int maxcells,
                      Dfa *host, bool optional)
{
    PrimeCall a = { nfa, maxrows, maxcells, optional };
    return pcrec_decline_framed(cx, host, optional, prime_call, &a);
}

/* A DEFERRED BRANCH: the split edge the walk has not taken yet, with the
 * open-loop context it must resume under. This stack IS the recursion the
 * pre-K18 closure did with C frames, made explicit -- see clo_walk. */
typedef struct {
    int s;      /* NFA state to resume at */
    int ctx;    /* the context that branch runs in */
    int push;   /* loop entry to open on resume, or -1 */
    int pid;    /* [CHECKERS] U2b the path's payload (0: the empty one) */
} Cont;

typedef struct {
    Arena *ar;
    Cont  *v;
    size_t n, cap;
} ContStack;

/* Pushes a deferred branch (resume state, open-loop context, and the loop
 * entry to open on resume) onto `k`, growing the arena-backed stack (doubling
 * from 128) as needed -- the explicit stack standing in for the pre-K18
 * closure's C recursion (see clo_walk). */
static void cont_push(ContStack *k, int s, int ctx, int push, int pid)
{
    if (k->n == k->cap) {
        size_t ncap = k->cap ? k->cap * 2 : 128;
        k->v = arena_regrow(k->ar, k->v, k->cap * sizeof(Cont),
                            ncap * sizeof(Cont));
        k->cap = ncap;
    }
    k->v[k->n].s = s;
    k->v[k->n].ctx = ctx;
    k->v[k->n].push = push;
    k->v[k->n].pid = pid;
    k->n++;
}

/* ---- [OPT-CLOSURE-CTX] which loops can ever be RE-ARRIVED at -------------
 *
 * A context for loop L changes the walk in exactly one place: the redirect,
 * which fires when the walk arrives at L while L is open. Every open context
 * was opened at L's entry by THIS walk, and everything since is epsilon edges,
 * so an arrival with L open is an epsilon CYCLE through L's entry. A loop
 * whose entry lies on no epsilon cycle — its body always consumes, `\p{L}+`,
 * `[a-z]*` — can never redirect, and opening a context for it only splits the
 * memo: every state below it is walked once per context instead of once, all
 * through the hash memo instead of the stamp array (K67: 55.0M slow visits
 * against 4.7M fast on `\p{L}+ -e utf8`'s reverse machine, 99% of the pass).
 *
 * NOT opening it is exact, not an approximation, and the argument is short.
 * Project every context by deleting its acyclic loops. Opens of cyclic loops,
 * redirects and truncations all commute with the projection (the acyclic
 * entries never redirect, and a truncation below one drops it in both walks),
 * so the walk that never opens an acyclic loop is the original walk with
 * (s, c1) and (s, c2) MERGED wherever c1 and c2 project alike. A merged
 * second arrival would re-walk a subtree isomorphic to the first, so it can
 * add no state and no accept — and it cannot even add them EARLIER, since that
 * needs the second arrival inside the first's still-open subtree: an epsilon
 * path from s back to s that removes or adds acyclic loop N. Adding N means
 * passing N's entry; removing it means leaving N's body (a redirect below N
 * sits outside it) and, proper nesting, re-entering through N's entry to get
 * back to s — either way N's entry is on a cycle. So the thread list, its
 * order and `accept` are unchanged; the machines are byte-identical, which
 * scripts/cls_identity.py and scripts/emit_sweep.py measure.
 *
 * The edges are the closure's own: every kind the closure can continue
 * through, each assertion counted as passable (an over-approximation, which
 * can only keep a context the walk did not need — the pre-change behaviour).
 * Returns the i-th epsilon successor of `st`, or -2 when there is none left. */
static int eps_edge(const NState *st, int i)
{
    switch (st->k) {
    case N_CLASS:
    case N_WCHAR:
    case N_ACCEPT:  return -2;
    case N_SPLIT:   return i == 0 ? st->t1 : i == 1 ? st->t2 : -2;
    case N_EPS:
    case N_EOL:
    case N_CTX:
    case N_GSTART:
    case N_CSTART:
    /* [CHECKERS] U2 a checker row consumes nothing: an epsilon here, and
     * counted passable like every assertion (the over-approximation above). */
    case N_CHK:
    case N_MARK:    return i == 0 ? st->t1 : -2;
    }
    return -2;
}

/* [CHECKERS] U2c-3 THE PROJECTION'S WALK TABLE (checkers.md §3.2 item 4,
 * the sparse form, r129 D7): for each consumed checker c, one backward walk
 * from its `N_CHK` over the NFA's edges (an epsilon edge costs 0 bytes, a
 * consuming one 1) that STOPS at depth `w_c`, recording each consuming
 * state it reaches in fewer than `w_c` bytes; stored per NFA state
 * (`PcrecPrime.near_off`/`near_slot`, the slot a checker's consumed-side
 * index, as `prod_open` numbers it). It reads only the NFA and the
 * checkers' reaches, so it is built ONCE per Nfa, with the priming table
 * (r161 COMPLEXITY-3: it was rebuilt per product build). CHARGED to the
 * subset budget by its WORK, not its cells: every state a walk enters and
 * every edge it crosses (each state is entered once per checker, by stamp,
 * so a shared epsilon region is re-walked once per checker within reach:
 * the charge reads that; the multi-source walk that removes it is the
 * planned distance primitive, checkers.md COMPLEXITY-6(a)). */
static void near_table(Ctx *cx, const Nfa *nfa, const Dfa *pm, PcrecPrime *pt)
{
    const int n = nfa->n;
    int *slot = pcrec_arena_alloc(&cx->arena, (size_t)(nfa->nchk ? nfa->nchk : 1) * sizeof(int));
    for (int c = 0, k = 0; c < nfa->nchk; c++)
        slot[c] = (ChkSide)nfa->chks[c].side == CHK_CONSUMED ? k++ : -1;
    /* predecessor lists (CSR): edge p -> s, weight 1 iff p consumes */
    int *poff = pcrec_arena_alloc(&cx->arena, (size_t)(n + 1) * sizeof(int));
    int ne = 0;
    for (int i = 0; i < n; i++) {
        const NState *st = &nfa->st[i];
        if (st->k == N_CLASS) { if (st->t1 >= 0) { poff[st->t1]++; ne++; } continue; }
        for (int k = 0, t; (t = eps_edge(st, k)) != -2; k++)
            if (t >= 0) { poff[t]++; ne++; }
    }
    for (int i = 0, acc = 0; i <= n; i++) { int c = i < n ? poff[i] : 0; poff[i] = acc; acc += c; }
    int *fill = pcrec_arena_alloc(&cx->arena, (size_t)(n + 1) * sizeof(int));
    memcpy(fill, poff, (size_t)(n + 1) * sizeof(int));
    int *psrc = pcrec_arena_alloc(&cx->arena, (size_t)(ne ? ne : 1) * sizeof(int));
    uint8_t *pw = pcrec_arena_alloc(&cx->arena, (size_t)(ne ? ne : 1));
    for (int i = 0; i < n; i++) {
        const NState *st = &nfa->st[i];
        if (st->k == N_CLASS) {
            if (st->t1 >= 0) { psrc[fill[st->t1]] = i; pw[fill[st->t1]++] = 1; }
            continue;
        }
        for (int k = 0, t; (t = eps_edge(st, k)) != -2; k++)
            if (t >= 0) { psrc[fill[t]] = i; pw[fill[t]++] = 0; }
    }
    /* the walks: level by level (Dial's buckets for 0/1 weights) */
    uint32_t *seen = pcrec_arena_alloc(&cx->arena, (size_t)(n ? n : 1) * sizeof(uint32_t));
    int *lvl = pcrec_arena_alloc(&cx->arena, (size_t)(n ? n : 1) * sizeof(int));
    int *nxt = pcrec_arena_alloc(&cx->arena, (size_t)(ne ? ne : 1) * sizeof(int));
    int *ps = NULL, *pslot = NULL;   /* recorded (state, slot) pairs */
    size_t np = 0, pcap = 0;
    /* each checker's `N_CHK` nodes (CSR), found in one pass, not per checker */
    int *coff = pcrec_arena_alloc(&cx->arena, (size_t)(nfa->nchk + 1) * sizeof(int));
    for (int i = 0; i < n; i++) if (nfa->st[i].k == N_CHK) coff[nfa->st[i].chk]++;
    for (int c = 0, acc = 0; c <= nfa->nchk; c++) { int k = c < nfa->nchk ? coff[c] : 0; coff[c] = acc; acc += k; }
    int *cnode = pcrec_arena_alloc(&cx->arena, (size_t)(coff[nfa->nchk] ? coff[nfa->nchk] : 1) * sizeof(int));
    int *cfill = pcrec_arena_alloc(&cx->arena, (size_t)(nfa->nchk + 1) * sizeof(int));
    memcpy(cfill, coff, (size_t)(nfa->nchk + 1) * sizeof(int));
    for (int i = 0; i < n; i++) if (nfa->st[i].k == N_CHK) cnode[cfill[nfa->st[i].chk]++] = i;
    uint32_t gen = 0;
    long long work = 0;   /* states entered + edges crossed: the charge */
    for (int c = 0; c < nfa->nchk; c++) {
        const int sl = slot[c], w = sl < 0 ? 0 : nfa->chks[c].m->reach;
        if (w <= 0) continue;    /* consumed none, unbounded, or always reset */
        gen++;
        int nl = 0;
        for (int e = coff[c]; e < coff[c + 1]; e++) {
            seen[cnode[e]] = gen;
            lvl[nl++] = cnode[e];
        }
        for (int depth = 0; nl > 0 && depth < w; depth++) {
            int nn = 0;
            for (int h = 0; h < nl; h++) {   /* `lvl` grows: the 0-closure */
                const int x = lvl[h];
                const NKind xk = nfa->st[x].k;
                work += 1 + (poff[x + 1] - poff[x]);
                if (xk == N_CLASS || xk == N_CSTART) {
                    if (np == pcap) {
                        size_t ncap = pcap ? pcap * 2 : 64;
                        ps = arena_regrow(&cx->arena, ps, pcap * sizeof(int), ncap * sizeof(int));
                        pslot = arena_regrow(&cx->arena, pslot, pcap * sizeof(int), ncap * sizeof(int));
                        pcap = ncap;
                    }
                    ps[np] = x;
                    pslot[np++] = sl;
                }
                for (int e = poff[x]; e < poff[x + 1]; e++) {
                    const int p = psrc[e];
                    if (seen[p] == gen) continue;
                    if (pw[e] == 0) { seen[p] = gen; lvl[nl++] = p; }
                    else nxt[nn++] = p;
                }
            }
            nl = 0;
            for (int h = 0; h < nn; h++)
                if (seen[nxt[h]] != gen) { seen[nxt[h]] = gen; lvl[nl++] = nxt[h]; }
        }
    }
    subset_charge(cx, pm, work);
    int *noff = pcrec_arena_alloc(&cx->arena, (size_t)(n + 1) * sizeof(int));
    int *nslot = pcrec_arena_alloc(&cx->arena, (size_t)(np ? np : 1) * sizeof(int));
    for (size_t i = 0; i < np; i++) noff[ps[i]]++;
    for (int i = 0, acc = 0; i <= n; i++) { int k = i < n ? noff[i] : 0; noff[i] = acc; acc += k; }
    memcpy(fill, noff, (size_t)(n + 1) * sizeof(int));
    for (size_t i = 0; i < np; i++) nslot[fill[ps[i]]++] = pslot[i];
    pt->near_off = noff;
    pt->near_slot = nslot;
}

/* One flag per NFA state: 1 iff the state lies on an epsilon cycle (its
 * strongly connected component over eps_edge has more than one member, or a
 * self-edge). Tarjan's algorithm with an explicit frame stack — never C
 * recursion, whose depth would be the pattern's length (K20). O(states). */
static uint8_t *eps_cyclic(Arena *ar, const Nfa *nfa)
{
    int n = nfa->n;
    size_t sz = (size_t)(n ? n : 1);
    uint8_t *cyc = pcrec_arena_alloc(ar, sz);
    int *idx = pcrec_arena_alloc(ar, sz * sizeof(int));   /* 0 = unvisited */
    int *low = pcrec_arena_alloc(ar, sz * sizeof(int));
    int *scc = pcrec_arena_alloc(ar, sz * sizeof(int));   /* Tarjan's stack */
    int *fs  = pcrec_arena_alloc(ar, sz * sizeof(int));   /* frame: state */
    int *fe  = pcrec_arena_alloc(ar, sz * sizeof(int));   /* frame: next edge */
    uint8_t *on = pcrec_arena_alloc(ar, sz);
    int counter = 0, nscc = 0;

    for (int r = 0; r < n; r++) {
        if (idx[r]) continue;
        int top = 0;
        fs[top] = r; fe[top] = 0; top++;
        idx[r] = low[r] = ++counter; scc[nscc++] = r; on[r] = 1;
        while (top > 0) {
            int v = fs[top - 1];
            int w = eps_edge(&nfa->st[v], fe[top - 1]++);
            if (w != -2) {
                if (w < 0) continue;
                if (w == v) { cyc[v] = 1; continue; }
                if (!idx[w]) {
                    fs[top] = w; fe[top] = 0; top++;
                    idx[w] = low[w] = ++counter; scc[nscc++] = w; on[w] = 1;
                } else if (on[w] && idx[w] < low[v]) {
                    low[v] = idx[w];
                }
                continue;
            }
            top--;
            if (top > 0 && low[v] < low[fs[top - 1]]) low[fs[top - 1]] = low[v];
            if (low[v] != idx[v]) continue;
            int first = nscc;
            do { first--; on[scc[first]] = 0; } while (scc[first] != v);
            if (nscc - first > 1)
                for (int i = first; i < nscc; i++) cyc[scc[i]] = 1;
            nscc = first;
        }
    }
    return cyc;
}

/* [CHECKERS] U2b one closure's OUTPUT BUFFER: the thread list, its
 * payload column (NULL on a checker-free build) and the capacity. A
 * checker-free closure emits each NFA state at most once, so `nfa->n`
 * bounds it; a product closure can emit a state once per payload, so its
 * buffer GROWS, the grown entries charged to the subset budget first
 * (§3.2 item 2: an overrunning closure is a K7 decline, never an overrun). */
typedef struct {
    int *list;
    int *pay;
    int  cap;
    /* [ENG-TDFA] a finish's: each entry's place in the pre-set and chain of
     * marks, and the accept's (-1: none); see PcrecOrigins */
    int *from, *chain;
    int  afrom, achain;
} VBuf;

/* K193 THE STEP MEMO: which DFA state a transition's pre-set became, so an
 * equal pre-set is not closed again. The work it removes: most classes of
 * most states step to the same few pre-sets (on an unanchored machine, "no
 * thread but the start loop"), and each closure of one walks the pattern's
 * whole width. `kept` maps the pre-sets kept to the state each became, `key`
 * is the lookup tuple under construction. */
typedef struct {
    IdMap kept;
    int  *key;
    int   keycap;
    int   longest;   /* the longest tuple kept: a longer one is not looked up
                      * (saves its hash) */
} StepMemo;

/* Per-COMPILE closure scratch. THREAD SCOPING (note §5 item 11, TS-3): this
 * is an automatic local of pcrec_build_dfa (see its declaration) and every
 * buffer it holds comes from that compile's own arena, so two concurrent
 * pcrec_compile() calls share nothing here BY CONSTRUCTION. There is no
 * file-scope state in this file. Keep it that way: a cache across compiles is
 * the obvious temptation and it would need TS-3 run before it lands. */
typedef struct {
    Ctx      *cx;     /* K61: the owning compile, for DFA_INVARIANT's refusal */
    Marks     seen;   /* ctx-0 memo: the pre-K18 per-state stamp array */
    Marks     emit;   /* global per-state dedup for the emitted thread list */
    Memo      memo;   /* (state, ctx) memo, ctx != 0 only (payload 0) */
    IdTab     ctxs;   /* the open-loop contexts (lctx) */
    ContStack ks;
    /* [UCP] U2 the machine's context-list facts the closure's arms read. */
    const int8_t *cbit;
    int       ns_bit;
    const uint8_t *lcyc;   /* [OPT-CLOSURE-CTX] per state: on an eps cycle */
    /* [CHECKERS] U2b the checker product (NULL on a checker-free build)
     * and its two (state, ctx, payload) memos, the walk's and the output's. */
    Prod     *pr;
    Memo      tmemo, temit;
    /* the closure OUTPUT buffers, one per (position view, atom) */
    VBuf     *vb;
    long long walked;   /* `Dfa.walked`, until the build is whole */
    long long stepped;  /* the threads its transitions stepped */
    long long filled;   /* its transitions computed (these three: `build_work`) */
    StepMemo  steps;    /* the pre-sets already closed (step_target) */
    /* [ENG-TDFA] a finish's (PcrecOrigins): its chains, its records, the
     * record of the last make_state, and that record under construction */
    IdTab     chains, recs;
    int       rec;
    int      *recbuf;
    int       reccap;
} CloScratch;


/* [CHECKERS] U2b HOW A WALK MAY MEET `N_ACCEPT` (checkers.md Part 8's
 * accept-admission field, §3.9; the row FIRED at U2d): ADMIT (every
 * emitted machine today), ZERO_AFTER (= the row's NONE: the checker-free
 * [FINDALL-NEXT] notempty root only, the accept zeroed after the closure,
 * `Mach.noacc`'s rule, kept because its bytes are the shipped ones) and
 * NO_NEW (the walk does not enter `N_ACCEPT` with a NEW accept: every
 * product build's notempty root, where a tentative accept made in the start
 * closure would resolve to the very empty match the retry rejects, r133
 * SEEDS-1, and the reverse machine's RESOLVE phase, U2d). A CARRIED
 * tentative (an `N_ACCEPT` thread whose payload has `dist > 0`) is not new
 * and reads the ADMIT row under any admission (`clo_accept`). */
typedef enum { ACC_ADMIT, ACC_ZERO_AFTER, ACC_NO_NEW } AccAdmit;

typedef struct {
    Ctx      *cx;     /* K61: the owning compile, for DFA_INVARIANT's refusal */
    Nfa      *nfa;
    IdTab    *ctxs;
    Memo     *memo;
    ContStack *ks;
    uint32_t *seen0;   /* the empty-context fast path's stamp array */
    uint32_t *emitted; /* global per-state dedup for `out` */
    uint32_t  gen;     /* one generation for both arrays; see closure() */
    int      *out;
    int       nout;
    /* D164 B3 the ACCEPT VALUE: bit `dist` of every N_ACCEPT reached (bit 0
     * on every machine built without the mark, so 0/1 there), and `first`,
     * the distance of the first one reached in priority order, -1 for none. */
    uint8_t   accept;
    int       first;
    bool      eol_ok;
    /* [M6.2 wave A] is this position the subject's end (`pos == n`) — the
     * THIRD position view, on top of `eol_ok`; `\z` (SUBJECT_END) and every
     * other absent-next row read it as `right_abs`. The invariant the caller
     * owes is `end_ok => eol_ok`: every position at which `\z` holds is one
     * at which `$`/`\Z` holds too, so a closure with end_ok set and eol_ok
     * clear describes no position the machine can be in. make_state is the
     * only caller and it never spells that combination. */
    bool      end_ok;
    /* [M6.2 wave D] may a `\G` (N_GSTART) assertion pass here — "this
     * position is the `startpos` the match call was given"
     * (assertions_design.md §4.2). A THIRD position bit, and the one that is
     * not a fact about the SUBJECT at all: `bot_ok`/`eol_ok`/`end_ok` are
     * decided by where the position sits in `s[0, n)`, while this one is
     * decided by an argument (`bot_ok` reaches the closure only as
     * `left_abs`). That difference is invisible here — the closure
     * asks the same yes/no question — and appears in `pcrec_build_dfa`, which
     * closes the start pre-set once with it set and once clear so the
     * EMITTER can choose between the two at runtime.
     *
     * NO INVARIANT TIES IT TO ANY OTHER BIT, unlike `end_ok => eol_ok`. All
     * four combinations describe reachable positions: `startpos == 0` on an
     * empty subject is (bot, eol, end, gst) = (T,T,T,T), and a `startpos` in
     * the interior is (F,F,F,T). */
    bool      gst_ok;
    /* [M6.2 wave B, renamed by SIDE in wave C, ATOMS since [UCP] U2] THE TWO
     * BYTES AROUND THIS POSITION, described in SUBJECT ORDER rather than in
     * walk order, as their context ATOM VECTORS (bit k = "in `Dfa.ctx[k]`"):
     *
     *   `left`  — the byte at `pos - 1`, i.e. `s[pos-1]`;
     *   `right` — the byte at `pos`, i.e. `s[pos]`.
     *
     * Out of subject on either side is the EMPTY vector: in no set. That is
     * the truth for every reader — out-of-subject is non-word (`\b` at 0 and
     * n), not a newline (`(?m)^` at 0 and `(?m)$` at n are true for POSITION
     * reasons, carried by `bot_ok`/`end_ok`), not in any lookaround's set, and
     * NOT in the non-start set, i.e. a character boundary.
     *
     * Naming them by SIDE puts the whole of the direction question in
     * make_state's one mapping (`sides_of`) and leaves every assertion arm
     * below reading like the assertion's own definition. */
    uint32_t  left;
    uint32_t  right;
    /* [DD-11.5] THE ABSENT SIDES: there is no character at all on that side
     * of the position (ctx_span.md §4.2.3). Set per direction by `sides_of`,
     * and read ONLY by a truth-table row that reads absent on that side
     * (`ctxfn_reads_absent_*`): every other row reads `left`/`right`, whose
     * empty vector already says "not in any set". */
    bool      left_abs;
    bool      right_abs;
    const int8_t *cbit;   /* per NFA state: its A_CTX set's list index, or -1 */
    int       ns_bit;     /* list index of the non-start set, or -1 */
    bool      prune;
    /* [OPT-CLOSURE-CTX] per NFA state, eps_cyclic's flag: only a loop entry
     * with it set ever opens a context (see eps_edge). */
    const uint8_t *lcyc;
    /* [CHECKERS] U2b the checker product's part of the walk, NULL on a
     * checker-free build. Behind a pointer, not inline (r154
     * CHECKER-FREE-COST): the checker-free walk's `Clo` stays the size gcc
     * keeps in registers, measured +3.8% instructions on a closure-bound
     * compile with these members inline. */
    struct CloProd *p;
} Clo;

/* [CHECKERS] U2b the product walk's own state (Clo.p). `pr` the product;
 * `pay`/`cap` the output's payload column and capacity (this position's
 * consumed-side tuple is `pr`'s expansion, `gchk_get`); `adist` the least distance of a certain
 * accept so far (-1: none); `adm` the accept admission; `up_abs`, r153
 * REV-EDGE, is THIS machine's UPCOMING side absent here (checkers.md
 * §3.4's boundary table): forward the right (`end_ok`), reverse the left,
 * which no closure position has (the reverse edge is the EDGE ACCEPT, read
 * at the termination). Where it holds, a pending obligation resolves as if
 * its checker died. Set from `sides_of`. */
typedef struct CloProd {
    Prod     *pr;
    Memo     *tmemo, *temit;
    int      *pay;
    int       cap;
    int       adist;
    AccAdmit  adm;
    bool      up_abs;
} CloProd;

/* Bit `k` of a context atom vector, 0 when the machine has no such entry. */
static inline int ctx_bit(uint32_t vec, int k)
{
    return k >= 0 ? (int)((vec >> k) & 1u) : 0;
}

/* [CHECKERS] U2b emits thread (s, pid) into a product closure's output
 * once per closure (dedup on (NFA state, payload), §3.2 item 1's site
 * (ii)), growing the buffer with its growth charged first. */
static void clo_emit(Clo *cl, int s, int pid)
{
    if (pid == 0) {
        if (cl->emitted[s] == cl->gen) return;
        cl->emitted[s] = cl->gen;
    } else if (!memo_add(cl->p->temit, s, -1, pid)) {
        return;
    }
    CloProd *cp = cl->p;
    if (cl->nout == cp->cap) {
        int ncap = cp->cap * 2;
        subset_charge(cl->cx, cp->pr->d, 2LL * cp->cap);   /* list + column */
        cl->out = arena_regrow(&cl->cx->arena, cl->out, (size_t)cp->cap * sizeof(int),
                               (size_t)ncap * sizeof(int));
        cp->pay = arena_regrow(&cl->cx->arena, cp->pay, (size_t)cp->cap * sizeof(int),
                               (size_t)ncap * sizeof(int));
        cp->cap = ncap;
    }
    cl->out[cl->nout] = s;
    cp->pay[cl->nout] = pid;
    cl->nout++;
}

/* [CHECKERS] U2b what a product thread reaching `N_ACCEPT` does (§3.4's
 * ACCEPT table), by (admission, direction, obligation pending). CERTAIN
 * records the accept and its distance; the forward (pruning) machine then
 * STOPS the walk, lower threads pruned at both prune sites, which is also
 * why the least distance recorded is the FIRST in priority order there,
 * while the reverse machine keeps walking and keeps the least (§3.9).
 * TENTATIVE keeps the thread (ACCEPT, payload) as an entry and prunes
 * nothing: the threads below it are its SHADOW. */
typedef enum { AE_REFUSE, AE_CERTAIN_STOP, AE_CERTAIN_GO, AE_TENTATIVE } AccEffect;
/* One row per admission (r153 INTERN-FAMILY: ZERO_AFTER's meaning lives in
 * its row, not at the reader): `effect` is the product walk's arm by
 * (direction, obligation pending), and `zero_after` zeroes the views'
 * accept AFTER the closure (`make_state_t`), every machine's reader, with
 * or without a product. ZERO_AFTER walks as ADMIT does and is then zeroed. */
typedef struct {
    AccEffect effect[2][2];
    bool      zero_after;
} AccAdmitRow;
static const AccAdmitRow acc_admit[3] = {
    /*                       reverse (no prune)              forward (prune)          zero after */
    /*                       certain        pending          certain          pending */
    [ACC_ADMIT]      = { { { AE_CERTAIN_GO, AE_TENTATIVE }, { AE_CERTAIN_STOP, AE_TENTATIVE } }, false },
    [ACC_ZERO_AFTER] = { { { AE_CERTAIN_GO, AE_TENTATIVE }, { AE_CERTAIN_STOP, AE_TENTATIVE } }, true  },
    [ACC_NO_NEW]     = { { { AE_REFUSE,     AE_REFUSE    }, { AE_REFUSE,       AE_REFUSE    } }, false },
};

/* [CHECKERS] U2b the `N_ACCEPT` arm of a product walk; true when the walk
 * must stop (a forward certain accept).
 *
 * [CHECKERS] U2d an admission row governs NEW accepts only. A thread at
 * `N_ACCEPT` whose payload has `dist > 0` is a CARRIED tentative: its
 * accept was made bytes ago, under its own state's admission, and has only
 * aged in place since (`prod_pre`; a new accept has `dist` 0, the member's
 * definition). So it reads the ADMIT row whatever this walk's admission:
 * the RESOLVE phase (NO_NEW, checkers.md §3.9) refuses every accept made
 * below `search_from` and keeps resolving the tentatives made above it,
 * whose `adist` it must report. The notempty root never meets one (its
 * pre-set is the root).
 *
 * [CHECKERS] U7c a SPAN's members never arrive here: its TEST stands before
 * every way out of it and drops them. A member that did would make the accept
 * tentative, which only shows in an answer when text follows the span. */
static bool clo_accept(Clo *cl, int s, int pid)
{
    CloProd *cp = cl->p;
    DFA_INVARIANT(cl->cx, !cp->pr->spans || !pay_spans(cp->pr, pid),
                  "a thread reached ACCEPT with an '&' member pending");
    const AccAdmit adm = pay_dist(cp->pr, pid) > 0 ? ACC_ADMIT : cp->adm;
    switch (acc_admit[adm].effect[cl->prune][pay_pending(cp->pr, pid)]) {
    case AE_REFUSE:
        return false;
    case AE_TENTATIVE:
        clo_emit(cl, s, pid);
        return false;
    case AE_CERTAIN_STOP:
    case AE_CERTAIN_GO: {
        int d = pay_dist(cp->pr, pid);
        cl->accept |= 1u;   /* `NState.dist` is 0: §3.1's non-combination */
        if (cl->first < 0) cl->first = 0;
        if (cp->adist < 0 || d < cp->adist) cp->adist = d;
        if (cl->prune) { cl->ks->n = 0; return true; }
        return false;
    }
    }
    return false;
}

/* [ENG-TDFA] what a finish's closure writes beside its thread list: into
 * `vb`'s origin columns, for the thread of the pre-set at `place`. */
typedef struct {
    IdTab *chains;
    VBuf  *vb;
    int    place;
} CloMarks;

/* Walk the epsilon graph from `s` in preference order, emitting N_CLASS
 * states as a priority-ordered thread list.
 *
 * NO RECURSION AT ALL, which is a change from the pre-K18 closure and a
 * deliberate one (note §5 item 12, the rewrite lane's decision). That closure
 * recursed only on a split's PREFERRED branch, Theta(loop-nesting depth)
 * frames, because tail-position edges had already been made iterative (M2.8:
 * at -O0 gcc did not turn the t2 chain into a jump, and a 200000-branch
 * alternation segfaulted where 100000 survived). Keying the memo on the
 * context makes the SAME state descend once per context rather than once, and
 * the context count is itself ~d^2/2 -- MEASURED at 31,377 frames on 250
 * nested nullable stars, the deepest the parser accepts, against the old
 * closure's 253. That needs ~7 MB of the default 8 MB stack, and overflows
 * under AddressSanitizer at nesting depth 210.
 *
 * So the preferred-branch recursion becomes an explicit LIFO of deferred
 * branches, popped when a path dies. It is the same DFS in the same preorder
 * -- pushing t2 before descending t1 means everything t1 defers sits above
 * t2 and is popped first -- so the thread list is identical, which is checked
 * by emitted-source diff rather than argued. What changes is that C-stack
 * depth no longer depends on the pattern at all, the Theta(d^2) frames become
 * 16 bytes each of arena, and pcrec_compile() on a caller's thread stops
 * caring how big that thread's stack is (TS-3).
 *
 * Carrying `ctx` in the deferred branch is also what discharges the design's
 * hardest obligation for free: a redirect pops the open-loop stack to a
 * depth that may be BELOW the point the deferred branch was created at, and
 * in a frame-based implementation the continuation then pushes over the
 * ancestor's entries and the ancestor's redirect reads the wrong loop
 * (R23 S3 -- a silently MISSED empty-iteration redirect, verbatim the defect
 * this code exists to repair). Here the branch's context is an immutable
 * interned chain that nothing can rewrite.
 *
 * [CHECKERS] r154 CHECKER-FREE-COST `prod` is a COMPILE-TIME constant:
 * this body is instantiated twice (via `make_state_plain` / `make_state_prod`,
 * `build_kinds`' `make`) and the build picks one once (`Mach.make`), so a
 * checker-free closure WALK carries no product test (r155 COST-1).
 *
 * [ENG-TDFA] `mk` is one too: NULL but in a finish's instance, where the
 * path carries its chain of marks in `pid` and each thread's origin is
 * written beside it. The walk is keyed by (state, ctx) alone, so the first
 * thread to reach a state keeps it with its own marks.
 *
 * `*walked` grows by the NFA states this walk visited (K193), counted in a
 * local and stored at the three exits. */
static inline __attribute__((always_inline))
void clo_walk(Clo *cl, int s, int pid, long long *walked, const bool prod,
              const CloMarks *const mk)
{
    int ctx = 0;   /* the empty open-loop stack */
    long long steps = 0;

    for (;;) {
        /* Descend the current path until it dies. */
        while (s >= 0) {
            const NState *st = &cl->nfa->st[s];
            steps++;

            /* PCRE's empty-iteration rule, as a property of the PATH: this
             * loop entry is already OPEN on the walk that reached it, so the
             * iteration in progress consumed nothing. End the loop HERE, at
             * this priority position, ahead of the body's lower-priority
             * consuming alternatives -- without it the exit/ACCEPT is only
             * reached after them and loses priority (R2-S1, K1).
             *
             * NOT A ONE-SHOT (K17): the rule is a property of the ARRIVAL,
             * not of the loop, so a second epsilon arrival at the same open
             * loop ends it exactly like the first. And not a `seen` test
             * (K18): "seen anywhere in this closure" is the same predicate
             * only when the closure's walk is a single path.
             *
             * The pop is what bounds the walk (note §3): a redirect pops the
             * loop, which is the stack top (`lctx_top`), so the open-loop
             * depth strictly decreases at every redirect, and an infinite
             * walk would have to be an infinite suffix of redirects.
             *
             * THE INVARIANT is the same argument's other premise (§3 SETUP
             * (ii)): THE SET OF CONTEXTS IS FINITE, because a context is a
             * stack with no repeats. Every loop opened below was arrived at
             * here with the context it is opened on, so `top < s` keeps each
             * stack strictly increasing. It is asked at the ARRIVAL, not at
             * the open: a lazy loop walks its exit first, and with pruning
             * an exit that accepts ends the walk before the loop is ever
             * opened, so a check there would let a broken order through.
             * (On the empty stack `top` would be -1: nothing to ask.) */
            if (st->loop && ctx != 0 && cl->lcyc[s]) {
                const int top = lctx_top(cl->ctxs, ctx);
                if (top == s) {
                    ctx = lctx_parent(cl->ctxs, ctx);
                    s = st->exit_is_t2 ? st->t2 : st->t1;
                    continue;
                }
                DFA_INVARIANT(cl->cx, top < s,
                              "DFA closure arrived at a loop outside the body "
                              "of the loop on top of its open-loop stack "
                              "(loop nesting is not proper)");
            }

            /* The memo. An empty open-loop stack makes (state, 0) and `state`
             * the same key, so the pre-K18 per-state stamp array is an EXACT
             * representation of the memo there, and one store instead of a
             * hash probe. That fast path is not an optimisation to taste: on
             * a fuzz-found pattern the design's prototype did byte-identical
             * work to the shipped compiler and still took 7x as long, all of
             * it one hash probe replacing one array access 15.7 million times
             * (note §2a). Nearly all traffic is here -- 353 of 555 corpus
             * patterns never leave ctx 0. */
            /* [CHECKERS] U2b a path carrying a payload is its own key:
             * (state, ctx, payload), §3.2 item 1's site (i). */
            if (prod && pid != 0) {
                if (!memo_add(cl->p->tmemo, s, ctx, pid)) break;
            } else
            if (ctx == 0) {
                if (cl->seen0[s] == cl->gen) break;
                cl->seen0[s] = cl->gen;
            } else if (!memo_add(cl->memo, s, ctx, 0)) {
                break;
            }

            switch (st->k) {
            case N_CLASS:
            case N_WCHAR:   /* [UCP] U3 a character edge is a thread too */
                if (prod) { clo_emit(cl, s, pid); break; }
                /* A GLOBAL per-state dedup, deliberately not per-context: a
                 * thread's future depends only on its NFA state, so the first
                 * (highest-priority) occurrence is the only one that can
                 * matter. It is also what keeps `out` within its nfa->n
                 * scratch, which a context-split walk would otherwise
                 * overrun. */
                if (cl->emitted[s] != cl->gen) {
                    cl->emitted[s] = cl->gen;
                    if (mk) {
                        mk->vb->from[cl->nout] = mk->place;
                        mk->vb->chain[cl->nout] = pid;
                    }
                    cl->out[cl->nout++] = s;
                }
                break;
            case N_ACCEPT:
                if (prod) {
                    if (clo_accept(cl, s, pid)) { *walked += steps; return; }
                    break;
                }
                cl->accept |= (uint8_t)(1u << st->dist);
                if (mk && cl->first < 0) {
                    mk->vb->afrom = mk->place;
                    mk->vb->achain = pid;
                }
                if (cl->first < 0) cl->first = st->dist;
                /* With prune on, lower-priority threads are cut: nothing
                 * deferred can matter any more. This is the ONLY place accept
                 * becomes true, and closure() will not start another walk, so
                 * dropping the deferred branches here is the whole of the
                 * pre-K18 "if (prune && accept) return" unwinding. */
                if (cl->prune) { cl->ks->n = 0; *walked += steps; return; }
                break;
            case N_EPS:
                if (mk && st->opens && cl->lcyc[st->opens - 1])
                    ctx = lctx_intern(cl->ctxs, ctx, st->opens - 1);
                s = st->t1;
                continue;
            case N_MARK:
                DFA_INVARIANT(cl->cx, mk != NULL,
                              "a mark reached the closure of a machine that "
                              "keeps none");
                pid = idtab_intern2(mk->chains, pid, st->capmark);
                s = st->t1;
                continue;
            case N_SPLIT:
                if (!st->loop) {
                    cont_push(cl->ks, st->t2, ctx, -1, pid);
                    s = st->t1;
                    continue;
                }
                if (st->exit_is_t2) {
                    /* Greedy: t1 is the BODY, so it runs with the loop open;
                     * t2 leaves the loop and resumes at this context. A loop
                     * no epsilon path re-enters opens nothing: it can never
                     * redirect (see eps_edge). */
                    cont_push(cl->ks, st->t2, ctx, -1, pid);
                    if (cl->lcyc[s]) ctx = lctx_intern(cl->ctxs, ctx, s);
                    s = st->t1;
                    continue;
                }
                /* Lazy: t1 is the EXIT and runs at this context; t2 is the
                 * body, so the deferred branch opens the loop when it
                 * RESUMES rather than now. That ordering is deliberate: a
                 * walk that never gets back to the body -- because the exit
                 * branch reached ACCEPT and pruning cut everything below it
                 * -- never mints the body's context at all. */
                cont_push(cl->ks, st->t2, ctx, cl->lcyc[s] ? s : -1, pid);
                s = st->t1;
                continue;
            case N_EOL:
                if (!cl->eol_ok) break;
                s = st->t1;
                continue;
            /* [M6.2 wave D] `\G`. One bit, no byte, no interaction with any
             * other assertion — the cheapest arm in this switch, which is
             * §4's whole point: pcrec's `<prefix>_search(s, n, startpos, ...)`
             * already takes the parameter PCRE2 threads through
             * `pcre2_match`'s `start_offset`, so "first matching position" is
             * a value the machine is handed rather than one it must derive. */
            case N_GSTART:
                if (!cl->gst_ok) break;
                s = st->t1;
                continue;
            /* [UCP] U2 A_CTX — `\b`, `\B`, every recognized one-character
             * lookaround and, since [DD-11.5], `(?m)^`/`(?m)$` (P2c) and
             * `^`/`\A`/`\z` (P2d): the node's row of the one truth table
             * (src/core/ctxfn.def) applied to each side's value. No
             * per-spelling arm, which is the point: the function is data. The
             * `(?m)` and subject rows read the ABSENT sides (`bot_ok`/`end_ok`,
             * through `sides_of`) where the retired multiline, N_BOT and N_END
             * kinds' arms read them by name; a subject row reads no set, so
             * its `cbit` is -1 and only its absent side decides. The
             * asymmetry the multiline arms carried — PCRE2's `(?m)^` does NOT hold after a newline
             * that ends the string (`(?m)^` on "a\n" matches at 0 only,
             * `(?m)$` at 1 and 2; U11b; PCRE2_ALT_CIRCUMFLEX is the option
             * that turns it on) — is MLINE_BOL's `in`/`absent` cell. */
            case N_CTX: {
                /* [DD-11.5] each side is three-valued (ctxfn.def): absent
                 * (2) ONLY where the row reads absent on that side, which no
                 * four-cell row does, so those compute today's bit exactly
                 * ([r4rc R1]: an ungated absent would read `out` for `\b` at
                 * the `pos == n` view under every atom and intern an endvar). */
                int k = cl->cbit[s];
                unsigned p = (cl->left_abs && ctxfn_reads_absent_prev(st->ctxfn))
                             ? 2u : (unsigned)ctx_bit(cl->left, k);
                unsigned q = (cl->right_abs && ctxfn_reads_absent_next(st->ctxfn))
                             ? 2u : (unsigned)ctx_bit(cl->right, k);
                if (!ctxfn_cell(st->ctxfn, p, q)) break;
                s = st->t1;
                continue;
            }
            /* [K50] "this position is a character boundary of the artifact's
             * encoding" — `(?m)$`'s shape (MLINE_EOL), with the encoding's
             * start set in place of the newline set. `end_ok` is the "or the
             * end of the subject" half: there is no byte at `n` to ask about,
             * and `n` is a boundary. */
            case N_CSTART:
                if (!cl->end_ok && ctx_bit(cl->right, cl->ns_bit)) break;
                s = st->t1;
                continue;
            /* [CHECKERS] U2b a checker row (checkers.md §3.4's N_CHK
             * table, by side): a CONSUMED checker is read from this
             * position's `gchk` (accepting XOR holds-if-out passes; else the
             * thread dies here); an UPCOMING one adds its obligation to the
             * path's payload, resolved at once. [CHECKERS] U7c a SPAN's
             * node, by its role, adds or judges the members of all its
             * owner's filters (`chks[c ..]`, consecutive). */
            case N_CHK: {
                DFA_INVARIANT(cl->cx, prod,
                              "a checker node (N_CHK) reached a closure with "
                              "no checker product (Nfa.nchk was not set)");
                const int c = st->chk;
                const PcrecChk *ce = &cl->nfa->chks[c];
                switch ((ChkSide)ce->side) {
                case CHK_CONSUMED: {
                    int q = gchk_get(cl->p->pr, c);
                    bool acc = chk_state(cl->p->pr, c, q, false) == CK_ACCEPTING;
                    if (acc == ((ChkPol)ce->pol == CHK_HOLDS_OUT)) break;
                    s = st->t1;
                    continue;
                }
                case CHK_UPCOMING:
                    pid = pay_edit(cl->p->pr, pid, cl->p->up_abs ? PE_START_END
                                                                 : PE_START, c, 1);
                    if (pid < 0) break;
                    s = st->t1;
                    continue;
                case CHK_SPAN: {
                    const int k = ce->owner->u.span->n;
                    const PayEdit at = (ChkRole)st->role != CHK_START ? PE_TEST
                                       : cl->p->up_abs ? PE_START_END : PE_START;
                    pid = pay_edit(cl->p->pr, pid, at, c, k);
                    if (pid < 0) break;
                    s = st->t1;
                    continue;
                }
                }
                break;
            }
            }
            break;   /* the path ends here */
        }

        /* Resume the highest-priority branch this walk deferred. */
        if (cl->ks->n == 0) { *walked += steps; return; }
        Cont k = cl->ks->v[--cl->ks->n];
        s = k.s;
        ctx = k.ctx;
        if (prod || mk) pid = k.pid;
        if (k.push >= 0) ctx = lctx_intern(cl->ctxs, ctx, k.push);
    }
}

/* The two neighbouring bytes' context ATOM VECTORS, in subject order, and
 * whether each side has no character at all, travelling as one value (see
 * Clo.left/right/left_abs/right_abs). */
typedef struct {
    uint32_t left, right;
    bool     left_abs, right_abs;
    bool     up_abs;   /* the machine's upcoming side, see Clo.up_abs */
} Sides;

/* Computes the epsilon closure of pre[0..npre) under class-view flags
 * (bot/eol/end/gst_ok, neighbouring-byte `sd`), writing the closed
 * N_CLASS/N_CSTART states into `out`/`*nout` and whether the closure accepts
 * into `*accept`; `prune` stops early once an accepting path is found. Resets
 * the closure's own scratch generations (marks_next x2, kept in lockstep --
 * see the comment above -- and memo_next) and the deferred-branch stack at
 * the top of every call. `prod` is clo_walk's compile-time constant (see
 * make_state's instances): a checker-free closure sets up no product scratch
 * and reads no payload. */
static inline __attribute__((always_inline))
void closure(Nfa *nfa, const int *pre, const int *prepay, int npre,
             bool eol_ok, bool end_ok, bool gst_ok, Sides sd,
             bool prune, AccAdmit adm, CloScratch *sc, VBuf *vb,
             int *nout, uint8_t *accept, int *first, int *adist,
             const bool prod, const bool marks)
{
    marks_next(&sc->seen);
    /* The two stamp arrays advance in LOCKSTEP, which is what lets one `gen`
     * serve both. The 2^32 wrap is safe by inspection and will stay that way:
     * marks_next clears on wrap, both are cleared together, and nothing
     * reaches 2^32 closures in a compile -- a closure runs once per (DFA
     * state x byte class) x2 against DFA caps of 32,000 states. The invariant
     * is checked rather than commented because a future third array added to
     * only one side is exactly how this would break (note §5 item 13). */
    marks_next(&sc->emit);
    DFA_INVARIANT(sc->cx, sc->seen.gen == sc->emit.gen,
                  "DFA closure's seen/emit stamp generations diverged "
                  "(the two scratch arrays fell out of lockstep)");
    memo_next(&sc->memo);
    sc->ks.n = 0;

    Clo cl = { sc->cx, nfa, &sc->ctxs, &sc->memo, &sc->ks,
               sc->seen.mark, sc->emit.mark, sc->seen.gen,
               vb->list, 0, 0, -1, eol_ok, end_ok, gst_ok,
               sd.left, sd.right, sd.left_abs, sd.right_abs,
               sc->cbit, sc->ns_bit, prune,
               sc->lcyc, NULL };
    /* [CHECKERS] U2b the product's inputs; a checker-free closure has
     * none and its walk reads none. */
    CloProd cp = { sc->pr, &sc->tmemo, &sc->temit, vb->pay, vb->cap,
                   -1, adm, sd.up_abs };
    if (prod) {
        memo_next(&sc->tmemo);
        memo_next(&sc->temit);
        cl.p = &cp;
    }
    CloMarks mk = { &sc->chains, vb, 0 };
    if (marks) vb->afrom = vb->achain = -1;
    for (int i = 0; i < npre; i++) {
        if (prune && cl.accept) break;
        int pid = prod && prepay ? prepay[i] : 0;
        if (marks) mk.place = i;
        /* where the upcoming side is absent (forward: the END view) a
         * pending obligation resolves as if its checker died (§3.4), before
         * the thread walks on */
        if (pid != 0 && sd.up_abs) pid = pay_end(sc->pr, pid);
        if (pid < 0) continue;
        clo_walk(&cl, pre[i], pid, &sc->walked, prod, marks ? &mk : NULL);
    }
    vb->list = cl.out;
    *nout = cl.nout;
    *accept = cl.accept;
    *first = cl.first;
    *adist = 0;
    if (prod) {
        vb->pay = cp.pay;
        vb->cap = cp.cap;
        *adist = cp.adist < 0 ? 0 : cp.adist;
    }
}


/* ---- state interning ---- */

/* [M6.2 wave B, one loop instead of two copies in wave C] EVERY class view
 * joins the key. Note this changes no state NUMBERING and therefore no
 * emitted byte on a machine without a class axis: a new state's index is
 * `d->n++`, i.e. insertion order, and the hash only picks which probe
 * sequence finds it. The per-view salt keeps the same list appearing in two
 * different views from cancelling. */
static uint32_t dhash(const DView *up, int natoms, int eolvar, int endvar,
                      int gchk, int phase)
{
    uint32_t h = fnv1a_32_init();
    for (int u = 0; u < natoms; u++) {
        for (int i = 0; i < up[u].nlist; i++)
            h = fnv1a_32_mix(h, (uint32_t)up[u].list[i]);
        if (up[u].pay)   /* [CHECKERS] U2b the payload column */
            for (int i = 0; i < up[u].nlist; i++)
                h = fnv1a_32_mix(h, (uint32_t)up[u].pay[i]);
        h = pcrec_dview_accept_hash(h, &up[u], u);
    }
    h = fnv1a_32_mix(h, (uint32_t)(eolvar + 2));
    h = fnv1a_32_mix(h, (uint32_t)(endvar + 2));
    if (gchk) h = fnv1a_32_mix(h, (uint32_t)gchk);
    if (phase) h = fnv1a_32_mix(h, 0x5e50u + (uint32_t)phase);   /* U2d */
    return h;
}

/* Inserts DFA state `idx` into the intern table at its dhash slot (open
 * addressing, linear probing). */
static void tab_insert(Dfa *d, int idx)
{
    uint32_t h = d->hash_collide ? 0u
               : dhash(d->st[idx].up, d->natoms, d->st[idx].eolvar,
                       d->st[idx].endvar, d->st[idx].gchk, d->st[idx].phase);
    size_t i = h & (d->tabcap - 1);
    while (d->tab[i] >= 0) i = (i + 1) & (d->tabcap - 1);
    d->tab[i] = idx;
}

/* Doubles the intern table (from 256), reinserting every existing state via
 * tab_insert; a malloc failure diagnoses through pcrec_ctx_nomem (the old
 * table is already freed and NULL, so cleanup double-frees nothing). */
static void tab_grow(Ctx *cx, Dfa *d)
{
    size_t newcap = d->tabcap ? d->tabcap * 2 : 256;
    free(d->tab);
    d->tab = malloc(newcap * sizeof(int));
    /* [M4.7b/K7] d->tab is already NULL here, so the Job's own cleanup frees
     * nothing twice; d->tabcap is stale but nothing reads it after a longjmp. */
    if (!d->tab) { d->tabcap = 0; pcrec_ctx_nomem(cx); }
    for (size_t i = 0; i < newcap; i++) d->tab[i] = -1;
    d->tabcap = newcap;
    for (int s = 0; s < d->n; s++) tab_insert(d, s);
}

/* [CHECKERS] U2b do two equal-length views carry the same payload
 * column? A NULL column is every thread's empty payload (id 0). */
static inline bool pay_same(const DView *a, const DView *b)
{
    if (!a->pay && !b->pay) return true;
    for (int i = 0; i < a->nlist; i++)
        if ((a->pay ? a->pay[i] : 0) != (b->pay ? b->pay[i] : 0)) return false;
    return true;
}

/* Are two class views the same closure? The accept VALUES are compared, not
 * their truth (D164 B3, endmark.md §R.3): on a tagged machine the value is
 * the distance set, and two views with different sets are different states.
 * Every untagged accept is 0/1, so there the value compare IS the truth
 * compare. */
static inline bool view_same(const DView *a, const DView *b)
{
    return a->nlist == b->nlist && pcrec_dview_accept_cmp(a, b) == 0 &&
           (a->nlist == 0 || a->list == b->list ||
            memcmp(a->list, b->list, (size_t)a->nlist * sizeof(int)) == 0) &&
           pay_same(a, b);
}

/* Intern a closed state (every view's list must already be a closure result).
 *
 * [M6.2 wave B] THE CLASS VIEWS ARE PART OF THE IDENTITY, not decoration hung
 * off it. That is what makes "the previous byte's class-axis context is part
 * of the state" true without a field to carry it: two pre-sets reached under
 * different contexts produce different closures wherever the context is live,
 * so they land here as different keys; where it is not live they produce the
 * same closures and MERGE, which is the whole reason §3.5's measured ratio is
 * 1.11x median rather than the theoretical 2x.
 *
 * [M6.2 wave C] The two hand-written view slots became a loop over the atoms,
 * and the sharing rule generalized with it: a view whose closure equals an
 * EARLIER view's shares that view's storage, so a machine with no class axis
 * still allocates exactly one list per state and charges K7's budget exactly
 * once, as it did before either wave. */
static int intern(Ctx *cx, Dfa *d, const DView *up, int eolvar, int endvar,
                  int gchk, int phase)
{
    if (d->tabcap == 0 || (size_t)d->n * 2 >= d->tabcap) tab_grow(cx, d);
    uint32_t h = d->hash_collide ? 0u   /* r162 CHECKS-2's test lever */
               : dhash(up, d->natoms, eolvar, endvar, gchk, phase);
    size_t i = h & (d->tabcap - 1);
    while (d->tab[i] >= 0) {
        DState *s = &d->st[d->tab[i]];
        if (s->eolvar == eolvar && s->endvar == endvar && s->gchk == gchk &&
            s->phase == phase) {
            int u = 0;
            while (u < d->natoms && view_same(&s->up[u], &up[u])) u++;
            if (u == d->natoms) return d->tab[i];
        }
        i = (i + 1) & (d->tabcap - 1);
    }

    /* [SEL-1] the state cap, through the one decline exit: an OPTIONAL
     * machine ([ENG-ABS]: its overflow is a SELECTION OUTCOME,
     * docs/design/dfa_engine/anchored_match_unwrapped.md §5.2) lands in its build's
     * decline frame and writes nothing; a mandatory one writes [SEL-1]'s
     * record (the retry decision, src/core/compile.c, reads it only under
     * `--engine=auto` with neither force flag) and refuses. */
    if (d->n >= d->maxstates)
        dfa_decline(cx, d, d->raisable ? DK_STATES_GOTO : DK_STATES,
                    (DeclineArg){ d->maxstates, 0, "states" });
    /* [CHECKERS] U3 step 3 site B: the new state's row of cells */
    look_cells_charge(cx, d->optional, pcrec_dfa_ncell(d));
    /* Which views need storage of their own, and which alias an earlier one.
     * Computed BEFORE anything is spent so the K7 charge below counts exactly
     * the lists this state will really own. */
    int owner[PCREC_MAX_CTX_ATOMS];
    for (int u = 0; u < d->natoms; u++) {
        owner[u] = u;
        for (int v = 0; v < u; v++)
            if (view_same(&up[v], &up[u])) { owner[u] = v; break; }
    }
    /* [M4.7b/K7] The PREDICTIVE half of the cap, charged per interned state
     * BEFORE its lists are copied. The state-count cap above bounds `d->n`;
     * the memory this construction actually spends is sum(nlist), and the two
     * come apart by a whole factor on exactly the shape K7 reports. See
     * PCREC_MAX_SUBSET_ELEMS.
     *
     * A view that is a SECOND list is charged too — K7's bound is on what the
     * construction spends, and a wave that multiplied the lists without
     * multiplying the charge would have widened the cap it never touched.
     * Zero extra on every machine with no class axis, where all three views
     * are one list. */
    long long charge = 0;
    for (int u = 0; u < d->natoms; u++)
        if (owner[u] == u) charge += up[u].pay ? 2LL * up[u].nlist
                                               : up[u].nlist;
    subset_charge(cx, d, charge);
    d->stored += charge;
    if (d->n == d->cap) {
        int ncap = d->cap ? d->cap * 2 : 64;
        /* [M4.7b/K7] realloc into a TEMPORARY: on failure d->st still points at
         * the live array the Job owns and job_cleanup will free it. */
        DState *nst = realloc(d->st, (size_t)ncap * sizeof(DState));
        if (!nst) pcrec_ctx_nomem(cx);
        d->st = nst;
        d->cap = ncap;
    }
    DState *s = &d->st[d->n];
    /* [OPT-5] ZERO THE STATE FIRST, and this line is a bug fix rather than
     * tidiness. `d->st` is REALLOC'd (this function's own growth above), so a
     * new state's storage is whatever the allocator last held — and every
     * field below is assigned, which is why that has never mattered. It
     * stopped being true the moment a field arrived that a state may
     * legitimately NOT have: `scan_span`/`scan_set`/`scan_next` are written
     * only by src/opt/scanedge.c, on the few states that carry a scan edge,
     * and garbage in `scan_span` reads as "this state has one" everywhere
     * else. MEASURED as a SEGFAULT in the pass's own remap on
     * `foo[a-z]{0,8}bar` before this line existed. Zeroing here makes "the
     * default is the absent case" true for this constructor the way it
     * already is for `src/opt/minimize.c`'s `calloc`'d rebuild — so the next
     * optional field costs nobody a second diagnosis. */
    memset(s, 0, sizeof *s);
    s->up = pcrec_arena_alloc(&cx->arena, (size_t)d->natoms * sizeof(DView));
    for (int u = 0; u < d->natoms; u++) {
        int n = up[u].nlist;
        s->up[u].nlist  = n;
        s->up[u].accept = up[u].accept;
        s->up[u].adist  = up[u].adist;
        s->up[u].edge   = up[u].edge;
        if (owner[u] != u) {
            s->up[u].list = s->up[owner[u]].list;
            s->up[u].pay  = s->up[owner[u]].pay;
        } else {
            s->up[u].list =
                pcrec_arena_alloc(&cx->arena, (size_t)(n ? n : 1) * sizeof(int));
            if (n) memcpy(s->up[u].list, up[u].list, (size_t)n * sizeof(int));
            if (up[u].pay) {   /* [CHECKERS] U2b the payload column */
                s->up[u].pay =
                    pcrec_arena_alloc(&cx->arena, (size_t)(n ? n : 1) * sizeof(int));
                if (n) memcpy(s->up[u].pay, up[u].pay, (size_t)n * sizeof(int));
            }
        }
    }
    s->eolvar = eolvar;
    s->endvar = endvar;
    s->gchk = gchk;
    s->phase = (uint8_t)phase;   /* [CHECKERS] U2d part of the key */
    /* [UCP] U3 an island machine's row carries one more cell per character
     * atom after its byte classes (`Dfa.island`). */
    const int ncell = pcrec_dfa_ncell(d);
    s->tr = pcrec_arena_alloc(&cx->arena, (size_t)ncell * sizeof(int));
    for (int c = 0; c < ncell; c++) s->tr[c] = -2; /* unfilled */
    if (d->org) s->org = pcrec_arena_alloc(&cx->arena, (size_t)ncell * sizeof(int));
    d->tab[i] = d->n;
    return d->n++;
}

/* Per-MACHINE facts, hoisted once by pcrec_build_dfa rather than recomputed
 * per state. `reverse` is the ONLY place in this file that knows a machine has
 * a direction, and it exists because `(?m)$` reads ONE of the two neighbouring
 * bytes where `\b` reads both symmetrically — see sides_of.
 *
 * `reverse` is passed in rather than derived from `prune`. The two coincide
 * today (D7: the reverse machine is the non-pruning one) and deriving one from
 * the other would be a coincidence load-bearing for correctness. */
struct Mach;
/* [CHECKERS] r154 CHECKER-FREE-COST one make_state instance (a build
 * kind's `make`, `build_kinds`): a build's choice of closure, declared once. */
typedef int MakeFn(Ctx *, Nfa *, Dfa *, const struct Mach *, const int *,
                   const int *, int, int, bool, bool, int, CloScratch *);

typedef struct Mach {
    bool prune;
    bool reverse;
    AccAdmit adm;             /* [CHECKERS] U2b how the walk meets ACCEPT
                                 ([FINDALL-NEXT]'s never-accepting start is
                                 ZERO_AFTER, or NO_NEW on a product build) */
    bool has_eol;             /* a `$` view must be computed */
    bool has_end;             /* a `pos == n`-only view must be computed */
    bool has_gst;             /* [wave D] a `\G` start family must be closed */
    bool edge;                /* [CHECKERS] r153 REV-EDGE the views carry the
                                 EDGE ACCEPT: reverse, an upcoming checker;
                                 U2d: the same fact gives the machine its
                                 RESOLVE phase (§3.9) */
    int  phase;               /* [CHECKERS] U2d the phase of the states this
                                 Mach makes (PCREC_PHASE_*; ADMIT but for the
                                 RESOLVE twin's successors) */
    int  present_bit;         /* the `present` row's list index, -1: no such row */
    int  natoms;              /* [UCP] U2 context atoms, each closed on its own */
    const uint32_t *atomvec;  /* each atom's membership vector */
    MakeFn *make;             /* r154 the make_state instance (its build kind's) */
} Mach;

/* Map a machine's (consumed, upcoming) context-atom pair onto the SUBJECT-
 * ORDER pair the closure reads. The forward machine consumes leftward-to-
 * rightward, so the byte it has consumed is at `pos - 1`; the reverse machine
 * consumes rightward-to-leftward, so the byte it has consumed is at `pos` and
 * the one it is about to consume is at `pos - 1`. That single swap is the
 * whole of direction in the subset construction.
 *
 * "No byte on this side" — start of subject forward, end of subject reverse —
 * arrives here as atom 0, the EMPTY vector: in no context set, which is
 * exactly the out-of-subject rule every reader wants (Clo.left/right).
 *
 * [DD-11.5] THE ABSENT SIDES are direction too ([r4 A1]): forward, the left
 * is absent at the start (`bot_ok`) and the right at the end (`end_ok`);
 * reverse, the right is absent at the end, and the walk's own flags know no
 * absent left: its left edge is its TERMINATION boundary, decided by the
 * emitter's boundary accept (assertions_design.md §3.8.3.1), never by a
 * closure. Only a row that reads absent prev can see the difference: such a
 * pattern takes ENG_ATTEMPT, which has no reverse machine, or its machines
 * have the `present` row (src/opt/scan_choice.c), whose bit answers for the
 * left side in both directions: absent is the atom without it. */
static Sides sides_of(const Mach *m, int cons_atom, int up_atom,
                      bool bot_ok, bool end_ok)
{
    int lft = m->reverse ? up_atom   : cons_atom;
    int rgt = m->reverse ? cons_atom : up_atom;
    Sides sd;
    sd.left  = m->atomvec[lft];
    sd.right = m->atomvec[rgt];
    sd.left_abs  = m->present_bit >= 0 ? !(sd.left >> m->present_bit & 1u)
                 : m->reverse ? false : bot_ok;
    sd.right_abs = end_ok;
    /* [CHECKERS] r153 REV-EDGE the UPCOMING side is the right forward and
     * the left reverse; reverse it is never absent at a closure position */
    sd.up_abs    = m->reverse ? false : sd.right_abs;
    return sd;
}

/* [CHECKERS] r153 REV-EDGE view `v`'s EDGE ACCEPT column (checkers.md
 * §3.4): the least distance over its certain accept and every TENTATIVE
 * accept entry (an `N_ACCEPT` thread with pending obligations) whose
 * payload survives `pay_end`, the resolution "as if every checker died";
 * encoded 0 when that is the view's own (`accept`, `adist`), else 1 + the
 * distance. Read from the entries, not by another closure: the resolution
 * is per obligation and order-free, the reverse closure prunes nothing,
 * and no other entry can accept without another byte. */
static int view_edge(Prod *pr, const Nfa *nfa, const DView *v)
{
    int best = v->accept ? v->adist : -1;
    for (int i = 0; v->pay && i < v->nlist; i++) {
        if (nfa->st[v->list[i]].k != N_ACCEPT || v->pay[i] == 0) continue;
        int p = pay_end(pr, v->pay[i]);
        if (p < 0) continue;
        int dist = pay_dist(pr, p);
        if (best < 0 || dist < best) best = dist;
    }
    if (best < 0 || (v->accept && best == v->adist)) return 0;
    return best + 1;
}

/* [ENG-TDFA] adds a cell to the origin record under construction. */
static void org_put(CloScratch *sc, int *n, int cell)
{
    if (*n == sc->reccap) {
        const int ncap = sc->reccap ? sc->reccap * 2 : 256;
        sc->recbuf = arena_regrow(&sc->cx->arena, sc->recbuf,
                                  (size_t)sc->reccap * sizeof(int),
                                  (size_t)ncap * sizeof(int));
        sc->reccap = ncap;
    }
    sc->recbuf[(*n)++] = cell;
}

/* [ENG-TDFA] adds a view's origins: its entries' (where `entries`: a view
 * nothing steps from has none to tell), then its accept's. A retry's start
 * drops the accept, so the origin its closure saw is dropped here. */
static void org_view(CloScratch *sc, int *n, const VBuf *vb, const DView *v,
                     bool entries)
{
    for (int i = 0; entries && i < v->nlist; i++) {
        org_put(sc, n, vb->from[i]);
        org_put(sc, n, vb->chain[i]);
    }
    org_put(sc, n, v->accept ? vb->afrom : -1);
    org_put(sc, n, v->accept ? vb->achain : -1);
}

/* Build (and intern) the DFA state for pre-closure set `pre`; -1 = dead.
 *
 * THREE POSITION VIEWS SINCE [M6.2] WAVE A, and the canonicalization rule
 * below is the whole of it (assertions_design.md §3.3, as CORRECTED by R30
 * E3 — the first draft got this wrong by one sentence and the correction is
 * the reason tests/codegen/run_endvar_identity.sh exists):
 *
 *     base = closure(eol_ok=F, end_ok=F)   the interior view
 *     eolv = closure(eol_ok=T, end_ok=F)   where `$`/`\Z` pass
 *     endv = closure(eol_ok=T, end_ok=T)   where `\z` passes too (pos == n)
 *
 *     eolvar = interned iff eolv != base   ; -1 means "same as base"
 *     endvar = interned iff endv != eolv   ; -1 means "SAME AS THE EOL VIEW"
 *
 * `endvar` is canonicalized against the EOL VIEW, not against the base, and
 * that is the load-bearing line. Compare it against the base instead and
 * every eol-differing state of every `$`-bearing pattern interns a live
 * endvar identical in content to its eolvar — so a `\z`-free pattern's tables
 * change, its artifact stops being byte-identical to the pre-wave one, and
 * the zero-regression property this convention buys is gone.
 *
 * WITH THE RULE AS WRITTEN THE PROPERTY HOLDS BY CONSTRUCTION, not by a flag:
 * a pattern with no `\z` has no SUBJECT_END row, so `end_ok` gates nothing, so
 * `endv == eolv` at every state, so `endvar` is -1 everywhere, so
 * `dfa_has_endvar` is false and the emitter emits today's text. No `has_z`
 * conditional is needed anywhere.
 *
 * TIMES THE CLASS AXIS ([M6.2] wave B, three-valued since wave C): each of
 * those position views is closed once per LIVE class-axis context, so the
 * worst case is nine closures, and a machine with none of these has one. The
 * guards are what make that true and each is PROVABLE rather than prudent:
 *
 *  - `has_eol` off: `eol_ok` gates nothing (no N_EOL), so the second
 *    position view equals the first at every pre-set (K193: it was half of
 *    every closure walked);
 *  - `has_end` off: `end_ok` gates nothing (no absent-next row), so the
 *    third position view equals the second at every pre-set, element for
 *    element. Running it anyway costs a third of the subset construction's
 *    closure work on every pattern in the corpus, which is what
 *    tests/resource/'s CPU budget caught on `[a-z]{0,30000}` (57.6 s against
 *    a 45 s cap) the first time this landed without the guard.
 *  - one closure per context ATOM, and a machine has only the atoms its
 *    context list realizes ([UCP] U2): with no context set at all there is
 *    exactly one atom and the class axis costs nothing — no closure, no arena
 *    and no `subset_elems` — which is the whole content of the byte-identity
 *    claim tests/codegen/run_wordctx_identity.sh gates.
 *
 * [CHECKERS] r154 CHECKER-FREE-COST `prod` is a compile-time constant:
 * the body is instantiated per build kind (`build_kinds`' `make`) and the
 * build declares its instance once (`Mach.make`), so a checker-free closure
 * walk runs with no product test; the transition loop's step is the kind's
 * too (`step`), so no per-transition product test either (r155 COST-2). */
static inline __attribute__((always_inline))
int make_state_t(Ctx *cx, Nfa *nfa, Dfa *d, const Mach *m,
                 const int *pre, const int *prepay, int npre, int gchk,
                 bool bot_ok, bool gst_ok, int cons_atom, CloScratch *sc,
                 const bool prod, const bool marks)
{
    enum { V_BASE = 0, V_EOL = 1, V_END = 2, V_N = 3 };
    DView vw[V_N][PCREC_MAX_CTX_ATOMS];
    if (marks) sc->rec = 0;   /* the dead state's */
    /* [CHECKERS] r161 COMPLEXITY-2 the closures below read `gchk` per N_CHK */
    if (prod) gchk_expand(sc->pr, gchk);

    for (int v = 0; v < V_N; v++) {
        for (int u = 0; u < m->natoms; u++) {
            if ((v == V_END && !m->has_end) || (v == V_EOL && !m->has_eol)) {
                vw[v][u] = vw[v - 1][u];
                continue;
            }
            uint8_t acc;
            int nout, first, ad;
            VBuf *vb = &sc->vb[v * m->natoms + u];
            /* end_ok implies eol_ok — the Clo.end_ok invariant. `gst_ok` is
             * orthogonal to the position views and rides through unchanged:
             * `\G` and `\z` can both hold at once (an empty subject searched
             * from 0), so it is a caller's parameter and not a fourth view. */
            closure(nfa, pre, prepay, npre, v >= V_EOL, v >= V_END,
                    gst_ok, sides_of(m, cons_atom, u, bot_ok, v >= V_END),
                    m->prune, m->adm, sc, vb, &nout, &acc, &first, &ad, prod,
                    marks);
            vw[v][u].list   = vb->list;
            vw[v][u].pay    = vb->pay;
            vw[v][u].nlist  = nout;
            vw[v][u].accept = acc_admit[m->adm].zero_after ? 0 : acc;
            vw[v][u].adist  = acc_admit[m->adm].zero_after ? 0 : ad;
            vw[v][u].edge   = prod && m->edge && u == UPC_PLAIN
                              ? view_edge(sc->pr, nfa, &vw[v][u]) : 0;
            /* D164 B3 `mark_prio`'s probe (endmark.md §R.1.4): at a pre-set's
             * END closure (`pos == n`, no byte to the right) holding two or
             * more distances, the one priority reaches first. */
            if (d->prio_probe && v == V_END && u == UPC_PLAIN && (acc & (acc - 1)))
                d->prio_seen |= (uint8_t)(1u << first);
        }
    }

    bool live = false;
    for (int v = 0; v < V_N && !live; v++)
        for (int u = 0; u < m->natoms && !live; u++)
            live = vw[v][u].accept || vw[v][u].nlist > 0;
    if (!live) return -1;
    /* [CHECKERS] U2c-3 the key holds the PROJECTED tuple (checkers.md §3.2
     * item 4): the closures above read the unprojected one */
    if (prod) gchk = gchk_project(sc->pr, gchk, &vw[0][0], V_N, m->natoms);

    /* A position view differs when ANY of its class-axis closures differs —
     * the §3.6.2 composition read as an interning rule. Comparing only the
     * UPC_PLAIN half would merge a state whose `$` view differs from its base
     * view solely in what a word byte (or a newline) may then do, and the
     * merge would be silent. */
    int eolvar = -1, endvar = -1;
    {
        int u = 0;
        while (u < m->natoms && view_same(&vw[V_BASE][u], &vw[V_EOL][u])) u++;
        if (u < m->natoms) eolvar = intern(cx, d, vw[V_EOL], -1, -1, gchk, m->phase);
    }
#ifndef PCREC_NO_ENDVAR
    {
        int u = 0;
        while (u < m->natoms && view_same(&vw[V_EOL][u], &vw[V_END][u])) u++;
        if (u < m->natoms) endvar = intern(cx, d, vw[V_END], -1, -1, gchk, m->phase);
    }
#endif

    const int s = intern(cx, d, vw[V_BASE], eolvar, endvar, gchk, m->phase);
    if (marks) {
        /* the views a finish reads (PcrecOrigins), each from the buffer of the
         * closure that made it: a position view not closed is the one before */
        const int a = d->natoms, nl = d->catom[d->org->nlcls];
        const int eol = m->has_eol ? V_EOL : V_BASE, end = m->has_end ? V_END : eol;
        int n = 0;
        org_put(sc, &n, s);
        for (int u = 0; u < a; u++)
            org_view(sc, &n, &sc->vb[V_BASE * a + u], &vw[V_BASE][u], true);
        org_view(sc, &n, &sc->vb[eol * a + nl], &vw[V_EOL][nl], true);
        org_view(sc, &n, &sc->vb[end * a + UPC_PLAIN], &vw[V_END][UPC_PLAIN], false);
        sc->rec = idtab_intern(&sc->recs, sc->recbuf, n);
    }
    return s;
}

/* A checker-free build's states: today's closure, no product arm. */
static int make_state_plain(Ctx *cx, Nfa *nfa, Dfa *d, const Mach *m,
                            const int *pre, const int *prepay, int npre,
                            int gchk, bool bot_ok, bool gst_ok, int cons_atom,
                            CloScratch *sc)
{
    return make_state_t(cx, nfa, d, m, pre, prepay, npre, gchk, bot_ok,
                        gst_ok, cons_atom, sc, false, false);
}

/* [ENG-TDFA] A finish's states: a checker-free build's, with the origin
 * record of each in `sc->rec`. */
static int make_state_marks(Ctx *cx, Nfa *nfa, Dfa *d, const Mach *m,
                            const int *pre, const int *prepay, int npre,
                            int gchk, bool bot_ok, bool gst_ok, int cons_atom,
                            CloScratch *sc)
{
    return make_state_t(cx, nfa, d, m, pre, prepay, npre, gchk, bot_ok,
                        gst_ok, cons_atom, sc, false, true);
}

/* A checker product's states: payloads, tentative accepts, `N_CHK` rows.
 * Its build kind's row is the only one naming it, and that row applies only
 * where the build opened a product (`build_kinds`); a build reaching it
 * without one is diagnosed here rather than dereferencing NULL (r155 COST-4). */
static int make_state_prod(Ctx *cx, Nfa *nfa, Dfa *d, const Mach *m,
                           const int *pre, const int *prepay, int npre,
                           int gchk, bool bot_ok, bool gst_ok, int cons_atom,
                           CloScratch *sc)
{
    DFA_INVARIANT(cx, sc->pr != NULL,
                  "a product build kind reached a build that opened no "
                  "checker product");
    return make_state_t(cx, nfa, d, m, pre, prepay, npre, gchk, bot_ok,
                        gst_ok, cons_atom, sc, true, false);
}

/* K271 THE WORK OF A BUILD, in closure steps: the NFA states the closures
 * visited, an eighth for each thread a transition stepped, nine for each
 * transition (its class context, its pre-set's key, the state it finds or
 * makes). The weights are counted instructions, 58 a visit, 7.7 a thread and
 * 537 a transition: over 140 patterns that gave up, 0.3 to 80 G instructions
 * each, the sum is within 20% of the whole attempt's cost, but for one at 31%
 * (docs/dev/lanes/k271_report.md). */
enum { WORK_THREADS = 8, WORK_TRANSITION = 9 };
static inline long long build_work(const CloScratch *sc)
{
    return sc->walked + sc->stepped / WORK_THREADS + sc->filled * WORK_TRANSITION;
}

/* K271 the most work one machine over `nfa` may cost, LLONG_MAX for no bound.
 * The state and element caps count what is STORED, and a closure over a wide
 * class under a count visits hundreds of NFA states for each one it stores:
 * a machine that ends at a cap can have cost many times the compile that then
 * ships.
 *
 * Asked only of the machines of a one-pass search (`NfaLower.present`), an
 * optional move whose loss a whole compile without it answers, and only where
 * that compile has the VM to go to: `--engine=dfa`, `-fprefilter` and a
 * program with an `&` ask for the machine itself and pay the ordinary caps,
 * as with PCREC_MAX_AUTO_DFA_ELEMS. */
static long long work_cap(Ctx *cx, const Nfa *nfa)
{
    if (!nfa->lower.present || cx->span ||
        cx->opt->engine != PCREC_ENGINE_AUTO ||
        pcrec_opt_has(cx->opt, PCREC_FORCE_PREFILTER))
        return LLONG_MAX;
    return pcrec_limit_count(cx, PCREC_LIMIT_ID(PCREC_MAX_ONE_PASS_WORK));
}

/* Build (and intern) the DFA state for pre-closure set `pre` through the
 * build's declared instance (its build kind's `make`); -1 = dead. */
static int make_state(Ctx *cx, Nfa *nfa, Dfa *d, const Mach *m,
                      const int *pre, const int *prepay, int npre, int gchk,
                      bool bot_ok, bool gst_ok, int cons_atom, CloScratch *sc)
{
    return m->make(cx, nfa, d, m, pre, prepay, npre, gchk, bot_ok, gst_ok,
                   cons_atom, sc);
}

/* The DFA state a TRANSITION enters: `make_state` for pre-set `pre` (with
 * payloads `prepay` or NULL), consumed-side tuple `gchk` and consumed atom
 * `cons_atom`, asked once per distinct pre-set (K193, `StepMemo`); -1 = dead.
 *
 * Exact because `make_state` is a function of the tuple below: every other
 * input is the same at each transition of one build (`bot_ok`/`gst_ok`
 * false) or follows from the phase (the Mach). A repeated call would intern
 * nothing, so skipping it moves no state number. [ENG-TDFA] A finish asks for
 * the step's origins too (`sc->rec`). They are a function of the same tuple,
 * because they name places in `pre`, so there the memo keeps the record and
 * the record names the state. START states do not come
 * here: their flags and their Mach differ. */
static int step_target(Ctx *cx, Nfa *nfa, Dfa *d, const Mach *m,
                       const int *pre, const int *prepay, int npre, int gchk,
                       int cons_atom, CloScratch *sc)
{
    enum { K_PHASE, K_ATOM, K_NPRE, K_GCHK, K_HDR };
    StepMemo *sm = &sc->steps;
    /* A step's checker tuple is PENDING: `gchk` is then one sentinel for all
     * of them, and the tuple is the product's `pend` pairs. The key holds the
     * pairs. Two cells are there by construction and no test can miss them:
     * `gchk` is one value for a whole build here, and `npre` only separates
     * tuples of equal length that split differently into threads and pairs. */
    const int npend = gchk == GCHK_PENDING ? sc->pr->npend : 0;
    const int len = K_HDR + (prepay ? 2 : 1) * npre + npend;
    if (len > sm->keycap) {
        sm->keycap = len > 2 * sm->keycap ? len : 2 * sm->keycap;
        sm->key = pcrec_arena_alloc(&cx->arena, (size_t)sm->keycap * sizeof(int));
    }
    int *key = sm->key;
    key[K_PHASE] = m->phase;
    key[K_ATOM] = cons_atom;
    key[K_NPRE] = npre;
    key[K_GCHK] = gchk;
    if (npre) memcpy(key + K_HDR, pre, (size_t)npre * sizeof(int));
    if (npre && prepay)
        memcpy(key + K_HDR + npre, prepay, (size_t)npre * sizeof(int));
    if (npend)
        memcpy(key + len - npend, sc->pr->pend, (size_t)npend * sizeof(int));
    const int *hit = len <= sm->longest ? idmap_get(&sm->kept, key, len) : NULL;
    if (hit) {
        if (!d->org) return *hit;
        sc->rec = *hit;
        return *idtab_at(&sc->recs, *hit);   /* a record begins with its state */
    }
    const int tgt = make_state(cx, nfa, d, m, pre, prepay, npre, gchk, false,
                               false, cons_atom, sc);
    if (idmap_room(&sm->kept, len, machine_held(d, sc->pr))) {
        idmap_put(&sm->kept, key, len, d->org ? sc->rec : tgt);
        if (len > sm->longest) sm->longest = len;
    }
    return tgt;
}

/* [CHECKERS] U2d THE RESOLVE TWIN of ADMIT state `si` (checkers.md §3.9,
 * "The switch keeps the TENTATIVE entries only"): the RESOLVE state whose
 * entries are `si`'s tentative accepts, view by view (its `N_ACCEPT`
 * entries: a product walk emits an `N_ACCEPT` thread only when an
 * obligation is pending, a certain accept leaving no entry), with the EDGE
 * ACCEPT read on them and the tuple projected against them; -1 (the dead
 * state, which IS the STOP) when no view keeps an entry. Exact BY THE
 * PROJECTION (r162 CHECKS-4): only tentative `N_ACCEPT` entries are kept,
 * so no thread that could start a NEW match below `search_from` survives
 * the switch; every RESOLVE state descends from such a twin, its entries
 * age (`dist > 0`) at the first step and read the carried rule, so
 * `rm->adm` (NO_NEW) is never consulted for a dist-0 thread: it is the
 * stated admission and a defence for any future keep-more twin, not what
 * makes this exact. The EDGE ACCEPT read here (and its liveness term) has
 * no reader yet (r162 CHECKS-3): the driver records at `search_from` on
 * the ADMIT state and steps from the twin at once, so the twin's own view
 * values only key it; its reader is U2e's emitted reverse loop if it
 * records on the twin (checkers.md §3.9, EDGE-EMIT), and its witness lands
 * with U2e. Not a re-closure: an `N_ACCEPT` entry walks nowhere. The
 * filtered views are built in the closure buffers of the BASE position
 * view (`sc->vb[u]`), free between closures, grown (charged first) when a
 * source view is longer. Reads `d->st[si]` before interning, which may move
 * `d->st`. */
static int twin_of(Ctx *cx, const Nfa *nfa, Dfa *d, const Mach *rm, int si,
                   CloScratch *sc)
{
    DView tv[PCREC_MAX_CTX_ATOMS];
    bool live = false;
    for (int u = 0; u < rm->natoms; u++) {
        const DView *o = &d->st[si].up[u];
        VBuf *vb = &sc->vb[u];
        if (o->nlist > vb->cap) {
            subset_charge(cx, d, 2LL * (o->nlist - vb->cap));   /* list + column */
            vb->list = arena_regrow(&cx->arena, vb->list, (size_t)vb->cap * sizeof(int),
                                    (size_t)o->nlist * sizeof(int));
            vb->pay = arena_regrow(&cx->arena, vb->pay, (size_t)vb->cap * sizeof(int),
                                   (size_t)o->nlist * sizeof(int));
            vb->cap = o->nlist;
        }
        int k = 0;
        for (int i = 0; i < o->nlist; i++)
            if (nfa->st[o->list[i]].k == N_ACCEPT) {
                vb->list[k] = o->list[i];
                vb->pay[k] = o->pay[i];
                k++;
            }
        tv[u] = (DView){ .list = vb->list, .pay = vb->pay, .nlist = k };
        tv[u].edge = rm->edge && u == UPC_PLAIN ? view_edge(sc->pr, nfa, &tv[u]) : 0;
        live |= k > 0 || tv[u].edge != 0;
    }
    if (!live) return -1;
    int g = gchk_project(sc->pr, d->st[si].gchk, tv, 1, rm->natoms);
    return intern(cx, d, tv, -1, -1, g, PCREC_PHASE_RESOLVE);
}

/* [UCP] U3 state `si`'s character cells (ucp_design.md §3.3). Each
 * character atom is a symbol exactly as a byte class is: the source closure
 * is the one its context atom selects, the threads that consume it advance,
 * and the target is closed under that context one position later —
 * make_state's own construction, over atoms. The non-ASCII byte cell
 * `tr[isl_na]` is never stepped: the walk decodes every byte >= 0x80, so it
 * is DEAD. Classifying it per state (T5's DEAD/SELF/entry row, which would
 * let a state step a character's bytes through itself) is the T5 fast
 * path's, a listed follow-up with no reader yet (D77; review r4 ucpu3
 * EMIT-3). */
static void island_cells(Ctx *cx, Nfa *nfa, Dfa *d, const Mach *m, int si,
                         const int8_t *wsi, int *pre, CloScratch *sc)
{
    for (int a = 0; a < d->nchr; a++) {
        if (d->st[si].tr[d->ncls + a] != -2) continue;
        int cu = d->chrctx[a];
        const int *src = d->st[si].up[cu].list;
        int nsrc = d->st[si].up[cu].nlist, npre = 0;
        for (int j = 0; j < nsrc; j++) {
            int ns = src[j];
            if (isl_consumes(d, &nfa->st[ns], wsi[ns], a))
                pre[npre++] = nfa->st[ns].t1;
        }
        int tgt = step_target(cx, nfa, d, m, pre, NULL, npre, 0, cu, sc);
        d->st[si].tr[d->ncls + a] = tgt;
    }
    d->st[si].tr[d->isl_na] = PCREC_DFA_DEAD;
}

/* [CHECKERS] U2b the pre-set of a product step on byte `b` from view
 * `src`, into `*pre`/`*prepay` (grown to `*cap`, arena): a consuming thread
 * that admits `b` moves to its successor, a TENTATIVE accept (an
 * `N_ACCEPT` entry) stays and ages, each with its payload stepped; a thread
 * whose payload dies is dropped. Returns the count. */
static int prod_pre(Arena *ar, Prod *pr, const DView *src, unsigned b,
                    int **pre, int **prepay, int *cap)
{
    if (src->nlist > *cap) {
        *pre = arena_regrow(ar, *pre, (size_t)*cap * sizeof(int),
                            (size_t)src->nlist * sizeof(int));
        *prepay = arena_regrow(ar, *prepay, (size_t)*cap * sizeof(int),
                               (size_t)src->nlist * sizeof(int));
        *cap = src->nlist;
    }
    int n = 0;
    for (int j = 0; j < src->nlist; j++) {
        int ns = src->list[j];
        int pid = src->pay ? src->pay[j] : 0;
        const NState *st = &pr->nfa->st[ns];
        int tgt, np;
        if (st->k == N_ACCEPT) {
            tgt = ns;
            np = pay_step(pr, pid, b, true);
        } else {
            if (!cls_has(st->cls, b)) continue;
            tgt = st->t1;
            np = pay_step(pr, pid, b, false);
        }
        if (np < 0) continue;
        (*pre)[n] = tgt;
        (*prepay)[n] = np;
        n++;
    }
    return n;
}

/* A transition's pre-set under construction: the NFA states a byte reaches
 * and, on a product build, each one's payload (`prepay`, NULL otherwise),
 * both grown to `cap` from the build's arena. */
typedef struct {
    int *pre, *prepay;
    int  cap;
} PreSet;

/* The pre-set of state `st`'s step on byte `b` from its view `cu` into `ps`,
 * with the target's consumed-side checker tuple in `*gchk`; returns the
 * count. One per build kind (`BuildKind.step`). */
typedef int StepFn(Ctx *cx, const Nfa *nfa, CloScratch *sc, const DState *st,
                   int cu, unsigned b, PreSet *ps, int *gchk);

/* A checker-free step: every thread whose class admits `b` moves to its
 * successor; no payload, tuple 0. */
static int step_plain(Ctx *cx, const Nfa *nfa, CloScratch *sc,
                      const DState *st, int cu, unsigned b, PreSet *ps,
                      int *gchk)
{
    (void)cx; (void)sc;
    const int *src = st->up[cu].list;
    int nsrc = st->up[cu].nlist, npre = 0;
    for (int j = 0; j < nsrc; j++) {
        int ns = src[j];
        if (cls_has(nfa->st[ns].cls, b)) ps->pre[npre++] = nfa->st[ns].t1;
    }
    *gchk = 0;
    return npre;
}

/* [CHECKERS] U2b a product step (§3.4's transition): every thread's
 * payload steps with it, a tentative accept ages in place, and the
 * consumed-side tuple steps (first, as the budget charges it). */
static int step_prod(Ctx *cx, const Nfa *nfa, CloScratch *sc,
                     const DState *st, int cu, unsigned b, PreSet *ps,
                     int *gchk)
{
    (void)nfa;
    *gchk = gchk_step(sc->pr, st->gchk, b);
    return prod_pre(&cx->arena, sc->pr, &st->up[cu], b, &ps->pre, &ps->prepay,
                    &ps->cap);
}

/* [CHECKERS] r155 COST-4 THE BUILD KINDS: what a build's checker product
 * (or its absence) decides, declared once and selected once at
 * `pcrec_build_dfa`'s entry, so no reader below asks `sc.pr` again.
 *
 *   make      the make_state instance (r154 CHECKER-FREE-COST: the closure
 *             compiled per kind, its product arms dead in `plain`)
 *   step      a transition's pre-set (`StepFn`)
 *   notempty  the notempty root's accept admission (checkers.md §3.9's
 *             sibling paragraph, r133 SEEDS-1): zero-after on the
 *             checker-free build (its shipped bytes), NO_NEW on every
 *             product build (Part 8's row, fired at U2d: one rule, the
 *             upcoming build's tentatives the case that needs it,
 *             r153 NONEMPTY-KEY)
 *   edge      a REVERSE machine's views carry the EDGE ACCEPT (r153 REV-EDGE:
 *             an upcoming checker), and (U2d) the machine its RESOLVE phase
 *             and switch (§3.9): one fact, the reverse upcoming side
 *   payloads  the closure buffers and the pre-set carry a payload column
 *
 * First-match (`PCREC_FIRST_ROW`); the last row is the fallback. `marks`
 * comes first and never meets a product: a finish whose NFA has a checker is
 * declined before its build (src/opt/mark_finish.c). A new
 * product hook (U2c's priming, the projection) is a column here. */
typedef struct {
    const char *name;
    bool      (*applies)(const Nfa *nfa, const Prod *pr);
    MakeFn     *make;
    StepFn     *step;
    AccAdmit    notempty;
    bool        edge;
    bool        payloads;
} BuildKind;

/* No checker product was opened. */
static bool bk_checker_free(const Nfa *nfa, const Prod *pr) { (void)nfa; return pr == NULL; }
/* Some checker is UPCOMING-side (`pr` is open: the row above declined). */
static bool bk_upcoming(const Nfa *nfa, const Prod *pr) { (void)nfa; return pr->upcoming; }
/* [ENG-TDFA] A finish's NFA: its lowering kept the moving groups' marks. */
static bool bk_marks(const Nfa *nfa, const Prod *pr) { (void)pr; return nfa->lower.marks != NULL; }

static const BuildKind build_kinds[] = {
    { "marks",            bk_marks,        make_state_marks, step_plain,
      ACC_ZERO_AFTER, false, false },
    { "checker-free",     bk_checker_free, make_state_plain, step_plain,
      ACC_ZERO_AFTER, false, false },
    { "product-upcoming", bk_upcoming,     make_state_prod,  step_prod,
      ACC_NO_NEW,     true,  true  },
    { "product-consumed", NULL,            make_state_prod,  step_prod,
      ACC_NO_NEW,     false, true  },   /* fallback: consumed sides and spans only */
};

/* K174 (1) `dist_accepts` as a RUN fact: true when some accepting VIEW a scan
 * can read carries `adist != 0`. A plain reachability over `tr` is not
 * enough: a position view is entered only at its position (the EOL view at
 * n-1 before a final newline, the END view at n), so a state reached only as
 * an EOL view steps forward only on the newline and an END view never steps
 * forward (`ab(?=cd)$|abcd`: its one nonzero-distance accept sits behind an
 * EOL view's `c` edge, dead in every run). Reverse, the walk starts in the
 * END view at n, steps FROM each position's view (an EOL view on any byte)
 * and may take the RESOLVE twin at `search_from` before its step; the
 * starts are `s0`, `s1g[]` and the LIVE start-index column cells only (K178
 * `seed_cells_live`: for `dist_accepts`, the never-match fact and
 * `pcrec_dfa_edge_views` alike). The modes mirror the emitter's
 * three-way view rule (tests/core/product_check.c `view_at`, its control).
 * An over-approximation of the runs only in byte order (any class after any
 * class), never in the view rule. */
enum { DR_BASE, DR_EOLP, DR_ENDP, DR_N };
static int dr_eolview(const Dfa *d, int s) { return d->st[s].eolvar >= 0 ? d->st[s].eolvar : s; }
static int dr_endview(const Dfa *d, int s) { return d->st[s].endvar >= 0 ? d->st[s].endvar : dr_eolview(d, s); }

/* What the walk below reports a hit on: a READ of view `v` under atom `u`.
 * Three rows, one walk (K178, K261): `dist_accepts` asks for a nonzero-distance
 * accept, the never-match proof for any accept at all, the tie fact for one
 * at two mark distances. */
typedef bool DrRead(const Dfa *d, int v, int u);

/* True when view `v` read under atom `u` accepts at a nonzero distance. */
static bool dr_dist_read(const Dfa *d, int v, int u)
{
    return d->st[v].up[u].accept && d->st[v].up[u].adist != 0;
}

/* True when view `v` read under atom `u` has any accept output (the shared
 * accept helper, minimization's filter's own: internal.h r155 ACCEPT-2). */
static bool dr_accept_read(const Dfa *d, int v, int u)
{
    return pcrec_dview_accepts(&d->st[v].up[u]);
}

/* True when view `v` read under atom `u` accepts at two or more mark
 * distances: a TIE of the `rev-end` walk (D164 B3, endmark.md §R.1.2). */
static bool dr_tie_read(const Dfa *d, int v, int u)
{
    const unsigned a = d->st[v].up[u].accept;
    return (a & (a - 1)) != 0;
}

/* Pushes state `s` in mode `m` unless dead or already seen. */
static void dr_push(uint8_t *seen, int *stk, int *top, int s, int m)
{
    if (s < 0 || seen[(size_t)s * DR_N + (size_t)m]) return;
    seen[(size_t)s * DR_N + (size_t)m] = 1;
    stk[(*top)++] = s * DR_N + m;
}

/* The reads of view `v` by `rd`: every atom a byte beside it can carry, plus
 * atom 0 (no byte: the subject's edge on the read side), plus [CHECKERS]
 * U2e-2 (d) the EDGE ACCEPT the walk's termination at subject position 0
 * records (the emitter's edge table is a `dist` cell, `1 + edge`; an any-
 * accept read sees it as `up[UPC_PLAIN]`'s edge member). Reverse only: the
 * forward edge column is 0. */
static bool dr_reads(const Dfa *d, int v, DrRead *rd)
{
    if (rd(d, v, 0) || pcrec_dfa_view_edge(d, v, UPC_PLAIN) > 0) return true;
    for (int c = 0; c < d->ncls; c++)
        if (rd(d, v, d->catom[c])) return true;
    return false;
}

/* [K178] The start-index column cells a run can START in: a mask over
 * `seedcol` (`nprime * natoms` bytes, 1 = selectable), NULL where every cell
 * is (no column, or no priming table given). A scan reads cell (row, u) when
 * the priming walk over the bytes before it ended in `row` and the context
 * byte (that walk's LAST step, src/gen/emit_dfa.c `seed_emit_primed`) has
 * atom `u`, so a row is selected only together with the atom of a byte that
 * steps INTO it: (`pt->tr[r', b]`, atom of b) over every row r' and byte b.
 * The builder fills the whole cross product, whose other cells pair "the
 * last byte was b" with "the last byte is not b" (`(?<=ab)(?<!b)c`): their
 * seeds start no run. Row 0 stays whole: the one-row `seeded` form and the
 * reseeds read it as `s1u[]` at any context byte. An over-approximation of
 * the runs (every row r' asked, reachable or not), never an under-.
 *
 * Why the row-0 clause stays (r184 V1): it is the safe floor, not a measured
 * need. It makes `before == 0` (the loop below adds nothing) read as "row 0
 * whole", and covers a reseed reading row 0 at the atom of a match's last
 * byte. With `before != 0` the loop already marks every atom a byte steps
 * into row 0 with, and dropping the clause was byte-identical on 462 + 1,080
 * (r184 plant V1) + 55 (lane k178fix2: 35 lookbehind / \b / ^ / $ shapes,
 * default and --harness=product --engine=dfa) compiles: a NOTED equivalent
 * mutant, no witness. An under-approximation here is the dangerous direction
 * (a live start called dead is a wrong static nomatch), so it is kept. */
static const uint8_t *seed_cells_live(Ctx *cx, Scope *sc, const Dfa *d,
                                      const PcrecPrime *pt)
{
    if (!d->seedcol || !pt) return NULL;
    DFA_INVARIANT(cx, pt->nrows == d->nprime,
                  "a start-index column read against another priming table");
    const size_t na = (size_t)d->natoms;
    uint8_t *live = pcrec_scope_calloc(sc, (size_t)d->nprime * na, 1);
    memset(live, 1, na);
    if (pt->before != 0)
        for (int r = 0; r < pt->nrows; r++)
            for (int b = 0; b < 256; b++) {
                const int to = pt->tr[(size_t)r * (size_t)pt->ncls + pt->clsmap[b]];
                live[(size_t)to * na + (size_t)d->catom[d->clsmap[b]]] = 1;
            }
    return live;
}

/* The walk itself: true when some run-reachable view reads `rd`. Its starts
 * are the runs' own: `s0`, `s1g[]`, and the start-index column's cells a
 * priming run can select (`seed_cells_live` over `pt`, the build NFA's
 * priming table; NULL = every cell). With `read` non-NULL (`d->n` bytes,
 * zeroed by the caller) it also marks every REVERSE view the walk reads
 * (`dr_reads`'s population, the edge read's among them) and walks to the
 * end rather than stopping at the first hit: the run-reachable set
 * `pcrec_dfa_edge_views` exports. `inside` leaves out offset 0: on a forward
 * machine with the `present` row, whose atom 0 is "no character before", the
 * runs are those a search from a later offset makes. */
static bool dist_accept_walk(Ctx *cx, const Dfa *d, const PcrecPrime *pt,
                             bool reverse, bool inside, DrRead *rd, uint8_t *read)
{
    if (d->n == 0) return false;
    Scope sc = pcrec_scope_open(&cx->arena);
    uint8_t *seen = pcrec_scope_calloc(&sc, (size_t)d->n * DR_N, 1);
    int *stk = pcrec_scope_malloc(&sc, (size_t)d->n * DR_N * sizeof(int));
    const uint8_t *live = seed_cells_live(cx, &sc, d, pt);
    int top = 0;
    const int nl = d->clsmap['\n'];
    if (!inside) dr_push(seen, stk, &top, d->s0, reverse ? DR_ENDP : DR_BASE);
    for (int u = inside; u < d->natoms; u++) dr_push(seen, stk, &top, d->s1g[u], DR_BASE);
    for (int r = 0; r < pcrec_dfa_seed_rows(d); r++)
        for (int u = inside; u < d->natoms; u++) {
            if (live && !live[(size_t)r * (size_t)d->natoms + (size_t)u]) continue;
            const int sd = pcrec_dfa_seed_of(cx, d, r, u);
            dr_push(seen, stk, &top, sd, DR_BASE);
            if (reverse) dr_push(seen, stk, &top, sd, DR_EOLP);
        }
    bool hit = false;
    while (top > 0 && (!hit || read)) {
        const int e = stk[--top], s = e / DR_N, m = e % DR_N;
        if (!reverse) {
            switch (m) {
            case DR_BASE:
                for (int c = 0; c < d->ncls; c++) {
                    hit |= rd(d, s, d->catom[c]);
                    dr_push(seen, stk, &top, d->st[s].tr[c], DR_BASE);
                }
                dr_push(seen, stk, &top, s, DR_EOLP);
                dr_push(seen, stk, &top, s, DR_ENDP);
                break;
            case DR_EOLP: {
                const int v = dr_eolview(d, s);
                hit |= rd(d, v, d->catom[nl]);
                dr_push(seen, stk, &top, d->st[v].tr[nl], DR_ENDP);
                break;
            }
            case DR_ENDP:
                hit |= rd(d, dr_endview(d, s), 0);
                break;
            }
            continue;
        }
        const int v = m == DR_ENDP ? dr_endview(d, s) : m == DR_EOLP ? dr_eolview(d, s) : s;
        hit |= dr_reads(d, v, rd);
        if (read) read[v] = 1;
        const int from[2] = { v, pcrec_dfa_twin(d, v) };
        for (int i = 0; i < 2; i++) {
            if (from[i] < 0) continue;
            for (int c = 0; c < d->ncls; c++)
                dr_push(seen, stk, &top, d->st[from[i]].tr[c],
                        m == DR_ENDP && c == nl ? DR_EOLP : DR_BASE);
        }
    }
    pcrec_scope_close(&sc);
    return hit;
}

/* `dist_accepts` as a K174 (1) RUN fact (the walk above, stopping at the
 * first nonzero-distance read). */
static bool dist_accept_reachable(Ctx *cx, const Dfa *d, const PcrecPrime *pt,
                                  bool reverse)
{
    return dist_accept_walk(cx, d, pt, reverse, false, dr_dist_read, NULL);
}

/* D164 B3 THE TIE FACT (endmark.md §R.1.2) as a RUN fact (K261): some view a
 * reverse run can read accepts at two mark distances. Asked of a tagged
 * REVERSE machine only; false on every other. Never read off the state table:
 * that holds the interior starts' END views too, closed for "a byte of this
 * class stands at the subject's end", which no text has, and a tie found
 * behind one is a tie of no text (`\w$|x\s\b$|\s$`: the `\b` before the
 * tail holds only there). The walk enters an END view at `s0` alone, and an
 * interior start's other views are dead here: an end-pinned pattern consumes
 * nothing before its end test. An island's character cells are stepped by no
 * byte walk, so an island would hide a tie: no marked build makes one. */
static bool run_ties(Ctx *cx, const Dfa *d, bool reverse)
{
    if (!d->tagged || !reverse) return false;
    DFA_INVARIANT(cx, !d->island,
                  "the tie fact was asked of a character-stepped machine");
    return dist_accept_walk(cx, d, NULL, true, false, dr_tie_read, NULL);
}

/* [NEVER-MATCH] K178 the whole-table form: no state of `d` accepts in any
 * view. Exact only where every state is a run's (it is not: an infeasible
 * start-index cell's seed, a position view's off-guard byte edge), so it is
 * the fact's form only where the walk declines (an island machine, whose
 * character cells no byte walk steps: ir/CLAUDE.md). */
static bool table_accepts_nowhere(const Dfa *d)
{
    for (int s = 0; s < d->n; s++)
        for (int u = 0; u < d->natoms; u++)
            if (pcrec_dview_accepts(&d->st[s].up[u])) return false;
    return true;
}

/* [NEVER-MATCH] K178 `accepts_nowhere` as a RUN fact: no run-reachable view
 * of `d` accepts (the walk above with the any-accept read, stopping at the
 * first). */
static bool run_accepts_nowhere(Ctx *cx, const Dfa *d, const PcrecPrime *pt,
                                bool reverse)
{
    if (d->island) return table_accepts_nowhere(d);
    return !dist_accept_walk(cx, d, pt, reverse, false, dr_accept_read, NULL);
}

/* Does the forward machine `d` of a one-pass search with a start anchor (it
 * has the `present` row; `pt` is its NFA's `prime`) say that every match
 * begins at offset 0? */
bool pcrec_dfa_starts_only_at_0(Ctx *cx, const Dfa *d, const PcrecPrime *pt)
{
    return !dist_accept_walk(cx, d, pt, false, true, dr_accept_read, NULL);
}

/* [CHECKERS] U2e-2 r175 ANSWERS-2: marks in `read` (`d->n` bytes, zeroed by
 * the caller) every view a REVERSE run of `d` can read, the population
 * `dist_accepts` is a fact about, so the emitter's edge table reads the
 * same states the fact does (a state the walk never reads is never read at
 * the edge either). */
void pcrec_dfa_edge_views(Ctx *cx, const Dfa *d, const PcrecPrime *pt,
                          uint8_t *read)
{
    (void)dist_accept_walk(cx, d, pt, true, false, dr_dist_read, read);
}

/* [ENG-TDFA] THE FINISH'S OWN PART OF THE BUILD (PcrecOrigins). */

/* Gives finish `d` its origins, once its alphabet and atoms are known. */
static void origins_open(Ctx *cx, Dfa *d, bool has_eol)
{
    PcrecOrigins *o = pcrec_arena_alloc(&cx->arena, sizeof *o);
    o->has_nl = has_eol;
    o->nlcls = d->clsmap['\n'];
    for (int f = 0; f < 2; f++)
        for (int u = 0; u <= PCREC_MAX_CTX_ATOMS; u++) o->start[f][u] = -1;
    d->org = o;
}

/* The states whose rows are still to fill. */
typedef struct {
    int *todo;
    int  n, cap, enteredcap;
} OrgQueue;

/* Notes that a walk enters state `s` in way `how`, and queues it the first
 * time a byte may follow. */
static void org_enter(Ctx *cx, Dfa *d, OrgQueue *q, int s, int how)
{
    PcrecOrigins *o = d->org;
    if (s < 0) return;
    if (s >= q->enteredcap) {
        int ncap = q->enteredcap ? q->enteredcap : 64;
        while (ncap <= s) ncap *= 2;
        o->entered = arena_regrow(&cx->arena, o->entered, (size_t)q->enteredcap,
                                  (size_t)ncap);
        q->enteredcap = ncap;
    }
    if (o->entered[s] >= how) return;
    o->entered[s] = (uint8_t)how;
    if (how != PCREC_FIN_ROW) return;
    if (q->n == q->cap) {
        const int ncap = q->cap ? q->cap * 2 : 64;
        q->todo = arena_regrow(&cx->arena, q->todo, (size_t)q->cap * sizeof(int),
                               (size_t)ncap * sizeof(int));
        q->cap = ncap;
    }
    q->todo[q->n++] = s;
}

/* Does state `s` accept in some view: can a walk that starts in it match
 * empty? */
static bool org_accepts(const Dfa *d, int s)
{
    for (int w = 0; s >= 0 && w < d->natoms + 2; w++)
        if (pcrec_fin_view(d, s, w)->accept) return true;
    return false;
}

/* One family of starts: `f` 0 the ordinary one, 1 the retry's, whose Mach
 * drops the empty accept without cutting the list at it. */
static void org_starts(Ctx *cx, Nfa *nfa, Dfa *d, const Mach *m, int f, int root,
                       CloScratch *sc, OrgQueue *q)
{
    PcrecOrigins *o = d->org;
    for (int k = 0; k <= d->natoms; k++) {
        const int s = make_state(cx, nfa, d, m, &root, NULL, 1, 0, k == 0, false,
                                 k == 0 ? UPC_PLAIN : k - 1, sc);
        o->start[f][k] = s;
        o->startrec[f][k] = sc->rec;
        org_enter(cx, d, q, s, PCREC_FIN_ROW);
    }
}

/* Fills the cell `cell` of state `s`: its step on byte `b`, taken from the
 * threads of state `from`'s view for that byte. */
static void org_step(Ctx *cx, Nfa *nfa, Dfa *d, const Mach *m, int s, int cell,
                     int from, unsigned b, int cu, CloScratch *sc, PreSet *ps)
{
    int g;
    sc->stepped += d->st[from].up[cu].nlist;
    sc->filled++;
    const int npre = step_plain(cx, nfa, sc, &d->st[from], cu, b, ps, &g);
    const int tgt = step_target(cx, nfa, d, m, ps->pre, NULL, npre, g, cu, sc);
    d->st[s].tr[cell] = tgt;
    d->st[s].org[cell] = sc->rec;
}

/* Builds the finish's states: both families of starts in one machine, and a
 * row for each state a walk can be in with a byte to come. A state that is
 * only another's position view, or that a walk enters at the text's end only,
 * has no row (every cell dead): no walk reads it. The retry's starts are
 * built only where a match can be empty. */
static void origins_build(Ctx *cx, Nfa *nfa, Dfa *d, const Mach *m, const Mach *ne,
                          int root, CloScratch *sc, PreSet *ps)
{
    PcrecOrigins *o = d->org;
    OrgQueue q = { NULL, 0, 0, 0 };
    org_starts(cx, nfa, d, m, 0, root, sc, &q);
    bool empty = false;
    for (int k = 0; k <= d->natoms; k++) empty |= org_accepts(d, o->start[0][k]);
    if (empty) org_starts(cx, nfa, d, ne, 1, root, sc, &q);

    for (int i = 0; i < q.n; i++) {
        const int s = q.todo[i];
        for (int c = 0; c < d->ncls; c++) {
            org_step(cx, nfa, d, m, s, c, s, d->rep[c], upc_of_class(d, c), sc, ps);
            org_enter(cx, d, &q, d->st[s].tr[c], PCREC_FIN_ROW);
        }
        if (!o->has_nl) continue;
        const int c = o->nlcls, eol = d->st[s].eolvar >= 0 ? d->st[s].eolvar : s;
        org_step(cx, nfa, d, m, s, d->ncls, eol, d->rep[c], upc_of_class(d, c), sc, ps);
        org_enter(cx, d, &q, d->st[s].tr[d->ncls], PCREC_FIN_LAST);
    }
    org_enter(cx, d, &q, d->n - 1, PCREC_FIN_NEVER);   /* `entered` covers all */
    const int ncell = pcrec_dfa_ncell(d);
    for (int s = 0; s < d->n; s++)
        for (int c = 0; o->entered[s] != PCREC_FIN_ROW && c < ncell; c++)
            d->st[s].tr[c] = -1;
    d->s0 = o->start[0][0];
    for (int u = 0; u < PCREC_MAX_CTX_ATOMS; u++)
        d->s1u[u] = d->s1g[u] = u < d->natoms ? o->start[0][1 + u] : -1;
    o->rec = sc->recs.pool;
    o->off = sc->recs.off;
    o->nrec = sc->recs.n;
    o->chain = sc->chains.pool;
    o->nchain = sc->chains.n;
}

/* Priority subset construction over `nfa`, rooted at `root` — `nfa->start`
 * for the ordinary unanchored machine, `nfa->anch_start` for the anchored
 * MATCH-HERE machine (`[ENG-ABS]`) — writing the interned states into `d`.
 * `prune` accept-prunes lower-priority threads (on for every forward
 * machine, off for the reverse machine, which must keep every thread to
 * find the earliest start); `reverse` selects which side of a `(?m)$`-style
 * assertion each closure reads. `optional` means an overflow DECLINES the
 * machine instead of refusing the compile: the build lands in its own
 * DECLINE frame (below) and returns with `d->overflowed` set — a selection
 * outcome for a machine nothing needs, never a diagnostic, per `[SEL-1]`.
 * Resets `d`'s per-machine fields unconditionally at entry: one `Dfa` is
 * reused across a compile's several builds (K283: `n` and the hash table
 * too; `st`/`cap` are kept for reuse). A memo restore builds nothing and
 * resets its own arrays (`pcrec_build_min_dfa`).
 *
 * [OPT-RETRY-REUSE] A PURE FUNCTION OF A NAMED KEY, and the compile relies on
 * it: every caller goes through `pcrec_build_min_dfa` (src/opt/dfamemo.c),
 * which reuses a machine across retry attempts when the NFA's states, these
 * parameters, `cx->opt`'s encoding/engine/two element budgets and the prior
 * `cx->subset_elems` all match (`work_cap` reads the NFA's `present`, which
 * is in the key, and what one compile never changes). Reading any OTHER input here — another option
 * field, any `Ctx` state — must add it to that key in the same change
 * (the frame stack, `cx->frame`, is read only to arm and land, never as an
 * input to the machine). */
static void build_dfa_body(Ctx *cx, Nfa *nfa, Dfa *d, bool prune, bool reverse,
                           int maxstates, int maxcells, int root, bool optional)
{
    /* [ENG-ABS] `optional` is placed on the MACHINE before anything can
     * overflow, because `intern` is where it is read and `intern` is reachable
     * from the very first `make_state` below. */
    d->optional = optional;
    d->overflowed = false;
    /* K283 a second build must not intern into the first one's states (the
     * finish listing builds ahead of the attach) */
    free(d->tab);
    d->tab = NULL;
    d->tabcap = 0;
    d->n = 0;
    d->prio_seen = 0;
    d->stored = d->walked = d->links = d->work = 0;
    /* [CHECKERS] U2c-3 the machine's own outputs, reset with the rest */
    d->facts = (PcrecDfaFacts){ .edge_read = NULL };
    d->nprime = 0;
    d->seedcol = NULL;
    d->org = NULL;
    /* D164 B3 a machine is TAGGED when an accept reports a mark distance
     * (`NState.dist`): only the end mark's pair construction writes one. */
    d->tagged = false;
    for (int i = 0; i < nfa->n; i++)
        if (nfa->st[i].k == N_ACCEPT && nfa->st[i].dist) d->tagged = true;
    /* Hoisted once per machine, like `has_end` below and for the same reason:
     * the closure needs to know which position views are live before the
     * first state is built. */
    bool has_eol = false, has_end = false, has_gst = false;
    int nchk_nodes = 0;
    for (int i = 0; i < nfa->n; i++) {
        switch (nfa->st[i].k) {
        case N_EOL: has_eol = true; break;
        /* [K50] The gate makes the `pos == n` view live for `(?m)$`'s own
         * reason: "or the end of the subject" is wave A's `end_ok`, and a
         * machine that could not see `pos == n` would refuse the empty match
         * at the end of every subject. */
        case N_CSTART: has_end = true; break;
        /* [DD-11.5] a context row that reads "no next character" makes the
         * `pos == n` view live: `\z` needs it (SUBJECT_END, the retired N_END
         * kind's reason), `(?m)$` needs it (`end_ok` IS its "or end of
         * subject" half), and `(?m)^` asks for it at the cost of one closure
         * on a construct already routed to ENG_ATTEMPT, as the retired
         * multiline `^` kind did. A four-cell row reads none. */
        case N_CTX:
            if (ctxfn_reads_absent_next(nfa->st[i].ctxfn)) has_end = true;
            /* No reverse machine may meet a node that reads "no previous
             * character" without the `present` row: `sides_of` has no other
             * absent left in reverse (ctx_span.md §4.2.3, R1's consequence).
             * The scan choice gives such a pattern the row, or ENG_ATTEMPT,
             * which builds no reverse machine. */
            DFA_INVARIANT(cx, !reverse || nfa->lower.present ||
                              !ctxfn_reads_absent_prev(nfa->st[i].ctxfn),
                          "a reverse DFA met a context node that reads an absent "
                          "previous character, without the 'present' row (the "
                          "scan choice was bypassed)");
            break;
        /* [M6.2 wave D] `\G` refines NO alphabet and asks for NO position
         * view — it reads no byte and its truth at `pos` has nothing to do
         * with where `pos` sits in the subject. All it wants is the second
         * family of START states below. */
        case N_GSTART: has_gst = true; break;
        /* [CHECKERS] U2b a checker node: its index must name the
         * build's list (the NCHK invariant, r147 NCHK-UNCHECKED, with the
         * count below), and a FORWARD build's UPCOMING one makes the
         * `pos == n` view live: a pending lookahead resolves there as if its
         * checker died (§3.4), which no other view can say. A reverse
         * build's upcoming side is the left, resolved by the EDGE ACCEPT,
         * not by a view (r153 REV-EDGE). */
        case N_CHK:
            nchk_nodes++;
            DFA_INVARIANT(cx, nfa->st[i].chk >= 0 && nfa->st[i].chk < nfa->nchk,
                          "a checker node (N_CHK) names no entry of its "
                          "build's checker list");
            DFA_INVARIANT(cx, ((ChkRole)nfa->st[i].role != CHK_CROSS) ==
                              ((ChkSide)nfa->chks[nfa->st[i].chk].side == CHK_SPAN),
                          "a checker node (N_CHK) whose role and side "
                          "disagree on whether it is a span's");
            if (!reverse &&
                (ChkSide)nfa->chks[nfa->st[i].chk].side == CHK_UPCOMING)
                has_end = true;
            break;
        default: break;
        }
    }
    DFA_INVARIANT(cx, (nchk_nodes != 0) == (nfa->nchk != 0),
                  "Nfa.nchk disagrees with the build's checker nodes "
                  "(nchk != 0 iff some state is N_CHK)");
    /* §3.1's non-combinations, held where the machine is built: B3's tagged
     * accepts, the island's character steps (6.1's island row) */
    DFA_INVARIANT(cx, nfa->nchk == 0 || (!d->tagged && !nfa->lower.island),
                  "a checker-bearing build that is also tagged or an island");

    /* [UCP] U2 THE CLASS AXIS: the context-set list (the contributor table
     * above: every A_CTX set, the newline set of `(?m)^/$`, the encoding's
     * non-start set for K50's gate), then the alphabet refined by it, then the
     * atoms. It replaces wave B/C's `has_word`/`has_nl` flags and K50's
     * `startcls` — three hand-threaded facts with three consumers each — and
     * the fixed four-value partition they fed. */
    int8_t *cbit = pcrec_arena_alloc(&cx->arena, (size_t)(nfa->n ? nfa->n : 1));
    /* [UCP] U3 T4 row 1 (ucp_design.md §0.1): an island NFA builds a
     * character-stepped machine — the fact is the NFA's, recorded by its
     * builder, so no caller can pair an island NFA with a byte machine. */
    d->island = nfa->lower.island;
    d->nchr = 0;
    d->niset = 0;
    int8_t *wsi = pcrec_arena_alloc(&cx->arena, (size_t)(nfa->n ? nfa->n : 1));
    uint32_t chrv[PCREC_MAX_CHAR_STEP_ATOMS];
    ctx_collect(cx, nfa, d, cbit);
    eqclasses(nfa, d);
    if (d->island) island_atoms(cx, nfa, d, wsi, chrv);
    ctx_atoms(cx, d, chrv);
    /* R1 A-3: the binding constraint for table machines is total emitted
     * table entries (gcc time is flat in data size), not state count alone */
    if (nfa->lower.marks) origins_open(cx, d, has_eol);
    const int ncell = pcrec_dfa_ncell(d);
    d->maxstates = maxstates;
    if (d->maxstates > maxcells / ncell) {
        d->maxstates = maxcells / ncell;
        d->raisable = false;   /* the entries bind, and no option moves them */
    }

    /* Per-compile closure scratch: an automatic local, every buffer from this
     * compile's arena, nothing shared between compiles (see CloScratch).
     * Arena memory is zeroed, so generation 1 starts clean and the context
     * and memo tables start empty and allocate on first use. */
    CloScratch sc;
    memset(&sc, 0, sizeof sc);
    sc.cx = cx;   /* K61: DFA_INVARIANT's refusal needs it */
    sc.seen.mark = pcrec_arena_alloc(&cx->arena, (size_t)nfa->n * sizeof(uint32_t));
    sc.seen.n = nfa->n;
    sc.emit.mark = pcrec_arena_alloc(&cx->arena, (size_t)nfa->n * sizeof(uint32_t));
    sc.emit.n = nfa->n;
    sc.memo.ar = sc.ks.ar = &cx->arena;
    idmap_open(&sc.steps.kept, cx, d);
    sc.ctxs.cx = cx;      /* opened on the first push (lctx_intern) */
    sc.ctxs.d = d;
    sc.lcyc = eps_cyclic(&cx->arena, nfa);

    /* [M6.2 wave A] THREE closure buffers, not two — make_state computes
     * base / eol / end views.
     * [M6.2 wave B] SIX: each of those three had a word-view twin.
     * [M6.2 wave C] NINE: the class axis is three-valued. Allocated for the
     * worst case and INDEXED by (view, class-context); the guards in
     * make_state decide how many are actually written. */
    int *scratch = pcrec_arena_alloc(&cx->arena,
                               (size_t)nfa->n * 3 * d->natoms * sizeof(int));
    /* [CHECKERS] U2b the product's tables (NULL on a checker-free build),
     * the build's kind, its payload columns and its growable pre-set. */
    sc.pr = prod_open(cx, nfa, d);
    /* r162 CHECKS-2 the test-only collide lever (Dfa.hash_collide), read on
     * a checker product only, before the first intern of this build */
    d->hash_collide = sc.pr != NULL && getenv("PCREC_DFA_HASH_COLLIDE") != NULL;
    const BuildKind *bk = PCREC_FIRST_ROW(build_kinds, r, r->applies(nfa, sc.pr));
    sc.tmemo.ar = sc.temit.ar = &cx->arena;
    sc.tmemo.cx = sc.temit.cx = cx;
    sc.tmemo.d = sc.temit.d = d;
    sc.tmemo.charged = sc.temit.charged = true;   /* r153 CHARGE-UNTESTED */
    sc.vb = pcrec_arena_alloc(&cx->arena, (size_t)3 * d->natoms * sizeof(VBuf));
    for (int k = 0; k < 3 * d->natoms; k++) {
        sc.vb[k].list = scratch + (size_t)k * nfa->n;
        sc.vb[k].cap = nfa->n;
        sc.vb[k].pay = bk->payloads ? pcrec_arena_alloc(&cx->arena,
                                                     (size_t)nfa->n * sizeof(int))
                                 : NULL;
        if (d->org) {
            sc.vb[k].from = pcrec_arena_alloc(&cx->arena, (size_t)nfa->n * sizeof(int));
            sc.vb[k].chain = pcrec_arena_alloc(&cx->arena, (size_t)nfa->n * sizeof(int));
        }
    }
    if (d->org) {
        DFA_INVARIANT(cx, sc.pr == NULL && !reverse && !d->island,
                      "a finish built over a checker product, in reverse or "
                      "by characters");
        const int none[2] = { -1, -1 }, dead = -1;
        idtab_open(&sc.chains, cx, d, true, 0, none, 2);
        idtab_open(&sc.recs, cx, d, true, 0, &dead, 1);
    }
    PreSet ps = { pcrec_arena_alloc(&cx->arena, (size_t)nfa->n * sizeof(int)),
                  bk->payloads ? pcrec_arena_alloc(&cx->arena,
                                                        (size_t)nfa->n * sizeof(int))
                                    : NULL,
                  nfa->n };

    Mach m = { .prune = prune, .reverse = reverse, .adm = ACC_ADMIT,
               .has_eol = has_eol, .has_end = has_end, .has_gst = has_gst,
               .edge = reverse && bk->edge,
               .present_bit = -1,
               .natoms = d->natoms, .atomvec = d->atomvec,
               .make = bk->make };
    for (int k = 0; k < d->nctx; k++)
        if (ctx_entry_live(d, k) && d->ctx[k].row == CTXROW_PRESENT)
            m.present_bit = k;
    /* [FINDALL-NEXT] I0 the notempty root's START closures: unpruned, so
     * every thread below an empty accept survives, and never accepting, so
     * the empty matches at the start are gone (Dfa.notempty). [CHECKERS]
     * U2b how "never accepting" is said, by the build kind (`notempty`). */
    Mach ne = m;
    ne.prune = false;
    ne.adm = bk->notempty;
    const Mach *sm = d->notempty ? &ne : &m;
    /* [CHECKERS] U2d THE RESOLVE PHASE (checkers.md §3.9; Part 8's
     * accept-admission row): a reverse machine with an upcoming-side
     * checker (`m.edge`, the one fact both the EDGE ACCEPT and the phase
     * follow) gives every ADMIT state a RESOLVE twin, the switch `SW`
     * below; the twins and their successors are this Mach's states:
     * NO_NEW, RESOLVE's admission, the notempty root's second user. */
    Mach rm = m;
    rm.adm = ACC_NO_NEW;
    rm.phase = PCREC_PHASE_RESOLVE;
    sc.cbit = cbit;
    sc.ns_bit = -1;
    const unsigned readable = d->nctx ? ~ctx_rows_knobbed() : 0u;
    for (int k = 0; k < d->nctx; k++)
        if (ctx_entry_live(d, k) && d->ctx[k].row == CTXROW_NOSTART)
            sc.ns_bit = k;
    if (!(readable & (1u << CTXROW_CTX)))   /* a knob cuts the A_CTX readers */
        for (int i = 0; i < nfa->n; i++) cbit[i] = -1;

    /* [ENG-ABS] `root` IS A PARAMETER. It was `nfa->start` here, which is the
     * state `pcrec_nfa_wrap_unanchored` installs — the start-anywhere self-loop. The
     * anchored MATCH-HERE machine is this same construction rooted at
     * `nfa->anch_start` instead, i.e. the pattern's own first state, which the
     * wrap deliberately leaves addressable (src/ir/nfa.c). Nothing else in
     * this file knows the difference: no `anchored` clause, no second closure,
     * no special case — docs/design/dfa_engine/anchored_match_unwrapped.md §2. */
    /* THE START STATES, and mechanism 4 is why there is more than one
     * (assertions_design.md §3.8). `s0` is the boundary context: there is no
     * byte on the far side at all — neither a word character nor a newline —
     * so it needs no twins. `s1u[]` are the interior contexts, chosen at
     * runtime from the seed byte's class: `s[startpos-1]` for the forward
     * machine, `s[end]` for the reverse one. Without them a search at
     * `startpos > 0` evaluates a leading `\b` as if the window were the whole
     * subject, which §3.8.1 measures diverging from libpcre2 on 5 of 10
     * cells; [M6.2 wave C] adds `(?m)^`'s own use of the same dispatch, where
     * the seed byte is INSIDE the window at every attempt but the first. */
    /* [M6.2 wave D] `s0` is closed with `\G` TRUE, and that is a derivation
     * rather than a convention: an attempt loop runs `start` from `startpos`
     * upward, so `start == 0` implies `startpos == 0` implies
     * `start == startpos`. §4.2's table has no `(start == 0, \G false)` row
     * for exactly that reason — it is the one combination that is
     * unreachable, and closing `s0` with the bit clear would silently delete
     * `\G\A`-shaped matches at offset 0. */
    /* [CHECKERS] U2b every start closure is at `gchk` 0, the start tuple
     * (nothing consumed: the from-0 seed; U2c's priming table selects the
     * others), and every root thread carries the empty payload. */
    if (d->org) {   /* [ENG-TDFA] a finish has starts and rows of its own */
        origins_build(cx, nfa, d, &m, &ne, root, &sc, &ps);
        d->walked = sc.walked;
        d->work = build_work(&sc);
        d->links = sc.ctxs.reads;
        return;
    }
    d->s0 = make_state(cx, nfa, d, sm, &root, NULL, 1, 0, true, true, UPC_PLAIN,
                       &sc);
    d->s1u[UPC_PLAIN] =
        make_state(cx, nfa, d, sm, &root, NULL, 1, 0, false, d->notempty,
                   UPC_PLAIN, &sc);
    for (int u = UPC_PLAIN + 1; u < m.natoms; u++)
        d->s1u[u] = make_state(cx, nfa, d, sm, &root, NULL, 1, 0, false,
                               d->notempty, u, &sc);
    /* [M6.2 wave D] `\G`'s interior family, closed only when the machine has
     * a `\G` to gate — the same pay-only-when-it-differs guard `has_end` is
     * written with, and for the sharper of the two
     * reasons. Without the guard these calls would compute closures identical
     * to `s1u[]`'s and intern to the same ids (so no state numbering and no
     * emitted byte would move), but they would still cost up to three extra
     * closures and their `subset_elems` charge on EVERY pattern in the
     * corpus. `has_end`'s own guard is here because exactly that cost put a
     * `[a-z]{0,30000}` compile over tests/resource/'s CPU budget once.
     *
     * THIS WAVE'S REFERENCE KNOB IS NOT HERE, and its absence is deliberate:
     * `-DPCREC_NO_GSTART` lives at the three EMITTER decision points in
     * `src/gen/emit_dfa.c` instead. The three knobs above sit in this file
     * because the thing they turn off is a construction in this file — but a
     * knob that shares a source with the code a sabotage edits CANCELS that
     * sabotage in both builds, which this wave measured on wave B's own row
     * (see `emit_attempt`'s comment and tests/mech/sabotages/S71's
     * annotation). Putting the knob where the emitted TEXT is chosen makes
     * the reference build structurally the pre-wave emitter, which no edit to
     * the analysis can undo. */
    for (int u = 0; u < m.natoms; u++)
        d->s1g[u] = m.has_gst && !d->notempty
            ? make_state(cx, nfa, d, sm, &root, NULL, 1, 0, false, true, u, &sc)
            : d->s1u[u];
    for (int u = m.natoms; u < PCREC_MAX_CTX_ATOMS; u++)
        d->s1u[u] = d->s1g[u] = -1;   /* no such atom: never read */
    /* [CHECKERS] U2c-3 THE START-INDEX COLUMN (checkers.md §3.6): one
     * start state per (priming row x previous-byte atom), each the root's
     * closure at that row's tuple (projected when it interns). Row 0 is the
     * start tuple, whose states are `s1u[]` above, so the column only adds
     * rows 1..; closed as `s1u[]` is (`gst_ok` the notempty root's). A `\G`
     * family (`s1g[]`) has no column: a `\G` outside every lookaround body
     * routes the pattern to ENG_ATTEMPT, whose decline of a consumed-side
     * checker is §3.10's `attempt-look` admission row (`analyses[]`,
     * src/opt/select_engine.c; U2e-2 (e), r164 R-2). */
    if (nfa->prime) {
        const PcrecPrime *pt = nfa->prime;
        DFA_INVARIANT(cx, sc.pr != NULL && pt->ncons == sc.pr->ncons,
                      "a priming table whose width is not the build's "
                      "consumed-side checker count");
        d->nprime = pt->nrows;
        d->seedcol = pcrec_arena_alloc(&cx->arena, (size_t)pt->nrows *
                                       (size_t)m.natoms * sizeof(int));
        for (int u = 0; u < m.natoms; u++) d->seedcol[u] = d->s1u[u];
        for (int r = 1; r < pt->nrows; r++) {
            int g = gchk_of_dense(sc.pr, pt->tup + (size_t)r * (size_t)pt->ncons);
            for (int u = 0; u < m.natoms; u++) {
                const int seed = make_state(cx, nfa, d, sm, &root, NULL, 1, g,
                                            false, d->notempty, u, &sc);
                d->seedcol[(size_t)r * (size_t)m.natoms + (size_t)u] = seed;
                /* r161 COMPLEXITY-1(a) the row's root closure is charged
                 * whether or not its state was new (a row projecting to an
                 * existing state charged nothing at `intern`, so the column
                 * cost rows x |closure| uncharged): the state's own list,
                 * the unit `intern` charges, at least one cell */
                subset_charge(cx, d, seed >= 0 && d->st[seed].up[u].nlist > 0
                                     ? d->st[seed].up[u].nlist : 1);
            }
        }
    }

    /* worklist: any state (including EOL variants) with an unfilled row */
    /* r162 COMPLEXITY-1 a checker product charges its per-class stepping
     * (below); a checker-free build does not: there it would move default
     * declines and bytes: checkers.md's carried row STEP-CHARGE-ALL */
    const bool step_charged = sc.pr != NULL;
    const long long most_work = work_cap(cx, nfa);
    for (int si = 0; si < d->n; si++) {
        /* [CHECKERS] U2d an ADMIT state's switch, built once (its twin, or
         * STOP), before its row: a twin is a new state the loop reaches */
        if (m.edge && d->st[si].phase == PCREC_PHASE_ADMIT) {
            /* through a temporary: `twin_of` interns, which may realloc
             * `d->st`, and the store's `d->st` is unsequenced against the
             * call (r162 SOUNDNESS-1) */
            const int tw = twin_of(cx, nfa, d, &rm, si, &sc);
            d->st[si].twin = tw + 1;
        }
        const Mach *wm = d->st[si].phase == PCREC_PHASE_RESOLVE ? &rm : &m;
        for (int c = 0; c < d->ncls; c++) {
            if (d->st[si].tr[c] != -2) continue;
            /* [UCP] U3 the non-ASCII byte column is never stepped
             * (island_cells below fills it). */
            if (d->island && c == d->isl_na) continue;
            uint8_t b = d->rep[c];
            /* [M6.2 wave B] The class decides BOTH halves of the context, and
             * this is the line that makes the class views free on the hot
             * path:
             *
             *  - which of the source state's closures may consume `b` — the
             *    one closed for `b`'s own class-axis context, because that IS
             *    the byte those threads are about to consume; and
             *  - the context the TARGET is closed under, which is the same
             *    fact one position later.
             *
             * Both are compile-time facts of the class, so the emitted
             * transition is the pre-wave single table read. */
            int cu = upc_of_class(d, c);
            /* The step reads the source view ONCE, before the make_state
             * below — that call can realloc `d->st` out from under a held
             * pointer, which is what the pre-wave code's re-read at every
             * access was guarding against. The build kind's step, chosen
             * at entry (r155 COST-2: no per-transition product test). */
            /* r162 COMPLEXITY-1 THE STEPPING WORK, charged: a state's
             * entries are charged once at `intern` but stepped once per
             * byte CLASS, so on a checker product (whose states carry a
             * tentative per pending checker) the work was O(ncls x charged)
             * and up to 256x what the budget saw; each step charges the
             * source view's entries it walks (checkers.md §3.11) */
            if (step_charged)
                subset_charge(cx, d, d->st[si].up[cu].nlist > 0
                                     ? d->st[si].up[cu].nlist : 1);
            sc.stepped += d->st[si].up[cu].nlist;
            sc.filled++;
            int g;
            int npre = bk->step(cx, nfa, &sc, &d->st[si], cu, b, &ps, &g);
            /* [M6.2 wave D] `gst_ok` is FALSE at every successor and there is
             * no case to consider: one transition means one byte consumed,
             * so `pos > startpos` unconditionally. That single `false` is
             * what makes mid-pattern `\G` (`a\Gb`) fall out correctly with no
             * special case anywhere — the branch simply dies in the closure
             * (§4.2's last paragraph, and `a\Gb` is measured never-matching
             * against libpcre2 at every startpos this wave swept). */
            int tgt = step_target(cx, nfa, d, wm, ps.pre, ps.prepay, npre, g,
                                  cu, &sc);
            d->st[si].tr[c] = tgt;
        }
        /* K271 once a state, so a build passes the bound by one row at most */
        d->walked = sc.walked;
        d->work = build_work(&sc);
        if (d->work > most_work)
            dfa_decline(cx, d, DK_WORK, (DeclineArg){ most_work, 0, "closure steps" });
        if (d->island) island_cells(cx, nfa, d, &m, si, wsi, ps.pre, &sc);
    }
    d->walked = sc.walked;
    d->links = sc.ctxs.reads;
    /* [CHECKERS] U2c-3 THE MACHINE-FACT RECORD (checkers.md §3.10): one
     * fact of the checker list, one of the built accept column (which
     * minimization keeps: it merges only states of equal accept output);
     * `primed` is the start-index column's own (`pcrec_dfa_primed`). */
    if (sc.pr) {
        d->facts.resolves = sc.pr->upcoming;
        d->facts.dist_accepts = dist_accept_reachable(cx, d, nfa->prime, reverse);
    }
    /* [NEVER-MATCH] K178 every machine's never-match fact, here where the
     * starts and `tr` are the construction's own (a later pass may delete a
     * chain's interior from `tr`, src/opt/scanedge.c, after which a walk
     * over it would miss states; minimization keeps the fact: it merges
     * only states of equal accept output). */
    d->facts.accepts_nowhere = run_accepts_nowhere(cx, d, nfa->prime, reverse);
    d->facts.ties = run_ties(cx, d, reverse);
    /* §3.1's non-combination of the two accept-value kinds, held HERE where
     * both facts are derived, once per machine of either direction (r172
     * IDENTITY-2): B3's tagged accepts (a distance SET per cell) and a
     * checker product's `dist_accepts` (one distance per cell) never meet, so
     * the emitter's `acc_value_kinds[]` first-match never picks between them
     * silently. A reverse-only tagged machine (`([^/]+)$`) is asked too.
     * This line is IMPLIED by the cause-level assertion above ("§3.1's
     * non-combinations, held where the machine is built": `nfa->nchk == 0 ||
     * !d->tagged`), since `dist_accepts` is written only under `sc.pr`, which
     * needs a checker; it spells the same fact at the facts' own home, so a
     * plant deleting it alone stays green (S4121 proves REACH, r172b NOTE-1). */
    DFA_INVARIANT(cx, !(d->tagged && d->facts.dist_accepts),
                  "a machine is both tagged (B3) and dist_accepts (a checker "
                  "product), which are non-combined");
    /* D164 B3 (endmark.md §R.3): an untagged machine's accept values are the
     * set {0} or nothing, which is what lets the value compares stand for the
     * truth compares on every artifact without the mark. */
    if (!d->tagged)
        for (int si = 0; si < d->n; si++)
            for (int u = 0; u < d->natoms; u++)
                DFA_INVARIANT(cx, d->st[si].up[u].accept <= 1,
                              "an untagged DFA state carries an accept value "
                              "above 1 (endmark.md R.3)");
}

/* K284: after a decline released a build's arena, `d` names none of it: not
 * the states' arrays (the states go with their table), not the finish's
 * origins, the facts' view list, the segment tables or the code-point sets of
 * its contexts. The counts that are plain numbers stay. Every member of `Dfa`
 * that points into the arena is listed here, but for `seedcol`, which the
 * caller empties with the state view; a new one joins this list. */
static void dfa_forget_released(Dfa *d)
{
    free(d->st);
    d->st = NULL;
    d->cap = 0;
    free(d->tab);
    d->tab = NULL;
    d->tabcap = 0;
    d->org = NULL;
    d->facts = (PcrecDfaFacts){ .edge_read = NULL };
    d->seg_lo = NULL;
    d->seg_atom = NULL;
    d->nseg = 0;
    memset(d->ctx, 0, sizeof d->ctx);
    d->nctx = 0;
    memset(d->iset, 0, sizeof d->iset);
    d->niset = 0;
}

/* [CHECKERS] U2c-2 THE DECLINE FRAME of an OPTIONAL build (checkers.md
 * §3.11, "The ONE decline exit"; D109 addendum): runs `body(cx, arg)` for
 * machine `d`; returns false when it declined. A MANDATORY build arms
 * nothing (its overflow refuses the compile). For an optional one, a thin
 * wrapper, so no local of the body crosses the jump (coding.md §1.4). Three
 * bodies run under it (r161 IDENTITY-1): the machine's build, the NFA's
 * priming walk for it, and [ENG-TDFA] a finish whole (src/opt/mark_finish.c: its
 * NFA, its machine, whose own frame nests in this one, and its slot
 * analysis), so any one's overflow declines THIS machine. The
 * frame (src/core/frame.c)
 * is armed with the marks of every per-attempt registry; a decline of this
 * machine (`dfa_decline`, any cap, mid-closure or not) jumps here, the ONE
 * landing unwinds the registries to the marks (the arena's top included:
 * every byte the build allocated is released), the frame is popped and the
 * machine is marked overflowed (the one writer of `d->overflowed = true`)
 * with its state view emptied and no pointer left into what was released
 * (`dfa_forget_released`, K284).
 * Only declines land here: a refusal or an allocation failure inside the
 * build unwinds to the compile's FAIL frame (K60's class stays out), whose
 * landing discards this frame. Nothing the jump skips owns heap: `d->st` and
 * `d->tab` are the Dfa's (freed by `job_cleanup`), the rest is arena. The
 * frame lives HERE, not in `pcrec_build_min_dfa`, because the mark_prio probe
 * (src/core/compile.c) builds through this entry directly. Nothing below is
 * modified between the `setjmp` and the jump. */
bool pcrec_decline_framed(Ctx *cx, Dfa *d, bool optional,
                          void (*body)(Ctx *, void *), void *arg)
{
    if (!optional) {
        body(cx, arg);
        return true;
    }
    jmp_buf jb;
    PcrecFrame f;
    pcrec_frame_arm(cx, &f, &jb, PCREC_FRAME_DECLINE);
    if (setjmp(jb)) {
        pcrec_frame_land(cx, &f);
        pcrec_frame_pop(cx, &f);
        d->overflowed = true;
        /* [r163 R-3] THE VIEW IS EMPTIED: the landing released every array
         * the interned states pointed at (`up`, `tr`, the lists), so no state
         * count or start id may still advertise them. A reader that tests
         * `d->n` instead of `overflowed` sees an empty machine, never a
         * released one. */
        d->n = 0;
        d->s0 = -1;
        for (int i = 0; i < PCREC_MAX_CTX_ATOMS; i++) d->s1u[i] = d->s1g[i] = -1;
        /* the start-index column is start ids too (u2efix: the merge of
         * r163 R-3 with U2c-3's column) */
        d->seedcol = NULL;
        d->nprime = 0;
        dfa_forget_released(d);
        return false;
    }
    body(cx, arg);
    pcrec_frame_pop(cx, &f);
    return true;
}

/* The machine build's call, for `pcrec_decline_framed`. */
typedef struct {
    Nfa *nfa;
    Dfa *d;
    bool prune, reverse, optional;
    int maxstates, maxcells, root;
} BuildCall;

static void build_call(Ctx *cx, void *arg)
{
    BuildCall *a = arg;
    build_dfa_body(cx, a->nfa, a->d, a->prune, a->reverse, a->maxstates,
                   a->maxcells, a->root, a->optional);
}

void pcrec_build_dfa(Ctx *cx, Nfa *nfa, Dfa *d, bool prune, bool reverse,
                     int maxstates, int maxcells, int root, bool optional)
{
    BuildCall a = { nfa, d, prune, reverse, optional, maxstates, maxcells, root };
    (void)pcrec_decline_framed(cx, d, optional, build_call, &a);
}

/* [ENG-TDFA] RF-4 does any step of `d` run an operation list? No machine but
 * a finish has one, and a pass that moves or drops steps asks before it
 * works on a machine. Every cell is asked: the step over the last newline can
 * be the only one that writes (`(?:a$(\n)|b$\n)`, r416 F1). */
bool pcrec_dfa_has_ops(const Dfa *d)
{
    for (int s = 0; s < d->n; s++)
        for (int c = 0; d->st[s].op && c < pcrec_dfa_ncell(d); c++)
            if (pcrec_dfa_step_op(&d->st[s], c)) return true;
    return false;
}

/* [NEVER-MATCH] True when no view a run of `d` can read accepts: nothing the
 * machine reads can end in a match. K178: a RUN fact (`facts.accepts_nowhere`,
 * derived by the build's walk from the live starts), not a scan of every
 * state, whose table holds states no run enters (an infeasible start-index
 * cell's seed; a position view's edge on a byte other than its guard's:
 * `a$b`, `(?<=ab)(?<!b)c`). A reverse product's EDGE ACCEPT (checkers.md
 * §3.4/§3.8, r153 REV-EDGE) is an accept too; that term is the GENERAL form,
 * reached by no caller today: every caller passes a forward machine (edge
 * column 0), and `pcrec_dfa_pair_matches_nothing` reads its reverse
 * machine's starts only (r154 EDGE-NOWHERE-UNREACHED). `d->n == 0` (no live
 * state at all) is the vacuous case. The empty engine's test on the attempt
 * route and the forward half of `pcrec_dfa_pair_matches_nothing` ([PFFIX],
 * pffix_report.md). */
bool pcrec_dfa_accepts_nowhere(const Dfa *d)
{
    return d->n == 0 || d->facts.accepts_nowhere;
}

/* [CHECKERS] u2efix (r164 R-1) a start-index column CELL, no range check:
 * the one place outside the builder that reads `seedcol`/`s1u[]` as the
 * start of row `row`. `pcrec_dfa_seed_of` is it with the invariant. */
static int seed_cell(const Dfa *d, int row, int u)
{
    return d->seedcol ? d->seedcol[(size_t)row * (size_t)d->natoms + (size_t)u]
                      : d->s1u[u];
}

/* [CHECKERS] u2efix (r164 R-6) the start-index column's ROWS a start is read
 * from: `nprime` on a PRIMED machine, else 1 (row 0 IS `s1u[]`; a constant
 * column's later rows repeat it). "Is this machine's start more than one
 * byte's?" is `pcrec_dfa_seed_rows(d) > 1`, the ONE spelling. */
int pcrec_dfa_seed_rows(const Dfa *d)
{
    return pcrec_dfa_primed(d) ? d->nprime : 1;
}

/* [CHECKERS] U3 step 1 SEED-FACT-ACCESSORS (r189 F4): the SEED FACTS, machine
 * facts beside the start-index column's accessors, read by the emitter and
 * by known.c (moved verbatim from emit_dfa.c's statics). */
/* Does mechanism 4's runtime start dispatch change any answer? With every
 * interior start state interned to the same state the seed table would be a
 * constant column, so the pre-wave compile-time constant start is emitted
 * instead — which is what keeps every existing artifact's first lines
 * unmoved. */
bool pcrec_dfa_needs_seed(const Dfa *d)
{
    for (int u = UPC_PLAIN + 1; u < d->natoms; u++)
        if (d->s1u[u] != d->s1u[UPC_PLAIN]) return true;
    return false;
}

/* [CHECKERS] U3 3d-B: a NEXT row's restart writes the scan's state where the
 * one-byte family varies over context atoms, or where the machine is PRIMED
 * and its RESEED decline admits it (`s0-fresh`: no `DFACT_S0_STALE`), the
 * column's cell at the walked row then (internal.h). */
bool pcrec_dfa_reseed_writes(const Dfa *d)
{
    return pcrec_dfa_needs_seed(d) ||
           (pcrec_dfa_primed(d) && !pcrec_dfa_site_declines(d, PCREC_DSITE_RESEED));
}

/* Does this machine distinguish an attempt beginning AT `startpos` from one beginning after it?
 *
 * [M6.2 wave D] Does this machine distinguish "the attempt begins AT
 * `startpos`" from "it begins after it" (assertions_design.md §4.2)? False
 * for every machine with no N_GSTART by construction — `pcrec_build_dfa`
 * assigns `s1g[u] = s1u[u]` there without closing anything — so a `\G`-free
 * artifact keeps its two-way start dispatch and its `start_max` string
 * character for character. This is the ONE predicate the emitter's `\G` code
 * is gated on; there is no `has_gstart` flag on the Dfa for a second site to
 * disagree with. */
bool pcrec_dfa_needs_gseed(const Dfa *d)
{
    for (int u = 0; u < d->natoms; u++)
        if (d->s1g[u] != d->s1u[u]) return true;
    return false;
}

/* Does the `\G` start family `s1g[]` itself vary over the atoms (the
 * emitter's `gseed[]` table is a real table rather than a constant)? The
 * family-varies fact `pcrec_dfa_needs_seed` is for `s1u[]`; asked of `s1g[]`
 * (r195 EQUIV-2: emit_dfa.c's `gtbl` spelled it by hand). */
bool pcrec_dfa_gseed_varies(const Dfa *d)
{
    for (int u = UPC_PLAIN + 1; u < d->natoms; u++)
        if (d->s1g[u] != d->s1g[UPC_PLAIN]) return true;
    return false;
}

/* Does a search start in a state the one-byte seed family `s1u[]` does not
 * name: a boundary `s0` that is not the interior one, or a PRIMED machine,
 * whose start is its start-index column's ([CHECKERS] U2e, checkers.md
 * §3.10's dead-start row; r164 R-6: the column's own accessor,
 * `pcrec_dfa_seed_rows`)? `pcrec_dfa_start_from_context` is it plus mechanism 4;
 * `start_pinned_assert_routing` reads it alone, since P3 covers `s1u[]` and
 * nothing past it (lane pinproof). */
bool pcrec_dfa_start_beyond_seed(const Dfa *d)
{
    return pcrec_dfa_boundary_start(d) || pcrec_dfa_seed_rows(d) > 1;
}

/* Is the boundary start `s0` a state the interior one-byte start `s1u[PLAIN]`
 * is not (a start-of-subject node)? The first term of
 * `pcrec_dfa_start_beyond_seed`, asked ALONE by a reader whose primed case
 * is its decline row's to refuse (`cc_entry`, the `cover-entry` row: a
 * reader that asked the primed term too would make the row's decline
 * non-load-bearing, its deletion plants S4301/S4421 green; lane u3s1). */
bool pcrec_dfa_boundary_start(const Dfa *d)
{
    return d->s0 != d->s1u[UPC_PLAIN];
}

/* Does this machine's start depend on the left context at all: mechanism 4's
 * seeding, or a start beyond the seed (`pcrec_dfa_start_beyond_seed`: a boundary
 * `s0` that is not the interior one, which the seeded form honours by
 * starting in `s0` at `search_from == 0` alone, or a PRIMED machine)? The
 * search routes' machines never have the boundary `s0` (no `\G`, and a start
 * anchor only with the `present` row, `start_pinned_assert_routing`) but a primed one does
 * reach them; the find-all iterator's retry machine, run at any position,
 * may have either. The one derivation the seed form and the seed
 * table's dead-cell readers share. */
bool pcrec_dfa_start_from_context(const Dfa *d)
{
    return pcrec_dfa_needs_seed(d) || pcrec_dfa_start_beyond_seed(d);
}

/* Does a search from an INTERIOR position (`startpos > 0`) start in a state
 * that depends on its left context: the one-byte family varies
 * (`pcrec_dfa_needs_seed`) or the machine is primed (more than one
 * start-index row)? `pcrec_dfa_start_from_context` without the boundary
 * `s0` term: the prefilter's start-accept proof asks every seed cell under
 * it (r189 F4: emit_dfa.c spelled it by hand). */
bool pcrec_dfa_interior_seeded(const Dfa *d)
{
    return pcrec_dfa_needs_seed(d) || pcrec_dfa_seed_rows(d) > 1;
}

/* [CHECKERS] u2efix (r164 R-1, at the class level) EVERY interior start dead:
 * no row of the start-index column starts any context atom live, so no
 * search from `startpos > 0` (forward) and no reverse scan from an end with
 * a character to its right can start. Row 0 alone is `s1u[]`, which is the
 * whole answer on a machine without a primed column. */
bool pcrec_dfa_interior_dead(const Dfa *d)
{
    const int rows = pcrec_dfa_seed_rows(d);
    for (int row = 0; row < rows; row++)
        for (int u = 0; u < d->natoms; u++)
            if (seed_cell(d, row, u) >= 0) return false;
    return true;
}

/* [NEVER-MATCH] True when the unanchored pair (forward `fd`, reverse `rd`)
 * proves the pattern matches nothing: no forward accept, or EVERY start of
 * either machine dead (`s0` and every start-index column cell). Every start,
 * not `s0` alone: the reverse machine's `s0` is "no character to the right
 * of the match", and a pattern ending in a lookahead that needs one
 * (`z(?=a)`) has a dead `s0` and live seeds ([UCP] U2); on a PRIMED reverse
 * machine (a product lookahead is consumed-side in reverse) row 0 can be
 * dead too while a later column row is live (`z(?=ab)`, r164 R-1: the
 * reverse half read `s1u[]` only). One derivation for the empty LOCATE row
 * on the unanchored route (`unanch_start`, src/gen/emit_dfa.c) and the
 * `never_matches` fact (src/facts/kset.c). */
bool pcrec_dfa_pair_matches_nothing(const Dfa *fd, const Dfa *rd)
{
    if (pcrec_dfa_accepts_nowhere(fd)) return true;
    if (fd->s0 < 0 && pcrec_dfa_interior_dead(fd)) return true;
    return rd->s0 < 0 && pcrec_dfa_interior_dead(rd);
}

/* [CHECKERS] U2c-3 the start-index column's accessor (internal.h). */
int pcrec_dfa_seed_of(Ctx *cx, const Dfa *d, int row, int u)
{
    const int nrows = d->seedcol ? d->nprime : 1;
    DFA_INVARIANT(cx, row >= 0 && row < nrows && u >= 0 && u < d->natoms,
                  "a start-index column read outside its rows or atoms");
    return seed_cell(d, row, u);
}

/* A seed-image cursor before the first cell of `d` (internal.h, arch RM-1):
 * every start-index column row of every atom; `_g` adds the `\G` family's
 * cell per atom. Two constructors, not a flag: a start-readers row counts
 * calls by name, so `+pcrec_dfa_seed_iter_g` binds "reads s1g". */
PcrecSeedIter pcrec_dfa_seed_iter(const Dfa *d)
{
    return (PcrecSeedIter){ .u = 0, .k = -1, .rows = pcrec_dfa_seed_rows(d) };
}

PcrecSeedIter pcrec_dfa_seed_iter_g(const Dfa *d)
{
    PcrecSeedIter it = pcrec_dfa_seed_iter(d);
    it.with_g = true;
    return it;
}

/* Steps the cursor to the next start cell, atom-major with the `\G` cell
 * after its atom's rows; false past the last atom. */
bool pcrec_dfa_seed_iter_next(Ctx *cx, const Dfa *d, PcrecSeedIter *it)
{
    const int per = it->rows + (it->with_g ? 1 : 0);
    if (++it->k >= per) { it->k = 0; it->u++; }
    if (it->u >= d->natoms) return false;
    it->gstart = it->k == it->rows;
    it->row    = it->gstart ? 0 : it->k;
    it->state  = it->gstart ? d->s1g[it->u] : pcrec_dfa_seed_of(cx, d, it->row, it->u);
    return true;
}

/* [CHECKERS] U3 3d-B R-2 THE FACT `s0-fresh` of a primed forward machine `d`
 * over its priming table `pt`: at every configuration the forward scan can
 * reach in which its state is `s0`, the start-index column's cell for that
 * configuration's priming row and last byte's class is `s0` too, so a fresh
 * start there IS the running state (restart theory REVISION 2 §3.2: it
 * implies EN). A configuration is (forward state, priming row, class of the
 * last byte, or none), explored from every entry the scan can take (`s0`,
 * row 0, no byte, at position 0; for every reachable priming row and every
 * byte after it, the column's cell at the row that byte leads to) and stepped
 * by every joint (forward class, priming class) of a byte. Read on the
 * machine's final numbering, before any pass rewrites `tr` (the call site,
 * `pcrec_build_min_dfa`). BOUNDED BY A COMPARE AGAINST PCREC_MAX_TABLE_ENTRIES
 * (r208 FACT-2: a per-call compare, not an accumulated charge): the walk's
 * whole configuration space (states x rows x (classes + 1)) plus the start
 * enumeration (rows x 256), before walking; over it the walk answers FALSE,
 * which declines (never wrong; `pcrec_dfa_s0_fresh_over_budget`). The space
 * is a product, so a machine whose states and rows are correlated can exceed
 * the bound while its reachable configurations are few (FACT-1; charging the
 * configurations the walk visits is checkers.md's open row `s0-fresh-charge`). */
/* The walk's BUDGET EXIT (r208 FACT-1): its whole configuration space plus
 * the start enumeration exceeds PCREC_MAX_TABLE_ENTRIES, so the walk answers
 * false without walking (a decline, never wrong). One home for the compare:
 * the walk reads it, and the build's trace reports it (`s0_fresh=budget`). */
bool pcrec_dfa_s0_fresh_over_budget(Ctx *cx, const Dfa *d, const PcrecPrime *pt)
{
    if (d->s0 < 0) return false;
    const long long nrow = pt->nrows, nlast = (long long)d->ncls + 1;
    const long long space = (long long)d->n * nrow * nlast;
    const long long limit = pcrec_limit_value(cx, PCREC_LIMIT_ID(PCREC_MAX_TABLE_ENTRIES));
    return space + nrow * 256 > limit;
}

bool pcrec_dfa_s0_fresh(Ctx *cx, const Dfa *d, const PcrecPrime *pt)
{
    if (d->s0 < 0) return true;              /* the scan never holds `s0` */
    if (pcrec_dfa_s0_fresh_over_budget(cx, d, pt)) return false;
    const long long nrow = pt->nrows, ncl = d->ncls, nlast = ncl + 1;
    const long long space = (long long)d->n * nrow * nlast;
    /* the joint byte classes, one representative byte each */
    int rep[256], nrep = 0;
    for (int b = 0; b < 256; b++) {
        int k = 0;
        while (k < nrep && !(d->clsmap[rep[k]] == d->clsmap[b]
                             && pt->clsmap[rep[k]] == pt->clsmap[b])) k++;
        if (k == nrep) rep[nrep++] = b;
    }
    Scope sc = pcrec_scope_open(&cx->arena);
    uint8_t *seen = pcrec_scope_calloc(&sc, (size_t)space, 1);
    int *queue = pcrec_scope_malloc(&sc, (size_t)space * sizeof *queue);
    uint8_t *rowseen = pcrec_scope_calloc(&sc, (size_t)nrow, 1);
    int *rows = pcrec_scope_malloc(&sc, (size_t)nrow * sizeof *rows);
    long long qn = 0, rn = 0;
#define FRESH_PUSH(st_, r_, l_) do { \
        long long key_ = ((long long)(st_) * nrow + (r_)) * nlast + (l_); \
        if ((st_) >= 0 && !seen[key_]) { seen[key_] = 1; queue[qn++] = (int)key_; } \
    } while (0)
    rows[rn++] = 0; rowseen[0] = 1;              /* the reachable priming rows */
    for (long long i = 0; i < rn; i++)
        for (int q = 0; q < pt->ncls; q++) {
            int r2 = pt->tr[(size_t)rows[i] * (size_t)pt->ncls + (size_t)q];
            if (!rowseen[r2]) { rowseen[r2] = 1; rows[rn++] = r2; }
        }
    FRESH_PUSH(d->s0, 0, ncl);                   /* position 0: no byte before */
    for (long long i = 0; i < rn; i++)
        for (int b = 0; b < 256; b++) {
            int r = pt->tr[(size_t)rows[i] * (size_t)pt->ncls + pt->clsmap[b]];
            int c = d->clsmap[b];
            FRESH_PUSH(pcrec_dfa_seed_of(cx, d, r, d->catom[c]), r, c);
        }
    bool fresh = true;
    for (long long h = 0; h < qn && fresh; h++) {
        const long long key = queue[h];
        const int last = (int)(key % nlast), r = (int)(key / nlast % nrow);
        const int st = (int)(key / nlast / nrow);
        if (st == d->s0 && last < ncl && pcrec_dfa_seed_of(cx, d, r, d->catom[last]) != d->s0) {
            fresh = false;
            break;
        }
        for (int k = 0; k < nrep; k++) {
            const int b = rep[k];
            FRESH_PUSH(d->st[st].tr[d->clsmap[b]],
                       pt->tr[(size_t)r * (size_t)pt->ncls + pt->clsmap[b]], d->clsmap[b]);
        }
    }
#undef FRESH_PUSH
    pcrec_scope_close(&sc);
    return fresh;
}

/* [CHECKERS] U2e the decline readers' declared rows (internal.h
 * `PcrecDeclineSite`; checkers.md §3.10's seed-site table): each site's
 * HAZARD, as the member of the machine-fact record that states it.
 * `primed`: the start depends on more than the byte before (a one-byte
 * seed is wrong); `resolves`: the reverse machine owes a RESOLVE phase
 * below `search_from`; `dist_accepts`: an accept's position is not the
 * match end. A new site is a row; no site tests a fact by hand. */
/* [CHECKERS] U2e-2 R5 (checkers.md (g)(1)): a row's hazard is a SET of
 * facts (a bit mask over the record's members; a single-fact row is a
 * singleton, its text and answers unchanged); the site declines when any
 * member holds. `dfact_rows[]` is each bit's member, asked in bit order. */
enum { DFACT_PRIMED = 1u << 0, DFACT_RESOLVES = 1u << 1,
       DFACT_DIST_ACCEPTS = 1u << 2, DFACT_TAGGED = 1u << 3,
       DFACT_S0_STALE = 1u << 4 };
/* `tagged` (D164 B3): the accept value is a mark-distance set, so an
 * accept's position is not the match end either (U2e-2 R7: `cc_unmarked`'s
 * hand test joined `cover-accept`'s set).
 * DECLARED WITHOUT A PLANT ([U3-CHECKDEBT] 1, r195 NEWCHECKS-3; fence
 * corrected r198 WITNESS-1): this bit has NO witness and none can be built
 * today. `cover-accept`'s only reader is known.c `cc_unmarked` (C5). A tagged
 * machine (the `Job` machines swapped for the lowered set, compile.c) is made
 * only for the `rev-end` form, and LOCATE's first-match order
 * (src/gen/emit_dfa.c `cand_rows[]`: `rev-end` before `cover`) plus the swap's
 * own `pcrec_revend_form_asked` gate keep a cover ask off it: a tagged
 * artifact reads `rev-end`, never `cover`. (C1 `finisher-dfa` is NOT the
 * fence: it never reads the rev-end form, and holds on a tagged artifact.) An
 * ask made before the swap reads the untagged machine (`cover_key_holds`). A
 * reorder of those two rows, or a cover ask after the swap, is what would give
 * the bit a population. Measured 2026-12-08 on this tree: `cover-accept` asked
 * 1,076 times over the 6,137 distinct `.rxt` patterns, default and
 * `--harness=kit-proof`, every time with `tagged` false; and a tripwire plant
 * (abort on a tagged ask) fired 0 times over about 31k compiles (r198
 * TAGTRIP: 6,142 distinct patterns x {default, kit-proof, product lever}, plus
 * 916 end-pinned patterns x 14 arms). The bit stays as the guard of a future
 * route that asks the cover over a tagged machine; the plant that empties the
 * row (S4422) is not per-bit and is not meant to catch this one. */
static bool dfact_tagged(const Dfa *d) { return d->tagged; }
/* [CHECKERS] U3 3d-B `s0-stale`: PRIMED and `s0-fresh` not proved
 * (`PcrecDfaFacts.s0_fresh`, `pcrec_dfa_s0_fresh`): a FRESH restart there can
 * drop a thread a minimization merge carries in `s0` (restart theory
 * REVISION 2 §3.3, ADMIT's `move, FRESH` row without EN; F-4's witnesses). */
static bool dfact_s0_stale(const Dfa *d) { return pcrec_dfa_primed(d) && !d->facts.s0_fresh; }
static bool (*const dfact_rows[])(const Dfa *) = {
    pcrec_dfa_primed, pcrec_dfa_resolves, pcrec_dfa_dist_accepts, dfact_tagged,
    dfact_s0_stale,
};
/* [CHECKERS] U3 step 1 FOLD-FAMILY (2) ONE-DECLINE-TABLE (r175 GENERAL-5,
 * ruling R-2): `witness` is each site's answer witness, the cells
 * tests/lookaround/run_product_emit.sh reads (it holds no list of its own):
 * one `entry|subject|startpos|answer|pattern` line per cell (entry s =
 * `_search`, m = `_match`; the answer libpcre2 10.46's; the subject read
 * with printf %b), compiled under the lever; deleting the site moves the
 * witness's answer (or refuses its compile). Or the declared kind `cost`: a
 * site that declines on PRICE, no answer red by construction. The runner
 * also GENERATES each witnessed row's deletion plant from this table (the
 * row's fact set emptied). TEST DATA HELD IN C, read by no C code: the
 * column lives where the site does, so a new site cannot land without its
 * witness (the runner's tie reds an empty one). */
static const struct {
    const char *name;
    unsigned    facts;     /* DFACT_* bits */
    const char *witness;   /* its answer cells, or "cost" (above) */
} decline_rows[PCREC_DSITE_N] = {
    /* reseed (U3 3d-B): the HAZARD is a fresh restart on a primed machine
     * whose `s0` carries an in-flight thread (fact `s0-fresh` fails); the
     * witnesses are F-3's and F-4's fact-FAILS rows, which the restart rows
     * (`handoff-reentry`, `run-pinned[-bounded]`) would serve if admitted */
    [PCREC_DSITE_RESEED]        = { "reseed",        DFACT_S0_STALE,
        "s|?zqXbzqXc|0|3,9|(?<=zq)(?<!bzq)X(?:bzqX)*c\n"
        "s|?YZQWbYZQWx|0|5,11|(?<=YZQW)(?<!bYZQW)(?:bYZQW)*[^b]\n"
        "s|XYZbcXYZd|0|0,9|(?<!bc)XYZ(?:bcXYZ)*d" },
    /* window-reseed (U3 3d-B): a PRICE, not a hazard: a primed reseed costs a
     * `before`-byte walk the kit's window choice cannot see (D157: no fact
     * crosses the seam unasked); emptied, it moves no answer and (since
     * K186: the RE-SEED alternatives read the keyed rows' own declines) no
     * refusal, only NEXT stamps (`handoff` -> `offset-set`): its net is
     * run_product_emit.sh's STAMPS section, plant S4489 (r208 CHECK-3) */
    [PCREC_DSITE_WINDOW_RESEED] = { "window-reseed", DFACT_PRIMED,
        "cost" },
    [PCREC_DSITE_PINNED]        = { "pinned",        DFACT_PRIMED,
        "s|abc|2|3,3|(?<!ab)c*" },
    /* landing (lane landproof): a checker context byte `x` OUTSIDE the
     * first-byte set; the NEXT block lands on `x` and `s0` alone misses the
     * fresh "after x" state */
    [PCREC_DSITE_LANDING]       = { "landing",       DFACT_PRIMED,
        "s|xa|0|1,2|[ab](?:c(?<=xac)|)\n"
        "s|zxacb|0|2,3|[ab](?:c(?<!xac)|)" },
    [PCREC_DSITE_SCAN_HEAD]     = { "scan-head",     DFACT_PRIMED,
        "m|abxxxxxxxx|2|10|(?<=ab)x{8}" },
    /* (g)(1): a one-byte seed at `n`/`n - 1` (`revend_seed_state`), wrong
     * on a primed `rdfa` (a lookahead-only product, `z(?=ab)`). Its second
     * member, `resolves`, was deleted by u2e2b6 (r174 GENERAL-4): since (d)
     * every reverse form over a resolves machine, rev-end's included, carries
     * the switch, the twin and the edge, so rev-end on it answers right */
    [PCREC_DSITE_REV_END]       = { "rev-end",       DFACT_PRIMED,
        "s|xxa\\n|0|1,3|x(?=a\\n)a$" },
    /* cover-entry (r175 GENERAL-1): a negative lookbehind keeps row 0 of the
     * start-index column live */
    [PCREC_DSITE_COVER_ENTRY]   = { "cover-entry",   DFACT_PRIMED,
        "s|xya|0|-|(?<!xy)a\n"
        "s|abc|0|-|(?<!ab)c" },
    [PCREC_DSITE_COVER_ACCEPT]  = { "cover-accept",  DFACT_DIST_ACCEPTS | DFACT_TAGGED,
        "s|aabc|0|1,3|a(?=bc)b?" },
    /* (a) [r167 D9, r168 B3]: the landmark verify on a primed `adfa` would
     * prime from every seed (O(seeds x before)); declined at the BUILD gate */
    [PCREC_DSITE_LANDMARK]      = { "landmark",      DFACT_PRIMED,
        "cost" },
    /* hat-reseed (U3 3d-B): a PREMISE, the DFA hat's reseed is the ONE-BYTE
     * seed (`dfa_reseed_exact`), wrong on a primed multi-atom machine; its
     * witness is fact-FAILS, so RESEED still declines the earlier restart
     * rows and the hat is what a deleted row would reach. Emptied (S4482),
     * the red is NOT an answer: pcrec emits C that gcc rejects (the hat reads
     * `<m>_seed_state`, never emitted on a primed machine; r208 CHECK-5). A
     * premise breach should be pcrec's internal error instead (PLAN, trigger:
     * the next touch of `dfa_reseed_exact`; checkers.md's open list). */
    [PCREC_DSITE_HAT_RESEED]    = { "hat-reseed",    DFACT_PRIMED,
        "s|XYZbcXYZd|0|0,9|(?<!bc)\\bXYZ(?:bcXYZ)*d" },
};

bool pcrec_dfa_site_declines(const Dfa *d, PcrecDeclineSite site)
{
    for (unsigned b = 0; b < sizeof dfact_rows / sizeof dfact_rows[0]; b++)
        if ((decline_rows[site].facts >> b & 1u) && dfact_rows[b](d)) return true;
    return false;
}

const char *pcrec_dfa_site_name(PcrecDeclineSite site)
{
    return decline_rows[site].name;
}

bool pcrec_dfa_seedcol_has_dead(const Dfa *d)
{
    if (!d->seedcol) return false;
    for (int row = 0; row < d->nprime; row++)
        for (int u = 0; u < d->natoms; u++)
            if (seed_cell(d, row, u) < 0) return true;
    return false;
}

/* [CHECKERS] r161 SIMULATE-2 `primed` IS THE MACHINE'S FACT, read off its
 * built start-index column (internal.h): some row past 0 starts some atom
 * in a different state than row 0. Read, not stored, so minimization's and
 * the scan-edge pass's remaps (which can merge two start states) need no
 * second writer. O(rows x atoms). */
bool pcrec_dfa_primed(const Dfa *d)
{
    /* a DECLINED machine has no column: its landing released the arena the
     * column lived in (`pcrec_decline_framed`), and no reader asks it anything */
    if (d->overflowed) return false;
    for (int i = d->natoms; d->seedcol && i < d->nprime * d->natoms; i++)
        if (d->seedcol[i] != d->seedcol[i % d->natoms]) return true;
    return false;
}

/* [CHECKERS] U2b PR-4's accessors (internal.h). */
bool pcrec_dfa_view_accept(const Dfa *d, int s, int u)
{
    return d->st[s].up[u].accept != 0;
}

int pcrec_dfa_view_adist(const Dfa *d, int s, int u)
{
    return d->st[s].up[u].adist;
}

int pcrec_dfa_view_edge(const Dfa *d, int s, int u)
{
    const DView *v = &d->st[s].up[u];
    if (v->edge) return v->edge - 1;
    return v->accept ? v->adist : -1;
}
