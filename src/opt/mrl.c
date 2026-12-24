/* [M4.6d] MINIMUM-REMAINING-LENGTH (MRL) pruning: the width analysis.
 *
 * THREE WALKS LIVE HERE, in two units. `pcrec_minw` is [M4.6d]'s BYTE
 * minimum and is what this header describes. `cwmin_walk`/`cwmax_walk`
 * (further down) are the CHARACTER pair: the global entry
 * `pcrec_cwmax` (the call graph's published `cwmax`,
 * src/facts/endwin.c, startanch.c) and [VLOOKBEHIND] stage 2's lookbehind
 * entries `pcrec_lbw_lo`/`_hi`/`_hs`, which the width rule and the group
 * table read — same exhaustive-switch obligation, and for `cwmax` the
 * OPPOSITE sound direction; read each one's own header before touching an
 * arm. (`pcrec_cwmax` was born `pcrec_maxw`, documented as bytes, at [M6.6.2]
 * wave A; [M5.0] stage 2 re-aimed it into characters — utf8_design.md
 * §5.6.2 — after a grep found its only consumer then was the rule that
 * needed characters all along. Two units under `byte` are one number, which
 * is why nothing observable moved at the re-aim.)
 * A FOURTH joined at [PATFACTS] 3.5: `pcrec_nullable`, the one node-
 * nullability function (born `vm_nullable` in src/gen/emit_vm.c), beside
 * `pcrec_minw` because `minw == 0` is the same question asked through widths
 * (patfacts design §4.3). They agree on EVERY kind: K69 was the `A_CALL` arm,
 * where they read two different call-graph fixpoints until the nullability
 * one was re-derived from `minw`'s (src/opt/callgraph.c).
 *
 * WHY TWO UNITS ARE TWO FUNCTIONS AND NOT A PARAMETER (§5.6.5): an exhaustive
 * switch per analysis is the alarm that fires when a node kind is added, and
 * a unit parameter threaded through every arm makes each arm answer two
 * questions where today it answers one. `minw` (bytes) serves the MRL prune,
 * whose emitter walks the LOWERED tree — where a multi-byte character is an
 * `A_CAT` of byte classes and the constant-1 class arm is EXACT per byte
 * class, so the prune bound counts real encoded bytes with no arm changing.
 * The character pair serves the lookbehind width rule, asked of the
 * UN-lowered tree — where a class is one CHARACTER by definition.
 * [VLOOKBEHIND] stage 2's walk MODE (`WMode`: the group table, the value a
 * match-time length counts, the clamped arithmetic) is not a unit either,
 * and does not break this rule: every arm still answers one question, the
 * width in characters; the table changes only what an edge (`A_BREF`,
 * `A_CALL`) reads, `any` only what a match-time length counts, and the
 * arithmetic only where a finite value saturates (at U - 1,
 * distinguishable from unbounded, or at U).
 *
 * docs/design/backtracking_vm/k23_impl/k23_design.md §4.3, adopted by D51 ruling 1 as K23's
 * fix of record. `pcrec_minw(a)` is the least number of subject bytes any
 * match of `a` can consume. The EMITTER threads it as an accumulator down its
 * own walk (src/gen/emit_vm.c, `Vm.fmin`), so this file owes only the
 * per-node arithmetic; where the numbers are USED, and the lattice rule that
 * makes a clamp sound at stride > 1, live at the emission sites.
 *
 * WHY IT IS A SEPARATE FILE and not four lines inside the emitter: it is an
 * ANALYSIS over the AST, in the same class as possessify.c's and revdet.c's,
 * and it has the same property those two have — an error here is silent. A
 * `minw` that OVER-estimates deletes real matches, and it does so with no
 * compile error, no warning and no failing test unless the corpus happens to
 * contain the shape. It is therefore worth its own file, its own exhaustive
 * switch, and its own test corpus.
 *
 * THE SWITCH IS EXHAUSTIVE WITH NO DEFAULT ARM, and that is a design
 * obligation rather than a style preference (§4.2's failure mode 1, sharpened
 * by R26 V7). A node kind added after this file is written must be a COMPILE
 * ERROR here, not a silent inheritance of whatever a default arm returned.
 * Under -Wswitch (which `make strict` promotes to an error) a new AKind
 * member makes this function fail to build, which is exactly the alarm the
 * analysis cannot otherwise raise.
 *
 * EVERY CONSERVATIVE CASE UNDER-ESTIMATES, which is the safe direction: a
 * bound below the truth prunes less and can never delete a live position.
 *   - `A_CLASS` is 1 byte in BOTH encodings. Exact for ascii, deliberately
 *     LOOSE for utf8, where a class holding only non-ASCII code points really
 *     needs 2 or more (§9.5 keeps the tightening as an unbuilt option).
 *   - the zero-width nodes contribute 0.
 *   - an unbounded `A_REP` contributes `rmin * minw(body)` like any other.
 * Lookaround, backreferences and `(*ATOMIC)` have no producers today; when
 * they gain one, each contributes 0 here until someone measures otherwise,
 * and the exhaustive switch is what forces that decision to be made.
 *
 * [M6.6.2] THAT SENTENCE HAS NOW BEEN CASHED FOR ALL THREE, and it was right
 * about each — but only `A_ATOMIC` inherited its 0 unexamined. `A_BREF` got a
 * measured argument at [M6.5.2] (0 is EXACT, because a group can publish an
 * empty capture) and `A_LOOK` got one at [M6.6.2] (0 for a LOOKAHEAD because
 * it consumes nothing, and 0 for a LOOKBEHIND because its bytes are behind
 * the cursor and this file counts bytes still to be consumed). The value the
 * placeholder predicted and the value the check produced agree in every case;
 * what changed is that they are now claims rather than defaults.
 */

#include <limits.h>
#include <string.h>

#include "core/internal.h"

/* The saturation ceiling. `A_REP` multiplies, and a tower of bounded repeats
 * multiplies repeatedly, so an unsaturated `long long` can overflow — and a
 * WRAPPED product is not merely wrong, it is wrong in the UNSOUND direction
 * whenever it lands on a small positive value that still over-estimates some
 * program point. Saturating instead pins the error to the safe side twice
 * over: the saturated value is BELOW the true minimum (an under-estimate),
 * and it is so far above any addressable subject that the clamp it feeds is
 * simply "this position is doomed", which at 2^40 bytes of remaining subject
 * it certainly is.
 *
 * It is not reachable from anything pcrec compiles today — PCREC_MAX_REP_COUNT
 * bounds one quantifier and the nesting depth bounds the tower — which is
 * precisely why it is written down rather than argued away: the arithmetic
 * must be correct at the boundary nobody is watching.
 *
 * The value itself is PCREC_MINW_MAX in core/internal.h, shared with the
 * emitter's follow-min accumulator: two ceilings would let a long enough
 * concatenation of saturated subtrees overflow past the one that exists to
 * prevent exactly that. */
