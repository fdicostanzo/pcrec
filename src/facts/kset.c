/* [PATFACTS] step 3.4 — THE K-SET WALK (fact `kset_walk`, E3): which bytes
 * every match must carry at each offset from its OWN start, as the pattern's
 * NFA proves them, reading no prior and no decision — and the necessary run's
 * PIN on it (fact `run_pin`, below) (docs/design/patfacts/
 * design.md §1, §4.2.1). Lifted out of `src/opt/prefix_k.c`, whose offset-k
 * SELECTION reads this fact through `pcrec_fact_kset_walk` and stays there
 * (carve-out (c)); the selection's per-offset rates, which the walk used to
 * compute inline, moved with it (r1 A2). docs/design/offset_k_skip.md §3 is
 * the derivation's domain.
 *
 * THE ONE FACT THAT DECIDES WHAT THIS WALKS. The candidate-start filter pcrec
 * shipped before [OPT-K] derives its byte set from the forward DFA's START
 * STATE (`cand_from_escapes` in src/gen/emit_dfa.c): the bytes on which the
 * start state does not stay put. That is exact at offset 0 and USELESS past
 * it, because an ENG_UNANCH DFA state is the merge of the threads from EVERY
 * subject position — after four bytes of `\d{4}-`, the state carries threads
 * at 4, 3, 2, 1 and 0 digits, so "a byte that does not return the machine to
 * the start state" at offset 4 is `[0-9-]`, not `-`, and the selectivity is
 * gone.
 *
 * The thread whose bytes we want to constrain is the one from the CANDIDATE
 * START ALONE, and the only place it exists on its own is the pattern's own
 * NFA, walked from `Nfa.anch_start` — the state `pcrec_nfa_wrap_unanchored`
 * puts the self-loop in FRONT of, and which it deliberately leaves pointing
 * at the pattern (src/ir/nfa.c). That is why this is an E3 fact, sealed only
 * on the `ENG_UNANCH` branch right after the wrap (design §3): the count-
 * collapse ladder may rebuild `Job.nfa` before that point, and `ENG_ATTEMPT`
 * never wraps it, so a walk anywhere else would read a machine whose meaning
 * is not this one's.
 *
 * WHY IT IS SOUND. A match beginning at subject position p runs a thread from
 * `anch_start`; after j consumed bytes that thread sits in some NFA state of
 * `frontier[j]` (this walk's set, closed over epsilon and over every
 * assertion — an assertion is passed as though it held, which can only make a
 * set LARGER); its next byte is consumed by an N_CLASS state of that set; so
 * `s[p+j]` is in `S_j`, the union of those states' classes. The walk stops the
 * moment N_ACCEPT enters the frontier, because from there the match may be
 * over and `s[p+j]` need not exist at all. Every failure mode of the analysis
 * — an assertion it cannot evaluate, an alternation of unequal widths, a
 * bounded repeat that lets the frontier fan out — makes some `S_j` bigger,
 * and a bigger set only ever makes a consumer test less. There is no
 * direction in which this walk can refuse a start the scan would have
 * accepted.
 *
 * [OPT-LITSCAN] S1 — THE PIN (fact `run_pin`, docs/design/literal_scan/litscan_s1.md
 * §1.1): whether the necessary run the `req_run` fact carries sits at a
 * fixed offset from every match's start — the smallest `o` at which the
 * walk's own singletons spell the run byte for byte. It is the coincidence of
 * two facts the record already owns, not a second analysis, and it depends
 * on `(the walk, the req_run fact)` alone: never on the DFA, the cost model
 * or the offset-k selection. Invariants a reader relies on:
 *   - it reads THE SAME `req_run` window the pre-check emits (`bytes`/`len`,
 *     not `whole`), so the pin and the pre-check it may dominate cannot
 *     describe two different runs — a later fix to the run pre-check must
 *     not fork this field (litscan_s1.md R3-2). That is also why it is a
 *     DERIVED fact: the window is a speed choice (design §4.1);
 *   - a denied run (`-fno-req-run`/`-fno-req-byte`) has `len == 0`, so
 *     nothing is pinned;
 *   - on a count-collapsed prefilter `Job.nfa` is the superset language, and
 *     a pin true of every superset match is true of every exact one;
 *   - IT IS A PURE NFA+WINDOW FACT, and so it is TRUE on some artifacts whose
 *     forward scan carries no offset-0 prefilter at all (`DFA_PF_NONE`) —
 *     until [PATFACTS] step 3.4 it was computed only inside the offset-k
 *     selection, which runs only where there is one, and read 0 there by
 *     accident of call order. Every reader therefore owes the KIND GATE
 *     (design §4.5): src/gen/emit_dfa.c reads it through `us_run_pin`,
 *     which applies it. */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "core/internal.h"
#include "facts/facts_derive.h"
#include "facts/nfa_width.h"

/* ---- THE WALK ------------------------------------------------------------
 *
 * `frontier[j]` is the set of NFA states a thread from the candidate start
 * can occupy after consuming exactly j bytes, closed over epsilon. The
 * closure passes every assertion node UNCONDITIONALLY: `\b` at offset 0 is
 * true on some subjects and false on others, and a set that assumes it true
 * is the superset, hence the sound direction. */

