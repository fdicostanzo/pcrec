# Lane predfold1202b — the last six 2026-12-01 owner entries folded into the predicate documents (2026-12-01)

Branch `lane/predfold1202b`, cut from `lane/pred-rev28` at bd41c1d4e. Opus. Design only: nothing under src/ cli/
lib/ memfn/ tests/ scripts/ was edited.

## STATE AT HANDOFF

- DONE: all six folds, building_blocks.md's open-question lists and the carried blocks.tsv, the evidence model (the
  new chain head), the report.
- Rulings file `docs/dev/lanes/predfold1202b_rulings.md`: empty at every re-read (launch, each commit, before the
  report). Last R-n applied: none.
- Premise test: `scripts/pred_doc_lint.py` "failed 0" on the launch tree. predfold1202's model re-run on the launch
  tree was NOT byte-identical: one red, `FAIL SUCC1202: 10 differing, 5 undeclared`. Inside it, predfix141's
  CITES141 was red, `FAIL CITES141: every RULING entry of the range cited (11 to add, 0 without words)`: the record
  gained this batch's entries after predfold1202's tip. Declared LAUNCH in `predfold1202b_succ_decl.tsv`; the fold
  cures it (CITES141 passes at the tip).
- At the tip predfix141's ANSWERS141 is red instead, by the answer lines this batch's rulings moved (17 lines, each
  declared, with its reason); CENSUS141 stays red as predfold1202 declared.
- Final verdicts: `predfold1202b_model: 8 checks, 0 failed`; plants 8/8, each failing exactly its own check;
  pred_doc_lint "failed 0"; blocks checker "8 checks, 0 failed; plants 8/8 caught; OK"; `make -s test-plan-lint`
  and `make -s test-doc-lint` green.
- Next step: the manager reviews and merges.

OWED: none

## RULINGS FOLDED

Source: the record entries from "2026-12-01 OWNER RULING — export-choice" through "2026-12-01 OWNER — "pcrec.rx ?"
answered; nested-binding-list: agree, lower priority", each read whole.

- export-choice (a), with his two additions:
  - lib/builtin/export: open to ruled; `module: ?` to `module: pcrec`. `pcrec.export(sel)` exports the names the
    selector matches whole, less every `_` name (removed AUTOMATICALLY, even when matched);
    `pcrec.export(pcrec.everything)` gives every other name. His library shape (helpers, then one encapsulating
    binding such as `jsonl`, exported alone) is the worked example. (b) and (c) rejected.
  - core/modules/export: reading to ruled, the statement rewritten. The older reading "a file that exports nothing is
    a compile error" is replaced by the manager's: no export exports nothing, and importing from it is the error,
    naming the file. core/modules/map's `.` line and the errors index follow.
- `pcrec.everything` (his "a filter that matches everything ... use where wanted"): in lib/builtin/options/names
  (heading now "Option names, the selector and everything"), usable in any selector or wherever a filter is taken;
  the `_` removal is export's own rule. lib/builtin/warn names `warn.error(everything)` beside "no wildcard". No new
  piece or tag: the entry's tags name these three pieces.
- condition-group (a) and number-in-loop (the label), both CLOSED: core/conditions/quantified/group and
  core/labels/numbers/in-loop from open to ruled. The (b) runs are rejected witnesses in details. building_blocks.md
  section 10.1 loses the condition-group row. Section 10.2 now lists the five slugs as RULED.
- optional-general (a), refined; optional-label-general and optional-entry-edges both closed:
  - core/conditions/form/optional-general: open to ruled, the general case. `(h ?: <5)` = `(h = "0": <5)`.
  - core/conditions/form/optional-edges: open to ruled. The absent case is decided once at compile time:
    intersection, product, enumeration, or the compile error over an unbounded group with arithmetic. The
    can-never-hold warning (`pcrec.test.never`). The entry's runs printed, plus his example and the `< 8` contrast.
    Candidates (a) and (b) rejected.
  - core/conditions/form/optional-entry: the statement restated; the two "compile error for now" lines moved out as
    runs; the `!` identities qualified; a new line `(h ?: "x")`.
  - core/conditions/defaults gains the shorthand bullet. core/filters/complement's `(h ?: ~S)` is restated. The
    old "any part absent holds" candidate and its broken-identity line are history in core_details.
