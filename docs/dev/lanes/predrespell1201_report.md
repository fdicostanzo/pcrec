# Lane predrespell1201 — the 2026-12-01 syntax respell and review r138's fold (P2 and P3)

Plan row [COND-FAMILY], DESIGN ONLY. Branch lane/predrespell1201, cut from lane/pred-rev28 at 9fb6eec59. Sources: the
record docs/design/plan_row_bodies/COND-FAMILY.md from "2026-12-01 OWNER RULING — rx-text-boundary, refined" to
"2026-12-01 OWNER RULING — naming-pass: adopt the set", each entry read whole; review r138
(docs/dev/reviews/2026-12-01-r138-predsyntax.md); lane predfold1201's report and evidence; the rulings file
docs/dev/lanes/predrespell1201_rulings.md (R1).

## STATE AT HANDOFF

OWED: none

- PHASES DONE: P2 (the syntax rulings, the scripted respell of every printed program and rule sentence in the three
  base files, the before/after token census, the NAME-GRID check) and P3 (r138's FOLD items, the syntax summary piece
  core/spellings/syntax-summary, the placeholders table at the ruled spellings).
- Rulings file: re-read before each WIP commit, before the full model run and before this report. Last entry
  applied: R1 ((a) done: REFUTED, then folded on the manager's later answer; (b) not applied, listed under OWNER
  QUESTIONS LEFT, confirmed by the manager).
- Premise: `pred_doc_lint` failed 0 at the branch point; predfold1201's model re-ran in full to `predfold1201_model:
  4 checks, 0 failed`, byte-identical to its committed output (about 25 minutes).
- At the tip: `pred_doc_lint` failed 0; `make -s test-plan-lint` and `make -s test-doc-lint` green; the model 6
  checks, 0 failed, with ONE declared successor red (EVIDENCE AND COMMANDS): the predecessor chain cannot read the
  respelled text.
- Scope: the details files (`*_details.md`) are NOT respelled: they are the reasoning record, and respelling them would
  make recorded runs claim text that was never run. They gained `rulings:` items, `formerly:`/`was:` lines, two new
  entries and heading names synced to the base.
- Not touched: docs/dev/pred/building_blocks.md (the options-statement set-1 line was not reached by the respell).

## RULINGS FOLDED

Every RULING entry of the range, each cited in the `rulings:` field of every piece its `tags:` line names (99 + 3
items, add_rulings.py):
- rx-text-boundary: holes only inside rx text; `&` in rx text a PCRE literal (core/patterns/literals; new line "The
  ampersand is text"). label-only-group-home: kept, named an exception in the syntax summary.
- trailing-literal-flags: `/abc/i` an alias of `(?i)` (core/patterns/flags; new line "The trailing flags").
- words-and-strings + options take ANY pattern + one-strictness-control: `options.on/off(sel)`, spelled-out names with
  letter aliases, `warn.off/on/error`, `options.strict` dropped (lib/builtin/options, new piece
  lib/builtin/options/names split for the 40-line cap, lib/builtin/warn).
- at-sign-roles, statement-end, forgotten-semicolon-warning, program-comments: `@` only the array read, effects as
  calls standing alone, `;`, programs export, `return(A)`, a hole with no result an error, `#` comments
  (core/operators/statements).
- index-by-kind (`@h[k]` everywhere), dollar-in-pattern (`pattern(x)`, a reference parameter), one-equals (`:=` / `=`
  / `->x` / `<-x`, named arguments `:=`), parentheses-transparent (reference lists dropped, name lists in braces),
  one-labelled-alternation (`=` the loosest labelling operator, `{}` the one constructor, `[]` = `()`), numeral-as-
  label (`$1`, `@1`, `$0`; `(N:` -> `($N:`), number-or-text-literal + range (`5` = `"5"` = `/5/`, `==` dropped,
  `range(lo, hi, step)`), ellipsis-sequence (`...`, `..` a compile error), plus-quantifier-or-addition (`math.add`
  ...), counting-family-home (`exactly`/`at_least`/`at_most`/`some`/`every`/`count` in `pcrec`, `none` -> `!some`),
  zero-width-family-spelling (`peek` dropped: lib/control/peek merged into core/patterns/lookaround/ahead with a
  `was:` line), underscore-group-name, hit-name-or-call-label (`label = "foo"` dropped), restriction-word-and-home
  (already folded by predfold1201), brace-count-underscore (`_` the unspecified count), naming-pass (snake_case,
  `_of` values, `left`/`right`/`slice` filters, `sort`/`unique` one name: lib/structural/sorted merged into
  lib/structural/sort; `formerly:` lines for every rename).
- r138 FOLD: S-1, S-2 (the precedence table rewritten), S-5, S-8 (the table quotes his forms or the ruled ones),
  S-9(c) (`_` roles, private/protected), S-12 (`@x.a`), S-16 (marked unruled), S-23 (numerals), S-24 (`{"x", "y"}`),
  S-25 (`math.add(/\d{1,2}?/, 1)`), S-29, S-30 (fold half), S-31 (`other(h)`), S-32, S-41 (`json.row(->l, k, f)`),
  S-42 (one order `pcrec.<subject>.<state>`), S-46 (rows `pcrec.binding.unused`, `pcrec.case.fixed`,
  `pcrec.label.parameter`), S-47 (by rename), S-49 and S-58 (already done at the branch point), S-51, S-52..S-57 (the
  syntax summary). S-10 and S-15 superseded (brace-count-underscore, one-labelled-alternation).

## MANAGER READINGS TESTED

