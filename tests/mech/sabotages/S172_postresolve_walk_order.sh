# S172 ([DD-14.LB]) -- THE POST-RESOLUTION PASS VISITS IN WALK ORDER.
#
# S169 defends that the pass RUNS and S170 that it REFUSES. This one defends
# WHICH CONSTRUCT IT BLAMES, which is the third independent thing a deferred
# diagnostic can lose and the only one no exit code can see.
#
# THE CLAIM: `pcrec_postresolve` visits recorded constructs in ASCENDING
# PATTERN OFFSET, so a pattern with two offending lookbehinds refuses at the
# FIRST -- which is what module `lookaround`'s parse hook would have done for a
# call-free body, and what every other diagnostic in this compiler does.
#
# [VLOOKBEHIND] stage 2 (vlookbehind.md §6.2.7, [vlb4 RDY-4]): ascending is
# libpcre2's order for lookbehinds no walk meets; a lookbehind met inside
# another's walk (nested in it, or in a group its length reads) is judged
# THERE, by the judging walk (§6.2.2), and the pass's later visit of it is a
# no-op. This row's witnesses are two non-nested lookbehinds, which tells pass
# order from the in-walk judging that S3707 (SV16) plants. Anchor unchanged.
#
# WALK ORDER IS NOT THAT ORDER AND IS NOT CLOSE TO IT. A flat concatenation is
# LEFT-NESTED, so a spine walk reaches the RIGHTMOST element first; an unsorted
# pass blames the LAST offending lookbehind in the pattern. The sabotage is the
# whole insertion collapsed to an append, which is exactly the code a reviewer
# would call a simplification.
#
# ITS DETECTOR IS `reject` AND CANNOT BE THE CORPUS. A `.rxt` `perr` block
# asserts a nonzero exit and nothing else (docs/testing.md), so every cell in
# tests/recursion/inlookaround.rxt still passes under this edit -- the patterns
# are refused either way, at a different offset. `tests/reject/`'s five
# [DD-14.LB] rows pin the offsets, and the three ORDER rows there are an
# irreducible triple: two patterns whose lookbehinds are BOTH refusable (one
# with the first lookbehind calling the first-declared callee, one calling the
# second-declared, so that ordering by declaration or by call-graph index is
# also excluded), plus one where only the SECOND is refusable, which is what
# stops "always blame the first lookbehind" from passing the other two for the
# wrong reason.
#
# ALL THREE EXPECTED OFFSETS ARE LIBPCRE2 10.46's OWN (33, 33, 45; err 125
# each), so this row defends agreement with the oracle on the tier-2 fact D26
# puts the OFFSET convention in, not merely internal consistency.
# RE-ANCHORED 2026-12-02 (lane vlbfix, review r146 COMPLEXITY-6 + STRUCTURE-6):
# the collection and its order moved into module `lookaround`'s ONE pending
# driver (`lj_judge_pending`, src/parse/mod_lookaround.c), which both timings
# call, and the insertion became one qsort. Same claim, same plant (the
# ascending order dropped: the visit's right-to-left order is judged), same
# witnesses. The plant now also reaches the parse-time ask, whose own subtree
# order is visit order too; the detector is still `reject`'s offsets.
SAB_ID="S172-postresolve-walk-order"
SAB_FILE="src/parse/mod_lookaround.c"
SAB_SUITES="reject"
SAB_DESC="the post-resolution pass collects deferred checks in walk order instead of ascending pattern offset, so a pattern with two offending lookbehinds is blamed on the LAST one rather than the first"
SAB_DOC_FIGURE="PREDICTED ([DD-14.LB]): the TWO both-refusable rows among tests/reject/'s five [DD-14.LB] gated rows report offset 45 where 33 is pinned (and where libpcre2 10.46 also answers 33); the other three are unmoved, and every .rxt cell still passes because a perr block cannot see an offset. MEASURED at [DD-14.LB]: reject:2fail/575pass, DETECTED -- exactly the two both-refusable rows."
# [MECH-REACH, 2026-08-25] THIS ROW DECLARES ITS WITNESS'S REACH.
# THE WITNESS IS A PATTERN WITH TWO OFFENDING LOOKBEHINDS, and one is
# not enough: the row is about WHICH of them is blamed, so the probe takes
# two of tests/reject's three irreducible ORDER rows -- one whose first
# lookbehind calls the first-declared callee and one whose first calls the
# second-declared, so an ordering by declaration or by call-graph index is
# excluded as well as walk order. Both offsets (33 and 45) are libpcre2
# 10.46's own. A single-lookbehind pattern is refused at the same offset
# either way and sees nothing.
SAB_REACH='"$PCREC" --features recursion,lookaround,named-groups -p rx -o "$REACH_TMP/o0.c" --pattern "^(?:(?<g>a+)){0}(?:(?<h>b+)){0}ab(?<=(?&g))ab(?<=(?&h))\$"; "$PCREC" --features recursion,lookaround,named-groups -p rx -o "$REACH_TMP/o1.c" --pattern "^(?:(?<h>ab)){0}(?:(?<g>a+)){0}ab(?<=(?&h))ab(?<=(?&g))\$"'
SAB_REACH_EXPECT="(this one is unbounded) (pattern offset 33)
(this one is unbounded) (pattern offset 45)"
SAB_COUNT=1
SAB_BEFORE='    qsort(p.v, (size_t)p.n, sizeof *p.v, lj_pend_cmp);'
SAB_AFTER='    /* SABOTAGE S172: visit order, not offset order */'
