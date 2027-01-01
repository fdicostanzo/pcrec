/* [OPT-5] THE DFA SCAN EDGE: a counted class run stops being m table steps.
 *
 * docs/dev/opt5_step0_profile.md is the measurement this pass exists to act
 * on, and its §3 is the whole reason the transform is shaped the way it is.
 * The DFA's per-byte step is `state = next_state[state + class]`, whose
 * address depends on the VALUE the PREVIOUS iteration's load returned — a
 * pointer-chasing chain, measured at ~3.6 ns/byte against the VM's own 0.60
 * for the same language, on the same box, at every count from 256 to 16384.
 * The VM wins because its loop-carried register is a CURSOR: next iteration's
 * load address is computable the instant the cursor is known. **The fix is
 * address-independence, not SIMD** (§7), and it is available to the DFA
 * wherever a region of its state graph is doing nothing but counting.
 *
 * ================== WHAT IS COLLAPSED, EXACTLY ==================
 *
 * Call a state `s` SCAN-SHAPED with respect to a class SET `C` and a target
 * `E` when
 *
 *     tr[s][c] == T != E for every class c in C,  and
 *     tr[s][c] == E      for every class c not in C (and there is one)
 *
 * i.e. every byte of the set advances to the SAME state and EVERY OTHER BYTE
 * leaves by the same door. A SCAN CHAIN is a maximal run u_0 .. u_{m-1} of
 * states that are all scan-shaped for the SAME (C, E), all carry the SAME
 * accept bit A, and are linked by the set: tr[u_i][c] == u_{i+1} for c in C.
 * Its FALL-THROUGH is F = tr[u_{m-1}][C], the state m set bytes from the head.
 *
 * ONE CLASS IS THE SET OF SIZE ONE, and before [SCANEDGE-SET] it was the only
 * size: `[a-z]{0,6}`'s run is one class because nothing else in the pattern
 * distinguishes its letters. But byte classes are GLOBAL to the machine, so a
 * byte the pattern treats specially ELSEWHERE splits a run that does not care
 * about it — `\S+@\S+` puts `@` in its own class inside `\S`, and D164's `$`
 * lowering puts `\n` in its own class inside `\s+$`'s run — and the state
 * that is doing nothing but counting then advances on two classes to one
 * successor. The rule above does not ask how the classes came to be split
 * (docs/dev/lanes/trimreg_report.md §3 is the measured case).
 *
 * `[a-z]{0,6}` IS the simplest instance and not a special case of one: seven
 * states, six of them scan-shaped for (C = "a-z", E = dead) with A = 1, the
 * seventh (F) the state that has counted six. `[a-z]*` is the same shape with
 * F == u_0 — an UNBOUNDED chain of one state, which is what `*` and `+` are.
 * `[a-z]{3,10}` is TWO chains, because the exit target changes when the
 * machine starts accepting (D3's accept-pruning drops the start-anywhere
 * thread the moment an accepting thread exists, so s1/s2 leave to the start
 * state and s3..s9 leave to dead) — and the criterion below splits them
 * without knowing anything about counted repeats. `foo[a-z]{0,50}bar`'s chain
 * sits in the middle of a bigger machine and is found by the same walk.
 *
 * THE NEGATIVE CONTROL IS `([a-z]|[0-9]X){0,8}`, whose states have TWO live
 * classes going to DIFFERENT targets, so no state in it is scan-shaped for
 * any (C, E) and the machine is left exactly as it is. Sabotage row S213 is
 * the criterion loosened to admit it.
 *
 * ================== THE PRECONDITIONS (1)-(8) ==================
 *
 * Every one DECLINES rather than stretching, and every one is free on a
 * machine that carries no position view and no class context — i.e. on every
 * pattern this row was chartered for.
 *
 *  (1) SCAN-SHAPED, above. `E`'s identity is never used by the emitted code
 *      and is required only to be UNIFORM: the scan stops WITHOUT consuming
 *      the byte that ended it, and the ordinary step that follows reads
 *      tr[state][class] — which is E from any member of the chain. That is
 *      also why an EARLY exit may leave the emitted state variable at the
 *      HEAD rather than at the true u_k: the two are indistinguishable to
 *      everything downstream (same exit target, same accept bit), which is
 *      what removes the last table read from the loop.
 *
 *  (2) THE ACCEPT BIT IS CONSTANT ACROSS THE CHAIN, and `state_acc_varies`
 *      is false at each member. The scan passes positions without evaluating
 *      an accept at each of them; that is sound exactly while every position
 *      it passes carries the same bit. This is `pick_skip_states`' own rule
 *      ([M6.2] wave B) and it is here for the same reason: a skip that lands
 *      on a byte whose class does not accept would throw away every
 *      accepting position it just passed.
 *
 *  (3) NO POSITION VIEW ON ANY MEMBER (`eolvar < 0 && endvar < 0`). A view
 *      makes a state's accept differ at `pos == n-1`/`pos == n`, which are
 *      positions a scan can pass. With no view of its own a member's accept
 *      AT those positions is its base bit, so D11's hazard is not merely
 *      bounded away, it does not arise. This is what lets the scan run to `n`
 *      instead of stopping at `n - 1` the way the stay skips do.
 *
 *      [OPT-VEDGE] RELAXES (3) FOR ONE VIEW ON ONE KIND OF MACHINE. Where the
 *      walk ENDS at the subject's end (`end_is_exit`: the forward search and
 *      the anchored match-here machine — never the reverse walk, which
 *      STARTS there and steps from the view), a member may carry an END
 *      (`\z`) view and no EOL view. The END view is consulted at exactly one
 *      position, `pos == n`, and there the loop selects the view, probes its
 *      accept and stops, never stepping from it. A scan that runs to `n`
 *      therefore leaves the emitted state at the head (or at F), the view
 *      select that follows reads THAT state's END view, and the answer is
 *      right iff every member's END view carries the same accept bit — which
 *      joins the chain-compatibility test as `acc_same(.., at_end)`, beside the plain
 *      bit. One more thing the emitted block does at `n` without the view:
 *      it records the run's plain bit A at `pos` when the run stopped there.
 *      That is wrong only if A is set and the END view's bit is clear, so
 *      such a member is refused (`member_ok`). Patterns of the
 *      `(?:[a-z]{0,n})\z` whole-subject shape are the customer (docs/design/
 *      opt5_step2_twopass.md §2, docs/design/sel_cost.md T1).
 *
 *  (4) THE FALL-THROUGH'S OWN ACCEPT IS POSITION-INDEPENDENT TOO: F inherits
 *      (2) and (3). It does NOT have to agree with A, and that is the
 *      difference between collapsing `{0,n}` and collapsing counted repeats
 *      generally — `[0-9]{16}` is sixteen NON-accepting states in front of
 *      one accepting one, and an equality here would refuse every exact
 *      count in the corpus. What the equality would have bought is bought
 *      instead by the emitted block recording the two bits SEPARATELY:
 *
 *          if (A)       record( bound_reached ? pos-1 : pos );
 *          if (bound_reached) { state = F; if (acc(F)) record(pos); }
 *
 *      (a DEAD F is not a state to store: the block leaves the walk there,
 *      K224, `emit_scan_edge`)
 *
 *      The first line may be left out only where the second covers it, which
 *      is the RECORD RULE's question and not the two bits': a reverse walk
 *      over a pending lookbehind keeps the LEAST `pos + distance`, and F's
 *      accept may lie further right than the run's (K277, the emitter's
 *      `acc_next_covers`).
 *
 *      and each of the four (A, acc(F)) combinations is right by that
 *      reading. `pos-1` is the last position the run occupied in a CHAIN
 *      state when the bound was reached, which is where A's bit stops
 *      applying; getting it wrong in one direction is a span that does not
 *      accept, and in the other a lost match at the end of a subject. The
 *      direction object spells the step-back (`- 1` forward, `+ 1` reverse),
 *      because a reverse walk's "last accepting position" is the FURTHEST
 *      BACK one.
 *
 *  (5) IT IS WORTH IT: `m >= PCREC_MIN_SCAN_CHAIN` (2, src/core/limits.def),
 *      or the chain is the unbounded self-loop. A one-state bounded "chain"
 *      is one table step, and collapsing it would move emitted bytes to buy
 *      nothing. The 2 is a limits.def row rather than a literal since
 *      [OPT-EDGE] STEP 1.1, and that row carries the MEASUREMENT that keeps
 *      it at 2 on the new loop (studies/scan_edge_ladder/run_floor.sh: no
 *      arm separation at m=2, 3 or 4 beyond the per-round range, so D77's
 *      "no gap, no move" applies).
 *
 * ================== WHY THE INTERIOR STATES CAN BE DELETED ==================
 *
 * This is the half that buys the SIZE (`[a-z]{0,16384}`'s forward table is
 * 65,540 bytes of `unsigned short` and its accept table another 65,540; after
 * this pass the machine has TWO states). It rests on one claim about the
 * EMITTED loop, and the claim has to be true rather than likely:
 *
 *     when the ordinary step runs, the state variable never holds a chain
 *     head together with a byte of that head's scan class.
 *
 * SINCE [OPT-EDGE] STEP 1 the emitted loop has two paths through its body
 * and the argument is about both. The GENERIC path is, in order: the accept
 * probe, the candidate-start prefilter, the stay skips, the position-view
 * select, the viewed accept probe, and the tail (bound check, then the step,
 * then the ONE stop test). The EDGE path is entered only from that stop test
 * (and once from the loop's entry) and is, in order: the accept probe, the
 * prefilter WHERE `s0` IS ITSELF A HEAD, THE SCAN EDGES, and then it rejoins
 * the generic path at the position-view select. So:
 *
 *   - the state variable holds a head only where the edge path runs. It is
 *     written in exactly FIVE places — the loop's ENTRY SEED, the STEP, the
 *     offset-set prefilter's RESEED, the position-view SELECT, and the
 *     RESOLVE phase SWITCH (the twin install) — and each is answered by a
 *     different thing:
 *       the STEP is guarded by the stop test;
 *       the ENTRY SEED installs an arbitrary member of the seed family, and
 *         since [OPT-EDGE] STEP 1.1 the loop's entry dispatch asks the
 *         general question about it (`is_stop`, the loop's own test;
 *         no dead conjunct, K185) instead of an equality against `s0`, so a seeded head
 *         reaches the edge path;
 *       the RESEED writes MID-BODY, after the stop test has been passed, and
 *         nothing can see it — so precondition (8) refuses a BOUNDED
 *         chain's head outright, on the machines whose prefilter reseeds
 *         where the reseed can fire (`pcrec_dfa_scan_state_written`); an
 *         unbounded head keeps its self-loop cell, so the step after the
 *         write lands on it again and the stop test sees it (r208);
 *       the view SELECT and the twin SWITCH each write the variable and are
 *         followed by an ordinary STEP with no stop test between, so a head
 *         they install is stepped from at once, its killed cell read —
 *         precondition (6) answers both: a target of either is a VIEW
 *         target, its chain trimmed to start one link later, or refused
 *         (`in_degrees` marks twins `viewtgt`, not `seedtgt`: (8) is inert on
 *         the reverse machines that own twins, r173 TWIN-1/TWIN-2);
 *   - on the edge path the scan edge still runs AFTER everything that can
 *     advance the position (the prefilter, which is replayed there for
 *     exactly this reason) and BEFORE everything that cannot (the view select
 *     and both probes move nothing), so it sees the position the step reads;
 *   - the edges are still each their OWN `if` in sequence, never an `else if`
 *     behind the prefilter, so a prefilter that just skipped onto a class-C
 *     byte cannot preempt one, and two chained edges still fire in one pass
 *     (precondition (7));
 *   - a chain head is excluded from `pick_skip_states`, so no stay skip fires
 *     at one — which is also why the stay skips are NOT replayed on the edge
 *     path;
 *   - and the scan consumes every class-C byte the bound allows, so when it
 *     returns either the byte at the position is not class C, or the bound
 *     was reached and the state is F rather than the head.
 *
 * `tr[head][C]` is therefore unreachable, and the pass sets it to -1 (dead) —
 * the value every existing reader of the table already handles. It is not a
 * lie the emitter has to remember: the emitted comment at the edge says the
 * table cell is dead BECAUSE the scan owns that byte.
 *
 * A member is deleted only when the chain's own class edge is its ONLY way
 * in. `indeg` counts every in-edge in the machine — transitions, the start
 * state, both seed families, and both view links — so a state some other part
 * of the graph can reach is kept, and the chain is TRUNCATED there rather
 * than the whole chain being refused.
 *
 * ================== WHAT THIS PASS IS NOT ==================
 *
 * It is not a counted-repeat rewrite. Nothing here looks at the AST, at
 * `{m,n}`, or at which construct produced the states; the criterion is a
 * property of the transition table and finds the same shape wherever subset
 * construction put it (memory `pcrec-general-mechanisms-not-special-cases`).
 * It is not SIMD either — §7 of the profile is explicit that a vector run
 * extension stacks ON TOP of this and is [OPT-SIMD]'s row, not a substitute.
 *
 * the internal key `PCREC_XKEY(VIEW_EDGE)` (a test lever) denies both [OPT-VEDGE] relaxations
 * — (3)'s above and (6)'s trim in `collect` — and leaves the pass the one
 * that shipped before them, byte for byte.
 *
 * Pure computation: plain malloc/free (minimize.c beside it moved onto a
 * scope, [ARENA-SCOPES] F1), and the only
 * `pcrec_ctx_fail` paths are the allocation-failure ones, which free every live
 * local before they longjmp. */

