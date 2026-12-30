/* AST -> priority Thompson NFA. Split edges are ordered: t1 is the preferred
 * (higher-priority) branch, which is how greedy/lazy and alternation order
 * survive into the DFA (see docs/dev/decisions.md D3).
 *
 * The builder can target any Nfa and compile the pattern REVERSED (concat
 * order flipped recursively) — the reverse machine finds match starts in the
 * D7 unanchored engine. pcrec_nfa_wrap_unanchored() adds the lowest-priority start
 * self-loop that makes the forward machine search from every position while
 * preserving leftmost-first priority.
 *
 * R1 hardening: patch lists are arena-owned so pcrec_ctx_fail cannot leak (R-3b);
 * A_CAT/A_ALT left spines are flattened iteratively so flat concatenations or
 * alternations of any length cannot overflow the C stack (R-2); remaining
 * recursion depth is bounded by the parser's group-nesting cap.
 *
 * [DD-14 wave G] **THAT LAST CLAUSE IS NO LONGER TRUE ON ITS OWN, AND THE
 * CORRECTION IS IN PLACE RATHER THAN IN A FOOTNOTE.** `compile_ast`'s `A_CALL`
 * arm follows `Ast.u.call.body`, and **A CALL EDGE IS NOT A NESTING EDGE** —
 * the parser's group cap bounds how deeply groups nest, not how far a chain of
 * subroutine calls reaches. What bounds this descent is the LINKAGE: only a
 * `CALL_SPLICE` callee is followed, and `src/opt/callgraph.c` sets that only
 * for a target that is not in a cycle (design §6.3 condition 1), so the descent
 * is over a DAG bounded by the number of call targets. `NB.splice_depth`
 * enforces exactly that bound and fails LOUDLY, because "the eligibility rule
 * must never say otherwise" is an assumption and a stack overflow is the one
 * failure a sabotage matrix cannot tell from an infrastructure fault —
 * MEASURED: sabotage row S175 segfaulted HERE before the counter existed. */

#include <stdlib.h>
#include <string.h>

#include "core/internal.h"
/* [K50] the encoding's character-start set: the gate's class (nfa.c) and
 * the class axis's fourth value (dfa.c) both come from the backend row. */
#include "enc/enc.h"

typedef struct {
    Ctx *cx; Nfa *nfa; bool rev;
    /* [DD-14 wave G] HOW MANY SPLICED CALLS DEEP THIS BUILD IS. The `A_CALL`
     * arm below follows `u.call.body`, which is the AST's one back edge, and
     * it is safe to follow ONLY because a `CALL_SPLICE` callee is not in a
     * cycle (design §6.3 condition 1) — so the descent is over a DAG bounded
     * by the number of call targets. This counter is what turns "the
     * eligibility rule must never say otherwise" from an assumption into a
     * DIAGNOSTIC.
     *
     * THE COMMENT ABOVE THIS FILE'S HEADER SAYS "remaining recursion depth is
     * bounded by the parser's group-nesting cap", and wave G is what made that
     * sentence stop being true on its own: the call edge is not a nesting
     * edge and the parser's cap does not bound it. MEASURED the hard way —
     * sabotage row S175 (the eligibility rule admits a cycle) SEGFAULTED here
     * before this counter existed, in `compile_ast`, not in the emitter, and
     * a stack overflow is the one failure a sabotage matrix cannot tell from
     * an infrastructure fault. */
    int  splice_depth;

    /* [OPT-4] BUILD THE COUNT-COLLAPSED LANGUAGE (K39; docs/design/
     * prefilter_count_independence.md §3). Set only by `compile.c`'s build
     * gate, and only when this machine's sole customer is the VM hybrid's
     * PREFILTER — never when the DFA is the engine, where the language must
     * be exact.
     *
     * It is read at exactly one place, the `A_REP` arm, which is where the
     * count enters the machine and therefore the only place it can be made to
     * stop entering. A superset is what a filter is allowed to be: see the
     * `A_ATOMIC` and `A_LOOK` arms below, which have been over-approximating
     * for the same customer since [M6.4.2] and [M6.6.2], and whose consumers'
     * obligations (rejection sound, span START a lower bound, span END NOT an
     * upper bound) this flag joins rather than restates. */
    bool collapse;
    /* D164 B3 the end mark's lowering (a record with tails, `NfaLower`): the tail
     * `$`/`\Z` nodes and the tail they build; `in_tail` is the depth of the
     * tail build in progress, under which every new state is marked `tail`. */
    const NfaLower *lower;
    int  in_tail;
    /* [UCP] U3 an ISLAND machine's build (`NfaLower.island`): an
     * `A_WCLASS` is one `N_WCHAR` over its code points instead of its byte
     * child, and an `A_CTX` keeps its non-ASCII members (ucp_design.md §3.1). */
    bool island;
    /* K179 the machine this NFA is for is OPTIONAL (`nst`'s cap crossing). */
    bool optional;
} NB;

/* [ENG-TDFA] Does group node `a` keep its marks in this build (`NfaLower.marks`)?
 * Never inside a spliced call's copy, whose groups are not the caller's. */
static bool cap_marked(const NB *b, const Ast *a)
{
    return b->lower->marks && b->splice_depth == 0 && b->lower->marks[a->u.cap.no];
}

/* [M4.5b] A_CAP IS INVISIBLE HERE, and that is load-bearing in two places at
 * once (engine_m4.md §6.1 and §5.4).
 *
 * §6.1's STRUCTURAL half is that for a capture-only pattern the capture-erased
 * DFA is not an over-approximation — it is literally the SAME machine, because
 * D31 erases the group at parse time. [M4.5b] introduces A_CAP, which would
 * break that by inspection unless the NFA builder erases it again. It does,
 * here, by dereferencing every A_CAP before looking at a node's kind. The
 * consequence is stronger than "the languages agree": the NFA built for
 * `(a|b)+c` is STATE-FOR-STATE the NFA built for `(?:a|b)+c`, so the prefilter
 * pair and every downstream DFA/minimization/emission step is bit-identical to
 * what the same pattern compiles to today. §11.3's "two lowerings from one
 * parse" mitigation, obtained without a second tree — the VM emitter is the
 * ONE consumer that reads A_CAP.
 *
 * It must therefore be applied at EVERY place this file dispatches on `->k` or
 * walks a spine: compile_ast's entry, trie_key's spine head and leaves, and
 * the A_CAT/A_ALT spine flattening (whose `->l`/`->r` children can each be an
 * A_CAP). Missing one does not miscompile — the fallback is compile_ast's own
 * entry deref — but it does perturb trie ELIGIBILITY, which would show up as a
 * §5.4 byte-identity gate failure rather than as a wrong answer.
 *
 * [ENG-TDFA] The one build it stops at an `A_CAP` in is a finish's, at a group
 * with marks (`cap_marked`). A branch or a sequence element that is such a group
 * is then an ordinary node of its own: the spines do not flatten through it,
 * and `trie_key` finds a leaf that is no class and leaves the branch out of
 * the trie, whose shared prefix would give two branches one mark. */
static const Ast *ast_bare(const NB *b, const Ast *a)
{
    for (;;) {
        /* [UCP] U3 an island build keeps the wide class: it IS the
         * character-level edge, and its byte child is the all-byte form. */
        if (b->island) {
            if (a->k != A_CAP || cap_marked(b, a)) return a;
            a = a->l;
            continue;
        }
        /* [CLS-TREE] S3: a wide class erases to its byte child here too, the
         * shared see-through, so a lowered class at a spine head still
         * unrolls INTO the spine and the machine is state-for-state what it
         * was before the kind existed. */
        a = pcrec_ast_seethru(a);
        if (a->k != A_CAP || cap_marked(b, a)) return a;
        a = a->l;
    }
}

/* Dangling out-edges are encoded as state*2 + slot (slot 0 = t1, 1 = t2). */
typedef struct { int *v; int n, cap; } Patch;

/* Appends dangling out-edge `enc` (state*2+slot) to `p`, growing the
 * arena-backed array (doubling from 8) as needed. */
static void patch_push(NB *b, Patch *p, int enc)
{
    if (p->n == p->cap) {
        int ncap = p->cap ? p->cap * 2 : 8;
        int *nv = pcrec_arena_alloc(&b->cx->arena, (size_t)ncap * sizeof(int));
        if (p->n) memcpy(nv, p->v, (size_t)p->n * sizeof(int)); /* memcpy from
                    NULL is UB even with length 0 (R2 robustness NIT-1) */
        p->v = nv;
        p->cap = ncap;
    }
    p->v[p->n++] = enc;
}

/* Moves every entry of `src` onto `dst` and empties `src`. */
static void patch_join(NB *b, Patch *dst, Patch *src)
{
    for (int i = 0; i < src->n; i++) patch_push(b, dst, src->v[i]);
    src->v = NULL;
    src->n = src->cap = 0;
}

typedef struct { int start; Patch out; } Frag;

/* Allocates a fresh NFA state of kind `k`, refusing past the per-compile
 * NFA-state cap (raise-only override via --max-nfa-states, or
 * PCREC_MAX_NFA_STATES) and growing the state array (doubling from 64,
 * realloc-into-temporary so a failure leaves the live array intact for
 * job_cleanup) as needed. Both out-edges (t1/t2) start at -1. */
static int nst(NB *b, NKind k)
{
    Nfa *nfa = b->nfa;
    /* [LIM-2] N1: raise-only per-compile override (0 = the built-in
     * default), read through the limit accessor (saturated, r197 F1). */
    const long long max_nfa_states =
        pcrec_limit_count(b->cx, PCREC_LIMIT_ID(PCREC_MAX_NFA_STATES));
    /* K179 the cap is one arrival of the DFA-side decline table (src/ir/dfa.c
     * `decline_kinds[]`, row `nfa-states`): this NFA exists for the DFA (the
     * engine or the VM's prefilter), so the crossing is a [SEL-1] overflow and
     * the ladder's overflow rows decide (auto declines to the VM or drops the
     * prefilter; `--engine=dfa`, `-fprefilter` and an island route still
     * refuse, `fit_sel1_eligible`). The refusal text is the cap's own. */
    if (nfa->n >= max_nfa_states)
        pcrec_nfa_cap_decline(b->cx, b->optional, max_nfa_states);
    if (nfa->n == nfa->cap) {
        int ncap = nfa->cap ? nfa->cap * 2 : 64;
        /* [M4.7b/K7] realloc into a TEMPORARY, so a failure leaves the live
         * array owned by the Job for job_cleanup rather than losing it. */
        NState *nst = realloc(nfa->st, (size_t)ncap * sizeof(NState));
        if (!nst) pcrec_ctx_nomem(b->cx);
        nfa->st = nst;
        nfa->cap = ncap;
    }
    NState *s = &nfa->st[nfa->n];
    memset(s, 0, sizeof(*s));
    s->k = k;
    s->t1 = s->t2 = -1;
    s->tail = b->in_tail > 0;   /* D164 B3: read only on an N_CLASS */
    return nfa->n++;
}

/* Resolves every dangling out-edge in `p` to `target` (writing t1 or t2 per
 * the encoded slot bit) and empties `p`. */
static void patch_to(NB *b, Patch *p, int target)
{
    Nfa *nfa = b->nfa;
    for (int i = 0; i < p->n; i++) {
        int s = p->v[i] >> 1;
        if (p->v[i] & 1) nfa->st[s].t2 = target;
        else             nfa->st[s].t1 = target;
    }
    p->v = NULL;
    p->n = p->cap = 0;
}

static Frag compile_ast(NB *b, const Ast *a);

/* [UCP] U3 the ASCII members of code-point set `iv`/`n` as a byte image: the
 * part of an island state that steps by bytes. */
static void island_ascii_bits(const PcrecCpRange *iv, int n, uint8_t out[32])
{
    memset(out, 0, 32);
    for (int i = 0; i < n && iv[i].lo <= 0x7F; i++) {
        unsigned hi = iv[i].hi < 0x7F ? iv[i].hi : 0x7F;
        for (unsigned c = iv[i].lo; c <= hi; c++)
            out[c >> 3] |= (uint8_t)(1u << (c & 7));
    }
}