#define MRL_MINW_MAX PCREC_MINW_MAX

/* [PATFACTS] step 3.6 (R3, docs/design/patfacts/inventory.md, lane pf36):
 * THE SHARED SATURATING-ARITHMETIC PRIMITIVE. Until this row, this file's
 * `pcrec_mrl_sat_add`/`pcrec_mrl_sat_mul` and src/opt/callgraph.c's
 * `pcrec_cg_sat_add`/`pcrec_cg_sat_mul` were the SAME four-line algorithm
 * typed twice -- R3's own finding, and the ceiling is a PARAMETER here
 * (not a macro each file redefined) because `MRL_MINW_MAX` and callgraph.c's
 * retired `CG_EXP_INF` were already the same VALUE by construction (both
 * `PCREC_MINW_MAX`, `(1LL << 40)`) -- two names for one number.
 *
 * callgraph.c's own `pcrec_cg_sat_add`/`pcrec_cg_sat_mul` carried an extra
 * leading guard (`a >= cap || b >= cap`) that tests/core/sat_arith_check.c's
 * own CHECK 1 proves REDUNDANT on the non-negative domain every real call
 * site uses (a >= 0, b >= 0: a >= cap implies a + b >= a >= cap, so the
 * plain add-then-clamp form saturates identically) -- dropped here rather
 * than carried forward as a second spelling.
 *
 * src/gen/emit_vm.c's `pcrec_vm_fadd`/`pcrec_vm_fmul` are a THIRD,
 * independent copy of this same algorithm (the code review's lens 1 X3,
 * docs/dev/reviews/2026-09-17-code-review.md) -- scoped OUT of this
 * unification, since design.md's step 3.6 row names mrl.c/callgraph.c only
 * and emit_vm.c sits in a higher layer (gen) than this file (opt).
 * tests/core/sat_arith_check.c's cross-family check now compares THIS
 * primitive (mrl.c + callgraph.c's shared caller) against
 * `pcrec_vm_fadd`/`pcrec_vm_fmul`, so the agreement property the check
 * exists for is unweakened by the merge -- two independent implementations
 * survive where three did. */
long long pcrec_sat_add(long long a, long long b, long long cap)
{
    long long r = a + b;
    return r > cap ? cap : r;
}

/* Saturating multiply at `cap`: 0 for a non-positive operand, `cap` on
 * overflow -- pcrec_sat_add's own multiply sibling. */
long long pcrec_sat_mul(long long a, long long b, long long cap)
{
    if (a <= 0 || b <= 0) return 0;
    if (a > cap / b) return cap;
    return a * b;
}

/* THE C-STACK DEPTH IS Θ(pattern depth), which is the rule K18 actually
 * teaches (k23_design.md §4.3's first bullet, corrected against this note's
 * own refuted prediction 2). `clo_visit` was not a problem because it
 * recursed; it was a problem because it recursed Θ(d²). Three shapes here are
 * NOT bounded by paren depth and are therefore walked ITERATIVELY, for
 * src/ir/nfa.c's R-2 reason: the left-leaning `A_CAT` and `A_ALT` spines and
 * an `A_CAP` chain are all as long as the pattern, not as deep as its nesting
 * (the `A_ALT` spine was the one missed until [DD-10]). What remains
 * recursive — a spine element's right child, the spine's head, an A_REP's
 * body — descends one paren level per frame. */
