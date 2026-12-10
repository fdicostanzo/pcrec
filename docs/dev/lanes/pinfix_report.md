# pinfix report (r189 FIX-NOW on the pinproof change; lane/pinfix, cut from lane/pinproof 3c23ca00b)

## Summary
Review r189's F1-F3 applied as ruled, F4 filed as a carried row. No answer moves; the src edit is order, comment
and message text only (the message gains the P0 pointer and "this read is off too"; "P0 routing " kept for
run_search_pinned §7).

## Changes
- F1/F2 (src/gen/emit_dfa.c): `dfa_start_beyond_seed` is defined before `dfa_start_from_context`; the forward
  declaration is gone, so the doc comment heads its function again. `dfa_start_from_context`'s comment now names the
  start beyond the seed (boundary `s0` or PRIMED) and says a primed machine does reach the search routes. The assert
  message names opt5_step2_twopass.md P0 and says "the row's decline refuses a PRIMED machine, and this read is off too".
- F3 (a): populations stated once, in checkers.md PINNED-ASSERT-PRIMED: 272 generated; 228 took `pinned` on the
  plant (212 moved from another form, 16 took it on the clean tree too); 135 of the 228 wrong (255,368 cells); 77
  answer-free movers (135+77=212). The 16 split is derived arithmetically (228-212), not re-measured. Same
  figures in the S4413 header and the lanes history index line; pinproof_report.md's hunt paragraph left as is (it
  already gives 272/228/212/135).
- F3 (b): checkers.md, S4413's header, the index line and pinproof_report.md say the hunt tree had the decline deleted
  AND the assert's primed read off (the decline-only plant is a compile failure now).
- F3 (c): S4255's old ACTUAL line is marked HISTORY (pre-pinproof).
- F3 (d): checkers.md AS BUILT (i) names S4302 and S4255 beside `window-reseed` as compile-failure deletions.
- F4: new carried row SEED-FACT-ACCESSORS in checkers.md (trigger: next change to known.c:302-304 or
  emit_dfa.c:5034, or the U3 flip landing, whichever first).
- SAB_BEFORE anchors: none moved (the edited text is not read by S223/S4255/S4413 anchors; the matrix run below
  confirms).

## Runs
OWED. Queued as box-queue job `200-pinfix-test` (no not-before), which runs in order: `make -s -j8`;
`tests/lookaround/run_product_emit.sh`; `tests/codegen/run_search_pinned.sh`; mech S223 S4255 S4413; then
perfrun `make test` (includes test-codegen). Exit codes 2/3/4/5 name the failing step (build / product_emit /
search_pinned / mech). Read with `scripts/verdict` on the job's log under worktrees/.boxqueue/done|failed/*pinfix-test*.
Expected: product_emit 22/0, search_pinned 17/0, 3/3 DETECTED, test-codegen green. A build was not completed
by me: the box was held by 200-main-pinproof-test for 19+ min, so none of this is run yet.

## STATE AT HANDOFF
Branch lane/pinfix at 861c7aa92 plus this report commit. Rulings file empty; no R-n applied. Owed: job key
200-pinfix-test (above). If a step fails, the likeliest cause is a SAB_BEFORE anchor or a message-text read.

## Addendum (lane pincensus, 2026-12-07)

`make test-core` on lane/pinproof's branch make test failed in tests/core/start_readers_check.py (four lines; reproduced on this worktree before the edit). Per the census's rule (a row exists only for a function that reads a start member DIRECTLY; landfix_report.md addendum precedent), in tests/core/start_readers.tsv:
- `dfa_start_from_context` row re-aimed to `dfa_start_beyond_seed` (SEED, `s0,s1u +pcrec_dfa_seed_rows`: its body is exactly the reads from_context used to make; from_context now only calls it and `dfa_needs_seed`).
- `emit_unanchored` row deleted (it only calls `start_pinned_assert_routing`, no direct read).
- `start_pinned_assert_routing` READS changed `s1g,s1u` -> `s0,s1u` (its message text reads `fd->s0` and `fd->s1u[...]`; the guard is `dfa_start_beyond_seed || dfa_needs_gseed`, whose reads are the primitives' own rows).
Nothing else changed. `python3 tests/core/start_readers_check.py`: PASS, 46 functions. `make test-core` niced under boxlock: 25 checks passed, 0 failed, no `*** [test-` line.

OWED: the branch `make test` (queued; key `200-pincensus-b202612072124432742368.test`, perfrun, owner pincensus; verdict unread).