- `pcrec.rx` (the manager's answer, told under default-imports):
  - core/modules/default-set gains a bullet: one module tree, `pcrec.rx.digit`, `{*} := pcrec` gives `rx` bare.
  - library.md: `module: rx` becomes `module: pcrec.rx` (two pieces), and the header names it.
  - core/operators/statements and the syntax summary are updated to match.
- nested-binding-list (RULED, low priority):
  - core/modules/binding-list: nesting is pure sugar. `{*, {*} := rx} := pcrec` is the `range` clash, the worked
    example; `{*, {*, _ := range} := rx} := pcrec` or a rename is the fix.
  - core/modules/all-symbols: a name brought by two spreads is a compile error naming both, and "named entries
    override `*`" holds for explicitly written names only. The errors index gains the cell.
- The syntax-summary note (from the closing entry): a condition's `(… ?: …)` resembles PCRE's `(?:…)`; harmless,
  predicate code is not rx text (exception 1).
- `rulings:` items: 11 were added by `predfix141_evidence/add_rulings.py --apply` (the three RULING-titled entries).
  The `pcrec.everything` entry (3 pieces) and the pcrec.rx/nested entry (5 pieces; its section tag `lib/rx` read as
  lib/rx/classes and lib/rx/repeat) were added by hand (`fold1202b_details.py`), because their titles do not say
  RULING.

## MANAGER READINGS TESTED

- "a + 5 is 5..14, never < 4: always false, a can-never-hold warning" on his `[a = digit? ] ... (math.add(a,5)?: <4)`:
  SUPPORTED. OPTIONAL1202B runs his example as `[a = rx.digit?] ... (math.add($a, 5) ?: <4)` through libpcre2 and gets
  no holding subject: WHOLE ``, `2`, `3`, `9` FAIL / SEARCHED `9 2` FAILS / FIND-ALL `9 2 3` []. The `< 8` contrast
  holds on the absent label (WHOLE `x`, `2x` HOLD, `3x`, `9x` FAIL). It equals the regex form `(?<a>[0-2])?x`.
  - A finding on the way, filed as a DRAFT READING: his spelling `[a = rx.digit?]` labels `\d?`, so a is NEVER
    absent. It is the empty text when no digit matched, and `math.add` on it gives nothing. The absent label is
    `[a = rx.digit]?`. His example never holds under either reading.
- `(h ?: <5)` = `(h = "0": <5)`: SUPPORTED (the two lines answer alike; OPTIONAL1202B).
- The entry's pair runs, labels through a per-pass marker group in libpcre2: SUPPORTED. `((a, b) ?: ("5", "3"))` and
  `(a ?: "5", b ?: "3")` answer alike:
  - WHOLE: `5,3`, `,3`, `5,`, `,` hold; `,9` and `5,9` fail.
  - SEARCHED `5,9 ,9` gives `5,`@0.
  - FIND-ALL `5,9 ,9 5,3` gives [`5,`@0, `,`@4, `5,3`@7].
  - The answers equal the regex form `(?<a>5)?,(?<b>3)?`.
  - (c) adds `,9`, and holds `((a, b) ?: >= (5, 3))` on `4,` where (a) fails.
- The export selector is the selector family's member, and one selecting no name is a compile error: SUPPORTED as
  consistency only (EXPORT1202B, a model of the reading over a file's names, each row decided by a standing sentence).
- No export exports nothing, and an import from it is a compile error naming the file: UNTESTABLE (no matching
  involved). It is stated and placed in the grid, not derived.
- `pcrec.everything` is the same set as `/(?s:.*)/` over names: SUPPORTED (it matches every grid name, dotted warning
  names, `_` names and the empty name included).
- His library shape as the worked example: SUPPORTED. `export("jsonl")` exports `jsonl` only.
- `pcrec.rx` with `{*} := pcrec` gives `rx` bare, and `digit` bare needs `{*} := rx`: SUPPORTED (NAMEGRID1202B, 7
  cells, each decided by a standing sentence).
- His `{*,{*} := rx} = pcrec` "not today": SUPPORTED by the record. With `:=` it is now legal sugar and is the `range`
  clash (NAMEGRID1202B).

## ANSWERS CHANGED

- `(h ?: S)` where h's group meets S nowhere: before, it held on an absent h. Now it never holds, and the warning is
  `pcrec.test.never`. Old answer for `/(?<h>\d)?x/ & (h ?: "x")`: WHOLE `x` HOLDS / SEARCHED `3x x` `x`@1 / FIND-ALL
  [`x`@1, `x`@3]. New answer: WHOLE `x` FAILS / SEARCHED FAILS / FIND-ALL []. This case was never printed before; the
  model prints the old reading's answer.
- The `!` identities `!(h ?: S)` = `(h: ~S)` and `!(h: S)` = `(h ?: ~S)` now hold only where the group meets S and
  its complement, respectively. Every printed run meets both, so no printed answer moved.
- optional-edges: the candidate-(b) lines are replaced by the ruled answers:
  - the joint against a bound now FAILS `2,` (b held it); its FIND-ALL reports `,`@12 where (b) reported `2,`@11;
  - `,9` FAILS for `((a, b) ?: ("5", "3"))` (b held it);
  - the computed-value example moved from `< 10` to `< 3`, because over digits `< 10` parts nothing from (b).
- condition-group: `[h = rx.digit] ... ((h: <5))?` is a compile error. (b)'s WHOLE `7` HOLDS is the rejected witness.
- number-in-loop: the printed line is unchanged. Its candidates are retired.
- Each line is declared in the successor declarations; predfix141's ANSWERS141 is red with exactly those 17 lines.

## WHAT MOVED

- Base:
  - core.md: optional-entry, optional-edges, optional-general, defaults, quantified/group, numbers/in-loop,
    complement, statements, map, binding-list, all-symbols, default-set, export, errors, syntax summary.
  - library.md: header, export, options/names, warn, rx/classes, rx/repeat.
  - Details for each (slugs, rulings, rejected, readings, history). Slug `nested-binding-list` added on
    core/modules/binding-list.
- Status changes: from open to ruled: core/conditions/form/optional-edges and optional-general,
  core/conditions/quantified/group, core/labels/numbers/in-loop and lib/builtin/export. core/modules/export goes
  from reading to ruled. Status dates moved to 2026-12-01 on optional-entry, binding-list and all-symbols. parked.md
  is unchanged.
- docs/dev/pred/building_blocks.md: section 10.1 loses the condition-group row; section 10.2's list is restated. No
  block, edge or category moved. blocks.tsv (carried into this lane's evidence) has four status cells moved:
  condition-placement, defaults-optional, module-import and group-numbers.
- Evidence: docs/dev/lanes/predfold1202b_evidence/ (its CLAUDE.md lists the files) and a lane index line in
  docs/dev/history/claude_md/docs__dev__lanes.md.

## DRAFT READINGS ADDED

- A label over an optional pattern, `[a = rx.digit?]`, is never absent: it holds the empty text (regex's
  `(?<a>\d?)`). This is in optional-edges, marked a reading and run; it has not been put to him.
- A part present with a value outside arithmetic's domain gives nothing, and `?:` does not apply to it (`?:` covers
  absent parts only). This is implied by the ruled text and the arithmetic piece, and is not separately stated.
- What `.` reaches on an imported file is what its export selects (core/modules/export, a reading).
- `capture("h")` with `?:` is unchanged under (a), because the capture request's set is every value. This is the
  lane's reading; the library's capture runs did not move.

## OWNER QUESTIONS LEFT

- Is `export("_x")`, a selection that keeps nothing once `_` names are removed, an error? This is not stated; the
  model prints it UNDECIDED.
- How is an explicit default spelled for a part inside a computed value? The manager told him `($a = "0": …)`, which
  is not a legal default form today. No program is printed.
- `?:` over an unbounded group without arithmetic (a computed value by `join`, `length_of`, …): is it decidable or an
  error? Not stated.
- Should `math`, `assert`, `json` and `eval`'s `module:` fields become `pcrec.math` and so on, as `rx` did? The same
  one-tree answer would say yes. Only `rx` was folded, per the record; this is a manager form call.
- Unchanged and not ruled: restriction-limit-spelling; zero-bound-alone; tuple-parts; every "to confirm" reading.

## EVIDENCE AND COMMANDS

Run each from the worktree root:

- `timeout 900 python3 -I -B docs/dev/lanes/predfold1202b_evidence/predfold1202b_model.py` →
  `predfold1202b_model: 8 checks, 0 failed`. Committed as `predfold1202b_model.out`.
- `PREDFOLD1202B_SABOTAGE=sN` for s1..s8 → each prints `8 checks, 1 failed (<its check>)`. Committed as
  `predfold1202b_sabotage.out`.
- `python3 -I scripts/pred_doc_lint.py` → `failed 0`.
- `python3 -I -B docs/dev/lanes/predfold1202b_evidence/blocks/blocks_check.py --root .` → `8 checks, 0 failed;
  plants 8/8 caught; OK`. predfold1202's own BLOCKS1202 and CENSUS1202 still pass inside SUCC1202B.
- `make -s test-plan-lint`, `make -s test-doc-lint` → green.
- The successor (SUCC1202B): predfold1202_model.py differs from its committed .out in 26 lines, all declared. They
  are the chain's verdict lines plus the 17 answer lines ANSWERS141 reports as NEW/GONE.
- Edits: the base files were edited directly. Then `predfix141_evidence/add_rulings.py --apply` (11 items), then
  `fold1202b_details.py` (as applied; not re-runnable on the delivered tree).
