/* Per-pattern engine selection (docs/design/backtracking_vm/engine_m4.md §5).
 *
 * Before [M4.5b] this was one `if` inline in compile.c's driver, and it chose
 * between the two DFA SHAPES (ENG_UNANCH vs ENG_ATTEMPT) rather than between
 * ENGINES. §5.1 moves the engine question into a pass with a registered-
 * analysis table, which is `analyses[]` below: each row answers "which
 * engines can still compile this pattern", the pass ANDs their masks, and
 * the first row with a reason against the DFA supplies the diagnostic. WHO
 * FINISHES a match, given that, is a second table, `finisher_rows[]`.
 *
 * **[TOUR-5] (2026-09-20) THE REWRITE HALF OF THAT SOCKET IS DELETED** (r61
 * F2; docs/dev/reviews/2026-09-20-frank-tour.md). §5.2 also designed a
 * `discharge` hook — a semantics-preserving REWRITE that makes a forcing no
 * longer apply, `(abc)\1` expanded to `abcabc` being the motivating case —
 * and wrapped the analysis loop in a bounded FIXPOINT to drive it. In three
 * years nothing registered one, and each of the two candidate customers
 * declined for a reason recorded at its own site: the free atomic discharge
 * (docs/design/atomic_groups_design.md §5.4, now src/core/compile.c's line
 * since [DD-14] wave G) and possessification (`run_possessify` below). The
 * fixpoint's rewrite arm could not have served one anyway — it set a local
 * `rewrote` flag without publishing a new root, so the first registered hook
 * would have spun the bound against a verdict it could not move. D77 (no
 * mechanism ahead of a measured need): the table stays and the analysis runs
 * ONCE. engine_m4.md §5.2 keeps the design record, and docs/dev/plan.md's
 * [ENG-CUT] row owns building the plumbing when a rewrite first needs it.
 *
 * WHAT FORCES THE VM TODAY (§5.3's table, restricted to constructs that have
 * a producer): TWO rows — "capturing group with captures REQUESTED", and
 * `\K` ([M6.2] wave E).
 *
 * **THE PARAGRAPH THAT USED TO STAND HERE SAID "EXACTLY ONE ROW", AND ITS
 * REASON EXPIRED RATHER THAN BEING WRONG.** It ran: every other VM_ONLY row
 * in the registry is gated by a module with no producer (§9.1), so the parser
 * refuses those patterns long before selection runs and this pass can never
 * see one — which is also why SR-8's flip is smaller than its row implies
 * (ZERO currently-refused constructs become compilable when the VM exists).
 * Module `assertions` now HAS a producer and `\K` is its VM_ONLY row
 * (src/parse/registry.c), so the premise no longer holds and two other
 * statements in this file move with it: SR-8's flip has its first member, and
 * the `--engine=dfa` refusal's second text (`refuse_dfa`) stops being empty by
 * population. Both are annotated where they are stated.
 *
 * [M4.7a]: SR-8's consuming socket is deliberately NOT built here yet — zero
 * producers means zero customers (D18/OS-0/D53's standing "earn its axis"
 * discipline). tests/registry/registry_check.c's check_engine_capability_
 * tripwire is what stands in for it: it asserts every VM_ONLY-masked
 * RS_MODULE row has no wired producer, so the day a module wires the first
 * one, THAT check fails and names this file as the thing to build before the
 * producer lands, not after. **IT FIRED ON `\K`, WHICH IS THE DAY IT WAS
 * WRITTEN FOR** — see that check for what wave E did to it, and why the
 * answer was to give it a NAMED, ARGUED exception rather than to delete it.
 *
 * THE TRIGGER IS THE REQUESTED OUTPUT, NOT THE PRESENCE OF A `(` (§5.3, the
 * correction to the freeze document's candidate (b)). `a(b|c)+d` compiled
 * with --no-captures is capture-free WORK and stays on the DFA forever; the
 * same pattern compiled by default (D42.1: captures ON) wants group offsets
 * and therefore needs an engine that can produce them.
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "core/internal.h"
#include "opt/mark_finish.h"
#include "opt/scan_choice.h"

/* One row's whole answer, returned by its `forces`: which engines can still
 * compile the pattern (an ENGM_* mask), the construct that decided it and its
 * pattern offset (read only where the mask excludes an engine), and `value`,
 * the row's own verdict, which only a row with a `rec` column states (the
 * `captures` row's CAPV_*; 0 is UNWRITTEN there, never an answer; that row's
 * construct is read where a group can be set, though its mask excludes none). */
typedef struct {
    unsigned      mask;
    const char   *why;
    size_t        pos;
    unsigned char value;
} RowAnswer;

/* The answer of a row that constrains nothing. */
#define ROW_NO_CONSTRAINT ((RowAnswer){ .mask = ENGM_DFA | ENGM_VM })

/* WHO KEEPS A ROW's ANSWER beyond the AND of the masks (register row 54,
 * docs/dev/guide/architecture.md part 3): the `rec` column. The analysis
 * loop stores a recorded row's answer under its own value here, so a reader
 * takes it from the record and never re-asks the row's predicate. Each slot
 * is written by exactly ONE row, and the loop refuses any other count. */
typedef enum {
    REC_NONE,       /* read through its mask and its why alone */
    REC_CAPTURES,   /* `.value`: `EngineFit.caps_verdict` and its readers */
    REC_ISLAND,     /* `.mask`, `.why`, `.pos`: `island_refusals[]`, `Ctx.island_route` */
    REC_N
} RowRec;

/* One row of §5.2's analysis table: a named rule that answers which engines
 * can still compile a given pattern, plus the flag the `--engine=dfa`
 * refusal needs to word itself. [TOUR-5] removed the `discharge` rewrite
 * hook (see the file header). */
typedef struct {
    const char *name;
    /* Does this construct force an engine, and where? */
    RowAnswer (*forces)(Ctx *cx, const Ast *a);
    /* [M6.4.2 / D67 contract note 1] IS THIS ROW NODE-DERIVED?
     *
     * Two kinds of forcing remain after SR-8 and the `--engine=dfa` refusal
     * has to tell them apart. `forces_captures` is REQUEST-derived — a
     * property of the generation REQUEST, with no registry row behind it —
     * and its refusal names `--no-captures`, which is a real way out because
     * the caller asked for captures merely by not passing the flag.
     * `forces_registry` is NODE-derived, and there is NO flag that makes a
     * `\K` or an atomic pattern DFA-compilable, so advising one is a lie.
     *
     * The defect this closed: `--engine=dfa '(a)\Kb'` answered that the
     * pattern requires captures and to pass --no-captures — advice that does not help, because `\K` still
     * forces the VM after the captures are gone. */
    bool        node_derived;
    /* [CHECKERS] r170 MEMSTRUCT-2: IS THIS ROW's WHY THE ONE WHY WALK's?
     * True for a node-derived row whose explanation names the walk's node
     * (`pcrec_select_engine`, checkers.md (e)) rather than its own `why`; a
     * row true here may leave `why` unwritten (`attempt-look` names none).
     * Only a node-derived row is ever true. */
    bool        why_from_walk;
    /* who keeps this row's answer (`RowRec`) */
    RowRec      rec;
} EngineAnalysis;

/* ---- the one registered analysis: captures ---- */

/* engine_m4.md §5.3 row 1. Note what this does NOT look at: it does not walk
 * the AST hunting for A_CAP, it asks whether the artifact will PROMISE group
 * offsets. Those are the same set by construction — A_CAP nodes exist iff
 * cx->want_caps was true at parse time (parse.c's capturing-`(` hook) — but
 * asking the question the design's way keeps the trigger honest if a future
 * construct produces capture slots without an A_CAP node. */
/* [ENG-TDFA] RF-2 THE ROW STATES ITS OWN VERDICT: each exit below returns
 * its `value` (NONE / DEAD / FIXED / MOVING / LIVE), which the analysis loop
 * keeps (`REC_CAPTURES`); nothing beside the row re-derives one (r231 F1).
 * THE ROW DOES NOT VOTE: its mask excludes no engine. A group that can be set
 * is a reason for the VM (FIXED, MOVING, LIVE: the same text and offset), and
 * which engine finishes in spite of it is `finisher_rows[]`'s question. */
static RowAnswer forces_captures(Ctx *cx, const Ast *a)
{
    if (!cx->want_caps || cx->ncap == 0)
        return (RowAnswer){ .mask = ENGM_DFA | ENGM_VM, .value = CAPV_NONE };
    /* [DD-14 wave G] THE DEAD-CAPTURE ELISION, and it is the one place this
     * row looks at the TREE — through the E1 kind mask's live-capture bit
     * ([PATFACTS] step 3.2), so `a` itself goes unread.
     *
     * The paragraph above says this analysis deliberately does not hunt for
     * `A_CAP`, because the question is whether the artifact will PROMISE group
     * offsets. That is still the question and the answer has not changed: the
     * artifact promises them either way, and `dfa_artifact_ncaps` is what
     * makes the DFA able to. What this line adds is the second half nobody had
     * to ask while every promised group was writable — CAN A MATCH EVER SET
     * ONE? A group whose only occurrence sits under a zero-count repeat has no
     * emitted instruction that assigns it, and a subroutine call to it is
     * capture-transparent (§3.1, MEASURED through the live ovector), so the
     * honest value of every pair it promises is PERMANENTLY UNSET. An engine
     * that cannot record captures can promise that perfectly well.
     *
     * THIS IS THE SPECIMEN'S WHOLE STORY. The RFC 5322 email pattern factored
     * with `(?&name)` calls has four named definitions under `{0}`, all four
     * dead; without this line it forces the VM, and with the VM it loses the
     * prefilter (~23x on a no-`@` megabyte), the rungs (a STEPS give-up where
     * the DFA answers in 4 ms) and a frame per iteration. With it, and with
     * every call SPLICED, the pattern compiles to the same DFA the
     * hand-inlined original does.
     *
     * IT IS NOT GATED ON THERE BEING A CALL, and that costs something honest:
     * `(a){0}b` and `^(?(DEFINE)(?<w>x))a$` carry no call at all and move from
     * the VM to the DFA too. Gating would have made this a `recursion` special
     * case for a fact that is not about `recursion`. The identity gate names
     * the affected call-free patterns rather than filtering them. */
    (void)a;
    if (!(pcrec_fact_kinds(cx) & PF_KIND_LIVE_CAPTURE))
        return (RowAnswer){ .mask = ENGM_DFA | ENGM_VM, .value = CAPV_DEAD };
    const GroupOffsets *go = pcrec_fact_group_offsets(cx);
    return (RowAnswer){ .mask = ENGM_DFA | ENGM_VM, .why = "capture group",
                        .pos = cx->first_cap_pos,
                        .value = pcrec_group_offsets_resolved(go) ? CAPV_FIXED
                               : !pcrec_mark_finish_unserved(go)  ? CAPV_MOVING
                                                                  : CAPV_LIVE };
}

/* ---- SR-8: THE GENERIC ENGINE-CAPABILITY CONSULTATION ([M6.4.2], D67) ----
 *
 * ONE analysis over every module-produced node's own registry row, replacing
 * the per-construct `forces_kreset` that stood here.
 *
 * WHAT IT REPLACES AND WHY THE REPLACEMENT IS THE RIGHT SHAPE NOW. [M4.7a]
 * declined to build this on D18/OS-0/D53's earn-its-axis discipline: zero
 * VM_ONLY rows had producers, so a generic column consultation would have been
 * machinery designed at sample size zero. [M6.2] wave E wired the first (`\K`)
 * and answered it with a bespoke row plus a NAMED exception in
 * `tests/registry/registry_check.c`'s tripwire — and that tripwire's own text
 * said what to do next, in advance: *"If a SECOND construct arrives here, do
 * not add a second exception: two is when the generic consultation has earned
 * its axis and SR-8 is the right build."* `(?>` is the second. D67 rules the
 * build; this is it, in the shape D55 specified.
 *
 * THE MECHANISM, and every clause of it is load-bearing:
 *
 *   - A module's PRODUCER stamps each node it creates with the registry row it
 *     was dispatched on (`Ast.reg`, `pcrec_ast_stamp`). The row — not a copy of
 *     its `engines` mask, because a copied mask is a second home for a registry
 *     fact and because `why`'s text has to come from the row anyway.
 *   - This analysis ANDs `pcrec_ast_engines()` over the tree. An UNSTAMPED node
 *     contributes ANY_ENGINE (an unstamped A_LOOK is the exception: a loud
 *     internal error, plant S3719), so a forgotten stamp fails in the UNSOUND
 *     direction ON PURPOSE (D67 contract note 2): what catches it is the
 *     generic tripwire — every VM_ONLY row with a producer must refuse
 *     `--engine=dfa` BY NAME — and not a lucky default. Sabotage row S96.
 *   - It runs over the POST-DISCHARGE tree, which is the whole reason it can
 *     be a per-ROW column at all while the answer is per-PATTERN. `(?>` is
 *     genuinely VM-only for `(?>a|ab)c` and genuinely not for `[^"]*+"`; the
 *     column cannot be made true by editing it (that is the first evidence it
 *     has ever had in BOTH directions), and `pcrec_discharge_atomic` DELETES
 *     the node before this runs, so the column stays a conservative per-row
 *     fact and the tree says the per-pattern answer.
 *
 * WHY IT WALKS THE TREE rather than reading a parse-time counter — the same
 * reason `forces_kreset` did, generalised: the socket exists for REWRITES that
 * DISCHARGE a forcing, and a counter would keep saying VM after one deleted the
 * node. `why_pos` is that node's own `Ast.reg_at` ([K110]): the offset rides
 * the node from the parse, so a rewrite that deletes an earlier DFA-excluding
 * node (the discharge above, a spliced call) cannot leave it naming that
 * node's offset.
 *
 * WHAT DOES *NOT* RETIRE INTO IT: `forces_captures` (D67 contract note 1). That
 * row is REQUEST-derived — a property of the generation request, with no
 * registry row behind it — so two kinds of forcing remain, request-derived and
 * NODE-derived, and `refuse_dfa` below has to tell them apart. */

/* ---- [CHECKERS] U1 THE ENGINE ANSWER PER NODE: `engine_answer_rows[]` ----
 *
 * checkers.md §2.3 (S7, CHAIN->TABLE): one first-match table of the nodes
 * whose REGISTRY STAMP IS CONSERVATIVE, each answering the node's engine mask
 * instead, and a fallback row reading the stamp (`pcrec_ast_engines`: an
 * UNSTAMPED node claims both engines, D67 contract note 2). Walked by
 * `PCREC_FIRST_ROW`. COMBINING RULE: within one node the table is first-match
 * (one row answers); across nodes any node whose answer excludes the DFA
 * excludes it for the pattern (`forces_registry` answers the EARLIEST such
 * node's mask and names it; every excluding mask is ENGM_VM today, so this is
 * the AND of the masks); `analyses[]`' per-PATTERN rows then AND with that.
 * The atomic discharge needs no row: it DELETES the node before this walk.
 *
 * `splice` — A CALL CANNOT BE DELETED THE WAY `(?>` IS. `(?1)` is VM_ONLY as
 * a per-ROW fact (`^(a(?1)?b)$` is not regular), but deleting a call means
 * copying the callee's subtree into the tree at every site, which duplicates
 * its `A_CAP` nodes — `callgraph.c`'s "two programs for one group" hazard by a
 * third route — and before the emitter has said whether it wants the copy. So
 * the gap is closed by the LINKAGE: a `CALL_SPLICE` node is one whose callee
 * `src/opt/callgraph.c` has PROVED acyclic and small enough to inline, and
 * `src/ir/nfa.c` builds exactly that inlining; the node survives because the
 * VM emitter still needs it. THE POLARITY IS THE SAFE ONE only because the
 * graph runs FIRST: before `pcrec_callgraph_build`, `link` is the arena's
 * `CALL_SPLICE` — the UNSOUND value — so a reader who moves selection back
 * ahead of the graph gets a DFA artifact for a recursive pattern.
 *
 * `look-row` — an A_LOOK answers its LOWERING ROW's mask column (ctxnode.c's
 * `pcrec_look_rows`, read through `pcrec_look_row_of`): the ONE source of the
 * lookaround's VM_ONLY decision. The stamp stays the NAME and OFFSET carrier
 * (`syntax`, K110's `reg_at`), and the `stamp` row REFUSES an A_LOOK, so a
 * lookaround that misses `look-row` is a loud internal error, never the
 * stamp's equal mask answering in its place (review r143 F4). */
