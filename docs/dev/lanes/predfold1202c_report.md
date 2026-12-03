# Lane predfold1202c — absent-domain re-greened, math/assert/json into `pcrec`, GENFORM-7 parked (2026-12-02)

Branch `lane/predfold1202c`, cut from `lane/pred-rev28` at 68a42968c. Opus. Design only: nothing under src/ cli/ lib/
memfn/ tests/ scripts/ was edited.

## STATE AT HANDOFF

- DONE: item 1 (evidence re-green), item 2 (math, assert, json into `pcrec`), item 3 (the GENFORM-7 parked piece).
- Rulings file `docs/dev/lanes/predfold1202c_rulings.md`: empty at every re-read (launch, each commit, before this
  report). Last R-n applied: none.
- Premise test (launch tree 68a42968c): pred_doc_lint "checks passed 12519, failed 0"; predfix142_model.py printed
  exactly `predfix142_model: 13 checks, 2 failed (SUCC142, DOMAIN142)`, DOMAIN142 `["sentence missing: The DOMAIN (the
  manager's reading, put t"]` and in its chain `FAIL CITES141: every RULING entry of the range cited (1 to add, 0
  without words)`. Both held, as the brief said.
- Final verdicts: `predfold1202c_model: 5 checks, 0 failed` (exit 0); plants 5/5, each failing exactly its own check
  (exit 1); pred_doc_lint "checks passed 12560, failed 0" (WARN L7: parked.md over its soft cap, as before);
  `make -s test-plan-lint` and `make -s test-doc-lint` green; the carried blocks checker "8 checks, 0 failed; plants
  8/8 caught; OK".
- Declared reds: predfix142_model goes red in SUCC142, DOMAIN142 and BLOCKS142. All 33 differing lines are declared by
  their own text in `predfold1202c_succ_decl.tsv`. The FAIL lines:
  - `FAIL SUCC142: 40 differing, all declared (its reds: SUCC1202B, INLOOP1202B, FOLDS1202B, BLOCKS1202B)`. The chain
    below differs only by the BLOCKS lines. CITES141 is green again (0 to add), so its launch red is gone.
  - `FAIL DOMAIN142: ["sentence missing: The DOMAIN (the manager's reading, put t"]`. That sentence was replaced by
    the ruled one in the manager's direct fold. Every run in DOMAIN142 is unchanged. DOMAIN1202C checks the ruled
    sentence instead.
  - `FAIL BLOCKS142: blocks_check exit 1` (and BLOCKS141, BLOCKS1202, BLOCKS1202B down the chain). C4: the new piece
    parked/ideas/absent-set is covered by no earlier table. Those tables are historical lane files, so they were not
    edited. The carried table `predfold1202c_evidence/blocks/` covers the piece (BLOCKS1202C).
- Next step: the manager reviews and merges.

OWED: none

## RULINGS FOLDED

- absent-domain (a), record "2026-12-02 OWNER RULING — absent-domain: (a), the values the label really takes in the
  pattern" (the manager had already folded it in 68a42968c). This lane added the missing citation at the entry's
  second tag. core_details core/conditions/form/optional-general now has a rulings item with his words verbatim, plus a
  history line. core.md optional-general gains one bullet: "any value their group could match" is the label's
  DOMAIN, ruled, homed in optional-entry, and the one form is parked/ideas/absent-set.
- The 2026-12-02 MANAGER entry's SETTLED item: "`math`, `assert`, `json` live in `pcrec` as `rx` does
  (default-imports (a)), folded next". Folded the way predfold1202b folded `rx`:
  - library.md: `module: math` became `pcrec.math`; `module: assert` became `pcrec.assert` (twice); `module: json`
    became `pcrec.json`.
  - library.md header: states the three homes; `eval` stays its own module.
  - library.md section lines (Arithmetic, Assertions, the json section): each names `pcrec.X`, bare under
    `{*} := pcrec`.
  - library.md: the stale "Reached by `assert := import("assert")`" is now "Reached through `pcrec`".
  - core.md core/operators/statements and core/modules/default-set: one clause each.
  - Details: a history line at lib/math/arithmetic, lib/assert/assert, lib/assert/each, lib/json/members and
    core/modules/default-set, each citing the MANAGER entry.
- Review r142 GENFORM-7, disposed PLAN: parked/ideas/absent-set added to parked.md, with its parked_details entry.
  Its source is the review and the optional-general ruling (absent-domain is cited too). The piece states the
  general form verbatim, the three facts it unifies, and the three UNLOCK / TRIGGER pairs as the review lists them.
  It is NOT folded into core.md as a rule (GENFORM1202C checks that core.md does not carry it).

## MANAGER READINGS TESTED

- (R1) Under absent-domain (a), an absent `\d\d` number takes only values the label holds, and the number domain
  excludes `00`..`09`, so the printed "Two digits" line stands unchanged: SUPPORTED. DOMAIN1202C computes the domain of
  `(?<a>\d\d)?x` through libpcre2: "`(?<a>\d\d)?` domain: 100 texts 00..99; numbers among them: 90 (10..99)". It
  reproduces the printed line byte for byte: "Two digits: WHOLE `x` HOLDS, `10x` HOLDS, `05x` FAILS, `11x` FAILS /
  SEARCHED `05x x` `x`@2 / FIND-ALL `05x 11x 10x x` [`x`@2, `x`@6, `10x`@8, `x`@12]". The number-domain sentences
  (core/values/number-domain: canonical, no leading zeros; a member outside is removed) are present. predfix142's
  DOMAIN142 shows the reading that parts them: "the isdigit() reading on `05x`: HOLDS (the number domain: FAILS)".