/* [UCP] U3 an island machine consumes non-ASCII text only through
 * `N_WCHAR`, so a byte class holding a byte >= 0x80 (a byte-level construct
 * under utf8) has no character-level meaning there: the island declines the
 * pattern by name rather than stepping a character's bytes one by one. */
static void island_ascii_only(NB *b, const uint8_t cls[32])
{
    for (int k = 16; k < 32; k++)
        if (cls[k])
            pcrec_ctx_fail(b->cx, 0, "the character-stepped DFA "
                           "cannot build a byte-level class over bytes "
                           ">= 0x80 under encoding 'utf8'");
}

/* A one-state fragment for kind `k`, with its single out-edge left dangling in
 * the returned Frag. */
static Frag frag_single(NB *b, NKind k)
{
    int s = nst(b, k);
    Frag f = { s, {0} };
    patch_push(b, &f.out, s * 2);
    return f;
}

/* X* : split(preferred: body | exit); body loops back to split.
 *
 * [ENG-TDFA] `once` (a finish's NFA only): X+ over ONE body. The walk enters
 * the body first, through an epsilon that OPENS the loop (`NState.opens`), so
 * an empty first pass ends the loop as any empty pass does. That is PCRE2's
 * rule for the last required pass (src/gen/emit_vm.c has the VM's). X then X*
 * accepts the same text but goes on after such a pass, and its groups differ:
 * in `(?:()|a)+?b` on "ab" the empty branch would keep the group. */
static Frag frag_star(NB *b, const Ast *sub, bool greedy, bool once)
{
    int s = nst(b, N_SPLIT);
    Frag body = compile_ast(b, sub);
    Nfa *nfa = b->nfa;
    patch_to(b, &body.out, s);
    Frag f = { s, {0} };
    nfa->st[s].loop = 1;
    nfa->st[s].exit_is_t2 = greedy;
    if (greedy) {
        nfa->st[s].t1 = body.start;
        patch_push(b, &f.out, s * 2 + 1);
    } else {
        nfa->st[s].t2 = body.start;
        patch_push(b, &f.out, s * 2);
    }
    if (once) {
        f.start = nst(b, N_EPS);
        nfa->st[f.start].opens = s + 1;
        nfa->st[f.start].t1 = body.start;
    }
    return f;
}

/* Concatenates two fragments: resolves `a`'s dangling out-edges to `c`'s
 * start, keeping `c`'s own out-edges dangling. */
static Frag frag_cat2(NB *b, Frag a, Frag c)
{
    patch_to(b, &a.out, c.start);
    Frag f = { a.start, c.out };
    return f;
}

/* ---- M2.8: priority-preserving prefix trie for flat alternations ----
 *
 * Motivation (R2-A4) is compile TIME more than NFA size. `pcrec_nfa_wrap_unanchored`
 * keeps the whole branch-selection split chain live at every subject position,
 * so a flat alternation makes every epsilon closure walk all `nbr` branches:
 * measured 2022 NFA visits per closure at 2000 branches (1.01*nbr), 2.27
 * billion visits total, 11 s. Factoring shared prefixes collapses the start
 * closure to the node fan-out — measured 51.7 visits per closure on the same
 * input, a 39.1x reduction.
 *
 * (An R3 critic re-instrumented both builds and found my original per-closure
 * figures — 4045 and 103.5 — were exactly 2x high, from a counter that also
 * counted -1 targets. The RATIO, and therefore every conclusion, is unchanged
 * at 39.1x either way; the constants above are the corrected ones.)
 *
 * That collapse is a property of the INPUT, not a guarantee: with no shared
 * prefix at all the root fan-out IS nbr and the split chain is exactly as long
 * as the unfactored one. Do not cite it to justify a state-count bound
 * (R3 critic correction).
 *
 * State count alone falls only ~19% (18241 -> 14824 NFA states, measured
 * end-to-end on the 2000-branch random-word case), which is why the NFA cap is
 * re-derived separately rather than being fixed by this. An independent critic
 * measurement over realistic keyword sets puts the node saving at 25-40%
 * (English word samples 28-42%, the Public Suffix List 28.8%), so no realistic
 * 3600-word list drops under the old 20000 cap by factoring alone.
 *
 * The hazard is priority: naive trie DFS order is NOT alternation index order.
 * Two independent counter-examples, both CONFIRMED against python `re` and
 * against pcrec's own flat construction:
 *
 *   abc|a|abd            on "abd" -> [0,1)   but  a(?:bc|bd)|a   -> [0,3)
 *   [ab]p|[bc]x|[ab]xy   on "bxy" -> [0,2)   but  [ab](?:p|xy)|[bc]x -> [0,3)
 *
 * The first is fixed by rule 1 (partition the branch list by index around a
 * branch that ends here), the second by rule 2's run split: branches merge
 * only on bit-IDENTICAL classes, but two distinct groups can still OVERLAP,
 * and overlapping groups are not mutually exclusive so their order cannot be
 * changed. See disjoint_run_len for why that is a run split rather than a
 * whole-node bail — the bail version was a 56x compile-time cliff. */

/* One trie-eligible branch: its class bitmaps in match order (already
 * reversed by the caller in reverse mode) plus its alternation index, which
 * exists only to keep rule 1's partitions in priority order. */
typedef struct { const uint8_t *seq; int len; } TItem;

/* Compile-time off switch for the whole factoring path, used to build a
 * REFERENCE compiler that emits the pre-M2.8 unfactored construction
 * (`gcc -DPCREC_NO_TRIE ...`). The trie is required to be output-preserving:
 * it changes the NFA, and subset construction plus minimization must erase
 * the difference, so the two builds must emit byte-identical C. That is what
 * tests/codegen/run_trie_identity.sh checks, and it is a far stronger net
 * than sampling subjects: the .rxt corpus catches a broken disjointness guard
 * with 2 cases, the diff catches it on 64 of 500 (R3.3). The "14 of 500" that
 * stood here was never measured -- it was the original critic's figure for a
 * different corpus, repeated without re-running. 21 of 200 and 64 of 500 are
 * measured; the recipes are in tests/codegen/CLAUDE.md so they can be replayed.
 *
 * Never defined in a shipped build. TRIE_ENABLED is a constant 1 there, so
 * `1 && trie_key(...)` is the original expression: verified by rebuilding and
 * comparing nfa.o's .text/.rodata/.data/.bss against the pre-R3.3 object —
 * all four byte-identical, with the disassembly differing only in the object
 * filename. (The .o as a whole is NOT byte-identical, because adding this
 * comment moved DWARF line numbers. Stating that precisely rather than
 * "the object is identical" is the R3 lesson about claims made for guards.)
 *
 * Writing the switch as `&&` rather than #ifdef'ing the functions out is what
 * keeps -Wunused-function quiet in the reference build: trie_key and
 * trie_build are still REFERENCED, just never reached. */
#ifdef PCREC_NO_TRIE
enum { TRIE_ENABLED = 0 };
#else
enum { TRIE_ENABLED = 1 };
#endif

/* Nested branch points before falling back to the unfactored construction.
 * This constant IS A STACK BUDGET and is stated as one, which is what D10
 * demanded for clo_visit and what the first version of this file failed to do
 * for itself (R3 critic finding F3).
 *
 * Measured frame for trie_build at -O2/gcc 15.2.0: 6 callee-saved pushes
 * (48 B) + `sub $0xd8` (216 B) + return address (8 B) = 272 B. 256 frames is
 * therefore ~68 KB, which fits inside a musl default 128 KB thread stack with
 * room to spare — the case that matters, since pcrec is a library and a
 * caller's thread stack is not ours to assume. 4096 would have been 1.1 MB.
 *
 * Reaching depth 256 needs 256 nested BRANCH POINTS on one root-to-leaf path;
 * unbranched runs descend iteratively and cost no stack, and duplicate
 * accepts are handled in one pass. Real keyword lists branch in the first few
 * bytes, so this is generous. Beyond it trie_flat is used: correct, merely
 * unfactored. */
enum { TRIE_MAX_RDEPTH = 256 };

/* Chain fragments into a priority-ordered alternation; fr[0] is preferred.
 * Same shape the flat A_ALT path builds, so it is order-for-order identical
 * when the trie degenerates. */
static Frag chain_alts(NB *b, Frag *fr, int n)
{
    int cur = fr[n - 1].start;
    for (int j = n - 2; j >= 0; j--) {
        int s = nst(b, N_SPLIT);
        Nfa *nfa = b->nfa;
        nfa->st[s].t1 = fr[j].start;
        nfa->st[s].t2 = cur;
        cur = s;
    }
    Frag f = { cur, {0} };
    for (int j = 0; j < n; j++) patch_join(b, &f.out, &fr[j].out);
    return f;
}

/* Emit items[k].seq[depth..len) as a class chain; len == depth yields N_EPS
 * (the branch accepts here, so its out-edge dangles immediately). */
static Frag trie_tail(NB *b, const TItem *it, int depth)
{
    if (it->len == depth) return frag_single(b, N_EPS);
    Frag f = { -1, {0} };
    for (int k = depth; k < it->len; k++) {
        int s = nst(b, N_CLASS);
        memcpy(b->nfa->st[s].cls, it->seq + (size_t)k * 32, 32);
        Frag c = { s, {0} };
        patch_push(b, &c.out, s * 2);
        f = (f.start < 0) ? c : frag_cat2(b, f, c);
    }
    return f;
}

/* The pre-M2.8 shape for a sub-list: a split chain over unfactored suffixes.
 * Always safe, so it is the escape hatch for both the recursion cap and the
 * disjointness guard. */
static Frag trie_flat(NB *b, const TItem *items, int n, int depth)
{
    Frag *fr = pcrec_arena_alloc(&b->cx->arena, (size_t)n * sizeof(Frag));
    for (int j = 0; j < n; j++) fr[j] = trie_tail(b, &items[j], depth);
    return n == 1 ? fr[0] : chain_alts(b, fr, n);
}

/* Length of the longest PREFIX of `items` whose distinct class bitmaps at
 * `depth` are pairwise disjoint — i.e. the longest run that rule 2 may safely
 * group and reorder.
 *
 * Rule 2 orders groups by lowest index, which hoists every member of a group
 * to that index. That is only sound when two groups can never both match, and
 * bitmaps that OVERLAP can. The first version of this bailed the whole node to
 * `trie_flat` on any overlap, which is correct but is a CLIFF: one branch of a
 * 3600-word keyword list starting `[ab]` instead of a literal took compile
 * time from 0.80 s to 44.9 s — the entire M2.8 win lost to one character, and
 * invisible to KEYWORD-SCALE because its word list has no classes (R3 critic
 * finding). Splitting into maximal disjoint RUNS instead recovers it: the
 * offending branch becomes a run of its own and the other 3599 still factor.
 * Runs are contiguous index ranges chained in order, which is the same
 * argument that makes the eligible/ineligible run rule sound.
 *
 * O(n * 32) via a running union — group i is disjoint from all earlier groups
 * iff it is disjoint from their union. The previous O(ng^2) form additionally
 * gave up outright above 64 groups, which degenerated correct-and-disjoint
 * inputs for no reason; that cut is gone. */
static int disjoint_run_len(const TItem *items, int n, int depth)
{
    /* 257 is a HARD bound, not a heuristic: every bitmap in `known` is
     * non-empty and disjoint from all the others, and a 256-bit universe holds
     * at most 256 such sets, plus at most one empty bitmap (duplicates of
     * which are caught as duplicates). So the array can never overflow. */
    enum { MAX_GROUPS = 257 };
    uint8_t seen[32] = {0};              /* union of the distinct bitmaps */
    uint8_t known[MAX_GROUPS][32];
    int nknown = 0;

    for (int k = 0; k < n; k++) {
        const uint8_t *b = items[k].seq + (size_t)depth * 32;
        bool dup = false;
        for (int g = 0; g < nknown && !dup; g++)
            dup = memcmp(known[g], b, 32) == 0;
        if (dup) continue;               /* same group: no new overlap */
        bool clash = false;
        for (int i = 0; i < 32 && !clash; i++) clash = (seen[i] & b[i]) != 0;
        if (clash) return k;             /* run ends just before this item */
        if (nknown >= MAX_GROUPS) return k;   /* unreachable; cheap belt */
        memcpy(known[nknown++], b, 32);
        for (int i = 0; i < 32; i++) seen[i] |= b[i];
    }
    return n;
}