#include <stdlib.h>
#include <string.h>

#include "core/internal.h"

/* At most this many scan edges are emitted per machine.
 *
 * IT USED TO BE A HOT-PATH BUDGET and since [OPT-EDGE] STEP 1 it is not: each
 * edge WAS a compare against the state variable on the loop's generic path,
 * which is what made it "the same kind of budget `pick_skip_states` spends
 * four of". Under the shared sentinel the generic path carries NO per-edge
 * compare at all, so what remains is an EMITTED-BYTES budget and a bound on
 * the edge path's own `if` chain. The number has not been re-measured against
 * that reading (D77: the floor and the ceiling are both measured on the new
 * loop, [OPT-EDGE]'s next rung, not guessed here).
 *
 * The chains are taken LONGEST FIRST, so what a machine with more than four
 * gives up is always the smallest saving available to it. */
#define SCAN_MAX_EDGES PCREC_MAX_SCAN_EDGES

typedef struct {
    int head, cls, span, next;   /* `cls` = the set's lowest class; `span` -1 == unbounded */
    int nmembers;                /* head included; == span for a bounded chain */
} Chain;

/* True iff the state's accept bit is the same under every class context
 * (precondition (2)'s half that is not about position). */
static bool class_invariant(const Dfa *d, const DState *st)
{
    return pcrec_dstate_accept_uniform(d, st);   /* [CHECKERS] U2e ACCEPT-UNIFORM */
}