long long pcrec_minw(const Ast *a)
{
    long long acc = 0;

    for (;;) {
        switch (a->k) {
        case A_CLASS:
            return pcrec_sat_add(acc, 1, MRL_MINW_MAX);
        case A_EMPTY:
        case A_EOL:
        /* [M6.2 wave B] `\b`/`\B` consume no byte, exactly as every other
         * assertion here does. The word-boundary pair reads the bytes AROUND
         * the position, which is not the same thing as consuming one, and a
         * minw of 1 would be an OVER-estimate -- this file's unsound
         * direction. */
        case A_CTX:
        /* [M6.5.2] A BACKREFERENCE CONTRIBUTES 0, and this file said so
         * before the kind existed: "Lookaround, backreferences and
         * (*ATOMIC) have no producers today; when they gain one, each
         * contributes 0 here until someone measures otherwise."
         *
         * IT IS EXACT RATHER THAN CONSERVATIVE, which is worth stating because
         * the other members of this arm are exact for a different reason. They
         * consume nothing ever; a backreference consumes `ref_end - ref_start`
         * bytes, a MATCH-TIME quantity with no compile-time lower bound above
         * zero — a group can publish an EMPTY capture (`^(x?)y\1z$` on "yz" is
         * (0,2) with group 1 = (0,0)), so 0 is genuinely attainable. Any
         * positive value here would be an OVER-estimate, this file's unsound
         * direction, and would prune positions where the match really is.
         *
         * The same fact is why `pcrec_nullable` must answer TRUE for this kind
         * (below): the two are one property read by two passes. */
        case A_BREF:
        case A_VAR:
        case A_CALLOUT:
        /* [M6.2 wave D] `\G` consumes nothing either — it compares the
         * position against `startpos` and reads no byte at all. */
        case A_GSTART:
        /* [M6.2 wave E] `\K` consumes nothing either — it writes a position,
         * it does not read or advance one. Its minimum width is 0 in the
         * strongest sense available to this file: `\K` is an epsilon in the
         * NFA (src/ir/nfa.c), so `pcrec_minw` of a pattern with one is the
         * same number as `pcrec_minw` of the pattern without it, which is
         * what makes the prune bound this file computes indifferent to it. */
        case A_KRESET:
        /* [M6.6.2] A LOOKAROUND CONTRIBUTES 0, AND IT IS 0 BECAUSE IT WAS
         * CHECKED — not because this file's header inherited it (design
         * §3.1(d)). The header's original sentence ("Lookaround,
         * backreferences and `(*ATOMIC)` have no producers today; when they
         * gain one, each contributes 0 here until someone measures otherwise")
         * was a placeholder written before any producer existed. Checked:
         *
         *   - for a LOOKAHEAD it is right because the construct inspects bytes
         *     AHEAD of the cursor and consumes none, so it adds nothing to the
         *     minimum number of bytes still to be consumed;
         *   - for a LOOKBEHIND it is right too, and for a reason the first
         *     reading gets backwards: those bytes are BEHIND the cursor, and
         *     this analysis counts bytes still to be CONSUMED. A lookbehind of
         *     width 3 does not require three more bytes of subject; it
         *     requires three bytes already passed.
         *
         * The VALUE does not change and the CLAIM'S STATUS does, which is the
         * whole content of this comment. The body is NOT descended into for
         * the same reason: whatever the body needs, the OUTER match does not
         * consume it. */
        case A_LOOK:
            return acc;
        /* [DD-14 wave B+C] A SUBROUTINE CALL CONTRIBUTES ITS CALLEE'S OWN
         * MINIMUM, READ OFF THE NODE — the one arm in this file whose answer
         * is not derivable from the subtree in front of it.
         *
         * IT IS A FIXPOINT AND NOT A RECURSION (subroutines_design.md §4.4b):
         * Kleene iteration from INFINITY DOWNWARD over the call graph, run
         * once by `pcrec_callgraph_build` (src/opt/callgraph.c) and cached in
         * `u.call.minw`. THIS FUNCTION'S SIGNATURE CANNOT EXPRESS THAT and
         * that is why the value is on the node rather than in a memo: a bare
         * `const Ast *` walker with no context, no memo and no visited set
         * would recurse for ever on `(a(?1))` if it followed `.body`, and the
         * only other way to reach a memo from here is a file-static, i.e. a
         * mutable global that [TS-3]'s concurrent-compile test exists to
         * forbid. See `u.call.minw`'s own comment in core/internal.h.
         *
         * `minw == PCREC_MINW_MAX` MEANS THE CALLEE MATCHES NOTHING, and that
         * is a LEGAL COMPILE rather than an error: `^(a(?1)b)$` compiles on
         * 10.46 and matches nothing at any length (design §12 P-12, measured
         * on seven subjects). Read through this arm it makes the enclosing
         * pattern's `minw` infinite too, which the MRL prune reads as "no
         * position can match" — so pcrec answers NOMATCH in constant time
         * where 10.46 spends its own guard finding out. The pair that pins
         * both directions is `tests/recursion/mrl.rxt`: infinity must be
         * REACHABLE and must not be reached by an APPROXIMATION (the
         * withdrawn "minimum over the non-recursive branches" gloss answers
         * infinity for `^(?(DEFINE)(?<g>(?&h)b)(?<h>x|(?&g)))(?&g)$`, which
         * MATCHES "xb", and would lose every row of it).
         *
         * THE ARENA'S ZERO IS THE SOUND VALUE, which is what makes reading an
         * un-run fixpoint safe: this file's direction is UNDER-estimating (a
         * bound below the truth prunes less and can never delete a live
         * position), and `pcrec_minw` is legitimately called from
         * `src/opt/possessify.c` before the graph exists. */
        case A_CALL:
            return pcrec_sat_add(acc, a->u.call.minw, MRL_MINW_MAX);
        case A_CAT:
            acc = pcrec_sat_add(acc, pcrec_minw(a->r), MRL_MINW_MAX);
            a = a->l;
            continue;
        case A_CAP:
            a = a->l;
            continue;
        /* [CLS-TREE] S3: its byte child, the lowered alternation that sat in
         * this slot before the kind existed, so the answer is unchanged. */
        case A_WCLASS:
            a = a->l;
            continue;
        /* [M6.4.2] `minw(A_ATOMIC(X)) == minw(X)`, and this is one of the two
         * arms in the whole tree where an atomic group is transparent WITHOUT
         * a caveat. The cut removes MATCHES, never BYTES: every string the
         * group can match is one the body can match, so a lower bound on the
         * body is a lower bound on the group — exact in this file's SOUND
         * direction (under-estimating prunes less; over-estimating deletes
         * real matches silently). It is `A_CAP`'s arm for `A_CAP`'s reason. */
        case A_BOOL: case A_ATOMIC:
            a = a->l;
            continue;
        case A_ALT: {
            /* The left-nested spine, iteratively ([DD-10]: one frame per
             * branch overflowed an 8 MB stack at 200,000 branches). */
            long long m = LLONG_MAX;
            PCREC_SPINE_EACH(b, a, A_ALT) {
                long long r = pcrec_minw(b);
                if (r < m) m = r;
            }
            return pcrec_sat_add(acc, m, MRL_MINW_MAX);
        }
        case A_REP:
            /* `rmax == -1` (unbounded) is not special: the MINIMUM is rmin
             * copies whether or not there is a maximum. */
            return pcrec_sat_add(acc, pcrec_sat_mul(a->u.rep.rmin, pcrec_minw(a->l), MRL_MINW_MAX), MRL_MINW_MAX);
        }
        /* No default arm: see the header comment. Reaching here means a new
         * AKind was added and this switch was not extended, which -Wswitch
         * catches at build time; the trap is for a build that suppressed it. */
        return 0;
    }
}

/* True iff the empty string is in `a`'s language: THE node-nullability
 * function ([PATFACTS] step 3.5, design §4.3 — R4's one definition), a pure
 * function with no memo, asked of any subtree.
 *
 * Born `vm_nullable`, `static` in src/gen/emit_vm.c, where it decides whether
 * a quantifier gets its empty-iteration guard (§3.3: a quantifier whose body
 * can match the empty string must not loop forever) and is read by
 * `vm_lifts`, `vm_cost`, `vm_count_slots` and the call-target fixpoint.
 * Moved here verbatim beside `pcrec_minw`, the other node-grain width
 * question, so there is one exported answer to "can this match empty".
 *
 * READS ONE THING THAT IS NOT THE SUBTREE: `u.call.nonnullable`, published
 * by `pcrec_callgraph_build` before the E1 seal. Until it runs, the arena
 * zero reads NULLABLE — the safe direction for every guard.
 * `pcrec_minw(a) == 0` is the same question through the width recurrence and
 * agrees on every kind, `A_CALL` included since K69 (the published field is
 * `minw != 0`), so the E1 `nullable` fact composes THIS function at the root
 * (src/facts/widths.c). */
/* THE ONE NULLABILITY WALK, asked two ways. `before_high` false is
 * `pcrec_nullable`. True is [K237]'s question: can the empty string be matched
 * at a position whose NEXT byte is not ASCII? A position inside a character of
 * a multi-byte encoding is such a position, so a pattern that answers false
 * cannot match empty there and needs no character-boundary gate. Only two
 * leaves differ: `$`/`\Z` hold only at the end or before a final newline, and
 * a context assertion holds there only if its truth function passes a next
 * character outside its set for some previous one (a set with a non-ASCII
 * member is not asked: true). Every other arm over-reports, which costs a
 * gate and never a match. The set-member shortcut has no artifact witness:
 * only the facts listing under `byte` moves without it (r328 F9). */