/* Builds the priority-preserving prefix trie fragment for a flat
 * alternation's `items[n]` at nesting `depth`, recursively but ITERATIVELY
 * in the branch dimension (D9/D10): it never recurses once per branch, only
 * once per shared-prefix SPLIT, which is what keeps a 9,000-branch flat
 * alternation off the C stack (the file's own regression record). Falls
 * back to `trie_flat` past `TRIE_MAX_RDEPTH`, a decline that is always
 * safe and never a wrong answer. `-DPCREC_NO_TRIE` compiles this whole path
 * out for `run_trie_identity.sh`'s reference build. */
static Frag trie_build(NB *b, const TItem *items, int n, int depth, int rdepth)
{
    Frag head = { -1, {0} };
    if (rdepth >= TRIE_MAX_RDEPTH) return trie_flat(b, items, n, depth);

    for (;;) {
        if (n == 1) {
            Frag t = trie_tail(b, &items[0], depth);
            return (head.start < 0) ? t : frag_cat2(b, head, t);
        }

        /* rule 1: some branch ENDS here. Split the list by index around EVERY
         * branch that ends at this depth — segment, accept, segment, accept,
         * ... — so no ordering has to serve two different matching chains at
         * once.
         *
         * Done in one pass rather than by recursing on the tail. Recursing
         * cost one frame per accept, so `a|a|...|a` (9000 duplicate branches,
         * every one of them ending at depth 1) recursed 9000 deep and
         * SEGFAULTED at a 1 MB stack — where the pre-trie construction
         * handled the same pattern at 128 KB, because its deep recursion was
         * in tail position and gcc turned it into a jump. That was a
         * regression against this file's own R-2 hardening ("flat
         * alternations of any length cannot overflow the C stack"), found by
         * the R3 critic panel. Each segment contains NO branch ending at this
         * depth, so it goes to rule 2 and its recursion is bounded by branch
         * points, not by branch count. */
        bool has_acc = false;
        for (int k = 0; k < n; k++)
            if (items[k].len == depth) { has_acc = true; break; }
        if (has_acc) {
            /* at most one accept and one segment per item, plus a trailing
             * segment */
            Frag *parts = pcrec_arena_alloc(&b->cx->arena,
                                      (size_t)(2 * n + 1) * sizeof(Frag));
            int np = 0, seg = 0;
            for (int k = 0; k < n; k++) {
                if (items[k].len != depth) continue;
                if (k > seg)
                    parts[np++] = trie_build(b, items + seg, k - seg,
                                             depth, rdepth + 1);
                parts[np++] = frag_single(b, N_EPS);
                seg = k + 1;
            }
            if (seg < n)
                parts[np++] = trie_build(b, items + seg, n - seg,
                                         depth, rdepth + 1);
            Frag body = (np == 1) ? parts[0] : chain_alts(b, parts, np);
            return (head.start < 0) ? body : frag_cat2(b, head, body);
        }

        /* Rule 2 may only reorder groups that can never both match, so before
         * grouping, cut the list into maximal runs whose distinct bitmaps are
         * pairwise disjoint. Runs are contiguous index ranges chained in
         * order, which preserves priority for the same reason the
         * eligible/ineligible run rule does. Bailing the whole node instead
         * (the first version) cost 0.80 s -> 44.9 s on a 3600-word list when a
         * single branch began `[ab]`. */
        int runlen = disjoint_run_len(items, n, depth);
        if (runlen < n) {
            Frag *runs = pcrec_arena_alloc(&b->cx->arena, (size_t)n * sizeof(Frag));
            int nr = 0, off = 0;
            while (off < n) {
                int len = disjoint_run_len(items + off, n - off, depth);
                if (len <= 0) len = 1;   /* always make progress */
                runs[nr++] = trie_build(b, items + off, len, depth, rdepth + 1);
                off += len;
            }
            Frag body = (nr == 1) ? runs[0] : chain_alts(b, runs, nr);
            return (head.start < 0) ? body : frag_cat2(b, head, body);
        }

        /* rule 2: group by the class bitmap at `depth`, stable in index order
         * so groups come out ordered by their lowest index. Every group here
         * is pairwise disjoint from every other by the run cut above. */
        int *gstart = pcrec_arena_alloc(&b->cx->arena, (size_t)n * sizeof(int));
        int *gcount = pcrec_arena_alloc(&b->cx->arena, (size_t)n * sizeof(int));
        TItem *sorted = pcrec_arena_alloc(&b->cx->arena, (size_t)n * sizeof(TItem));
        /* relies on pcrec_arena_alloc zeroing (src/core/arena.c); read below
         * before any explicit write. If a "skip the memset for large
         * allocations" fast path is ever added there, this grouping
         * silently corrupts and miscompiles — R3 critic latent finding. */
        bool *used = pcrec_arena_alloc(&b->cx->arena, (size_t)n);
        int ng = 0, m = 0;
        for (int k = 0; k < n; k++) {
            if (used[k]) continue;
            const uint8_t *key = items[k].seq + (size_t)depth * 32;
            gstart[ng] = m;
            int cnt = 0;
            for (int j = k; j < n; j++) {
                if (used[j]) continue;
                if (memcmp(items[j].seq + (size_t)depth * 32, key, 32) != 0) continue;
                used[j] = true;
                sorted[m++] = items[j];
                cnt++;
            }
            gcount[ng++] = cnt;
        }

        if (ng == 1) {   /* unbranched run: descend iteratively, no recursion */
            int s = nst(b, N_CLASS);
            memcpy(b->nfa->st[s].cls, items[0].seq + (size_t)depth * 32, 32);
            Frag c = { s, {0} };
            patch_push(b, &c.out, s * 2);
            head = (head.start < 0) ? c : frag_cat2(b, head, c);
            items = sorted;
            depth++;
            continue;
        }

        Frag *fr = pcrec_arena_alloc(&b->cx->arena, (size_t)ng * sizeof(Frag));
        for (int g = 0; g < ng; g++) {
            const TItem *gi = sorted + gstart[g];
            int s = nst(b, N_CLASS);
            memcpy(b->nfa->st[s].cls, gi[0].seq + (size_t)depth * 32, 32);
            Frag sub = trie_build(b, gi, gcount[g], depth + 1, rdepth + 1);
            b->nfa->st[s].t1 = sub.start;
            Frag c = { s, sub.out };
            fr[g] = c;
        }
        Frag body = chain_alts(b, fr, ng);
        return (head.start < 0) ? body : frag_cat2(b, head, body);
    }
}

/* A branch is trie-eligible iff it is a left-leaning A_CAT chain (or a single
 * node) whose every leaf is A_CLASS — i.e. a fixed-length sequence of byte
 * classes. A_REP/A_ALT/A_EMPTY/A_EOL/A_CTX branches are not, and are chained
 * around the eligible runs at their original priority. Returns false and
 * leaves *out untouched when ineligible. In reverse mode the step order is
 * flipped, since rev(X.Y) = rev(Y).rev(X). Marked `PCREC_OWN_FRAME` for the
 * mark's SECOND use: it recurses along the spine and sits under nfa_alt, so
 * its frame stays out of every dispatcher level above it. */
static PCREC_OWN_FRAME bool trie_key(NB *b, const Ast *a, TItem *out)
{
    a = ast_bare(b, a);
    int nsp = 0;
    for (const Ast *t = a; ; t = ast_bare(b, t->l)) {
        nsp++;
        if (t->k != A_CAT) break;
    }
    /* nsp counts the spine head plus one per A_CAT node */
    const Ast **leaf = pcrec_arena_alloc(&b->cx->arena, (size_t)nsp * sizeof(Ast *));
    int i = nsp;
    const Ast *t = a;
    while (t->k == A_CAT) { leaf[--i] = ast_bare(b, t->r); t = ast_bare(b, t->l); }
    leaf[--i] = t;
    if (i != 0) return false;   /* defensive: spine walk must be exact */

    for (int k = 0; k < nsp; k++)
        if (leaf[k]->k != A_CLASS) return false;

    uint8_t *seq = pcrec_arena_alloc(&b->cx->arena, (size_t)nsp * 32);
    for (int k = 0; k < nsp; k++)
        /* [M5.0 stage 1] §2.5.1's AFTER row 7. This builder runs at
         * `compile.c:1018`, BELOW the encoding lowering, so every interval on
         * every leaf is byte-confined and the render is total — and if it is
         * not, `pcrec_cls_bits` says so by name rather than letting the trie
         * intern whatever the first 32 bytes of an interval list happen to
         * be. */
        pcrec_cls_bits(b->cx, leaf[b->rev ? (nsp - 1 - k) : k],
                       seq + (size_t)k * 32);
    out->seq = seq;
    out->len = nsp;
    return true;
}

/* [INLINE-C] 1a THE ROW-READ LOWERING of a kind with no machine of its own:
 * text ZERO is an epsilon, and the row's ERASE bit is recorded in
 * `Nfa.erased` when that epsilon is wider than the kind's language (a
 * lookaround's filter thrown away), so exactness stays a recorded fact.
 * Text ANY is "any bytes, any length" (a `consume` callout site, 1b), lowered
 * only for a row that records an erasure; a row with ANY text and NO erase
 * bit (a backreference, a variable) has no superset the row could vouch for,
 * so it is the same loud internal error the backreference arm below takes. */
static Frag frag_row(NB *b, const Ast *a)
{
    const KindRow row = pcrec_ast_row(a);
    switch (row.text) {
    case KTEXT_ZERO:
        b->nfa->erased |= row.erase;
        return frag_single(b, N_EPS);
    case KTEXT_ANY:
        if (!row.erase) break;
        b->nfa->erased |= row.erase;
        {
            unsigned char all[32];
            memset(all, 0xff, sizeof all);
            Ast *any = pcrec_ast_class_from_bits(b->cx, all, false);
            return frag_star(b, any, true, false);
        }
    case KTEXT_OWN:
        break;
    }
    pcrec_ctx_fail(b->cx, 0, "internal error: a kind with no zero-width "
                   "lowering reached the row-read arm of the machine builder");
}

/* ---- the recursive arms of compile_ast, each in its own frame ([DD-10], K152)
 *
 * `compile_ast` is the tree's one exhaustive switch and recurses through
 * its three main arms (nfa_cat, nfa_alt, nfa_rep; ten functions in all carry
 * the mark, the rest below), once per nesting level and up to
 * `PCREC_MAX_GROUP_DEPTH` times on one stack (docs/spec/limits.md §3.10).
 * Inlined, the dispatcher paid the UNION of their locals (and `trie_key`'s)
 * at every level, about four 384-byte frames per level of
 * `(?:abc|abd(?:…)*)*` (K152: 440,176 bytes at depth 250, over the budget
 * on the compound route). Marked `PCREC_OWN_FRAME` for the mark's SECOND use
 * (core/internal.h): a recursive arm kept out of its dispatcher's frame, so a
 * level pays only the frames on its own path. The bodies are the old arms,
 * moved out one indent level (a whitespace-only difference, except nfa_cat,
 * whose two loops are merged into one recursion site, above); state
 * numbering and every `nst` call are in the same order, so the machine is byte-identical. */
static PCREC_OWN_FRAME Frag nfa_cat(NB *b, const Ast *a)
{
    /* flatten the left-leaning spine iteratively (R-2); in reverse mode
     * the sequence order flips: rev(X·Y) = rev(Y)·rev(X) */
    int nsp = 0;
    const Ast *t = a;
    while (t->k == A_CAT) { nsp++; t = ast_bare(b, t->l); }
    const Ast **rs = pcrec_arena_alloc(&b->cx->arena, (size_t)nsp * sizeof(Ast *));
    int i = nsp;
    t = a;
    while (t->k == A_CAT) { rs[--i] = t->r; t = ast_bare(b, t->l); }
    /* forward order: t, rs[0], ..., rs[nsp-1]; reverse: rs[nsp-1], ...,
     * rs[0], t. ONE call site for the recursion, so the frame holds one
     * result slot rather than one per site (K152); the calls and the joins
     * are in the order the two loops made them. */
    Frag f = { -1, {0} };
    for (int j = 0; j <= nsp; j++) {
        const Ast *x = !b->rev ? (j == 0 ? t : rs[j - 1])
                               : (j == nsp ? t : rs[nsp - 1 - j]);
        Frag c = compile_ast(b, x);
        f = (j == 0) ? c : frag_cat2(b, f, c);
    }
    return f;
}