typedef struct {
    const char *name;
    bool      (*applies)(const Ast *a);
    unsigned  (*mask)(Ctx *cx, const Ast *a);
} EngineAnswerRow;

static bool     ear_splice(const Ast *a) { return a->k == A_CALL && a->u.call.link == CALL_SPLICE; }
static bool     ear_look(const Ast *a)   { return a->k == A_LOOK; }
static bool     ear_always(const Ast *a) { (void)a; return true; }
static unsigned ear_any(Ctx *cx, const Ast *a) { (void)cx; (void)a; return ENGM_DFA | ENGM_VM; }
static unsigned ear_row(Ctx *cx, const Ast *a) { return pcrec_look_row_of(cx, a)->mask; }
/* The `stamp` row's answer: the node's registry stamp (`pcrec_ast_engines`),
 * for every node no earlier row answers; an A_LOOK here is a lost `look-row`. */
static unsigned ear_stamp(Ctx *cx, const Ast *a)
{
    if (a->k == A_LOOK)
        pcrec_ctx_fail(cx, 0, "internal error: a lookaround reached the engine "
                       "verdict's stamp row");
    return pcrec_ast_engines(a);
}

static const EngineAnswerRow engine_answer_rows[] = {
    { "splice",   ear_splice, ear_any },
    { "look-row", ear_look,   ear_row },
    { "stamp",    ear_always, ear_stamp },
};

/* The engines node `a` admits: the first `engine_answer_rows[]` row's answer. */
static unsigned engine_answer(Ctx *cx, const Ast *a)
{
    return PCREC_FIRST_ROW(engine_answer_rows, r, r->applies(a))->mask(cx, a);
}

/* Sets *best to the EARLIEST DFA-excluding node in the user's pattern (least
 * `reg_at`), if any is earlier than the one it holds. The node, not its row:
 * its `reg` row carries the `why` text (D67: "why_pos/why from the first
 * DFA-excluding node's row") and its `reg_at` the offset ([K110]), so the two
 * are read off one node and cannot name different occurrences. EARLIEST BY
 * OFFSET, not first in walk order: the spines are walked right child first,
 * so walk order is the LAST construct of a concatenation, while
 * `RX_ENGINE_WHY` names the first one the user wrote. The whole tree is
 * visited (a DFA-excluding node does not end the walk); the verdict is
 * whether *best is non-NULL.
 *
 * [CHECKERS] U3 step 1 (PRODUCT-NODE-RECORD's second half, ruling R-1 (a)):
 * the walk is the generic visit's (`pcrec_ast_visit`, D10's iterative
 * spines), whose edges are exactly the ones this predicate needs, each for a
 * reason a new kind's author must re-answer there: every leaf (`A_BREF`,
 * `A_VAR`, `A_CALLOUT`, a registry row's VM_ONLY stamp) is read by the test
 * below and has nothing beneath it; a lookaround body IS descended (other
 * modules' constructs live there: `(?=(?>a))`'s A_ATOMIC must be found, the
 * lookaround's own exclusion being its lowering row's mask, `look-row`); an
 * `A_CALL` stops (the callee is visited at its own lexical position, and the
 * back edge would hang `(a(?1))`; forcing the prefilter off is
 * `pcrec_has_call`'s separate fact). Which node counts is ONE predicate,
 * `dfa_excludes_node`, never a second walk or a record read beside it (K190). */
typedef struct { Ctx *cx; bool attempt_form; const Ast **best; } EarliestDfaExcl;

/* Whether the DFA excludes node `a` from the pattern: its own engine answer
 * (`engine_answer_rows[]`: a spliced call and a lookaround answer their row,
 * every other node its stamp) lacks the DFA, or the pattern routes to the
 * attempt form (`attempt_form`: the scan forecast's answer,
 * `pcrec_scan_may_attempt`) and `a` is a `product`-row LOOKBEHIND, the one
 * node `attempt-look` narrows to the VM (the attempt machine cannot prime
 * it). THE ONE PREDICATE behind every name the selection gives
 * (`RX_ENGINE_WHY`, `--engine=dfa`'s refusal, the island's VM-excluding
 * refusals), so a lookaround the lowering table hosts on the DFA is never
 * named as the cause (K190: `(?<=foo)\Kbar` names `\K`). */
static bool dfa_excludes_node(Ctx *cx, const Ast *a, bool attempt_form)
{
    if (!(engine_answer(cx, a) & ENGM_DFA)) return true;
    return attempt_form && a->k == A_LOOK && a->u.look.behind
        && pcrec_look_is_product(cx, a);
}

static void earliest_dfa_excl_visit(void *ud, const Ast *a)
{
    EarliestDfaExcl *w = ud;
    if (dfa_excludes_node(w->cx, a, w->attempt_form)
        && (!*w->best || a->reg_at < (*w->best)->reg_at))
        *w->best = a;
}

/* `attempt_form` as `dfa_excludes_node` takes it; `forces_registry` passes
 * false (its verdict is the nodes' own answers; the attempt's narrowing is
 * `attempt-look`'s row), the ONE WHY walk the pattern's own. */
static void earliest_dfa_excluding(Ctx *cx, const Ast *a, bool attempt_form,
                                   const Ast **best)
{
    EarliestDfaExcl w = { cx, attempt_form, best };
    pcrec_ast_visit(a, earliest_dfa_excl_visit, &w);
}

/* Engine mask contributed by the first VM-only registry row reached in the
 * tree (earliest_dfa_excluding): ENGM_DFA|ENGM_VM (no constraint) if none, else
 * ENGM_VM with `why`/`pos` set to the row's own `syntax` text (or
 * "possessive quantifier" for an RK_QUANTSUFFIX row, whose `syntax` is an
 * EXAMPLE atom rather than the construct itself) -- the generic mechanism that
 * reproduces [M6.2] wave E's hand-written \K diagnostic byte for byte. */
static const char *node_why_text(Ctx *cx, const Ast *n, size_t *why_pos);

static RowAnswer forces_registry(Ctx *cx, const Ast *a)
{
    const Ast *n = NULL;
    earliest_dfa_excluding(cx, a, false, &n);
    if (!n) return ROW_NO_CONSTRAINT;
    RowAnswer r = { .mask = engine_answer(cx, n) };
    r.why = node_why_text(cx, n, &r.pos);
    return r;
}

/* The WHY a VM-bound node gives: its registry row's own `syntax` (or
 * "possessive quantifier"), at its `reg_at` in `*why_pos`. */
static const char *node_why_text(Ctx *cx, const Ast *n, size_t *why_pos)
{
    const RegRow *r = n->reg;
    /* An excluding node with no stamp has no name to give: an A_LOOK whose
     * row action skipped its stamp (its exclusion is its row's mask, not the
     * stamp's). Loud, never a NULL read (review r143 F6). */
    if (!r)
        pcrec_ctx_fail(cx, 0, "internal error: a DFA-excluding node carries no "
                       "registry stamp to name it");
    *why_pos = n->reg_at;
    /* THE TEXT IS THE ROW'S OWN `syntax`, which is what makes this generic
     * without inventing a per-construct sentence: it is the field whose whole
     * job is "how the construct is written", it is what `--list-syntax`
     * displays, and `\K`'s row spells it "\K" — so [M6.2] wave E's shipped
     * diagnostic ("\K requires the VM engine, which --engine=dfa excludes") is
     * reproduced BYTE FOR BYTE by the generic path that replaced its bespoke
     * analysis. That reproduction is D67's "same verdict, same position" made
     * checkable.
     *
     * ONE KIND IS DIFFERENT AND IT IS NOT AN EXCEPTION TO THE RULE, it is the
     * rule reading the field correctly. For a DOORWAY row the `syntax` IS the
     * construct (`(?>...)`, `\K`). For an RK_QUANTSUFFIX row it is an
     * EXAMPLE — a possessive suffix is not a pattern on its own, so the field
     * has to carry an atom (`a{1,2}+`), and printing it would name a spelling
     * the user did not write: `(?:a|ab){1,3}+c` would be explained as
     * "a{1,2}+". The four rows are ONE construct with four spellings, and this
     * is the noun parse.c's own module refusal already uses for it. */
    return r->kind == RK_QUANTSUFFIX ? "possessive quantifier" : r->syntax;
}

/* ---- [SEL-1] the DFA build's own overflow, consumed as a rung ----
 *
 * `auto`'s DFA-cap-overflow contract (plan row [SEL-1], Frank 2026-08-28,
 * bench O-7 item 6): under `--engine=auto` a DFA build that overflows a cap
 * (state count, table entries, the K7 element budget — every cap
 * src/ir/dfa.c's two "pattern too complex" sites cover) is a SELECTION
 * OUTCOME, not a refusal — the compile falls back to the VM, and an
 * auto-selected prefilter whose DFA overflows is dropped. `--engine=dfa`
 * and `-fprefilter` stay do-or-die with today's diagnostic, unchanged.
 *
 * THE GENERAL MECHANISM, not a special case: the DFA build reports "over
 * budget" as a RESULT this fixpoint consumes, the same way `forces_captures`
 * and `forces_registry` already report theirs — no `try/catch`-shaped clause
 * at the `pcrec_ctx_fail` site, no second selector. What makes that possible is
 * that this row CANNOT fire on the pass that discovers the overflow:
 * selection runs BEFORE machine construction (`src/core/compile.c`), so the
 * DFA has not been built yet the first time `pcrec_select_engine` runs on a
 * given pattern. This row only ever returns non-trivially on
 * `compile_driver`'s ONE-SHOT RETRY — the whole pipeline run a second time,
 * after an auto-mode compile's DFA build already overflowed once and set
 * `cx->dfa_disabled`/`cx->dfa_overflow_why` — which is the only mechanism
 * this compiler has for "abandon everything below this point": there is
 * exactly one FAIL `setjmp` in it (`compile_driver`'s), so feeding the result
 * back means running the pass again with one more input bit, not adding a
 * second recovery point around the DFA build. (An OPTIONAL DFA build's
 * DECLINE frame, src/core/frame.c, is not one: an optional overflow is no
 * input here; checkers.md §3.11, D109 addendum 2026-12-03.) */
/* Engine mask contributed by a PRIOR compile attempt's DFA overflow:
 * ENGM_DFA|ENGM_VM (no constraint) on the first pass, since selection runs
 * before the DFA is built; ENGM_VM with cx->dfa_overflow_why once
 * compile_driver's one-shot retry has set cx->dfa_disabled -- the general
 * "feed the result back through the one FAIL setjmp" mechanism, not a special case
 * (see the comment above). */
static RowAnswer forces_dfa_overflow(Ctx *cx, const Ast *a)
{
    (void)a;
    if (!cx->dfa_disabled) return ROW_NO_CONSTRAINT;
    return (RowAnswer){ .mask = ENGM_VM, .why = cx->dfa_overflow_why };
}

/* [UCP] U3 (D134 item 1, ucp_design.md §0.1 T4 row 1): a pattern whose
 * context set is not byte-expressible under the compile's encoding (UCP
 * `\b`/`\B` under utf8) has ONE route, the character-stepped DFA (the
 * island). The VM cannot read the set until it decodes ([UCP] U4), so the
 * row says DFA only, and a request that also needs the VM (captures, a
 * VM-only construct, `--engine=vm`) is refused by name (`island_refusals[]`).
 * The character-stepped machine has no attempt form yet, so a start anchor
 * beside the set excludes the DFA too: the row then admits no engine and
 * `why` names the anchor. */
static const char ISLAND_WHY[] = "a word boundary over the Unicode word set";
static const char ISLAND_ANCHOR_WHY[] =
    "a start anchor (^, \\A, \\G or (?m)^) beside a word boundary over the "
    "Unicode word set";


/* [CHECKERS] U2e-2 R10 (checkers.md (e2), r168 A1) THE ISLAND's EXCLUSION
 * LIST, a declared first-match table: each row a node kind the character-
 * stepped island cannot host beside the set, with its WHY; the island then
 * admits NO engine and `island_refusals[]` refuses by name. `start anchor`
 * (today's: the island has no attempt form) and `product` (the island's
 * machines are lowered ERASE, `pcrec_nfa_lower_island`: a checker-hosted
 * lookaround would be erased in the ENGINE's own machine). The last row is
 * the fallback, never asked: no exclusion, the island node's own WHY, the
 * DFA (char-stepped) alone. `mask` is the engines each row admits (r170
 * MEMSTRUCT-3: the table answers the whole slot, no hand ternary after it). */
/* [CHECKERS] U3 step 3c (`island-wording` (b), D206; D174): ONE node-free
 * string, no mechanism name; printed at offset 0, the excluded node's. */
static const char ISLAND_PRODUCT_WHY[] =
    "a lookaround beside a word boundary over the Unicode word set";
typedef struct {
    const char *why;
    const Ast *(*node)(Ctx *cx, const Ast *root);   /* the excluded node, or NULL */
    unsigned    mask;   /* ENGM_* the island admits when this row answers */
} IslandExcl;
static const Ast *ix_start_anchor(Ctx *cx, const Ast *a)
{
    (void)cx;
    return pcrec_start_anchor_of(a);
}
/* The attempt's earliest product node, off its record (U3 step 1
 * PRODUCT-NODE-RECORD, `pcrec_look_product_first`). The record answers per
 * ATTEMPT, so `a` is unused and this is right only because every caller
 * passes the attempt's root: a subtree caller would be given the whole
 * attempt's answer (r195 EQUIV-3). */
static const Ast *ix_product(Ctx *cx, const Ast *a)
{
    (void)a;
    return pcrec_look_product_first(cx);
}
static const IslandExcl island_excls[] = {
    { ISLAND_ANCHOR_WHY,  ix_start_anchor, 0u },
    { ISLAND_PRODUCT_WHY, ix_product,      0u },
    { ISLAND_WHY,         NULL,            ENGM_DFA },   /* fallback: at the island node */
};

static RowAnswer forces_island(Ctx *cx, const Ast *a)
{
    const Ast *n = pcrec_island_needed(cx, a);
    if (!n) return ROW_NO_CONSTRAINT;
    const Ast *x = NULL;
    const IslandExcl *e = PCREC_FIRST_ROW(island_excls, r, (x = r->node(cx, a)) != NULL);
    return (RowAnswer){ .mask = e->mask, .why = e->why,
                        .pos = (x ? x : n)->reg_at };   /* x is set exactly when an exclusion answered */
}

/* ORDER MATTERS ONLY FOR THE DIAGNOSTIC, and it is captures-first on purpose.
 * The pass ANDs every row's mask, so the verdict is order-independent; `why`
 * is taken from the FIRST row that excludes the DFA, or that is the captures
 * row with a group that can be set. A `\K` pattern that also
 * captures is therefore explained as "capture group at pattern offset N",
 * which is the reason a user can act on (`--no-captures` is a real option;
 * "do not write `\K`" is not). A capture-free `\K` pattern gets the `\K`
 * explanation, which is then the only one available and the right one. */
