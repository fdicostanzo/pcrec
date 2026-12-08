# pinproof — [CHECKERS] U3, review r188 F7: the `pinned` RECOVER assert vs primed machines

Lane pinproof (opus), 2026-12-07, branch `lane/pinproof` cut from main ae84c5561.
Brief: is `pinned`'s premise false on a primed forward machine the way `landing`'s was
(lane landproof)? Argue it, hunt for wrong answers on a plant with the decline emptied, then
either make `start_pinned_assert_routing` read the seed primitives (premise fails) or propose
whether the decline can go (premise holds).

## Summary

The premise FAILS on a primed machine, so the `pinned` decline STAYS.

`pinned` puts the start at `search_from`. Its proof (opt5_step2_twopass.md §3.2.1 Claim A)
needs the state the forward search ENTERS at `search_from` to be live and to accept
unconditionally. P1/P2 check that for `s0`, and P3 checks it for the one-byte seed family
`s1u[]`. On a primed machine, a search at `search_from > 0` enters a cell of the START-INDEX
COLUMN (`primed_seed_state[row][class]`), and P3 reads none of those cells. A cell whose
checker context fails a lookbehind on the empty path does not accept. Then the start-anywhere
loop is not pruned, a later start wins, and `pinned` reports a start that is too small. This
is opt5_step2_twopass.md §3.4 failure direction (b), widened from one byte to the column.