static PCREC_OWN_FRAME Frag nfa_alt(NB *b, const Ast *a)
{
    /* flatten, then chain splits so branch order = priority order */
    int nbr = 1;
    for (const Ast *t2 = a; t2->k == A_ALT; t2 = ast_bare(b, t2->l)) nbr++;
    const Ast **br = pcrec_arena_alloc(&b->cx->arena, (size_t)nbr * sizeof(Ast *));
    int i = nbr;
    const Ast *t2 = a;
    while (t2->k == A_ALT) { br[--i] = t2->r; t2 = ast_bare(b, t2->l); }
    br[0] = t2;

    /* M2.8: factor shared prefixes. Eligible branches are grouped into
     * maximal runs of CONSECUTIVE indices; each run of 2+ becomes a trie,
     * everything else compiles as before. Contiguity is what keeps this
     * sound. Note the invariant is NOT the loose "first matching branch
     * in index order wins" — D3 deliberately keeps lower-priority threads
     * alive past an accept so a later higher-priority one can override.
     * The property a run fragment must have is stronger: its DFS leaf
     * order, restricted to any set of branches that can match at one
     * start, must equal index order. Composition is sound GIVEN that, so
     * this rule is conditional on rule 2 being right, not independent of
     * it (R3 critic correction). Contiguity is safe against empty
     * branches for a structural reason: every eligible branch consumes at
     * least one byte, since all its leaves are A_CLASS. */
    TItem *keys = pcrec_arena_alloc(&b->cx->arena, (size_t)nbr * sizeof(TItem));
    bool *elig = pcrec_arena_alloc(&b->cx->arena, (size_t)nbr);
    for (int j = 0; j < nbr; j++)
        elig[j] = TRIE_ENABLED && trie_key(b, br[j], &keys[j]);

    Frag *fr = pcrec_arena_alloc(&b->cx->arena, (size_t)nbr * sizeof(Frag));
    int nf = 0;
    for (int j = 0; j < nbr; ) {
        if (!elig[j]) { fr[nf++] = compile_ast(b, br[j]); j++; continue; }
        int e = j;
        while (e < nbr && elig[e]) e++;
        if (e - j == 1) fr[nf++] = compile_ast(b, br[j]);
        else            fr[nf++] = trie_build(b, keys + j, e - j, 0, 0);
        j = e;
    }
    return nf == 1 ? fr[0] : chain_alts(b, fr, nf);
}

static PCREC_OWN_FRAME Frag nfa_rep(NB *b, const Ast *a)
{
    int rmin = a->u.rep.rmin, rmax = a->u.rep.rmax;
    /* [OPT-4] THE COUNT-COLLAPSE, and it is three lines because the whole
     * mechanism is a change of BOUNDS — the construction below is
     * untouched and every downstream stage sees an ordinary `A_REP`.
     *
     * `X{m,n}` becomes `X{min(m,1),}`. SOUND as a superset: every word of
     * `X{m,n}` is k copies of X with m <= k <= n; k >= 0 = min(0,1) when
     * m is 0 and k >= m >= 1 = min(m,1) otherwise, and k <= infinity
     * always. The proof never mentions n, which is exactly why the
     * resulting machine does not scale with the count.
     *
     * The guard is `rmin > 1 || rmax > 1`, not `n > 1`, so it covers the
     * whole family in one arm — `{m,n}`, `{n}`, `{m,}` with m >= 2, and
     * the lazy and nested spellings of all of them, since laziness is a
     * preference the DFA does not have and nesting is this same recursion.
     * A possessive bound needs nothing here: it parses to
     * `A_ATOMIC(A_REP(X))` and the `A_ATOMIC` arm below already erases the
     * wrapper before this arm sees the repeat. A repeat already satisfying
     * the guard's negation replicates nothing, so collapsing it would buy
     * no bytes and cost the filter its sharpness for free. */
    if (b->collapse && (rmin > 1 || rmax > 1)) {
        rmin = rmin ? 1 : 0;
        rmax = -1;
        b->nfa->erased |= NFA_ERASED_COUNT;   /* [OPT-REVEND] L0, LR-G3 */
    }
    if (rmin == 0 && rmax == 0) return frag_single(b, N_EPS);

    /* a finish's unlimited repeat: the last required pass is the loop's first */
    const bool once = b->lower->marks && rmax < 0 && rmin > 0;
    Frag f = { -1, {0} };
    for (int i = 0; i < rmin - once; i++) {
        Frag c = compile_ast(b, a->l);
        f = (f.start < 0) ? c : frag_cat2(b, f, c);
    }
    if (rmax < 0) {
        Frag s = frag_star(b, a->l, a->u.rep.greedy, once);
        f = (f.start < 0) ? s : frag_cat2(b, f, s);
    } else {
        /* X{m,n} tail is NESTED — (X(X(X)?)?)? — NOT chained optionals.
         * The two accept the same language but differ in BACKTRACK
         * PREFERENCE: with chained optionals a later copy's alternation
         * choice outranks an earlier copy's, so lazy bounded repeats pick
         * the wrong span (R2: '(?:ab|a){0,2}?b' on "abab" gave [0,2),
         * PCRE2/python give [0,4)). Built innermost-first and
         * iteratively, so depth cannot overflow the C stack. */
        Frag tail = frag_single(b, N_EPS);
        for (int i = rmin; i < rmax; i++) {
            Frag body = compile_ast(b, a->l);
            Frag cat = frag_cat2(b, body, tail);
            int s = nst(b, N_SPLIT);
            Nfa *nfa = b->nfa;
            /* [M4.7b/K7] INHERIT `cat.out`'s array rather than copying into
             * a fresh one. This loop runs n-m times and every iteration's
             * out-set is the previous one PLUS this split's own exit, so
             * copying it made NFA construction Theta((n-m)^2) in arena
             * traffic while the state count — the only thing
             * PCREC_MAX_NFA_STATES watches — stayed linear. That gap IS
             * K7: `a{0,8000}` spent 332 MB per machine (664 MB for the
             * forward/reverse pair) building 16,002 states worth 768 KB,
             * and `a{0,65535}` needed ~34 GB it was SIGKILLed for, all
             * without the cap ever having anything to object to. Growing
             * one array geometrically instead makes the whole loop
             * amortized O(1) per copy; measured below in this lane at
             * 664 MB -> 5 MB for `a{0,8000}`.
             *
             * IT CANNOT CHANGE THE MACHINE, which is what makes this a
             * fix and not a redesign. A Patch is an unordered SET of
             * dangling edges — `patch_to` writes the same target into
             * every entry and reads nothing about their order — and this
             * rewrite calls `nst` exactly where the old one did, so state
             * numbering is untouched. Only the order of entries within the
             * patch array differs, and nothing observes that.
             * `frag_cat2` above already inherits its right operand's array
             * for the same reason; this is that idiom applied to the one
             * site that had not adopted it. */
            Frag w = { s, cat.out };
            cat.out = (Patch){0};
            if (a->u.rep.greedy) {
                nfa->st[s].t1 = cat.start;
                patch_push(b, &w.out, s * 2 + 1);
            } else {
                nfa->st[s].t2 = cat.start;
                patch_push(b, &w.out, s * 2);
            }
            tail = w;
        }
        f = (f.start < 0) ? tail : frag_cat2(b, f, tail);
    }
    return f;
}

/* ---- the leaf arms and the two rarer recursive arms, likewise ([DD-10],
 * K152): out of the dispatcher, so its own frame (paid once per level on
 * every path through it) holds none of their locals. `nfa_eol` (a tail
 * `$`'s body) and `nfa_splice` (a spliced call's callee) recurse; the
 * others (nfa_class, nfa_ctx, nfa_wclass) are leaves, marked for the second
 * use read for a leaf: kept out of the dispatcher's frame. Bodies moved out
 * one indent level (whitespace only); their comments stay at their
 * `case` labels in `compile_ast`. */
/* The atomic arm's row read: the by-value `KindRow` is scratch dead before
 * the arm recurses into its body, so it lives here (the mark's FIRST use)
 * and not in the dispatcher's frame, where it also cost a stack-protector
 * slot on every level. */
static PCREC_OWN_FRAME void nfa_erase_by_row(NB *b, const Ast *a)
{
    b->nfa->erased |= pcrec_ast_row(a).erase;
}

/* The index-table slot where the search for checker (`owner`, `operand`)
 * begins (the table's capacity is a power of two). */
static unsigned chk_slot(const Nfa *nfa, const Ast *owner, int operand)
{
    return (unsigned)((((uintptr_t)owner >> 4) + (unsigned)operand) * 0x9E3779B1u) &
           (nfa->chkmapcap - 1);
}

/* The entry index of checker (`owner`, `operand`) (r195 R1-1: the indexed
 * lookup), or -1. Linear probing; the table is kept under half full by
 * `chk_map_add`. */
static int chk_find(const Nfa *nfa, const Ast *owner, int operand)
{
    if (!nfa->chkmapcap) return -1;
    for (unsigned s = chk_slot(nfa, owner, operand); nfa->chkmap[s];
         s = (s + 1) & (nfa->chkmapcap - 1)) {
        const PcrecChk *c = &nfa->chks[nfa->chkmap[s] - 1];
        if (c->owner == owner && c->operand == operand) return nfa->chkmap[s] - 1;
    }
    return -1;
}

/* Index entry `k` (just written to `chks[k]`), growing the table first when
 * the entry would take it past half full. Answer-free: the index only finds
 * an entry, the entry numbers stay in first-hosted order. */
static void chk_map_add(NB *b, int k)
{
    Nfa *nfa = b->nfa;
    if ((unsigned)(k + 1) * 2 > nfa->chkmapcap) {
        unsigned ncap = nfa->chkmapcap ? nfa->chkmapcap * 2 : 16;
        nfa->chkmap = pcrec_arena_alloc(&b->cx->arena, (size_t)ncap * sizeof *nfa->chkmap);
        nfa->chkmapcap = ncap;
        for (int j = 0; j < k; j++) {
            unsigned s = chk_slot(nfa, nfa->chks[j].owner, nfa->chks[j].operand);
            while (nfa->chkmap[s]) s = (s + 1) & (ncap - 1);
            nfa->chkmap[s] = j + 1;
        }
    }
    unsigned s = chk_slot(nfa, nfa->chks[k].owner, nfa->chks[k].operand);
    while (nfa->chkmap[s]) s = (s + 1) & (nfa->chkmapcap - 1);
    nfa->chkmap[s] = k + 1;
}

/* The checker-list entry of operand `operand` of node `owner`, made on the
 * first ask: its body, its side in THIS build's direction and its polarity
 * are the caller's; its machine is built by the build site before the subset
 * construction (`pcrec_build_min_dfa`).
 * [CHECKERS] U3 step 1 NESTED-LOOP-GROWTH R1 (r167 D1, r190 F25): an operand
 * this build already hosts (a counted repeat lowers its body once per
 * copy) reuses its entry: side and polarity are the node's and the build's,
 * so a copy's checker IS the first copy's, and the checker list holds one
 * entry per hosted operand (the size policy's lower bound reads `chks[]`, so
 * it counts them with no formula change).
 * [CHECKERS] U7c an exact span's START and TEST both ask, so a hit must be
 * the entry asked for in every field, not only in its key (r296 F7). */