/* [CHECKERS] U2e-2 R2 THE ENG_ATTEMPT ADMISSION ROW `attempt-look`
 * (checkers.md 3.10, (e); r133 SEEDS-3, r135 rulings): a pattern that
 * may route to ENG_ATTEMPT (`pcrec_scan_may_attempt`, the scan-choice table's
 * forecast) AND holds a `product`-row LOOKBEHIND
 * (a consumed-side checker the attempt machine cannot prime: 3.10's reasons
 * 1-4) answers the VM, an ADMISSION row, never the overflow path, so the
 * declined shape's stamps are today's. Its WHY is the ONE WHY WALK's
 * (`pcrec_select_engine`), not its own. */
/* `attempt-look`'s verdict: a pattern that may take the attempt scan, beside
 * a product LOOKBEHIND (the record's `first_lb`), answers the VM. */
static RowAnswer forces_attempt_look(Ctx *cx, const Ast *a)
{
    (void)a;
    if (!pcrec_scan_may_attempt(cx) || !pcrec_look_product_first_lb(cx))
        return ROW_NO_CONSTRAINT;
    return (RowAnswer){ .mask = ENGM_VM };   /* `why_from_walk`: the walk names the node */
}

/* [CHECKERS] U3 step 3 THE DECLINED LOOKAROUND DFA's WHY: on the retry
 * `decline-product` asked for (its carry seeds `look_decline_why`), the WHY
 * is the arrival's own render, at offset 0, as `dfa_overflow`'s. The retry
 * is the compile with the product row denied, where the lookaround is
 * VM-only (`attempt-look`), so excluding the DFA here moves no engine. */
static RowAnswer forces_look_declined(Ctx *cx, const Ast *a)
{
    (void)a;
    if (!cx->look_decline_why[0]) return ROW_NO_CONSTRAINT;
    return (RowAnswer){ .mask = ENGM_VM, .why = cx->look_decline_why };
}

/* [CHECKERS] U7b THE SPAN ROW: only the DFA carries a filter beside a
 * thread's state, so a program with an `&` excludes the VM. Its `why` is
 * never read: `span_refusals[]` words every conflict. */
static RowAnswer forces_span(Ctx *cx, const Ast *a)
{
    (void)a;
    return cx->span ? (RowAnswer){ .mask = ENGM_DFA } : ROW_NO_CONSTRAINT;
}

static const EngineAnalysis analyses[] = {
    /* [CHECKERS] U3 step 3 FIRST: a declined lookaround DFA's WHY outranks
     * every reason the retry's own compile would give (`captures` included);
     * not node-derived, so `--engine=dfa`'s refusal keeps the node's text. */
    { "look-declined", forces_look_declined, false, false, REC_NONE },
    { "captures", forces_captures, false, false, REC_CAPTURES },
    /* [CHECKERS] U2e-2 R2 after `captures` (r135 FIXCHECK-3: a capture-
     * bearing pattern's WHY stays "capture group", and `--engine=dfa` takes
     * the node branch, never the captures advice); node-derived. */
    { "attempt-look", forces_attempt_look, true, true, REC_NONE },
    /* [M6.4.2] ONE row where `\K`'s was, and every future VM_ONLY module's
     * forcing falls out of its registry rows with no per-module analysis —
     * backrefs' twelve ([M6.5]) are the next customer and need no line here. */
    { "registry", forces_registry, true, true, REC_NONE },
    /* [SEL-1] LAST, deliberately: it is the least fundamental of the three
     * reasons a pattern can be VM-only, and first-wins order already does the
     * right thing when it co-occurs with one of the rows above. A pattern
     * that needs captures AND whose (capture-erased) DFA also overflows as
     * an auto-selected prefilter reports "capture group ..." as `why` — the
     * more actionable reason for the ENGINE choice — while this row's own
     * effect (drop the prefilter) still applies through `cx->dfa_disabled`
     * in the prefilter derivation below, independently of which row won
     * `why`. `node_derived` is `false`: it is never actually read, because
     * `cx->dfa_disabled` can only be true on a retry compile_driver runs
     * for `--engine=auto` with neither force flag, so `refuse_dfa`, the
     * reader `node_derived` is for, can never
     * see this row fire. `false` is the safer value if that invariant is
     * ever broken: it leaves that refusal's ordinary `why`-based fallback
     * text in place instead of splicing this row's build-outcome sentence
     * into the "%s requires the VM engine" template, which reads oddly for
     * a fact that is not a constructs's name. */
    { "dfa_overflow", forces_dfa_overflow, false, false, REC_NONE },
    /* [UCP] U3 the one row that EXCLUDES THE VM. Its `why` is read only by
     * the two refusals below that name a VM-excluding row, never the walk,
     * and never by a stamp: where it excludes the DFA as well,
     * `island_refusals[]` refuses before any stamp is written. */
    { "island", forces_island, true, false, REC_ISLAND },
    { "span", forces_span, true, false, REC_NONE },
};

/* ---- the pass ---- */

static const char *why_text(Ctx *cx, const char *what, size_t pos);

/* What the rows about who finishes a match are asked with: the compile, its
 * tree, the fit so far (`hosts`, `caps_verdict` and `dfa_over_limit` are
 * written), the `island` row's recorded answer, and the two explanations with
 * their places: `why`, the first reason not to use the DFA, and `node_why`, the
 * first that a construct of the pattern gives. A `built` row of
 * `finisher_rows[]` is asked with the compile and the fit alone. */
typedef struct {
    Ctx             *cx;
    const Ast       *root;
    const EngineFit *fit;
    const RowAnswer *iv;
    const char      *why, *node_why;
    size_t           why_pos, node_why_pos;
} FinAsk;

/* Can the DFA run the pattern, if its groups are no reason. */
static bool fin_hosted(const FinAsk *q) { return (q->fit->hosts & ENGM_DFA) != 0; }

/* [UCP] U3 WHAT A BOUNDARY OVER THE UNICODE WORD SET CANNOT HAVE BESIDE IT,
 * first match wins; asked where the `island` row fired, by `finisher_rows[]`'
 * `boundary-refused`. The rows: a start anchor or a lookaround beside the set
 * (the `island` row admits no engine), groups that must be tracked, another
 * construct that needs the VM, and `--engine=vm`, the one row that holds where
 * the DFA could finish. The message is the `island` row's text (the set's name,
 * or what stands beside it), `says`, then the need where the row names one
 * (`tail` is not NULL), then `tail`. Each names the way out, `(?aW)`: the ASCII
 * word set is byte-expressible. */
typedef struct {
    const char *name;
    bool      (*when)(const FinAsk *q);
    const char *says;
    const char *tail;
} IslandRefusal;

static bool ir_no_engine(const FinAsk *q) { return !(q->iv->mask & ENGM_DFA); }
/* Before `needs-vm`, and only where no construct needs the VM too: that need
 * would outlive the `--no-captures` this row advises. */
static bool ir_groups(const FinAsk *q)
{
    return !q->node_why && pcrec_capv_tracked(q->fit->caps_verdict);
}
static bool ir_needs_vm(const FinAsk *q)
{
    return !fin_hosted(q) || pcrec_capv_tracked(q->fit->caps_verdict);
}
static bool ir_vm_asked(const FinAsk *q) { return q->cx->opt->engine == PCREC_ENGINE_VM; }

static const IslandRefusal island_refusals[] = {
    { "no-engine", ir_no_engine, " is not supported yet; restrict the word set with (?aW)",
      NULL },
    { "groups",    ir_groups,    " needs the character-stepped DFA, which reports a "
                                 "group only at a fixed place; pass --no-captures, or "
                                 "restrict the word set with (?aW)", NULL },
    { "needs-vm",  ir_needs_vm,  " needs the character-stepped DFA, and ",
                                 " needs the VM engine, which cannot read that word set "
                                 "yet; restrict the word set with (?aW)" },
    { "vm-asked",  ir_vm_asked,  " needs the character-stepped DFA, which "
                                 "--engine=vm excludes: the VM cannot read that word set "
                                 "yet; restrict the word set with (?aW)", NULL },
};

/* The row that refuses this pattern, or NULL: it has no such boundary, or
 * nothing stands in its way. */
static const IslandRefusal *island_refusal(const FinAsk *q)
{
    return q->cx->island_route
         ? PCREC_FIRST_ROW_OR_NONE(island_refusals, t, t->when(q)) : NULL;
}
/* Refuses it, by that row. */
static void refuse_island(const FinAsk *q)
{
    const IslandRefusal *r = island_refusal(q);
    const char *need = !r->tail ? ""
        : q->node_why ? why_text(q->cx, q->node_why, q->node_why_pos)
        : why_text(q->cx, q->why ? q->why : "this pattern", q->why_pos);
    pcrec_ctx_fail(q->cx, q->iv->pos, "%s%s%s%s", q->iv->why, r->says, need,
                   r->tail ? r->tail : "");
}

/* [CHECKERS] U7b WHAT AN `&` PROGRAM CANNOT HAVE BESIDE IT OR INSIDE IT,
 * span_row.md's refusal rows 9 to 13, first match wins. A row's `says` gives
 * the message's start and its place, or NULL when the row does not apply;
 * `tail` is the rest. The construct rows stand before the captures: `(a)\1`
 * stays on the VM under `--no-captures`, so that advice would be wrong. No
 * text here names `--engine=vm` as a way out, since the VM cannot run `&`. */
typedef struct { const RxtDef *def; size_t at; } SpanPlaceOf;
typedef struct {
    const char *name;
    /* `caps`: the `captures` row's recorded verdict (CAPV_*) */
    const char *(*says)(Ctx *cx, const Ast *root, unsigned char caps, SpanPlaceOf *at);
    const char *tail;
} SpanRefusal;

static SpanPlaceOf place_of(const Ctx *cx, SpanHit h)
{
    return (SpanPlaceOf){ pcrec_hit_def(cx, h), h.a->reg_at };
}
static bool is_atomic(Ctx *cx, const Ast *a, const void *ud)
{
    (void)cx; (void)ud;
    return a->k == A_ATOMIC;
}
static bool is_vm_only(Ctx *cx, const Ast *a, const void *ud)
{
    return dfa_excludes_node(cx, a, *(const bool *)ud);
}
static bool is_island(Ctx *cx, const Ast *a, const void *ud)
{
    (void)ud;
    return pcrec_island_node(cx, a);
}
static bool is_node(Ctx *cx, const Ast *a, const void *ud)
{
    (void)cx;
    return a == ud;
}
/* `a` is a group, or a call delivering into one, that the DFA cannot report:
 * `ud` is the group record, and the group is `tracked` in it. */
static bool sets_tracked(Ctx *cx, const Ast *a, const void *ud)
{
    const GroupOffsets *go = ud;
    (void)cx;
    if (a->k == A_CAP) return go->g[a->u.cap.no].value == PF_GV_TRACKED;
    if (a->k != A_CALL || !a->u.call.delivers) return false;
    const AstDeliver dl = pcrec_call_deliver(a);
    for (int i = 0; i < dl.n; i++)
        if (go->g[dl.to[i]].value == PF_GV_TRACKED) return true;
    return false;
}

/* Named as the pattern writes it: a possessive quantifier is no group. */
static const char *sr_atomic(Ctx *cx, const Ast *root, unsigned char caps, SpanPlaceOf *at)
{
    (void)caps;
    const SpanHit h = pcrec_first_in_text(cx, root, is_atomic, NULL);
    if (!h.a) return NULL;
    *at = place_of(cx, h);
    return h.a->reg && h.a->reg->kind == RK_QUANTSUFFIX
         ? "this possessive quantifier" : "this atomic group";
}
static SpanHit first_vm_only(Ctx *cx, const Ast *root)
{
    const bool attempt = pcrec_scan_may_attempt(cx);
    return pcrec_first_in_text(cx, root, is_vm_only, &attempt);
}
/* A call the splice limits (or `-fno-splice-calls`) left to the VM, where
 * writing the group out by hand would do: not a recursive one. */
static const char *sr_unspliced(Ctx *cx, const Ast *root, unsigned char caps, SpanPlaceOf *at)
{
    (void)caps;
    const SpanHit h = first_vm_only(cx, root);
    if (!h.a || h.a->k != A_CALL) return NULL;
    const int i = pcrec_callgraph_index(cx->callgraph, h.a->u.call.target);
    if (i < 0 || pcrec_callgraph_cyclic(cx->callgraph, i)) return NULL;
    size_t pos;
    const char *what = node_why_text(cx, h.a, &pos);
    *at = (SpanPlaceOf){ pcrec_hit_def(cx, h), pos };
    return what;
}
static const char *sr_vm_only(Ctx *cx, const Ast *root, unsigned char caps, SpanPlaceOf *at)
{
    (void)caps;
    const SpanHit h = first_vm_only(cx, root);
    if (!h.a) return NULL;
    size_t pos;
    const char *what = node_why_text(cx, h.a, &pos);
    *at = (SpanPlaceOf){ pcrec_hit_def(cx, h), pos };
    return what;
}
/* The first group in the text that is at no fixed place. The captures
 * refusals (beside an `&`, and `--engine=dfa`'s) are about it, since a group at
 * a fixed place is no reason to refuse: `(a)b&(c|a)b` points at `(c|a)`.
 * Called only where the `captures` row's verdict says a slot is tracked. */
static SpanPlaceOf first_tracked_group(Ctx *cx, const Ast *root)
{
    const SpanHit h = pcrec_first_in_text(cx, root, sets_tracked, pcrec_fact_group_offsets(cx));
    if (!h.a)
        pcrec_ctx_fail(cx, 0, "internal error: a tracked group with no node to name");
    return place_of(cx, h);
}
void pcrec_refuse_groups(Ctx *cx, const Ast *root, const char *why)
{
    const SpanPlaceOf at = first_tracked_group(cx, root);
    pcrec_span_refuse(cx, at.def, at.at,
                      pcrec_sb_fragf(&cx->arena, "--engine=dfa cannot report this "
                                     "pattern's groups: %s; pass --no-captures for an "
                                     "artifact without groups, or omit --engine=dfa", why), "");
}
static const char *sr_captures(Ctx *cx, const Ast *root, unsigned char caps, SpanPlaceOf *at)
{
    if (!pcrec_capv_tracked(caps)) return NULL;
    *at = first_tracked_group(cx, root);
    return "captures";
}
static const char *sr_option(Ctx *cx, const Ast *root, unsigned char caps, SpanPlaceOf *at)
{
    (void)caps;
    *at = place_of(cx, pcrec_first_in_text(cx, root, is_node, cx->span));
    return cx->opt->engine == PCREC_ENGINE_VM             ? "--engine=vm"
         : pcrec_opt_has(cx->opt, PCREC_FORCE_PREFILTER) ? "-fprefilter"
         : cx->want_ir                                    ? "--emit-ir"
                                                          : NULL;
}
static const char *sr_island(Ctx *cx, const Ast *root, unsigned char caps, SpanPlaceOf *at)
{
    (void)caps;
    const SpanHit h = pcrec_first_in_text(cx, root, is_island, NULL);
    if (!h.a) return NULL;
    *at = place_of(cx, h);
    return "'&' beside a word boundary over the Unicode word set";
}

#define SPAN_NEEDS_VM " needs the VM engine, which cannot run '&'"
static const SpanRefusal span_refusals[] = {
    { "atomic",   sr_atomic,   SPAN_NEEDS_VM },
    { "unspliced", sr_unspliced, SPAN_NEEDS_VM "; write the group out where it is "
                               "called" },
    { "vm-only",  sr_vm_only,  SPAN_NEEDS_VM },
    { "captures", sr_captures, " need the VM engine, which cannot run '&'; pass "
                               "--no-captures" },
    { "option",   sr_option,   SPAN_NEEDS_VM },
    { "island",   sr_island,   " is not supported yet; restrict the boundary's "
                               "word set, as (?aW:\\b)" },
};