typedef struct {
    const Nfa *nfa;
    uint8_t   *seen;      /* one byte per NFA state, generation-stamped */
    unsigned char gen;
    int       *stack;
    int        nstack;
    int       *defer;     /* the assertions phase 1 stopped at (their t1) */
    int       *cur, ncur; /* the closed frontier: N_CLASS states only */
    bool       accept;    /* N_ACCEPT is in the closure */
    /* [START-LANDING] the closure's two EXACT flags (start_landing.md §2.7):
     * N_ACCEPT reached on an ASSERTION-FREE epsilon path, and an assertion
     * node reached at all. The walks that pass assertions read `accept`; the
     * one-character fact reads these two as its declines. */
    bool       accept_free;
    bool       asrt;
    long long  steps;     /* states expanded so far (`walk_trace`) */
} Walk;

/* Pushes NFA state `s` onto the frontier walk's stack if in range and not
 * already seen this generation. */
static void wpush(Walk *w, int s)
{
    if (s < 0 || s >= w->nfa->n) return;
    if (w->seen[s] == w->gen) return;
    w->seen[s] = w->gen;
    w->stack[w->nstack++] = s;
}

/* Drains the stack into the closure. An assertion is PASSED (`pass`) or
 * stopped at, its successor kept in `defer` for the second phase. */
static void wdrain(Walk *w, bool pass, int *ndefer)
{
    while (w->nstack > 0) {
        int s = w->stack[--w->nstack];
        const NState *st = &w->nfa->st[s];
        w->steps++;
        switch (st->k) {
        case N_CLASS:
        /* [UCP] U3 unreachable: every entry below declines an island NFA,
         * whose character edges are not one byte (`Nfa.lower.island`). Listed for
         * the absent `default:`'s reason above. */
        case N_WCHAR:
            w->cur[w->ncur++] = s;
            break;
        case N_ACCEPT:
            w->accept = true;
            break;
        case N_SPLIT:
            wpush(w, st->t1);
            wpush(w, st->t2);
            break;
        case N_EPS:
        case N_MARK:   /* a finish's NFA only, which no fact reads; it asks nothing */
            wpush(w, st->t1);
            break;
        /* EVERY ASSERTION IS PASSED. Listing them one by one rather than
         * writing `default:` is deliberate: a new NKind must come here and be
         * classified, and the compiler says so. A new CONSUMING kind treated
         * as an assertion would be the one unsound direction this file has,
         * so the absent `default` is the check that prevents it. */
        case N_EOL:
        case N_CTX:
        case N_GSTART:
        /* [K50] The character-boundary gate is an assertion like the rest, and
         * PASSING it is the sound direction here for this file's own reason: a
         * passed assertion widens the frontier, and a wider frontier skips
         * less. It is also UNREACHABLE from this walk's root — the walk starts
         * at `Nfa.anch_start`, the pattern's own first state, and
         * `pcrec_nfa_wrap_unanchored` builds the gate on the SELF-LOOP's split,
         * which `anch_start` deliberately does not name. The arm is here
         * because the absent `default:` above requires every kind to be
         * classified, and an unreachable kind still has a right answer. */
        case N_CSTART:
        /* [CHECKERS] U2 a checker row is an assertion too, and passing it
         * is this file's sound direction (a wider frontier skips less). */
        case N_CHK:
            w->asrt = true;
            if (pass) wpush(w, st->t1);
            else      w->defer[(*ndefer)++] = st->t1;
            break;
        }
    }
}

/* Close `seeds` over epsilon and assertions, leaving the N_CLASS members in
 * `w->cur` and setting `w->accept` if the match may already be over. ONE
 * closure, two phases: the exact one (assertions stopped at, which sets
 * `accept_free`), then the assertions passed — so the set is the passing
 * closure every frontier walk here reads, and the exact flags come free. */
static void wclose(Walk *w, const int *seeds, int nseeds)
{
    int ndefer = 0;
    if (++w->gen == 0) {   /* the stamp wrapped: forget every old generation */
        memset(w->seen, 0, (size_t)w->nfa->n);
        w->gen = 1;
    }
    w->nstack = 0;
    w->ncur = 0;
    w->accept = false;
    w->asrt = false;
    for (int i = 0; i < nseeds; i++) wpush(w, seeds[i]);
    wdrain(w, false, &ndefer);
    w->accept_free = w->accept;
    for (int i = 0; i < ndefer; i++) wpush(w, w->defer[i]);
    wdrain(w, true, &ndefer);
}

/* Allocates walk `w` over `nfa` from `cx`'s arena (zeroed: generation 0 is
 * no generation) and closes it over the pattern's own anchored start. */