static int chk_entry(NB *b, const Ast *owner, int operand, Ast *body,
                     ChkSide side, ChkPol pol)
{
    Nfa *nfa = b->nfa;
    int hit = chk_find(nfa, owner, operand);
    if (hit >= 0) {
        const PcrecChk *c = &nfa->chks[hit];
        if (c->body != body || (ChkSide)c->side != side || (ChkPol)c->pol != pol)
            pcrec_ctx_fail(b->cx, 0, "internal error: a checker entry asked for "
                           "again with another body, side or polarity");
        return hit;
    }
    if (nfa->nchk == nfa->chkcap) {
        int ncap = nfa->chkcap ? nfa->chkcap * 2 : 4;
        PcrecChk *nc = pcrec_arena_alloc(&b->cx->arena, (size_t)ncap * sizeof *nc);
        if (nfa->nchk) memcpy(nc, nfa->chks, (size_t)nfa->nchk * sizeof *nc);
        nfa->chks = nc;
        nfa->chkcap = ncap;
    }
    const int k = nfa->nchk++;
    nfa->chks[k] = (PcrecChk){ .owner = owner, .operand = operand, .body = body,
                               .side = (uint8_t)side, .pol = (uint8_t)pol };
    chk_map_add(b, k);
    return k;
}

/* An `N_CHK` of role `role` naming checker-list entry `chk`. */
static Frag nfa_chk(NB *b, int chk, ChkRole role)
{
    Frag f = frag_single(b, N_CHK);
    NState *st = &b->nfa->st[f.start];
    st->chk = chk;
    st->role = (uint8_t)role;
    return f;
}

/* A lookaround's lowering, read off the node's LOWERING ROW ([CHECKERS],
 * checkers.md §2.1/§2.3): an epsilon, with the erase bit DERIVED from the
 * row's DFA-host column (`pcrec_look_erased`), not from the kind row; no row
 * number is tested and nothing is re-decided here. The row comes through
 * `pcrec_look_row_of`, loud on a node with none (the reach raise and engine
 * selection read it first). Not erased, it is hosted as a CHECKER COMPONENT
 * (checkers.md §3.1): one crossing node over the checker of its one body. The
 * SIDE is relative to this build's direction (a lookbehind forward and a
 * lookahead reverse read text already consumed), the polarity the node's. A
 * leaf, marked for the mark's second use (kept out of the dispatcher's
 * frame). */
static PCREC_OWN_FRAME Frag nfa_look(NB *b, const Ast *a)
{
    const PcrecLookRow *row = pcrec_look_row_of(b->cx, a);
    unsigned er = pcrec_look_erased(row, b->lower);
    b->nfa->erased |= er;
    if (er) return frag_single(b, N_EPS);
    const int chk = chk_entry(b, a, 0, a->l,
                              a->u.look.behind != b->rev ? CHK_CONSUMED : CHK_UPCOMING,
                              a->u.look.neg ? CHK_HOLDS_OUT : CHK_HOLDS_IN);
    return nfa_chk(b, chk, CHK_CROSS);
}

/* [CHECKERS] U7c one end of exact span `a`: the node of role `role` over all
 * its filters' checker entries, made in filter order on the first ask and so
 * consecutive in the checker list (span_row.md ruling `entry-order`); the
 * node names the first. O(filters). */
static Frag nfa_span_end(NB *b, const Ast *a, ChkRole role)
{
    const AstSpan *sp = a->u.span;
    int first = -1;
    for (int i = 0; i < sp->n; i++) {
        const int k = chk_entry(b, a, i, sp->f[i].body, CHK_SPAN,
                                sp->f[i].neg ? CHK_HOLDS_OUT : CHK_HOLDS_IN);
        if (i == 0) first = k;
        if (k != first + i)
            pcrec_ctx_fail(b->cx, 0, "internal error: the checker entries of "
                           "one '&' node are not consecutive");
    }
    return nfa_chk(b, first, role);
}

/* [CHECKERS] U7c an `A_BOOL` (span_row.md "NFA"). A PRODUCT record: the left
 * operand between a START and a TEST node, in the order this build READS
 * them, so a reverse build's START is the span's right edge and its checkers
 * are the reversed bodies' (`checker_build`). Any other record: the left
 * operand alone, a superset, recorded as erased. */
static PCREC_OWN_FRAME Frag nfa_span(NB *b, const Ast *a)
{
    if (b->lower->look != NFA_LOOK_PRODUCT) {
        nfa_erase_by_row(b, a);
        return compile_ast(b, a->l);
    }
    Frag f = nfa_span_end(b, a, CHK_START);
    f = frag_cat2(b, f, compile_ast(b, a->l));
    return frag_cat2(b, f, nfa_span_end(b, a, CHK_TEST));
}

static PCREC_OWN_FRAME Frag nfa_class(NB *b, const Ast *a)
{
    Frag f = frag_single(b, N_CLASS);
    /* [M5.0 stage 1] §2.5.1's AFTER row 8, and the one place the whole
     * milestone's shape is visible in three lines: an `N_CLASS` state's
     * `cls[32]` is a BYTE set and stays one — the 256-entry class
     * machinery, the DFA's equivalence classes and `d->rep[c]` are all
     * below the lowering and none of them changes. What changed is that
     * the 32 bytes are now RENDERED from a code-point interval list
     * instead of copied from one. */
    pcrec_cls_bits(b->cx, a, b->nfa->st[f.start].cls);
    if (b->island) island_ascii_only(b, b->nfa->st[f.start].cls);
    return f;
}

static PCREC_OWN_FRAME Frag nfa_eol(NB *b, const Ast *a)
{
    for (int i = 0; i < b->lower->ntails; i++) {
        if (b->lower->tails[i] != a) continue;
        b->in_tail++;
        Frag t = compile_ast(b, b->lower->body);
        b->in_tail--;
        return t;
    }
    return frag_single(b, N_EOL);
}

static PCREC_OWN_FRAME Frag nfa_ctx(NB *b, const Ast *a)
{
    Frag f = frag_single(b, N_CTX);
    NState *st = &b->nfa->st[f.start];
    /* [UCP] U3 an island build keeps the non-ASCII members, which the
     * character atoms read; the byte image is the ASCII part. */
    if (b->island) {
        st->wiv = a->u.ctx.iv;
        st->wn  = a->u.ctx.n;
        island_ascii_bits(st->wiv, st->wn, st->cls);
        st->ctxfn = a->u.ctx.fn;
        return f;
    }
    if (!pcrec_enc_set_bytes(pcrec_enc_by_id(b->cx->opt->encoding),
                             a->u.ctx.iv, a->u.ctx.n, st->cls))
        pcrec_ctx_fail(b->cx, 0, "internal error: a context assertion's "
                       "set is not byte-expressible under this encoding "
                       "(ucp_design.md §2.3); it needs [UCP] U3/U4");
    st->ctxfn = a->u.ctx.fn;
    return f;
}

static PCREC_OWN_FRAME Frag nfa_wclass(NB *b, const Ast *a)   /* island builds only */
{
    Frag f = frag_single(b, N_WCHAR);
    NState *st = &b->nfa->st[f.start];
    st->wiv = pcrec_wcls_set(b->cx, a, &st->wn);
    island_ascii_bits(st->wiv, st->wn, st->cls);
    return f;
}

static PCREC_OWN_FRAME Frag nfa_splice(NB *b, const Ast *a)   /* CALL_SPLICE with a body */
{
    const int nt = pcrec_callgraph_ntargets(b->cx->callgraph);
    if (++b->splice_depth > nt)
        pcrec_ctx_fail(b->cx, 0,
                 "internal error: a spliced subroutine call nested "
                 "more than %d deep while building the machine, so "
                 "the splice eligibility rule admitted a cycle", nt);
    Frag f = compile_ast(b, a->u.call.body);
    b->splice_depth--;
    return f;
}

/* [ENG-TDFA] A group with marks: its open mark, its body, its close mark. A
 * finish reads forward, so no reverse build has one. */
static PCREC_OWN_FRAME Frag nfa_marked(NB *b, const Ast *a)
{
    const int m = 2 * (b->lower->marks[a->u.cap.no] - 1);
    if (b->rev)
        pcrec_ctx_fail(b->cx, 0, "internal error: a reverse machine was asked "
                       "to lower a group with marks");
    Frag open = frag_single(b, N_MARK);
    b->nfa->st[open.start].capmark = m;
    Frag f = frag_cat2(b, open, compile_ast(b, a->l));
    Frag close = frag_single(b, N_MARK);
    b->nfa->st[close.start].capmark = m + 1;
    return frag_cat2(b, f, close);
}

/* Lowers one AST subtree to its NFA fragment, recursively — the tree's
 * one exhaustive `AKind` switch with no `default:` arm, so a new kind is a
 * compile error here rather than a silent miscompile. Re-applies `ast_bare`
 * at entry (D31's group erasure), so a fragment is identical whether or not
 * captures were requested. See the file header for the four kinds that are
 * NOT ordinary lowerings: `\K`/A_LOOK erase to N_EPS (exactly for `\K`,
 * soundly-superset for a lookaround), a backreference and a linked call are
 * loud internal errors (nothing may build a machine for either), and a
 * spliceable call inlines its callee's fragment by following the tree's one
 * sanctioned back edge, `u.call.body`. */
