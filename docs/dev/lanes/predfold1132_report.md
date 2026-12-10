# Lane predfold1132 — three night rulings folded (settings-counted-where-set, reference-forms, resolve-then-insert)

Plan row [COND-FAMILY], DESIGN ONLY. Branch lane/predfold1132, cut from lane/pred-rev28 at af66eb13a. Sources: the
record docs/design/plan_row_bodies/COND-FAMILY.md at af66eb13a (its last eight entries), review r115's GENERAL-3,
GRID-5 and GENERAL-6, and the rulings file docs/dev/lanes/predfold1132_rulings.md.

## STATE AT HANDOFF

OWED: none

- Rulings file: empty for the whole lane. It was re-read before each commit, before each run over two minutes, and
  before this report. The last record entry applied is "2026-11-28 OWNER RULING — resolve-then-insert".
- Premise: at af66eb13a predfix115's model re-ran in full to `predfix115_model: 10 checks, 0 failed`.
- Order of work: (a) the premise; (b) the census at af66eb13a, committed (8decbc458) before any document edit; (c) the
  fold (12ebd2d9d, be9fd273b, 79564a6a2); (d) this report and the evidence (the last commit).
- At the tip: `pred_doc_lint` failed 0; `make -s test-plan-lint` and `make -s test-doc-lint` are green; the model's
  verdict is in EVIDENCE AND COMMANDS.
- No unit had to stop: neither (A) nor (B) moves an answer (SWEEP1132: every kept line keeps its verdict).

## RULINGS FOLDED

- **settings-counted-where-set** ("agree counted where set"). core/labels/paths/binding-prefix now counts a body's
  placements as settings, which replaces "counted in the TEXT". Three `twice(A)` lines are printed and RUN: the plain
  read (`twice(A) & (A.d: <5)`, the last), the group question (`twice(A) & some(@A.d, <5)`, both) and the index
  (`twice(A) & (A.d[1]: <5)`, the first). warning-count is now RULED, with its statement rewritten. Pointers were
  added in call-prefix, argument-default and label-variables, where two `D(x=)` lines are RUN. lib/counting/some and
  core/labels/flow cite the ruling. The GENERAL-2 sites are all on the one count.
- **reference-forms** ("agree with lean and sentence"). core/operators/bindings/reference-call quotes THE SENTENCE
  and its three lines. Six lines are printed and RUN:
  - a path: `[d = isodate] & small(d.year)`;
  - its error twin: `small(d.yr)`, the read's own error;
  - passed on: `[d = digit] & fwd(d)`. The record's wrapper `R2` is renamed `fwd` in the base, because the lint reads
    `R2` as a review id;
  - a symbol's name: `S(x=) & big(x)`;
  - its error twin: `S(_=) & big(a)`;
  - through a body placing it twice: `twice(A) & anysmall(A.d)`.

  GRID-3 (d) stays OPEN. It carries the manager's reading (where the error is reported), marked as such. Pointers
  were added in reference, forwarded-place and label-variables.
- **resolve-then-insert** ("yes"). There is a new piece, core/holes/resolve ("Resolve, then insert"). It states the
  principle ONCE, quotes the five lines (line 3 verbatim in its details entry) and his principle words, and prints
  four lines: two complements, regex text, and the compile error `/(?i)${/([a-z])\1/ & /[a-z]{2}/}/`.
  - core/holes/flags/in-filter is restated under the ruling. "Each side takes the flag first" and the warning
    `pcrec.flags.filter` move to `rejected:`, and the warnings-table row is removed. hole-flags STANDS.
  - lib/modifiers/any-case is RULED and `defined: language`. Its three table rows are printed with their ruled
    answers: row one the body column, rows two and three the native column. The Native line is dropped with the
    native.
  - Pointers were added in core/holes/flags, and-in-hole, core/operators/bindings, complement and operand-context
    (his `\b` words).
  - The superseded readings of in-filter and any-case are marked SUPERSEDED, each with its reason.
- **Unit (A)**, GENERAL-3 + GRID-5: one bullet in core/labels/rule/gates, "A LEVEL AND ITS NAMES", marked "the
  manager's assembly of the rulings it cites". Pointers replace the restatements in argument-place, caller-label,
  two-caller-names and reference.
- **Unit (B)**, GENERAL-6: one bullet in core/labels/flow, "THE LAST PLACEMENT". It quotes his "one rule for a read
  whichever way it is spelled" and is marked as the manager's assembly. Pointers replace the restatements in the
  prefix bullet of flow, argument-default, label-variables, one-use-read, reference and reference-call.

## MANAGER READINGS TESTED

- A symbol placed twice gives two settings: SUPPORTED, RUN (RULE1132: `D(x=)`, plain read the last, group question
  both).
- `@n` of a reference sees the settings where they are set: SUPPORTED, RUN (`twice(A) & anysmall(A.d)`).
- `A.d[2]` over `twice(A)` is the second placement: SUPPORTED, RUN (`A.d[1]` the first).
- "Widening by case" means some re-casing is a member: adopted as RESOLVE1132's rule. It reproduces the record's
  pasted result-first table on all 13 rows (RECORD1132), and the 4 of 781 texts where `x(?!ab)..` parts.