static void wstart(Ctx *cx, Walk *w, const Nfa *nfa)
{
    /* [CHECKERS] U2b a checker-bearing NFA walks like any other: wdrain
     * PASSES an N_CHK as an assertion, so the frontier is the ERASE
     * lowering's superset, the walk every reader of this file has today
     * (checkers.md §3.10's decline readers are U2e's, and a wider frontier
     * only skips less). */
    w->nfa = nfa;
    w->gen = 0;
    w->steps = 0;
    w->seen  = pcrec_arena_alloc(&cx->arena, (size_t)nfa->n);
    w->stack = pcrec_arena_alloc(&cx->arena, (size_t)nfa->n * sizeof(int));
    w->defer = pcrec_arena_alloc(&cx->arena, (size_t)nfa->n * sizeof(int));
    w->cur   = pcrec_arena_alloc(&cx->arena, (size_t)nfa->n * sizeof(int));
    int seed = nfa->anch_start;
    wclose(w, &seed, 1);
}

/* THE ITERATOR'S STEP: the frontier one byte deeper, every consuming state
 * stepped on every byte it admits (the union), `next` scratch of `nfa->n`. */
static void wadvance(Walk *w, int *next)
{
    int nnext = 0;
    for (int i = 0; i < w->ncur; i++) next[nnext++] = w->nfa->st[w->cur[i]].t1;
    wclose(w, next, nnext);
}

/* THE VISIT'S STEP: like `wadvance`, but the marks of every earlier depth are
 * kept, so the frontier holds only the states no shallower depth reached and
 * a visit to the end expands each state once. */
static void wvisit(Walk *w, int *next)
{
    int nnext = 0;
    for (int i = 0; i < w->ncur; i++) next[nnext++] = w->nfa->st[w->cur[i]].t1;
    w->ncur = 0;
    w->accept = false;
    for (int i = 0; i < nnext; i++) wpush(w, next[i]);
    wdrain(w, true, NULL);
}

/* The union of the classes the frontier's consuming states read — i.e. the
 * bytes a thread from the candidate start may consume next. Returns how many. */
static int frontier_union(const Walk *w, uint8_t set[256])
{
    int count = 0;
    memset(set, 0, 256);
    for (int i = 0; i < w->ncur; i++) {
        const uint8_t *cls = w->nfa->st[w->cur[i]].cls;
        for (int b = 0; b < 256; b++) if (cls_has(cls, (unsigned)b)) set[b] = 1;
    }
    for (int b = 0; b < 256; b++) if (set[b]) count++;
    return count;
}

/* Fills `*o` with the walk over `nfa` from its anchored start: `k[j]` is the
 * byte set every match carries at offset j, for j < `nwalk`. `nwalk == 0`
 * where offset 0 already says nothing (the walk's own stop conditions below).
 * Reads the NFA alone — no prior, no DFA, no option — and allocates its
 * scratch from `cx`'s arena, once per attempt (the record memoizes it). */
void pcrec_kset_walk(Ctx *cx, const Nfa *nfa, KsetWalk *o)
{
    memset(o, 0, sizeof *o);

    /* [UCP] U3 an island NFA's character edges are not one byte each, so it
     * has no byte offsets to state: the walk says nothing (`nwalk == 0`). */
    if (nfa->n <= 0 || nfa->anch_start < 0 || nfa->anch_start >= nfa->n ||
        nfa->lower.island)
        return;

    Walk w;
    wstart(cx, &w, nfa);
    int *next = pcrec_arena_alloc(&cx->arena, (size_t)nfa->n * sizeof(int));

    /* The walk's own offset 0. `w.accept` here means the pattern matches
     * empty, which makes every offset test vacuous. The selection's caller
     * (`unanch_start`) excludes it before asking (`start_acc`), but this is a
     * FACT, asked on every `ENG_UNANCH` route including those, so it is
     * checked rather than assumed. */
    if (w.accept || w.ncur == 0) return;
    o->k[0].k = 0;
    o->k[0].count = frontier_union(&w, o->k[0].set);
    if (o->k[0].count == 0 || o->k[0].count >= 256) return;
    for (int b = 0; b < 256; b++) if (o->k[0].set[b]) o->k[0].byte = b;
    o->nwalk = 1;

    for (int j = 1; j < PCREC_PREFIX_K_MAX; j++) {
        /* THE STOP CONDITIONS, in the order they must be asked.
         *
         * (a) the match may already be over, so `s[p+j]` need not exist;
         * (b) the frontier is empty (nothing consumes) — the same thing;
         * (c) the walk got wide enough that the union is the alphabet, at
         *     which point every further offset is at least as wide and the
         *     walk has nothing left to say. */
        if (w.accept || w.ncur == 0) break;
        wadvance(&w, next);
        if (w.accept || w.ncur == 0) break;

        uint8_t set[256];
        memset(set, 0, sizeof set);
        for (int i = 0; i < w.ncur; i++) {
            const uint8_t *cls = w.nfa->st[w.cur[i]].cls;
            for (int b = 0; b < 256; b++) if (cls_has(cls, (unsigned)b)) set[b] = 1;
        }
        int count = 0, byte = 0;
        for (int b = 0; b < 256; b++) if (set[b]) { count++; byte = b; }
        if (count == 0 || count == 256) break;

        PrefixK *pk = &o->k[o->nwalk];
        pk->k = j;
        memcpy(pk->set, set, 256);
        pk->count = count;
        pk->byte = byte;
        o->nwalk++;
    }
}

/* Whether the k-set walk `o` proves run position `j` of `r` at walk offset
 * `k`: one member there, and it is the run's own byte. */