static Frag compile_ast(NB *b, const Ast *a)
{
    a = ast_bare(b, a);   /* [M4.5b]: the group erasure, re-applied — see above */
    switch (a->k) {
    case A_CLASS: return nfa_class(b, a);
    case A_EMPTY: return frag_row(b, a);   /* [INLINE-C] 1a: its row (exact) */
    /* [INLINE-C] 1b a callout site lowers by its width class (its row): a
     * check to epsilon, a `consume` site to any bytes; either is recorded in
     * `Nfa.erased` (`NFA_ERASED_CALLOUT`), so a callout pattern's machine
     * proves a START and never an END (inline_c.md §1.8). */
    case A_CALLOUT: return frag_row(b, a);
    case A_EOL:
        /* D164 B3 a TAIL `$`/`\Z` under the end mark's lowering builds the
         * tail `T` (`\n?\z` today, read off `\Z`'s definitions row) with
         * every byte it consumes marked: `(?=T)` in tail position IS the mark
         * followed by `T` consumed (endmark.md §1.2), and the mark is implicit
         * at the tail's first state, where the distance starts counting. */
        return nfa_eol(b, a);
    /* [UCP] U2 A_CTX (`\b`, `\B`, a recognized one-character lookaround,
     * a `(?m)` anchor and, since [DD-11.5] P2e, `^`/`\A` and `\z`: the rows
     * SUBJECT_START/SUBJECT_END, which retired N_BOT/N_END at P2d and the
     * AST kinds A_BOL/A_END at P2e). Reversal is identity: the closure names
     * the two characters AROUND the position by SUBJECT side (left/right)
     * rather than by walk order, so the reverse machine reads the same
     * function of the same two sides (src/ir/dfa.c's `sides_of`); for a pin
     * that is the absent side, so `\z` reads `end_ok` in both directions,
     * exactly as N_EOL does. `\b` alone is also symmetric, which is why wave
     * B never needed that mapping; a lookbehind is not.
     *
     * A ROW THAT READS NO MEMBERSHIP has the empty set (`n` 0), whose byte
     * image is empty, and no consumer reads it: the class axis collects a set
     * only from a row that reads membership (src/ir/dfa.c's `cr_ctx_reads`).
     *
     * THE BYTE IMAGE IS TAKEN UNDER §2.3's PRECONDITION, and a set that fails
     * it is refused here rather than sampled: every producer (`\b`'s port,
     * src/opt/ctxnode.c's recognizer) asks the same `pcrec_enc_set_bytes`
     * first, so this is reachable only through a producer that skipped it. */
    case A_CTX: return nfa_ctx(b, a);
    /* [M6.2 wave D] `\G`. Reversal is identity for `^`/N_EOL/`\z`'s
     * reason — it is an absolute-position assertion — and no reverse machine
     * is ever built for a pattern carrying it anyway: it is a start anchor, so the
     * scan choice (src/opt/scan_choice.c) takes ENG_ATTEMPT, which has
     * no reverse pass. That is a consequence of the routing rather than a
     * requirement of this node, and it is stated here because the reverse
     * closure has no `\G` context to seed from (§4.2's start states are a
     * FORWARD-attempt property) and would need its own answer if the routing
     * ever changed. */
    case A_GSTART: return frag_single(b, N_GSTART);
    /* [M6.2 wave E] `\K` LOWERS TO NOTHING, and that is the design rather
     * than a shortcut (assertions_design.md §6.1-§6.3).
     *
     * Every other node in this switch contributes something to the LANGUAGE.
     * `\K` contributes nothing: `a\Kb` and `ab` match exactly the same
     * strings — what differs is only which offset is REPORTED as the start,
     * and reporting is not something an NFA does. So the honest lowering is
     * an epsilon, the same fragment A_EMPTY builds.
     *
     * THE CONSEQUENCE IS LOAD-BEARING AND IS WHY THIS ARM IS NOT A CORNER
     * CASE. A `\K` pattern is VM-forced (src/opt/select_engine.c), so the
     * only DFA ever built from this node is the hybrid's PREFILTER — and
     * because this arm erases the node, that prefilter is literally the
     * machine the `\K`-free pattern builds. Its span start is therefore the
     * PRE-`\K` start, which is exactly the quantity §6.3 rule 1 says the
     * prefilter may be used for (bounding the search) and exactly the
     * quantity it must not be used for (writing `caps[0][0]`). One arm buys
     * both halves; see `<prefix>_caps_out` in src/gen/emit_vm.c for the
     * second.
     *
     * Reversal is identity for the most trivial reason in the file: there is
     * nothing to reverse. */
    case A_KRESET: return frag_row(b, a);   /* [INLINE-C] 1a: its row (exact) */
    /* [M6.6.2] A LOOKAROUND LOWERS TO AN EPSILON, BODY AND ALL, and that is
     * the design (lookaround_design.md §5.2/§5.3) rather than a shortcut.
     *
     * It is a DIFFERENT claim from `\K`'s epsilon one arm up. `\K` contributes
     * nothing to the LANGUAGE, so erasing it is exact. Erasing a lookaround is
     * NOT exact — it throws away a filter — and the machine built from this
     * arm therefore recognises a strict SUPERSET. That is the whole point and
     * it is a one-line proof: a lookaround consumes nothing, so every string P
     * matches at a position, erase(P) also matches at that position, i.e.
     * L(P) is a subset of L(erase(P)) EVERYWHERE. Design §5.3.
     *
     * THE BODY IS NOT COMPILED, which is what makes the superset a superset
     * rather than a wrong machine. Splicing the body in as if it were
     * consuming text would demand bytes the outer match never consumes.
     *
     * THE CONSEQUENCE IS LOAD-BEARING, and it is `\K`'s consequence with one
     * clause deleted. A lookaround pattern is VM-forced
     * (src/opt/select_engine.c reads the six VM_ONLY rows' stamps), so the
     * only DFA ever built from this node is the hybrid's PREFILTER — literally
     * the machine the lookaround-free pattern builds. Its REJECTION is sound
     * (a position the superset rejects, the real pattern rejects too) and its
     * span START is sound (a lower bound), so the prefilter SHIPS. Its span
     * END is NOT an upper bound, which is why `Vm.mrl_win` must exclude a
     * lookaround-bearing artifact — the identical hazard an atomic group has,
     * measured for that construct at 114 cells of silent match loss. See
     * `pcrec_has_lookaround` (src/opt/atomic.c) and design §5.6.
     *
     * The general DFA construction — product construction with each body's
     * recognizer — is chartered as `[ENG-LOOK]` and is not this arm.
     * Reversal is identity for the same trivial reason `\K`'s is: an epsilon
     * has nothing to reverse. */
    case A_LOOK:   return nfa_look(b, a);   /* its LOWERING row records NFA_ERASED_LOOK ([OPT-REVEND] L0, LR-G3) */
    case A_CAT: return nfa_cat(b, a);
    case A_ALT: return nfa_alt(b, a);
    case A_REP: return nfa_rep(b, a);
    /* [UCP] U3 an island build's character-level edge: ONE `N_WCHAR` that
     * consumes the set's ASCII members as bytes and its non-ASCII members as
     * whole characters (the island decodes them). Reversal is identity, a
     * character being one symbol. A byte-level build never reaches here. */
    case A_WCLASS:
        if (b->island) return nfa_wclass(b, a);
        break;   /* [CLS-TREE] S3: stripped by ast_bare() too */
    case A_CAP:
        if (cap_marked(b, a)) return nfa_marked(b, a);
        break;   /* unreachable: ast_bare() above strips every other A_CAP. Listed
                  * so -Wswitch keeps this exhaustive, and falling into the
                  * internal-error below rather than silently recursing means
                  * a future path that reaches here says so loudly. */
    /* [M6.4.2] TRANSPARENT — the body's machine, with the atomicity ERASED,
     * and it is the only sound choice this construction has.
     *
     * A DFA never backtracks in the first place: subset construction keeps
     * every alternative alive, which is exactly the NON-atomic semantics. So
     * there is no machine here that implements the cut, and the two available
     * answers are "refuse to build one" or "build the machine for the UNCUT
     * language and be honest about what it answers for". This arm takes the
     * second, and every consumer of the result has to know it:
     *
     *   - As the PREFILTER under a VM artifact, this machine answers for a
     *     strict SUPERSET of the pattern. Its REJECTION is still sound (no
     *     uncut match means no atomic match) and its span START is still a
     *     lower bound, so both keep working. Its span END is NOT an upper
     *     bound on the cut match's end — MEASURED at 122 refuting cells, and
     *     114 cells of live silent match loss on the emitted prefilter — which
     *     is why src/gen/emit_vm.c switches its MRL ceiling off whenever
     *     `pcrec_has_atomic` holds. atomic_groups_design.md §4.
     *   - As the ARTIFACT's own machine it is never used: an A_ATOMIC that
     *     survived the free discharge stamps VM_ONLY through `Ast.reg`, so
     *     src/opt/select_engine.c has already chosen the VM (or refused
     *     `--engine=dfa` by name) before this machine is built.
     *
     * The REJECTION-soundness half holds only in a POSITIVE context, and every
     * pattern module `atomic-groups` can compile is one: under negation a
     * smaller inner language is a LARGER outer one, and `(?!(?>a|ab)c)abc` is
     * the witness — but negative lookaround is module `lookaround` ([M6.6])
     * and refuses today. [M6.6] REOPENS that question; it is written here so
     * the lookaround lowering inherits it rather than rediscovering it.
     *
     * `[ENG-CUT]` is the chartered follow-on that would build a real cut
     * construction (cuts preserve regularity — Berglund et al.); until it
     * exists, a DFA lowering that simply ignored the atomicity would be a
     * MISCOMPILE, which is what registry.c's own row comment has warned about
     * since before there was a producer, and what sabotage row S91 injects. */
    case A_ATOMIC:
        nfa_erase_by_row(b, a);   /* [INLINE-C] 1a: its row's NFA_ERASED_ATOMIC ([OPT-REVEND] L0, LR-G3) */
        return compile_ast(b, a->l);
    /* [M6.5.2] NO MACHINE, AND THE ANSWER IS TO FALL INTO THE ERROR BELOW —
     * deliberately, not for want of an idea.
     *
     * A backreference is not regular, so there is no NFA for it. Two
     * approximations exist and BOTH are refused here rather than in a comment:
     * erasing it to epsilon is a SUBSET (it deletes real matches, the one
     * failure class D26 refuses outright), and replacing it with a copy of the
     * referenced group's machine is the APPROACH §2 erasure, which is not even
     * a superset once that group's transitive closure holds an assertion or an
     * atomic/possessive operator — MEASURED at 12 of 18 positive-control cells
     * across the two reasons, plus 3 of 5 for the transitive one
     * (backrefs_design.md §7.2). Even where it IS a superset its leftmost SPAN
     * differs from the true one on a large fraction of subjects, so it cannot
     * serve as `engine_m4.md` §6.1's exact anchored window either.
     *
     * SO NOTHING BUILDS THIS MACHINE, and that is enforced upstream rather
     * than assumed: `src/opt/select_engine.c` forces `EngineFit.prefilter`
     * OFF for a backref-bearing pattern and refuses `-fprefilter` on one by
     * name, and the pattern is VM-forced by its rows' stamps, so
     * `src/core/compile.c`'s build condition (`chosen == ENGM_DFA ||
     * fit.prefilter`) is false. Reaching this line means one of those two
     * facts stopped being true, which is exactly when a loud internal error
     * is worth more than a machine that answers for a different language. */
    case A_BREF:
    /* [VAR] NO MACHINE, and it falls into the same loud internal error for
     * the same reason one level further out: determinization cannot see bytes
     * that do not exist until the call. Enforced upstream identically — the
     * `${...}` registry row is VM_ONLY so the pattern is VM-forced by its
     * stamp, and `has_var` (src/opt/select_engine.c) forces
     * `EngineFit.prefilter` OFF, which makes src/core/compile.c's build
     * condition false. Reaching this line means one of those stopped holding. */
    case A_VAR:
    /* [DD-14] NO MACHINE, AND IT FALLS INTO THE ERROR BELOW WITH `A_BREF` —
     * deliberately, and NOT because a call is as hopeless as a backreference.
     *
     * A call to a NON-RECURSIVE callee has an exact finite lowering: splice
     * the callee's machine in. A call in a CYCLE does not — that is a
     * context-free language and this is a finite automaton — and design §8.2
     * measured that the two available approximations are the same two
     * `A_BREF`'s arm refuses: erasing the call to epsilon is a SUBSET (it
     * deletes real matches, the failure class D26 refuses outright), and
     * bounding the recursion at a fixed depth is neither a subset nor a
     * superset of the true language.
     *
     * SO NOTHING BUILDS THIS MACHINE, enforced upstream exactly as it is for
     * a backreference: every `recursion` row is VM_ONLY so the pattern is
     * VM-forced by its stamps, and wave E forces `EngineFit.prefilter` OFF
     * for a call-bearing pattern, which makes `src/core/compile.c`'s build
     * condition (`chosen == ENGM_DFA || fit.prefilter`) false. Reaching this
     * line means one of those two facts stopped being true.
     *
     * WAVE G IS WHERE THIS ARM CHANGED, and it is the ONE site in the whole
     * module where following the call graph is the POINT rather than a hang.
     *
     * A SPLICED CALL INLINES THE CALLEE'S MACHINE, AND IT IS EXACT. Design
     * §8.3 calls this "the sound approximation" and only the second half of
     * that phrase is right: for an ACYCLIC callee the inlined fragment IS the
     * callee's language, with no over-approximation step at all. The only
     * thing erased is the CAPTURE, and `ast_bare` at the top of this function
     * erases those from every `A_CAP` in the tree already — which is why
     * `(?&atom)` and the hand-written body it names build the IDENTICAL
     * machine, and why §8.3 measured 8 of its 15 inlined equivalents compiling
     * to pcrec's pure DFA. THE BACK EDGE IS SAFE HERE ONLY BECAUSE OF THE
     * LINKAGE: `CALL_SPLICE` means `!reaches(i, i)` (design §6.3 condition 1),
     * so this descent is over a DAG and terminates, bounded a second time by
     * PCREC_MAX_SPLICE_NODES.
     *
     * §8.3's SECOND ARM — `Sigma*` for a callee in a cycle — IS DELIBERATELY
     * NOT BUILT, and the reason is that wave G made it unreachable rather than
     * unnecessary. `src/opt/select_engine.c` narrows both consumers to
     * `pcrec_has_linked_call`: a pattern with a LINKED call is VM-only AND
     * gets no prefilter, so neither the DFA engine's machine nor the hybrid's
     * is ever built for one and nothing would consume the superset. Building
     * it anyway would buy a prefilter for recursive patterns at the cost of
     * the loosest superset in the compiler, on the window-END exposure
     * `lookaround_design.md` §5.4 measured (8 violations of 45) and
     * `backrefs_design.md` §11.2 found again — an exposure this arm, being
     * exact, does not have at all. That is a real option and it is left OPEN
     * rather than refused; what is refused is shipping it without the
     * population §8.4 measured empty. Reaching the `pcrec_ctx_fail` below with an
     * `A_CALL` means the narrowing stopped being true, which is exactly what
     * S-SR17's twin sabotages. */
    case A_CALL:
        if (a->u.call.link == CALL_SPLICE && a->u.call.body)
            return nfa_splice(b, a);
        pcrec_ctx_fail(b->cx, 0,
                 "internal error: a LINKED subroutine call reached the machine "
                 "builder; a linked call is VM-only and carries no prefilter");
        break;
    case A_BOOL: return nfa_span(b, a);
    }
    pcrec_ctx_fail(b->cx, 0, "internal error: bad AST node");
}

