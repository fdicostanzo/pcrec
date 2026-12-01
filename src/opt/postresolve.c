/* postresolve.c — [DD-14.LB] THE POST-RESOLUTION CHECKS: the rules that must
 * refuse a pattern AT A PATTERN OFFSET and cannot be decided until the call
 * graph exists.
 *
 * Design: docs/design/subroutines_design.md §3.4(d) and its 2026-08-24
 * amendment (the timing gap and this pass); docs/design/lookaround_design.md
 * §2.5 (the one rule this pass carries today).
 *
 * ================================================================
 * THE GAP THIS PASS EXISTS FOR, AND WHY IT IS A SHAPE AND NOT A CASE
 * ================================================================
 *
 * Two facts about this compiler collide, and neither is going to move:
 *
 *   A MODULE'S PARSE HOOK IS THE ONLY PLACE THAT HOLDS A PATTERN OFFSET.
 *   `Ast` carries no position of any kind — PARSE-1 says so and
 *   `AltInfo.last_bar` exists because of it — so a refusal raised anywhere
 *   downstream has nothing but offset 0 to point at, which for a caller is
 *   worse than no offset: it names a byte that is not the problem.
 *
 *   THE CALL GRAPH DOES NOT EXIST UNTIL AFTER PARSE, and cannot. `.body` is
 *   bound over the FINAL tree, after every rewriting pass, because it is a
 *   cache of "which subtree is that group's, in the tree the emitter will
 *   walk" (src/opt/callgraph.c's header, and wave A2's finding at 513de65). A
 *   forward call's target has not even been PARSED when the hook runs.
 *
 * So any rule whose answer depends on a callee is decided at a moment when it
 * cannot be raised, and raised at a moment when it cannot be decided. THE
 * RESOLUTION IS THREE MOVES, and they are the same three every time: the hook
 * RECORDS (the offset, on the node, in the module's own `u.*` payload), the
 * graph is BUILT, and this pass RE-ASKS the module's rule and refuses at the
 * recorded offset. That is why this file is a pass with a customer list and
 * not a call to one module's function: the shape recurs (§6.3's splice
 * eligibility, a variable-length lookbehind follow-on, the next module that
 * meets a call), and a second occurrence must extend a list rather than
 * invent a second post-graph timing.
 *
 * WHAT EACH SIDE OWNS. This file owns the WALK and the ORDER and knows nothing
 * about lookbehind widths; module `lookaround` owns the RULE and its three
 * refusal sentences and knows nothing about the call graph. Inlining the rule
 * here would be a SECOND derivation of "is this branch fixed-width" for the
 * hook's own to disagree with — which is the failure `Ast.u.look.widths` is
 * stored to prevent, one level down.
 *
 * ================================================================
 * ORDER IS PART OF THE CONTRACT
 * ================================================================
 *
 * The recorded constructs are visited in ASCENDING PATTERN OFFSET, so a
 * pattern with two offending lookbehinds refuses at the FIRST — which is what
 * the parse hook would have done, and what every other diagnostic in this
 * compiler does. The walk order is NOT that order and is not close to it: a
 * flat concatenation is LEFT-NESTED, so a spine walk reaches the RIGHTMOST
 * element first and would report the LAST offending construct in the pattern.
 * Sorting is two lines and the alternative is a diagnostic whose choice of
 * offset is an artifact of the tree shape.
 *
 * ================================================================
 * WHAT MAKES A SKIPPED PASS LOUD
 * ================================================================
 *
 * A recorded lookbehind that this pass never resolves reaches `vm_look_behind`
 * with `u.look.widths == NULL`, which that function already `pcrec_ctx_fail`s on by
 * name. So deleting this pass is an INTERNAL ERROR on the first call-bearing
 * lookbehind rather than a NULL dereference or, worse, a compile that emits a
 * back-step of width zero. Sabotage row S-LB1 is that experiment. */

#include "core/internal.h"

