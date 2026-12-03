# The predicate language: parked ideas (base file)

Ideas that are NOT in the language: one piece per item of `docs/design/predicates_future.md` that is still an idea,
plus the owner's ideas recorded since. A parked piece defines nothing. Its trigger, source and sketch are in
`parked_details.md` and in `docs/design/predicates_future.md` under the item number. Items 16 and 22 (the place
table) and item 21 (the rx module) are also in the language (core/model/places, core/patterns/sequence); their
parked pieces keep what is still only an idea.

## Ideas   [parked/ideas]

### First/rest binding with recursion   [parked/ideas/first-rest]   parked 2026-11-19
A binding that takes a tuple's first part and the rest, defined recursively.
Trigger: a problem that needs a way of composing over a tuple's parts that the language does not give (it gives
  dictionary order, and each part written out).
Source: the ideas file item 1 (its whole text in the details entry).
modes: n/a (parked: not in the language)

### Finer-grained transforms   [parked/ideas/partial-transforms]   parked 2026-11-19
A modifier applied to some parts of a tuple set only, for dictionary-order comparisons that mix parts.
Trigger: an example where a dictionary-order comparison mixes parts that need different modifiers and neither
  workaround serves.
Source: the ideas file item 2 (its whole text in the details entry).
modes: n/a (parked: not in the language)

### A default that is a set of several strings   [parked/ideas/default-set]   parked 2026-11-19
A default written `some(…)` (or an every-value form): a missing field means any of these, or does not matter.
- `all` is retired (lib/counting/some); a one-string default and the optional entry `?:` are the author's
  controls on an absent label today (core/conditions/defaults, core/conditions/form/optional-entry). `?:` already
  lets an absent label stand for any value of its domain (optional-general (a)), so what is left of this idea is
  the author's own set written out, with `?:`'s mechanism (the manager's reading).
Trigger: a problem where a missing field means "any of these" or "does not matter" and the explicit alternative (`|
  (h: 10)`) is not enough.
Source: the ideas file item 3 (its whole text in the details entry).
modes: n/a (parked: not in the language)

### An "unset" member in a value set   [parked/ideas/unset-member]   parked 2026-11-19
A value set with a member meaning "unset", in place of the extra alternative for an optional field.
Trigger: the extra-alternative spelling for an optional field shows up in real examples.
Source: the ideas file item 5 (its whole text in the details entry).
modes: n/a (parked: not in the language)

### An author-written "ran but no value" value   [parked/ideas/empty-value]   parked 2026-11-19
An empty value an author writes for an `x*` loop that ran zero times.
- The author's controls over an empty loop are the default and the optional entry `?:` (core/conditions/defaults,
  core/conditions/form/optional-entry).
Trigger: an example where the empty case must be singled out and `+`, `some`, `count` do not serve.
Source: the ideas file item 6 (its whole text in the details entry).
modes: n/a (parked: not in the language)

### A default read when a reached loop runs zero times   [parked/ideas/zero-loop-default]   parked 2026-11-19
One stated value read when a reached loop ran zero times.
- The label's default now does this: a default is read wherever its label is absent, a loop that ran zero times
  included (core/conditions/defaults).
Trigger: an example where an empty list should be read as one stated value.
Source: the ideas file item 7 (its whole text in the details entry).
modes: n/a (parked: not in the language)

### `count` / `some` over a field reference   [parked/ideas/field-count]   parked 2026-11-19
`count(other(h))`, `some(other(h))`: counting or testing over a field reference.
- The field reference is the paused sigil (parked/ideas/other-side-sigil); `some` and `count` over a condition stay
  (lib/counting/some, lib/counting/count).