/* The row that refuses the pattern, with the message's start and its place, or
 * NULL: it has no `&`, or nothing stands in its way. */
static const SpanRefusal *span_refusal(const FinAsk *q, SpanPlaceOf *at, const char **what)
{
    return q->cx->span
         ? PCREC_FIRST_ROW_OR_NONE(span_refusals, r,
               (*what = r->says(q->cx, q->root, q->fit->caps_verdict, at)) != NULL)
         : NULL;
}
/* Refuses it, by that row. */
static void refuse_and(const FinAsk *q)
{
    SpanPlaceOf at = { NULL, 0 };
    const char *what = NULL;
    const SpanRefusal *r = span_refusal(q, &at, &what);
    pcrec_span_refuse(q->cx, at.def, at.at, what, r->tail);
}

/* engine_why's text, arena-owned so it outlives this call and can be handed
 * straight to the emitter. §5.5's shape: "capture group at pattern offset 0". */
static const char *why_text(Ctx *cx, const char *what, size_t pos)
{
    char buf[128];
    int n = snprintf(buf, sizeof buf, "%s at pattern offset %zu", what, pos);
    if (n < 0) return what;
    size_t sz = (size_t)n + 1;
    if (sz > sizeof buf) sz = sizeof buf;
    char *p = pcrec_arena_alloc(&cx->arena, sz);
    memcpy(p, buf, sz - 1);
    p[sz - 1] = 0;
    return p;
}

/* Marks every quantifier the possessification analysis proves can never
 * retreat, iterating until a pass marks none. Runs only on a VM-chosen
 * artifact and only when `--harness=no-possessify` was not passed ([ENG-BREP], the
 * bounded-repeat ladder's first rung).
 *
 * THE DRIVER IS THE CHOSEN ENGINE, which is the honest condition rather than
 * the one eng_brep_design.md §2.8 names — a deliberate deviation, reported
 * rather than silently taken. §2.8 says possessification "is exactly that
 * shape" (a rewrite, not an analysis returning a verdict) and proposes it as
 * an `EngineAnalysis` row whose `discharge` hook rewrites the A_REP's
 * strategy in place. The SHAPE claim is right and this file keeps it; the
 * REGISTRATION was never available, and [TOUR-5] has since deleted the hook.
 * Both reasons are kept because they are facts about THIS pass rather than
 * about the socket:
 *
 *   1. `discharge`'s contract was "rewrite the AST so the ENGINE FORCING no
 *      longer applies". Possessification cannot do that and must not claim to
 *      — a capture-bearing pattern still needs the VM after every one of its
 *      quantifiers is possessified.
 *   2. A hook ran only when the pattern was VM-FORCED, so registering there
 *      would possessify a capture-bearing pattern and SKIP a capture-free one
 *      compiled with `--engine=vm` — the same artifact kind, built by the same
 *      emitter, optimised differently for a reason nobody could see from the
 *      outside. That would also make the differential this row is validated
 *      by lie about its own coverage.
 *
 * The mark is read by src/gen/emit_vm.c and by nothing else, so a DFA
 * artifact cannot observe it and pays nothing for it; capture-free patterns
 * stay byte-identical by construction rather than by audit, which is §5.4's
 * gate held the way §7 predicts (613 of 756 corpus patterns never reach this
 * line).
 *
 * ONE WALK IS EXACT: no verdict reads a mark (`pcrec_poss_survey`'s
 * contract), so a second walk could mark nothing. */
static void run_possessify(Ctx *cx, Ast *root, const EngineFit *fit)
{
    if (fit->chosen != ENGM_VM) return;
    if (pcrec_cx_xhas(cx, PCREC_XKEY(POSSESSIFY))) return;
    pcrec_possessify(cx, root);
}

/* [ENG-BREP] The ladder's SECOND rung, driven from the same place and under the
 * same two conditions, because the reasoning that put possessification here
 * (the honest driver is the CHOSEN ENGINE, not the `discharge` socket) applies
 * to it unchanged.
 *
 * One walk decides every quantifier here too: reverse-determinism is a
 * property of the body's own shape and its nesting alone.
 *
 * ORDER: after possessification, not before. The two are independent — the
 * emitter treats possessification as a modifier at every rung — but running the
 * rung analysis second keeps the ladder's stated application order (D47.1:
 * possessify, then rung-select) visible in the code that drives it. */
static void run_revdet(Ctx *cx, Ast *root, const EngineFit *fit)
{
    if (fit->chosen != ENGM_VM) return;
    if (pcrec_cx_xhas(cx, PCREC_XKEY(REVDET))) return;
    (void)pcrec_revdet(cx, root);
}

/* [DEC-FALLBACK] T2 `pf_admits[]` THE PREFILTER ADMISSION (docs/design/
 * dec_fallback.md §1.4; start_table.md Q8): ONE table for what were two
 * derivations until B4 — `prefilter_decision`'s verdict ternary and the
 * `--emit-ir` listing's reason chain (src/gen/emit_vm.c), which tested the
 * same facts in different orders. The first row that applies decides
 * `fit.prefilter` (its `verdict` cell), names the listing's `prefilter` value
 * and prose when that verdict is off (`list`, `note`) and gives the
 * admission's `ENGINE_SEL` cell (§1.4 argues every row against both old
 * derivations; B2's both-orders oracle held them equal over the corpus
 * before B4 deleted the old side).
 *
 * THE ORDER, AND WHY IT SERVES BOTH OLD READERS. The construct rows (1-3)
 * and the analysis and ladder rows (4-7) precede the two flag rows (8-9) for
 * the listing chain's own reason: no flag explains them, so falling through
 * to a flag row would name a flag the caller did not pass. Rows 1-3 precede
 * the nullability rows, which therefore need no construct conjunct (the old
 * `lang_nullable_declinable` carried `!has_bref && !has_call`, and until
 * [DEC-VAR-ATTRIB] a `has_var` ternary). Rows 4 and 5 are disjoint on
 * `collapse_reason`, so their order is free.
 *
 * [DEC-VAR-ATTRIB] (abi next at landing) THREE ATTRIBUTIONS CORRECTED, each
 * a row edit (docs/design/dec_fallback.md §5.2, §6.1):
 *   - F1: a `${...}` pattern takes the `var` row, a CONSTRUCT row beside
 *     `backref`/`linked-call`, so a nullable one no longer stamps
 *     `declined-nullable-default` for a decline that never decided anything
 *     (its prefilter is off because the variable's bytes do not exist until
 *     the call). The `var-nullable` row and its bare-nullability special
 *     case are gone; the nullability rows read `empty_admits` only.
 *   - F-B1: the `var` row lists `no-variable`, not `no-engine-vm` naming
 *     `--engine=vm`, a flag the caller never passed. As a construct row it
 *     also precedes `forced-off`: under `-fno-prefilter` it lists
 *     `no-variable` as `no-backreference` does, because no flag changes it.
 *   - §4.5: `size-dropped` names the [PF-DROP] rung when the size-cap
 *     ladder dropped the prefilter (`size_drop_rung == SDR_NO_PREFILTER`,
 *     the state that rung writes), ahead of `forced-off`, which until now
 *     listed `-fno-prefilter` because the rung spells its drop by OR-ing
 *     that flag into the retry's options. */
static bool pfa_bref(const PfAdmitSel *s) { return (s->kinds & PF_KIND_BREF) != 0; }
static bool pfa_call(const PfAdmitSel *s) { return (s->kinds & PF_KIND_LINKED_CALL) != 0; }
static bool pfa_var(const PfAdmitSel *s)  { return (s->kinds & PF_KIND_VAR) != 0; }
static bool pfa_callout(const PfAdmitSel *s) { return (s->kinds & PF_KIND_CALLOUT) != 0; }

/* The DEFAULT scope's decline is asked of: no rung, no overflow, a VM hybrid
 * that would build a prefilter, and no `-fprefilter` (which outranks it). */
static bool pfa_default_scope(const PfAdmitSel *s)
{
    return s->cx->collapse_reason == CR_NONE && !s->cx->dfa_disabled &&
           s->would_prefilter && !s->force_on;
}
static bool pfa_nullable_exact(const PfAdmitSel *s)
{
    return pfa_default_scope(s) && pcrec_fact_empty_admits(s->cx);
}
/* [OPT-4.1] THE RUNG SCOPE's decline. Its collapsible-repeat conjunct IS
 * LOAD-BEARING AND WAS MISSING (r47sel finding 1). Until [DEC-COLLAPSE-WASTE]
 * T1's `sel1-collapse` row (`fit_sel1_collapse_applies`, src/core/compile.c)
 * did NOT test it, so the [SEL-1] rung was offered to a pattern with no
 * collapsible repeat — and for such a pattern the collapsed lowering IS the
 * exact one, so there is no distinct rescue and nothing to refuse. Both
 * collapse rungs now ask `fit_collapse_can_help`, which implies the bit, so
 * on this tree the conjunct below restates a fact the rung already
 * guarantees; it stays so this row does not depend on T1's predicate. Declining one and stamping
 * `declined-nullable` would report a REFUSED rescue where none was ever
 * available, which is the inversion `match_api.md`'s value table warns
 * about and which the bench buckets on. Without the conjunct the fallback
 * also loses its own name: the honest stamp there is `overflowed-dfa`.
 *
 * THE CONJUNCTS ARE `pcrec_prefilter_language`'s (src/core/compile.c), and the two sites
 * read ONE derivation, the E1 kind mask's collapsible-repeat bit, rather
 * than each calling the predicate — which is what makes "they cannot
 * disagree" structural instead of a thing to remember. The deny and
 * `chosen != ENGM_DFA` are not restated because `collapse_reason !=
 * CR_NONE` already implies both: neither rung is offered under
 * `-fno-prefilter-collapse`, and a rung excludes the DFA. */
static bool pfa_nullable_collapsed(const PfAdmitSel *s)
{
    return s->cx->collapse_reason != CR_NONE &&
           (s->kinds & PF_KIND_COLLAPSIBLE_REP) && !s->force_on &&
           pcrec_fact_empty_admits(s->cx);
}
/* [SEL-1] the overflow drop: on the retry compile this fires from, the
 * prefilter would be the IDENTICAL construction that already overflowed once
 * this compile (same capture-erased forward+reverse NFA, same caps), so
 * building it again would cost a second refused build — exactly what the
 * plan row's cost bound (at most one refused build dearer than
 * `--engine=vm`) forbids. `dfa_disabled` can only be true on a retry, and
 * `compile_driver` only retries when `PCREC_FORCE_PREFILTER` was NOT
 * requested, so this row and `forced-on` are never in tension.
 *
 * [OPT-4] THE PREMISE ABOVE STOPPED BEING TRUE, AND THE EXCEPTION IS ONE
 * CONJUNCT. "the IDENTICAL construction that already overflowed" is exactly
 * right about the EXACT language and exactly wrong about the count-collapsed
 * one (K39; docs/design/prefilter_count_independence.md §6): that machine's
 * NFA is a function of the pattern's STRUCTURE alone, so it is not the
 * machine that overflowed and rebuilding it is not the wasted second build
 * this row exists to prevent. `compile_driver` therefore tries ONE more rung
 * before this one — `collapse_reason == CR_SEL1`, set only together with
 * `dfa_disabled` — and on that attempt the prefilter must SURVIVE selection
 * to be built at all. The `|| force_off` disjunct keeps the listing's
 * answer on a `-fno-prefilter` [SEL-1] retry: the overflow, not the flag
 * (§1.4 row 6).
 *
 * The cost bound moves from one refused DFA build to at most two, and the
 * second is bounded by the first: the collapsed NFA is strictly smaller than
 * the exact one this compile already built, and its size does not depend on
 * any count. `docs/spec/tuning.md` §4 states the new bound rather than
 * leaving the old sentence to be read as still exact. */
static bool pfa_overflow_drop(const PfAdmitSel *s)
{
    return s->cx->dfa_disabled &&
           (s->cx->collapse_reason != CR_SEL1 || s->force_off);
}
/* [DEC-VAR-ATTRIB] §4.5: the size-cap ladder's last rung dropped the
 * prefilter on an earlier attempt (T1 `drop-prefilter`, src/core/compile.c,
 * whose `sets` cell writes SDR_NO_PREFILTER and ORs `-fno-prefilter` into
 * the retry's options). Keyed on the rung's own state, not on the flag bit
 * it shares with the caller. */
static bool pfa_size_dropped(const PfAdmitSel *s)
{
    return s->cx->size_drop_rung == SDR_NO_PREFILTER;
}
static bool pfa_forced_on(const PfAdmitSel *s)  { return s->force_on; }
static bool pfa_forced_off(const PfAdmitSel *s) { return s->force_off; }
static bool pfa_always(const PfAdmitSel *s)     { (void)s; return true; }

/* The listing prose of the rungless nullable decline (row 4). */
#define PFA_NOTE_NULLABLE_EXACT                                                \
    "nullable exact language -- this pattern's own EXACT"                      \
    " language matches the empty string, so the ordinary hybrid's"             \
    " forward+reverse DFA pair would admit a zero-length match at"             \
    " every position and could never dismiss one ([OPT-4.2], the"              \
    " general form of [OPT-4.1]'s rung-scoped decline; pcrec-bench"            \
    " O-10 measured 1.2-9.9x on the analogous collapsed shape)."               \
    " -fprefilter overrides this decline; -fno-prefilter already"              \
    " reaches the same artifact by a different door"
/* The listing prose of the default row's off verdict: the VM scans for
 * itself, which is `--engine=vm`'s side effect (R21 E-6), the one way the
 * default row turns the prefilter off. */
#define PFA_NOTE_ENGINE_VM                                                     \
    "--engine=vm -- the VM scans from search_from itself"                      \
    " (R21 E-6)"