static bool nullable_walk(const Ast *a, bool before_high)
{
    /* A_CAT and A_ALT spines are walked ITERATIVELY, not recursed on. That is
     * R1's R-2 hardening and D10/DD-10's rule, and this function violated it
     * until a 20,000-character literal SEGFAULTED pcrec at the default 8 MB
     * stack (`(aaa...)`, no special flag — measured, and the threshold tracks
     * `ulimit -s`, which is what identifies it as stack exhaustion rather than
     * anything subtler). src/ir/nfa.c's compile_ast flattens for exactly this
     * reason and says so; three functions in src/gen/emit_vm.c did not, and
     * this was one of them. The recursion that REMAINS is on a spine node's RIGHT
     * child, whose own depth is bounded by the parser's group-nesting cap. */
    for (;;) {
        switch (a->k) {
        /* [CLS-TREE] S3: its byte child, the lowered alternation that sat in
         * this slot before the kind existed, so the answer is unchanged. */
        case A_WCLASS:
            a = a->l;
            continue;
        case A_CLASS: return false;
        case A_EMPTY: return true;
        case A_EOL: return !before_high;
        case A_CTX:
            if (!before_high) return true;
            for (int i = 0; i < a->u.ctx.n; i++)
                if (a->u.ctx.iv[i].hi >= 0x80) return true;
            for (unsigned p = 0; p < 3; p++)
                if (ctxfn_cell(a->u.ctx.fn, p, 0)) return true;
            return false;
        /* [M6.2 wave B] zero-width, hence nullable. [M6.2 wave D] `\G` too.
         * NULLABLE is about the BYTES a node can consume, not about whether
         * it can succeed — an assertion that fails still consumes nothing. */
        /* [M6.2 wave E] `\K` is nullable in the strongest sense in this
         * switch: it is not merely a test that consumes nothing, it is an
         * epsilon (src/ir/nfa.c). */
        case A_GSTART: case A_KRESET: return true;
        /* [M6.5.2] TRUE, and getting it wrong is a HANG rather than a wrong
         * answer. A referenced group can publish an EMPTY capture, and the
         * reference then consumes nothing: `^(x?)y\1z$` on "yz" is (0,2) with
         * group 1 = (0,0), and `^(a?)\1{3}$` matches "" at (0,0). Answering
         * false here would let a nullable quantifier body lose its
         * empty-iteration guard, and `(\1)*` would loop forever on a
         * zero-width iteration. Sabotage row S107, whose detector is the
         * harness's derived timeout rather than a wrong span. */
        case A_BREF: return true;
        case A_VAR:  return true;   /* [VAR] an EMPTY value matches nothing, so a variable is nullable exactly as a backreference to an empty group is */
        case A_CALLOUT: return true;   /* [INLINE-C] 1b a check is zero-width and a `consume` callee may return 0 */
        /* [M6.6.2] TRUE, AND GETTING IT WRONG IS A BUDGET BURN RATHER THAN A
         * WRONG SPAN — which makes it the arm most likely to be written by
         * reflex and least likely to be caught by a corpus reading answers.
         *
         * A lookaround consumes nothing on EVERY path, whatever its body is:
         * that is the construct's definition (keep the verdict, throw the
         * position away), and it is why the byte and character width analyses both
         * answer 0. `false` here would deny the empty-iteration guard to a
         * quantifier above one, and design §2.6 measured that quantified
         * lookaround SHIPS — all fourteen forms compile in both oracles, and
         * `^(?=a)*a$`, `^(?:(?=a))*a$`, `^(?:(?=a)|b)*a$`, `^(?:(?!x))*a$`
         * and `^(?:(?=(a)))*a$` all answer in 0.0000s and agree with python.
         * That is only true because the guard is there.
         *
         * WHAT THE FAILURE LOOKS LIKE, stated because "it hangs" is the
         * intuitive and wrong answer (design §9.3, R33 C2-14): every VM
         * artifact carries a step budget by default and `--fno-step-budget` is
         * the only opt-out, so the lost guard BURNS the budget and returns
         * PCREC_ERR_STEPS. A harness that only compares spans scores that as
         * an error rather than as a mismatch, which is what sabotage row
         * S-LA9's detector has to be written to notice.
         *
         * NOT TRANSPARENT, unlike A_ATOMIC below: this answer does not depend
         * on the body at all. A lookaround whose body consumes bytes still
         * consumes none itself. */
        case A_LOOK: return true;
        /* [DD-14] TRUE, AND IT IS A DELIBERATELY INCOMPLETE PLACEHOLDER — the
         * SOUND bottom of this predicate, not its answer. Read the whole
         * comment before touching it.
         *
         * THE TRUE ANSWER IS "nullable iff the callee is" (design §2.6/§4.4a
         * site 1), and it is a FIXPOINT over the SCC-condensed call graph,
         * memoised, with cycle bottom `false` iterated upward. THIS
         * SIGNATURE CANNOT EXPRESS IT: `pcrec_nullable` is a bare `const Ast *`
         * walker with no context and no visited set, so following
         * `u.call.body` would recurse for ever on `(a(?1))` and HANG THE
         * COMPILER (design §4.4). The fixpoint is `src/opt/callgraph.c`'s
         * (wave B+C) and this arm will read its memo.
         *
         * WHY `true` AND NOT THE FIXPOINT'S OWN BOTTOM. The cycle bottom
         * `false` is correct INSIDE the iteration, where a later round can
         * raise it; standing alone as a placeholder it is the UNSOUND
         * direction — `false` denies the empty-iteration guard to a
         * quantifier above a NULLABLE callee, and design §2.6 measured that
         * `(?(DEFINE)(?<g>a?))(?&g)*` on "aaa" is (0,3) and
         * `(?(DEFINE)(?<g>))(?&g)*` on "" is (0,0), i.e. both TERMINATE on
         * 10.46 only because something bounds the empty iteration. `true`
         * keeps the guard, which costs a slot and a test on a call that never
         * needed one and can never lose a match. `A_BREF`'s arm above takes
         * the same direction for the same reason.
         *
         * IT IS UNREACHABLE IN THIS WAVE — nothing produces an `A_CALL` — and
         * `vm_emit`'s own arm is a hard `pcrec_ctx_fail`, which is what makes
         * landing it incomplete safe rather than merely quiet. Wave B+C
         * replaces it in the same edit that builds the graph.
         *
         * DESIGN §2.6's FURTHER RULING RIDES ON THIS ARM and is NOT
         * discharged by it: the POSSESSIVE rung (`vm_poss_star`) emits no
         * empty-iteration guard and fires no work charge at all, so a
         * nullable callee routed there loops at zero consumption for ever.
         * What keeps that unreachable is the RUNG DECLINES, in
         * `src/opt/possessify.c`'s `pss_walk` and `src/opt/revdet.c`'s
         * `rd_shape` — not this answer. THOSE ARE S-SR9a's ROW; THIS ARM IS
         * S-SR9's, which returns `false` here and predicts the step budget
         * ending the search on `^(?(DEFINE)(?<g>a?))(?&g)*$` rather than a
         * wrong span — so its detector must notice an ERROR, not a
         * mismatch. */
        /* [DD-14 wave B+C] THE FIXPOINT'S ANSWER, READ OFF THE NODE.
         *
         * §2.6: a call is nullable iff its CALLEE is, and that is a fixpoint
         * over the call graph with cycle bottom `false` iterated UP — measured
         * on 10.46, where a NULLABLE callee (`(?&g)*` with `g` = `a?`) and an
         * EMPTY one both TERMINATE under `*`, i.e. something bounds the empty
         * iteration and this answer is what emits it.
         *
         * THE FIELD'S POLARITY IS INVERTED AND THAT IS THE WHOLE POINT.
         * `u.call.nonnullable` reads FALSE from the arena, so an un-run
         * fixpoint answers NULLABLE — the guard is emitted, which costs a slot
         * and a test and can never lose a match. The other polarity's zero
         * would DROP the guard on a nullable callee and hang the emitted
         * matcher, which is the direction wave A2's `return true` placeholder
         * was chosen to avoid and the reason the field is not simply
         * `nullable`. `pcrec_callgraph_build` publishes it before the first
         * consumer; the polarity is what makes that ordering a performance
         * property rather than a correctness one.
         *
         * [K69] THE FIXPOINT IS THE LEAST ONE: the field is `u.call.minw !=
         * 0`, read off `minw`'s iteration from infinity down. The emitter's
         * own fixpoint, which this arm read until K69, started at "nullable"
         * and only rose, i.e. the GREATEST one, so `(a|(?1))`'s group
         * (language `{a}`) read nullable and `(a|(?1))*` got a guard it never
         * needed. "Cycle bottom `false` iterated UP" above is the least
         * fixpoint's own description; the code now matches it.
         *
         * DESIGN §2.6's FURTHER RULING RIDES ON THIS ARM and is NOT discharged
         * by it: `vm_poss_star` emits no empty-iteration guard and fires no
         * work charge, so a nullable callee routed onto the possessive rung
         * loops at zero consumption for ever. What keeps that unreachable is
         * the RUNG DECLINE in `src/opt/possessify.c` (D71.6) — S-SR9a's row.
         * This arm is S-SR9's. */
        case A_CALL: return !a->u.call.nonnullable;
        case A_CAP:   a = a->l; continue;
        /* [M6.4.2] TRANSPARENT: the cut removes MATCHES, never BYTES, so
         * `(?>X)` can match empty exactly when `X` can. `(?>)` is legal and
         * matches empty (measured: (0,0) on "abc"), and `(?>a*)*b` must get the
         * empty-iteration guard for the same reason `(?:a*)*b` does — the star
         * above it is what iterates, and this answer is what tells it so. */
        case A_BOOL: case A_ATOMIC: a = a->l; continue;
        case A_REP:   if (a->u.rep.rmin == 0) return true; a = a->l; continue;
        case A_CAT:
            /* nullable iff EVERY element is */
            while (a->k == A_CAT) {
                if (!nullable_walk(a->r, before_high)) return false;
                a = a->l;
            }
            continue;
        case A_ALT:
            /* nullable iff ANY branch is */
            while (a->k == A_ALT) {
                if (nullable_walk(a->r, before_high)) return true;
                a = a->l;
            }
            continue;
        }
        return true;
    }
}

