# u2e2b1fix report: review r170's FIX-NOW set for [CHECKERS] U2e-2 step 1

Lane u2e2b1fix (opus), 2026-12-04. Branch lane/u2e2b1fix = lane/u2e2b1 d9786acc8 + the lane/rxtfix3 merge e59931999,
then the commits below. Review: docs/dev/reviews/2026-12-04-r170-u2e2b1.md and its "Manager rulings" 1-5. Build go:
owner 2026-12-04 "u2e2-build: go". Every change is DEFAULT BYTE-IDENTICAL by design (no abi bump); the evidence is
under Gates. Scratch (not committed): `$PCREC_TMPDIR/scratch/u2e2b1fix/` (the base build `ref/`, `plant.sh`, the
plant trees `p*`, the job scripts `jobs/`).

## Premise test

- CHECKSNEW-4 REPRODUCED on the unmodified branch: a full product_check run printed
  `PASS: reach agreement: 154 checkers, ... (5 wider in bytes, floor 0; U2e-2 R4)` (rc 0, 791 PASS / 80 NOTE).
- `make test-codegen` on the unmodified branch was NOT green: `[SABANCHOR] ... STALE ANCHORS: 1`,
  `S3654_part_forms_copy_refusal_neutered.sh src/core/compound.c SITE 2: ANCHOR NOT FOUND`
  (21/22 scripts passed). Cause: rxtfix3's last commit f03e1ee54 removed the backticks around `(?&d)` from the
  anchor (the field validator refuses an unescaped backtick), so the anchor stopped matching the source. Fixed in this
  branch (4121c35a9): the backticks kept, escaped. The manager was told mid-lane; no ruling came back, so the fix stands.

## Fixes by finding

| finding | commit | the plant that proves it red | result |
|---|---|---|---|
| CHECKSNEW-4 (floor read a per-case flag) | 6d68300f4 | S3996 (character reach recorded as byte reach) | was PASS "0 wider, floor 0"; now `FAIL: reach agreement: 0 of 154 checkers disagree (first -); 0 wider in bytes (floor 4)`. Clean: 5 wider, floor 4; collide: 0 wider, floor 0 (no CK_UTF8 case) |
| CHECKSNEW-3 (decline column ROLE unchecked) | c35a02dc0 | new S4020 (pinned role -> CDR_NONE); also rev-end -> SEL, landing role dropped, reseed -> JOB_DFA (scratch plants on a git-initialised copy of src/) | each `FAIL: decline roles: PCREC_DSITE_... (want ...)`; all four were green before. S4002's SAB_REACH_POP re-aimed at the `colreads` clause it turns red |
| CHECKSNEW-2 (a) VALUE dead arm vacuous for measures | 33563f0bb | new S4021 (the one harness read of `measures` removed) | was green; now `FAIL: harness_levers: dead lever: VALUE row MEASURES ... read through no harness pointer` |
| CHECKSNEW-2 (b) self-test plant red by another clause | 33563f0bb | mutants of the check: VALUE arm reverted to bare `->`, BIT arm off, duplicate clause off | each reds the self-test (`... not caught by its own clause alone`); plants read relative to the tree's own lines |
| CHECKSNEW-2 (c) duplicate spellings green | 33563f0bb | `"no-min-width"` respelled `"product"` in a .def copy | `FAIL: harness_levers: spelling "product": two lever rows` |
| CHECKSNEW-6 (no row for attempt-look) | a7c72241e | new S4022 (the `attempt-look` row deleted) | through the core section's own loop: 9 of 22 byte-identical (want 22), 13 "moves under the lever" lines; clean 22/22 |
| CHECKSNEW-5 (S4005 undeclared compile catch) | d52c13bae | S4005 itself (unchanged plant) | `SAB_EXPECT=COMPILE-CATCH`, harness arm scoped to tests/lookaround/lookahead.rxt; field validation OK; verdict owed in 291 |
| CHECKSMOVED-1 S3891 | d52c13bae | S3891 narrowed (`DFACT_PRIMED \| DFACT_TAGGED`) | product_check rc 1, 54 FAIL lines, all "decline site cover-accept reads the wrong fact" |
| CHECKSMOVED-1 S3685 | 9957c9090 | S3685 narrowed to the start-anchor row's new `mask` cell | `(*UCP)^\bfoo -e utf8`: internal error (its witness); `(*UCP)(?<=ab)\bc --harness=product` keeps the product refusal (the sibling no longer dropped) |
| MEMSTRUCT-5 (raw malloc across a longjmp) | 617304410 | a `pcrec_ctx_fail` planted after the helpers' allocations, case `ab(?=cd)$\|abcd` under valgrind | base: 12 B definitely lost (rc 9); fixed: 0 B (rc 1, the planted FAIL). Clean witness and `optdecline` under valgrind: 0 errors |
| MEMSTRUCT-3 (island table did not answer its slot) | 9957c9090 | S4006 re-anchored on the new row (`(?<=ab)\bc` under both levers -> RX_DFA_SCAN "char-step") | `mask` column, fallback `{ ISLAND_WHY, NULL, ENGM_DFA }`, `ix_none` deleted, the three ternaries gone |
| MEMSTRUCT-2 (WHY walk pointer compare) | 9957c9090 | structural (no check): identity spot below | `EngineAnalysis.why_from_walk`; the walk reads the column |
| MEMSTRUCT-4 (i) (punned closure) | 9957c9090 | structural: identity spot below | typed `ProductLbSeen { Ctx *cx; bool lb; }`; `AttemptLook` deleted |
| MEMSTRUCT-6 (a) (side effect in a condition) | 2315bb54c | CLI old vs new, both binaries: `--harness=bogus/product/span-head=x/restore=zz/` (empty), `--bogus` | all SAME (rc + stderr); the unknown-option refusal is one helper `cli_unknown_option` |
| MEMSTRUCT-6 (b) (two gotos into the pool loop) | 617304410 | full product_check and collide output, before vs after | byte-identical (cmp SAME, 791/80 and 770/80); the function-local `static idx[]` went with it |
| MEMSTRUCT-1 (measures value owner; parser exits) | 2315bb54c | `--harness=measures=/nonexistent` | rc 2 -> 1 (the parse contract); a loaded set's artifact SAME; lifetime stated at the loader, the parser and the .def's VALUE kind |
| CHECKSNEW-1 (DOC) | 693bfc899 | none (doc) | S3999's header names that DETECTED is half (1)'s and that the composed witness is the two `- 0` decline-set rows |
| CHECKSNEW-7 (ruling 2: a named line) | d15d8d32c | S3991 (re-anchored on `pool_open`) | was rc 0 with pin-only red; now `FAIL: extra subjects: simulated for 0 of 1 cases with one`, product_check rc 1. Pins 791 -> 792, collide 770 -> 771 |
| (base) S3654 SITE 2 stale anchor | 4121c35a9 | anchor check | `m6read_check_sab_anchors.py` rc 0 |