static bool pin_proved(const KsetWalk *o, const ReqRun *r, int k, int j)
{
    return o->k[k].count == 1 &&
           o->k[k].byte == pcrec_run_byte(r, j);
}

/* The pin of the stretch around run position `x` of `r` (an exact one) into
 * `*pin`, unpinned where none: the maximal exact stretch `[s0, e0)` holding
 * `x` inside the run's consumed extent `[clo, chi)` (span_arms L3/L2, D-6: a
 * position inside a lookbehind or a lookahead is no consumed byte, so no pin
 * claims it), placed at every walk offset `ro` for its start; at each
 * placement the pinned part is the LONGEST sub-stretch around `x` the walk
 * proves (`pin_proved`), and the pin is the longest over every placement,
 * ties to the smallest offset. Where the whole stretch is proved that is exactly the
 * whole-or-nothing pin (review r55 B), and it is never shorter. */
static void pin_around(const KsetWalk *o, const ReqRun *r, int x, RunPin *pin)
{
    int s0, e0, clo, chi;
    *pin = (RunPin){ false, 0, 0, 0, 0 };
    pcrec_run_cons(r, &clo, &chi);
    for (s0 = x; s0 > clo && pcrec_run_byte(r, s0 - 1) >= 0; s0--) {}
    for (e0 = x + 1; e0 < chi && pcrec_run_byte(r, e0) >= 0; e0++) {}
    if (e0 - s0 < 2) return;
    /* R-38 K38-2 (span_runs_sheet.md §4.2): the WHOLE run, CLIPPED per
       placement to the walk's reach, `l = min(e0 - s0, nwalk - ro)`; the
       clipped stretch must still hold the pick (`x - s0 < l`) and be two
       positions, else that placement is no pin (and no later one is, as
       `l` only shrinks). Inside the clip, run position `j` sits at walk
       offset `ro + j - s0`; the proved part around the pick is `[a, b)`. */
    for (int ro = 0;; ro++) {
        int l = e0 - s0 < o->nwalk - ro ? e0 - s0 : o->nwalk - ro;
        if (l < 2 || x - s0 >= l) break;
        if (!pin_proved(o, r, ro + x - s0, x)) continue;
        int a = x, b = x + 1;
        while (a > s0 && pin_proved(o, r, ro + a - 1 - s0, a - 1)) a--;
        while (b < s0 + l && pin_proved(o, r, ro + b - s0, b)) b++;
        if (b - a >= 2 && (!pin->pinned || b - a > pin->len))
            *pin = (RunPin){ true, ro + a - s0, a, b - a, x - a };
    }
}

/* Fills `*pin` from the walk `o` and the shipped run `r`: a stretch of the
 * run's exact positions that the walk's singletons spell at a fixed offset.
 * Any satisfying offset is a true statement; the smallest is deterministic,
 * and a later one would only ever be a lost opportunity for the run rows,
 * never a wrong answer.
 *
 * [OPT-LITSCAN] S4 C3 WHICH STRETCH (litscan_s4.md §2.3.5, r2 R2-C3). A pin
 * is a fact about EXACT positions (one-member sets): a wider position has
 * two or more members and the walk's `count == 1` test could never claim it
 * anyway. So PICK — the one
 * PICK primitive, byte candidates — over the run's exact positions in
 * REVERSE order (ties and the NONE answer to the rightmost, the run scan
 * index's own rule), and the stretch is the one around the picked position
 * (`pin_around`), when it has at least two (the floor's 16 bits). On
 * an exact run the exact positions are the whole window, so the pick is the
 * window's own `idx` (the same primitive over the same candidates), the
 * stretch is the window and the pin is the pre-row one exactly. A masked
 * position makes no pin claim; a shorter stretch is a lost opportunity,
 * never an unsound one.
 *
 * THE PIN CLAIMS ONLY WHAT THE WALK PROVES (span_arms §14.4 L1, review r55
 * B; the same rule answers L2's §14.1 A5). The run walk can state MORE than
 * the k-set walk proves: a lookaround's guard narrows a masked position to
 * one byte (`xy(?=bc)[bc]c`, run `xybc` over the walk `x y [bc] c`), and a
 * run can reach past where the walk ends (K38-2's clip). So the pick's
 * candidates are the exact positions the walk can PIN (`pin_around` pins
 * them), and the stretch is the proved part around the pick. Where the
 * whole-or-nothing form pinned, its pick is still a candidate and still
 * wins (PICK is an argmin, so dropping losers keeps the winner) and its pin
 * is unchanged; a position the walk cannot prove no longer takes the pick
 * from one it can.
 *
 * ONLY THE CONSUMED EXTENT (span_arms §14.3 D-6, L3/L2): the pick's candidates
 * and the stretch lie inside `pcrec_run_cons`'s `[lo, hi)`, so a run that
 * begins inside a lookbehind or ends inside a lookahead pins only bytes a
 * match consumes (an empty extent pins nothing); the gen readers' widening
 * (`walk_proves`' `d >= 0` refusal) keeps the stated span consumed too. */