/* Preconditions (2) and (3), asked of one state — AND, since [OPT-5] STEP 2,
 * the same question the start-pinned search's P2 asks of the forward machine's
 * start state, which is why the body moved out of this file's `member_ok` and
 * became `pcrec_state_view_invariant` below.
 *
 * IT IS ONE PREDICATE WITH TWO READERS, and lifting it was the point rather
 * than tidiness. The two questions are the same question — "does this state's
 * accept depend on WHERE it is or on WHAT COMES NEXT" — and a second copy in
 * `src/gen/emit_dfa.c` would be a parallel mechanism for a general fact, which
 * memory `pcrec-general-mechanisms-not-special-cases` forbids and which this
 * file's own header already apologised for spelling locally. The apology is
 * discharged: `state_acc_varies`' definition still lives in the emitter and is
 * still about a different question (skip eligibility, which ignores the
 * position views entirely).
 *
 * ONE CONSEQUENCE THE STEP 2 NOTE RECORDS AND THIS COMMENT REPEATS AT THE
 * SITE: this predicate is STRICTER than STEP 2's soundness needs. The elision
 * needs only the view variant's ACCEPT BIT to agree; this refuses a state that
 * carries a view variant at all (`eolvar`/`endvar`). That is deliberate and
 * conservative — sharing one derivation is worth a smaller accepted population
 * — and the relaxation is a separate soundness argument with its own trigger
 * (the note's §7 item 14). */
static inline bool view_invariant(const Dfa *d, const DState *st)
{
    return st->eolvar < 0 && st->endvar < 0 && class_invariant(d, st);
}

bool pcrec_state_view_invariant(const Dfa *d, const DState *st)
{
    return view_invariant(d, st);
}

/* Membership eligibility for a scan chain, preconditions (2) and (3): the
 * state's accept is the same under every class context, and it carries no
 * position view — or, with `end_view_ok` ([OPT-VEDGE], the file header's
 * relaxation of (3)), only an END view whose bit the scan's own `pos == n`
 * exit can stand in for. */
static bool member_ok(const Dfa *d, const DState *st, bool end_view_ok)
{
    /* u2efix: the file's own inline copy of the one predicate (the call
     * cost +0.14% instructions on `a{1,4200}`'s 4,200 states) */
    if (view_invariant(d, st)) return true;
    if (!end_view_ok || st->eolvar >= 0 || !class_invariant(d, st)) return false;
    /* `endvar >= 0` here. The emitted block records the run's plain bit at a
     * stop on `n` without consulting the view, so a set plain bit over a
     * clear END bit would be recorded where the view says no. */
    const DView *pv = &st->up[UPC_PLAIN], *ev = &d->st[st->endvar].up[UPC_PLAIN];
    /* [CHECKERS] U2e ... and a recorded END differs where its distance or
     * its EDGE accept does (r164 R-4: the shared position compare; the
     * value stays the one-directional truth test above) */
    return !(pv->accept && (!ev->accept || pcrec_dview_dist_cmp(ev, pv) != 0));
}

/* Precondition (1), keyed by the set's LOWEST class: is `s` scan-shaped for
 * (C, *exit), where C is every class going where `cls` goes and `cls` is the
 * smallest of them? The key makes each set of each state found exactly once. */
static bool shaped(const Dfa *d, int s, int cls, int *exit)
{
    const int *tr = d->st[s].tr;
    int e = -2, seen = 0;
    for (int c = 0; c < d->ncls; c++) {
        if (tr[c] == tr[cls]) {
            if (c < cls) return false;               /* not the set's key */
            continue;
        }
        if (!seen) { e = tr[c]; seen = 1; }
        else if (tr[c] != e) return false;          /* the exit is not uniform */
    }
    if (!seen) return false;         /* nothing outside the set: no "every other" */
    *exit = e;
    return true;
}

/* True iff `s` and `t`, both shaped for one key and one exit, advance on the
 * same class set (two sets can share a lowest class). */
static bool same_set(const Dfa *d, const int *exitv, int s, int t)
{
    for (int c = 0; c < d->ncls; c++)
        if ((d->st[s].tr[c] != exitv[s]) != (d->st[t].tr[c] != exitv[t])) return false;
    return true;
}