- The meaning of "regular" (every side of `&`/`~` has an automaton: no backreference, no test on a label's value, no
  lookaround preventing one): stated as the manager's reading. The backreference is RUN; the other two kinds are
  UNTESTED.
- The line-4 error arises only under an explicit `i`/`-i`: SUPPORTED, RUN. The same `&` with no flag is legal and
  gives `aa` HOLDS, `ab` FAILS.
- "Bound in a library" and "Written in the hole" keep their answers: SUPPORTED, RUN (RESOLVESWEEP1132, result mode).
- Labels keep the stretch's own text: UNTESTED, because no evidence engine carries labels through a widened result.
  It is marked a reading.
- The warning covers an explicit label mentioned twice: unruled, still printed as the manager's reading, not run (no
  engine raises warnings).

## ANSWERS CHANGED

Two printed programs move. Both are declared (MOVES1132, typed from the rulings) and both were found by CENSUS1132 at
af66eb13a:
- core/holes/flags/in-filter, `/(?i)${C}/` with C := `/[a-z]x/ & /[A-Z]x/`. It moves from HOLDS to FAILS on `ax` and
  `AX`; SEARCHED is now FAILS, and FIND-ALL is now [].
- lib/modifiers/any-case, `any_case(/[a-z]x/ & /[A-Z]x/)` (row three), moves the same way. Over the 820 texts of
  `aAbBxXzZ7` up to length 3 it now holds on 0 (16 before).

No compile error became legal. Every line kept verbatim keeps its verdict (SWEEP1132, ERRSWEEP1132).

## WHAT MOVED

- New piece: core/holes/resolve (base and details).
- Statements rewritten: core/labels/paths/warning-count (ruled), core/holes/flags/in-filter, lib/modifiers/any-case
  (ruled; `defined: language`).
- Removed: the `pcrec.flags.filter` row of core/diagnostics/warnings, the "counted in the TEXT" bullet, and the Native
  line. Each is recorded in its details history.
- Base lines, new or changed and RUN: 19 three-mode lines and 3 compile-error lines.
- Wrapped bullets were joined, with no word changed, to keep binding-prefix, resolve, label-variables, reference,
  reference-call and gates under the 40-line cap.

## DRAFT READINGS ADDED

- core/holes/resolve, "regular" (above); the line-4 error only under an explicit flag; labels inside a widened
  result keep the stretch's own text.
- core/operators/bindings/reference-call, GRID-3 (d): the error is reported at the call. UNTESTED, and an open cell.
- core/holes/flags/in-filter: an explicit `-i` over a resolved `&`/`~` is NOT RULED, an open cell. The old line
  `/(?-i)${C}/` was prose and is no longer printed.
- The two unit sentences, (A) and (B), are marked as the manager's assembly of the rulings they cite.

## OWNER QUESTIONS LEFT

- **minus-i-over-result**: what does an explicit `-i` at a hole or argument do to the result of `&`/`~`? It is not
  ruled; the evidence refuses it as unruled.
- **grid3-d-where**: a name both sides of `&` set, sent as a reference. THE SENTENCE gives a plain-read body the
  ambiguous-reference error. Is that error reported at the call?
- Still unruled from the brief, not asked here: how the warning is turned on; `$n` in a value hole; omitted
  arguments; `!A` on a consuming pattern; a lookbehind operator; the parked pieces; open edges.
- The warning's coverage of an explicit label mentioned twice is unruled, and stays printed as the manager's reading.

## EVIDENCE AND COMMANDS

- `docs/dev/lanes/predfold1132_evidence/` (CLAUDE.md, `predfold1132_model.py`, `predfold1132_model.out`,
  `predfold1132_census.out`, `predfold1132_sabotage.out`, `predfold1132_succ_decl.tsv`).
- Full run: `PREDFOLD1132_SUCCDIR=<empty scratch dir> timeout 15000 python3 -I -B
  docs/dev/lanes/predfold1132_evidence/predfold1132_model.py` gives `predfold1132_model: 10 checks, 0 failed` (committed: `predfold1132_model.out`). SUCCESSOR1132 read predfix115's `predfix115_model: 10 checks, 3 failed (SWEEP115, QUOTES115, SUCCESSOR115)`; each of the three reds is declared in `predfold1132_succ_decl.tsv` with its reason (lines its engine cannot run or the declared move; quotes past its record pin; predfold1131's keys moving with the same lines).
- Sabotage: `PREDFOLD1132_SABOTAGE=all PREDFOLD1132_SUCCDIR=<the same dir> python3 -I -B ...` gives `PLANTS1132: 13 plants, caught 13` and `predfold1132_model: 11 checks, 0 failed` (committed: `predfold1132_sabotage.out`); with `PREDFOLD1132_READDUMP=1`.
- The census: `PREDFOLD1132_CENSUS=1 python3 -I -B ...` (committed before any edit).
- Lints: `python3 -I scripts/pred_doc_lint.py` (failed 0); `make -s test-plan-lint`; `make -s test-doc-lint`.