void pcrec_run_pin(const KsetWalk *o, const ReqRun *r, const uint32_t *rate,
                   RunPin *pin)
{
    unsigned char cand[PCREC_MAX_REQ_RUN_SCAN];
    int pos[PCREC_MAX_REQ_RUN_SCAN], nc = 0, lo, hi;
    RunPin p;

    *pin = (RunPin){ false, 0, 0, 0, 0 };
    if (r->whole_len < 2) return;
    pcrec_run_cons(r, &lo, &hi);
    for (int i = hi - 1; i >= lo; i--) {
        int b = pcrec_run_byte(r, i);
        if (b < 0) continue;
        pin_around(o, r, i, &p);
        if (p.pinned) { cand[nc] = (unsigned char)b; pos[nc] = i; nc++; }
    }
    if (nc == 0) return;
    pin_around(o, r, pos[pcrec_find_pick(rate, cand, NULL, nc, 0)], pin);
}

/* ---- [START-LANDING] THE ITERATOR'S SECOND CONSUMER: THE BYTE WIDTH -------
 *
 * Fact `width` (E3, docs/design/start_landing.md §3.1): the interval
 * `[bmin, bmax]` of the BYTE lengths of the pattern's matches, from the same
 * graph the k-set walk steps, assertions PASSED (they consume
 * nothing, so passing them yields a superset of paths, and a bound proved on
 * a superset holds on the set). `bmin` is the first depth whose frontier
 * reaches accept; `bmax` the last such depth where the frontier empties, or
 * `PCREC_W_UNBOUNDED` where a frontier is still live past the NFA's state
 * count: every consuming state consumes one byte, so a path that long repeats
 * a state, which is a cycle. `bmin` is -1 where no depth accepts. BYTES, from
 * the NFA, never `pcrec_cwmax`/`pcrec_lbw_*` (characters, §3.1's table).
 *
 * NO STATE IS STEPPED TWICE ([KSET-QUAD]; the frontier-per-depth form cost
 * the SUM of the frontiers, quadratic on a counted word alternation, whose
 * frontier grows with the depth). Both bounds are path lengths in the graph
 * the frontier walk steps (edge length 1 out of a consuming state, 0 out of
 * any other), and each is read in time linear in the NFA:
 *   - `bmin` is the SHORTEST path to accept: a depth-by-depth visit that
 *     keeps its visited marks across depths, since a state met again deeper
 *     cannot lie on a shorter path. The visit ends with every reachable
 *     state marked, which is the graph `width_max` reads;
 *   - `bmax` is the LONGEST path to accept (`width_max`). A frontier is still
 *     live past the state count exactly where a reachable cycle holds a
 *     consuming state, whether or not that cycle can reach accept: the same
 *     condition gives `PCREC_W_UNBOUNDED`. (K159's nested `+` is that case:
 *     its cycles are one component, met once.) */

/* State `st`'s successors into `to[2]`; returns how many. Assertions passed,
 * as `wdrain` passes them. */
static int width_succ(const NState *st, int to[2])
{
    switch (st->k) {
    case N_ACCEPT:
        return 0;
    case N_SPLIT:
        to[0] = st->t1;
        to[1] = st->t2;
        return 2;
    case N_CLASS:
    case N_WCHAR:
    case N_EPS:
    case N_EOL:
    case N_CTX:
    case N_GSTART:
    case N_CSTART:
    case N_CHK:
    case N_MARK:
        to[0] = st->t1;
        return 1;
    }
    return 0;   /* unreachable: every kind returns above */
}

/* Does a step out of `st` consume a byte? */
static bool width_eats(const NState *st)
{
    return st->k == N_CLASS || st->k == N_WCHAR;
}

/* The longest match in bytes over the states the visit `w` marked: -1 where
 * none accepts, `PCREC_W_UNBOUNDED` where a cycle consumes. The components
 * come successors first (`pcrec_scc`), so each one's longest path is read off
 * settled values; inside a component that consumes nothing every state shares
 * one value. Adds the states it reads to `w->steps`. */
static long long width_max(Ctx *cx, Walk *w)
{
    const Nfa *nfa = w->nfa;
    const size_t nz = (size_t)nfa->n + 1;
    int *eoff = pcrec_arena_alloc(&cx->arena, nz * sizeof *eoff);
    int *edst = pcrec_arena_alloc(&cx->arena, 2 * nz * sizeof *edst);
    int *comp = pcrec_arena_alloc(&cx->arena, nz * sizeof *comp);
    int *coff = pcrec_arena_alloc(&cx->arena, nz * sizeof *coff);
    int *of   = pcrec_arena_alloc(&cx->arena, nz * sizeof *of);     /* state -> component */
    int *best = pcrec_arena_alloc(&cx->arena, nz * sizeof *best);   /* component -> longest */
    int ne = 0;
    for (int s = 0; s < nfa->n; s++) {
        int to[2], k = w->seen[s] == w->gen ? width_succ(&nfa->st[s], to) : 0;
        eoff[s] = ne;
        for (int i = 0; i < k; i++)
            if (to[i] >= 0 && to[i] < nfa->n) edst[ne++] = to[i];
    }
    eoff[nfa->n] = ne;
    int nc = pcrec_scc(cx, nfa->n, eoff, edst, comp, coff);
    for (int c = 0; c < nc; c++)
        for (int i = coff[c]; i < coff[c + 1]; i++) of[comp[i]] = c;
    for (int c = 0; c < nc; c++) {
        best[c] = -1;
        for (int i = coff[c]; i < coff[c + 1]; i++) {
            const int s = comp[i], eats = width_eats(&nfa->st[s]);
            if (w->seen[s] != w->gen) continue;
            w->steps++;
            if (nfa->st[s].k == N_ACCEPT && best[c] < 0) best[c] = 0;
            for (int e = eoff[s]; e < eoff[s + 1]; e++) {
                const int t = of[edst[e]];
                if (t == c) {
                    if (eats) return PCREC_W_UNBOUNDED;
                } else if (best[t] >= 0 && best[t] + eats > best[c]) {
                    best[c] = best[t] + eats;
                }
            }
        }
    }
    return best[of[nfa->anch_start]];
}