/* State `s`'s accept VALUE under the plain (no-view) class, 0 for s < 0. A
 * value and not a truth (D164 B3, endmark.md §R.3): on a tagged machine it is
 * the distance set, and a chain whose members differ in it would merge
 * different ends (S3's `\n{1,4}$`). On an untagged machine it is 0/1, so
 * every chain this pass builds there is unchanged. */
static int acc_of(const Dfa *d, int s)
{ return s < 0 ? 0 : d->st[s].up[UPC_PLAIN].accept; }

/* True iff member-eligible `t` can follow `s` in one chain: the same class
 * set, the same exit, and the same accept bit both where the scan passes and
 * at its `pos == n` exit. */
/* The accept OUTPUT of `s` (the plain view, or with `at_end` the one it
 * answers at `pos == n`: its END view's, or its own where it has none, which
 * keeps the pre-[OPT-VEDGE] chains of a view-free machine unchanged) equals
 * `t`'s: [CHECKERS] U2e the value `acc_of` reads AND the
 * distance and EDGE accept (`pcrec_dview_accept_cmp`), so two members that
 * record different ends never merge (checkers.md §3.2 item 5's comparator
 * row). On a checker-free machine the extra members are zero. */
static const DView acc_none;   /* the all-zero accept output of `s < 0` */

/* u2efix: inline, the zero view file-scope (read-only): this compare runs
 * O(states x candidates) times per machine, and the out-of-line call with a
 * per-call zeroed local cost +0.8% instructions on a 4,200-state build
 * (`a{1,4200}`, measured against U2d) */
static inline bool acc_same(const Dfa *d, int s, int t, bool at_end)
{
    if (at_end) {
        if (s >= 0 && d->st[s].endvar >= 0) s = d->st[s].endvar;
        if (t >= 0 && d->st[t].endvar >= 0) t = d->st[t].endvar;
    }
    const DView *a = s < 0 ? &acc_none : &d->st[s].up[UPC_PLAIN];
    const DView *b = t < 0 ? &acc_none : &d->st[t].up[UPC_PLAIN];
    return pcrec_dview_accept_cmp(a, b) == 0;
}

/* [CHECKERS] U2e-2 R8 (checkers.md (b), r167 U1): a chain member's SHAPE
 * is every per-state column a STOP can read: its exit, its accepts, its set,
 * and its RESOLVE twin (a stop inside the run leaves the HEAD, and the
 * reverse switch reads the head's twin: on a counted lookbehind run the
 * twins differ per member, so no chain spans them). Forward machines carry
 * twin 0 throughout, so no forward chain changes. */
static bool same_shape(const Dfa *d, const bool *ok, const int *exitv, int s, int t)
{
    return ok[t] && exitv[t] == exitv[s] && acc_same(d, s, t, false)
        && acc_same(d, s, t, true) && same_set(d, exitv, s, t)
        && d->st[t].twin == d->st[s].twin;
}

/* Every in-edge in the machine, counted once per source, so "this state is
 * reachable only as the next link of its own chain" is a number and not an
 * argument. The ROOTS count: a seed state the start dispatch selects has no
 * transition pointing at it and must never be deleted. */
static void in_degrees(const Dfa *d, int *indeg, bool *viewtgt, bool *seedtgt)
{
    memset(indeg, 0, (size_t)d->n * sizeof(int));
    memset(viewtgt, 0, (size_t)d->n * sizeof(bool));
    memset(seedtgt, 0, (size_t)d->n * sizeof(bool));
    for (int s = 0; s < d->n; s++) {
        for (int c = 0; c < d->ncls; c++) {
            int t = d->st[s].tr[c];
            if (t >= 0 && t < d->n) indeg[t]++;
        }
        int v = d->st[s].eolvar, e = d->st[s].endvar;
        if (v >= 0 && v < d->n) { indeg[v]++; viewtgt[v] = true; }
        if (e >= 0 && e < d->n) { indeg[e]++; viewtgt[e] = true; }
        /* [CHECKERS] U2d the reverse switch `SW` (checkers.md §3.9) is an
         * in-edge AND installs its twin as the state variable mid-walk.
         * U2e-2 (b) built the switch and measured WHICH kind of target that
         * is: the emitted switch installs the twin and STEPS AT ONCE (no
         * stop test between, the design's "record, switch, step"), so a twin
         * that heads a chain has its killed cell read by that step -- exactly
         * precondition (6)'s VIEW-target hazard, not (8)'s reseed one. It is
         * marked a view target, so its chain is trimmed to start one link
         * later (or refused), as a view target's is. Witness: `(?<=b{3})b+`
         * on `bbbb` from 2 (libpcre2 `3 4`; marked a seed target, the step
         * from the twin head 18 read its killed cell: nomatch). */
        int w = d->st[s].twin - 1;
        if (w >= 0 && w < d->n) { indeg[w]++; viewtgt[w] = true; }
    }
    if (d->s0 >= 0 && d->s0 < d->n) indeg[d->s0]++;
    for (int u = 0; u < d->natoms; u++) {
        /* THE SEED FAMILIES ARE ALSO A ROOT SET FOR PRECONDITION (8) below,
         * and that is why `seedtgt` is filled on the same pass rather than
         * recomputed: "how many ways in does this state have" and "is this
         * state one the start dispatch or the prefilter's reseed can INSTALL"
         * are two readings of the same three loops. `d->s0` is deliberately
         * NOT marked — the reseed's fallback arm writes `s0` at a point where
         * the state variable already holds `s0`, so it can never CHANGE the
         * state to a head, which is the only thing (8) is about. */
        if (d->s1u[u] >= 0 && d->s1u[u] < d->n)
        { indeg[d->s1u[u]]++; if (d->s1u[u] != d->s0) seedtgt[d->s1u[u]] = true; }
        if (d->s1g[u] >= 0 && d->s1g[u] < d->n)
        { indeg[d->s1g[u]]++; if (d->s1g[u] != d->s0) seedtgt[d->s1g[u]] = true; }
    }
    /* [CHECKERS] U2c-3 the start-index column's rows past row 0 (row 0 IS
     * `s1u[]`, counted above) are seed targets of the same kind
     * (checkers.md §3.10: "the column's targets join indeg[]/seedtgt[]"). */
    for (int i = d->natoms; d->seedcol && i < d->nprime * d->natoms; i++) {
        int t = d->seedcol[i];
        if (t >= 0 && t < d->n) { indeg[t]++; if (t != d->s0) seedtgt[t] = true; }
    }
}

/* ---- the walk ----------------------------------------------------------- */