/* True iff `a` can match the empty string (the arms above). */
bool pcrec_nullable(const Ast *a) { return nullable_walk(a, false); }

/* [K237] True iff `a` can match the empty string where the next byte is not
 * ASCII (`nullable_walk`). */
bool pcrec_nullable_before_high(const Ast *a) { return nullable_walk(a, true); }

/* [VLOOKBEHIND] stage 2 (vlookbehind.md §6.2.1, "The clamp's FORM") THE
 * CLAMPED PAIR: `pcrec_sat_add`/`pcrec_sat_mul` with a FINITE ceiling one
 * below `PCREC_W_UNBOUNDED`, so a finite length past 2^40 stays finite and
 * only an unbounded operand gives unbounded. A guarded wrapper over the house
 * primitive, not a second spelling of it: `pcrec_sat_add(a, b, U - 1)` alone
 * would turn an UNBOUNDED operand into U - 1, a cycle read as bounded, so
 * the guard ([PATFACTS] 3.6 deleted it from callgraph.c's old copy as
 * redundant at a ceiling of U) is load-bearing here. The product tests a
 * zero operand FIRST: `UNBOUNDED * 0 == 0` is the `(?:)*` answer §0 G1
 * states. Read only by the lookbehind entries below; the global entries keep
 * the plain pair, so endwin.c and startanch.c do not move.
 * tests/core/sat_arith_check.c holds the four cells. */
long long pcrec_wclamp_add(long long a, long long b)
{
    if (a >= PCREC_W_UNBOUNDED || b >= PCREC_W_UNBOUNDED) return PCREC_W_UNBOUNDED;
    return pcrec_sat_add(a, b, PCREC_W_UNBOUNDED - 1);
}

/* The clamped product: 0 when either operand is 0, unbounded when either is
 * unbounded, otherwise the product saturated at `PCREC_W_UNBOUNDED - 1`. */
long long pcrec_wclamp_mul(long long a, long long b)
{
    if (a <= 0 || b <= 0) return 0;
    if (a >= PCREC_W_UNBOUNDED || b >= PCREC_W_UNBOUNDED) return PCREC_W_UNBOUNDED;
    return pcrec_sat_mul(a, b, PCREC_W_UNBOUNDED - 1);
}

/* THE WALK'S MODE: the parameters that travel together (§6.2.3). None of
 * them is a UNIT — every arm still answers one question, the width in
 * characters — they change only what an edge (`A_BREF`, `A_CALL`) or a
 * match-time length reads and where a finite value saturates. A repeat's
 * maximum of 0 is 0 in EVERY mode (the owner's ruling 2026-12-02,
 * "zero-count-accept: width": a `{0}` section is width 0 inside a
 * lookbehind too, so `hs` is arithmetic like `hi`; vlookbehind.md's
 * REVISION note).
 *   - `tab`: the group table (src/opt/callgraph.c); NULL for every global
 *     entry. With it, a backreference reads its group's row and a call its
 *     target's row.
 *   - `clamp`: the arithmetic, `pcrec_wclamp_*` (finite saturates at U - 1)
 *     or `pcrec_sat_*` at `MRL_MINW_MAX` (finite saturates at U).
 *   - `any`: what a node whose kind row says ANY counts (`row_cwmax`).
 *   - `col`: which table column a row read takes (0 lo, 1 hi, 2 hs). */
typedef struct {
    const PcrecGroupTab *tab;
    long long any;
    bool      clamp;
    int       col;
} WMode;

enum { WCOL_LO, WCOL_HI, WCOL_HS };

static const WMode wm_global_max = { NULL, PCREC_W_UNBOUNDED, false, WCOL_HI };

/* The mode's sum: the clamped pair or the plain one. */
static long long wm_add(const WMode *m, long long a, long long b)
{
    return m->clamp ? pcrec_wclamp_add(a, b) : pcrec_sat_add(a, b, MRL_MINW_MAX);
}

/* The mode's product: the clamped pair or the plain one. */
static long long wm_mul(const WMode *m, long long a, long long b)
{
    return m->clamp ? pcrec_wclamp_mul(a, b) : pcrec_sat_mul(a, b, MRL_MINW_MAX);
}