/* ---- the final-tree walk ------------------------------------------------
 *
 * Runs through `pcrec_ast_visit` (core/internal.h) — the generic pre-order
 * walk this file's own `pr_walk` and callgraph.c's `cg_walk` used to
 * duplicate byte for byte, merged at [L1-X2] (2026-09-17 code review): both
 * followed identical edges. `revdet.c`/`possessify.c`/`select_engine.c`/
 * `altcls.c` each still carry their OWN descent, because what varies
 * between THEM is precisely which edges they follow and what they thread
 * (rebuild, thread FOLLOW, reverse) — that is the house style this pair was
 * not an instance of.
 *
 * IT DOES NOT FOLLOW `u.call.body`, and here that is load-bearing twice
 * over. Following it is design §4.4's non-terminating compile (`(a(?1))`
 * hangs the COMPILER); and it is also redundant, because a lookbehind
 * written inside a called group is visited at its own LEXICAL position by
 * this same walk, and its width table is a property of the node rather
 * than of the path that reached it. Descending the edge would visit some
 * nodes twice and never terminate on the recursive ones. */

/* ---- customer 1: module `lookaround`'s §2.5 width rule ------------------- */

typedef struct { int n; Ast **at; } PrPend;

/* pcrec_ast_visit callback: counts nodes whose lookaround width is still
 * deferred (pcrec_lookaround_width_pending). */
static void pr_count(void *ud, const Ast *a)
{
    PrPend *p = ud;
    if (pcrec_lookaround_width_pending(a)) p->n++;
}

/* Collected in ASCENDING `u.look.at` by insertion — see the file header on
 * order. The array is at most the pattern's lookaround count, so the quadratic
 * insert is bounded by a term the parser already bounds and needs no cap of
 * its own; a pattern with enough lookbehinds for it to matter has already paid
 * far more for its parse. */
static void pr_collect(void *ud, const Ast *a)
{
    PrPend *p = ud;
    if (!pcrec_lookaround_width_pending(a)) return;
    Ast *n = (Ast *)a;          /* the tree is this compile's own arena */
    int i = p->n++;
    while (i > 0 && p->at[i - 1]->u.look.at > n->u.look.at) {
        p->at[i] = p->at[i - 1];
        i--;
    }
    p->at[i] = n;
}

/* ------------------------------------------------------------------------- */

/* Resolves every deferred lookaround width fixup: a free
 * count-then-early-return for a call-free pattern (nothing is recorded,
 * nothing is touched), then a second walk collecting the pending nodes in
 * ascending u.look.at order and calling pcrec_lookaround_fix_widths on each.
 * Asserts the two walks agree on the count (they visit the same tree with the
 * same predicate; disagreement would mean a lookbehind reaches the emitter
 * unresolved). */
void pcrec_postresolve(Ctx *cx, Ast *root)
{
    /* ONE COUNTING WALK FIRST, and the early return is what makes this pass
     * free for every pattern that records nothing — which is every call-free
     * pattern in the corpus, since a lookbehind is only ever recorded when its
     * body carries an `A_CALL`. Nothing here allocates or touches a node
     * before that return, so a pattern compiled before this pass existed is
     * compiled byte-identically after it. */
    PrPend p = { 0, NULL };
    pcrec_ast_visit(root, pr_count, &p);
    if (p.n == 0) return;

    const int want = p.n;
    p.at = pcrec_arena_alloc(&cx->arena, (size_t)want * sizeof *p.at);
    p.n = 0;
    pcrec_ast_visit(root, pr_collect, &p);
    if (p.n != want)
        /* UNREACHABLE: the two walks visit the same tree with the same
         * predicate. Loud rather than silent because the only way here is a
         * walk that is not deterministic over one tree, and the consequence of
         * shrugging would be a recorded lookbehind reaching the emitter
         * unresolved. */
        pcrec_ctx_fail(cx, 0, "internal error: the post-resolution walk found %d "
                        "deferred checks and then collected %d", want, p.n);

    /* [VLOOKBEHIND] stage 2: ONE judge for the pass — the tree numbered
     * once and the CLEAN mark shared by every lookbehind (vlookbehind.md
     * §6.2.2) — and a lookbehind an earlier walk already judged (met on the
     * way) is a no-op in `pcrec_lookaround_fix_widths`. */
    struct LbJudge *j = pcrec_lookaround_judge_begin(cx, root, pcrec_group_table(cx));
    for (int i = 0; i < want; i++)
        pcrec_lookaround_fix_widths(cx, j, p.at[i]);
}