The hunt ran on a plant with the decline role emptied (S4255's edit) and, because the assert's primed read is now what makes that a compile failure, with that read off too (S4413's pair). It used 272 generated
patterns, each swept over the alphabet `abcxz`, every subject up to length 6, and every
startpos (131,836 cells), against libpcre2 10.46. 228 patterns took `pinned` on the plant
(212 of them moved there from `reverse-pass` or `end-minus-width`). 135 of those gave wrong
answers: 255,368 wrong cells, the first one `(?<!ab)c*` on `aba` from 2 (got 2,3, libpcre2
3,3). The clean tree gave 0 wrong over all 272. The split is exact by shape: a pattern was
wrong exactly when a multi-byte NEGATIVE lookbehind gates every empty-path accept. A pattern
with an unconditional empty path (`...|b*`, `(...)?`, `(...)*`) was answer-free.

Change: `start_pinned_assert_routing` now reads the machine fact rather than a hand list.
A new primitive, `dfa_start_beyond_seed` (a boundary `s0` distinct from the interior seed, OR
a primed start-index column), is the one `dfa_start_from_context` is now built from. The
`pinned` assert reads it together with `dfa_needs_gseed`, which replaces its hand-copied `\G`
loop. With the decline deleted (the assert's read being intact), a primed machine is now a loud compile failure instead of a
wrong answer. S4413 is the defence-in-depth pair, the counterpart of S4412: the decline AND
the assert's primed read are deleted together, and it is red at the answer. The default path
is byte-identical, since the assert emits nothing.

## Argument

Written before any code change, against the design of record: opt5_step2_twopass.md §1.2
(P0-P5), §3.2.1 (Claim A) and §3.4 (b)/(b′), and the emitter's restatement above
`start_pinned_assert_routing`. The subject is a PRIMED forward machine F:
`pcrec_dfa_primed(F)` holds (some start-index row past 0 starts some atom in a different
state from row 0). On today's tree, that means a lookbehind reaching before the match start
is consumed on the forward side by a checker in the product (checkers.md §3.6/§3.10).

**The row's premise.** "When the forward machine's start state accepts UNCONDITIONALLY, the
backwards pass computes `search_from` on every call." Claim A spells out the load-bearing
step: "The entry state is `fs` at `search_from == 0` (P0) or a seed state at
`search_from > 0` (P3), and in either case it is LIVE and accepts under every position view
and every class context (P1 + P2 + P3)." From the entry state's accept, D3's accept-pruning
removes the start-anywhere self-loop before the first byte is read. So every recorded accept
belongs to a thread that began at `search_from`, and the start is `search_from`.

**Step 1 (P0, `search_from == 0`).** Unchanged on a primed machine. Row 0 of the column is
the "no byte before" context, and the entry state is `s0`, which is what P1/P2 read. The
existing P0 assert (`s0 == s1u[UPC_PLAIN]`) still holds there: priming adds rows, it does not
split `s0` from row 0's PLAIN seed.

**Step 2 (P3, `search_from > 0`): FAILS.** P3 reads the ONE-BYTE seed family `s1u[u]`
(mechanism 4: the class of `subject[search_from - 1]`). On a primed machine the emitted
initializer is `primed_seed_state[row * ncls + class(byte before)]`, where `row` is the
checker's priming of the bytes before `search_from`. These cells are states that P3 never
reads. The code says as much at the predicate: "P3 reads `s1u[]`, the one-byte seed family
(§3.10): declined through the row's `.decline` column". So on a primed machine, Claim A's
premise "the entry state ... accepts under every ... context" is UNCHECKED, and it is false
whenever a checker on the start closure's empty path reads context that rows past 0 change.

**Step 3 (what such a cell does).** Take `(?<!ab)c*`. `s0` (row 0, no byte before) accepts
(the empty match), and P1/P2 pass. The search on `aba` from 2 enters the cell for "after
`ab`". In that cell the start closure's empty path fails `(?<!ab)`, so the cell does NOT
accept. Accept-pruning does not fire. The start-anywhere loop stays, and the thread spawned
at 3 accepts (empty, at 3, preceded by `ba`). The forward pass records 3. `pinned` writes
`search_from` = 2 as the start and answers 2,3. The leftmost match is the empty one at 3:
libpcre2 gives 3,3. This is §3.4's failure direction (b), "a seeded start state whose accept
depends on `subject[search_from - 1]`", with "one byte before" widened to "the checker's
context". The P3 conjunct that defends (b) for `s1u[]` does not exist for the column.

**Step 4 (the dead-cell direction (b′), same hole).** The column can also hold DEAD cells
(`pcrec_dfa_seedcol_has_dead`). P3's liveness half reads only `s1u[]`, so a dead column cell
would fabricate an empty match at `search_from`. That is the worst direction in §3.4. The
hunt did not need it: (b) alone gave a wrong answer on every gated shape. It is named here
because a general P3 (the proposal below) must cover both halves.

**Step 5 (when the premise survives priming).** If EVERY column cell is live and satisfies
P1 and P2, Claim A goes through unchanged. Every entry state accepts unconditionally, the
pruning fires, and the checker component only rides along in the threads that began at
`search_from`. The hunt's 77 answer-free movers are exactly this case (an unconditional
empty branch: `(?<=ab)c*|b*`, `(?:ac(?<=xac))*`, `(?:[ab](?:c(?<!xac)|))?`). So the general
form is P3 widened to the column, "every live seed state" read over every row (`rows =
pcrec_dfa_seed_rows`). It is not "primed implies wrong".

**Conclusion.** The premise is REFUTED on primed machines. `pinned`'s decline is
load-bearing, for a simpler reason than `landing`'s: the entry state is a column cell P3 does
not read, not a missed fresh-family guard. The decline stays. The assert now reads the
primed fact, so the decline has a second guard (BUILD GO step).

**Proposal (not done; the manager rules).** The decline could be REPLACED, not deleted,
by widening P3 to read every start-index-column cell (liveness + P1 + P2 per cell, through
`pcrec_dfa_seed_of`/the column accessor). That would admit the answer-free primed shapes,
77 of 228 in this hunt. It is a gain only if primed machines with an unconditional empty path
matter. No customer or bench pattern is known to have one, so by D77 the trigger is a
measured primed `pinned`-shaped pattern in the bench or corpus. Until then the
`primed` decline is the simpler correct guard.

## Changes

- `src/gen/emit_dfa.c`: a new primitive `dfa_start_beyond_seed` ("a start the one-byte seed
  family `s1u[]` does not name": `s0 != s1u[UPC_PLAIN] || pcrec_dfa_seed_rows(d) > 1`).
  `dfa_start_from_context` is now `dfa_needs_seed || dfa_start_beyond_seed` (same truth table,
  one spelling). `start_pinned_assert_routing` loses its `fs` parameter and its hand-copied
  P0 term and `\G` loop. It reads `dfa_start_beyond_seed(fd) || dfa_needs_gseed(fd)`, which
  adds the primed fact the decline reads, and fails with "the RECOVER row `pinned` reached a
  start P0/P3 do not read (...); its decline refuses a PRIMED machine". The P3 liveness loop is
  unchanged. The header comment cites this lane and the witness. Nothing is emitted: the assert
  is a refusal predicate reached only through `cand_select(CAND_SLOT_RECOVER)` after the decline.
  General form vs F1: the assert is NOT `dfa_start_from_context`, because `pinned`
  legitimately admits mechanism-4 machines (P3). It is the part of that primitive P3 does not
  cover, named once and shared with it.
- `tests/mech/sabotages/S4413_pinned_decline_and_assert_deleted.sh` (new): the two-site pair
  plant (decline `CDR_NONE` + the assert's read back to `s0 != s1u[UPC_PLAIN] || gseed`).
- `tests/mech/sabotages/S4255_pinned_decline_deleted.sh`: the header says it is now red as a
  compile failure. Its anchor, detector and REACH are unchanged.
- `tests/lookaround/run_product_emit.sh`: the comment above DECLINE names `pinned`'s two
  guards. No cell changes: `pinned`'s cell `(?<!ab)c*` on `abc` from 2 already witnesses it.
- `tests/ci/cloud_mech_shards.tsv`: re-derived (`make cloud-reweight KIND=mech`), so S4413 is in
  a shard.
- `docs/design/checkers.md`: a new row PINNED-ASSERT-PRIMED, CLOSED, beside
  LANDING-DELETE-OR-PROVE.
- `docs/dev/plan.md`: the U3 prerequisite NOTE marks r188 F7 closed.
- `docs/dev/history/claude_md/docs__dev__lanes.md`: the lanes history index line.
- Not changed: opt5_step2_twopass.md (its P3 text is about `s1u[]` and stays true; the
  column case is the decline's, recorded in checkers.md). The other spellings of
  `pcrec_dfa_seed_rows(d) > 1` (emit_dfa.c `prime_pool_names` caller and the `primed` AXIS D
  row) are AXIS D's own selection reads, not seed-family asserts, and are out of scope.

## Plants

| id | edit | detector | measured (mech matrix at f72b75e13) |
|---|---|---|---|
| S4255 (re-described) | `pinned` decline role `CDR_NONE` | prodemit DECLINE `pinned` cell: compile failure (the assert) | DETECTED, reach ok(1/1), prodemit 1 fail / 21 pass |
| S4413 (new) | the same, plus the assert's read back to `s0 != s1u[UPC_PLAIN] \|\| dfa_needs_gseed` (two sites, one file) | prodemit DECLINE `pinned` cell: wrong answer (`abc` from 2 gives 2,3; libpcre2 3,3) | DETECTED, reach ok(1/1), prodemit 1 fail / 21 pass |

Both failure MODES were verified by hand on a plant build of the final source (scratch
`plant/`). S4255's edit makes `(?<!ab)c*` fail to compile with the assert's text ("start-index
rows 3"). S4413's two edits compile it to `RX_DFA_START "pinned"`, and the sweep gives 2,930
wrong cells (first: `aba` from 2, 2,3 vs 3,3). `python3 scripts/m6read_check_sab_anchors.py`
passes: "all runner plants apply". The mech matrix verdict line is `== mech run COMPLETE: 2
rows (unexpected: 0, undetected: 0, unreached: 0, anomalies: 0 ...)`. That run is at
f72b75e13, and the final message-text edit came after it. S4413's SAB_BEFORE2 does not include
the message, so the anchors still apply (re-checked).

## Runs

- PREMISE TEST (clean worktree build at ae84c5561): `bash tests/lookaround/run_product_emit.sh`
  green, 22 passed / 0 failed. Its DECLINE cells include `pinned` (`(?<!ab)c*` on `abc` from 2
  gives 3,3).
- HUNT. Plant = `git archive` of ae84c5561 with S4255's edit (`pinned`'s `.decline` role
  `CDR_NONE`), built with `make build/pcrec-harness`. Generator
  `$PCREC_TMPDIR/scratch/pinproof/tools/gen.py`: 272 patterns covering negative lookbehinds
  in the start closure or at the end of an empty path (8 lookbehind texts x 8 empty-able
  bodies x 2 placements), alternations `(?<=L)c|(?<!M)a*`, positive lookbehinds beside an
  unconditional `|b*`, and landproof's generator shapes made empty-able (`(?:[ab](?:c(?<=xac)|))?`
  and kin, contexts xac/bac/xyac/zac). Each pattern was compiled under `--harness=product` on
  the plant and on the clean tree, and swept over 131,836 cells (`abcxz`, length <= 6, every
  startpos) with landproof's `_search` batch driver against libpcre2 10.46 (pcre2_ctypes).
  Results (`$PCREC_TMPDIR/scratch/pinproof/hunt.tsv`):

  | population | patterns | wrong patterns | wrong cells |
  |---|---|---|---|
  | plant route `pinned` | 228 | 135 | 255,368 |
  | of those, moved (clean `reverse-pass` 206, `end-minus-width` 6) | 212 | 135 | 255,368 |
  | of those, already `pinned` on clean (one-byte `(?<=a)`/`(?<=x)` beside `\|b*`, unprimed) | 16 | 0 | 0 |
  | clean tree, all patterns | 272 | 0 | 0 |

  Every wrong pattern has a multi-byte negative lookbehind gating every empty-path accept
  (`(?<!ab)`, `c*(?<!xa)`, `(?<=ab)c|(?<!xa)a*`, `(?:a|b)*(?<!xac)`). Every answer-free mover
  has an unconditional empty path (none of the 135 carries `|b*`; the `(...)?`/`(...)*` forms
  all pass). `(?:a|b)*(?<!xyac)` is answer-free only because the alphabet has no `y`. Wrong
  counts are 2,930 per two-byte context and 430 per three-byte one. A one-byte
  `(?<!a)`/`(?<!x)` is mechanism 4, not a checker: it stays on `end-minus-width` on both trees.
- With the change: `make strict` clean. `bash tests/lookaround/run_product_emit.sh` 22 passed /
  0 failed. `bash tests/codegen/run_search_pinned.sh` 17 passed / 0 failed (its §7 greps the
  assert's "P0 routing" text and the call `start_pinned_assert_routing(cx,`).
  `make test-plan-lint`, `make test-spec-history`, `make test-cloud-population` green.
- `make test-codegen` (the identity gate) at d039daeac: ONE red,
  `*** [Makefile:746: test-codegen] Error 1`, from [SABANCHOR] only: S223's anchor named the old
  call `start_pinned_assert_routing(cx, &job->dfa, job->dfa.s0)`. Every identity/byte check
  passed (943 PASS, 1 FAIL, run_group 21/22, the one failure being the [SABANCHOR] group). Fixed at
  ed7eda6f0: S223 re-anchored, `m6read_check_sab_anchors.py` 0 STALE. The default-path
  byte identity therefore stands from that run. The emitter change is a refusal predicate
  that emits no text, and the gate's artifact comparisons all passed. The green re-run of
  the whole gate is the branch make test (OWED, below). Log:
  `$PCREC_TMPDIR/scratch/pinproof/codegen.log`.
- `bash tests/mech/run_sabotage_matrix.sh S223 S4255 S4413` at ed7eda6f0's content:
  `== mech run COMPLETE: 3 rows (unexpected: 0, undetected: 0, unreached: 0, anomalies: 0 ...)`,
  all three DETECTED (S223 by run_search_pinned §7; S4255 compile failure; S4413 wrong answer).

## STATE AT HANDOFF

- STATE: delivered. Branch `lane/pinproof`, last code commit ed7eda6f0 (then this report's
  commit). Rulings file: empty at every read, so no R-n was applied.
- Outcome: the premise is REFUTED on primed machines. The decline is KEPT, the assert reads
  the primed fact, and S4413 is the pair plant. The general form (P3 over every
  start-index-column cell, REPLACING the decline; 77 of 228 hunt patterns would gain `pinned`)
  is PROPOSED, not built. Its trigger is a measured primed `pinned`-shaped pattern (D77).
- Validation COMPLETE except as below: strict, product_emit 22/0, search_pinned 17/0, mech
  3/3 DETECTED, anchors 0 stale. test-codegen ran red only on [SABANCHOR] (S223's anchor),
  which is fixed.
- OWED: the branch `make test`, queued as box-queue job `200-pinproof-test` (perfrun, owner
  pinproof, `not-before 2026-12-08T01:00` for the owner's 20:00-01:00 hold; cap 6755 s). It
  includes test-codegen, so it is the green re-run of the identity gate. Read it with
  `scripts/verdict` and expect no `*** [Makefile:N: test-X]` line.
- For the critic round: the shape of the new primitive (`dfa_start_beyond_seed`, the part of
  `dfa_start_from_context` that P3 does not cover) vs reading `pcrec_dfa_site_declines(fd,
  PCREC_DSITE_PINNED)`. The latter would share a source with the decline it guards
  (learnings §3), so it was not chosen.