/* Group `g`'s value in the mode's column. A group that is not a row of the
 * table cannot be read here (the rows are closed under the edges every
 * lookbehind entry follows, §6.2.1 "Rows"); if one were, the answer is the
 * column's safe top for a maximum and 0 for the minimum, which refuses. */
static long long wm_row(const WMode *m, int g)
{
    const PcrecGroupTab *t = m->tab;
    if (g < 0 || g > t->ncap || !t->row[g] || !t->settled[g])
        return m->col == WCOL_LO ? 0 : PCREC_W_UNBOUNDED;
    return m->col == WCOL_LO ? t->lo[g] : m->col == WCOL_HI ? t->hi[g] : t->hs[g];
}

/* A backreference's value from the table: its group's row, or over a
 * duplicated name's run the widest (the narrowest for the minimum). */
static long long wm_bref(const WMode *m, const Ast *a)
{
    /* A name's references share one list (`pcrec_bref_resolve`): what it
     * reads is kept by (list, column) once every member is final (K223). The
     * list is int-aligned, so the column fits the address's low bits. */
    const PcrecGroupTab *t = m->tab;
    const uint64_t key = (uint64_t)(uintptr_t)a->u.bref.refs + (uint64_t)m->col;
    const bool shared = a->u.bref.nrefs > 1;
    if (shared) {
        const long long *kept = pcrec_keymap_get(t->bref_memo, key);
        if (kept) return *kept;
    }
    long long v = m->col == WCOL_LO ? LLONG_MAX : 0;
    bool final = true;
    for (int i = 0; i < a->u.bref.nrefs; i++) {
        const int g = a->u.bref.refs[i];
        if (g >= 0 && g <= t->ncap && t->row[g] && !t->settled[g]) final = false;
        t->bref_memo->probes++;     /* the walk record counts members read */
        long long r = wm_row(m, g);
        if (m->col == WCOL_LO ? r < v : r > v) v = r;
    }
    if (a->u.bref.nrefs <= 0) return 0;
    if (shared && final) {
        long long *keep = pcrec_arena_alloc(t->arena, sizeof *keep);
        *keep = v;
        *pcrec_keymap_at(t->arena, t->bref_memo, key) = keep;
    }
    return v;
}

/* An inline group `a` (an `A_CAP`) that is a SETTLED row of the table and
 * is that row's region root: its row already holds the walk of its body, so
 * the walk reads it in O(1) instead of re-walking. Never at the table's own
 * evaluation of the row (it walks the root's CHILD, and the row is not
 * settled yet). Returns false when the shortcut does not apply. */
static bool wm_cap_row(const WMode *m, const Ast *a, long long *out)
{
    const PcrecGroupTab *t = m->tab;
    if (!t) return false;
    int g = a->u.cap.no;
    if (g <= 0 || g > t->ncap || !t->row[g] || !t->settled[g] || t->root[g] != a)
        return false;
    *out = wm_row(m, g);
    return true;
}

/* The widest character count of a node whose kind row answers for its
 * text: none for ZERO, `any` for ANY (a match-time length: unbounded for
 * `pcrec_cwmax` and `hi`, 1 for the bound `hs`). An OWN kind has its own
 * arm and never asks; it would get the safe top. */
static long long row_cwmax(const Ast *a, long long any)
{
    switch (pcrec_ast_row(a).text) {
    case KTEXT_ZERO: return 0;
    case KTEXT_ANY:  return any;
    case KTEXT_OWN:  break;
    }
    return PCREC_W_UNBOUNDED;
}

/* The narrowest character count of a node whose kind row answers for its
 * text: 0 for ZERO and for ANY (a match-time length can be empty, so 0 is
 * exact: a group can publish an empty capture, a variable can be empty), and
 * the safe 0 for an OWN kind, which has its own arm and never asks. */
static long long row_cwmin(const Ast *a)
{
    switch (pcrec_ast_row(a).text) {
    case KTEXT_ZERO: return 0;
    case KTEXT_ANY:  return 0;
    case KTEXT_OWN:  break;
    }
    return 0;
}

/* [M6.6.2 wave A, RE-AIMED AT M5.0 STAGE 2] THE MAXIMUM WIDTH IN
 * **CHARACTERS** — `pcrec_cwmax`, which until the utf8 backend landed was
 * spelled `pcrec_maxw` and documented as BYTES. utf8_design.md §5.6 measured
 * that the unit the lookbehind width rule (at both of its timings) always
 * needed is the one 10.46 measures lookbehind length in — CHARACTERS:
 * `(?<=[a\x{3b1}])x`, one branch that is one character and one-OR-two bytes,
 * compiles there with MAXLOOKBEHIND = 1 — and that the recurrence already
 * computed it (every class counted 1, which in bytes was an assumption the
 * encoding could break and in characters is a DEFINITION no encoding can).
 * Under `byte` the two units coincide, so the re-aim moved no published
 * value. Its readers: the lookbehind entries below (`hi`, `hs`), the call
 * graph's published `cwmax`, and the global `pcrec_cwmax` (src/facts/
 * endwin.c, startanch.c).
 *
 * For the lookbehind rule the pair must be EXACT ([VLOOKBEHIND]
 * vlookbehind.md §5.2): the stored pair `[lo, hi]` per branch picks the
 * emission row (one-length when equal, the candidate range otherwise) and
 * switches the 255 cap on for every branch once any varies. A loose answer is
 * the wrong row and a wrong cap: an over-estimate makes a one-length branch
 * vary (moved bytes, and refusals libpcre2 does not make); an UNDER-estimate
 * drops the farthest candidates (the artifact never tries a start the body
 * can reach), the silent miscompile. Where an arm cannot answer exactly,
 * PCREC_W_UNBOUNDED is its answer, and the width rule refuses.
 *
 * THE SWITCH IS EXHAUSTIVE WITH NO DEFAULT ARM for `pcrec_minw`'s reason, one
 * step stronger: a new kind inheriting a `default: return 0` here would claim
 * a new construct is ZERO-WIDTH, which is not merely a loose bound but a false
 * one, and it is the direction that deletes characters from a back-step.
 *
 * `A_CLASS` IS EXACTLY 1 IN EVERY ENCODING — a class is one character by
 * definition (utf8_design.md §5.6.3), which is what makes §5.6's whole
 * measured population (`.`, `[^a]`, `\w`, `[a\x{3b1}]`, all fixed at one
 * character and variable in bytes) compile as fixed-width lookbehinds.
 *
 * WHAT IS UNBOUNDED, and each is a decision rather than a fallthrough:
 *   - `rmax == -1`: no static ceiling on the repetition count.
 *   - `A_BREF` WITHOUT A TABLE: a backreference consumes its referenced
 *     capture, a MATCH-TIME quantity, and the referenced group's width is
 *     not reachable from this node (it holds group NUMBERS, not the group's
 *     AST). So the global entries answer the kind row's ANY: unbounded, as
 *     they always have. WITH the group table ([VLOOKBEHIND] stage 2, §6.2.3)
 *     it reads its group's row, which is libpcre2's bound: a backreference
 *     is at most as long as its group.
 *
 * `m` is the mode (`WMode` above); the global entry passes the plain one. */