- `_` in an exact count is `{0,}`: SUPPORTED, run (P2RUN "An exact count", "The width unspecified").
- The label over `|` and one labelled alternative: SUPPORTED, run (P2RUN, python `re` hand translation).
- `{a = /x/, /y/}` legal, labels not enforced: SUPPORTED as the alternation, run ("An element with no label").
- `range` with a step: run ("With a step"); 0 in the domain and single compile-time arguments: UNTESTABLE (a
  definition; folded as readings, record "dotdot-is-sequence ... range over positive integers").
- `[p = ^A]` reaches the lookahead's labels: run ("Its labels through a label", the deleted peek line's answers).
- "A loop that can match empty" (R1 (a), FLAGS-C3): REFUTED by libpcre2 10.46 through pcre2h.py: after
  `(?:(?<h>\d)?)*x` on `7x` h stays `7`. Folded on the manager's answer ("fold it"); R1LOOP now certifies the line.
- Options selected by whole match, a selector selecting nothing an error, `return` an effect, `{}` the empty array,
  `...` one token, `pcrec` holding every provided name, a match-time brace count a compile error without a finite
  enumeration, the option-name table: UNTESTABLE (no subject answer); folded as marked readings.

## ANSWERS CHANGED

- `[x = /a/ | /b/]` now labels the whole alternation (was: the label on `/a/` only): "The label over `|`".
- `[a = A | b = B]` is now a compile error naming `{a = A, b = B}` (was: two label sets).
- `{a = /x/, /y/}` now legal (was a compile error): "An element with no label".
- `_` for an exact count: now `{0,}` (was a compile error, exact-count-unspecified): "An exact count", padded_to's
  "The width unspecified".
- Reference lists dropped: the lines "A label the head did not list" (an error) and "A list, the record's" removed.
- A bare numeral left of `:` is now a compile error naming `$1` (was group 1).
- "A loop that can match empty", a correction: the earlier libpcre2 claim was false. Under `?:` WHOLE `7x` now FAILS,
  SEARCHED `7x 3x` `x`@1 (was `7x`@0), FIND-ALL [`x`@1, `3x`@3, `x`@6] (was `7x`@0 first); the bullet now says the
  label keeps its last setting.

## WHAT MOVED

- Deleted pieces: lib/control/peek (merged into core/patterns/lookaround/ahead), lib/structural/sorted (into
  lib/structural/sort). New pieces: core/spellings/syntax-summary, lib/builtin/options/names.
- Renamed headings: starts_with, ends_with, length_of, left_of, upper_start, range, left/right/slice, exactly/
  at_least/at_most, assert.nonempty/empty/same, warn.*, options.on/off; details names synced.
- The respell: 774 lines (rules HEAD 212, R1 398, R16 364, R5 179, R4 166, R7 72, R15 58, R2 53, R14 37, R9 42, R10
  28, R6 21, R12 18, R8 14, R11 6, R13 4, overrides 2), then hand folds. Census (census.out): e.g. `SEQ` 382 -> 6 in
  core.md, `(=name` 90 -> 7, binary arithmetic 42 -> 0; every remaining base occurrence classed: QUOTE 24, HIS 1,
  OLD-NAMED 8.

## DRAFT READINGS ADDED

- The documents read as if each program began `{*} := pcrec`; no name is in a default set without it.
- Option names `case-insensitive`, `multi-line`, `dot-all`, `extended-pattern-literals`, `no-auto-capture`.
- Warning names `pcrec.binding.unused`, `pcrec.case.fixed`, `pcrec.label.parameter`, `pcrec.search.empty`.
- `x +?` vs `x+?` and `x {2}`: a postfix token is written whole (a compile error otherwise).
- `_` alone = what the writer leaves out; a leading `_` = private or protected (the syntax summary).

## OWNER QUESTIONS LEFT

- R1 (b) zero-bound-alone: brace-count-underscore does NOT touch it (it rules counts; the for-now error is a
  condition naming only `$0` bound alone, core/holes/bare-condition/zero-binding). His "error, reconsider later"
  stands; only the spelling moved (`c := ($0: 5)`).
- restriction-per-definition, restriction-per-section: unruled, kept.
- Which names, if any, are reached without `{*} := pcrec` (core/modules/default-set/members).
- The open "to confirm" readings above (option names, warning names, `{}` empty).

## EVIDENCE AND COMMANDS

Evidence: docs/dev/lanes/predrespell1201_evidence/ (its CLAUDE.md lists each file).
- Model: `PREDRESPELL1201_SUCCDIR=$S/succ1 timeout 15000 python3 -I -B
  docs/dev/lanes/predrespell1201_evidence/predrespell1201_model.py` -> `predrespell1201_model: 6 checks, 0 failed`
  (P2RUN1201R 10 rows; R1LOOP certified; ANSWERS1201 25 declared; NAMEGRID1201 11 spellings x 3; CENSUS1201;
  SUCCESSOR1201R 1 red declared). Plants s1..s6 each fail exactly their check (predrespell1201_sabotage.out).
- The successor red, declared verbatim: `FAIL SUCCESSOR1201: a traceback is never declarable` — predfold1125's model
  (line 857) reads library.md for `when(test, then, else = //)`, now `else := //`; every later model execs that
  text, so the chain stops there. Green at the branch point; not repairable in this lane (other lanes' files).
- `python3 -I -B docs/dev/lanes/predrespell1201_evidence/census.py 9fb6eec59` -> exit 0.
- `python3 -I scripts/pred_doc_lint.py` -> failed 0; `make -s test-plan-lint`, `make -s test-doc-lint` green.