static const PfAdmit pf_admits[] = {
    /* [M6.5.2] A ROUTE NO FLAG EXPLAINS, and the first of them: a
     * BACKREFERENCE pattern has no prefilter under ANY invocation. Erasing a
     * backreference is a real approximation that is not even a SUPERSET once
     * the referenced group's transitive closure holds an assertion or an
     * atomic/possessive operator, and where it IS a superset its leftmost
     * SPAN differs from the true one on a large fraction of subjects -- so
     * there is no exact window to hand the VM either way (backrefs_design.md
     * S7). Without this row the listing said "--engine=vm" for a pattern
     * compiled under `auto`, i.e. a diagnostic naming a flag the caller did
     * not pass. */
    { "backref",            pfa_bref,               PFV_OFF,     "no-backreference",
      ESEL_PASS,
      "the erased approximation is neither a sound superset nor the"
      " true span (S7); no flag changes this", .axlist = FB_NO_LIST },
    /* [DD-14 wave E] THE SECOND SUCH ROUTE. A SUBROUTINE CALL's erasure is
     * not a loose approximation, it is a different language (design SS8.2),
     * so there is no window to hand the VM under ANY invocation -- and
     * `-fprefilter` REFUSES rather than overriding (`prefilter_decision`). */
    { "linked-call",        pfa_call,               PFV_OFF,     "no-linked-call",
      ESEL_PASS,
      "LINKED subroutine call -- erasing a call is a DIFFERENT"
      " language, not a superset (S8.2), and a call in a cycle has"
      " no finite inlining either; no flag changes this, and"
      " -fprefilter refuses. A SPLICED call is not a reason: its"
      " callee is inlined EXACTLY (S8.3, S6.3)", .axlist = FB_NO_LIST },
    /* [DEC-VAR-ATTRIB] F1 + F-B1: THE THIRD CONSTRUCT ROW, `backref`'s and
     * `linked-call`'s case. A `${...}` variable's bytes do not exist until the
     * call, so `src/ir/nfa.c` cannot build its machine, and erasing it is not
     * a superset (`a${v}b` with v = "x" matches "axb", the erased `ab` does
     * not). No flag changes this and `-fprefilter` refuses, so the row sits
     * ahead of the nullability and flag rows and lists its own value. */
    { "var",                pfa_var,                PFV_OFF,     "no-variable",
      ESEL_PASS,
      "${...} variable -- erasing a variable is not a superset (a${v}b"
      " with v = x matches axb, the erased ab does not), and its bytes do"
      " not exist until the call; no flag changes this, and -fprefilter"
      " refuses", .axlist = FB_NO_LIST },
    /* [INLINE-C] 1b THE FOURTH CONSTRUCT ROW (docs/design/inline_c/inline_c.md §1.8):
     * a callout pattern has no prefilter at stage 1b. The erasure IS a
     * superset (a check erases to the empty string, a consumer to any
     * bytes) and records itself inexact (`NFA_ERASED_CALLOUT`), so the
     * hybrid would be SOUND; it is declined outright here and admitted by a
     * later stage with its own tests (stage 4). `-fprefilter` refuses, as on
     * its three siblings. */
    { "callout",            pfa_callout,            PFV_OFF,     "no-callout",
      ESEL_PASS,
      "callout site -- a callout pattern has no prefilter yet; no flag"
      " changes this, and -fprefilter refuses",
      .axlist = FB_NO_LIST },
    /* [OPT-4.2] THE RUNGLESS DECLINE, worded DIFFERENTLY from row 5's, not
     * merely generalized, because there is no rung here to say was
     * "offered": this pattern's own EXACT language is nullable on the
     * ORDINARY hybrid path, no ladder attempt involved. */
    { "nullable-exact",     pfa_nullable_exact,     PFV_OFF,     "no-nullable-exact",
      ESEL_DECLINED_NULLABLE_DEFAULT,
      PFA_NOTE_NULLABLE_EXACT,
      /* [OPT-4.2] THE EIGHTH ROUTE, placed right after `forced` rather
       * than beside its rung-scoped cousin below: it is the ONE route in
       * this list that is not a fallback of any kind (internal.h's own
       * placement note on `ESEL_DECLINED_NULLABLE_DEFAULT` has the
       * argument), and grouping it with the "auto, a DFA build
       * overflowed" family would misstate what it is. */
      .axlist = { { "engine-route", 3, "declined-nullable-default", 0, 0, "",
                    "auto, NOTHING overflowed, and the ORDINARY hybrid's own EXACT prefilter language is NULLABLE — it matches the empty string, so the forward+reverse DFA pair would admit a zero-length match at every position and could never dismiss one ([OPT-4.2], the general form of declined-nullable below; pcrec-bench O-10 measured 1.2-9.9x on the analogous collapsed shape). No rung is involved and no prefilter survives. -fprefilter overrides this decline (an explicit --engine=vm names the engine, so that route reads forced); -fno-prefilter reaches the same artifact by a different door" } } },
    /* [OPT-4.1] ahead of the [SEL-1] row and of the two flag rows, for the
     * reason every row above it shares, and it is the more specific fact
     * where both apply. On the [SEL-1] rung `cx->dfa_disabled` is ALSO true,
     * and the row below would report the overflow -- true, but it is the
     * reason the rung was OFFERED, not the reason nothing came back from it.
     * It is also the only row of the two that can fire with `dfa_disabled`
     * FALSE (the size rung), where every row below would name a flag the
     * caller did not pass. */
    { "nullable-collapsed", pfa_nullable_collapsed, PFV_OFF,     "no-nullable-collapsed",
      ESEL_DECLINED_NULLABLE,
      "nullable collapsed language -- a ladder rung offered the"
      " count-collapsed prefilter ([OPT-4]) and it was DECLINED:"
      " every X{m,n} lowers as X{min(m,1),}, and this pattern's"
      " collapsed language matches the empty string, so the filter"
      " could never dismiss a position and would cost a scan it"
      " cannot win ([OPT-4.1]; pcrec-bench O-10 measured 1.2-9.9x)."
      " -fprefilter is do-or-die and is never silently dropped: on"
      " the size rung it OVERRIDES this decline, on the [SEL-1] rung"
      " it suppresses the rung itself and the compile refuses."
      " -fprefilter-collapse does not override it",
      .axlist = { { "engine-route", 4, "declined-nullable", 0, 0, "",
                    "auto, a DFA build overflowed a cap, compile_driver's retry OFFERED the count-collapsed prefilter and it was DECLINED because the collapsed language is NULLABLE — it matches the empty string, so the filter can never dismiss a position ([OPT-4.1]; pcrec-bench O-10 measured 1.2-9.9x slower than no prefilter). No prefilter survives. -fprefilter is do-or-die and is never silently dropped, but it does not override THIS rung's decline: it makes the [SEL-1] rung ineligible, so the compile refuses instead. On the SIZE rung -fprefilter does override the decline. -fprefilter-collapse overrides neither" } } },
    /* [SEL-1] ahead of the two flag rows, for the same reason rows 1-3 are:
     * a route no flag explains must not be reported as one. The note's `%s`
     * is `cx->dfa_overflow_why` verbatim, the cap NAME a consumer asserts
     * on: the cap `--engine=dfa` refuses on, not `-fno-prefilter` or the
     * `--engine=vm` side effect. It explains the PREFILTER specifically,
     * which the overflow decided whichever reason won the ENGINE
     * (`RX_ENGINE_WHY` may name a request-derived reason instead). */
    { "overflow-drop",      pfa_overflow_drop,      PFV_OFF,     "no-dfa-overflow",
      ESEL_PASS,
      "%s -- the auto-selected prefilter's own DFA build hit"
      " the cap --engine=dfa/-fprefilter refuse on; auto drops it"
      " instead of refusing (SEL-1)", .axlist = FB_NO_LIST },
    /* [DEC-VAR-ATTRIB] §4.5 ahead of `forced-off`, for rows 1-3's reason:
     * the rung OR'd `-fno-prefilter` into the retry's options, so the flag
     * row would name a flag the caller never passed. The figures the cap
     * refused are `<PREFIX>_VM_PREFILTER_WHY`'s (T1's `pfwhy` cell). */
    { "size-dropped",       pfa_size_dropped,       PFV_OFF,     "no-size-cap",
      ESEL_PASS,
      "size-cap ladder -- an emitted-size cap refused the artifact and the"
      " ladder's last rung ([PF-DROP]) dropped the VM hybrid's prefilter;"
      " the refused figures are <PREFIX>_VM_PREFILTER_WHY's."
      " --size-cap=refuse refuses instead", .axlist = FB_NO_LIST },
    { "forced-on",          pfa_forced_on,          PFV_ON,      NULL,
      ESEL_PASS,
      NULL, .axlist = FB_NO_LIST },
    { "forced-off",         pfa_forced_off,         PFV_OFF,     "no-fno-prefilter",
      ESEL_PASS,
      "-fno-prefilter -- forced off; the VM scans from search_from"
      " itself", .axlist = FB_NO_LIST },
    { "default",            pfa_always,             PFV_DEFAULT, "no-engine-vm",
      ESEL_PASS,
      PFA_NOTE_ENGINE_VM, .axlist = FB_NO_LIST },
};

/* T2's walk: the first row that applies (the last always does). */
static const PfAdmit *pf_admit_walk(const PfAdmitSel *s)
{
    return PCREC_FIRST_ROW(pf_admits, r, r->applies(s));
}

/* The verdict row `r` gives under selector `s`. */
static bool pf_admit_verdict(const PfAdmit *r, const PfAdmitSel *s)
{
    return r->verdict == PFV_ON || (r->verdict == PFV_DEFAULT && s->would_prefilter);
}

#ifdef PCREC_CAND_TRACE
/* §1.9's T2 half of the self-check: every verdict and ENGINE_SEL cell
 * stated (ESEL_FORCED, 0, is never an admission cell), the listing value and
 * prose stated wherever the verdict can be off, and the last row always
 * applies. */
void pcrec_pf_admits_selfcheck(Ctx *cx)
{
    const size_t n = sizeof pf_admits / sizeof pf_admits[0];
    for (size_t i = 0; i < n; i++) {
        const PfAdmit *r = &pf_admits[i];
        if (r->verdict == PFV_UNSTATED || r->esel == ESEL_FORCED ||
            (r->verdict != PFV_ON && (!r->list || !r->note)))
            pcrec_ctx_fail(cx, 0, "internal error: fallback table self-check: "
                           "T2 row '%s' leaves a cell unstated", r->name);
    }
    if (pf_admits[n - 1].applies != pfa_always)
        pcrec_ctx_fail(cx, 0, "internal error: fallback table self-check: "
                       "T2's last row does not always apply");
}
#endif

/* Decides whether this artifact runs the VM's hybrid DFA prefilter ahead of
 * the match, and records WHY when it does not. Walks T2 (`pf_admits[]`
 * above) and writes two `EngineFit` fields from the row that fired —
 * `pf_admit` itself (whose `esel` cell the attribution walk reads) and
 * `prefilter` (its verdict) — off the E1 pattern facts
 * (the kind mask, nullability), and REFUSES outright on a
 * `-fprefilter` request this pattern cannot honour, which is why it takes
 * `why_pos`: that offset is only the position its diagnostics report. Reads
 * `fit->chosen`, `cx->opt`'s flag pair and engine, and the retry state
 * `compile_driver` seeded (`dfa_disabled`, `collapse_reason`).
 *
 * [TOUR-5] EXTRACTED VERBATIM from `pcrec_select_engine`'s body, where it was
 * already a braced block precisely because none of its six locals is read
 * outside it. Nothing crossed the seam, which is what made the extraction a
 * relocation rather than a redesign.
 *
 * THE PREFILTER (§6.1, §4.7, and D44/R21 E-6).
 *
 * Under `auto` a VM artifact gets the capture-erased forward+reverse DFA
 * pair as an EXACT anchored-window prefilter, and that is not an
 * optimization — §4.7 makes it the rule that keeps DD-2 from being a
 * regression. `(a*)b` over 8 MB of `a` is answered `nomatch` by the
 * prefilter in one pass at DFA speed; a naive VM would need ~7e13
 * resumptions and would "fail honestly" where pcrec answers today at
 * 25 GB/s. A budget-exceeded return on a pattern pcrec answers today is a
 * regression, not robustness.
 *
 * Under `--engine=vm` it is OFF, deliberately (E-6): with the prefilter
 * running underneath, `span(VM) == span(DFA)` is close to a TAUTOLOGY,
 * because the hybrid hands the VM the DFA's own answer as its starting
 * window. Only a prefilter-free run is an independent second derivation,
 * which is what §3.7's differential needs to be a real gate.
 *
 * [M4.6f] D46's controllability half for this axis: `-fprefilter`/
 * `-fno-prefilter` OVERRIDE the derived value above in EITHER
 * direction, decoupling "does the hybrid run" from "which engine was
 * chosen" — up to now the only way to get it OFF under an
 * otherwise-auto selection was to also force `--engine=vm`, and the
 * only way to get it ON under `--engine=vm` was not to ask for
 * `--engine=vm` at all. DO-OR-DIE (the same posture `refuse_dfa`
 * applies to `--engine` itself): forcing it ON when no VM artifact
 * exists to attach a prefilter to (`fit->chosen == ENGM_DFA`) is not a
 * request this pass can silently ignore or silently honour by
 * building a VM artifact nobody asked for — it REFUSES. Forcing it
 * OFF has no such hole: `--engine=vm` already ships a pure,
 * prefilter-free VM artifact today, so PCREC_NO_PREFILTER is always
 * buildable whatever engine was chosen. */