/* Builds the (forward or, if `reverse`, reverse) NFA for `root` into `*nfa`
 * under its lowering record `lower`, rebuildable in place ([OPT-4]: resets
 * nfa->n but keeps the Job-owned st/cap array so a second, collapsed build
 * costs no allocation). Sets nfa->start and nfa->anch_start to the pattern's
 * own compiled start (before any unanchored wrap).
 *
 * THE ONE BUILDER (r147/r153 ISLAND-VARIANT): every lowering variant is a
 * member of the record, never a builder of its own. An ISLAND record
 * (`island`, [UCP] U3) builds the exact machine with every wide class one
 * `N_WCHAR` and every context set whole, for a pattern T4 routes to the
 * character-stepped DFA; a record with end-mark TAILS (D164 B3) lowers them
 * for the pair construction (`pcrec_nfa_mark_distances`). Neither is ever
 * collapsed (the island is the engine and the marked machines answer the
 * end, so both languages are exact): their callers pass `collapse` false. */
/* The records of a build that lowers no end-mark tail (internal.h). */
const NfaLower pcrec_nfa_lower_erase   = { NULL, 0, NULL, NFA_LOOK_ERASE, false, false, NULL };
const NfaLower pcrec_nfa_lower_product = { NULL, 0, NULL, NFA_LOOK_PRODUCT, false, false, NULL };
const NfaLower pcrec_nfa_lower_island  = { NULL, 0, NULL, NFA_LOOK_ERASE, true, false, NULL };

void pcrec_build_nfa(Ctx *cx, Ast *root, Nfa *nfa, bool reverse, bool collapse,
                     const NfaLower *lower, bool optional)
{
    /* [OPT-4] REBUILDABLE IN PLACE. `compile.c`'s build gate measures the
     * exact machine and then, above the knee, rebuilds it collapsed into the
     * SAME `Nfa` — so this resets the state count rather than assuming a
     * fresh one. `st`/`cap` are deliberately kept: the array is Job-owned and
     * `nst` reuses it, so the second build costs no allocation. */
    nfa->n = 0;
    nfa->erased = 0;   /* [OPT-REVEND] L0: the record is this build's own */
    nfa->lower = *lower;
    nfa->optional = optional;   /* K179 later passes on this NFA (wrap, mark distances) read it */
    nfa->nchk = 0;
    nfa->chks = NULL;     /* K283 arena arrays: an abandoned build's may be */
    nfa->chkcap = 0;      /* released, so none is carried into the next */
    nfa->chkmap = NULL;
    nfa->chkmapcap = 0;
    nfa->prime = NULL;   /* [CHECKERS] U2c-3 the priming table is per build */
    /* [CHECKERS] U2b §3.1's DECLARED NON-COMBINATION, held at the record
     * (it was mark_distances' loud arm at stage A): a build that lowers
     * end-mark tails lowers its checker-hosted lookarounds ERASE, so no
     * machine carries B3's distance set and a tentative distance at once. */
    if (lower->ntails > 0 && lower->look == NFA_LOOK_PRODUCT)
        pcrec_ctx_fail(cx, 0, "internal error: a lowering record with end-mark "
                       "tails and look = PRODUCT (checkers.md §3.1)");
    NB b = { cx, nfa, reverse, 0, collapse, lower, 0, lower->island, optional };
    Frag f = compile_ast(&b, root);
    int acc = nst(&b, N_ACCEPT);
    patch_to(&b, &f.out, acc);
    nfa->start = f.start;
    /* [OPT-K] The anchored start IS the start until a wrap moves the latter. */
    nfa->anch_start = f.start;
}

/* [UCP] U3 every non-ASCII code point: the island wrap's loop set. */
static const PcrecCpRange island_non_ascii = { 0x80u, 0x10FFFFu };

/* [UCP] U3 the leftmost node of a visit (`pcrec_ast_visit` walks a spine
 * right to left, so its first hit is not the leftmost): `a` replaces
 * `*first` where it sits earlier in the pattern. */
static void keep_leftmost(const Ast **first, const Ast *a)
{
    if (!*first || a->reg_at < (*first)->reg_at) *first = a;
}

/* [UCP] U3 `pcrec_island_node` (internal.h; ucp_design.md §2.3). */
bool pcrec_island_node(const Ctx *cx, const Ast *a)
{
    if (a->k != A_CTX) return false;
    const PcrecEnc *e = pcrec_enc_by_id(cx->opt->encoding);
    for (int i = 0; i < a->u.ctx.n; i++)
        if (a->u.ctx.iv[i].hi > e->onebyte_max) return true;
    return false;
}

typedef struct { const Ctx *cx; const Ast *first; } IslandVisit;

static void island_ctx_visit(void *ud, const Ast *a)
{
    IslandVisit *v = ud;
    if (pcrec_island_node(v->cx, a)) keep_leftmost(&v->first, a);
}

/* [UCP] U3 `pcrec_island_needed` (internal.h): T4 row 1's fact. */
const Ast *pcrec_island_needed(Ctx *cx, const Ast *root)
{
    IslandVisit v = { cx, NULL };
    pcrec_ast_visit(root, island_ctx_visit, &v);
    return v.first;
}

/* Is `a` a start anchor: `\G`, or a context that reads "no previous
 * character" (`^`, `\A`, `(?m)^`) -- `pcrec_nfa_has_start_anchor`'s two kinds? */
static void start_anchor_visit(void *ud, const Ast *a)
{
    if (pcrec_bot_node(a->k == A_GSTART, a->k == A_CTX,
                       a->k == A_CTX ? a->u.ctx.fn : 0))
        keep_leftmost((const Ast **)ud, a);
}

/* `pcrec_start_anchor_of` (internal.h): the AST form of
 * `pcrec_nfa_has_start_anchor`, for selection, which runs before any NFA exists. */
const Ast *pcrec_start_anchor_of(const Ast *root)
{
    const Ast *first = NULL;
    pcrec_ast_visit(root, start_anchor_visit, &first);
    return first;
}

/* `pcrec_nfa_mark_distances` (internal.h). The pairs are interned in the
 * order a worklist from (start, 0) and (anch_start, 0) reaches them, each a
 * copy of its state with its out-edges re-aimed at the successor pairs; only
 * reachable pairs exist, so an unmarked arm never gains a d > 0 copy (a tail
 * byte leads only into the mark's own continuation). A tail byte past `maxd`
 * (an unbounded tail) answers -1 and the caller declines. */
int pcrec_nfa_mark_distances(Ctx *cx, Nfa *nfa, int maxd)
{
    int n = nfa->n, w = maxd + 1, top = 0;
    NState *old = pcrec_arena_alloc(&cx->arena, (size_t)(n ? n : 1) * sizeof *old);
    int *map = pcrec_arena_alloc(&cx->arena, (size_t)(n ? n : 1) * (size_t)w * sizeof *map);
    int *work = pcrec_arena_alloc(&cx->arena, (size_t)(n ? n : 1) * (size_t)w * sizeof *work);
    int nwork = 0, head = 0;
    NB b = { cx, nfa, false, 0, false, NULL, 0, false, nfa->optional };

    if (n) memcpy(old, nfa->st, (size_t)n * sizeof *old);
    for (int i = 0; i < n * w; i++) map[i] = -1;
    nfa->n = 0;
#define PAIR(s, d)                                                             \
    (map[(s) * w + (d)] >= 0 ? map[(s) * w + (d)]                              \
     : (map[(s) * w + (d)] = nst(&b, old[s].k), work[nwork++] = (s) * w + (d), \
        map[(s) * w + (d)]))
    int start = PAIR(nfa->start, 0);
    int anch = PAIR(nfa->anch_start, 0);
    while (head < nwork) {
        int key = work[head++], s = key / w, d = key % w, ns = map[key];
        const NState *o = &old[s];
        int d1 = d;
        /* [CHECKERS] U2b an N_CHK is ZERO-WIDTH here, like every
         * assertion: it reads no byte, so its pair keeps `d` (the copy below,
         * `chk` included). The non-combination of §3.1 is held at the
         * record (`pcrec_build_nfa`'s tails test), not by this walk. */
        if (o->k == N_CLASS && o->tail) {
            if (d + 1 > maxd) return -1;
            d1 = d + 1;
        }
        if (d > top) top = d;
        int t1 = o->t1 >= 0 ? PAIR(o->t1, d1) : -1;
        int t2 = o->t2 >= 0 ? PAIR(o->t2, d) : -1;
        /* The pair is a COPY of its state (r147/r153 ISLAND-VARIANT: one
         * whole-struct copy, never a field list a new field can miss; the
         * list it replaces had already dropped `wiv/wn/bot`), with its
         * edges re-aimed at the successor pairs and its accept's distance. */
        NState *q = &nfa->st[ns];
        *q = *o;
        q->dist = o->k == N_ACCEPT ? (uint8_t)d : 0;
        q->t1 = t1;
        q->t2 = t2;
    }
#undef PAIR
    nfa->start = start;
    nfa->anch_start = anch;
    return top;
}

/* Lowest-priority start self-loop: new_start = SPLIT(pattern [preferred],
 * any-byte -> new_start). Threads from earlier subject positions always
 * outrank later ones, so D3's accept-pruning yields the leftmost-first
 * match end in one pass (D7).
 *
 * ===================================================================
 * [K50] THE POSITIONS THIS LOOP GENERATES ARE THE ENCODING'S CHARACTER
 * BOUNDARIES, and the caller's own position is NOT one of them.
 *
 * THE DEFECT. The self-loop consumes ONE BYTE, so the split above offered the
 * pattern at every byte offset. Under a multi-byte encoding that includes
 * offsets INSIDE a character, and utf8_design.md §5.5 asserted such offsets
 * were harmless because they "have no path". §2.6.1 of the same document had
 * already written down the refutation one section earlier: "no path" INVERTS
 * for a negative assertion, which succeeds exactly where its body has none.
 * So a mid-character offset does not waste an attempt, it ANSWERS — K50's
 * witness is `\B` over `61 CE B1` reporting `(2,2)` from an ordinary
 * `startpos = 0`, where libpcre2 10.46 under `PCRE2_UTF` answers `(3,3)` and
 * `(2,2)` is precisely its `options=0` BYTE answer.
 *
 * THE GATE IS ON THE SPLIT INTO THE PATTERN, NOT ON THE LOOP'S STEP. The loop
 * must still TRAVERSE ill-formed bytes: §2.6(c)'s ruled semantics require a
 * search to find matches AFTER one (`a` on `FF 63` gives `(1,2)`), so the
 * self-loop's class stays every byte and only the entry into the pattern is
 * conditioned. Two placements that look plausible and are not, recorded so
 * they are refuted once rather than re-derived:
 *
 *   - gating the loop's RE-ENTRY (`any -> gate -> sp`) kills the scan: the
 *     self-loop is the only forward advance, so a thread blocked at a
 *     continuation byte dies and `a` on `CE B1 61` is never found at all;
 *   - making the loop consume whole CHARACTERS needs a greedy, deterministic
 *     continuation skip, and a priority split cannot force one — the
 *     nondeterministic spelling still reaches every byte offset.
 *
 * WHY THERE ARE TWO SPLIT STATES. `sp0` is `nfa->start` and is UNGATED; the
 * self-loop returns to `sp1`, which is gated. So the position the CALLER
 * supplied enters the pattern whatever it is, and every position this loop
 * GENERATES is a boundary — which is exactly the rule Frank ruled (the engine
 * owns the positions it invents; the caller's own position is the caller's).
 *
 * That split of responsibility is what lets ONE machine serve both arms of
 * the `-fno-startpos-guard` axis: the deny arm keeps §2.6.1.1's permissive
 * mid-character answers VERBATIM because the automaton never had an opinion
 * about the caller's position, and the default arm refuses such a position at
 * the emitted ENTRY instead. A gate on `sp0` too would have made the deny arm
 * answer no-match where §2.6.1.1 rules `(1,1)`, and the axis would have been
 * a second automaton rather than a guard.
 *
 * UNDER AN ENCODING THAT RESTRICTS NOTHING there is no gate node and no
 * second split: `start_cls` is NULL, the construction below is the pre-K50
 * one state for state, and every `byte` artifact is unmoved. A tautological
 * gate is not emitted.
 *
 * [K50-NULLGATE] AND NEITHER IS A REDUNDANT ONE. `pcrec_startgate_node_needed`
 * (internal.h) is the second conjunct: a match that CONSUMES a byte already
 * begins on a byte the backend's `start_cls` admits, and [K237] an empty one
 * that holds only before an ASCII byte or at the end cannot lie inside a
 * character, so only a pattern that can match empty before a non-ASCII byte
 * has a position this loop would otherwise have to gate. Every other
 * pattern's machine is therefore the pre-K50 one under every encoding, not
 * just under `byte`. */
