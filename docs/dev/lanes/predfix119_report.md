# predfix119 report: review r119 and first-build-engine (b) applied to the building-blocks decomposition; r119 filed

Lane predfix119 (opus), 2026-11-30, branch `lane/predfix119` cut from `lane/pred-rev28` at ca76f696f. Docs and the
lane's own evidence checker only: nothing under `docs/design/`, `src/`, `cli/`, `lib/`, `tests/` or `scripts/` was
edited. No build go; none needed.

## STATE AT HANDOFF

OWED: none

- DONE. Every r119 disposition ruled in the record ("2026-11-30 MANAGER — review r119 (predblocks1, the
  building-blocks decomposition): the dispositions, ruled; no owner words") and the owner's ruling
  first-build-engine (b) are applied to `docs/dev/pred/building_blocks.md` and
  `docs/dev/lanes/predblocks1_evidence/` (blocks.tsv, blocks_check.py, a new `needs_waivers.tsv`,
  blocks_check.out, CLAUDE.md). The review is filed as `docs/dev/reviews/2026-11-30-r119-predblocks1.md`, critic
  texts in `docs/dev/reviews/2026-11-30-r119-predblocks1/`, one line appended to `docs/dev/reviews/INDEX.md`.
- Rulings file `docs/dev/lanes/predfix119_rulings.md`: EMPTY at every read (launch, each commit, this report). Last
  R-n applied: none (no R-n was issued).
- Premise test held: at the branch tip before any edit, `blocks_check: 7 checks, 0 failed; plants 7/7 caught; OK`.
  Now: `blocks_check: 8 checks, 0 failed; plants 8/8 caught; OK` (exit 0).
- The owner's first-build-engine words are quoted word for word in section 1; the build-ownership part is quoted
  and carried as a PROPOSAL (builder column, "the phases are DEPENDENCY ORDER, not a schedule"; who orders shared
  work is an owner question, to be confirmed). Nothing in the document rules what he has not ruled.
- STOP RULE (a disposition its source does not fully support; applied as the source supports, reported):
  - FREEZE-1 as briefed ("label-test's edge moves to label-test-in-product") would close a cycle, because
    label-test-in-product depended on label-test. Applied as the draft's own alternative wording allows ("re-cut
    to label-test-in-product, or to a checker interface both serve"): label-test-in-product now depends on
    checker-product, label-tags-runtime, tagged-dfa-registers and set-value, not on label-test; label-test depends
    on label-test-in-product.
  - "The VM an opt-in": the record and the coordinator's mapping move only `vm-checker-call`. `vm-engine` (pcrec's
    existing VM) stays category 1, and `label-tags-runtime` no longer depends on it (its value is defined over the
    tag edges, computed by tagged-dfa-registers or, opted in, the VM). Whether he meant the VM engine itself to leave
    set 1 is listed OPEN, not decided.
  - COVERAGE-1's "yes" side said bare-condition-hole AND definition-scope would depend on match-so-far-zero; the
    definition-scope edge would close a cycle through the label hub, so only bare-condition-hole's edge is the "yes"
    consequence (section 9), and definition-scope's derived pair is waived SHARED.

## DISPOSITIONS APPLIED

Full per-finding lines are in the filed review, section "Dispositions as ruled, and where applied". Section numbers
below are the revised document's (BB).