static long long cwmax_walk(const Ast *a, const WMode *m)
{
    long long acc = 0;

    for (;;) {
        switch (a->k) {
        /* [CLS-TREE] S4 (D-2, ruled at S4, cls_tree_design.md §6.1): ONE
         * CHARACTER, like `A_CLASS` — a class is one character by
         * definition in every encoding. S3 read the byte child (its encoded
         * length, a unit error) for byte identity; nothing moves either way,
         * because every reader after the lowering asks only zero vs nonzero
         * and the one that uses the value (endwin.c) declines under a
         * multi-byte encoding first. Its own arm, not `A_CLASS`'s label
         * list: the census's no-shared-arm rule (run_wclass_census.sh [5b]). */
        case A_WCLASS:
            return wm_add(m, acc, 1);
        case A_CLASS:
            /* One CHARACTER, exactly and by definition — see the header. */
            return wm_add(m, acc, 1);
        case A_EMPTY:
        case A_EOL:
        /* The assertions consume no byte at their widest either: `\b`/`\B`
         * READ the bytes around the position without consuming one, so 0 is
         * exact at BOTH ends of the interval, not conservative at either. */
        case A_CTX:
        /* `\G` compares the position against `startpos`; `\K` writes one.
         * Neither reads or advances the cursor. */
        case A_GSTART:
        case A_KRESET:
        /* [M6.6.2] 0 for `pcrec_minw`'s arm's reason, read at the other end of
         * the interval: a lookaround consumes nothing on EVERY path, not
         * merely on some, so 0 is exact at the maximum as well as at the
         * minimum.
         *
         * THIS IS THE ARM WHOSE OWN READER IS THE FIXED-WIDTH RULE, so the
         * exactness matters twice: a NESTED lookaround inside a lookbehind
         * branch (`(?<=a(?=b)c)`) contributes 0 at both ends, which makes that
         * branch fixed-width 2 rather than variable — the answer libpcre2
         * gives. The body is not descended into. */
        case A_LOOK:
        case A_VAR:
        case A_CALLOUT:
            /* [INLINE-C] 1a: the kind's ROW answers (`row_cwmax`): its text
             * column is ZERO for every kind above the variable and ANY for
             * the variable and a consuming callout (`any`: unbounded for a
             * maximum, 1 for the bound `hs`). */
            return wm_add(m, acc, row_cwmax(a, m->any));
        /* A backreference: its group's row with the table, the kind row's ANY
         * without one — see the header. */
        case A_BREF:
            return wm_add(m, acc, m->tab ? wm_bref(m, a) : row_cwmax(a, m->any));
        /* [DD-14] WITH THE TABLE, the target's row ([VLOOKBEHIND] stage 2:
         * a call in a lookbehind reads the same table a reference does).
         * WITHOUT ONE, UNBOUNDED UNLESS THE FIXPOINT HAS SAID OTHERWISE.
         *
         * This function's safe direction is OVER-estimating, and unbounded is
         * the top of it. A recursive callee's maximum width genuinely IS
         * unbounded, and design §3.4(d) measured that libpcre2 refuses exactly
         * that inside a lookbehind (error 125).
         *
         * [DD-14.LB] TIGHTENED FOR AN ACYCLIC CALLEE, AND ONLY THROUGH THE
         * MEMO: deriving it here by following `u.call.body` is design §4.4's
         * hang, and an under-estimate is this file's silent miscompile.
         *
         * `cwmax_known` IS WHAT MAKES READING THE PUBLISHED VALUE SAFE AT
         * EVERY TIMING. The global entry may be asked before the fixpoint
         * has run, where `.body` is NULL — and the arena zeroes `cwmax_known`
         * to false, so at that timing this arm answers exactly what it
         * answered before the memo existed. The flag is the field, not a
         * guard on it: a bare `cwmax` would have an arena zero of 0, an
         * UNDER-estimate. (The lookbehind entries do not read it: a
         * lookbehind with a call is judged at `pcrec_postresolve`, with the
         * table.) */
        case A_CALL:
            if (m->tab) return wm_add(m, acc, wm_row(m, a->u.call.target));
            return wm_add(m, acc, a->u.call.cwmax_known ? a->u.call.cwmax
                                                        : PCREC_W_UNBOUNDED);
        case A_CAT:
            acc = wm_add(m, acc, cwmax_walk(a->r, m));
            a = a->l;
            continue;
        case A_CAP: {
            long long v;
            if (wm_cap_row(m, a, &v)) return wm_add(m, acc, v);
            a = a->l;
            continue;
        }
        /* `cwmax(A_ATOMIC(X)) <= cwmax(X)`, and the bound is used as an upper
         * one so `<=` is all this file needs. `pcrec_minw`'s arm calls the
         * atomic group TRANSPARENT because the cut removes MATCHES and never
         * BYTES; the same sentence read from the other end says every string
         * the group matches is one the body matches, so the body's maximum
         * is an upper bound on the group's. It can be LOOSE — the cut may
         * have removed the widest match — and loose UP is this file's safe
         * direction. It is `A_CAP`'s arm for a slightly weaker reason. */
        case A_BOOL: case A_ATOMIC:
            a = a->l;
            continue;
        case A_ALT: {
            /* The left-nested spine, iteratively: `pcrec_minw`'s arm. */
            long long mx = LLONG_MIN;
            PCREC_SPINE_EACH(b, a, A_ALT) {
                long long r = cwmax_walk(b, m);
                if (r > mx) mx = r;
            }
            return wm_add(m, acc, mx);
        }
        case A_REP: {
            /* `rmax == -1` (unbounded) IS special here, unlike in `minw`:
             * the maximum is the repetition count times the body's width,
             * and an absent count is PCREC_W_UNBOUNDED.
             *
             * Note what the saturating multiply then does for free, and it
             * is the whole reason PCREC_W_UNBOUNDED shares MRL_MINW_MAX's
             * value: `UNBOUNDED * 0` is 0 in both pairs, so `(?:\b)*` and
             * `(?:)*` answer 0 rather than "unbounded" — a zero-width body
             * repeated any number of times still consumes nothing, and a
             * lookbehind branch made of them is legitimately fixed-width.
             *
             * A count of 0 answers without walking the body: `0 * x` is 0
             * in both pairs. In EVERY mode, the bound `hs` included
             * ([VLOOKBEHIND], the owner's ruling 2026-12-02,
             * "zero-count-accept: width"): `(?<=(?:a+){0}x)y` is width 1
             * and compiles, where libpcre2's lexical check refuses it
             * (err 125) -- pcrec accepts more (pattern_language.md §7.4). */
            const long long reps = a->u.rep.rmax < 0 ? PCREC_W_UNBOUNDED
                                                     : (long long)a->u.rep.rmax;
            if (reps == 0) return acc;
            return wm_add(m, acc, wm_mul(m, reps, cwmax_walk(a->l, m)));
        }
        }
        /* No default arm: see `pcrec_minw`'s trap and the header. Returning
         * PCREC_W_UNBOUNDED rather than 0 is deliberate — if a build ever
         * suppresses -Wswitch, the trap must answer in the SAFE direction for
         * THIS function, which is the opposite of minw's 0. */
        return PCREC_W_UNBOUNDED;
    }
}

