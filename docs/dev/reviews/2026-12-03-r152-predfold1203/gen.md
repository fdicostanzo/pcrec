# CRITIC GEN: predfold1203 (r152)

## Findings

### GEN-1 — CONFIRMED — design/doc — base sentence and two SUPPORTED readings still say a label named like a binding "wins, with the hide-label warning"
- Section: [core/labels/paths/binding-prefix] core.md:1491 (tree), base text, untouched by the subject:
  "A part label written in the definition with the binding's own name wins, with the hide-label warning."
  Its details readings, unmarked: core_details.md:1881 "(DES-6, the manager's) a part label written in the definition
  wins over a binding's or macro's name, with the hide-label warning — SUPPORTED as run (... predfix82_model.py HIDE)";
  core_details.md:1883 "(review r83 A5) ... where a part label written in the definition has the binding's own name, the
  label wins, with the hide-label warning — SUPPORTED as run (... `[A = A] SEQ A`: `A.h` the label's, with the warning)".
- Against: label-rhs-binding ("you can't _set_ a label to the same name as a current binding") and one-label-rule
  ("however the label is set"): `[A = A] SEQ A`, `A := /(?<h>\d)/`, sets label `A` where binding `A` is in scope: the
  compile error, never "wins". The sibling reading for macros WAS marked (core_details.md:1992, call-prefix: "NOT
  SUPPORTED after clash-spread-names"); these two and the base sentence were not. One-label-rule also widens it to the
  spelling `/(?<A>…)/ .. A`, which the base sentence (said of "a part label") would leave looking legal.
- Expected: core.md:1491 "A label set in the definition with the binding's own name, however set, is a compile error
  (label-rhs-binding, one-label-rule; core/labels/paths/argument-default)"; the two readings marked NOT SUPPORTED after
  label-rhs-binding / one-label-rule as 1992 is.
- Why the subject missed it: the sentence has no code span with a setting (SWEEP's regex sees none) and it says "hide-label
  warning", not `pcrec.label.hidden` (the term the subject restated). Pre-existing since 2026-12-02, but squarely in the
  one-label-rule census. Effort: 3 sentences. Blast radius: one base bullet + 2 readings; no printed answer moves.

### GEN-2 — CONFIRMED — doc — core/modules/binding-list still makes the hide warning "where the two name spaces meet"
- Section: [core/modules/binding-list] core.md:3513 "The rule on a binding that hides a label applies to each bound name."
  and core.md:3516-3518 "That the hide-label warning is where the two name spaces meet is the manager's addition (a
  reading), qualified by his caveat."
- After one-label-rule a name from a binding list (`{wd := weekday} := sys.import(…)`, a module-level line, in scope
  throughout) meeting a label of the definition is the one-label-rule COMPILE ERROR (the label's setting is in the
  binding's scope); the restated `pcrec.label.hidden` row (core/diagnostics/warnings, core.md:3776) now keeps only "a hole's
  own binding". So the two name spaces now meet at the compile error (label set in a binding's scope) and only residually at
  the warning (a binding whose scope does not reach the setting).
- Expected: "A bound name is a binding like any other: a label set in its scope with its name is the one-label-rule compile
  error; the hide warning only where a list is bound inside a hole (core/operators/statements)"; the "where the two name
  spaces meet" sentence names the error first. Effort: 2 sentences. Blast radius: one piece, prose only.

### GEN-3 — CONFIRMED — doc — parked/ideas/label-hygiene repeats the hide reading the subject restated in core
- Section: [parked/ideas/label-hygiene] parked.md:207-210: "what is left of hiding (a reading): a label written in the
  definition against a binding of the same name (`pcrec.label.hidden`, core/operators/statements), and a binding name a
  library adds under `{*} := sys.import(…)` (core/modules/all-symbols)."
- This is the verbatim OLD trigger the subject replaced at core/operators/statements (core_details.md:4324 history: "until
  then: ... and for binding names on a library adding one under `{*} := sys.import(…)`") and at the warnings row; parked.md
  still says the `{*} := sys.import(…)` name is a HIDING case. Under one-label-rule it is the compile error.
- Expected: "what is left of hiding: a label against a binding whose scope does not reach its setting, a hole's own binding
  (`pcrec.label.hidden`, core/operators/statements); a library name under `{*} := sys.import(…)` meeting a label set in
  its scope is the one-label-rule compile error (core/modules/all-symbols)". Not caught because the record's `tags:` line
  names no parked piece and the lane cited by tag. Effort: 1 sentence. Blast radius: parked prose only.

### GEN-4 — CONFIRMED — doc — two clauses name a clash cause one-label-rule made unreachable
- (a) [core/modules/default-set] core.md:3586-3588 (the shadow bullet, untouched): "In pattern position a bare name that is
  a label written in the definition (…) and a binding in scope, one this line brings included (ruled, clash-spread-names),
  is the compile error naming `pattern(x)` or a rename (ruled, bare-label-clash)". A name `{*} := pcrec` brings is in
  scope over the whole program, so the label of that name can only exist by being SET in its scope: the one-label-rule
  error fires first; "one this line brings included" can no longer reach bare-label-clash. The subject itself says so at
  lib/builtin/pattern (library.md:192 "the clash keeps only a binding whose scope does not reach the label's setting, a
  hole's own binding its one case today") and in library_details.md:246 (the old "names entering scope from outside"
  reading NOT SUPPORTED). The default-set bullet contradicts both.
- (b) [core/modules/all-symbols] core.md (all-symbols bullet 4): "A name a library adds later is a binding in scope under
  `{*}`, so it can break a program that used `{*}`: a label set to that name, or a bare name in pattern position, becomes
  a compile error". The second cause is unreachable as a separate cause for the same reason (the bare name is a clash only
  if the label is set, which is the setting error first).
- Expected: (a) drop "one this line brings included (ruled, clash-spread-names)" or restate "a spread name meets a label
  only at its setting: the one-label-rule error (next bullet)"; (b) "a label set to that name, by any spelling, becomes a
  compile error". Effort: 2 clauses. Blast radius: prose; no printed line.

### GEN-5 — CONFIRMED — doc — occurrences offers `[hits = …]` as a usable form; its reading still says "legal"
- Section: [lib/search/occurrences] library.md:562 (base): "A condition after it reads the LAST hit's own labels, through
  the macro's name (…) or a label on the call; his example: `[ hits = occurences(...) ] & (hits.hit: <5)`". Details
  library_details.md:765 (a reading, unmarked): "his example `[hits = occurrences(/\d+/)] & (hits.hit: <5)` is legal (a
  part label the definition writes) … — SUPPORTED".
- `hits` is a first-level name (core/modules/default-set's table; SWEEP's own FIRST set contains it), so under the stated
  convention "Every printed program in these documents assumes `{*} := pcrec` first" (core/operators/statements) the
  example is the label-rhs-binding / one-label-rule compile error — exactly call-prefix's printed line "A part label named
  like the macro: modes: a compile error (`[hits = occurrences(/\d+/)] & …`)" (core.md:1587). The sentence presents it as
  the way to label the call, unmarked; SWEEP1203 exempts it as "his quoted words" (model: `quoted = 'his example: \`[ hits =
  occurences' in l`), so the one check over this site was written to skip it.
- Expected: keep his words, mark them: "his example, `[ hits = occurences(...) ] …`, is the compile error under `{*} :=
  pcrec` since clash-spread-names (core/labels/paths/call-prefix): label the call `[h = …]`"; the 765 reading marked NOT
  SUPPORTED after clash-spread-names as core_details.md:1992 was. Pre-existing (2026-12-02), in the census by one-label-rule.
  Effort: 2 sentences. Blast radius: one base bullet, one reading; no printed answer.

### GEN-6 — CONFIRMED — maintenance (evidence) — SWEEP1203 cannot fail on three arms it claims to cover
- Model: docs/dev/lanes/predfold1203_evidence/predfold1203_model.py sweep() (lines ~437-464). Its verdict sentence (core_details
  argument-default reading (4)/"The SWEEP") claims: no printed program "sets a label, by any spelling, … named like a
  first-level name … or a binding of the same line, except on a line that IS the error". The brief's scope also names a
  macro's parameter (the lane's own reading (2) says "a body's parameter … a label the body sets of its name is the
  one-label-rule error").
- Repro: I lifted SETRE, heads_of and the judge loop verbatim into scratch gen/work/mut.py and fed planted printed lines:
  M1 `R(l) := /${[l = /\d/]}xx/` (an unmarked parameter set as a label, a printed line with answers) -> NOT SEEN (binds =
  same-line `:=` names MINUS heads_of(l), so every head parameter, marked or not, is removed); M2 `R(v) := /(?<v>${v})xx/`
  -> NOT SEEN; M3 a WHOLE/SEARCHED/FIND-ALL line setting `(?<count>…)` whose gloss says "`[count = …]` would be a compile
  error" -> PASS ("about the error": `'compile error' in s or 'compile error' in l and printed` exempts ANY printed line
  containing the words); M5 a setting split across a line break -> NOT SEEN (stated limit). Control: M4 a same-line
  binding `A := /a/` with `(?<A>a)` -> CAUGHT (the arm the plant s6 exercises).
- Also: BASE = ('core', 'library', 'parked') only; the three _details files (which carry SUPPORTED readings quoting programs,
  e.g. GEN-1's `[A = A] SEQ A`, GEN-5's `[hits = …]`) are not scanned; my scan of them found ~45 named settings, all
  history/readings, none flagged by any check.
- Answer effect: none found — my own sweep with parameters added (gen/work/sweep2.py) finds the one unmarked-parameter
  setting in the base files, core.md:3115 "The label parameter not marked: modes: a compile error (`R(x, A)`, …, R(l, v) :=
  `/${[l = v]}xx/`)", already an error line. So the claim holds TODAY by inspection, not by the check.
- Fix: (i) binds = same-line `:=` names plus UNMARKED head parameters (exclude only `->p` symbols); (ii) "about the error"
  only when the printed line's answer field is `modes: a compile error`/`modes, a compile error`; (iii) plants for M1 and
  M3. Effort: ~10 lines + 2 plants. Blast radius: evidence only.

### GEN-7 — CONFIRMED — design/doc — label-needs-mark is now one-label-rule's parameter row: two rules, two messages, no precedence
- [core/operators/bindings/label-needs-mark] (ruled 2026-11-27): "A body that writes a label under the name of a parameter
  not marked as a label (`[l = …]` with `l` not `->l`) is a compile error at the definition, the message naming the mark";
  its rows cover `[l = …]`, `(?<:${l}>…)` and `(?<${n}>…)`. A parameter is a binding ("A parameter's name is not a label:
  … a binding variable not a label", core/operators/bindings; "an inner binding or parameter … hides the outer one").
- The subject's reading (2) at [core/labels/paths/argument-default] (core_details.md:2095): "a body's parameter (in scope over
  the whole body, so a label the body sets of its name is the one-label-rule error)". So `R(l, v) := /${[l = v]}xx/` is
  now decided by two rulings with two different messages: label-needs-mark's "a symbol is marked `->l` in the head"
  (core.md:3115) vs label-rhs-binding's stated message "write B(A): the placed binding is read as A" (errors table) /
  one-label-rule reading (1) "names the binding and offers a rename or naming the imports". Neither piece cites the other
  (grep: no line in core.md/core_details.md mentions label-needs-mark beside one-label-rule or label-rhs-binding).
- Also implicit: one-label-rule must NOT reach a symbol `->a` (a label with two names, core/operators/bindings/label-variables;
  `S(->a) := [a = /\d/]` is printed legal at label-variables, label-omitted, symbol-through-call, reference-call). That a
  symbol is not "a binding in scope" is true by the documents' kinds, but no sentence of the one-label-rule fold says it, and
  "a body's parameter" in reading (2) does not distinguish marked from unmarked.
- Expected: label-needs-mark's statement says it is one-label-rule's row for an unmarked parameter, its message (the mark)
  the row's message; argument-default's reading (2) says "an UNMARKED parameter (label-needs-mark's row); a symbol `->l`
  is a label, not a binding". Effort: 2-3 sentences. Blast radius: two pieces, the errors table cell; no answer moves.

### GEN-8 — CONFIRMED — doc (minor) — parked/ideas/spread-names-yield not widened to the named group
- [parked/ideas/spread-names-yield] parked.md: "Today a spread name is a binding in scope like any other, and setting a label
  of its name is a compile error (ruled, clash-spread-names)". The one-label-rule ASK named this piece as the relief for its
  new cost ("the pasted-PCRE cost bounded by named imports and the accepted `{*}` cost, relief parked as
  spread-names-yield", record_tail). The piece does not say the clash now includes a named group in pasted PCRE
  (`(?<count>…)` under `{*}`), the case most likely to meet its trigger ("the first test suite that hits a spread-name
  clash"), nor cite one-label-rule. Not cited because the record's tags name no parked piece.
- Expected: "… setting a label of its name, by any spelling (a named group in pasted PCRE included: one-label-rule), is a
  compile error"; Source line adds one-label-rule's forces. Effort: 1 clause. Blast radius: parked only.

### GEN-9 — PROPOSAL (not a finding against the subject) — SIBLING OF A FAMILY: the name-vs-name rules as one table
one-label-rule is not the third but roughly the seventh member of a family that is today spread over at least nine
pieces, each with its own sentence and (where stated) its own message. Rows, keyed by (the name met, the name meeting
it, the relation) -> verdict, message, home:
| # | meets | relation | verdict today | home |
|---|---|---|---|---|
| 1 | label SET (any spelling) vs program binding / spread name | label set in binding's scope | compile error, "rename / name the imports" (reading 1) | label-rhs-binding + one-label-rule, clash-spread-names |
| 2 | label SET vs unmarked parameter | same | compile error, "mark `->l`" | label-needs-mark (GEN-7) |
| 3 | label SET vs placed binding written out `[A = A]` | same | compile error, "write B(A)" | label-rhs-binding |
| 4 | label SET vs macro name (`[hits = …] & hits(…)`) | same | compile error | call-prefix (via clash-spread-names) |
| 5 | bare use vs label + binding both visible | binding scope does not reach the setting | compile error naming `pattern(x)`/rename | bare-label-clash |
| 6 | binding DECLARED vs a label of the definition | same configuration as 5 | warning `pcrec.label.hidden` | core/operators/statements |
| 7 | label vs itself inside its setting | own name | recursion, under construction | lib/builtin/pattern |
| 8 | binding vs binding, two spreads / two heads | siblings | compile error | all-symbols, call-forms |
| 9 | binding vs outer binding | inner scope | legal (shadow) | core/operators/bindings |
| 10 | label vs label, one PCRE literal, `\k<h>` | siblings, no `(?J)` | compile error | core/labels/backreferences |
| 11 | `$h` and `h` in one condition | siblings | compile error | core/conditions/form |
| 12 | binding naming itself | own name | PLAN binding-own-name | lib/builtin/pattern details |
| 13 | symbol `->a`: one label, two names | alias | legal by design | label-variables |
- Observation: rows 1-4 are ONE rule since one-label-rule ("a label may not share a binding's name in scope, however it
  is set") and differ only in their MESSAGE; rows 5 and 6 are one configuration (a hole's own binding) seen from its two
  ends, one an error and one a warning; rows 8-9 and 10-11 are the binding-binding and label-label axes of the same
  matrix. Unifying = one declared table "kind of the existing name x kind of the new name x scope relation -> verdict,
  message" in core/operators/statements (or core/modules/names), each current piece keeping its examples and pointing at
  its row. Fits the house preference for declared first-match tables over dispersed sentences; the third-member
  threshold is passed (rows 1, 2, 3, 4 alone).
- Trigger to do it: now is cheap (no build), but at the latest the next name-vs-name ruling (binding-own-name is queued
  "to ask when recursion's meaning is built") or the first build step of name resolution.

### GEN-10 — PROPOSAL — GENERAL FORM + what it deletes + unlocks (with triggers)
- GENERAL FORM: "In any scope a name has ONE kind. A name introduced as a label (by any spelling: `[x = …]`, `(?<x>…)`,
  `(?<:x>…)`, a hole-named group) where a binding of that name is visible, OR introduced as a binding where a label of that
  name is visible, is a compile error; bindings shadow bindings by scope; labels repeat as settings of one label." The
  three rulings are instances: one-label-rule is the label-introduced-second direction made spelling-blind
  (meaning-not-spelling, the force he named in his reservation); bare-name-in-hole is the consequence that a bare name,
  being unambiguous in kind, resolves the same in every pattern position, the hole included; named-group-binding-name's
  reversal is the general form refusing a spelling exception. The subject is CONSISTENT with this form (no contradiction
  found): it stops at the label-second direction and keeps rows 5/6 of GEN-9 for the binding-second direction.
- What it would DELETE (if the binding-second direction is ruled the error too — the mirror; today only the hole's own
  binding reaches it, and per the subject's own reading (2) no printed program does): bare-label-clash as a rule (the
  "both" case can no longer arise); the `pcrec.label.hidden` row and its three restated sentences (statements,
  warnings, binding-list GEN-2, parked label-hygiene GEN-3); the "both" rows of the bare-name-conditions table (left of
  `:` "a name both is the placement", value side "both the clash compile error") and the draft reading at
  core/conditions/form; the "with no binding of its name" qualifier of statements exception 2 and of bare-label-pattern;
  NAMEGRID1203's third name state; the default-set/all-symbols clash clauses of GEN-4. Rule count: two rules and one
  warning become one row of GEN-9's table.
- Cost to put: a hole-local binding may not reuse a label name of the definition (`/${ x := /\w/ ; x }/` beside `[x = …]`
  becomes an error at the binding); conservative-first holds (an error can be relaxed later), as in the one-label-rule ask.
- UNLOCKS, each with its trigger:
  U1 the deletions above — TRIGGER: one owner ruling on the mirror ("a binding may not be declared where a label of its name
     is visible"), askable now with the hole example; the slug might be one-name-rule.
  U2 a resolver with a single kind per name per scope (no context-dependent label/binding choice except the label slots of
     statements exception 2) — TRIGGER: the build of the predicate front end's name resolution.
  U3 per-row messages (rename / name the imports / mark `->l` / write `B(A)`), settling one-label-rule reading (1) as
     UNTESTABLE today — TRIGGER: the diagnostics-wording step of that build (D26 tier: wording is low priority, rows are not).
  U4 spread-names-yield as a row variant (spread binding vs label set: yield instead of error) rather than a separate
     mechanism — TRIGGER: its own parked trigger, the first suite hitting a spread-name clash (likelier now with pasted PCRE
     named groups, GEN-8).
  U5 a static "name kind" listing per definition (tooling/LSP, the reader's "is this bare name a label or an import" cost
     told under all-symbols) — TRIGGER: the first user-facing tooling request; zero-cost once U2 exists.

## PROBED-AND-HELD

- Census terms grepped over all six predicate files in the clone (counts per file taken): named group, `(?<:`, `(?P<`,
  `(?'`, part label, label-rhs-binding, bare-label-clash, clash-spread-names, `pcrec.label.hidden`, "label written in the
  definition", "names entering scope from outside", `${x}`, "value side", "hole's content", meaning-not-spelling, the three
  slugs, hide-label/hiding. Every non-quote, non-history hit read. UNAFFECTED (held): errors-table cells (core.md:3731,
  restated by the subject; the clash cell is still true, its reach narrowed); statements exception 2 (core.md:3881, "pattern
  position" covers the hole by bare-name-in-hole); core/conditions/form 1787/1791 (value side of `:`, not the hole; the "both"
  rows have the subject's draft reading); core.md:2032 (a hole's content belongs to its definition: unrelated);
  core/holes/pattern and core/holes/value bullets (subject); all 27 `${x}` hits in core.md (parameters in holes, a literal
  `${x}`, not bare labels); core/modules/all-symbols bullet's "a label set to that name" (spelling-neutral; GEN-4 only for
  the second cause); call-prefix printed `[hits = …]` line and argument-default "Written out" (marked errors);
  core_details 1992 (marked NOT SUPPORTED); spread-names-yield aside from GEN-8.
- Reclassification of printed lines: SWEEP's 9 hits reproduced exactly by my independent scan (gen/work/sweep2.py) over the
  base files; adding unmarked AND marked head parameters found 37 more settings, all of symbols `->l`/`->a` (legal by
  label-variables) except core.md:3115 (already the label-needs-mark error line). A per-piece scan (bindings declared
  anywhere in the piece, gen/work/sweep3.py) found only false hits (separate examples reusing `x`). Details files: ~45 named
  settings, all history or readings; stale-but-historical: core_details.md:906 reading `M([x = [date = isodate]])` (base
  renamed to `dt` 2026-12-02, the reading records the old run; left as history-of-a-run, not filed).
- SWEEP1203's plant s6 (a printed `(?<count>…)` line) does fail it (sabotage.out); the arms in GEN-6 are the ones no plant
  exercises. Re-ran nothing of the model (committed .out read; logic lifted and mutated in gen/work/mut.py).
- named-group-binding-name's withdrawn readings: marked moot, never folded into base text (held).
- The subject is consistent with the general form of GEN-10 (no sentence contradicts it).
CRITIC COMPLETE
