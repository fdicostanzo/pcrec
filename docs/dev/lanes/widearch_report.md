# widearch: the architecture note for [WIDE-CLASS-STEP] (D227)

## Summary

`docs/design/wide_class_arch.md`, DRAFT, full form, read at T = e7f76c7d2b6604e08e92d5bc28e5753b354b1945.

- Where the choice lives today: one row of the engine table, able to say "must" and not "prefer", and one boolean that
  means two things. The table designed for it (`ucp_design.md` §0.1, T4) was never built.
- Two remodels land first, both without moving a byte: split that boolean (RM-1), and the machine form as a declared
  table (RM-2, which takes up part of register row 54).
- The feature is then one preferred row and one internal key, written by the dial, the size ladder and the tests.
- Two questions for the owner: `which-classes`, `hybrid-prefilter`. Two register rows proposed (P-1, P-2).
- For the manager: D134's measured char-step-against-VM row comes due with this feature; the dial would move the
  refusal set under `--engine=dfa` unless the ladder also works the other way; match-here has no figure, since tonight's
  timing covers find-all only; register row 15 still reads "riding" though [FLAG-DEMOTE] has landed.

## Checks run

`make test-doc-lint`, `test-plan-lint`, `test-spec-history`, `test-claudemd-size`: rc=0 each, on the committed files. The site-map
commands were run at T and print the counts written beside them.

Compile probes only, with the two compilers of the timing job; nothing was timed and no suite was run.
One stray file: a redirect wrote `/tmp/none` (grep output, 46 KB), outside the allowed places; it is removed.

## State at handoff

Branch lane/widearch, one commit on T. The rulings file held no entry at the last read. Not reviewed: the next step is
the architecture critic round.