/* Collect every maximal chain over ONE class set, named by its lowest class
 * `cls`. Fixing the key first is what keeps this linear: a scan-shaped state
 * has exactly TWO distinct targets, so it has at most two candidate sets (the
 * classes going to either target, the other target being the exit) and is
 * `ok` under at most two keys — `[a-z]{0,n}`'s own two-class alphabet being
 * the common machine where both are tried, and the chain rules below
 * deciding which, if either, is a run. */
static int collect(const Dfa *d, int cls, const int *indeg, const bool *ok,
                   const bool *viewtgt, const bool *seedtgt,
                   bool prefilter_reseeds, bool end_view_ok, bool trim_view_head,
                   const int *exitv, bool *haspred,
                   Chain *out, int cap, int nout)
{
    /* A HEAD is a member with no COMPATIBLE predecessor over this class. One
     * forward pass answers it for every state at once — the O(n^2) reverse
     * lookup this replaced is not a style question at this scale: `a{0,25000}`
     * already spends fifteen seconds in minimization (K25) and a second
     * quadratic beside it would be the same defect twice. */
    memset(haspred, 0, (size_t)d->n * sizeof(bool));
    for (int p = 0; p < d->n; p++) {
        if (!ok[p]) continue;
        int t = d->st[p].tr[cls];
        if (t < 0 || t >= d->n || pcrec_dfa_stays(d, p, cls)) continue;
        if (same_shape(d, ok, exitv, p, t)) haspred[t] = true;
    }

    for (int cand = 0; cand < d->n && nout < cap; cand++) {
        int s = cand;
        if (!ok[s] || haspred[s]) continue;
        /* PRECONDITION (6), and it is a MEASURED one — the deletion argument
         * had a hole exactly here and `a{0,4}$` found it, 87 cells of
         * tests/possessify/possessify.rxt reporting the right match END and
         * the wrong START.
         *
         * The argument says the ordinary step can never read `tr[head][C]`,
         * because the scan consumed that byte whenever the STATE VARIABLE
         * held the head. But under a position view the step does not read
         * the state variable: `emit_scan_loop` steps from `f->src`, which at
         * `pos + 1 >= n` is the VIEW-SELECTED state — so a state whose
         * `$`/`\Z`/`\z` view POINTS AT the head puts the head into the step
         * with the scan edge never having run, and the killed cell is read
         * after all. `a{0,4}$`'s reverse machine is exactly that: its start
         * state has no transitions at all and reaches the counting chain
         * only through its EOL view.
         *
         * The RESOLVE twin switch is the same shape (install the twin, then
         * step with no stop test between; checkers.md (b)): a twin that heads
         * a chain is a view target for this rule, and `in_degrees` marks it so.
         *
         * Refusing a head that is any state's view target is exact and
         * costs nothing on a machine with no views, where `f->src` IS the
         * state variable. Precondition (3) is the neighbouring rule and NOT
         * the same one: (3) is about a member's OWN view, this is about
         * being someone else's.
         *
         * [OPT-VEDGE] TRIMS THE HEAD RATHER THAN REFUSING THE CHAIN — the
         * file's "truncated, not refused" rule applied at the front. The
         * hazard is the view-selected step INTO `s` reading `tr[s][C]`;
         * leave `s` an ordinary state and start the chain at its class
         * successor `t`, and every step into `t` is an ordinary step whose
         * result the loop's stop test sees. `t` needs `indeg == 1` (its only
         * way in is `s`, so it is nobody's view target or seed itself) and
         * the chain's shape. `(?:[a-z]{0,n})\z`'s REVERSE machine is the
         * customer: its start state reaches the counting chain only through
         * its END view, so the chain's would-be head is that view's target
         * and the whole reverse walk kept one table step per byte. */
        if (viewtgt[s]) {
            int t = d->st[s].tr[cls];
            if (!trim_view_head || t < 0 || t >= d->n ||
                pcrec_dfa_stays(d, s, cls) || indeg[t] != 1 ||
                !same_shape(d, ok, exitv, s, t))
                continue;
            s = t;
        }
        /* PRECONDITION (8), [OPT-EDGE] STEP 1's, NARROWED AT STEP 1.1 TO THE
         * HAZARD IT IS ACTUALLY FOR. It exists because the emitted loop no
         * longer tests for a head on its generic path: under the shared
         * sentinel the loop learns "the state is a head" from THE STEP'S
         * RESULT — `emit_scan_loop`'s one stop test — so anything else that
         * WRITES the state variable would install a head the edge block never
         * sees, and the ordinary step would then read `tr[head][C]`, the cell
         * this pass kills.
         *
         * TWO THINGS WRITE IT, and STEP 1 refused both with one rule while
         * naming only the first. They are not the same hazard:
         *
         *  - the offset-set prefilter's RESEED (`pf_emit_ofs_reseed`) writes
         *    `s1u[upc(s[cand-1])]` MID-BODY, after skipping. The loop has
         *    already passed its stop test by then and nothing can see it, so
         *    the head must not exist in the first place. THAT is what this
         *    precondition is, and `prefilter_reseeds` is the emitter's own
         *    axis-B answer for this machine (`pcrec_dfa_scan_state_written`);
         *  - axis D's `seeded` START INITIALIZER writes the same family, but
         *    ONCE PER SEARCH and BEFORE the loop, where `emit_scan_loop`'s
         *    entry dispatch is looking. STEP 1 left that dispatch asking
         *    `state == cell_of(s0)`, which is exact only while this rule
         *    refuses every other seed target — so the entry's correctness was
         *    a fact about this pass, written down in a comment in the
         *    emitter. STEP 1.1 gave the entry the general question
         *    (`is_stop`, the loop's own; no dead conjunct, K185), and the obligation is
         *    discharged where it belongs.
         *
         * MEASURED, which is why the narrowing is a change and not a tidy-up:
         * 9 of the 11 corpus artifacts this rule cost an edge carry
         * `byte-class` or `memchr` prefilters, which advance the position and
         * never write the state — all `\b`/`\B` shapes, and all of them
         * seeded onto a NON-`s0` head, i.e. exactly the population the entry
         * dispatch had to be generalised for first.
         *
         * `s0` was never refused (`in_degrees`' own comment says why: the
         * reseed's fallback arm writes `s0` at a point where the state
         * variable already holds `s0`). The neighbouring rule (6) is about
         * being a VIEW target and is not this one. `src/gen/emit_dfa.c`'s
         * `dfa_form_derive` RE-DERIVES this rule from the machine it is about
         * to emit, so a form that turns out to reseed after all is a loud
         * internal error rather than a scan the loop never enters.
         *
         * [r208 CONTRACT-2] IT BINDS THE BOUNDED FORM ONLY, and so it is
         * tested below the unbounded branch rather than here. The hazard is
         * the step after the write reading `tr[head][C]`, the cell the pass
         * KILLS; an unbounded head's cell is its own self-loop and is never
         * killed (see the branch), so the step from a reseeded unbounded head
         * lands on that head again and the ONE stop test sends it down the
         * edge path. Refusing it cost a speed regression and protected
         * nothing (`(?<=ab)a*` under the lever: x1.63 instructions).
         * READ ON PRIMED MACHINES ONLY, by scope and not by soundness: on a
         * seeded machine the same exemption moves 50 DEFAULT artifacts
         * (`\b(cat|dog)\b`: edge none -> bitmap; lane u3bbfix's sweep), a
         * default change this lever fix may not make; checkers.md's open
         * list carries it (`seeded-edge-fire`). */
        if (prefilter_reseeds && seedtgt[s] && !pcrec_dfa_primed(d)) continue;
        int a = acc_of(d, s);

        /* THE UNBOUNDED FORM: the head's class edge is its own self-loop.
         * `*` and `+` are exactly this, and it is one state rather than a run,
         * so precondition (5)'s `m >= PCREC_MIN_SCAN_CHAIN` does not apply to
         * it. It also needs
         * no part of the deletion argument, because a chain of one deletes
         * nothing and leaves the self-loop in the table where it was.
         *
         * ONE SHAPE IS REFUSED HERE AND IT IS THE UNANCHORED WRAP'S OWN.
         * A NON-ACCEPTING self-loop at `s0` is the start-anywhere thread —
         * `[a-z]{3,10}`'s s0 stays put on every byte that is not a letter —
         * and the candidate-start prefilter already owns that position and
         * that byte set (`cand_from_escapes` derives its table from exactly
         * this row). Emitting a scan edge for it would spend one of this
         * machine's four slots re-skipping bytes the prefilter has skipped,
         * ahead of the counted chains the slots are for. `[a-z]*`'s own s0
         * self-loop is ACCEPTING and is kept: a machine whose start state
         * accepts has no candidate-start prefilter at all. */
        if (pcrec_dfa_stays(d, s, cls)) {
            if (s == d->s0 && !a) continue;
            out[nout].head = s; out[nout].cls = cls;
            out[nout].span = -1; out[nout].next = s;
            out[nout].nmembers = 1;
            nout++;
            continue;
        }

        /* precondition (8), above: a reseedable head of a BOUNDED chain */
        if (prefilter_reseeds && seedtgt[s]) continue;
        /* THE BOUNDED FORM. Extend while the next state is a compatible
         * member AND is reachable ONLY through this chain — a member some
         * other part of the graph can also reach stays, and the chain is
         * truncated in front of it rather than refused. */
        int m = 1, cur = s;
        for (;;) {
            int t = d->st[cur].tr[cls];
            /* back to the chain's head, from `cur`: not "does `cur` stay" */
            if (t < 0 || t >= d->n || t == s) break;
            if (!same_shape(d, ok, exitv, s, t)) break;
            if (indeg[t] != 1) break;                /* an outside way in */
            cur = t;
            m++;
        }
        int f = d->st[cur].tr[cls];
        if (m < PCREC_MIN_SCAN_CHAIN) continue;      /* precondition (5) */
        /* Precondition (4): the LANDING state's accept must be the same at
         * every position, so the emitted `if (acc(F)) record` line is right
         * wherever the run happens to end. It need NOT equal the chain's own
         * bit -- the emitted block records the two separately, which is what
         * admits an EXACT count (`[0-9]{16}`: sixteen non-accepting states in
         * front of one accepting one) rather than only the `{0,n}` family. */
        if (f >= 0 && f < d->n && !member_ok(d, &d->st[f], end_view_ok)) continue;
        out[nout].head = s; out[nout].cls = cls;
        out[nout].span = m; out[nout].next = f;
        out[nout].nmembers = m;
        nout++;
    }
    return nout;
}

