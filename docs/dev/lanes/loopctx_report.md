# Lane loopctx: K204, the DFA build searched every open loop at each loop state

## Summary
`lctx_find` walked the whole open-loop chain per loop state; `clo_open`'s assertion walked it again per open. Both are now one read of the stack top (`lctx_top`, src/ir/dfa.c).

## What was built
Commit fe1efc762: src/ir/dfa.c (`lctx_top`, `clo_open`, the comments), the `links` count (src/core/internal.h, src/opt/dfamemo.c), tests/resource Section 1g, S4930, S4931, re-aimed S262 and S3815, docs/dev/known_issues.md (K204).

### Proof
The argument is in `lctx_top`'s comment: `frag_star` makes each loop head before its body, the body's only way out is back to the head, and no state is shared, so bodies nest or are disjoint. By induction the walk stands inside the body of the stack-top loop (or on its head), so an open loop below the top cannot be arrived at first. It does not depend on direction, pruning, atomic or possessive (erased to their body), lookaround (epsilon or `N_CHK`) or island edges (`N_WCHAR` consumes). The same ordering (nested head has the larger state index) is what `clo_open` now asserts, so the stack cannot hold a repeat.

The one difference from before: an arrival at an open loop below the top is no longer caught at the redirect but at the `clo_open` that follows it.

## Checks run
- Witness, 50 loops inside D = 50 / 100 / 200: 0.698 / 2.769 / 14.73 G instructions before, 0.438 / 1.542 / 8.328 G after; 200 inside 200: 110.7 to 43.7 G. Emitted files identical on all four.
- Section 1g `nest` 25: 673,039 chain cells read for 519,301 states walked; with the chain search put back, 4,028,070. Bound: 3 per state.
- After the fix (200 inside 200): `memo_add` 44%, `make_state_plain` 34%, `lctx_intern` 20%. No walk of the chain is left; the number of (state, context) pairs grows with depth.
- Smoke only: ask-both-ways build against base, 60 generated and 200 loop-rich patterns at six arms: no difference, no abort.
- Plants by hand: S262 not run; S3815 and S3826 builds still refuse (now by the loop-nesting message); S4930 and S4931 shapes drilled.

## STATE AT HANDOFF
Built and committed; the gate is queued, not run. Last ruling applied: none (rulings file empty). The queue has no 20:00-01:00 hold of its own for these jobs. `summary_lint --drift` names two summaries this lane did not move.

OWED, snapshot of fe1efc762: 300-loopctx-b202612221227171762008.proof-corpus, 301-loopctx-b202612221227171762008.proof-gen, 302-loopctx-b202612221227171762008.proof-loops, 303-loopctx-b202612221227171762008.ident-corpus, 304-loopctx-b202612221227171762008.ident-loops, 305-loopctx-b202612221227171762008.cost, 306-loopctx-b202612221227171762008.resource, 307-loopctx-b202612221227171762008.mech, 308-loopctx-b202612221227171762008.suite.
Stages in build/loopctx.stages: proof over the corpus and 10,000 generated patterns (the ask-both-ways build), byte identity over corpus and loop-rich patterns at byte/utf8 x default/dfa/vm, corpus compile cost, resource section, sabotage rows S262 S3815 S3826 S4930 S4931, `make test`. STOP NUMBERS: any moved byte or verdict; cost ratio over 1.00.
On green: mark K204 FIXED and add the counts to its entry.
The throwaway binaries and scripts are in $PCREC_TMPDIR/scratch/loopctx/.