void pcrec_width_walk(Ctx *cx, const Nfa *nfa, long long *bmin, long long *bmax)
{
    *bmin = -1;
    *bmax = -1;
    if (nfa->n <= 0 || nfa->anch_start < 0 || nfa->anch_start >= nfa->n)
        return;
    /* [UCP] U3 an island NFA counts characters, not bytes: the only byte
     * bounds it proves are the trivial ones, [0, unbounded]. */
    if (nfa->lower.island) {
        *bmin = 0;
        *bmax = PCREC_W_UNBOUNDED;
        return;
    }
    Walk w;
    wstart(cx, &w, nfa);
    int *next = pcrec_arena_alloc(&cx->arena, (size_t)nfa->n * sizeof(int));
    for (long long j = 0;; j++) {
        if (w.accept && *bmin < 0) *bmin = j;
        if (w.ncur == 0) break;
        wvisit(&w, next);
    }
    *bmax = width_max(cx, &w);
    pcrec_walk_trace("width", nfa->n, w.steps);
}

/* `pcrec_nfa_needs_run` (nfa_width.h). A forward walk to a fixpoint: `must[s]`
 * has bit i where EVERY path into `s` so far ends in i + 1 bytes that lie in
 * `pos[0..i]`. A step that completes the run is not followed (its paths hold
 * it), two paths meeting keep the bits they share, so a state is visited at
 * most `len` + 1 times; the run is shown where accept is never entered. */
bool pcrec_nfa_needs_run(Ctx *cx, const Nfa *nfa, const unsigned char *const *pos,
                         int len)
{
    if (nfa->n <= 0 || nfa->anch_start < 0 || nfa->lower.island || len < 1 || len > 32)
        return false;
    const size_t nz = (size_t)nfa->n;
    uint32_t *must = pcrec_arena_alloc(&cx->arena, nz * sizeof *must);
    uint8_t *mark = pcrec_arena_alloc(&cx->arena, nz);      /* 1 entered, 2 queued */
    int *todo = pcrec_arena_alloc(&cx->arena, nz * sizeof *todo), ntodo = 0;
    memset(mark, 0, nz);
    must[nfa->anch_start] = 0;
    mark[nfa->anch_start] = 3;
    todo[ntodo++] = nfa->anch_start;
    while (ntodo) {
        const int s = todo[--ntodo];
        const NState *st = &nfa->st[s];
        uint32_t m = must[s];
        int to[2], k = width_succ(st, to);
        mark[s] = 1;
        if (st->k == N_ACCEPT) return false;
        if (width_eats(st)) {
            uint32_t fit = 0;
            for (int i = 0; i < len; i++) {
                int j = 0;
                while (j < 32 && !(st->cls[j] & ~pos[i][j])) j++;
                if (j == 32) fit |= 1u << i;
            }
            m = (m << 1 | 1u) & fit;
            if (m >> (len - 1) & 1u) continue;
        }
        for (int i = 0; i < k; i++) {
            const int t = to[i];
            if (t < 0) continue;
            const uint32_t both = mark[t] ? must[t] & m : m;
            if (mark[t] && both == must[t]) continue;
            must[t] = both;
            if (!(mark[t] & 2)) todo[ntodo++] = t;
            mark[t] = 3;
        }
    }
    return true;
}

/* Fact `search_needs` (E5; facts.h, `PfNeeds`): the search machine asked for
 * the run whole and for each byte of the set. The machine is asked, not the
 * erasures its lowering recorded, so a relaxation added later is covered. */
PfNeeds pcrec_search_needs(Ctx *cx, const ReqSet *set, const ReqRun *run, PfWhyCode *why)
{
    const Nfa *nfa = &cx->job->nfa;
    bool stated = run->whole_len >= 2;
    for (int b = 0; b < 32; b++) stated |= set->bits[b] != 0;
    if (!pcrec_job_has_forward_scan(cx->job)) *why = PF_WHY_NO_FORWARD_NFA;
    else if (stated && nfa->lower.island) *why = PF_WHY_ISLAND;
    if (!stated || *why != PF_WHY_NONE) return PF_NEEDS_NONE;
    if (run->whole_len >= 2 && !pcrec_nfa_needs_run(cx, nfa, run->pos, run->whole_len))
        return PF_NEEDS_NO;
    for (int b = 0; b < 256; b++) {
        unsigned char one[32] = { 0 };
        const unsigned char *pos[1] = { one };
        one[b >> 3] = (unsigned char)(1u << (b & 7));
        if (set->bits[b >> 3] & one[b >> 3] && !pcrec_nfa_needs_run(cx, nfa, pos, 1))
            return PF_NEEDS_NO;
    }
    return PF_NEEDS_YES;
}