static void prefilter_decision(Ctx *cx, EngineFit *fit, size_t why_pos)
{
    bool force_on  = pcrec_opt_has(cx->opt, PCREC_FORCE_PREFILTER);
    bool force_off = pcrec_opt_has(cx->opt, PCREC_NO_PREFILTER);
    /* [PATFACTS] THE PATTERN'S KINDS, read once off the E1 record. Until
     * step 3.2 this site derived the prefilter language's nullability and
     * its collapsible-repeat test itself and copied both into `EngineFit`
     * for `src/core/compile.c`'s build gate; both are now E1 facts and every
     * reader asks the record (src/facts/widths.c carries the argument that
     * `minw == 0` answers for the PREFILTER's lowering, and that the
     * collapsed language is nullable exactly when the exact one is). */
    const unsigned kinds = pcrec_fact_kinds(cx);
    /* [M6.5.2] §7.1: A BACKREF-BEARING PATTERN GETS NO PREFILTER, and this
     * is a REFUSAL of `-fprefilter` rather than a silent override, on
     * D46's own do-or-die posture — a request the pattern cannot honour is
     * refused, never quietly answered with something else.
     *
     * WHY THERE IS NO PREFILTER TO BUILD. `engine_m4.md` §6.1's hybrid does
     * not merely need a filter that cannot false-negative: it needs the
     * forward+reverse pair to hand the VM the EXACT anchored window, and
     * that section marks the erasure half STRUCTURAL for capture-only
     * patterns because there is no approximation step at all — `(a|b)` and
     * `(?:a|b)` build the identical `Ast` (D31), so the prefilter's DFA IS
     * the pattern's DFA. A backreference has no such identity. APPROACH
     * §2's "backrefs -> their referenced sub-pattern" is a real
     * approximation, and it fails BOTH halves of the hybrid's requirement:
     *
     *   - IT IS NOT EVEN A SUPERSET once the referenced group's TRANSITIVE
     *     CLOSURE holds an assertion or an atomic/possessive operator.
     *     MEASURED: 12 of 18 positive-control cells are false negatives
     *     across those two reasons — `(\ba)\1` on "aa" is (0,2) and its
     *     erasure `(\ba)\ba` matches NOTHING — plus 3 of 5 for the
     *     transitive case, where the referenced group itself passes both
     *     conditions and the assertion sits in a group reachable only
     *     through a NESTED reference.
     *   - ITS SPAN IS WRONG WHERE IT IS A SUPERSET. Over 12,786 distinct
     *     subject-family pairs the false-negative count is 0 for all six
     *     assertion-free families and the SPAN differs on up to 389
     *     subjects in one of them: `(["'])[^"']*\1` on "\"''" is truly
     *     (1,3) and the erasure says (0,2). A VM anchored to (0,2) does
     *     not find the (1,3) match.
     *
     * SO THE MACHINE IS NEVER BUILT — src/ir/nfa.c has no `A_BREF` arm and
     * falls into its internal error deliberately, and T2's `backref` row
     * is what makes that unreachable. The cost is measured and stated rather than
     * hidden: roughly one to two orders of magnitude on the families where
     * a prefilter would have helped, and nothing on the families where it
     * would not. §7.4 charters the two SOUND weaker uses (a nomatch-only
     * filter gated on the transitive closure, and a literal-prefix skip)
     * so that "VM-only, no prefilter" reads as THIS module's answer rather
     * than as a permanent verdict. */
    const bool has_bref = (kinds & PF_KIND_BREF) != 0;
    /* [DD-14] A CALL-BEARING PATTERN GETS NO PREFILTER EITHER, and this
     * line is WAVE E's by the design's own schedule (§8.2, §11 wave E,
     * sabotage row S-SR17). It lands HERE, in wave B+C, because without it
     * this wave ships something worse than a missing optimisation.
     *
     * ERASING A CALL IS NOT A SUPERSET — IT IS A DIFFERENT LANGUAGE, and
     * the counterexample is one line (§8.2): `a(?1)b` with group 1 = `x`
     * matches "axb"; erase the call and `ab` is left, which does not. So
     * the prefilter's rejection would be a FALSE NEGATIVE and the hybrid
     * would answer nomatch on a matching subject. That is unlike
     * `lookaround`'s erasure (a one-line superset proof, §5.3 there) and
     * exactly like `backrefs`' above.
     *
     * AND IT IS NOT A LATENT HAZARD TODAY, WHICH IS WHY IT COULD NOT WAIT.
     * `src/ir/nfa.c`'s `compile_ast` has an `A_CALL` arm that `pcrec_ctx_fail`s
     * by name (design §4.4a site 25, DECLINE, "unreachable: VM_ONLY, no
     * prefilter"), and "unreachable" was true only while nothing produced
     * an `A_CALL`. MEASURED on this branch before this line existed: every
     * one of `(a)(?1)`, `(?R)`, `(?<n>a)(?&n)` answered `pcrec: internal
     * error: bad AST node` — a capture-bearing pattern routes to the VM,
     * the VM asks for its prefilter, and the prefilter build walks a node
     * it refuses. So the choice was not "ship the optimisation early", it
     * was "ship a compiler that cannot compile the module's own corpus".
     * REPORTED: S-SR17 therefore lands in wave B+C rather than wave E, and
     * wave E's remaining deliverable is the identity gate and SR-8's
     * stamps, not this predicate.
     *
     * THE COST IS MEASURED AND STATED rather than hidden, exactly as the
     * backrefs paragraph above states its own: 21x-350x on the sparse-
     * candidate shape a prefilter exists for, over the NON-RECURSIVE half
     * of the population (§8.3, on the inlined equivalents, 15 pairs
     * verified equivalent at 420 cells / 0 disagreements before any
     * timing). §8.3's sound construction — splice an acyclic callee's NFA
     * fragment, `Sigma*` for a cyclic one — is wave G's, and it is
     * designed and scheduled rather than waved at. */
    /* [DD-14 wave G] `pcrec_has_call`'s NARROWING. §8.2's argument — the
     * call-erased pattern is a DIFFERENT language, not a bigger one, so
     * the hybrid's DFA cannot be built from it — is an argument about a
     * call with no finite inlining. A SPLICED call has one and it is
     * EXACT (`src/ir/nfa.c`'s arm inlines the callee's fragment, and
     * capture erasure is the only thing it loses, as for every other
     * construct), so a pattern all of whose calls splice gets the same
     * prefilter the hand-inlined pattern gets — which is what §8.3
     * measured the previous line's absence costing at 21x-350x. A pattern
     * with even one LINKED call still gets nothing, because the machine
     * for that call cannot be built at all. */
    const bool has_call = (kinds & PF_KIND_LINKED_CALL) != 0;
    /* [VAR] THE THIRD PREDICATE, and it is MANDATORY rather than an
     * optimisation decline — `[DD-14]`'s own paragraph above is the
     * precedent, incident for incident. `src/ir/nfa.c` has NO `A_VAR` arm;
     * it falls into the same loud internal error `A_BREF` does, because a
     * variable's bytes do not exist until the call and determinization
     * cannot see them (`(${v}|ab)c` cannot be determinized without them —
     * `[FEAT-VAR]` (a)'s placement problem, deferred by Frank's 2026-09-23
     * charter).
     *
     * ENGINE SELECTION ALONE DOES NOT STOP IT. A VM-only pattern normally
     * still gets a hybrid DFA prefilter, so "VM-only" and "prefilter-free"
     * are two facts with two mechanisms: the `${...}` row's VM_ONLY stamp
     * settles the first through `forces_registry` above, and T2's `var`
     * row (a construct row, beside `backref`/`linked-call`) settles the
     * second. Without it a var-bearing pattern routes to the VM,
     * the VM asks for its prefilter, and the prefilter build walks a node it
     * refuses — the exact "a compiler that cannot compile the module's own
     * corpus" outcome wave E's paragraph describes.
     *
     * ERASING A VARIABLE IS NOT A SUPERSET EITHER, on the same one-line
     * argument: `a${v}b` with `v` = `x` matches "axb", and the erased `ab`
     * does not. So the prefilter's rejection would be a FALSE NEGATIVE, and
     * this is `A_BREF`'s case rather than `A_LOOK`'s.
     *
     * `[PATFACTS]` (D120) is the eventual general home for all three of
     * these hand-written predicates (`variables_pattern.md` §3); until it
     * lands, a third one in the shape of the first two is the tree's answer
     * and not a parallel mechanism. */
    const bool has_var = (kinds & PF_KIND_VAR) != 0;
    /* [VAR] the construct-named refusal gains its THIRD noun. The name is
     * chosen ONCE and used twice, which is what `[DD-14]`'s own two-argument
     * ternary pair was already doing and what stops the two halves of one
     * sentence naming different constructs. */
    /* [INLINE-C] 1b a callout site (T2's `callout` row) refuses too, in its
     * own words: its erasure IS a superset, so the reason is the stage's
     * decline, not the language. */
    const bool has_callout = (kinds & PF_KIND_CALLOUT) != 0;
    const char *pf_noun = has_bref ? "backreference"
                        : has_call ? "subroutine call"
                        :            "${...} variable";
    if (force_on && has_callout && !(has_bref || has_call || has_var))
        pcrec_ctx_fail(cx, why_pos,
                 "-fprefilter cannot be honoured for a pattern containing a "
                 "callout: a callout pattern has no prefilter yet "
                 "(drop -fprefilter)");
    if (force_on && (has_bref || has_call || has_var))
        pcrec_ctx_fail(cx, why_pos,
                 "-fprefilter cannot be honoured for a pattern containing a "
                 "%s: the prefilter is a capture-erased DFA, and "
                 "erasing a %s changes the language it answers "
                 "for (drop -fprefilter)",
                 pf_noun, pf_noun);
    if (force_on && force_off)
        pcrec_ctx_fail(cx, why_pos,
                 "-fprefilter and -fno-prefilter cannot both be requested");
    /* [OPT-4] THE SAME REFUSAL FOR THE LANGUAGE PAIR, and it is here
     * rather than in cli/main.c so the LIBRARY caller who sets both bits
     * gets it too — the flag pair is `pcrec_options.flags`, not a CLI
     * spelling. Placed beside its twin because it is the identical rule
     * (a request with two contradictory halves is refused, never silently
     * resolved to one of them), and the collapse decision itself is
     * `pcrec_prefilter_language`'s, which reads the two bits: this site owes
     * only the diagnostic. */
    if (pcrec_opt_has(cx->opt, PCREC_FORCE_PREFILTER_COLLAPSE) &&
        pcrec_opt_has(cx->opt, PCREC_NO_PREFILTER_COLLAPSE))
        pcrec_ctx_fail(cx, why_pos,
                 "-fprefilter-collapse and -fno-prefilter-collapse cannot "
                 "both be requested");
    if (force_on && fit->chosen != ENGM_VM)
        pcrec_ctx_fail(cx, why_pos,
                 "-fprefilter requires the VM engine; this pattern "
                 "compiles to the DFA engine, which carries no separate "
                 "prefilter to force (pass --engine=vm, or drop "
                 "-fprefilter)");
    /* [OPT-4.1] THE RESCUE IS GATED ON NON-NULLABILITY, and the gate is
     * HERE rather than with the LANGUAGE (`pcrec_prefilter_language`),
     * because on a rung the alternative to the collapsed prefilter is not
     * the exact one — the exact machine is what failed. Declining the
     * collapse there would send the compile back through the
     * construction that already overflowed (a third attempt, and the
     * expensive one); declining the PREFILTER here costs nothing and lands
     * exactly on the artifact the ladder produced before [OPT-4] existed.
     *
     * MEASURED NEED (pcrec-bench O-10 item 3, pin 96e44c2): the rescue is
     * a 2.2-4.6x WIN on five of the bench's patterns and a 1.2-9.9x LOSS
     * on three, and the rung cannot tell them apart. What separates them is
     * this predicate: `[a-z]{0,32768}` collapses to `[a-z]*`, which admits
     * a zero-length match at every position, so the filter can never
     * dismiss one and the artifact pays a scan it cannot win.
     *
     * IT APPLIES TO BOTH RUNGS, not only to the measured one. On the SIZE
     * rung the collapsed prefilter is there to make the artifact SHIP, and
     * dropping it entirely ships something strictly smaller — so the
     * uniform rule costs no pattern its compile and the size rung needs no
     * exception. (`tuning.md` §2.17 states both.)
     *
     * `-fprefilter` OUTRANKS IT, which is the one asymmetry and it is
     * do-or-die's (D46/D47.3): the decline's alternative is NO prefilter,
     * and that is precisely what an explicit `-fprefilter` forbids — a
     * request this pass cannot honour must REFUSE, never be silently
     * answered with the opposite. `-fprefilter-collapse` does NOT outrank
     * it: that flag chooses a LANGUAGE for a prefilter, not whether one
     * exists, and a caller who wants existence has `-fprefilter`. */
    /* [OPT-4.2] THE NULLABILITY DECLINE, GENERALIZED TO EVERY RUNG —
     * INCLUDING THE ONE THAT IS NOT A RUNG AT ALL. T2's rows 4-5 are its
     * two SCOPES and are never both taken for one compile, since row 4
     * requires `collapse_reason == CR_NONE` and row 5 its negation; each
     * row sits below `backref`/`linked-call`/`var` (no backreference, no
     * linked call, no variable) and reads `!force_on` (`-fprefilter` outranks the decline on
     * either scope, for [OPT-4.1]'s own reason — its alternative is no
     * prefilter at all, and forcing one on is precisely what `-fprefilter`
     * exists to demand):
     *
     *   `nullable-collapsed` (row 5)   a RUNG offered the collapsed rescue
     *     and it was refused (unchanged from [OPT-4.1] — ALSO needs the
     *     collapsible-repeat bit, because without a collapsible repeat the
     *     collapsed lowering IS the exact one and there is no distinct
     *     rescue to decline).
     *   `nullable-exact` (row 4)   the ORDINARY, un-rung
     *     hybrid's own EXACT prefilter is nullable ([OPT-4.2] — NO
     *     collapsible-repeat conjunct needed: this path never collapses
     *     anything, so there is always a concrete prefilter to decline —
     *     but it DOES need `would_prefilter`, plus `!cx->dfa_disabled`, for
     *     the r47sel-1 reason row 5 needs the collapsible-repeat bit:
     *     without them a DFA-chosen artifact, a forced `--engine=vm` build
     *     with no `-fprefilter` (R21 E-6 already turns the prefilter off
     *     there for its own reason), or a retry whose OWN prefilter machine
     *     overflowed with no collapse rung offered (`dfa_disabled &&
     *     collapse_reason == CR_NONE` — `ESEL_OVERFLOWED_DFA`/
     *     `_PREFILTER`'s own population) would each stamp "a rescue was
     *     refused" on an artifact that never had a working prefilter to
     *     refuse in the first place.
     *
     * The decline is RECORDED as the row's `esel` cell
     * (`declined-nullable-default` on row 4, `declined-nullable` on row
     * 5), which the attribution walk reads through `fit->pf_admit`; the two
     * values are kept apart because they answer different questions about
     * different populations (internal.h's `ESEL_*` comments).
     *
     * [NULLABLE-ANCH] "NULLABLE" HERE IS `empty_admits`, NOT BARE
     * NULLABILITY: an empty match whose every path crosses a non-multiline
     * `^`/`\A` AND `$`/`\Z`/`\z` exists only on a subject that is empty up
     * to a final newline, so the exact prefilter still dismisses every other
     * subject and there is nothing to decline (`^(\s+)*$`). The fact is
     * invariant under the count collapse (`X{m,n}` -> `X{min(m,1),}` keeps
     * `rmin == 0` and the OR-closure of the body's masks), so it answers for
     * the rung scope too. Bare `nullable` stays with its own readers.
     *
     * [DEC-VAR-ATTRIB] A `${...}` PATTERN NO LONGER KEEPS BARE NULLABILITY:
     * until abi 68 it did, only so its `ENGINE_SEL` read
     * `"declined-nullable-default"` (nullanch0_report.md F1), a decline that
     * decided nothing because the variable had already turned the prefilter
     * off. The `var` construct row now takes it first, and it stamps
     * `selected`, what a non-nullable variable pattern always read. */
#ifdef PCREC_CAND_TRACE
    /* [DEC-FALLBACK] §1.4 (b), asserted BEFORE the walk, so no row asks a
     * fact on the population it argues away. */
    if (has_var && (cx->collapse_reason != CR_NONE || cx->dfa_disabled))
        pcrec_fit_invariant_fail("admit-has-var", "rung or overflow", "has_var",
                              "prefilter_decision");
#endif
    /* [DEC-FALLBACK] B4 THE ADMISSION'S NULLABILITY FACT IS ASKED UP FRONT,
     * whichever row decides. The derivation T2 replaced asked it on every
     * compile, before any other conjunct, so `--emit-facts`' `used` column
     * lists `empty_admits` as consumed; the walk alone asks it only where a
     * nullability row is reached (not on a backreference, a linked call, a
     * variable, a DFA artifact or `--engine=vm`). The ask keeps that column
     * where it was (decfbB2 finding 7). Its result is the rows' to read:
     * they ask the same memoized fact again. [DEC-VAR-ATTRIB]: ONE fact for
     * every pattern; a `${...}` pattern asked bare `nullable` here until the
     * `var-nullable` row went, so its `used` column moves (declared). */
    (void)pcrec_fact_empty_admits(cx);
    /* [OPT-4.2] "would this compile build a prefilter at all, absent every
     * decline" — the default row's verdict and the rungless decline's
     * scope, read once so the decline and its baseline cannot disagree
     * about what they are declining. NOT `&& !cx->dfa_disabled` — this is
     * ALSO the default row's verdict, and on the CR_SEL1 rung
     * `dfa_disabled` is true precisely while a collapsed rescue is
     * surviving, where `fit->prefilter` must still be able to read true.
     * The DFA-overflowed-with-no-rung-offered case (`dfa_disabled &&
     * collapse_reason == CR_NONE`) is `overflow-drop`'s, ahead of the
     * default row, so nothing here needs to special-case it — only the
     * DEFAULT decline's own scope does (`pfa_default_scope`). */
    const PfAdmitSel pfas = { cx, kinds,
                              fit->chosen == ENGM_VM && cx->opt->engine != PCREC_ENGINE_VM,
                              force_on, force_off };
    const PfAdmit *row = pf_admit_walk(&pfas);
    fit->pf_admit = row;
    fit->prefilter = pf_admit_verdict(row, &pfas);
}

/* Where the attribution walk's token came from, for the trace's `attrib`
 * record: one of the first four, or `ESEL_FROM_ROW + i` for the fired
 * record's entry `i` (`Ctx.fit_seq`). */
enum { ESEL_FROM_FORCED, ESEL_FROM_TUNE, ESEL_FROM_ADMIT, ESEL_FROM_NONE, ESEL_FROM_ROW };

/* [DEC-FALLBACK] THE ATTRIBUTION WALK (docs/design/dec_fallback.md §1.7):
 * the `<PREFIX>_ENGINE_SEL` token read off the tables' cells. A named engine
 * is `forced`; else, in a later run of a compile refused for its size
 * (`Ctx.tune_returned`), `size-cap-retry`; else the admission row's cell (T2 rows 4-5); else the LATEST
 * fired ladder row whose cell for the final prefilter's survival
 * (`FIT_KEPT`/`FIT_OFF`) is not PASS, ROLE spelled by the latched
 * `dfa_was_engine`; else `selected`. Reads the fired record
 * `compile_driver` seeds (`Ctx.fit_seq`) and the admission row the fit
 * carries; writes the token's source to `*from` when `from` is not NULL.
 *
 * THE BACKWARD WALK IS THE GENERAL RULE, not a case for one sequence: "the
 * latest fired row that has something to say about this outcome". It is why
 * a size-cap row followed by a [SEL-1] row (critB1 m2), or the reverse, needs
 * no arm of its own. */
