# CRITIC ruling-syntax: r141 predfold1201

## Findings

### RULING-SYNTAX-1 — `{year}` as a value is still "a compile error", against the later one-constructor ruling
CONFIRMED (text). Severity: design (a legal program refused). Effort: one sentence. Blast radius: core/modules/all-symbols, every reader of `{..}` in a value position.
- Subject, core.md:3318 [core/modules/all-symbols]: "`{*}` as a value is a compile error, as is `{year}` (a
  reading: a name list is not a map literal)."
- Record chain: parentheses-transparent (line 14499) carries, inside the ASKING, the manager's "`{year}` as a value
  and `{*}` as a value are compile errors" (line 14514). The LATER ruling one-labelled-alternation (line 14538,
  "adopt as proposed") rules "arrays and maps one constructor `{ }` (`{A, B}` an array, `{a = A, b = B}` labels its
  elements, `{a = A, B}` legal; label enforcement dropped)". Under it `{year}` in a value position is a one-element
  array of the binding `year`, as the subject's own core/modules/map says (core.md:3246 "`{ }` is the one
  constructor of arrays and maps: `{A, B}` an array"; core.md:3251 "Labels are not enforced: `{a = A, B}` is legal").
- Observed: the subject keeps the superseded manager answer as a rule (marked "a reading"), so two pieces disagree on
  `x := {year}`: map says a one-element array, all-symbols says a compile error. No ruling resolves it; only the
  last ruling stands. `{*}` as a value is unaffected (`*` is no operand).
- PROPOSED: FIX-NOW — drop ", as is `{year}`" (or state `{year}` in a value position is the one-element array,
  core/modules/map). General form: when a later ruling widens a constructor, grep every "is a compile error" written
  against the old narrower form.

### RULING-SYNTAX-2 — the PCRE-letter option ALIASES (a LEAN) are stated as ruled
CONFIRMED (text). Severity: doc (an unruled spelling presented as the rule). Effort: a few words. Blast radius: lib/builtin/options/names, the alias half of every selector example.
- Record, words-and-strings (line 14263), class line 14274-14276: "the PCRE letters (`"i"`, `"x"`) kept as ALIASES
  "for historical reasons" (his "I could see": a LEAN on the aliases)". The refining ruling options-take-ANY-pattern
  (line 14286) does not mention aliases in his words; its reading (b) "the aliases are entries of the list" is "to
  test at the fold" (line 14300-14302). No later entry rules the aliases.