/* ---- [START-LANDING] THE ONE-CHARACTER FACT, Λ ----------------------------
 *
 * Fact `land_char` (E3, docs/design/start_landing.md §2.4): from the
 * pattern's own anchored start, every one-character path ends DEAD or
 * UNCONDITIONALLY ACCEPTING, no assertion is reached before that, and the
 * pattern is not nullable. Under it the forward scan's LAST landing is the
 * start today's reverse pass returns (the design's Theorem, §2.4; the guard
 * for an ill-formed character at the landing is §2.5, the emitter's).
 *
 * The walk is EXACT, not a superset: Λ needs the successor set PER BYTE (a
 * union frontier cannot isolate one path, the reason the k-set walk
 * over-approximates), so it shares the iterator's closure step `wclose` and
 * reads its two exact flags as declines where the other walks pass. "One
 * character" is read off the encoding seam, never a UTF-8 literal: a
 * frontier is MID-CHARACTER when every live consuming state admits only bytes
 * `E.start_cls` does not admit (precondition P0, self-synchronization), and
 * the walk continues one byte deeper. A mid-character frontier met again on
 * the walk is a cycle, never one character, and declines (§2.4 Λ.3: the depth
 * is bounded by the walk, never by a constant).
 *
 * Λ.2 (every first byte is a character start) is an ASSERTION, not a
 * conjunct: on a non-nullable pattern K50's omission check
 * (`cstart_check_omission`, src/ir/nfa.c) already refuses a compile with a
 * first byte outside `start_cls`, over a superset closure, so a violation
 * here is an internal error naming it, never a decline. */
typedef struct {
    Walk  w;
    int  *seeds;          /* one byte's successors, `nfa->n` */
    const unsigned char *scls;
    /* the mid-character frontiers met, each a sorted state list: `done` is
     * 0 while the walk below it runs (a re-entry is a cycle), 1 once it held */
    int **memo, *mlen, nmemo, cap;
    unsigned char *done;
} LandWalk;

static int land_cmp(const void *a, const void *b)
{
    int x = *(const int *)a, y = *(const int *)b;
    return (x > y) - (x < y);
}

/* Does `cls` admit a byte the seam's `start_cls` admits (a character start)? */
static bool land_starts(const uint8_t *cls, const unsigned char *scls)
{
    for (int b = 0; b < 256; b++)
        if (cls_has(cls, (unsigned)b) && cls_has(scls, (unsigned)b)) return true;
    return false;
}

static PfWhyCode land_char_from(Ctx *cx, LandWalk *L, const int *front, int nfront);

/* One more byte of the character begun at the landing: the mid-character
 * frontier `cur` (sorted, `n` states), memoized so a frontier is walked once
 * and a re-entry is a cycle. */
static PfWhyCode land_mid(Ctx *cx, LandWalk *L, const int *cur, int n)
{
    for (int k = 0; k < L->nmemo; k++)
        if (L->mlen[k] == n && !memcmp(L->memo[k], cur, sizeof(int) * (size_t)n))
            return L->done[k] ? PF_WHY_NONE : PF_WHY_ALIVE_NOT_ACCEPT;
    if (L->nmemo == L->cap) {
        int ncap = L->cap ? 2 * L->cap : 8;
        int **m = pcrec_arena_alloc(&cx->arena, sizeof(int *) * (size_t)ncap);
        int *ml = pcrec_arena_alloc(&cx->arena, sizeof(int) * (size_t)ncap);
        unsigned char *d = pcrec_arena_alloc(&cx->arena, (size_t)ncap);
        if (L->nmemo) {
            memcpy(m, L->memo, sizeof(int *) * (size_t)L->nmemo);
            memcpy(ml, L->mlen, sizeof(int) * (size_t)L->nmemo);
            memcpy(d, L->done, (size_t)L->nmemo);
        }
        L->memo = m; L->mlen = ml; L->done = d; L->cap = ncap;
    }
    int k = L->nmemo++;
    L->memo[k] = pcrec_arena_alloc(&cx->arena, sizeof(int) * (size_t)(n ? n : 1));
    memcpy(L->memo[k], cur, sizeof(int) * (size_t)n);
    L->mlen[k] = n;
    L->done[k] = 0;
    PfWhyCode why = land_char_from(cx, L, cur, n);
    L->done[k] = why == PF_WHY_NONE;
    return why;
}

/* Λ.3 from the frontier `front`: for each byte, the states it steps to,
 * closed exactly. Accepting on an assertion-free path holds; an assertion
 * declines; dead holds; alive is a whole character not yet accepted, or,
 * under a multibyte encoding, a mid-character frontier walked one deeper. */