Trigger: a use of a field reference with real value beyond rejecting an empty loop (counting every setting, as in the
  draft's `length(S)` body, is a candidate to be argued, not a trigger met).
Source: the ideas file item 8 (its whole text in the details entry).
modes: n/a (parked: not in the language)

### A meaning for a label named twice in one condition   [parked/ideas/label-twice]   parked 2026-11-19
A meaning for a label named twice in one condition, where today it is refused.
Trigger: a meaning for the repeated label that has a real use and cannot be written another way.
Source: the ideas file item 9 (its whole text in the details entry).
modes: n/a (parked: not in the language)

### A debugger (explainer) for writing conditions   [parked/ideas/explainer]   parked 2026-11-19
A tool that explains why a condition held or failed on a subject.
Trigger: the first build go for any predicate piece (the explainer's design then rides with it).
Source: the ideas file item 10 (its whole text in the details entry).
modes: n/a (parked: not in the language)

### Restricting a default to the values the label could hold   [parked/ideas/default-range]   parked 2026-11-19
A default restricted to the values its label could hold.
- Answered in part: a default may be any text, with a warning only on a default that can never be used
  (core/conditions/defaults, core/diagnostics/warnings).
Trigger: an example of an author bitten by an out-of-range default.
Source: the ideas file item 11 (its whole text in the details entry).
modes: n/a (parked: not in the language)

### A warning a macro raises about its own arguments   [parked/ideas/macro-warning]   parked 2026-11-19
A library macro raising a warning on a property of its arguments' constant sets.
Trigger: a second library-macro diagnostic wanted beside the mark-in-none one, or the first predicate build go (the
  diagnostics list is then designed as a whole, item 10's explainer with it).
Source: the ideas file item 12 (its whole text in the details entry).
- The mark-in-none diagnostic the trigger names left the language with the per-part mark; the optional entry `?:`
  carries the mark's existential again, per entry over the label's domain, but stands in no group question, where
  mark-in-none lived; the trigger reads as a first library-macro diagnostic wanted (details).
modes: n/a (parked: not in the language)

### One nested-relation statement for spans, passes and occurrence hits   [parked/ideas/nested-relation]   parked 2026-11-19
One statement of the nested relation between spans, passes and occurrence hits.
Trigger: (1) a LIST INSIDE A LIST ITEM wanted (a nested loop); (2) a request to COUNT REPORTED MATCHES (a span-level
  count); (3) **condition-not** re-asked (`!` on a condition, recorded as told-not-ruled in COND-FAMILY).
Source: the ideas file item 13 (its whole text in the details entry).
modes: n/a (parked: not in the language)

### Another reading of a searched condition   [parked/ideas/match-then-judge]   parked 2026-11-19
The pattern returns its match first, then the condition judges it.
Trigger: authors are surprised by a shorter stretch being reported in searched programs; D196's retry is re-opened; a
  "judge the finished match" mode is asked for by name.
Source: the ideas file item 14 (its whole text in the details entry).
modes: n/a (parked: not in the language)

### Check the spelling principle against repeatedness   [parked/ideas/spelling-check]   parked 2026-11-19
A check that the spelling principle (*) survives the rules keyed on repeatedness.
Trigger: the next revision of predicates_draft.md that touches repeatedness, or the first predicate build go.
Source: the ideas file item 15 (its whole text in the details entry).
modes: n/a (parked: not in the language)

### One place table for nested programs   [parked/ideas/place-table]   parked 2026-11-19
Every place a program stands as a (text, mode) row with a column for what crosses its boundary; taken up as core/model/places.
see: core/model/places
Trigger: the owner unparks **whole-text**; a second nested place gains conditions (a positive lookahead's labels, a
  `file.records` item with `!`); the per-place prose drifts again.
Source: the ideas file item 16 (its whole text in the details entry); a review's general-form note, filed by the manager.
modes: n/a (parked: the idea; its first cut is the core piece)

### An ordered table   [parked/ideas/ordered-table]   parked 2026-11-19
A filtered program keeps its row order in every place.
Trigger: the owner's answer to **branch-scope**; the next library body that puts a FILTERED argument in a hole;
  **when-meaning** answered "its body".
Source: the ideas file item 17 (its whole text in the details entry).
modes: n/a (parked: not in the language)

### The Kleene completion rule for a joint condition with an absent part   [parked/ideas/kleene-completion]   parked 2026-11-19
A Kleene completion rule for a joint condition one of whose parts is absent.
Trigger: the owner's answer to **record-under-not** (predicates_draft.md §R.8 item 7), if it asks for the record to
  equal the AND of its entries under `!`.
Source: the ideas file item 18 (its whole text in the details entry).
modes: n/a (parked: not in the language)

### Atomic: not backtracked into once matched, and its spelling   [parked/ideas/atomic]   parked 2026-12-02
A pattern that is not backtracked into once it has matched, and how to spell it.
see: core/patterns/atomic
Trigger: "the start of a different discussion" (his words); raise it when the next revision is stable or when he asks.
It returned with domain-context as a "don't go back" operator, now in the language: the no-go-back point `::`, PCRE's `(*SKIP)` (core/patterns/no-go-back), not atomic. Atomic itself is in the language (core/patterns/atomic); the other verbs stay here: `(*COMMIT)`, `(*PRUNE)`, `(*THEN)` and a stronger verb (a run of three or more colons, reserved: the manager's reading), all parked.
- THE CUT-SCOPE LADDER (critics' general form; PLAN): how much a rejection abandons, weakest first; "longer is
  stronger" leaves room for colon runs only above `::`, one colon being the condition.
| rung | abandons | the search goes on at | spelling |
|---|---|---|---|
| possessive `x++`, atomic | backtracking into the part | the same attempt, before the part | in the language |
| `(*THEN)` | the enclosing alternative | its next alternative | none (parked) |
| `(*PRUNE)` | this start | the next start | none (parked) |
| `(*SKIP)` | this start and the text before the point | the point | `::` (in the language) |
| `(*COMMIT)` | the whole search | nowhere: no match | none (parked); a colon run, reserved |
- In Perl 6 (Raku) the colons are cuts of other rungs: `::` there fails the enclosing alternation, the `(*THEN)`
  rung (parked here), while pcrec's `::` is `(*SKIP)` (SUSPECTED, from knowledge, not run). Trigger for the ladder: the owner
  asks for `(*COMMIT)` or `(*PRUNE)` (parked), `(*THEN)` or "fail this alternative"; tell him the Raku difference then.
Source: the ideas file item 19 (its whole text in the details entry).
modes: n/a (parked: not in the language)

### Capability opt-ins declared in the source   [parked/ideas/capability-optins]   parked 2026-11-19
Opt-ins declared in the source (`sys.options.on(…)`, a placeholder) for capabilities outside plain regex.
Trigger: the atomic discussion (item 19), or the first build step that has to say how an opt-in is given.
Source: the ideas file item 20 (its whole text in the details entry).
modes: n/a (parked: not in the language)

### Building patterns without rx literals   [parked/ideas/rx-module]   parked 2026-11-19
An `x` module of named pattern constructs and a sequence operator; its parts the owner ruled are core/patterns/sequence and lib/rx.
see: core/patterns/sequence lib/rx/repeat lib/rx/classes
Trigger: none recorded in the ideas file (the item names its next step, a design note then the owner, not a trigger).
Source: the ideas file item 21 (its whole text in the details entry); the owner's request in the record.
modes: n/a (parked: the idea; its ruled parts are the core and library pieces)

### One place table as the definition's skeleton   [parked/ideas/place-table-skeleton]   parked 2026-11-19
The definition's nested-place sections rewritten around ONE table of places, the general form of item 16.
see: core/model/places parked/ideas/place-table
Trigger (the ideas file's words): `the owner's answers to rev 24.1's §R.8 questions (the table's open cells),`
  `or the next full revision of §R, whichever comes first`.
Source: the ideas file item 22 (its whole text in the details entry); a review finding, filed by the manager.
modes: n/a (parked: the idea; the core piece is the table)

### One severity-by-selector table for the warning controls   [parked/ideas/severity-table]   parked 2026-11-19
One table of severity by selector for the three warning controls.
Trigger: the next design step on warnings or on `sys.options.on` (item 20), or any build of one of the three controls,
  whichever comes first.
Source: the ideas file item 23 (its whole text in the details entry).
- Its trigger has fired: the program options (lib/builtin/options) were a design step on `sys.options.on`. The table is
  not made; its general form, one table of the file settings (what each governs, its reach, whether it crosses an
  import or a hole, its strength), is planned, this table its warning column.
modes: n/a (parked: not in the language)

### For the user documentation: the things a reader will get wrong   [parked/ideas/user-doc-traps]   parked 2026-11-22
A list of the things a reader will get wrong unless told, for the user documentation.
Trigger: the first user documentation of the predicate language (docs/guide/ tier); until then the manager appends.
Source: the ideas file item 24 (its whole text in the details entry).
- A user's macro passes none of its argument's labels on unless its author writes the export list on the spot: his
  pair, `hide(x) := /${x}/` (none) and `identity(x) := /${[{*} = x]}/` (all), match alike and export differently;
  the provided library's convention covers provided bodies only (lib/convention/argument-labels).
modes: n/a (parked: not in the language)

### Label hygiene for libraries   [parked/ideas/label-hygiene]   parked 2026-11-22
Label hygiene for libraries: the macro-variable problem.
Trigger: the rx-module discussion, or the first library file with labels.
Source: the ideas file item 25 (its whole text in the details entry).
- Partly overtaken: a library label is reached only through its source (core/labels/paths/label-reference,
  core/labels/paths/call-prefix), so two patterns' `h` meet only in the user's own prefixed text; a provided body's
  groups are labels only (core/labels/label-only-group); a pattern exposing only what it declares is
  parked/ideas/declared-labels. What stays parked: whether a collision left is worth a rule.
- His observation, "The textually visible rules solves a problem of a label from a binding reference hiding another
  binding": no hiding is left (the manager's reading): in any scope a name has one kind (ruled, one-kind-per-name:
  core/operators/statements), so a label never meets a binding of its name, a name a library adds under `{*} :=
  sys.import(…)` included (the setting is then a compile error: core/modules/all-symbols). At the part grain default-export (a part used alone exports nothing) and
  export-list (a part's labels taken one by one) narrow what can meet (core/labels/export/export-list).
modes: n/a (parked: not in the language)

### A condition with a label parameter   [parked/ideas/label-parameter]   parked 2026-11-22
A condition with a label parameter, bound where it is used.
Trigger (the ideas file's words): `the library discussion (items 12, 20, 23, 25), or the first revision of the draft`
  `after rev 25 that takes up reusable conditions`.
Source: the ideas file item 26 (its whole text in the details entry).
see: core/operators/bindings/label-variables
- The THING is ruled as core/operators/bindings/label-variables (the symbol) and core/operators/bindings/reference (the label reference),
  which supersedes this entry; kept as
  the ideas file's record. Its question whether the body may read labels that are not parameters is answered: no
  (core/holes/bare-condition/bound-condition, core/holes/bare-condition/nested-scope).
modes: n/a (parked: not in the language)

### An empty argument position   [parked/ideas/empty-argument]   parked 2026-11-23
A call that leaves a position empty, `row(,"level", …)`, in place of passing every argument.
Trigger: the first macro whose callers mostly leave one position unused.
Source: his words on label-parameter-omitted, "if we choose to allow that" (the details entry).
see: core/operators/bindings/label-omitted core/operators/bindings/call-forms core/operators/bindings/unspecified
- call-forms is ruled: an argument written as `_` is a part not written (core/operators/bindings/unspecified); a
  position left out of the record entirely stays this idea.
modes: n/a (parked: not in the language)

### A reference by the label mark, for users   [parked/ideas/reference-kind]   parked 2026-11-27
A symbol naming a label the caller already has (`A(->a, B) := B & (a: 5)`), read but never set: the symbol mark as a reference; users declare a reference in the head, `<-ymd`.
Trigger: a user macro that the declared reference (core/operators/bindings/reference) cannot write and the label mark can.
Source: his label-kinds ruling and his param-reference ruling (the details entry).
see: core/operators/bindings/label-kinds core/operators/bindings/reference core/holes/bare-condition/bound-condition
- The declared reference in the head is the taken form ("param-reference: yes all four"; "argument-kinds: agree all
  8", lines 5 and 6); the symbol-mark reference stays a compile error naming the reference form
  (core/operators/bindings/label-kinds, "The reference kind by the label mark").
modes: n/a (parked: not in the language)

### A declared label interface   [parked/ideas/label-interface]   parked 2026-11-27
Every parameter may carry a declared label interface in the export list's named forms, checked at the call and the body's only access to its argument's labels; placed or not is a separate question.
Trigger: the owner's answer to reference-example-checked, or the spelling step for a head's list and a place's list.
Source: a critic round's general form, filed by the manager as a unification candidate (the details entry).
see: core/labels/export/named-list core/operators/bindings/reference lib/convention/argument-labels core/operators/bindings/macro-types lib/planned/standard core/holes/bare-condition/bound-condition core/labels/rule/argument-place
- Its members, each a piece today: the named list on a place (placed, declared at the place); the declared
  reference (unplaced, declared in the head); the `{*}` convention (placed, interface "all"); macro-types' meaning
  (ii) (an interface named by a binding's exports); the natives' reference kind (unplaced, by value); a bound
  condition's target, which the head supplies.
- Under it argument-is-gate reads an undeclared interface as a gate named by the body's label; the four
  param-reference lines, named-list-use's three edges and the door are one rule set. No rule changes and no answer
  moves by filing it.
- Unlocks, each with its trigger: `checked` and his named-list purpose (a date-shaped argument) get one spelling,
  placed and declared (the answer to reference-example-checked); macro-types' meaning (ii) closes as "the interface is
  a binding's export set" (macro-types next asked); the head's list against the place's list, settled once (the call
  carries no mark: core/operators/bindings/reference-call) (the spelling step); `date.weekday_of` written as a user macro (the planned natives defined).
modes: n/a (parked: not in the language)

### A label pre-defined as a symbol   [parked/ideas/label-symbol]   parked 2026-11-23
A label name declared ahead of its use, as a symbol, then passed to a label parameter.
Trigger: the declared-labels idea taken up, or a library needing one name across many calls.
Source: his approach 1, "maybe, a label can be pre-defined as a symbol" (the details entry).
see: core/operators/bindings/label-variables parked/ideas/declared-labels
modes: n/a (parked: not in the language)

### Optional positional macro arguments without defaults   [parked/ideas/optional-arguments]   parked 2026-11-23
A `?` mark in a macro's head for an optional positional argument with no default, so a head and a condition look closer.
Trigger: a head parameter that must be optional with no default and no `_` meaning (a position whose construct has no form without the part, so `max = _` cannot stand in).
Source: his question on optional-label-general (the details entry).
- It would give `?` a second meaning, against his own reason for the `?:` operator: "then we aren't using ? For
  two different meanings" (core/conditions/form/optional-entry).
- His `max?` in a head would be `max = _`, a default of "not written" (the manager's suggestion, the call-forms
  play-out); call-forms is ruled without it.
see: core/operators/bindings/call-forms core/conditions/form/optional-entry core/conditions/form/optional-general
modes: n/a (parked: not in the language)

### A compile-time conditional in an expression   [parked/ideas/compile-time-conditional]   parked 2026-11-23
An expression that chooses between two values at compile time by a test (whether a set has a string, whether an argument is written), as his sketch of the repeat head's default.
Trigger: the owner wants ONE name for two forms one head cannot express (his `padded(blah)` and `padded(blah, 4)`), or a second split like padded_to.
Source: his sketch on label-hole-full, `max = ((min & 0)? _ :(min?min:))`, and the repeat-head ruling (the details entry).
- Its `?` `:` spelling meets the optional entry operator `?:` (core/conditions/form/optional-entry): a spelling for
  the spellings review, if it is taken up. The test exists today (`assert.nonempty`); the choosing expression does not.
see: lib/rx/repeat lib/assert/assert core/conditions/form/optional-entry
modes: n/a (parked: not in the language)

### The head as a binding list, and the call forms beside it   [parked/ideas/call-head-forms]   parked 2026-11-23
A macro's head read as a binding list a call binds against its record, with what that opens: a map written in place, a tuple or map spread over a head, variable arguments, and a macro taking a macro.
Trigger: one example each: a call whose settings come as a map; a rest parameter a user body needs; a user macro that must call a macro it is given.
Source: the manager's call-forms play-out, level 1 items 7 and 8 and level 2 items 9 to 12 (the details entry); none ruled.
- A macro taking a macro needs a termination rule with it: an expansion budget with a compile error over it, or
  parameter kinds declared in the head (core/operators/bindings/macro-types); the choice is his.
- Positional entries after named ones (the play-out's interleaving, beyond call-forms line 2's "for now") belong
  here; their trigger: the first call that reads better with a positional entry after a named one.
see: core/operators/bindings/call-forms core/modules/binding-list core/values/tuples core/operators/bindings/macro-types
modes: n/a (parked: not in the language)

### An explicit product of arrays   [parked/ideas/cartesian]   parked 2026-11-19
`cartesian(xx, yy, …)` (a placeholder): an explicit product of arrays.
Trigger: the next revision's hole-position table (it must say which positions take an implicit product), or the first
  library needing a product of parts. Half met: the lift (core/arrays/lift) is the implicit product of every
  operation's operands; which hole positions take one is still the table's.
Source: the ideas file item 27 (its whole text in the details entry).
modes: n/a (parked: not in the language)

### A count given as a filter over all numbers   [parked/ideas/count-filter]   parked 2026-11-19
A count given as a filter over all numbers ("even numbers through modulus").
Trigger: the rx module's `repeat` being designed past a number and an array, or a user asking for a parity or step
  count.
Source: the ideas file item 28 (its whole text in the details entry).
modes: n/a (parked: not in the language)

### A compile-time assertion inside a definition   [parked/ideas/assert]   parked 2026-11-19
`assert` (a placeholder): a compile-time assertion inside a definition.
Trigger: the library discussion, or the second construct that needs an argument rule a signature cannot express.
Source: the ideas file item 29 (its whole text in the details entry).
modes: n/a (parked: not in the language)

### String-level manipulation of an rx, as graph manipulation   [parked/ideas/string-level-rx]   parked 2026-11-19
`left_of(x, 2)`, `math.add(/\d/, 1)` on any rx: string operations as graph manipulation (phase two).
see: lib/strings/left
Trigger: phase two of the predicate build, or the first user program that needs a string function on a non-constant
  rx.
Source: the ideas file item 30 (its whole text in the details entry).
modes: n/a (parked: not in the language)

### Further unlocks of "a match is an rx"   [parked/ideas/match-is-rx-unlocks]   parked 2026-11-19
Unlocks of "a match is an rx" beyond what is built; nothing scheduled.
Trigger (any one of its unlocks):
- U1: [PRED-REREAD] / §13 O70 scheduled, or the first user program needing `unpadded`-shaped matching; the cut rulings
  (the owner's) go back to him with this fact.
- U2: the owner's answer to **array-in-hole**.
- U3: that primitive landing for the SEARCH side with a measured bench win; never built for the predicate language
  first.
- U4: a bench loss of a VM value hole to its enumerated DFA spelling beyond noise.
- U5: the first build go of the predicate language.
- U6: a user program needing a length-prefixed field.
Source: the ideas file item 31 (its whole text in the details entry).
modes: n/a (parked: not in the language)

### The array form in a hole, `${@y}`   [parked/ideas/array-in-hole]   parked 2026-11-19
`${@y}` (a placeholder): one of the earlier values; a future direction, not built, not defined now.
Trigger: a user program of the declared-then-used shape; or the array form's type being defined for conditions.
Source: the ideas file item 33 (its whole text in the details entry).
modes: n/a (parked: not in the language)

### A parameter restricted by `&` in a definition's head   [parked/ideas/restricted-parameter]   parked 2026-11-22
`example(g & /\d+/) := …` (his placeholder): a restricted parameter; the same to limit or overload operators.
Trigger: typed parameters taken up (phase two), or a second meaning wanted for an operator on non-numbers.
Source: the ideas file item 34 (its whole text in the details entry).
see: core/operators/bindings/macro-types
- The THING is under construction as core/operators/bindings/macro-types, which supersedes this entry; kept as the
  ideas file's record.
modes: n/a (parked: not in the language)

### A pass-through mark in a macro's head   [parked/ideas/pass-through-mark]   parked 2026-11-23
A parameter marked in the macro's head as passing its argument's labels on, in place of `[{*} = x]` on every spot.
Trigger: the first user macro with two or more spots needing the list, or the spellings review.
Source: a critic's unlock on the general form of core/principles/label-names-spot (the details entry).
see: lib/convention/argument-labels parked/ideas/user-doc-traps
- The general form: a name is visible where its spot is placed and listed. A mark in the head (a spelling such as
  `{*}x`, a placeholder) is one opt-in per parameter in place of the list on each spot (list_of's three spots,
  padded_to), and makes `hide` and `identity` differ in the signature, not only in the body.
modes: n/a (parked: not in the language)

### A form of its own for effects, and a condition operator   [parked/ideas/effect-form]   parked 2026-11-23
A spelling for effects (the capture request) apart from sets, and an operator joining a condition to a pattern apart from `&` and the sequence operator.
Trigger: a second kind of effect is built (the array request), or the capture request needs one more fence (the manager's trigger).
Source: his discussion with the capture-in-set ruling (the details entry).
see: lib/structural/capture lib/structural/capture/in-set core/filters/and core/filters/negation/effects
- The fences the capture request needs today: none under a negation, none inside a set operator, none on an open
  `0` (ruled); none with a value left of `:`, none inside a group question, none in `when`'s test (readings).
- A condition joined by `&` is already the general form (the manager's reading): `A & B` holds exactly when
  `A & ($0: B)` holds (core/filters/and), so the pattern filter is the special case; the effect is the stretch.
modes: n/a (parked: not in the language)

### Number operations over a base given by a class   [parked/ideas/class-base]   parked 2026-11-19
Number operations over a base given by a class: `/(?i)[\da-f]/` is base 16 (his idea).
Trigger: a user program needing hex or another base in arithmetic or a comparison; or item 34 taken up.
Source: the ideas file item 35 (its whole text in the details entry).
modes: n/a (parked: not in the language)

### `limited(x, n)`: a length limit as a macro   [parked/ideas/limited]   parked 2026-11-19
`limited(x, n)` (a placeholder name): a length limit as a macro, composed with `text.padded` (his proposal).
see: lib/modifiers/limited
Trigger: the library's macro list being specified; not before (his direction: no deep dives into one macro).
Source: the ideas file item 36 (its whole text in the details entry).
modes: n/a (parked: not in the language)

### Warnings as rows: form, places, look-alike   [parked/ideas/warning-rows]   parked 2026-11-19
Each structural warning is a row: the form it keys on, the places it fires, the look-alike it points at (a critic's idea).
Trigger: a third form-keyed warning with a hint (reached: the `join` warning); fold when the diagnostics section of
  the reorganized core file is written.
Source: the ideas file item 38 (its whole text in the details entry).
modes: n/a (parked: not in the language)

### A constant for the regex that matches nothing   [parked/ideas/never-constant]   parked 2026-11-19
A provided constant naming the regex that matches nothing (his idea with unset-in-hole).
Trigger: none recorded (the owner's remark in the record, not an ideas-file item).
Source: the record, the owner's unset-in-hole ruling (details).
modes: n/a (parked: not in the language)

### The other-side sigil   [parked/ideas/other-side-sigil]   parked 2026-11-19
A mark before a label path meaning "this label, of the other side of the `&`" (placeholder `other(h)`; never `^`, the lookahead), paused indefinitely by the owner.
Trigger: a use with "real value other than 'override a users own *'" (his words); rejecting the empty case of the
  author's own `*` loop (`some(other(h))`) is not one.
Source: the record, the field-reference entries and retire-paused (details).
see: parked/ideas/field-count core/values/tuples
modes: n/a (parked: not in the language)

### A syntax to declare a binding's labels   [parked/ideas/declared-labels]   parked 2026-11-22
A syntax to declare the labels a binding provides (the `ch` in `chars`), for clarity, not for correctness.
Trigger: macro types being designed (core/operators/bindings/macro-types), or the first library file with labels.
Source: the record, count-in-set's ruling entry (his words in the details entry): "aside: perhaps we will need a
  syntax to declare the ch in chars. i am wonderings not for correctness but clarity."
see: core/labels/export lib/modifiers/length core/labels/paths/binding-prefix
modes: n/a (parked: not in the language)

### Unqualified labels after a binding defined above   [parked/ideas/unqualified-after-definition]   parked 2026-11-22
A binding defined above in the same program (`isodate := …`) would let its later uses refer to its labels without qualification; parked by the owner himself.
Trigger: his taking it up, or the idiom `isodate & (isodate.year: …)` proving too heavy in the worked examples.
Source: the record, the label-reference ruling entry (his words in the details entry).
see: core/labels/paths/label-reference
modes: n/a (parked: not in the language)

### An export list giving two labels one name   [parked/ideas/export-two-labels]   parked 2026-11-25
An export list on a part label that gives two of the part's labels one name, so a caller asks one group question over both.
Trigger: adapting a library's labels from the user's side ("you might be using a library and want to adapt it from the user perspective").
Source: the record, the owner's IDEA on arrays (2026-11-25), parked by the manager with array-argument.
see: core/labels/export/export-list lib/counting/some
modes: n/a (parked: not in the language)

### A selection of an array's settings by position   [parked/ideas/select-by-position]   parked 2026-11-25
A form that picks some of a label's settings by their position (the conditions on different sets of groups) before a group question asks over them.
Trigger: adapting a library's labels from the user's side, as for export-two-labels; or a program the index `@h[k]` cannot write.
Source: the record, the owner's IDEA on arrays (2026-11-25), parked by the manager with array-argument.
see: core/labels/labels-vs-captures/array-vs-passes core/modules/map/access
modes: n/a (parked: not in the language)

### The triple-quote string   [parked/ideas/triple-quote]   parked 2026-11-25
A multi-line string between triple quotes; the quote form is reserved by string-literals line 5, not defined.
Trigger: the first program that needs a block of literal text.
Source: the record, the owner's question "Value to """ delimiter for multi line strings?" and string-literals line 5.
- The minimal definition told to him: the text as written, the first newline dropped, every line end read as
  `\n`, no indentation removed.
see: core/patterns/strings
modes: n/a (parked: not in the language)

### A non-atomic lookahead   [parked/ideas/non-atomic-ahead]   parked 2026-11-27
A positive lookahead `^A` that a later piece may make retry another way of matching A; that `!^A` answers yes or no and is untouched is a reading.
Trigger: a printed program whose answer needs the retry.
Source: the record, the owner's future note "! with nonatomic lookaround?" (2026-11-27); the manager's reading that only `^A` is concerned (hand-reasoned, not run).
see: core/patterns/lookaround/ahead
modes: n/a (parked: not in the language)

### A lookbehind operator   [parked/ideas/lookbehind-operator]   parked 2026-11-27
A prefix or postfix operator for lookbehind, the mirror of `^A`; today rx text writes it (`(?<=x)`, `(?<!x)`).
Trigger: three or more library bodies writing `(?<=` or `(?<!` in rx text because no operator exists (today: core 3, library 1, parked 0), or the stream roadmap's reverse DFA in a VM lookbehind as its first engine client.
Source: the record, bang-split line 6 ("Lookbehind gets no operator for now"); parked by the manager from a review's general form.
- It falls out of core/filters/family's kind table as one row: a lookbehind is a lookaround, a test for `!`.
see: core/patterns/lookaround/ahead core/filters/family
modes: n/a (parked: not in the language)

### A complement written in place means "cannot match here"   [parked/ideas/in-place-complement]   parked 2026-11-25
The general rule that a complement written anywhere a match is needed in place means "cannot match here", a negative lookahead.
Trigger: the owner asks it as its own question; it would reverse the ruled compile error for a lone complement where a match is needed (core/filters/kinds).
Source: the record, drop-not's reading line 4 ("NOT taken ... its own question, not asked"); bang-split spells the lookahead `!^A` instead.
see: core/filters/kinds core/patterns/lookaround/ahead
modes: n/a (parked: not in the language)

### The label rules as one stated rule   [parked/ideas/label-rules-one-form]   parked 2026-11-28
One stated general form of the label rules (one rule for every crossing, one meaning of "inside", one table of nodes by names) in place of the per-crossing pieces.
Trigger: the next fold that touches the labels hub, with the owner's yes to the one sentence of "inside" (a label of a text's own is reached only by a path that crosses no gate before it).
Source: a review's general-form lens (one rule, one "inside", one table); parked by the manager, not asked.
- It restructures core/labels/rule and its pieces, core/labels/rule/kinds, core/labels/ownership and core/diagnostics/errors; no printed answer moves.
see: core/labels/rule core/labels/rule/kinds core/labels/ownership core/diagnostics/errors
modes: n/a (parked: a restructuring, not a construct)

### A placed path's implicit name is the path   [parked/ideas/placed-path-name]   parked 2026-11-28
A placed path (`ymd.year`) is named by the path itself, inside the body and for the caller alike: `isodate.year` over `Y(isodate)`, Y placing `ymd.year`, reads the part.
Trigger: a body that places a parameter's part and a caller that wants to read it without the body's writer labelling the part (`[y = ymd.year]`, `Y.y`).
Source: the record, caller-reads-placed-part statement 3 ("Parked"), one idea with part-of-argument line 5 (the implicit label "limited to a binding or arg but not a path").
- Relaxing later changes no answer; it only makes some errors legal (the lean he agreed with): the lines "The caller's read, the part placed" and "Placed, read bare" in core/labels/paths/placed-part.
see: core/labels/paths/placed-part
modes: n/a (parked: not in the language)

### The branch of a loop's last pass   [parked/ideas/branch-last-pass]   parked 2026-11-28
A plain read through a loop around an alternation reads the branch of the last pass (`n.d`, the `d` that pass set), in place of the compile error.
Trigger: a token loop that wants the last item's value.
Source: the record, branch-in-loop ("error for now. Ambiguous"); "for now" is his; parked with its run.
- Its run, the model's switch LOOPALT114 (`[n = rx.repeat([a = /(?<d>\d)/] | [b = /x(?<d>\d)/], min := 1, max := _)] & (n.d: < 5)`): WHOLE `x73` HOLDS, `3x7` FAILS / SEARCHED `x7 3x7 x73` `3`@3 / FIND-ALL `x73 3x7 x12` [`x73`@0, `3`@4, `x12`@8].
see: core/labels/rule/one-path
modes: n/a (parked: not in the language)

### Two names on one level: the chain `[a = b = A]`   [parked/ideas/chain-setting]   parked 2026-11-28
A chain of label settings, `[a = b = A]`, gives ONE level two names (`a.h` and `b.h` legal, `a.b.h` an error), where `[a = [b = A]]` is two ordered levels.
Trigger: his words, "Drop chain until we find a use case"; what alone stays parked (the manager's reading): a program whose OWN text needs two names for one level, which a binding (two levels) cannot give; a name on each side of one level is in force (core/labels/rule/gates).
Source: chain-setting, ruled "yes that's exactly it", then dropped the same day by symbol-two-names (the details entry).
see: core/labels/rule/stacked-chain core/operators/bindings/label-variables
- Its one use was a body keeping its own name beside a symbol (`B(->a) := [_t = a = digit] & (_t: 6)`, his);
  symbol-two-names gives the body its own name, so the use is gone. No printed program uses the chain.
- The ruled meaning, kept with it: one level, two names; over `[z = [a = b = [x = B]]]`, his words: "z.x has two
  paths but its unambiguous" (the two names make no second path for one-path: a manager's reading).
modes: n/a (parked: not in the language)

### A declared array argument, `B(@x)`   [parked/ideas/array-argument]   parked 2026-11-28
A parameter declared to receive a label's array of settings, `B(@x) := …`, called `B(@b)`.
Trigger: a user macro that needs to receive an array it cannot get through a reference (as told with argument-kinds); the manager's reading of it: a computed array (a lift's result, a tuple of values), not the settings of a label the caller placed, which a reference already carries.
Source: his proposal on symbol and label-reference arguments, item 3; parked by argument-kinds line 8 (the details entry).
see: core/operators/bindings/reference lib/counting/some core/values/reads
- Today the array is a use: a body reads `@n` of a label reference (`anysmall(<-n) := some(@n, < 5)`).
modes: n/a (parked: not in the language)

### A general value mapping   [parked/ideas/value-mapping]   parked 2026-12-01
A map element carries an arbitrary value, not only its position: a mapping of patterns to values in any order.
Trigger: a use whose values are not 1..n in a usable order (names to non-contiguous codes, for instance).
Source: his month-map observation, "It's not a general mapping though and requires data be structured in just that way. I'm fine with that for now but it's a limitation to be taken up unscheduled" (the details entry).
see: core/values/metadata core/modules/map lib/modifiers/month-numbered
- Today a map yields its element's position, `.index` (core/values/metadata), so a month map gives 1 for every January spelling when written in calendar order.
modes: n/a (parked: not in the language)

### A value handed to the caller   [parked/ideas/value-capture]   parked 2026-12-01
A "value capture": the caller receives a computed value, such as `month.index`, not a span of the subject (a placeholder spelling, `capture(month := month.index)`).
Trigger: a caller needing a value that is not the matched text.
Source: the manager's answer to his month-map discussion, parked with it (the details entry); a new result kind for main's match API.
see: lib/structural/capture core/values/metadata
modes: n/a (parked: not in the language)

### Arithmetic syntax inside brackets   [parked/ideas/bracket-math]   parked 2026-12-01
`[ ]` delimiting an arithmetic expression syntax, as a shell's arithmetic does (his idea; arithmetic is otherwise `math.*` calls).
Trigger: arithmetic common enough that the calls feel heavy.
Source: his "crazy: [] delimit math expression syntax like shell", parked by plus-quantifier-or-addition (the details entry).
see: core/values/arithmetic core/patterns/quantifiers
- Its conflict: `[ ]` is a grouping identical to `( )` and the customary label bracket, so arithmetic inside it would take the quantifiers away there (`[x = /a/+]`).
modes: n/a (parked: not in the language)

### A restriction per section of the artifact   [parked/ideas/restriction-per-section]   parked 2026-12-01
A target or switch set that applies to one section of the compiled artifact, his "candidate search, prematch, and finalizer" (his names, placeholders).
Trigger: the design of a target beyond the default (then asked as restriction-per-section).
Source: his nuance to restriction-targets, and his correction "Those were my names." (the details entry).
see: lib/builtin/options/restrictions parked/ideas/capability-optins
- The manager's readings, each to test: candidate search and prematch on a GPU DFA with the finalizer in main memory using the VM; answers unchanged while the earlier sections only NARROW candidates; whether his sections map onto pcrec's own locate/finish split is unchecked (main's).
- An unlock (a proposal, not a ruling): with settings as named values over a selector, a section is a name PREFIX
  (`search.vm`, a placeholder), so a per-section restriction is an ordinary option the ANY-pattern selector already
  picks (`sys.options.off(/.*\.vm/)`); reach becomes one column of the settings table (parked/ideas/severity-table).
modes: n/a (parked: not in the language)

### A restriction per definition   [parked/ideas/restriction-per-definition]   parked 2026-12-01
A definition, a library piece for instance, declares its own restriction ("needs the VM") beside the program's.
Trigger: the first library element whose needs the importer should see declared rather than discover at its compile error.
Source: restriction-targets, the manager's reading (3), "per-definition restrictions ... remain a later question" (the details entry).
see: lib/builtin/options/restrictions lib/builtin/import
- An unlock (a proposal, not a ruling): a library file's own `sys.options.on("vm")` (a library keeps its own options),
  read as a DECLARATION met with the importer's restrictions rather than a widening, is this piece, seen at the
  import line; it needs only the settings table's cross-import cell, "meet; the refusal names the declaration".
modes: n/a (parked: not in the language)

### Case "free" again within one literal   [parked/ideas/free-within-literal]   parked 2026-12-01
A spelling, inside one `/…/` literal, that returns the case mark to `free` after a fixed part (PCRE has `(?-i)` and `(?^)`, both `fixed`).
Trigger: the first program that needs it within one literal.
Source: paren-caret-mark, his observation "Now there is no way to say open and two ways to say case sensitive" and the manager's reading (the details entry).
see: core/holes/flags
- Across literals it exists: two literals in sequence, the second written with no flag.
modes: n/a (parked: not in the language)

### An absent part as a set D   [parked/ideas/absent-set]   parked 2026-12-02
An absent part stands for a set D: a default is D = {v}, `?:` is D = the label's domain, and with neither D is empty (the critics' statement).
Trigger: the first of the unlocks below to meet its own trigger (a reading).
Source: two critic rounds' general forms and unlocks (GENFORM-7, then GENFORM-2 and GENFORM-7), disposed PLAN by the predicate manager, over the optional-general ruling (the details entry).
see: core/conditions/defaults core/conditions/form/optional-entry core/conditions/form/optional-general core/conditions/form/optional-edges parked/ideas/default-set
- Its proposed home: one statement in core/conditions/defaults. `?:`'s D is now ruled (absent-domain (a)). Its scope
  is ONE label (the manager's reading); several parts: the projection below.
- An entry holds when the label is present and in S, or absent and some member of D is in S (a reading); parked, not
  a rule of the core: the three forms stay stated each in its own piece.
- The three facts it makes one (each then derived): the default-outside-S sentence ("A default outside the test's
  set reads exactly as no default at every polarity", core/conditions/defaults), `?:`-never-holds (where the domain meets S nowhere,
  `pcrec.test.never`, core/conditions/form/optional-entry), and the `!` qualifications (`!(h ?: S)` = `(h: ~S)` and
  `!(h: S)` = `(h ?: ~S)` only where the domain meets S, resp. its complement).
- UNLOCK: parked default-set becomes an explicit D (its mechanism is now built). TRIGGER: its own
  (parked/ideas/default-set).
- UNLOCK: per-part D inside `math.*`. TRIGGER: the spellings pass stating how an explicit default is written inside
  a computed value (queued), the remedy core/conditions/form/optional-edges' refusal by ability asks for; until then
  that refusal's remedy, how an explicit default is written inside a computed value, is not yet stated.
- UNLOCK: one compile-time "values of an expression" analysis whose result per label is a pair (presence, domain):
  whether it can be absent where read, and its values. The domain serves `?:`, `pcrec.test.never`,
  `pcrec.test.always` and `pcrec.match.never` (a `label:` set alternative meeting no value); the presence serves
  `pcrec.default.unused` (generalised, a reading: a default or `?:` on a left part that can never be absent) and
  `pcrec.label.unset` (a set never holds absence: core/principles/no-absence). TRIGGER: the first of them built. Its
  block: label-domain (docs/dev/pred/building_blocks.md).
- A QUANTIFIER (parked): an absent part stands for (Q, D), Q `some` or `every`: a default is (some, {v}), `?:`
  (some, the domain), the plain entry (some, {}); `!` maps (some, D, S) to (every, D, ~S), which is the two `!`
  qualifications without a case split (run on the domains `0` to `9`, `5` to `9` and none). "With neither D is
  empty" holds under `some` only: under `every` an empty D holds. UNLOCK: default-set's every-value form as
  (every, D), `!` stated once. TRIGGER: default-set's own, or the first `!` identity a joint or a computed value needs (a rewrite, a printed
  equivalence) that the per-presence case split cannot state.
- A PROJECTION (parked): a left part f(parts) holds when some completion of its absent parts by members of their D
  puts f in S; per presence pattern that is a set over the present parts, all-absent its corner (a truth value).
  The `!` qualification is then per presence pattern: `!((a, b) ?: ("5", "3"))` and `((a, b): ~("5", "3"))` part on
  `4,` and `,9` (run). UNLOCK: the read-in-set refusal (core/conditions/form/optional-edges, the line "A read in the
  set") lifts on the same machinery, the read a present part. TRIGGER: the first program that meets that refusal.
- `every`'s item-form `?:` line: lib/counting/every.
modes: n/a (parked: not in the language)

### "Y except inside X": the skip-fail idiom as a library name   [parked/ideas/skip-fail]   parked 2026-12-02
A library name for "Y except inside X", PCRE's skip-fail idiom `X(*SKIP)(*FAIL)|Y`, written today only inside one rx literal.
Trigger: a program asking for "not inside quotes" or "not inside comments" (a reading).
Source: a critic's unlock on the no-go-back point (EXAMPLES-1 with GENFORM-1), disposed PLAN by the predicate manager (the details entry).
see: core/patterns/no-go-back core/patterns/lookaround/ahead parked/ideas/skip-over
- Inside one literal it needs nothing new: `/"[^"]*"(*SKIP)(?!)|\w+/` finds the words outside quotes, the point
  acting within its literal, on the literal's own alternatives (the run: the details entry), the literal the whole
  program: as an operand it is confined at its edge (core/patterns/no-go-back; ruled, rx-skip-scope). The language spelling
  `X :: !^"" | Y` is NOT the idiom: the point is confined to its `|` operand (point-scope; the manager's reading),
  so Y still matches inside X at later starts: with `::` it is not expressible, and needs a stronger, unconfined
  verb, a candidate for the reserved colon run (parked/ideas/atomic; the manager's reading). The name (`outside(X,
  Y)` a placeholder), its module and whether it is native are open.
- The reach could come from the search instead of a verb: parked/ideas/skip-over.
modes: n/a (parked: not in the language)

### "Skip over X": a search-level rule, never start a match inside X   [parked/ideas/skip-over]   parked 2026-12-02
A search-level rule beside the search modes: wherever X matches, step over it; never start a match inside X (`skip_over(X, Y)` a placeholder).
Trigger: the first program that must find something except inside strings, comments or tags.
Source: the owner's discussion of the skip-fail idiom and his "Log idea." (the details entry).
see: parked/ideas/skip-fail core/patterns/no-go-back core/model/modes
- It needs no unconfined point: the search, not a pattern, steps over X, so the reach a confined `::` lacks
  (parked/ideas/skip-fail) is the search's own (an idea, not asked).
- The fail is already in the language: `!^""` is PCRE's `(?!)`, its `(*FAIL)`; with either, PCRE's idiom with a
  global point finds [`say`@0, `now`@18] in `say "hello world" now`, a confined point every word: the reach
  differs, not the fail (the runs: the details entry).
- Its shape (a search mode, a function or a filter), its name and its module are open.
modes: n/a (parked: not in the language)

### A sub-namespace written in one file   [parked/ideas/namespace-in-file]   parked 2026-12-02
A library building a sub-namespace inside one file, by an inline namespace literal or by exporting into a namespace; today a sub-namespace is a file of its own, re-exported.
Trigger: the first library that wants a sub-namespace in one file.
Source: namespace-construction, its options (b) and (c), parked by his ruling (the details entry).
see: lib/builtin/export lib/builtin/import core/modules/map
- (b) an inline namespace literal, `rx := { digit := /\d/; repeat(x, min) := … }`: `{}` in a third role, the `_`
  privacy and sibling rules inside. His lean, for when the trigger fires: "probably (b) later".
- (c) export into a namespace: `sys.export("digit", into := "rx")`.
- No match answer moves under (a), (b) or (c) (as asked).
modes: n/a (parked: not in the language)

### Recursion as one property of a definition   [parked/ideas/recursion-kinds]   parked 2026-12-02
Recursion as one property of a definition, classed bounded (unrollable, regular) or subject-dependent (the VM's), however it is spelled: an own name, a cycle of labels, a binding naming itself.
Trigger: the first `json` member that nests.
Source: a critic's general form on the bare-label rulings, disposed PLAN by the predicate manager (the details entry).
see: lib/builtin/pattern core/diagnostics/errors
- Today every spelling is "recursion: under construction" (lib/builtin/pattern); a binding naming itself is not
  stated (binding-own-name, to ask when recursion's meaning is built).
modes: n/a (parked: not in the language)

### A namespace is one map node, however built   [parked/ideas/namespace-node]   parked 2026-12-02
A namespace as one map node however it is built (a file re-exported, a map-valued export, a literal), with its edges: two libraries' files of one name, import cycles, a library `rx` beside pcrec's.
Trigger: the first library with two sub-namespaces sharing a helper.
Source: a critic's general form on namespace-construction, disposed PLAN by the predicate manager (the details entry).
see: core/modules/map lib/builtin/export lib/builtin/import parked/ideas/namespace-in-file
- core/modules/map's member "whose value is a module stays a module" already makes a map-valued export a one-file
  sub-namespace for pattern-valued members, partly meeting parked/ideas/namespace-in-file's trigger (the critic's
  reading, not asked).
- Unstated today: two libraries with a file of one name, an import cycle. A library binding `rx` no longer hides
  pcrec's without a word (no-shadowing, ruled): it is the error in a library file that spreads pcrec, and a program
  spreading both has the two-spreads error (the manager's reading; a file is checked against its own names).
modes: n/a (parked: not in the language)

### Where the skip-in-a-literal warning fires   [parked/ideas/skip-warning-site]   parked 2026-12-02
Where `pcrec.skip.literal` fires: per literal or per use, on a library literal a user places alone, and whether a user's warning selector reaches a library's literal.
Trigger: the first library literal carrying `(*SKIP)`.
Source: a critic's reach question on rx-skip-scope, disposed PLAN by the predicate manager (the details entry).
see: core/diagnostics/warnings core/patterns/literals lib/builtin/warn
- The warning row as ruled (rx-skip-scope (a)): a literal holding a bare `(*SKIP)` placed inside a larger program
  (core/diagnostics/warnings); its site and reach are not stated.
modes: n/a (parked: not in the language)

### Spread names yielding to labels   [parked/ideas/spread-names-yield]   parked 2026-12-02
An option, given before the `{*}` line, under which a name spread in yields to a label of its name: the label is set and wins instead of the compile error.
Trigger: the first test suite that hits a spread-name clash.
Source: his words in clash-spread-names, an idea he named beside the ruling, not ruled (the details entry).
see: core/modules/default-set core/modules/all-symbols lib/builtin/options
- Today a spread name is a binding in scope like any other, and setting a label of its name, by any spelling
  (`[range = …]`, `(?<range>…)`: one-label-rule), is a compile error (ruled, clash-spread-names); so is a binding, a parameter or a symbol of its name (ruled, no-shadowing), a larger population a release adding a name can break; whether the option reaches those too is open (the manager's reading), as are its spelling and reach.
modes: n/a (parked: not in the language)