- Subject, library.md:227-233 [lib/builtin/options/names] (piece marked `ruled 2026-12-01`): one-line statement "An
  option is named by a spelled-out string, its PCRE letter an alias; `sel` is any pattern, selecting the options
  whose names or aliases it matches whole"; body "The PCRE letters are kept as aliases (his "I could see "i" aliases
  for historical reasons")". The quote is given but the class (LEAN) is not; "are kept" and the statement line
  read as ruled, and "or aliases" in the selection rule (the manager's reading (b)) is unmarked.
- PROPOSED: DOC — mark the aliases "his LEAN" and selection-by-alias "the manager's reading (b)"; or ASK him to
  rule the aliases (one line). General form: a quote of a hedge ("I could see", "perhaps") carries its class beside it.

### RULING-SYNTAX-3 — "one rule for the three selectors" with two different outcomes for a selector that selects nothing
SUSPECTED (design, a stated exception not named). Severity: design. Effort: one ruling or one sentence. Blast radius: lib/builtin/options/names, lib/builtin/warn, lib/builtin/export.
- library.md:239-241 [lib/builtin/options/names]: "A selector that selects no option is a compile error (the
  manager's reading); ... One rule for the three selectors: a selector is a pattern over a named list (options,
  warnings, export) (the manager's reading)." library.md:181 [lib/builtin/warn]: "A selector that selects nothing
  draws `pcrec.warn.unused`" (a warning). One-strictness-control as asked (line 14614): "a selector that selects
  nothing flagged, as today".
- So the "one rule" holds for the selection and splits on the empty case (error for options, warning for warnings),
  which is exactly the "spells like this except in this circumstance" the owner's syntax request (line 14167-14172)
  asks to have listed. Neither the syntax summary nor either piece names the split or its reason (an option typo
  silently changes meaning; a warning typo only fails to silence).
- To confirm: ask whether the split is intended; if so, state it as one rule with its reason in both pieces.
- PROPOSED: DOC (name the split and its reason) — or PLAN a one-line question to the owner.

### RULING-SYNTAX-4 — `range` keeps `between`'s tuple bounds against "range is limited to positive integers"
CONFIRMED (text). Severity: design (two rules in one piece contradict). Effort: delete a line or ask. Blast radius: lib/sets/between only (and any tuple-range use: none printed found).
- Record, dotdot-is-sequence (line 14580), his words: "I'd say range is limited to positive integers. Numbers: any
  more sophisticated numbers, should we use, would be "-6""; class line 14591-14592: "(3) `range` is limited to
  positive integers. (4) Any more sophisticated number ... is written as a string". Reading (b) line 14596: "each
  `range` argument must be a SINGLE one-string value known at compile time".
- Subject, library.md:606-609 [lib/sets/between] states both of those, then library.md:613: "Its bounds may be tuples
  (dictionary order, every component read)." — the earlier `between` rule (the LEAN entry line 14200-14201 even lists
  "whether ... tuples (between's bounds may be tuples)" as OPEN with the new form). A tuple is not a positive integer
  nor one string, and a step over a tuple has no meaning; no ruling keeps tuple bounds for `range`.
- PROPOSED: FIX-NOW — drop the tuple line (tuple ordering stays with the comparisons, core/values/tuples), or mark it
  an open question for the owner. General form: when a ruling RENAMES and RE-DOMAINS a piece, re-check every carried
  line against the new domain.

### RULING-SYNTAX-5 — `( )` and `[ ]` "identical", yet `(A, B)` is a tuple and `[A, B]` a compile error
CONFIRMED (text; a collision no ruling resolves). Severity: design. Effort: one owner question or one stated exception. Blast radius: core/modules/map, core/operators/precedence, core/values/tuples, core/spellings/syntax-summary (exceptions list).
- Record, one-labelled-alternation (line 14538, "adopt as proposed"): "prefix `(` and `[` both grouping, identical
  now, a variation reserved"; parentheses-transparent (line 14499): "bare parentheses group only, everywhere".
- Subject: core.md:2823-2824 [core/operators/precedence] "where an operand begins, `(` and `[` both only group,
  identically"; core.md:3253-3254 [core/modules/map] "`[ ]` is no constructor: `[A, B]` is a compile error naming
  `{A, B}`; `[ ]` and `( )` only group (a reading of one-labelled-alternation)"; but core.md:2164
  [core/values/tuples] "A tuple `(9, 30)` is a value, the one-tuple set of arity 2" and "A tuple is used as a value
  wherever values are used" (joint entries `(h, m): R`, `>= (9, 30)`).
- So with the comma, `( , )` builds a tuple while `[ , ]` is refused: the two brackets are NOT identical, and
  parentheses do more than group. Either `[9, 30]` is the same tuple (then `[A, B]` is a 2-tuple, not an error naming
  `{A, B}`), or the comma inside `( )` is a named exception. The syntax summary's exception list (core.md:3595-3608)
  does not list it, and "parentheses only group" is printed there unqualified (core.md:3592).
- PROPOSED: PLAN — ask the owner (the manager's lean either way), then state it in precedence, map, tuples and the
  summary. General form: every bracket form with a comma is a constructor; name which bracket(s) own the tuple.

### RULING-SYNTAX-6 — two rulings folded with no rulings item: numeral-as-label and one-strictness-control
CONFIRMED (grep). Severity: doc (the evidence trail of a ruled piece is missing). Effort: two details items. Blast radius: core_details core/labels/numbers; library_details lib/builtin/warn (and options).
- Repro: `grep -c 'numeral-as-label\|Good idea' R/subject/*.md` (excluding COND-FAMILY.md) = 0; `grep -c 'options.on() then'`
  outside the record = 0; ruling-syntax/cov.py (cites per range entry): numeral-as-label (line 14704) 0 record
  cites, one-strictness-control (line 14611) 0 record cites. Every other RULING of the range has >= 1.
- core/labels/numbers is re-dated `ruled 2026-12-01` (core.md:1655) and carries the ruling ("`$1` reads label 1 ...
  a bare numeral left of `:` is a compile error naming `$1`", core.md:1666-1667), but its details entry
  (core_details.md:2073-2097) has no 2026-12-01 rulings item, no slug, no history line. lib/builtin/warn is re-dated
  `ruled 2026-12-01` with the new family (warn.on, warn.error, "One family, three levels", library.md:169-183); its
  details entry (library_details.md:181-198) cites only at-sign-roles; the slug one-strictness-control sits on
  options/names (library_details.md:243) with no quote of his words "one-strictness-control: ok but options.on() then
  for consistency". The `options.strict` drop and `options.off` (the answer to words-and-strings reading (2)) are
  therefore unsourced in the record trail.
- The same entry keeps a superseded reading live: library_details.md (lib/builtin/warn readings) "`@warn` an EFFECT
  built-in, reserved after `@` only ... (LEAN) — UNTESTED", reversed by at-sign-roles; not marked superseded.
- PROPOSED: FIX-NOW (doc) — add the two rulings items (quote + record title) and history lines; mark the `@warn`
  reading superseded. General form: the fold's checker should require >= 1 `(record: ...)` line per RULING entry in
  range (cov.py is that check, 3 lines).

### RULING-SYNTAX-7 (out of range, NOTED for the other ruling lens) — "his "only warns"" is not in the record
CONFIRMED (grep). Severity: doc. core.md:3509 (warnings table, `pcrec.binding.unused`): "a reading of his "only warns"".
`grep -n 'only warns' R/subject/COND-FAMILY.md` finds nothing; the entry (line 14001, unused-definition-error) says
"the unused warning stays" in the MANAGER's class line, and the owner's words say nothing of warnings. Not a quote of
his. PROPOSED: FIX-NOW — "(a reading of the ruling's class line: the unused warning stays)".

### RULING-SYNTAX-8 — four pre-one-equals spellings survive in the base files (not quotes)
CONFIRMED (grep). Severity: doc (the definition prints a superseded spelling as current). Effort: four edits. Blast radius: core/modules/names table, lib/search/occurrences, parked/ideas (hide-label item).
- one-equals (line 14463) rows: "named argument `when(c, then = A | B)` -> `when(c, then := A | B)`"; "reference in
  the head `R(=date)` ... -> `R(<-date)`"; "every member `(=) := pcrec` -> `(*) := pcrec`", then
  parentheses-transparent (line 14499) "every member `{*} := pcrec`".
- Survivors, none inside a quote of his:
  - core.md:3415 [core/modules/names] table, label-reference parameter written "`=date`" (should be `<-date`);
  - core.md:3418 same table, "a parameter name at a call | `sep = ","`" (should be `sep := ","`; under the ruled
    one-labelled-alternation `f(sep = ",")` is now a LABELLED argument, a different, legal meaning — the table states
    the wrong construct);
  - library.md:487 [lib/search/occurrences] "`min = n` means at least n hits" (the piece's own head says `min := 0`);
  - parked.md:193 "a binding name a library adds under `(=) := import(..)`" (should be `{*} := import(..)`; the
    same sentence in core.md:3228 is respelled).
- Repro: `grep -nF -e '=date' -e 'sep = ' -e 'min = ' -e '(=) :=' R/subject/{core,library,parked}.md`, minus quote lines.
  The respell model's 6 checks pass, so its scan does not cover table cells / prose code spans of this shape.
- PROPOSED: FIX-NOW (four edits) + PLAN a respell-scan line for `NAME = ` inside a call's parentheses and `(=`.

### RULING-SYNTAX-9 — a superseded respelling note kept: "his `B(x=A)` is `B([x = A])`"
CONFIRMED (text). Severity: doc. Effort: one parenthesis. Blast radius: core/labels/export/arguments.
- one-labelled-alternation (line 14548-14551), Supersedes: "the respelling of his `B(x=A)` as `B([x = A])` (his
  spelling is legal as written)".
- core.md:1280 [core/labels/export/arguments] still: "(his `B(x=A)` is `B([x = A])`, core/spellings/placeholders)".
  Same meaning, but the note tells the reader his spelling is not the language's, which the ruling withdrew; and
  core.md:2828 states "`f(x = A)` passes `A` labelled `x`".
- PROPOSED: FIX-NOW — "(his `B(x=A)` is legal as written: a labelled argument, core/operators/precedence)".

### RULING-SYNTAX-10 — printed code uses `...` and `..` as a prose ellipsis after both became syntax
CONFIRMED (grep). Severity: doc (a printed program is ambiguous or reads as an error). Effort: a convention + a mechanical pass. Blast radius: ~60 code spans across core/library/parked.
- ellipsis-sequence (line 14599): `...` is the sequence operator, `..` "deliberately meaningless (a compile error
  naming `...` and `range()`)". The `..` PROPOSAL entry (line 14188-14189) had already noted "the documents use `..`
  as a prose ellipsis (`peek(..)`) and would switch to another".
- The subject still prints both as elision inside code spans: `(...)`/`, ...)`/`:= ...` 32 times (core 18, library 8,
  parked 6: e.g. parked.md:286 `cartesian(xx, yy, ...)`, parked.md:407 `isodate := ...`, core.md:3552 `atomic(...)`,
  core.md:3332 `{*} := import(...)`) and `(..)` 25 times (e.g. core.md:361 "`range(..)`", core.md:3588
  `options.on(..)`, library.md:994 `sort(X, by := key, order := ..)`). Read as code, `isodate := ...` is a binding to
  a bare operator and `order := ..` is the ruled compile error. The syntax summary itself (core.md:3585-3586) writes
  `options.on(..)`, `warn.off(..)`, `export(..)`.
- Repro: `grep -oE '\(\.\.\.\)|, \.\.\.\)|:= \.\.\.\`' R/subject/{core,library,parked}.md | wc -l` (32);
  `grep -oE '\(\.\.\)' ... | wc -l` (25).
- PROPOSED: DOC — one elision convention in doc_format.md that cannot be language text (e.g. `…` or `<args>`), applied
  mechanically; the lint can then flag `..` in a code span. NOTED that this cost was foreseen at the proposal.

### RULING-SYNTAX-11 — the `pcrec` module: the reading's reach unmarked in the summary; library `module:` fields and an import example not aligned
CONFIRMED (text). Severity: doc. Effort: small. Blast radius: core/operators/statements, core/spellings/syntax-summary, library `module:` lines, lib/builtin/import.
- Ruled (counting-family-home, line 14624): the counting family goes into the `pcrec` module, "(*) := pcrec At the top
  of a program or rxt file would give all the standard bindings." The extension to EVERY provided name (effects
  `warn.*`, `options.*`, `import`, `assert`, `range`, `return`) and "`pcrec` is the one predeclared name" are the
  manager's reading (b), "TO TELL" (line 14637-14640); the namespace PROPOSAL (line 14322) was "Not applied" except as
  taken up there.
- Subject: core.md:3221-3222 "Every provided name lives in the standard module `pcrec`, the one predeclared name;
  `{*} := pcrec` ... (his ruling), ... no word is reserved (the manager's reading)" — the reading mark sits on the last
  clause only; core.md:3586-3587 [syntax-summary] "the provided names live in `pcrec`" unmarked.
- Not aligned with it: library `module:` lines — 5 pieces `module: pcrec` (range, the counting family), but
  `module: assert` (library.md:772, 788), `module: rx` (857, 871) and 47 `module: ?`, including effects the reading
  puts in `pcrec` (warn, options, import, export); arithmetic says `pcrec.math` (core.md:2227). And
  library.md:111 [lib/builtin/import] keeps the example `import("pcrec"|"numbers")`, a FILE named `pcrec`, now the
  name of the predeclared standard module.
- PROPOSED: DOC — mark "every provided name ... the one predeclared name" as the manager's reading (b) in both
  places; respell the import example; leave `module:` values to the naming step but state that `module: ?` is "pcrec
  or a sub-module, at the naming step".

### RULING-SYNTAX-12 — `[ ]` array literals survive in printed programs, now compile errors by the subject's own rule
CONFIRMED (grep). Severity: doc bordering answer (a printed run's program is, by core/modules/map, a compile error). Effort: 8 edits. Blast radius: core/holes/insert, core/holes/range-end, core/holes/zero-values and its sub-pieces.
- one-labelled-alternation (line 14538): "arrays and maps one constructor `{ }`"; Supersedes "`[ ]` as the plain array
  constructor"; reading "`{}` empty is the empty array". Subject: core.md:3253 "`[A, B]` is a compile error naming
  `{A, B}`"; core.md:2825 "`{}` is the empty array".
- Survivors: the empty array `${[]}` at core.md:2323, 2487, 2498 (the zero-values piece's own statement: "An empty
  array `${[]}` is ..."), 2514 (run line `/a${[]}|b/`), 2529 (run line `/a[${[]}x]|b/`), and `n := []` at 2519
  (run line); the array `lo := [a, x]` at core.md:2474 and 2478 (run line) [core/holes/range-end] (also bare `a`, `x`
  are now binding names, not the strings `"a"`, `"x"`).
- Repro: `grep -noE '\$\{\[\]\}|:= \[[^]=]*,[^]=]*\]|:= \`\[\]\`' R/subject/core.md`.
- PROPOSED: FIX-NOW — respell to `${{}}` / `n := {}` / `lo := {"a", "x"}`; add `[]` and `:= [..,..]` to the respell
  scan. (`${{}}` reads awkwardly; a named constant for the empty array is parked/ideas/never-constant's question.)

### RULING-SYNTAX-13 — the superseded "`_` as a whole count is a compile error" survives in the insert table
CONFIRMED (text). Severity: design (two pieces give two outcomes for one program). Effort: one cell. Blast radius: core/holes/insert table vs core/operators/bindings/unspecified and core/patterns/quantifiers/braces.
- brace-count-underscore (line 14737-14759), his "brace-count-underscore: adopt": "`A{_}` an exact count left
  unspecified = any count"; Supersedes "`_` inside the braces is a compile error for now" and "The underscore where a
  body writes an exact count is a compile error".
- Subject: core.md:3184-3185 [core/operators/bindings/unspecified] "where a body writes an exact count (`{${n}}`),
  `_` is an exact count left unspecified, any count, `{0,}`"; core.md:2400 alike. But core.md:2329
  [core/holes/insert] table, row "a count", column `_`: "a bound: lower 0, upper no maximum; a whole count `{${n}}`
  a compile error (his ruling, exact-count-unspecified)".
- PROPOSED: FIX-NOW — the cell: "a whole count `{${n}}`: any count, `{0,}` (his ruling, brace-count-underscore)".
  General form: on a "Supersedes X" ruling, grep X's key words across the base files, tables included.

### RULING-SYNTAX-14 — the syntax summary's exception list omits exceptions the rulings name
CONFIRMED (text). Severity: doc (the owner's request was that every exception be known in one place). Effort: 2-3 lines. Blast radius: core/spellings/syntax-summary.
- Request (line 14167-14172): "I'd want to know if there are exceptions or inconsistent anomalies ... Some might be
  ok but we should know about them"; r138 RULED KEEP-DOCUMENT: "a syntax-summary section in core.md naming each
  principled exception".
- zero-width-family-spelling (line 14643), ruled as asked: "atomic (`atomic(X)`, a name) and lookbehind (rx text only,
  "Lookbehind gets no operator for now") stated as the family's two exceptions". The defining piece states them
  (core.md:470-472 "The family's two named exceptions: atomic is a name ... and lookbehind is rx text only"), but the
  summary's list (core.md:3593-3608, exceptions 1-8) names neither; `atomic` does not appear in the summary at all.
- trailing-literal-flags (line 14253): "a kept, stated alias, listed in the syntax summary" — two spellings of one
  meaning (`/abc/i` and `(?i)abc`). The summary prints `/abc/i` among the Patterns (core.md:3589) but not among the
  exceptions to "one spelling, one meaning" (its own heading, core.md:3582); likewise the kept shorthand `x{3,}` beside
  `x{3,_}` (brace-count-underscore: "kept as the shorthand") and the option-letter aliases (a LEAN, RULING-SYNTAX-2).
- The forms list also omits ruled forms a reader would look for there: the lookahead `^A`/`!^A`, `range(lo, hi,
  step)` with `..` an error, and arithmetic as `math.*` calls (it says only "`+ * ?` ... only as quantifiers").
- PROPOSED: FIX-NOW (doc) — add exception lines "atomic is a name, lookbehind rx text only (core/filters/family)" and
  "aliases kept on purpose: `/.../i` = leading `(?flags)`; `x{3,}` = `x{3,_}`"; add the three forms.

### RULING-SYNTAX-15 — nits (one line each)
CONFIRMED (text). Severity: doc/nit. Effort: trivial. PROPOSED: DOC (batch with the fix lane).
- core.md:2833 [core/operators/precedence] "`#` starts a comment to the end of the line outside strings and literals",
  against core/operators/statements (core.md:3218-3220) and program-comments as asked (line 14657): inside a HOLE in a
  literal `#` is the language's comment (`/a${x # note}b/` swallows the `}`). Say "outside strings and rx text, holes
  excepted".
- core.md:3585 [syntax-summary] "statements separated by `;`" reads as always required; the ruling (line 14353-14355):
  OPTIONAL between bindings, REQUIRED only before a hole's result; a program (no bare result) never needs one.
- core_details.md:2842 and 3934 quote "forgotten-semicolon- warning: ..." — the space is the record's line wrap
  (COND-FAMILY.md:14372-14373 "forgotten-semicolon-" / "warning"), not his text; the slug is `forgotten-semicolon-warning`.
  The quote matches the record's characters but not his word.
- core.md:3575 [core/spellings/placeholders]: the SYMBOL row says "`->_` to decline, the manager's for his `B(_)`", while one-equals
  (line 14482) ruled the row "declining / its default ... -> `A(->_)` / `A(->l := _)`"; "the manager's" now
  understates a ruled spelling.

## PROBED-AND-HELD

- (b) Quotes: every inserted `- 2026-12-01 "<his words>" (record: "<title>")` line whose title is an entry of my range
  (107 lines, core/library/parked details + base) checked by ruling-syntax/qcheck.py: 107/107 found verbatim
  (whitespace-normalised) in the body of the entry they cite (one wrap artefact: RULING-SYNTAX-15). His-quotes on
  fold-ADDED base lines (qcheck2.py): 9 in range + 18 earlier found verbatim; 1 not in the record (RULING-SYNTAX-7,
  out of range). Coverage (cov.py): every RULING in range has >= 1 cite except numeral-as-label and
  one-strictness-control (RULING-SYNTAX-6).
- Superseded text not surviving as a rule (grep, base files; quotes excluded): `@options`/`@warn`/`@export`/`@import`
  0; `options.strict` 0; `peek(` only in a quote and "there is no `peek(A)`"; `occurs.` 0; `between(` 0; `==` only
  "there is no `==`"; ` SEQ ` only inside his quotes; `label = "` 0; "finite set" (withdrawn reading (1)) 0;
  "reserved in CALL" 0; "a number or a label path" 0; "next-token" 0; "with no label is a compile error" 0; "did not
  list"/"reads only the listed" 0; `<-(` 0; `then = `/`else = `/`n = 3)`/`by = ` 0; `strlen`/`sorted`/`distinct` only
  as piece ids or quotes. `..` as a range: 0 (stated a compile error, core.md:361, library.md:610).
- Superseding chains held: `..` proposal -> lean -> number-or-text-literal -> dotdot-is-sequence -> ellipsis: only
  `...` stands (core/patterns/sequence; placeholders row 1); `range(lo, hi, step)` (lib/sets/between), "an run type
  arg" read as rise-and-run per dotdot-is-sequence. words-and-strings -> options-take-ANY-pattern: reading (1)
  withdrawn, `sel` any pattern (lib/builtin/options/names). Statement-end -> forgotten-semicolon: readings (2)/(3)
  superseded, a program states its pattern only by `return(A)` (core.md:3204-3213). one-equals -> parentheses-
  transparent -> one-labelled-alternation: braces name lists, `{}` the constructor, `=` loosest (bar RULING-SYNTAX-1,
  5, 8, 9, 12).
- Unruled items not applied: `pcrec.import` namespace PROPOSAL (applied only as counting-family-home takes it up;
  reach marked partly, RULING-SYNTAX-11); bracket math PARKED (parked/ideas/bracket-math, conflict noted); month map
  -> parked/ideas/value-mapping + value-capture (manager's, sourced as such); `return` name a placeholder ("his
  placeholder name"); the zero-in-`range` reading marked the manager's; the label-only-group pcrec-proper hope routed,
  not ruled.
- MANAGER entries applied as what they are: case marks `fixed/free/weak` "(the names the manager's)" core.md:2584;
  S-49 correction: parked/ideas/free-within-literal says "two literals in sequence" (no juxtaposition); empty-loop
  correction: core/conditions/form/optional-entry (not re-run here; the r141 model lenses own it).
- Collision checks vs earlier rulings: rx-text-boundary vs label-only-group-home: resolved BY a ruling (STAYS) and
  stated as the one exception (core.md:276-277, summary 7) — held. trailing-literal-flags vs flag rulings: `/.../i`
  is EXPLICIT (core.md:333-334), consistent with option-hole-explicit — held. underscore-group-name: "private"
  (`_` label) vs "protected" (`_` PART label) defined once (core.md:1147-1151) — held.

RULING TABLE (entry line, slug, piece(s), folded where, verdict)
| line | entry | piece(s) | folded where | verdict |
|---|---|---|---|---|
| 14167 | REQUEST syntax review | all | r138 run; syntax-summary | held (summary gaps: RS-14) |
| 14179 | PROPOSAL `..` sequence | core/patterns/sequence | superseded | held (not applied) |
| 14191 | LEAN `..` ranges | lib/sets/between | superseded | held |
| 14203 | MANAGER S-49 correction | parked/ideas/free-within-literal | parked.md:539-544 | held |
| 14210 | MANAGER case marks renamed | core/holes/flags | core.md:2584 "(the names the manager's)" | held |
| 14221 | rx-text-boundary | core/patterns/literals | core.md:270-291 | held |
| 14242 | label-only-group-home | core/labels/label-only-group | core.md "It STAYS"; summary 7 | held |
| 14253 | trailing-literal-flags | core/patterns/flags | core.md:339-341 | held (summary: RS-14) |
| 14263 | words-and-strings | lib/builtin/options/names, statements | library.md:227; core.md:3233 | aliases LEAN as rule: RS-2 |
| 14286 | options ANY pattern | lib/builtin/options/names | library.md:229-241 | held; RS-3 |
| 14307 | at-sign-roles | core/operators/statements, warn/options/export | core.md:3214 | held |
| 14322 | PROPOSAL pcrec namespace | statements | via 14624 only | RS-11 |
| 14340 | statement-end | core/operators/statements | core.md:3206-3208 | held; RS-15 |
| 14369 | forgotten-semicolon-warning | core/operators/statements | core.md:3209-3213 | held |
| 14389 | index-by-kind | core/modules/map | core.md:3262-3264 | held |
| 14401/14413 | month-map DISCUSSION / MANAGER answer | core/values/metadata | not applied as rule | held |
| 14430 | OBSERVATION month map | parked value-mapping, value-capture | parked.md:501-514 | held |
| 14446 | dollar-in-pattern | lib/builtin/pattern | library.md:150-151 | held |
| 14456 | PROPOSAL args `:=` | (into one-equals) | — | held |
| 14463 | one-equals | bindings, binding-list, symbol, reference | precedence, modules | RS-8, RS-9 |
| 14499 | parentheses-transparent | export-list, binding-list, reference | core.md:3289ff | RS-1 |
| 14523 | DISCUSSION one-labelled-alternation | — | not applied alone | held |
| 14538 | one-labelled-alternation | core/modules/map, precedence | core.md:3246-3257, 2818-2829 | RS-1, RS-5, RS-12 |
| 14556 | number-or-text-literal | values/comparisons, lib/sets/between | core.md:2153; library.md:601 | held (`05` text) |
| 14580 | dotdot-is-sequence | lib/sets/between | library.md:606-609 | RS-4 (tuple bounds) |
| 14599 | ellipsis-sequence | core/patterns/sequence | core.md:360-361 | held; RS-10 |
| 14611 | one-strictness-control | lib/builtin/warn, options | library.md:169-226 | folded; no cite: RS-6 |
| 14624 | counting-family-home | lib/counting/*, assert, statements | library.md:638-785 | held; RS-11 |
| 14643 | zero-width-family-spelling | core/patterns/lookaround/ahead | core.md:470-472 | held (summary: RS-14) |
| 14653 | program-comments | core/operators/statements | core.md:3218-3220 | held; RS-15 |
| 14665 | LEAN+IDEA plus | — | superseded by 14681 | held |
| 14681 | plus-quantifier-or-addition | quantifiers, arithmetic, parked bracket-math | core.md:391-392, 2221ff | held |
| 14693 | underscore-group-name | core/labels/export | core.md:1147-1151, summary 8 | held |
| 14704 | numeral-as-label | core/labels/numbers | core.md:1655-1667, 1693 | folded; no cite: RS-6 |
| 14714 | hit-name-or-call-label | lib/search/occurrences | library.md:491 | held |
| 14724 | restriction-word-and-home | lib/builtin/options/restrictions | library.md:245-281 | held |
| 14737 | brace-count-underscore (+questions) | quantifiers/braces, bindings/unspecified | core.md:408-417, 3184 | RS-13 (insert table) |
| 14762 | naming-pass | lib strings/search/sort/counting | library.md | held (`exactly(@d, S, n)`, `_of`, snake_case) |
| 14776 | MANAGER empty-loop correction | core/conditions/form/optional-entry | (not re-run by this lens) | NOTED |

CRITIC COMPLETE ruling-syntax