static PfWhyCode land_char_from(Ctx *cx, LandWalk *L, const int *front, int nfront)
{
    const Nfa *nfa = L->w.nfa;
    for (int b = 0; b < 256; b++) {
        int ns = 0;
        for (int i = 0; i < nfront; i++)
            if (cls_has(nfa->st[front[i]].cls, (unsigned)b))
                L->seeds[ns++] = nfa->st[front[i]].t1;
        if (ns == 0) continue;                         /* dead on b */
        wclose(&L->w, L->seeds, ns);
        if (L->w.accept_free) continue;                /* unconditionally accepting */
        if (L->w.asrt) return PF_WHY_ASSERT_AFTER;
        if (L->w.ncur == 0) continue;                  /* dead */
        if (!L->scls) return PF_WHY_ALIVE_NOT_ACCEPT;
        for (int i = 0; i < L->w.ncur; i++)
            if (land_starts(nfa->st[L->w.cur[i]].cls, L->scls))
                return PF_WHY_ALIVE_NOT_ACCEPT;
        /* mid-character: the walk's buffer is the next byte's scratch, so
         * the frontier is copied and sorted (the memo's key) */
        int n = L->w.ncur;
        int *cur = pcrec_arena_alloc(&cx->arena, sizeof(int) * (size_t)n);
        memcpy(cur, L->w.cur, sizeof(int) * (size_t)n);
        qsort(cur, (size_t)n, sizeof(int), land_cmp);
        PfWhyCode why = land_mid(cx, L, cur, n);
        if (why != PF_WHY_NONE) return why;
    }
    return PF_WHY_NONE;
}

/* `PF_WHY_NONE` where Λ holds over `nfa` under encoding `e`, else the decline
 * (Λ.1 `nullable` / `assert-at-start` / `dead-start`, Λ.3 `alive-not-accept`
 * / `assert-after`). `*wide` is set where a first byte of the start closure
 * lies above `e->onebyte_max`: the character at a landing may then not be
 * one byte, and the invalid-tolerant contract owes §2.5's guard. */
PfWhyCode pcrec_land_char(Ctx *cx, const Nfa *nfa, const PcrecEnc *e, bool *wide)
{
    *wide = false;
    if (nfa->n <= 0 || nfa->anch_start < 0 || nfa->anch_start >= nfa->n)
        return PF_WHY_DEAD_START;
    if (nfa->lower.island) return PF_WHY_ISLAND;   /* [UCP] U3: not byte-stepped */
    LandWalk L;
    memset(&L, 0, sizeof L);
    L.scls = e->start_cls;
    L.seeds = pcrec_arena_alloc(&cx->arena, (size_t)nfa->n * sizeof(int));
    wstart(cx, &L.w, nfa);
    if (L.w.accept_free) return PF_WHY_NULLABLE;
    if (L.w.asrt) return PF_WHY_ASSERT_AT_START;
    if (L.w.ncur == 0) return PF_WHY_DEAD_START;
    int n = L.w.ncur;
    int *start = pcrec_arena_alloc(&cx->arena, sizeof(int) * (size_t)n);
    memcpy(start, L.w.cur, sizeof(int) * (size_t)n);
    for (int i = 0; i < n; i++) {
        const uint8_t *cls = nfa->st[start[i]].cls;
        for (unsigned b = e->onebyte_max + 1; b < 256; b++)
            if (cls_has(cls, b)) *wide = true;
        /* Λ.2, ASSERTED (K50-NULLGATE's checked invariant). */
        if (L.scls)
            for (unsigned b = 0; b < 256; b++)
                if (cls_has(cls, b) && !cls_has(L.scls, b))
                    pcrec_ctx_fail(cx, 0, "internal error: [K50-NULLGATE] the "
                                   "one-character fact met a first byte 0x%02x "
                                   "this encoding does not admit as a character "
                                   "start on a non-nullable pattern, which K50's "
                                   "omission check refuses (start_landing.md "
                                   "§2.4 Λ.2)", b);
    }
    return land_char_from(cx, &L, start, n);
}

/* [NEVER-MATCH] Which proof shows the pattern matches nothing: `MACHINE`
 * where the machines this compile built admit no match, by the empty LOCATE
 * row's own test on this route (src/gen/emit_dfa.c `locate_empty_applies`):
 * no reachable view accepts on the attempt route (K178), the unanchored pair admits nothing
 * on the other. Reads `Job.fit` and the machines, not the tree; the
 * fact's epoch is E5, every machine final, so the answer cannot depend on
 * when it was asked. A compile with no DFA scan (a VM artifact
 * with no prefilter) built no machine and has no proof here. */
PfNever pcrec_never_matches(Ctx *cx)
{
    const Job *j = cx->job;
    if (!pcrec_job_has_forward_scan(j)) return PF_NEVER_NO;
    bool none = j->engine == PCREC_ENG_ATTEMPT
              ? pcrec_dfa_accepts_nowhere(&j->dfa)
              : pcrec_dfa_pair_matches_nothing(&j->dfa, &j->rdfa);
    return none ? PF_NEVER_MACHINE : PF_NEVER_NO;
}