## PLAN rows written

- checkers.md carried table: PRODUCT-NODE-RECORD (IDENTITY-1 + MEMSTRUCT-4 (ii)): one per-pattern record
  {first product node, first product lookbehind} and one "outside lookaround bodies" walker; trigger: the next asker.
- plan.md [SAB-WITNESS-LINE] (CHECKSNEW-1/-7's general form): a sabotage-row field naming the witness LINE.
- plan.md [STRICT-HARNESS] (MEMSTRUCT-6's gap): `make strict` compiles cli/main.c without -DPCREC_HARNESS.
- `make -s test-plan-lint`: PASS (466 rows, 0 violations; 45 selftest plants).

## Gates

- `make strict`: clean (whole tree, -Werror -Wshadow). cli/main.c also compiled by hand with and without
  -DPCREC_HARNESS under -Wall -Wextra -Wshadow -Werror: clean (the [STRICT-HARNESS] gap, closed by hand only).
- `make test-core` on the final source tree: 24 passed, 0 failed (product_check 792/80, collide 771/80, decline
  roles, harness_levers, attempt-look 22/22).
- `python3 scripts/m6read_check_sab_anchors.py`: rc 0, 1620 rows (1693 anchor sites), no stale anchor.
- Field validation (VALIDATE_ONLY) of every new and changed row: OK.
- Default identity, select_engine/cli: a 24-case spot vs the base build `ref/` (e59931999): island refusals and
  admissions, attempt-look shapes under `--harness=product`, WHY moves, `--engine=dfa` refusals; artifact, header,
  stderr and rc compared: 0 diffs. The full emit sweep is OWED (292 below).
- OWED (queued, not waited for): `290-u2e2b1fix-test` (make test), `291-u2e2b1fix-mech` (S4020-S4022, S3990-S4006,
  S3685, S3891, S3654), `292-u2e2b1fix-sweep` (emit_sweep.py `--ref e59931999`, streams c-default, c-vm, emit-ir,
  composition, facts, emit-ir-auto, stderr; DECLARED movers: none). Logs: each job's run dir under
  worktrees/.boxqueue/ (`scripts/boxqueue status`); the sweep's movers file
  `$PCREC_TMPDIR/scratch/u2e2b1fix/sweep_movers.txt`.

## STATE AT HANDOFF

STATE: delivered, validation owed. Every FIX-NOW finding, the DOC item, ruling 2 and the three PLAN rows are
committed on lane/u2e2b1fix (12 commits after e59931999), plus the S3654 base-anchor fix. Sabotage ids used:
S4020, S4021, S4022 (S4023-S4029 unused). Rulings file u2e2b1fix_rulings.md: empty at every read (no R-n). OWED
keys: u2e2b1fix-test, u2e2b1fix-mech (the brief's) and u2e2b1fix-sweep (the identity proof). For the r170b closure
check: the plants for CHECKSNEW-2/-3/-4/-6 are rows S4021, S4020, S3996, S4022 (plus the scratch mutants above), and
the select_engine identity is the 292 sweep. Not done: nothing from the FIX-NOW list.
