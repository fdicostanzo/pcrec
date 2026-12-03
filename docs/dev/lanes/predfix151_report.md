# predfix151 — review r151's dispositions applied; review r151 filed; R-1..R-3 folded

## STATE AT HANDOFF

STATE: done. Branch lane/predfix151 (cut 36aeb4c3a from lane/pred-rev28; lane/pred-rev28 merged in twice for the
record entries of R-1..R-3, at 5c8a1c3f2/167b98fdd and 1b4d7067e). Last rulings-file entry applied: R-3. Every r151
disposition item applied (F1-F12); the three asks marked pending or, where ruled during the lane, applied (R-1
bare-name-conditions). pred_doc_lint "checks passed 13227, failed 0"; `make -s test-plan-lint` and
`make -s test-doc-lint` green; predfix151_model "19 checks, 0 failed"; 19 plants, each failing its own check only
(predfix151_sabotage.out). Premise at the cut verified: pred_doc_lint failed 0; predfold1202h_model "12 checks, 0
failed". Owed runs: none.

## RULINGS FOLDED

- R-1 bare-name-conditions RULED (record "2026-12-02 OWNER RULING — bare-name-conditions: agree with the table"):
  core/conditions/form's ruled table (left of `:` the placement, a binding-only name an error, both the placement,
  the own name inside `[x = …]` its own placement as the condition written outside; on the value side a label-only
  name its pattern, a binding its value, both the clash error, the own name recursion under construction); the value
  side added to lib/builtin/pattern, core/operators/statements, syntax-summary exception 2 and the errors row; flow's
  own-name bullet; the lines "A label's pattern on the value side" and "Its text on the value side" printed (re-run:
  equal to the manager's runs). The pending bullet that stood there before is gone.
- R-2 (record "2026-12-02 MANAGER — `(x: …)` vs `($x: …)`: a told statement WITHDRAWN (`?:` is legal on `$h`)"): at
  core/conditions/form/value-left, the manager's reading `($h ?: S)` answers as `(h ?: S)`; the label form's alone: a
  default, paths, `@h`; three lines, the record's table plus the `($h ?: <5)` row (re-run, the absent case derived).
- R-3 optional-on-always-set RULED: the warnings row `pcrec.default.unused` and its sites (optional-entry, defaults,
  match-so-far) generalized, `$0` its first case; the line "On a label always set" (both forms re-run, equal).
- r151 dispositions (the manager's, record "2026-12-02 MANAGER — review r151 (predfold1202h): dispositions ruled;
  reading (3) withdrawn; label-rhs-binding and clash-spread-names to ask"): F1-F12 as WHAT MOVED says.

## MANAGER READINGS TESTED

- F10, reading (3) WITHDRAWN; a bare label is the one-step path so core/labels/paths/placed-part applies: RUN.
  `[x = /(?<d>\d)/] .. x & (d: <5)`: WHOLE `37` HOLDS, `73` FAILS / SEARCHED `73 37` `37`@3 / FIND-ALL `37 73 41`
  [`37`@0, `41`@6]. The bare `d` reads the GROUP's d (the first digit): the copy's labels sit behind its gate, and a
  read never passes a gate when a direct setting is beside it (core/labels/rule/gate-beside-optional). PCRE's
  `(?<x>(?<d>\d))(?&x)` gives the same answers. Had `d` read the copy's setting (the last mention), the answers would
  be `37` FAILS, `73` HOLDS. The capture witness `(?<x>(?<d>\d)+),(?&x)` was re-run only as PCRE's contrast (rc 3,
  d = `2`).
- F4, what a bare label shares with PCRE's call and where it differs: RUN in libpcre2 (both option sets).
  `(?<x>ab),(?i)(?&x)` WHOLE `ab,AB` FAILS, where pcrec places `(?i:ab)` and HOLDS.
  `(?J)(?:(?'x'a)|(?'x'b))(?&x)` gives `ab` FAILS, `ba` HOLDS, `aa` HOLDS: PCRE's call takes the first group, where
  the union of the two patterns would also take `ab`.
- F8 (a bare label nested in a placed group is resolved statically; a cycle of labels and a forward use are
  under construction): STATED. The forward call `(?&x),(?<x>\d+)` holds in PCRE.
- F9, the three edges: RUN in PCRE. The lookbehind case is a compile error, "length of lookbehind assertion is not
  limited". Left recursion is a run-time error, "nested recursion at the same subject position".
- R-2 `($h ?: <5)` = `(h ?: <5)`: SUPPORTED (OPTDOLLAR151), equal to the record's table.

## ANSWERS CHANGED

- One answer moved. In the bare-name grid, the cell for a name that is both a label and a binding, used on the value
  side, is now the clash compile error, by R-1. At the cut that cell was the binding with `pcrec.label.hidden`
  (`/(?<h>\d)(?<s>\d)x/ & (h: s)` with s := `/[0-4]/`). This came from predfold1202h's model grid; no document line
  printed that cell.
- R-1 decided three grid cells that were UNDECIDED. The value side with a label-only name is its pattern (a line is
  printed). The own name left of `:` is the condition written outside. The own name on the value side is recursion,
  under construction.
- No printed answer line changed anywhere. The nine written-out lines are marked, not changed.

## WHAT MOVED

- F1: nine written-out `[A = A]` lines in argument-default and shorthand-outside are marked "(contradicted pending
  label-rhs-binding)" and keep their answers. Also marked: a bullet in argument-default, `[=year]` in
  core/labels/paths, the four-forms table row, and the clash bullet's pending clause.