/* [K237] Can the context assertion `st` hold where the next byte is one that
 * starts no character (`scls`)? Any previous side. */
static bool ctx_holds_before_nonstart(const NState *st, const unsigned char *scls)
{
    for (unsigned b = 0; b < 256; b++) {
        if (cls_has(scls, b)) continue;
        for (unsigned p = 0; p < 3; p++)
            if (ctxfn_cell(st->ctxfn, p, cls_has(st->cls, b))) return true;
    }
    return false;
}

/* [K50-NULLGATE] THE OMISSION'S OWN SOUNDNESS ARGUMENT, CHECKED RATHER THAN
 * ASSERTED IN PROSE, at the exact site that would commit the miscompile.
 *
 * `pcrec_startgate_node_needed` says the gate is unnecessary because a match that
 * CONSUMES a byte begins on a byte `start_cls` admits — so every class the
 * pattern can reach WITHOUT consuming must be a subset of `start_cls`, and no
 * accept may be reachable without consuming through assertions that can hold
 * before a byte no character starts with ([K237]). Both are properties of the
 * MACHINE; the predicate is a property of the AST. Checking one against the
 * other here is two independent derivations meeting, not a restatement:
 * `pcrec_nullable_before_high` walks `Ast` nodes and this walks `NState`s.
 *
 * `pcrec_ctx_fail` and not `assert`: K7's rule that a library must not kill its
 * caller, and the same choice `pcrec_cls_bits` makes for the same reason — a
 * lowering that did not run is a diagnosed internal error at the site that
 * would have committed the miscompile, never a wrong answer in the field.
 *
 * The walk is the epsilon+assertion closure of the pattern's own start, which
 * is bounded by the state count and visits each state once. */
static void cstart_check_omission(Ctx *cx, Nfa *nfa, const unsigned char *scls)
{
    unsigned char *seen = pcrec_arena_alloc(&cx->arena, (size_t)nfa->n);
    int *stack = pcrec_arena_alloc(&cx->arena, (size_t)nfa->n * sizeof(int));
    int top = 0, c;

    memset(seen, 0, (size_t)nfa->n);
    stack[top++] = nfa->start;
    seen[nfa->start] = 1;

    while (top > 0) {
        int s = stack[--top];
        const NState *st = &nfa->st[s];

        if (st->k == N_CLASS) {
            /* Reached WITHOUT consuming, so this is a first byte of some
             * match. Every byte it admits must be one a character may start
             * at, or a match could begin mid-character and the gate we just
             * declined to build was load-bearing. */
            for (c = 0; c < 256; c++)
                if (cls_has(st->cls, (unsigned)c) && !cls_has(scls, (unsigned)c))
                    pcrec_ctx_fail(cx, 0,
                             "internal error: [K50-NULLGATE] omitted the "
                             "character-boundary gate on a pattern whose first "
                             "byte may be 0x%02x, which this encoding does not "
                             "admit as a character start", (unsigned)c);
            continue;   /* consuming state: its successors are not first bytes */
        }
        /* [UCP] U3 a character edge: its ASCII bytes all start a character,
         * and a non-ASCII character is consumed whole from its lead. */
        if (st->k == N_WCHAR) continue;
        if (st->k == N_ACCEPT)
            pcrec_ctx_fail(cx, 0,
                     "internal error: [K50-NULLGATE] omitted the "
                     "character-boundary gate on a pattern that can ACCEPT "
                     "without consuming — the nullability predicate and the "
                     "machine disagree");

        /* [K237] an assertion that cannot hold where the next byte is one no
         * character starts at stops the walk: no match through it begins
         * mid-character. Asked of the machine's own bytes, not of the AST
         * fact that omitted the gate. */
        if (st->k == N_EOL && cls_has(scls, '\n')) continue;
        if (st->k == N_CTX && !ctx_holds_before_nonstart(st, scls)) continue;

        /* Every other kind is an epsilon or an assertion: it advances the
         * walk without consuming a byte. Assertions are passed AS THOUGH THEY
         * HELD, which is the sound direction here — it can only widen the set
         * of classes the check inspects. */
        if (st->t1 >= 0 && !seen[st->t1]) { seen[st->t1] = 1; stack[top++] = st->t1; }
        if (st->k == N_SPLIT && st->t2 >= 0 && !seen[st->t2]) {
            seen[st->t2] = 1; stack[top++] = st->t2;
        }
    }
}

/* Wraps `nfa` with the lowest-priority start self-loop (a SPLIT preferring the
 * pattern over an any-byte loop back to itself), so an unanchored search is
 * one machine rather than a re-attempt per position; adds the encoding's own
 * start-class gate (N_CSTART) in front of the loop when
 * pcrec_startgate_node_needed
 * says the pattern can start mid-character, or checks that omitting it is
 * sound otherwise. nfa->start moves to the new wrapper; nfa->anch_start
 * deliberately does not (prefix_k.c needs the pattern's own original start). */
void pcrec_nfa_wrap_unanchored(Ctx *cx, Nfa *nfa, PcrecWrapGate wgate)
{
    /* [CHECKERS] U2e the gate (`wgate`) is the caller's input: NONE reads no
     * encoding, so no gate is built and no omission is checked */
    const PcrecEnc *e = wgate == PCREC_WRAP_GATE_NONE
                        ? NULL : pcrec_enc_by_id(cx->opt->encoding);
    NB b = { cx, nfa, false, 0, false, NULL, 0, nfa->lower.island, nfa->optional };
    int sp = nst(&b, N_SPLIT);
    int any;
    if (nfa->lower.island) {
        /* [UCP] U3 an island machine's loop steps one CHARACTER — an ASCII
         * byte, a whole non-ASCII character or one ill-formed byte (⊥) — so
         * its threads start at the positions the island segments the subject
         * into (ucp_design.md §3.5: forward and backward segment alike). */
        any = nst(&b, N_WCHAR);
        memset(nfa->st[any].cls, 0xff, 16);
        nfa->st[any].wiv = &island_non_ascii;
        nfa->st[any].wn  = 1;
        nfa->st[any].bot = 1;
    } else {
        any = nst(&b, N_CLASS);
        memset(nfa->st[any].cls, 0xff, 32);   /* every byte, including \n */
    }
    nfa->st[sp].t1 = nfa->start;
    nfa->st[sp].t2 = any;
    nfa->st[any].t1 = sp;

    if (e && e->start_cls && !pcrec_startgate_node_needed(cx))
        cstart_check_omission(cx, nfa, e->start_cls);

    if (e && e->start_cls && pcrec_startgate_node_needed(cx)) {
        /* The loop's own split, and the gate in front of its pattern branch.
         * `sp` above keeps naming the caller's ungated entry and stays
         * `nfa->start`; the self-loop is re-pointed at `sp1`. */
        int gate = nst(&b, N_CSTART);
        int sp1  = nst(&b, N_SPLIT);
        memcpy(nfa->st[gate].cls, e->start_cls, 32);
        nfa->st[gate].t1 = nfa->start;   /* still the pattern's own start */
        nfa->st[sp1].t1  = gate;
        nfa->st[sp1].t2  = any;
        nfa->st[any].t1  = sp1;
    }

    nfa->start = sp;
    /* [OPT-K] `anch_start` deliberately does NOT move: it keeps naming the
     * pattern's own first state, which is what the offset-k prefix walk
     * (src/opt/prefix_k.c) needs and what `start` stops being here. */
}

/* `pcrec_nfa_has_start_anchor` (internal.h), and why the scan choice
 * (src/opt/scan_choice.c) asks it.
 *
 * `^` in the REVERSE machine would need a position-dependent bot-variant
 * (checked at pp == 0), which the DFA does not build; `$` only needs the
 * eolvar the construction already computes. So ENG_UNANCH accepts EOL-only
 * patterns and `^` patterns stay on ENG_ATTEMPT (M2.7).
 *
 * [M6.2 wave C] `(?m)^` JOINS THE BOT FAMILY, and it needs the same routing
 * for MORE reason, not less (assertions_design.md §3.7): plain `^`'s reverse
 * problem is the missing position-dependent variant, and `(?m)^` needs that
 * variant AND a byte-selected view on top of it. So this predicate becomes
 * "contains any BOT-family node" — the extension §3.7 asks for, and the
 * reason the reverse machine never has to evaluate a `(?m)^`. Since
 * [DD-11.5] both nodes are N_CTX rows reading "no previous character" (P2c
 * `(?m)^`, P2d `^`), and the predicate says so from the row's bits.
 *
 * `(?m)$` does NOT join: its truth at `pp` is a fact about `s[pp]`, the byte
 * the reverse walk has already consumed, which the state identity carries
 * (§3.5's mechanism mirrored). It stays on ENG_UNANCH.
 *
 * [M6.2 wave D] `\G` JOINS TOO, and the argument is `^`'s word for word with
 * `startpos` in place of 0 (assertions_design.md §4.2): `\G` is a START-STATE
 * property — true only at the first position of the one attempt whose
 * `start == startpos` — and ENG_ATTEMPT is the engine that HAS attempts. On
 * ENG_UNANCH there is a single wrapped scan with a self-loop and no notion of
 * where an individual candidate match began, so there is nothing for the bit
 * to be a property OF. That the reverse machine then never evaluates N_GSTART
 * is the same free consequence `(?m)^` gets here.
 *
 * This is NOT a `^` alias and the routing is the only thing they share:
 * `\Gfoo` at `startpos == 3` matches at 3 where `^foo` cannot, which is why
 * §4.1's `start_max` is a THIRD value rather than the existing `0`. */
bool pcrec_nfa_has_start_anchor(const Nfa *nfa)
{
    for (int i = 0; i < nfa->n; i++)
        /* [DD-11.5] a context row that reads "no previous character"
         * (`^`/`\A`'s SUBJECT_START, `(?m)^`'s MLINE_BOL) is a BOT-family
         * node for this file's reason: the reverse machine would need it
         * at its termination boundary. The per-node test is the one the
         * AST's start-anchor walk shares (`pcrec_bot_node`). */
        if (pcrec_bot_node(nfa->st[i].k == N_GSTART, nfa->st[i].k == N_CTX,
                           nfa->st[i].ctxfn))
            return true;
    return false;
}

/* `pcrec_nfa_has_gstart` (internal.h). */
bool pcrec_nfa_has_gstart(const Nfa *nfa)
{
    for (int i = 0; i < nfa->n; i++)
        if (nfa->st[i].k == N_GSTART) return true;
    return false;
}

/* `pcrec_nfa_side_reach` (internal.h): every checker's machine is built
 * (the build site's `checker_build`) before a reader asks. */
int pcrec_nfa_side_reach(const Nfa *nfa, ChkSide side)
{
    int w = 0;
    for (int c = 0; c < nfa->nchk; c++) {
        if ((ChkSide)nfa->chks[c].side != side) continue;
        const int r = nfa->chks[c].m->reach;
        if (r < 0) return -1;
        if (r > w) w = r;
    }
    return w;
}