static unsigned char fit_attrib_walk(const Ctx *cx, const EngineFit *fit, int *from)
{
    int src_unused;
    if (!from) from = &src_unused;
    *from = ESEL_FROM_FORCED;
    if (cx->opt->engine != PCREC_ENGINE_AUTO) return ESEL_FORCED;
    /* [CHECKERS] U3 step 3: a fired row whose cells outrank the walk (the
     * declined lookaround DFA: the retry IS today's compile, whose own
     * admission or ladder value would hide the decline), scanned FORWARD */
    for (int i = 0; i < cx->fit_nseq; i++)
        if (cx->fit_seq[i]->attrib_first) {
            const unsigned char c = cx->fit_seq[i]->esel[fit->prefilter ? FIT_KEPT : FIT_OFF];
            if (c == ESEL_PASS) continue;
            *from = ESEL_FROM_ROW + i;
            return c;
        }
    /* A run at another `--tune` position: the artifact exists because a size
     * limit refused the one asked for, and no other stamp says so. The values this
     * hides stay legible from `_ENGINE_WHY` and the prefilter stamps. */
    *from = ESEL_FROM_TUNE;
    if (cx->tune_returned) return ESEL_SIZE_CAP_RETRY;
    *from = ESEL_FROM_ADMIT;
    if (fit->pf_admit->esel != ESEL_PASS) return fit->pf_admit->esel;
    for (int i = cx->fit_nseq; i-- > 0; ) {
        const unsigned char c = cx->fit_seq[i]->esel[fit->prefilter ? FIT_KEPT : FIT_OFF];
        if (c == ESEL_PASS) continue;
        *from = ESEL_FROM_ROW + i;
        return c == ESEL_ROLE ? (cx->dfa_was_engine ? ESEL_OVERFLOWED_DFA
                                                    : ESEL_OVERFLOWED_PREFILTER) : c;
    }
    *from = ESEL_FROM_NONE;
    return ESEL_SELECTED;
}

/* [DEC-FALLBACK] B6: the attribution walk's two ENDS, `forced` before any row
 * and `selected` after the last, are the `ENGINE_SEL` values no table row
 * produces, so their `--list-axes` cells sit here beside the walk. */
static const FbList esel_ends[] = {
    { "engine-route", 1, "forced", 0, 0, "--engine=vm / --engine=dfa",
          "the caller named the engine, so auto selected nothing" },
    { "engine-route", 9, "selected", 0, 0, "",
          "always (fallback) — auto chose on the AST and nothing overflowed" },
};

/* T2's half of `pcrec_fb_list_row` (internal.h): the admission rows' cells
 * and the walk's ends. */
const FbList *pcrec_pf_admits_list_row(const char *axis, int order, int *nmatch)
{
    const FbList *hit = NULL;
    for (size_t k = 0; k < sizeof pf_admits / sizeof pf_admits[0]; k++) {
        const FbList *l = &pf_admits[k].axlist[0];
        if (!l->axis || strcmp(l->axis, axis) || l->order != order) continue;
        if (!hit) hit = l;
        if (nmatch) (*nmatch)++;
    }
    for (size_t k = 0; k < sizeof esel_ends / sizeof esel_ends[0]; k++) {
        const FbList *l = &esel_ends[k];
        if (strcmp(l->axis, axis) || l->order != order) continue;
        if (!hit) hit = l;
        if (nmatch) (*nmatch)++;
    }
    return hit;
}

/* [DEC-FALLBACK] B7: T2 listed whole, one candidate per row (internal.h's
 * `FbTabRow`), the `desc` built from the row's cells. A row that turns the
 * prefilter off names the `--emit-ir` `prefilter` value it lists and its
 * prose (the `%s` of `overflow-drop` is the overflowed cap's name, which a
 * context-free listing writes as `<cap>`). */
bool pcrec_pf_admit_table_row(int i, FbTabRow *out)
{
    if (i < 0 || (size_t)i >= sizeof pf_admits / sizeof pf_admits[0]) return false;
    const PfAdmit *r = &pf_admits[i];
    out->name = r->name;
    out->deny = 0;
    int n = snprintf(out->desc, sizeof out->desc, "%s",
                     r->verdict == PFV_OFF ? "decides the prefilter off"
                     : r->verdict == PFV_ON ? "decides the prefilter on"
                     : "hands the decision to the engine choice");
    if (r->list && n > 0 && (size_t)n < sizeof out->desc) {
        char note[640] = "";
        const char *pct = r->note ? strstr(r->note, "%s") : NULL;
        if (pct) snprintf(note, sizeof note, "%.*s<cap>%s", (int)(pct - r->note), r->note, pct + 2);
        else if (r->note) snprintf(note, sizeof note, "%s", r->note);
        n += snprintf(out->desc + n, sizeof out->desc - (size_t)n,
                      "; --emit-ir lists prefilter \"%s\": %s", r->list, note);
    }
    return true;
}

/* The `<PREFIX>_ENGINE_SEL` token for a FINISHED fit: which of the closed
 * `ESEL_*` values records how this artifact's engine came to be chosen.
 *
 * Derived here and nowhere else, because this is the one point where the fit
 * is final AND `compile_driver`'s attempt record is in hand — the fired rows
 * (`fit_seq`), `size_drop_rung`, `dfa_disabled` and `dfa_was_engine`, all
 * read off `cx` and none of them parameters. `fit->why`'s prose and this
 * token are two readers of ONE decision (D81); neither is parsed from the
 * other. What each value MEANS, which RANGES of them a consumer may test,
 * and the history of the set live on the `ESEL_*` enum in core/internal.h
 * and not here.
 *
 * [DEC-FALLBACK] B5: THE TOKEN IS THE ATTRIBUTION WALK's (`fit_attrib_walk`,
 * above), a read of the T1/T2 cells. The nine-arm ternary it replaced, and
 * the arm-by-arm argument that the walk equals it, are dec_fallback.md §1.7;
 * B2's both-orders oracle held the two equal over the corpus until B5
 * deleted the ternary. Two facts that ternary's notes argued are now the
 * walk's SHAPE rather than prose beside it:
 * - `forced` OUTRANKS, it does not exclude: the drop rows carry no
 *   `engine == AUTO` conjunct, so a size-cap row can fire under
 *   `--engine=dfa`, and first-wins is the intended answer (the rung stays
 *   legible from the artifact's own axis stamps).
 * - A ladder cell is keyed on the FINAL prefilter. `prefilter-collapse`'s
 *   `off` cell is PASS: a size-capped VM compile can still end with no
 *   prefilter (a backreference or a linked call drops it), and stamping "a
 *   prefilter survived" would name a decision the artifact did not take. The
 *   three drop rows stamp `size-cap-retry` either way: the first two are
 *   DFA-engine (no prefilter to survive) and the third REMOVES it. */
static unsigned char esel_of(Ctx *cx, const EngineFit *fit)
{
    /* [TOUR-5] THE ONE PREMISE THE DROP ROWS' CELLS REST ON WITHOUT ASSERTING
     * (r61 F2, docs/dev/reviews/2026-09-20-r61-fable-personal-review.md):
     * "a drop of a DFA ARTIFACT's part and a DFA overflow cannot both have
     * happened to one compile". The two drops (the anchored machine, the
     * premultiplied table) answer an attempt whose machines were all built,
     * and the retry builds the same ones or fewer, so none overflows after
     * them. After an overflow selection answers the VM, so no anchored machine
     * is built; a DFA artifact can still come of it, the empty one of a pattern
     * whose prefilter shows that nothing matches, and `fit_premul_applies` asks
     * `dfa_disabled` for it (K281). If both ever held, the walk would stamp whichever row fired LAST and the
     * other would be invisible in every stamp the artifact carries: a silent
     * loss from a closed value set, K35's own shape.
     * THE PREFILTER'S DROP IS NOT OF THEM (K278): `sel1-collapse` keeps a
     * prefilter after an overflow, whose own text can be too large. There
     * `_ENGINE_SEL` reads `size-cap-retry` and `_VM_PREFILTER_WHY` the refused
     * size; `_ENGINE_WHY` names the overflow where the DFA was to be the engine,
     * and where the VM was chosen for another reason (a capture group) it names
     * that one and no stamp names the overflow (limits.md §8.4¶5a).
     *
     * A REFUSAL, NOT AN `abort()`: pcrec is a library and docs/spec/
     * match_api.md promises the compile path never aborts the caller, so
     * this reports itself the way every other impossible state in this file
     * does — through `pcrec_ctx_fail`, which unwinds to `compile_driver`'s
     * FAIL `setjmp` and returns a diagnostic. */
    /* K177: `decline-dfa-size` sets `dfa_disabled` for the DFA's SIZE, after
     * the DFA's own drop rungs, and stamps `size-cap-retry` like them, so
     * that pairing loses nothing and is not the premise's subject. */
    if (cx->size_drop_rung != SDR_NONE && cx->size_drop_rung != SDR_NO_PREFILTER &&
        cx->dfa_disabled && !cx->dfa_size_declined)
        pcrec_ctx_fail(cx, fit->why_pos,
                 "internal error: a size drop of a DFA artifact and a DFA "
                 "overflow fired on the same compile");

    return fit_attrib_walk(cx, fit, NULL);
}

#ifdef PCREC_CAND_TRACE
/* [DEC-FALLBACK] B1 THE FALLBACK TRACE's `admit` and `attrib` records
 * (docs/design/dec_fallback.md §4.2 B1), printed once per selection from the
 * finished fit and the attempt record, both already computed: no fact is
 * asked here.
 *
 * `admit`: route = the SCOPE (the collapse reason), row = the T2 row (§1.4)
 * the admission took, with the verdict. Since B4 the row IS the walk's
 * (`fit->pf_admit`); until B4 it was read off the old derivation in T2's
 * order, so the trace compare against a pre-B4 parent is what held the walk
 * to the derivation it replaced.
 *
 * `attrib`: row = the `ENGINE_SEL` token and the T1 row whose cell gave it
 * (§1.7): `forced`, `admit` (T2 rows 4-5), the latest attributing ladder row,
 * or `none` (`selected` with no cell). Since B5 the source is the
 * attribution walk's own (`fit_attrib_walk`'s `from`, re-asked here: the
 * walk asks no fact); until B5 it was read off the attempt record, so the
 * trace compare against a pre-B5 parent is what held the walk to the
 * derivation it replaced. */
static void fit_trace_admit_attrib(Ctx *cx)
{
    const EngineFit *fit = &cx->job->fit;
    const int cr = cx->collapse_reason;
    PCREC_CAND_TRACE_RECF("admit", pcrec_cr_trace_name(cr), "admit",
                          "%s pf=%d", fit->pf_admit->name, (int)fit->prefilter);

    int src;
    (void)fit_attrib_walk(cx, fit, &src);
    const char *from = src >= ESEL_FROM_ROW    ? pcrec_fit_cells_row_name(cx->fit_seq[src - ESEL_FROM_ROW])
                     : src == ESEL_FROM_FORCED ? "forced"
                     : src == ESEL_FROM_TUNE   ? "tune-return"
                     : src == ESEL_FROM_ADMIT  ? "admit"
                     :                           "none";
    PCREC_CAND_TRACE_RECF("attrib", "-", "attrib", "%s from=%s",
                          pcrec_engine_sel_name(cx), from);
}
#endif

/* ---- [STATE-CODE] unit R: WHO FINISHES A MATCH ----
 *
 * docs/design/dfa_engine/finisher_design.md. One table, first match, asked for
 * match-here and for the search. `hosts` is which engines can run the pattern if
 * its groups are no reason; `caps_verdict` is where the groups stand. A new way
 * to finish is a row here and its own `when`. */

/* Who writes the places of the groups above 0 where the DFA finishes: nobody
 * (there are none to write), the success path from the match's two ends, or the
 * second walk over the match (src/opt/mark_finish.h). */
typedef enum { FILL_NONE, FILL_ADD, FILL_WALK } FinFill;

/* The two entries a row can finish; `EngineFit.by` has them in this order. */
enum { FE_MATCH = 1u << 0, FE_SEARCH = 1u << 1, FE_BOTH = FE_MATCH | FE_SEARCH };

typedef struct FinisherRow {
    const char *name;
    unsigned    entries;                 /* FE_*: what it is asked for */
    bool      (*when)(const FinAsk *q);
    bool        built;                   /* its facts are the built machines': only
                                          * `pcrec_finisher_settle` asks it */
    unsigned    finishes;                /* one ENGM_* bit, or 0: refused */
    void      (*refuse)(const FinAsk *q); /* does not return; NULL: not refused */
    FinFill     fills;
    bool        strikable;               /* after a late no the row is struck and the
                                          * table asked again; a row for the search
                                          * alone (`pcrec_finisher_strike`) */
} FinisherRow;

static bool fin_and_conflict(const FinAsk *q)
{
    SpanPlaceOf at;
    const char *what;
    return span_refusal(q, &at, &what) != NULL;
}
static bool fin_island_conflict(const FinAsk *q) { return island_refusal(q) != NULL; }
/* The caller named the VM: the independent second derivation of every answer,
 * so nothing below may give the search or match-here to the DFA. */
static bool fin_vm_asked(const FinAsk *q) { return q->cx->opt->engine == PCREC_ENGINE_VM; }
/* [NEVER-MATCH] A VM hybrid whose machines admit no match. The prefilter's
 * language is a superset of the pattern's (it already answers every search "no
 * match" here), so its empty machines prove the pattern matches nothing, and the
 * DFA emitter's `empty` LOCATE row writes the constant matcher off the same
 * machines. Not under `-fprefilter` (do-or-die: the caller named the VM's
 * prefilter). `--emit-ir` runs this same compile, so it refuses (`ir_refuse`)
 * as on any DFA artifact. A callout pattern never has a prefilter, so no callout
 * is skipped. */
static bool fin_empty(const FinAsk *q)
{
    return q->fit->prefilter && !pcrec_opt_has(q->cx->opt, PCREC_FORCE_PREFILTER) &&
           pcrec_fact_never_matches(q->cx) == PF_NEVER_MACHINE;
}
/* The DFA whenever it can do the whole job: §5.4's zero regression is achieved
 * by not running the VM, not by the VM being fast enough. */
static bool fin_no_groups(const FinAsk *q)
{
    return fin_hosted(q) && (q->fit->caps_verdict == CAPV_NONE || q->fit->caps_verdict == CAPV_DEAD);
}
/* [ENG-TDFA] U4c (fixcap_design.md section 4.6): groups at fixed places are
 * written from the match's span, where the caller asked for the DFA or no VM can
 * run the pattern (an `&`, a UCP boundary in utf8). */
static bool fin_addition(const FinAsk *q)
{
    return fin_hosted(q) && q->fit->caps_verdict == CAPV_FIXED &&
           (q->cx->opt->engine == PCREC_ENGINE_DFA || !(q->fit->hosts & ENGM_VM));
}
/* [ENG-TDFA] T2 (tag_design.md section 5): groups that move are written by a
 * second walk, where the caller asked for the DFA and no row of
 * `pattern_declines[]` applies (a DFA that cannot run the pattern is one). */
static bool fin_group_step(const FinAsk *q)
{
    return q->cx->opt->engine == PCREC_ENGINE_DFA && q->fit->caps_verdict == CAPV_MOVING &&
           !pcrec_mark_finish_pattern_why(q->cx, q->fit);
}
/* [ENG-TDFA] U4d THE SPLIT (fixcap_design.md section 4.1): the search ends at the
 * DFA's span and match-here stays on the VM. The span must be the pattern's own,
 * so a prefilter is built and in the pattern's own language; the groups are the
 * only thing the DFA lacks; the caller did not deny the form. */