/* ---- selection: longest first, no overlaps ------------------------------ */

/* qsort comparator ranking chains: unbounded (span < 0) beats any bounded
 * chain, then more members wins, then the lower head state number for a
 * deterministic tie-break. */
static int chain_cmp(const void *a, const void *b)
{
    const Chain *x = a, *y = b;
    /* An unbounded chain saves every byte of an arbitrarily long run, so it
     * outranks any bounded one; below that, longer runs first, then the lower
     * state number so the choice is deterministic across builds. */
    if ((x->span < 0) != (y->span < 0)) return x->span < 0 ? -1 : 1;
    if (x->nmembers != y->nmembers) return y->nmembers - x->nmembers;
    if (x->head != y->head) return x->head - y->head;
    return x->cls - y->cls;   /* one state's two sets: the order they were found */
}

/* Finds every maximal SCAN CHAIN in `d` — a run of states sharing one
 * (class, exit, accept) shape, the file header's "counted class run"
 * property — and DELETES the chain, leaving one edge the emitter turns
 * into a bounded loop instead of `m` table steps. `prefilter_reseeds`
 * threads axis-B's own reseed fact through to precondition (8), narrowed at
 * [OPT-EDGE] STEP 1.1 to the ONE hazard it actually guards (a mid-body
 * state-variable write the emitted loop's stop test cannot see).
 * `end_is_exit` says the machine's walk ends at `pos == n` and never steps
 * from an END view there — the forward and anchored machines, not the
 * reverse one — which is what lets [OPT-VEDGE] admit END-viewed members
 * (precondition (3)'s relaxation). A no-op
 * under `-fno-scan-edge`, which is the soundness gate, not merely an
 * observability flag — see the file's own comment at that check. */
