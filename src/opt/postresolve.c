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
 * WHAT EACH SIDE OWNS. This file owns the TIMING: the one moment after the
 * group table exists. Module `lookaround` owns everything else of its rule:
 * the collection of the pending lookbehinds, their ORDER, the judging walk
 * (which reads the group table `pcrec_callgraph_build` builds) and the
 * refusal sentences, in ONE pending driver its parse hook calls too
 * ([VLOOKBEHIND] stage 2, r146 STRUCTURE-6). Inlining any of it here would
 * be a SECOND derivation of the rule for the hook's own to disagree with —
 * which is the failure `Ast.u.look.widths` is stored to prevent, one level
 * down.
 *
 * ================================================================
 * ORDER IS PART OF THE CONTRACT
 * ================================================================
 *
 * The recorded constructs are judged in ASCENDING PATTERN OFFSET, so a
 * pattern with two offending lookbehinds refuses at the FIRST — which is what
 * the parse hook would have done, and what every other diagnostic in this
 * compiler does; a lookbehind the walk of an earlier one MEETS is judged
 * there, inside that ascending step (vlookbehind.md §6.2.2). The visit order
 * is NOT that order and is not close to it: a flat concatenation is
 * LEFT-NESTED, so a spine visit reaches the RIGHTMOST element first and would
 * report the LAST offending construct in the pattern. The driver sorts once.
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

/* ---- the final-tree visit -----------------------------------------------
 *
 * The driver collects through `pcrec_ast_visit` (core/internal.h), the
 * generic pre-order walk. IT DOES NOT FOLLOW `u.call.body`, and here that is
 * load-bearing twice over. Following it is design §4.4's non-terminating
 * compile (`(a(?1))` hangs the COMPILER); and it is also redundant, because a
 * lookbehind written inside a called group is visited at its own LEXICAL
 * position, and its width table is a property of the node rather than of the
 * path that reached it. */

/* ---- customer 1: module `lookaround`'s width rule -------------------------
 *
 * [VLOOKBEHIND] stage 2 (r146 COMPLEXITY-6 + STRUCTURE-6): the collection,
 * the ascending ORDER and the judging all live in module `lookaround`'s ONE
 * pending driver (`pcrec_lookaround_judge_pending`, src/parse/
 * mod_lookaround.c), which the parse hook calls too: this pass is the TIMING,
 * the driver is the procedure. It sorts once (O(L log L)); the insertion
 * sort that stood here was quadratic, because the visit reaches a flat
 * spine's elements right to left. */

/* Resolves every deferred lookbehind of the final tree, ascending
 * `u.look.at`, with the group table `pcrec_callgraph_build` built, or
 * refuses at the first. NOTHING IS ALLOCATED OR TOUCHED for a pattern that
 * recorded nothing (the driver's one visit finds no pending node and
 * returns), so such a pattern compiles byte-identically to one compiled
 * before this pass existed. Since stage 2 a lookbehind is recorded when its
 * body holds a call OR a backreference (or when it is nested in such a one),
 * so `(a)(?<=\1)x` is judged here although it is call-free. */
void pcrec_postresolve(Ctx *cx, Ast *root)
{
    pcrec_lookaround_judge_pending(cx, root);
}
