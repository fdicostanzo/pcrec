# S170 ([DD-14.LB]) -- THE DEFERRED RE-CHECK RESOLVES BUT NEVER REFUSES.
#
# S169's row deletes the pass; this one keeps it and takes away its VERDICT.
# `pcrec_lookaround_fix_widths` still runs, still computes the branch widths
# through the call graph, and simply ACCEPTS a body it just measured as
# variable or unbounded — the shape a "fix" that only wanted the parked cells
# to compile would have.
#
# THE CLAIM IT BREAKS is design SS3.4(d): a RECURSIVE callee inside a
# lookbehind has NO bounded width, and libpcre2 refuses exactly that itself
# (err 125, at the same offset pcrec names). The deferred re-check exists to
# refuse it too, at a pattern offset the hook recorded, and NOT merely to let
# the acyclic cases through.
#
# WHAT THE ARTIFACT DOES, PREDICTED: the three recursive/mutually-recursive/
# reaches-a-cycle blocks in the target file COMPILE. `la_widths` returns false
# part-way, so the width table holds whatever the arena left, and the emitted
# back-step steps back the wrong distance -- on the POSITIVE lookbehinds here
# the SS3.4 end-check turns that into a clean assertion failure, which is a
# WRONG ANSWER and not a crash. The row is therefore scored on the `perr`
# blocks, which is the opposite half of the file from S169's detector: a cell
# asserting a REFUSAL fails exactly when the refusal stops happening.
#
# THE TWO ROWS TOGETHER ARE WHY THE PASS IS NOT ONE STATEMENT. Recording
# without resolving (S169) and resolving without refusing (S170) are different
# failures with different signals, and a single row on either alone would leave
# the other undefended.
# RE-ANCHORED 2026-11-06 (lane vlbbuild, [VLOOKBEHIND] stage 1): la_widths returns
# a verdict (LbVerdict) and a figure, and the refusal is la_width_refusal(why,
# bad); same site, same plant (the verdict ignored). The (a|ab) callee is no
# longer refused, so the detector is the three unbounded perr blocks.
#
# [VLOOKBEHIND] stage 2 (lane vlbbuild, vlookbehind.md §6.2.7 "Existing rows that move"): re-anchored to the judge's refusal in pcrec_lookaround_fix_widths:
# every refusal the deferred walk makes is accepted with zero widths (the
# refused lookbehind and the walk resumed), so a recursive or unbounded callee
# inside a lookbehind COMPILES.
# RE-ANCHORED 2026-12-02 (lane vlbfix, review r146 STRUCTURE-6): the postresolve
# judge is now `pcrec_lookaround_judge_pending`, the one pending driver's
# final-tree ask. Same plant: each refused lookbehind gets zero widths and the
# driver runs again (each round judges one more, so it ends), so a recursive
# or unbounded callee inside a lookbehind COMPILES.
SAB_ID="S170-deferred-recheck-never-refuses"
SAB_FILE="src/parse/mod_lookaround.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/recursion/inlookaround.rxt"
SAB_DESC='the deferred judge walks each lookbehind and then accepts it whatever it found, with zero widths, so a recursive or unbounded callee inside a lookbehind COMPILES instead of being refused'
SAB_DOC_FIGURE='HAND-MEASURED by lane vlbbuild 2026-12-01 at the stage-2 re-anchor (tools/review/plant.sh, then the harness target or the witness on the planted compiler): tests/recursion/inlookaround.rxt 3 FAIL cases (49 pass). The matrix figure is owed at the slot.'
SAB_COUNT=1
SAB_BEFORE='    const LbRefusal r = lj_judge_pending(cx, root, true);
    if (r.x) pcrec_ctx_fail(cx, r.x->u.look.at, "%s", r.msg);'
SAB_AFTER='    LbRefusal r = lj_judge_pending(cx, root, true);
    while (r.x) {   /* SABOTAGE S170: the deferred judge never refuses */
        r.x->u.look.widths = pcrec_arena_alloc(&cx->arena, (size_t)r.x->u.look.nbranch * sizeof(LookWidth));
        r = lj_judge_pending(cx, root, true);
    }'