- F2: "a label written in the definition (a part label or a named group; the manager's reading …)" now stands at
  the five sites (pattern ×2, default-set, the errors row, syntax-summary).
- F3: default-set's clause is marked a reading, pending clash-spread-names. In all-symbols: "a warning, or in pattern
  position the clash error".
- F4: the subroutine-call bullet now says what a bare label shares with PCRE's call and where it differs.
- F5: "the reading inside (a), taken with it" at export, import and map, and in the four details rulings items.
- F6: these details items are marked `[RULED 2026-12-02 by …]`:
  - the two rule-stating items (core/modules/names, lib/builtin/pattern: bare-label-pattern; no-go-back:
    rx-skip-scope OPEN);
  - the three namespace-construction "queued" items, fixed in passing.
- F7: the flow wording; the warnings history wording.
- F8 and F9: new bullets in lib/builtin/pattern; the errors index bullet.
- F10: two bullets replace reading (3) in lib/builtin/pattern; a new line, "A label read beside the copy".
- F11 and F9 PLAN: plan lines in lib/builtin/pattern's details readings.
- F12: (a) noted as taken by F10. (b), (c) and (d) are parked as parked/ideas/recursion-kinds, namespace-node and
  skip-warning-site, with the critics' triggers word for word.
- "placement" census: one pattern-sense use was removed ("label the placement to read anything"). Every other use is
  his sense, his quoted words or a record title (PLACEMENT151 table).
- Review filed: docs/dev/reviews/2026-12-02-r151-predfold1202h.md (with its "Dispositions RULED" section), the
  critic files in the directory of the same name, and an INDEX line.
- Every touched details entry gains a history item and the in-range citations (6 record entries, 19 tags).

## DRAFT READINGS ADDED

- This lane's application of F10 (in lib/builtin/pattern's details readings). core/labels/rule/gates defines a gate
  as a crossing into ANOTHER definition's text, and a bare label's copy crosses none. So the copy's gate is
  placed-part's, by the F10 reading. I judged this decided by placed-part plus gate-beside-optional, but it rests on
  that reading.
- `[y = x]` then `y.d` reads the copy's labels: not run.
- F11 site lines: these are my drafts of the manager's readings, not run.
  - The hole `${x}` is UNDECIDED (bare-name-in-hole).
  - An rx-typed argument is pattern position.
  - A label the definition does not write is label-reference's compile error.
- F12 (b)-(d): the critics' readings, kept in the parked pieces.

## OWNER QUESTIONS LEFT

- label-rhs-binding (F1): in a label slot's right-hand side, is a bare name that names a binding in scope the binding?
  Today the written-out `[A = A]` is by the letter both the clash and own-name recursion.
- clash-spread-names (F3): do names spread in by `{*}` clash with a label?
- bare-name-in-hole (F11): is a bare label in `${x}` its pattern? Asked later.
- binding-own-name (F9): what does `A := "a" .. A? .. "b"` mean? Asked when recursion's meaning is built.
- Still NOT RULED and unchanged: tuple-parts, zero-bound-alone, restriction-limit-spelling, and the explicit-default
  spelling inside a computed value.
- bare-name-conditions is no longer open: it was RULED during the lane (R-1).
- F6 PLAN, the fold brief template's census line, and the EXPANSIONS process lesson: both go to main; nothing for
  this lane to do.

## EVIDENCE AND COMMANDS

- Model: `timeout 900 python3 -I -B docs/dev/lanes/predfix151_evidence/predfix151_model.py` (run from the worktree
  root). Last line: "predfix151_model: 19 checks, 0 failed". Output: predfix151_model.out.
- Plants: `PREDFIX151_SABOTAGE=sN`, s1..s19. Each fails exactly its own check, rc 1 (predfix151_sabotage.out).
- Successor chain: SUCC151 re-runs predfold1202h_model. Its 6 reds (SUCC1202H, BARE1202H, CAPCOPY1202H,
  READINGS1202H, NAMESPACE1202H, NAMEGRID1202H) are each declared by their own text in predfix151_succ_decl.tsv.
- Lints: `python3 -I scripts/pred_doc_lint.py` ("checks passed 13227, failed 0"); `make -s test-plan-lint` and
  `make -s test-doc-lint` (both failed 0).
- Edits: fold.py, details_fold.py, rulings_fold.py and rulings_fold2.py in predfix151_evidence/ (see its CLAUDE.md).