/* The greatest width in CHARACTERS, a match-time length (a backreference,
 * a variable, a consuming callout) unbounded: the header above. The global
 * entry: no table, plain arithmetic. */
long long pcrec_cwmax(const Ast *a)
{
    return cwmax_walk(a, &wm_global_max);
}

/* [M5.0 stage 2] THE MINIMUM WIDTH IN CHARACTERS — `pcrec_cwmax`'s partner
 * and `pcrec_minw`'s twin one unit over (utf8_design.md §5.6.3). Its one
 * reader is the lookbehind entry `lo` below (with the group table, or
 * none at parse; tests/mrl/cwmax_check.c sweeps it with none). The global
 * `pcrec_cwmin` had no production reader left and was deleted (r146
 * STRUCTURE-10). There the
 * answer must be EXACT ([VLOOKBEHIND] vlookbehind.md §5.2): an under-estimate
 * opens the pair (`lo != hi`), which moves a one-length branch to the
 * candidate range (moved bytes) and switches the 255 cap on (refusals
 * libpcre2 does not make); an over-estimate drops the nearest candidates.
 *
 * WITHOUT A TABLE a backreference, a variable and a consuming callout answer
 * 0 EXACTLY, `pcrec_minw`'s measured argument (a group can publish an empty
 * capture; the kind row's ANY), and a call answers 0, the safe direction for
 * a reader without the table. WITH the group table a backreference reads
 * its group's `lo` and a call its target's.
 *
 * `A_CLASS` IS EXACTLY 1 IN EVERY ENCODING — a class is one character by
 * definition — which with `cwmax`'s identical arm is what makes every
 * fixed-character variable-byte body (`.`, `[^a]`, `[a\x{3b1}]`) read
 * `lo == hi == 1` and compile as a fixed-width lookbehind, the §5.6
 * population 10.46 accepts at MAXLOOKBEHIND 1.
 *
 * The switch is exhaustive with no default arm, `pcrec_minw`'s reason; the
 * iterative spine discipline is `pcrec_minw`'s too (K20). */
static long long cwmin_walk(const Ast *a, const WMode *m)
{
    long long acc = 0;

    for (;;) {
        switch (a->k) {
        /* [CLS-TREE] S4 (D-2): one character, `cwmax_walk`'s arm. */
        case A_WCLASS:
            return wm_add(m, acc, 1);
        case A_CLASS:
            return wm_add(m, acc, 1);
        /* The kind row's TEXT column answers (`row_cwmin`), as `cwmax_walk`
         * reads it through `row_cwmax`: ZERO kinds consume nothing, and an
         * ANY kind's minimum is 0 (a match-time length can be empty). A
         * lookaround consumes nothing in either unit; its body is not
         * descended into, `pcrec_minw`'s arm's reason. */
        case A_EMPTY:
        case A_EOL:
        case A_CTX:
        case A_VAR:
        case A_CALLOUT:
        case A_GSTART:
        case A_KRESET:
        case A_LOOK:
            return wm_add(m, acc, row_cwmin(a));
        case A_BREF:
            return wm_add(m, acc, m->tab ? wm_bref(m, a) : row_cwmin(a));
        case A_CALL:
            return wm_add(m, acc, m->tab ? wm_row(m, a->u.call.target) : 0);
        case A_CAT:
            acc = wm_add(m, acc, cwmin_walk(a->r, m));
            a = a->l;
            continue;
        case A_CAP: {
            long long v;
            if (wm_cap_row(m, a, &v)) return wm_add(m, acc, v);
            a = a->l;
            continue;
        }
        /* Transparent for `pcrec_minw`'s A_ATOMIC reason: the cut removes
         * MATCHES, never characters, so a lower bound on the body is a lower
         * bound on the group. */
        case A_BOOL: case A_ATOMIC:
            a = a->l;
            continue;
        case A_ALT: {
            /* The left-nested spine, iteratively: `pcrec_minw`'s arm. */
            long long mn = LLONG_MAX;
            PCREC_SPINE_EACH(b, a, A_ALT) {
                long long r = cwmin_walk(b, m);
                if (r < mn) mn = r;
            }
            return wm_add(m, acc, mn);
        }
        case A_REP:
            /* A minimum of 0 answers without walking the body: `0 * x` is 0
             * in both pairs. */
            if (a->u.rep.rmin == 0) return acc;
            return wm_add(m, acc, wm_mul(m, a->u.rep.rmin, cwmin_walk(a->l, m)));
        }
        /* No default arm: `pcrec_minw`'s trap, same safe value (0 under-
         * estimates, which for THIS reader means refuse). */
        return 0;
    }
}

/* [VLOOKBEHIND] stage 2 THE LOOKBEHIND ENTRIES (vlookbehind.md §6.2.3): the
 * three values the width rule reads per branch, in CHARACTERS, with the
 * group table (NULL for a lookbehind settled at parse, which holds no
 * reference and no call) and the CLAMPED arithmetic at both timings, so a
 * finite length is never read as unbounded (§6.2.1, "Finite values clamp").
 * The group table's own rows are filled by these same entries
 * (src/opt/callgraph.c).
 *   - `lo`: the least length (`cwmin_walk`);
 *   - `hi`: the greatest length, a match-time length unbounded;
 *   - `hs`: the BOUND: `hi`'s recurrence with a match-time length counted
 *     as one character (a repeat maximum of 0 is 0, as in `hi`: the
 *     owner's ruling 2026-12-02, "zero-count-accept: width"). It
 *     replaces `pcrec_cwmax_static` (folded and deleted): `hs` unbounded is
 *     the unbounded refusal, `hi` unbounded with `hs` finite is rule 0. */
long long pcrec_lbw_lo(const Ast *a, const PcrecGroupTab *tab)
{
    const WMode m = { tab, 0, true, WCOL_LO };
    return cwmin_walk(a, &m);
}

/* `hi`: see `pcrec_lbw_lo`'s header. */
long long pcrec_lbw_hi(const Ast *a, const PcrecGroupTab *tab)
{
    const WMode m = { tab, PCREC_W_UNBOUNDED, true, WCOL_HI };
    return cwmax_walk(a, &m);
}

/* `hs`: see `pcrec_lbw_lo`'s header. */
long long pcrec_lbw_hs(const Ast *a, const PcrecGroupTab *tab)
{
    const WMode m = { tab, 1, true, WCOL_HS };
    return cwmax_walk(a, &m);
}