- (R2) Moving math/assert/json into `pcrec` changes no printed answer, only spellings: SUPPORTED. MODULE1202C compares
  every printed answer line at 68a42968c and now: "core.md: 632 answer lines at 68a42968c, 632 now, 0 differing";
  "library.md: 110 ..., 0 differing"; "parked.md: 1 ..., 0 differing". No printed program needed a respelling (see
  WHAT MOVED).

## ANSWERS CHANGED

None. No printed answer line moved in core.md, library.md or parked.md (MODULE1202C R2, above). The new parked piece
prints no run line (`modes: n/a`). The seven lines GENFORM1202C reproduces from one D-entry are unchanged lines of
core/conditions/defaults and core/conditions/form/optional-entry.

## WHAT MOVED

- core.md: optional-general's new bullet (the domain's home, the parked form); statements and default-set clauses on
  `pcrec.math` / `pcrec.assert` / `pcrec.json`.
- library.md: the header, the four `module:` lines, three section lines, and the assert "Reached through" bullet.
- parked.md: the new piece parked/ideas/absent-set.
- Details: core_details (an optional-general rulings item and two history lines), library_details (four history
  lines), parked_details (the new entry).
- docs/dev/pred/building_blocks.md: a CARRIED paragraph. The data is now `predfold1202c_evidence/blocks/` (one noblock
  row for parked/ideas/absent-set, extending defaults-optional; `assert`'s reason cell names `pcrec.assert`).
- Spelling census (`predfold1202c_evidence/census.tsv`, launch -> tip):
  - module lines: math 1 -> 0, assert 2 -> 0, json 1 -> 0; pcrec.math 0 -> 1, pcrec.assert 0 -> 2, pcrec.json 0 -> 1.
  - library.md `import("assert")`: 1 -> 0.
  - answer lines using a bare member: core 28 -> 28, library 2 -> 2.
  - Bare members in prose: core 82 -> 83, library 34 -> 35. Each is the new bullet's `math.add` / `assert.same`,
    shown as the bare form under `{*} := pcrec`.
  - library_details `import(...)`: 2 -> 3. The new history line quotes the retired sentence.
- Respelled programs: none. The census found no printed program using `math` / `assert` / `json` without
  `{*} := pcrec` in force, because every printed program assumes the line (core/modules/default-set, ruled). The one
  reach that bypassed `pcrec`, `assert := import("assert")`, was a prose sentence, now restated.

## DRAFT READINGS ADDED

- parked_details parked/ideas/absent-set, readings: "the three facts follow from the one form (D = {v}, D = domain,
  D empty) — SUPPORTED as run". GENFORM1202C runs one D-entry (present: in S; absent: some member of D in S) through
  libpcre2 with the label read through a per-pass marker. It reproduces "The entry `?:`", "The plain entry", "The
  default inside the set", "Under `!`", "No value of the group in the set", "Its not, the plain entry", and the
  defaults line `(h = "x": ~<5)`.

## OWNER QUESTIONS LEFT

Not ruled, kept as they are and not applied: tuple-parts; zero-bound-alone; restriction-limit-spelling; the
explicit-default spelling inside a computed value (queued for the spellings pass).

Manager form calls noticed, not decided here:
- Should `eval` (still `module: eval`) also move into `pcrec`? The SETTLED item names only math/assert/json.
- r142 GENFORM-7 also lists "a line in `every`'s piece on its item-form `?:` equivalence". The piece notes it as not
  applied.

## EVIDENCE AND COMMANDS

Run from the worktree root:
- `timeout 900 python3 -I -B docs/dev/lanes/predfold1202c_evidence/predfold1202c_model.py` gives
  `predfold1202c_model: 5 checks, 0 failed` (committed: `predfold1202c_evidence/predfold1202c_model.out`).
- `PREDFOLD1202C_SABOTAGE=sN` for s1..s5 (committed: `predfold1202c_evidence/predfold1202c_sabotage.out`). Each run
  exits 1 with only its own check FAIL:
  - s1: SUCC1202C, 1 undeclared.
  - s2: DOMAIN1202C, not cited at optional-general.
  - s3: MODULE1202C, module lines.
  - s4: GENFORM1202C, the `?:` and `!(h ?: <5)` lines differ.
  - s5: BLOCKS1202C, exit 1.
- `python3 -I -B docs/dev/lanes/predfold1202c_evidence/census.py 68a42968c WORKTREE` reproduces `census.tsv`.
- `python3 -I -B docs/dev/lanes/predfold1202c_evidence/blocks/blocks_check.py --root .` gives "8 checks, 0 failed;
  plants 8/8 caught; OK" (committed: `blocks/blocks_check.out`).
- `python3 -I scripts/pred_doc_lint.py` gives "checks passed 12560, failed 0". `make -s test-plan-lint` and
  `make -s test-doc-lint` are green.
- Record lines read: "2026-12-02 OWNER RULING — absent-domain: (a), ..." and "2026-12-02 MANAGER — predfold1202b
  merged; ..." in docs/design/plan_row_bodies/COND-FAMILY.md; review docs/dev/reviews/2026-12-02-r142-predfold1202b.md
  "General form + unlocks (GENFORM-7)" and its RULED section.
- Edits: `fold1202c_apply.py` (record). After it ran, two hand fixes were made: the optional-general history line was
  moved after predfold1202b's, and the default-set history line was joined onto one line. The parked piece and its
  details entry were appended by heredoc. `blocks_fold1202c.py` did the blocks carry and the building_blocks.md
  paragraph.