| finding | ruled | applied |
|---|---|---|
| first-build-engine (b) | RULING | four blocks to category 1 (TSV); BB section 1 quote, sections 3, 4, 8 items 2, 3, 10 |
| build-ownership | PROPOSAL | TSV `builder` column (main / pred + one-line reason, checked by C7); BB sections 1, 2 item 8, 3, 7, 8 item 11, 9 |
| FREEZE-1 | FIX-NOW | label-test -> label-test-in-product; vm-checker-call category 2, the VM opt-in (see STOP RULE) |
| OWNERFIT-1 | NOTED | BB section 8 item 2 quotes lib/builtin/import "never a silent lift" |
| OWNERFIT-2 | FIX-NOW | lib-control -> label-test-in-product; BB sections 5, 8 item 2 quote "I don't want "when" to force vm" |
| OWNERFIT-3 | FIX-NOW | BB section 8 item 8 (effects-capture's category is his choice) |
| OWNERFIT-4 | FIX-NOW + owner question | BB section 8 item 3, section 11 (D193 items 1 and 6, D77, D153), section 9 who-orders-shared |
| OWNERFIT-5 | FIX-NOW | BB section 7 credits each pcrec row to its delivering block; TSV checker-product benefit |
| OWNERFIT-6 | FIX-NOW | TSV and BB section 7: "related, not the same thing" |
| OWNERFIT-7 | FIX-NOW + owner question | BB section 8 item 1 both sides; checker-product meaning (product edges keep the mark, the lane's reading); section 9 explicit-case-category |
| OWNERFIT-8 | owner question, reshaped | builder column; BB section 7, section 8 item 11 |
| OWNERFIT-9 + COVERAGE-7 | FIX-NOW | `state-cap-behaviour` (renamed), size policy OPEN as a set-1 question, pcrec's cap stated as a decline; checker-product depends on it |
| OWNERFIT-10 | DOC + PLAN | DOC: BB section 11 cites cond_family.md section 5 and says which order governs (who-orders-shared); PLAN part OPEN below |
| COVERAGE-1 | owner question | BB section 8 item 9, section 9 zero-in-set-one; waiver OPEN |
| COVERAGE-2 | FIX-NOW | edge dropped; waiver RULED; BB section 5 |
| COVERAGE-3 | DOC | braces partial (also hole-count); BB section 6 |
| COVERAGE-4 | FIX-NOW | BB section 2 item 4 (node only); and-in-hole and flags/in-filter one block each; four waivers RULED |
| COVERAGE-5 | DOC | BB section 8 item 7 |
| COVERAGE-6 | DOC | five pieces remapped (looped-compare to a noblock row, a ruled absence); label-test given core/conditions/form; pieceless blocks named (BB section 2 item 2) |
| RULING-1, -2, -5 | FIX-NOW | TSV statuses / reason; BB sections 4, 10.1 |
| RULING-3, -4, -6, -7, -8 | DOC | BB sections 4, 10.1, 10.2; TSV statuses |
| C8 | process change | blocks_check.py C8 + `needs_waivers.tsv` + plant_c8 (below) |

## WHAT MOVED

- Categories: 32 / 27 / 13 (was 29 / 30 / 13). In: tagged-dfa-registers, label-test-in-product,
  lookahead-obligation, lookahead-operator. Out: vm-checker-call (category 2, the VM opt-in).
- Renamed: state-budget-refusal -> `state-cap-behaviour` ("the defined behaviour at the cap").
- Phases (category 1, 13 deep, as before): checker-product 5 -> 6; the four new blocks at 6, 7, 7, 12;
  operand-context-check 6 -> 7; label-dag through bare-condition-hole unchanged (phases 7-13). First candidates unchanged:
  char-edge-case-mark, compile-error-refusal, expression-parser. "Two tracks meet late" still holds (at label-test,
  phase 10), on the node-only reading of resolve-then-insert.
- Edges: C8 added 16 (definition-scope -> set-value; operand-context-check -> hole-pattern; emptiness-equivalence ->
  expression-parser; group-questions -> condition-record, numeral-range-set; hole-count -> pattern-combinators;
  hole-value -> numeral-range-set; lib-derived -> runtime-compare; lib-natives-compile-time -> macro-call,
  hole-class; map-value -> lift-arrays; match-time-read -> condition-placement; metadata-index -> runtime-compare;
  single-value-functions -> numeral-range-set; symbol-params -> bare-condition-hole). Disposition edges:
  checker-product -> state-cap-behaviour; lib-control -> label-test-in-product; label-test -> label-test-in-product
  (replacing vm-checker-call); label-test-in-product -> tagged-dfa-registers, set-value (not label-test);
  label-tags-runtime loses vm-engine; lookahead-operator loses lookahead-obligation.
- Mapping: core/model/match only on priority-nfa (not mode-driver); and-in-hole only on checker-product;
  flags/in-filter only on explicit-case-at-place; braces also on hole-count; COVERAGE-6's five; label-test +
  core/conditions/form. Pieces named by blocks 229 + 105 noblock rows = 334.
- Partial pieces: 14 (was 16): + braces; - core/filters/family, core/patterns/lookaround (all category 1 now),
  core/holes/flags/in-filter (one block).
- Builders: category 1 main 15 / pred 17; category 2 main 6 / pred 21; category 3 pred 13.
- Checker: C7 checks the builder; new C8; 8 plants.

## OPEN

- Owner questions, stated both sides in BB section 9 (not ruled): explicit-case-category; zero-in-set-one;
  who-orders-shared (the manager's reading of "main might not agree with your priority list" = main orders shared
  work, to be CONFIRMED; D193 item 6 named, which would be superseded for those pieces).
- size-policy: now a set-1 question (by (b)), still unanswered; lockstep-or-lazy moves to category 1 if the policy
  makes it language.
- OWNERFIT-10's PLAN part: one declared unit table (depends, category, gate, builder, pcrec client) read by both this
  grouping and cond_family.md section 5; not done (a plan note for after he rules the grouping).
- Not asked, for the manager: whether "the VM an opt-in" moves `vm-engine` itself out of set 1 (the lane kept it).
- C8 observation: the label hub's pieces cite each other both ways (five pairs among label-dag, export-visibility,
  path-resolver, argument-labels), waived as read order; the hub may be one block rather than four.
- C8 waivers are the lane's judgement (85: READ 39, SHARED 30, LATER 10, OPEN 1, RULED 5); a reviewer may contest any
  READ or SHARED row; each names its piece in blocks_check.out's waived list.

## EVIDENCE AND COMMANDS

- `python3 -I docs/dev/lanes/predblocks1_evidence/blocks_check.py` (from the worktree root): last line
  `blocks_check: 8 checks, 0 failed; plants 8/8 caught; OK`, exit 0; output committed as `blocks_check.out`.
  C8 plant: plant_c8 drops a real edge the pieces support (it chose operand-context-check -> hole-pattern) and C8
  names exactly that pair. Manual checks in scratch (`/var/tmp/pcrec-pcrec/scratch/predfix119/t8/`): a stale waiver,
  a duplicate waiver, a bad class and a missing waiver each produced a C8 finding and the last line read FAILURE.
- The C8 derivation started at 116 pairs on the reviewed TSV (the critic's needs.py method, reproduced in scratch
  `derive.py`); the TSV edits are scripted in scratch `transform.py` (reads the reviewed TSV, writes the new one).
- `make -s test-plan-lint`: `PASS: plan.md lints clean`, checks failed 0.
- `make -s test-doc-lint`: checks passed 18, failed 0.
- `python3 -I scripts/pred_doc_lint.py`: `pred_doc_lint: checks passed 11516, failed 0` (one standing WARN L7 on
  parked.md's size, not this lane's).
- Commits on `lane/predfix119`: 9f75261d0 (TSV, checker, waivers), baf904335 (document), 0cd3095f4 (review filed),
  then this report.