static bool fin_split(const FinAsk *q)
{
    return fin_hosted(q) && q->fit->caps_verdict == CAPV_FIXED &&
           pcrec_axis_on(q->cx->opt->flags, PCREC_NO_VM_FREE_SEARCH, 0) &&
           q->fit->prefilter && !pcrec_prefilter_collapses(q->fit);
}
static bool fin_dfa_asked(const FinAsk *q) { return q->cx->opt->engine == PCREC_ENGINE_DFA; }
static bool fin_vm(const FinAsk *q) { return (q->fit->hosts & ENGM_VM) != 0; }

/* `--engine=dfa` on a pattern the DFA cannot finish. DO-OR-DIE (D44.6): a request
 * the pattern cannot honour is refused, never downgraded. Two conflicts, two
 * texts (§9.2 item 2). The groups' names `--no-captures`, a real way out since
 * the caller asked for captures merely by not passing it; it is taken ONLY where
 * no construct needs the VM too (D67 note 1): in `(a)\Kb` the `\K` still does
 * after the groups are gone, and no flag makes it DFA-compilable, so the second
 * text names the construct. */
static void refuse_dfa(const FinAsk *q)
{
    Ctx *cx = q->cx;
    if (!q->node_why && pcrec_capv_tracked(q->fit->caps_verdict)) {
        const char *no = pcrec_mark_finish_unserved(pcrec_fact_group_offsets(cx));
        pcrec_refuse_groups(cx, q->root, no ? no : PCREC_FIN_NO_SEARCH);
    }
    pcrec_ctx_fail(cx, q->node_why ? q->node_why_pos : q->why_pos,
             "%s requires the VM engine, which --engine=dfa excludes",
             q->node_why ? q->node_why : q->why ? q->why : "this pattern");
}

/* THE ORDER. The refusals of rows 1 and 2 win over every other text, and they
 * settle every case with no VM, so `vm-asked` need not ask for one. `vm-asked`
 * stands above `empty`: a VM that was asked for is never replaced. */
static const FinisherRow finisher_rows[] = {
    { "and-refused",      FE_BOTH,   fin_and_conflict,    false, 0,        refuse_and,    FILL_NONE,  false },
    { "boundary-refused", FE_BOTH,   fin_island_conflict, false, 0,        refuse_island, FILL_NONE,  false },
    { "vm-asked",         FE_BOTH,   fin_vm_asked,        false, ENGM_VM,  NULL,          FILL_NONE,  false },
    { "empty",            FE_BOTH,   fin_empty,           true,  ENGM_DFA, NULL,          FILL_NONE,  false },
    { "no-groups",        FE_BOTH,   fin_no_groups,       false, ENGM_DFA, NULL,          FILL_NONE,  false },
    { "addition",         FE_BOTH,   fin_addition,        false, ENGM_DFA, NULL,          FILL_ADD,   false },
    { "group-step",       FE_BOTH,   fin_group_step,      false, ENGM_DFA, NULL,          FILL_WALK,  false },
    { "split",            FE_SEARCH, fin_split,           false, ENGM_DFA, NULL,          FILL_ADD,   true  },
    { "dfa-refused",      FE_BOTH,   fin_dfa_asked,       false, 0,        refuse_dfa,    FILL_NONE,  false },
    { "vm",               FE_BOTH,   fin_vm,              false, ENGM_VM,  NULL,          FILL_NONE,  false },
};

/* The row's bit in `Ctx.finisher_struck`. */
static unsigned fin_bit(const FinisherRow *r) { return 1u << (r - finisher_rows); }

/* Does a row of the DFA that fills by `f` write every group of verdict `v`.
 * Groups only the VM can track (LIVE) are written by no row of the DFA. */
static bool fill_serves(FinFill f, unsigned char v)
{
    return v == CAPV_FIXED  ? f == FILL_ADD
         : v == CAPV_MOVING ? f == FILL_WALK
         : (v == CAPV_NONE || v == CAPV_DEAD) && f == FILL_NONE;
}

/* The row that finishes `entry`, asked in selection; a refusing row does not
 * return. A row that would leave a group unwritten stops the compile here, not in
 * a wrong artifact. */
static const FinisherRow *finisher_of(const FinAsk *q, unsigned entry)
{
    const FinisherRow *r = PCREC_FIRST_ROW_OR_NONE(finisher_rows, t,
        !t->built && (t->entries & entry) &&
        !(q->cx->finisher_struck & fin_bit(t)) && t->when(q));
    if (!r)
        pcrec_ctx_fail(q->cx, q->why_pos, "internal error: no engine can compile this pattern");
    PCREC_CAND_TRACE_RECF("finisher", entry == FE_MATCH ? "match" : "search",
                          "finisher", "%s", r->name);
    if (r->refuse) r->refuse(q);
    if (!r->finishes)
        pcrec_ctx_fail(q->cx, 0, "internal error: finisher row '%s' neither refuses "
                       "nor finishes", r->name);
    if (r->finishes == ENGM_DFA && !fill_serves(r->fills, q->fit->caps_verdict))
        pcrec_ctx_fail(q->cx, 0, "internal error: finisher row '%s' leaves the "
                       "groups unwritten", r->name);
    return r;
}

/* Writes who finishes `entry`: THE ONE WRITER of `chosen` and `search`
 * (tests/core/run_core_tests.sh holds it). */
static void finisher_set(EngineFit *fit, unsigned entry, const FinisherRow *row)
{
    fit->by[entry == FE_SEARCH] = row;
    if (entry == FE_SEARCH) fit->search = row->finishes;
    else                    fit->chosen = row->finishes;
}

bool pcrec_finisher_walks(const EngineFit *f)
{
    return (f->by[0] && f->by[0]->fills == FILL_WALK) ||
           (f->by[1] && f->by[1]->fills == FILL_WALK);
}

unsigned pcrec_finisher_strike(const EngineFit *f)
{
    return f->by[1] && f->by[1]->strikable ? fin_bit(f->by[1]) : 0;
}

/* The first `built` row above `entry`'s standing one that applies, else the
 * standing one: a row below it lost to it already. */
static const FinisherRow *finisher_built(const FinAsk *q, unsigned entry)
{
    const FinisherRow *const by = q->fit->by[entry == FE_SEARCH];
    const FinisherRow *r = PCREC_FIRST_ROW_OR_NONE(finisher_rows, t,
        t < by && t->built && (t->entries & entry) && t->when(q));
    return r ? r : by;
}

/* Both are asked before either is written, since a row reads the fit. An artifact
 * moved here keeps the reason selection wrote; one the DFA writes whole has no
 * prefilter. `Ctx.product.dfa` stays: its readers ask what the machines were
 * built from. */
void pcrec_finisher_settle(Ctx *cx)
{
    EngineFit *f = &cx->job->fit;
    const FinAsk q = { .cx = cx, .fit = f };
    const FinisherRow *const m = finisher_built(&q, FE_MATCH);
    const FinisherRow *const s = finisher_built(&q, FE_SEARCH);
    if (m == f->by[0] && s == f->by[1]) return;
    PCREC_CAND_TRACE_RECF("finisher", "built", "finisher", "%s",
                          (m != f->by[0] ? m : s)->name);
    finisher_set(f, FE_MATCH, m);
    finisher_set(f, FE_SEARCH, s);
    if (f->chosen == ENGM_DFA) f->prefilter = false;
}

/* Decides which of ENGM_DFA/ENGM_VM this pattern may build, whether the VM's
 * hybrid prefilter runs ahead of it, and which `<PREFIX>_ENGINE_SEL` token
 * records how that came out — then runs the bounded-repeat ladder's two
 * analyses, which need the engine already chosen. Writes `cx->job->fit`.
 *
 * Two steps. `hosts` is the AND over `analyses[]`' masks (the registry's
 * per-construct SR-8 rows, a prior attempt's DFA overflow): which engines can
 * run the pattern. `finisher_rows[]` then answers who finishes, for match-here
 * and, once the prefilter and its language are known, for the search; the
 * groups, `--engine=` and a struck row are read there. Reads `cx->opt` and the
 * retry state `compile_driver` seeds (`dfa_disabled`, `collapse_reason`,
 * `size_drop_rung`, `finisher_struck`); the file header has the full rule
 * catalogue and why each fires where it does — read it before adding a new
 * forcing condition here. */

void pcrec_select_engine(Ctx *cx, Ast *root)
{
    EngineFit fit;
    memset(&fit, 0, sizeof fit);

    pcrec_scan_choice_bound(cx, root);   /* `attempt-look` and the WHY walks read it */
    const char *why = NULL;
    size_t why_pos = 0;
    /* [M6.4.2 / D67 note 1] THE SECOND WHY: the first NODE-DERIVED exclusion,
     * recorded alongside the first exclusion of any kind. `RX_ENGINE_WHY`'s
     * first-row rule is UNCHANGED — the stamp still reads `why`, captures-first
     * — and this exists only so a refusal (`refuse_dfa`, `island_refusals[]`)
     * can tell a conflict a flag can resolve from one no flag can. */
    const char *node_why = NULL;
    size_t node_why_pos = 0;

    /* [M6.4.2] UNTIL [DD-14] WAVE G, THE FREE DISCHARGE ran ONCE HERE, before
     * the analysis loop — NOT as a registered `discharge` hook
     * (src/opt/atomic.c's own header has the three reasons; [TOUR-5] has
     * since deleted that hook altogether).
     * Running it first is what makes the consultation's per-ROW column
     * produce a per-PATTERN answer — `--engine=dfa '[^"]*+"'` succeeds
     * because the node is GONE by the time `forces_registry` looks.
     *
     * [DD-14 wave G] IT NO LONGER RUNS *HERE*. It is `src/core/compile.c`'s
     * own line now, immediately after `pcrec_altcls` and before
     * `pcrec_callgraph_build` — because the graph is the only writer of
     * `Ast.u.call.body` and must run after every pass that REBUILDS a node
     * (this one splices an `A_ATOMIC` out), while ENGINE SELECTION now has to
     * run AFTER the graph, since §6.3's linkage is what decides whether a call
     * is structurally VM-only. Those two orders are satisfiable together only
     * with the discharge hoisted out of this pass, and hoisting it also
     * publishes the rewritten root, which this pass could not do: the
     * assignment below was to a LOCAL, so a discharge at the very ROOT was
     * dropped on the floor here and is now kept. Nothing else moves — the
     * discharge still runs before the analysis below, which is the only
     * property the paragraph above claims. */

    /* [TOUR-5] ONE PASS, not a fixpoint: with the `discharge` rewrite hook
     * deleted nothing can change the tree between rounds, so the loop that
     * used to wrap this provably ran exactly once. The file header has the
     * deletion's argument. */
    /* THE RECORDED ANSWERS (the `rec` column): read as the ROW's result,
     * never by re-asking its predicate. `writes`
     * counts each slot's writers; a slot not written exactly once is refused
     * below, so no reader sees a default or a silent second answer. */
    RowAnswer rec[REC_N] = { { 0 } };
    unsigned writes[REC_N] = { 0 };
    /* the AND over every row: what the pattern allows if its groups are no
     * reason, since the captures row does not vote */
    unsigned hosts = ENGM_DFA | ENGM_VM;
    bool why_nd = false, node_fired = false, node_walk = false;
    for (size_t i = 0; i < sizeof analyses / sizeof analyses[0]; i++) {
        const EngineAnalysis *row = &analyses[i];
        const RowAnswer ans = row->forces(cx, root);
        if (row->rec != REC_NONE) {
            rec[row->rec] = ans;
            writes[row->rec]++;
        }
        /* a reason for the VM: the row excludes the DFA, or a group can be set */
        const bool fired = !(ans.mask & ENGM_DFA) ||
                           (row->rec == REC_CAPTURES && ans.value >= CAPV_FIXED);
        if (fired && !why && !why_nd) {
            why = ans.why; why_pos = ans.pos; why_nd = row->why_from_walk;
        }
        if (fired && row->node_derived && !node_fired) {
            node_why = ans.why; node_why_pos = ans.pos;
            node_fired = true; node_walk = row->why_from_walk;
        }
        hosts &= ans.mask;
    }
    for (int k = REC_NONE + 1; k < REC_N; k++)
        if (writes[k] != 1)
            pcrec_ctx_fail(cx, 0, "internal error: recorded analysis answer "
                           "%d was written %u times, not once", k, writes[k]);
    const RowAnswer iv = rec[REC_ISLAND];
    const unsigned char caps_verdict = rec[REC_CAPTURES].value;
    /* [CHECKERS] U2e-2 R2 THE ONE WHY WALK (checkers.md (e), r135 ruled):
     * when a NODE-derived row decided a WHY, its node is the earliest one
     * the DFA really excludes (`dfa_excludes_node`), whichever row fired
     * (which rows fired still decides the captures-vs-node choice): a
     * `product` lookaround is that node only where `attempt-look` excludes
     * it (a lookbehind in the attempt form), never where the product hosts
     * it (K190, review r232). */
    if (why_nd || node_walk) {
        const Ast *n = NULL;
        earliest_dfa_excluding(cx, root, pcrec_scan_may_attempt(cx), &n);
        if (!n)
            pcrec_ctx_fail(cx, 0, "internal error: a node-derived engine "
                           "exclusion with no node to name");
        size_t p = 0;
        const char *w = node_why_text(cx, n, &p);
        if (why_nd) { why = w; why_pos = p; }
        if (node_walk) { node_why = w; node_why_pos = p; }
    }

    /* the slot was written; this is the row's exit that states no `value` */
    if (caps_verdict == CAPV_UNWRITTEN)
        pcrec_ctx_fail(cx, 0, "internal error: the captures row recorded "
                       "no verdict");

    fit.hosts = hosts;
    fit.caps_verdict = caps_verdict;
    /* a row that is neither `captures` nor node-derived answers for an
     * earlier attempt (`look-declined`, `dfa_overflow`), or is `span`'s, which
     * keeps the DFA */
    fit.dfa_over_limit = !(hosts & ENGM_DFA) && !node_fired;
    cx->island_route = iv.mask != (ENGM_DFA | ENGM_VM);

    /* WHO FINISHES A MATCH-HERE. Where the DFA does, no reason for the VM is
     * left, and its place is 0: a refusal below prints it. */
    const FinAsk q = { .cx = cx, .root = root, .fit = &fit, .iv = &iv,
                       .why = why, .why_pos = why_pos,
                       .node_why = node_why, .node_why_pos = node_why_pos };
    finisher_set(&fit, FE_MATCH, finisher_of(&q, FE_MATCH));
    if (fit.chosen == ENGM_DFA) why_pos = 0;
    else fit.why = why ? why_text(cx, why, why_pos) : "--engine=vm";
    fit.why_pos = why_pos;

    prefilter_decision(cx, &fit, why_pos);
    fit.engine_sel = esel_of(cx, &fit);

    /* the prefilter's language, where there is a forward scan to build it from:
     * that question reads the job's fit, and the driver reads this answer there */
    cx->job->fit = fit;
    if (pcrec_job_has_forward_scan(cx->job)) pcrec_prefilter_language(cx, &fit);

    /* WHO FINISHES THE SEARCH: every input of the split exists by now. */
    finisher_set(&fit, FE_SEARCH, finisher_of(&q, FE_SEARCH));
    cx->job->fit = fit;
    /* [CHECKERS] U3 step 3 the product-bearing bit's DFA conjunct
     * (internal.h `Ctx.product.dfa`, r194 F5), latched here and nowhere else */
    cx->product.dfa = fit.search == ENGM_DFA;
#ifdef PCREC_CAND_TRACE
    fit_trace_admit_attrib(cx);
#endif

    /* [ENG-BREP] the bounded-repeat ladder's analyses, run last and in the
     * ladder's own application order (D47.1), because they are the only steps
     * here that need the engine ALREADY chosen. */
    run_possessify(cx, root, &fit);
    run_revdet(cx, root, &fit);
}