void pcrec_scanedge_dfa(Ctx *cx, Dfa *d, bool prefilter_reseeds, bool end_is_exit)
{
    /* THE DENIAL IS HERE AND NOWHERE ELSE THAT MATTERS. The emitter's own
     * axis reports the same flag so `--list-axes` can name it, but the
     * SOUNDNESS gate is this one: with the pass off, no state carries an
     * annotation and no state has been deleted, so the artifact is the one
     * the pre-[OPT-5] compiler emitted, byte for byte. */
    if (pcrec_opt_has(cx->opt, PCREC_NO_SCAN_EDGE)) return;
    if (d->n <= 0 || d->ncls < 2) return;
    /* [ENG-TDFA] RF-4 the edge runs a chain's steps as a count, so a step's
     * operations would be lost: no such machine comes here. */
    if (pcrec_dfa_has_ops(d))
        pcrec_ctx_fail(cx, 0, "internal error: the scan-edge pass was given a "
                       "machine whose steps run operations");
    bool vedge = !pcrec_cx_xhas(cx, PCREC_XKEY(VIEW_EDGE));
    bool end_view_ok = vedge && end_is_exit;

    int    n     = d->n;
    /* [CHECKERS] U2e-2 r175 ANSWERS-2 the edge-read population's renumbered
     * copy (`PcrecDfaFacts.edge_read`, a per-state column like the seeds),
     * taken from the arena HERE, before the heap scratch below, so a refusal
     * in the allocation strands nothing (K155). */
    uint8_t *eread = d->facts.edge_read ? pcrec_arena_alloc(&cx->arena, (size_t)n) : NULL;
    int   *indeg = malloc((size_t)n * sizeof(int));
    bool  *ok    = malloc((size_t)n * sizeof(bool));
    bool  *hp    = malloc((size_t)n * sizeof(bool));
    bool  *vtg   = malloc((size_t)n * sizeof(bool));
    bool  *stg   = malloc((size_t)n * sizeof(bool));
    bool  *drop  = calloc((size_t)n, sizeof(bool));
    /* CALLOC, NOT MALLOC — the one array here whose entries are written
     * CONDITIONALLY (`shaped()` below sets `exitv[s]` only on its one
     * return-true path, and `ok[s] = member_ok(...) && shaped(...)`
     * short-circuits `shaped()` entirely when `member_ok` is false), where
     * every other array above is either malloc'd-then-fully-overwritten in
     * one unconditional pass (`indeg`/`vtg`/`stg` by `in_degrees()`,
     * `ok` by the loop below) or, like `drop`, needs its rest-state to be a
     * real value.
     *
     * `collect()`'s three reads of `exitv[]` (:325, :396, :432) are each
     * gated by the matching `ok[]` entry, and that gate is sound: `ok[s]`
     * is true iff `shaped()` returned true for `s`, which happens iff it
     * reached its one write of `*exit` — there is no path back to a
     * `return true` that skips it. So a read of an unwritten `exitv[s]` is
     * unreachable, PROVEN over the two-function pair, not merely believed.
     *
     * gcc -fanalyzer 15 (Linux, the I-61 run, 2026-09-09) flags line :325's
     * `exitv[p]` read as CWE-457 anyway: `ok`'s boolean content and
     * `exitv`'s per-element written-ness are two different heap regions
     * correlated only through `shaped()`'s side effect, and the analyzer's
     * per-element tracking does not carry that correlation across the
     * malloc'd array once state-widened over the building loop's own index
     * — the same "table-driven code" shape CLAUDE.md's situation index
     * already names as this tool's common false-positive class. MEASURED
     * on the same box/compiler (gcc 15.2.0, Ubuntu): switching this one
     * allocation to `calloc` — a pure defensive initialization, since the
     * proof above already rules out a live read of the unwritten value —
     * silences it with no other code change; every other array's shape
     * (fully overwritten before any read, values never depended on for
     * their identity) is unaffected and stays `malloc`. */
    int   *exitv = calloc((size_t)n, sizeof(int));
    int   *remap = malloc((size_t)n * sizeof(int));
    Chain *found = malloc((size_t)(n + 1) * sizeof(Chain));
    if (!indeg || !ok || !hp || !vtg || !stg || !drop || !exitv || !remap || !found) {
        free(indeg); free(ok); free(hp); free(vtg); free(stg); free(drop);
        free(exitv); free(remap); free(found);
        pcrec_ctx_nomem(cx);
    }
    in_degrees(d, indeg, vtg, stg);

    int nfound = 0;
    for (int cls = 0; cls < d->ncls && nfound < n; cls++) {
        for (int s = 0; s < n; s++)
            ok[s] = member_ok(d, &d->st[s], end_view_ok) && shaped(d, s, cls, &exitv[s]);
        nfound = collect(d, cls, indeg, ok, vtg, stg, prefilter_reseeds,
                         end_view_ok, vedge, exitv, hp, found, n, nfound);
    }
    if (nfound == 0) {
        free(indeg); free(ok); free(hp); free(vtg); free(stg); free(drop);
        free(exitv); free(remap); free(found);
        return;
    }
    qsort(found, (size_t)nfound, sizeof(Chain), chain_cmp);

    /* `remap` doubles as the claim map while selecting: -2 marks a state
     * already spoken for by an accepted chain (as head or as interior), so a
     * second chain over the other class of a two-class machine cannot claim a
     * state twice. */
    for (int i = 0; i < n; i++) remap[i] = -1;

    int nedges = 0;
    int taken[SCAN_MAX_EDGES];
    for (int i = 0; i < nfound && nedges < SCAN_MAX_EDGES; i++) {
        Chain *ch = &found[i];
        bool clash = false;

        /* PRECONDITION (7): TWO EDGES THAT CHAIN MUST BE EMITTED IN ORDER,
         * and the emitter walks states ASCENDING, so the link must run that
         * way too. `[a-z]{3,10}` is the shape: its first chain's
         * fall-through IS its second chain's head, and the emitted blocks
         * are plain `if`s in sequence, so after the first sets `state = F`
         * the second fires in the SAME iteration and consumes the run. If
         * the second block sat EARLIER in the sequence it would already have
         * been passed, and the ordinary step would read `tr[F][C]` — the
         * cell this pass killed. Requiring the source's head to have the
         * smaller index makes "emitted in dependency order" a property of
         * the state numbering rather than of a sort the emitter has to keep
         * in step with; compaction is monotone, so a link that satisfies it
         * here still satisfies it after renumbering. Subset construction
         * numbers a fall-through after its head in the ordinary case, so
         * this refuses very little — and what it refuses is one edge, never
         * a wrong answer. */
        for (int k = 0; k < nedges && !clash; k++) {
            const Chain *y = &found[taken[k]];
            if (y->next == ch->head && y->head > ch->head) clash = true;
            if (ch->next == y->head && ch->head > y->head)  clash = true;
        }
        if (clash) continue;

        int cur = ch->head;
        for (int k = 0; k < ch->nmembers; k++) {
            if (remap[cur] == -2) { clash = true; break; }
            cur = d->st[cur].tr[ch->cls];
            if (cur < 0 || cur >= n) break;
        }
        if (clash) continue;

        cur = ch->head;
        for (int k = 0; k < ch->nmembers; k++) {
            remap[cur] = -2;
            if (k > 0) drop[cur] = true;   /* the head always survives */
            cur = d->st[cur].tr[ch->cls];
            if (cur < 0 || cur >= n) break;
        }
        taken[nedges] = i;
        DState *hd = &d->st[ch->head];
        int adv = hd->tr[ch->cls];
        for (int c = 0; c < d->ncls; c++)
            if (hd->tr[c] == adv) hd->scan_set[c >> 3] |= (uint8_t)(1u << (c & 7));
        hd->scan_span   = ch->span;
        hd->scan_next   = ch->next;
        /* PERIOD 1 IS THE ONLY PERIOD THIS PASS BUILDS (manager ruling R3;
         * `DState.scan_period`'s own comment carries the reasoning). It is
         * written explicitly rather than left at the constructor's zero so
         * the emitter's assertion has something true to check, and so the
         * day a period-k criterion lands the two sites disagree loudly
         * instead of silently. */
        hd->scan_period = 1;
        /* THE HEAD'S SET EDGES ARE THE SCAN EDGE NOW. The table cells are set
         * dead because the emitted step can never read them (the file
         * header's argument), and dead is the one value every existing reader
         * of this table already handles correctly — `cand_from_escapes` in
         * particular still counts these classes as candidate starts, which it
         * must, since a match really can begin on one of their bytes. */
        if (ch->span > 0)
            for (int c = 0; c < d->ncls; c++)
                if (pcrec_scan_has(hd, c)) hd->tr[c] = -1;
        nedges++;
    }

    /* ---- compaction AND the sentinel renumbering, in ONE permutation ---
     *
     * [OPT-EDGE] STEP 1. Two facts are settled by one `remap`: the interior
     * members are DROPPED (the size half of [OPT-5], unchanged), and the
     * surviving HEADS are moved to the TOP of the row space so that "dead
     * or a scan-edge head" is one unsigned compare in the emitted loop.
     *
     * WHY THE TOP AND NOT BELOW ZERO. The emitted loop already pays one
     * sentinel test per iteration (`if (is_dead(state)) break;`), and
     * [OPT-EDGE]'s mechanism is to make the edge heads share THAT test
     * instead of buying one compare per edge on the generic path. Sharing it
     * needs the non-states and the heads to form ONE contiguous range at one
     * end of the id space. The heads must also stay VALID TABLE ROWS, because
     * the ordinary step still reads a head's row for every class but its own.
     * Putting them at the TOP satisfies both with a table base bias of zero:
     * the dead sentinel is already above every live cell under BOTH
     * representations (premultiplied dead is 65535 and `PREMUL_MAX_ENTRIES`
     * keeps the largest cell `(n-1)*ncls` below it; the indexed form's dead
     * is -1, whose UNSIGNED reading is UINT_MAX), so `(unsigned)s >= FLOOR`
     * with `FLOOR = cell_of(n - nheads)` tests dead-or-head and nothing else.
     * `src/gen/emit_dfa.c`'s `emit_scan_loop` is the reader, and it CHECKS
     * this layout rather than assuming it.
     *
     * THE RELATIVE ORDER OF THE HEADS IS PRESERVED, which is what keeps
     * precondition (7) true after the move: (7) requires a chain whose
     * fall-through is another chain's head to have the SMALLER index, the two
     * states in question are both heads, and a permutation that keeps heads
     * in their existing relative order keeps their comparison.
     *
     * THE MOVE IS NOT MONOTONE, so unlike minimize.c's compaction it cannot
     * write into `d->st` in place — a head moving UP would clobber a state
     * not yet visited. The rows are permuted through a scratch array; each
     * row's `tr` is an arena pointer that travels with its struct and is
     * rewritten exactly once. */
    int m = 0;
    for (int i = 0; i < n; i++)
        if (!drop[i] && d->st[i].scan_span == 0) remap[i] = m++;
    for (int i = 0; i < n; i++)
        if (!drop[i] && d->st[i].scan_span != 0) remap[i] = m++;
    for (int i = 0; i < n; i++)
        if (drop[i]) remap[i] = -1;

    bool moved = (m < n);
    for (int i = 0; i < n && !moved; i++) if (remap[i] != i) moved = true;
    if (moved) {
        DState *ns = malloc((size_t)m * sizeof(DState));
        if (!ns) {
            free(indeg); free(ok); free(hp); free(vtg); free(stg); free(drop);
            free(exitv); free(remap); free(found);
            pcrec_ctx_nomem(cx);
        }
        for (int i = 0; i < n; i++) {
            if (remap[i] < 0) continue;
            DState *st = &d->st[i];
            for (int c = 0; c < d->ncls; c++) {
                int t = st->tr[c];
                /* A surviving state cannot point at a dropped one: a dropped
                 * state had in-degree 1 and its one in-edge was the chain's,
                 * from a state that is either dropped too or the head, whose
                 * cell this pass has already killed. The guard is what makes
                 * that a checked claim rather than a comment. */
                st->tr[c] = (t < 0 || remap[t] < 0) ? -1 : remap[t];
            }
            if (st->eolvar >= 0) st->eolvar = remap[st->eolvar];
            if (st->endvar >= 0) st->endvar = remap[st->endvar];
            if (st->twin > 0) st->twin = remap[st->twin - 1] + 1;   /* U2d: a root, kept */
            if (st->scan_span != 0 && st->scan_next >= 0)
                st->scan_next = remap[st->scan_next];
            ns[remap[i]] = *st;
        }
        memcpy(d->st, ns, (size_t)m * sizeof(DState));
        free(ns);
        d->n = m;
        if (d->s0 >= 0) d->s0 = remap[d->s0];
        for (int u = 0; u < d->natoms; u++) {
            if (d->s1u[u] >= 0) d->s1u[u] = remap[d->s1u[u]];
            if (d->s1g[u] >= 0) d->s1g[u] = remap[d->s1g[u]];
        }
        /* [CHECKERS] U2c-3 the start-index column, a root like `s1u[]` */
        for (int i = 0; d->seedcol && i < d->nprime * d->natoms; i++)
            if (d->seedcol[i] >= 0) d->seedcol[i] = remap[d->seedcol[i]];
        if (eread) {
            for (int i = 0; i < n; i++)
                if (remap[i] >= 0) eread[remap[i]] = d->facts.edge_read[i];
            d->facts.edge_read = eread;
        }
    }

    free(indeg); free(ok); free(hp); free(vtg); free(stg); free(drop);
    free(exitv); free(remap); free(found);
}
