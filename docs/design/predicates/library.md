# The predicate language: the provided names (base file, library)

One piece per name the language PROVIDES, wherever it comes from: every name written as a call `x(…)` or a module
member `m.x(…)`, by kind. Each piece says how the name is defined: `defined: language` (a body written in the language,
stated and run) or `defined: native (<why no body exists>)` (support outside the language). The core (`core.md`) holds
the syntax and meaning that is not a name and refers here as needed. Ideas not in the language are `parked.md`.
Details per tag: `library_details.md`. Every name is a placeholder spelling. Names an example program binds with
`:=` (`isodate`, `leap`, `tagged`, ...) are examples, not provided names, and have no piece. The WORKED EXAMPLES are
the acceptance cases of the frozen draft (`docs/design/predicates_draft.md` §12); names they CALL but nothing defines (`date.days`, `date.weekday_of`, `date.days_in`, `text.luhn`) are the planned content of the standard
library (lib/planned/standard, core/modules/standard-library). Examples assume `{*} := pcrec` first
(core/modules/default-set): a first-level name is called bare, any other through its sub-namespace (`sys.export(…)`,
`date.weekday_of(…)`, `rx.digit`), and a piece's heading spells its name that way.
`module:` names the module a name is a member of, by his ruling pcrec-first-level (core/modules/default-set): `pcrec`
for the first level; `pcrec.sys` for `import`, `export`, `options`, `warn`, `eval`; `pcrec.rx`, `pcrec.math`,
`pcrec.assert` as before; the families `pcrec.date`, `pcrec.json`, `pcrec.file`, `pcrec.text`. Where the table did not
place a name, or a family's membership, the module is the manager's reading by the criterion (the details entry says
which).

## Conventions of the provided bodies   [lib/convention]

How the provided bodies treat what they are given: a convention for provided bodies only, so no language rule moves.

### An argument's labels pass on at its spot   [lib/convention/argument-labels]   ruled 2026-11-27
A provided body that places its argument in the match passes that argument's labels on, by the export list on each spot, unless its piece says otherwise.
needs: core/labels/export/export-list core/labels/paths/argument-default
see: parked/ideas/user-doc-traps core/principles/label-names-spot
module: pcrec
- His words: "transform-export: yes." on the statement above, as put to him; before it, on the wrappers, "wrapper-export:
  agree (a). I was worried you'd say peek() doesn't work. It's just a definition change."
- The spot is each place a body lays its argument into its pattern; the list on it, `[{*} = x]`, is the door
  (core/labels/rule/argument-door): it passes every label the argument exports through the call, so the caller reads
  them (`atomic.d`; `[c = atomic(…)]`, `c.d`): a call exports what its body exports (core/labels/export statement 3).
- What an argument exports, and what the caller writes inside one: core/labels/export/arguments (the line
  "An expression exports what its text writes" is run here).
- Covered, each piece restating its body with the list on its spot: atomic, when, list_of, padded, padded_to, quoted,
  anchored, any_case (its body), contains, starts_with, ends_with, rx.repeat; and left,
  suffix_in, slice_in, whose S a body lays into a hole as quoted's (a reading).
- "Places" leaves out (the manager's answer on wrapper-export, put to him with transform-export): an argument used only as a filter (the right side of `&` in a body;
  none today) or under a complement (a complement's labels are never visible), the set arguments (`range`, the S
  of `length` and `date.month_numbered`), the natives with no body.
- Every covered body makes a label on its spot (the list, or `hit`), so a binding passed whole is read through the
  call (`identity.d`, `hits.hit.d`), and by its own name too: `A.d` is the caller's shorthand label, whatever the
  body does with the spot (core/labels/paths/argument-default; core/labels/ownership). A body using its argument
  alone (`hide`) passes nothing through the call, and there `A.d` is the only read.
- A label the body writes on a spot names the place's gate (core/labels/rule/argument-place); `hits` and `occurrences` write the list under their `hit`, `(?<:hit>${[{*} = r]})`, and the caller reads `hits.hit.g` (hits-through-hit: the manager's call under transform-export, told to him, no objection); `hit`, a group exactly around the hole, is the label on that use (group-over-hole). A label the caller writes as the whole argument adds no level: through the call the body's names are read, `identity.h` over `identity([a = A])` (core/labels/rule/gates, a level and its names).
- Two spots of one argument (list_of, padded_to) or several arguments (when) holding one name: a read through the
  call skips the list on each spot and reaches one full path, read by the last placement (core/labels/flow;
  same-path-last 1; the line "Two arguments"; padded_to's two branches); a label the caller writes on an argument reads
  its spot ("Two arguments, labelled"); a looped spot (rx.repeat): the loop's rules, the array for a group question.
- A USER's macro gets none of this unless its author writes the list (the reading taken on his two definitions, transform-export;
  parked/ideas/user-doc-traps). His pair, `hide(x) := /${x}/` and `identity(x) := /${[{*} = x]}/`, is the worked
  example, NOT provided names (whether they join the library is his to say): both match what x matches; `identity`
  passes x's labels on, `hide` none.
identity: WHOLE `3` HOLDS, `7` FAILS / SEARCHED `7 3` `3`@2 / FIND-ALL `3 7 4` [`3`@0, `4`@4] (`identity(A) & (identity.d: <5)`, A := `/(?<d>\d)/`, identity(x) := `/${[{*} = x]}/`)
hide: modes: a compile error (`hide(A) & (hide.d: <5)`, hide(x) := `/${x}/`: hide uses x alone, so its call exports no `d`).
The same match, either body: WHOLE `3` HOLDS, `7` HOLDS / SEARCHED `7 3` `7`@0 / FIND-ALL `3 7 4` [`3`@0, `7`@2, `4`@4] (`hide(A)`, A := `/(?<d>\d)/`, hide(x) := `/${x}/`; `identity(A)` alike)
Two arguments: WHOLE `7;3` HOLDS, `3;7` FAILS / SEARCHED `3;7 7;3` `7;3`@4 / FIND-ALL `7;3 3;7 1;3` [`7;3`@0, `1;3`@8] (`W(/(?<h>\d)/, /;(?<h>\d)/) & (W.h: "3")`, W(a, b) := `[{*} = a] .. [{*} = b]`): the shape of when's then branch; one full path, the last mention
Two arguments, labelled: WHOLE `7;3` HOLDS, `3;7` FAILS / SEARCHED `x3;7 7;3` `7;3`@5 / FIND-ALL `7;3 3;7 1;3` [`7;3`@0, `1;3`@8] (`W([x = /(?<h>\d)/], [y = /;(?<h>\d)/]) & (y.h: "3")`, W(a, b) := `[{*} = a] .. [{*} = b]`)
A binding used alone in a call, through its name: WHOLE `3` HOLDS, `7` FAILS / SEARCHED `7 3` `3`@2 / FIND-ALL `3 7 4` [`3`@0, `4`@4] (`identity(A) & (identity.d: <5)`, A := `/(?<d>\d)/`, identity(x) := `/${[{*} = x]}/`)
The same read through the argument's name: WHOLE `3` HOLDS, `7` FAILS / SEARCHED `7 3` `3`@2 / FIND-ALL `3 7 4` [`3`@0, `4`@4] (`identity(A) & (A.d: <5)`, A := `/(?<d>\d)/`, identity(x) := `/${[{*} = x]}/`)
An expression exports what its text writes: WHOLE `25` FAILS, `13` HOLDS / SEARCHED `25` FAILS / FIND-ALL `25 13` [`13`@3] (`atomic(/(?<l>\d\d)/ | /(?<l>\d)\d/) & (atomic.l: <20)`); `atomic(B | A) & (atomic.l: <20)`, B and A bindings used alone in it, is a compile error

## Built-in names   [lib/builtin]

The names reserved in call position by the program shape (core/operators/statements) that are not filed under a
kind below. `param`, `file.file_text` and `file.records` are under lib/records.

### Enumerate   [lib/builtin/enumerate]   ruled 2026-11-21
`enumerate(x)` lists a finite rx's strings one per entry, in PCRE's priority order, a class ascending; an edge assertion in it, or an infinite or over-budget rx, is a compile error.
needs: core/arrays/lift core/arrays/class-order
see: lib/builtin/enumerate/class-value
module: pcrec
defined: native (it lists an rx's strings; no expression of the language walks an rx)
- A built-in. PRIORITY ORDER: at each choice point the first alternative first, and for a greedy repeat one more
  copy first (a lazy repeat one fewer); so re-joining the entries reports the match the rx itself reports.
- A class gives its members lowest to highest ("classes change to lowest to highest unless pcre priority order
  disagrees"), in the array and in a lift alike: `enumerate(/\d/)` is [`0`, `1`, …, `9`], so `.index` counts
  from the bottom and `math.add(enumerate(/\d/), 1)` is `math.add(/\d/, 1)` (core/arrays/class-order). Every written class is in
  ascending codepoint order (lib/builtin/enumerate/class-value); a class holding a hole is an alternation of
  classes (core/holes/class).
- Positions nest in text order, each class ascending: `enumerate(/[ab]\d/)` is [`a0`, `a1`, …, `a9`, `b0`, …, `b9`]
  (a reading, run; the letters' order is class-value's, ruled). Equal strings from two paths are one entry (a reading).
- Its argument is a compile-time set position: an assertion at its edge is the edge-assertion error
  (`enumerate(/(?<=a)[bc]/)`). A BUDGET bounds it: an infinite or over-budget rx is a compile error giving the
  count; no number is stated for the budget. An interior lookaround or a backreference: not stated.
- It is the line single-value functions follow (core/values/functions). Uses: finite backreferences made
  regular, matched delimiters, which alternative matched (`.index`).
WHOLE `aba` HOLDS / SEARCHED `aba` `a`@0 / FIND-ALL `aab aba` [`aa`@0, `a`@4, `a`@6] (`/${enumerate(/(?:a|ab){1,2}/)}/` is `(?:aa|aab|a|aba|abab|ab)`)
WHOLE `10` HOLDS / SEARCHED `x10` `1`@1 / FIND-ALL `10 3 11` [`1`@0, `3`@3, `1`@5, `1`@6] (`/${math.add(enumerate(/\d/), 1)}/` = `/${math.add(/\d/, 1)}/`)

### The value of a class's members   [lib/builtin/enumerate/class-value]   ruled 2026-11-21
A class's members are enumerated in ascending codepoint order, every written class alike: "ascending codepoints everywhere makes sesne" (sense).
needs: lib/builtin/enumerate
see: parked/ideas/class-base lib/structural/sort
module: pcrec
defined: native (a part of `enumerate`'s order)
- For digits the codepoint order is the digits' own: `enumerate(/\d/)` is [`0`, …, `9`].
- For any other class the same: `enumerate(/[abc]/)` is [`a`, `b`, `c`] and `.index` counts from the bottom (`a` is 1);
  `enumerate(/[\dA-Fa-f]/)` is `0123456789ABCDEFabcdef`, so `A` is 11 and `a` is 17; `[a-cB]` gives `B`, `a`,
  `b`, `c` (run).
- "it is more natural to enumerate classes lowest to highest. alternation order should be decided by transform
  anyway for consistency" (his observation): an order other than this one is the user's, by a sort
  (lib/structural/sort), as the ruled "Only solution is sorting output when needed." says (core/arrays/class-order).
- A caseless single character is a class here: `(?i)k` gives `K`, `k`, U+212A (a reading).
- Number operations over a declared ordered symbol set stay an idea (parked/ideas/class-base).
- A class's members are one character each, so two never compete at one position: the order shows in the array
  and its `.index`, and in a lift only through a function whose results compete (a reading).
modes: n/a (no defined function on letters gives competing results; the order is the array's)

### sys.import   [lib/builtin/import]   ruled 2026-12-02
`sys.import(names)` takes a constant set of names, an rx over file names; it may resolve to several files, and bound to one name its value is their combined map.
needs: core/modules/map
see: core/modules/conflicts lib/builtin/import/filter
module: pcrec.sys
defined: native (it reads library files at compile time)
- `m := sys.import("isodate")` binds a module to a name; members are `m.year`. Two modules' `year` never collide.
- The argument is a set of names, as `sys.export`'s is; several files: `sys.import("isodate"|"numbers")` (`pcrec` is the predeclared module, not a file).
- No file matched is a compile error: the selector rule (lib/builtin/options/names; the manager's reading).
- A library element that needs more than the program's restrictions allow (automaton code only by default, ruled;
  lib/builtin/options/restrictions) is a compile error naming the element, never a silent lift.
- Imports are COMPILE TIME only (the artifact is self-contained), PINNED (`sha256 = …`), and resolved only from
  configured library directories, never an arbitrary path (a reading).
- A member whose value is a module, a file the library imported and re-exported, stays a module: `lib.rx.digit`
  reads through it (the reading inside namespace-construction (a), taken with it: lib/builtin/export).
- A loaded library's definitions that cannot be formed are compile errors, used or not (core/operators/statements);
  checked on the whole library (his lean), while the level check above is on referenced elements only (a reading).
modes: n/a (no matching involved)

### A filter inside the import   [lib/builtin/import/filter]   under-construction 2026-11-19
A filter over the imported names, written inside the import as a further argument, is a direction acknowledged, not defined.
needs: lib/builtin/import
module: pcrec.sys
defined: ?
- His example, `import("file1"|"file2", search(string))`, is a placeholder: `search` is no provided name (core/modules/naming);
  read it as `sys.import("file1"|"file2", <a filter over names>)`.
- Not stated: whether it applies before the conflict check (so that it can remove a conflict).

### sys.export   [lib/builtin/export]   ruled 2026-12-02
`sys.export(sel)` exports the names its selector `sel` selects (matched whole: the manager's reading), less every name beginning with `_`; `sys.export(everything)` exports every other name.
needs: core/modules/map core/labels/export
see: core/modules/export lib/builtin/options/names parked/ideas/namespace-in-file
module: pcrec.sys
defined: native (a compile-time effect on the file's names)
- Ruled: an explicit call; `sys.export(everything)` (under `{*} := pcrec`) gives every name; a `_` name is removed
  AUTOMATICALLY from any export, even when the selector matches it (his "it should automatically remove _
  bindings"), so helpers need no `_`.
- The selector is the selector family's member: a pattern matched whole over the file's names, a string, an
  alternation or `everything` (`sys.export("leap" | "weekday_of")`); one that matches no name is a compile error (the
  selector rule, lib/builtin/options/names; the manager's reading), and so is one that selects no exportable name
  (`sys.export("_x")`: only `_` names; settled by the manager from the ruled rules).
- A file with no `sys.export(…)` exports nothing, and importing from it is a compile error naming the file (the
  manager's reading, core/modules/export).
- His expected library shape: helpers with carefully chosen labels, then one binding that encapsulates them; exported
  alone, the worked example (the manager's reading):
  `row := …` `field := …` `jsonl := …` then `sys.export("jsonl")`: an importer reaches `jsonl` and no helper.
- A compile-time effect: a call standing alone as a statement (core/operators/statements).
- Ruled (namespace-construction (a)): a sub-namespace is a file of its own, imported and re-exported,
  `rx := sys.import("rx"); sys.export("rx")`; an exported binding whose value is a module stays a module and paths
  read through it (`lib.rx.digit`; the reading inside (a), taken with it). An inline namespace literal and
  export into a namespace are parked (parked/ideas/namespace-in-file).
modes: n/a (a selection over the file's names; no matching involved)

### return   [lib/builtin/return]   ruled 2026-12-01
`return(A)` states a program's final pattern explicitly: an effect standing alone, at most once; a hole's result is its final expression instead.
needs: core/operators/statements
module: pcrec
defined: native (a compile-time effect: which pattern the program states)
- His words (forgotten-semicolon-warning): "I'd have a return(A) (or some name) which is an explicit final pattern
  for use by programs where appropriate. (Not sure what that would be)": the explicit result is ruled; the name
  `return` is his placeholder (core/spellings/placeholders).
- A program has no bare result expression (core/operators/statements). Readings (the manager's, from the record):
  at most one per program, never inside a hole; the compile entry compiles it when present, else an exported name an
  option chooses (main's).
modes: n/a (an effect: it states the program's pattern, whose modes are that pattern's)

### pattern   [lib/builtin/pattern]   ruled 2026-12-03
`pattern(x)` is the static pattern of the group the label x names, inserted where it is used; a bare label in pattern position means it; it reads no match: a compile-time value.
needs: core/values/reads core/holes/pattern
module: pcrec
defined: native (it reads a group's written pattern, which no expression of the language reaches)
- `/(?<x>\d+),${pattern(x)}/` reuses x's pattern; `\k<x>` would repeat x's text instead.
- Its parameter is a label reference (`pattern(<-x)`, core/operators/bindings/reference), called with the label's
  bare name; `pattern($x)` is a compile error naming `pattern(x)`: `$` keeps its one meaning, the text read.
- Two groups of the name give the union of their patterns; it is placed as any placed pattern (core/holes/flags):
  an inline flag in force where the group is written is its own and comes along (the line "Under another flag"),
  an explicit flag at the hole reaches its other edges (a reading; the line "No flag at the group"); a group that refers outside itself (a backreference, a call) is the error "not self-contained".
- For a part label `[x = A]` (no group in rx text) the pattern is A's (a reading).
- Ruled (bare-label-pattern): in pattern position a bare name that is a label written in the definition (a part label or a named group; the manager's reading of the ruled words), with no binding of
  that name in scope, is `pattern(x)`; the same text is `$x` (core/values/reads); on the value side of `:` the same (ruled, bare-name-conditions: core/conditions/form). The lines "A bare label", "The
  same text".
- Ruled (one-label-rule, one-kind-per-name): in any scope a name has one kind. A label set to the name of a binding in scope, however set (`[A = A]`, `(?<A>…)`; the label-only group `(?<:A>…)` alike, the manager's reading), is a compile error (core/labels/paths/argument-default), and so is a binding made where a label of its name is set (`[x = /\d+/] .. "," .. /${ x := /\w/ ; x }/`; its message names the label and asks to rename the binding, the manager's reading).
  So a bare name is never both a label and a binding: bare-label-clash has no case left, and own-name recursion is unchanged where no binding of the name exists (the manager's readings).
- Ruled (bare-name-in-hole): inside a pattern-position hole a bare label (no binding of the name) is its pattern too, `/${x}/` as `x` (core/holes/pattern); in the other hole positions (a count, a class member, an option) a bare label is a compile error, a pattern being no value those positions take, and the message cannot offer `$x` there, a read being under construction in a count, not stated in a class member and the option hole's own compile error (core/holes/value/other-positions) (the manager's reading). The lines "A bare label in a hole", "Its text in a hole".
- A bare label shares three things with PCRE's subroutine call `(?&x)`: it places the pattern, not the text; the flags in force where the group is written come along; a `::` inside it stays inside it (core/patterns/no-go-back). Unlike PCRE's call, an explicit flag in force where it is used reaches it (the line "No flag at the group"), and two groups of one name give the union of their patterns, where PCRE's call takes the first group (the manager's reading; PCRE's runs: the details entry).
- The labels inside the placed copy come with it, behind its gate, nameless until labelled: a bare label is the one-step path, so core/labels/paths/placed-part applies (the manager's reading). A read never passes that gate and a direct setting beside it is read (core/labels/rule/gate-beside-optional), so a bare `d` reads the group's own setting (the lines "Labels inside a placed copy", "A label read beside the copy"); to read the copy's, label it, `[y = x]` and `y.d` (a reading, not run).
- A bare label nested in a group that is itself placed (`[d = /\d/] .. [r = d .. "-" .. d] .. r`) is resolved statically, its pattern written in, never a call, so `r` stays self-contained; a cycle of labels (`[x = "a" .. y?] .. [y = "b" .. x?]`) and a bare label used before its group are recursion, "recursion: under construction", never illegal (the manager's readings).
- Ruled, UNDER CONSTRUCTION (own-name recursion): inside `[x = …x…]` the inner bare `x` is x itself, recursively
  (PCRE's `(?<x>…(?&x)…)`); for now the diagnostic "recursion: under construction", never "illegal"
  (core/diagnostics/under-construction). A binding x in scope as well makes the setting the one-label-rule
  compile error (the manager's reading). The line "Own name, the meaning to come". Its edges, for when it is built (PCRE's runs: the details entry): inside a lookbehind PCRE refuses it at compile time (`(?<x>a(?<=(?&x))?b)`, the lookbehind not limited); left recursion (`(?<x>(?&x)a|b)`) is PCRE's run-time error "nested recursion at the same subject position", for which the modes have no error channel; a binding naming itself (`A := "a" .. A? .. "b"`) is not stated (binding-own-name, to ask when recursion's meaning is built). Not decided either: a label's own name in a hole inside its setting (`[x = "a" .. /${x}/? .. "b"]`). A binding naming its own group (`year := /(?<year>\d{4})/`) is a compile error (ruled, binding-names-own-group; the line "A binding naming its own group"): the binding's own name is in scope in its body (core/operators/statements), so one-label-rule decides it, a part label `[year = …]` or a label-only group `(?<:year>…)` in the body alike; the message names the binding and asks to rename the group or the binding (the manager's readings); what a use of the name there means is binding-own-name, not stated.
- It stands out of the first build (the draft's reading).
WHOLE `12,345` HOLDS, `12,` FAILS / SEARCHED `a1,2` `1,2`@1 / FIND-ALL `1,22 3,4` [`1,22`@0, `3,4`@5] (`/(?<x>\d+),${pattern(x)}/` is `(?<x>\d+),(?:\d+)`)
No flag at the group: WHOLE `ab,AB` HOLDS, `AB,ab` FAILS / SEARCHED `x ab,Ab` `ab,Ab`@2 / FIND-ALL `ab,AB AB,ab ab,aB` [`ab,AB`@0, `ab,aB`@12] (`/(?<x>ab),(?i)${pattern(x)}/` is `(?<x>ab),(?i:ab)`)
Under another flag: WHOLE `ab,AB` HOLDS, `AB,ab` HOLDS, `ab,ac` FAILS / SEARCHED `x ab,AB` `ab,AB`@2 / FIND-ALL `ab,AB AB,Ab` [`ab,AB`@0, `AB,Ab`@6] (`/(?i)(?<x>ab),(?-i)${pattern(x)}/`)
A bare label: WHOLE `12,345` HOLDS, `12,12` HOLDS / SEARCHED `a 12,345 7,7` `12,345`@2 / FIND-ALL `1,2 3,3 45,6` [`1,2`@0, `3,3`@4, `45,6`@8] (`[x = /\d+/] .. "," .. x` is `(?<x>\d+),(?:\d+)`)
The same text: WHOLE `12,345` FAILS, `12,12` HOLDS / SEARCHED `a 12,345 7,7` `7,7`@9 / FIND-ALL `1,2 3,3 45,6` [`3,3`@4] (`[x = /\d+/] .. "," .. $x` is `(?<x>\d+),\k<x>`)
A bare label in a hole: WHOLE `12,345` HOLDS, `12,12` HOLDS / SEARCHED `a 12,345 7,7` `12,345`@2 / FIND-ALL `1,2 3,3 45,6` [`1,2`@0, `3,3`@4, `45,6`@8] (`[x = /\d+/] .. "," .. /${x}/` is `(?<x>\d+),(?:\d+)`)
Its text in a hole: WHOLE `12,345` FAILS, `12,12` HOLDS / SEARCHED `a 12,345 7,7` `7,7`@9 / FIND-ALL `1,2 3,3 45,6` [`3,3`@4] (`[x = /\d+/] .. "," .. /${$x}/` is `(?<x>\d+),\k<x>`)
Labels inside a placed copy: WHOLE `12,345` HOLDS (d = `2`) / SEARCHED `x12,345` `12,345`@1 (d = `2`) / FIND-ALL `12,345 7,8` [`12,345`@0, `7,8`@7] (`/(?<x>(?<d>\d)+),/ .. x` is `(?<x>(?<d>\d)+),(?&x)`: d is the group's setting, never the copy's `5`)
A label read beside the copy: WHOLE `37` HOLDS, `73` FAILS / SEARCHED `73 37` `37`@3 / FIND-ALL `37 73 41` [`37`@0, `41`@6] (`[x = /(?<d>\d)/] .. x & (d: <5)`: the bare `d` reads the group's setting, the copy's sits behind its gate; PCRE's `(?<x>(?<d>\d))(?&x)` sets d the same)
Own name, the meaning to come (under construction): WHOLE `aabb` HOLDS, `aab` FAILS / SEARCHED `xaaabbb` `aaabbb`@1 / FIND-ALL `ab aabb aab` [`ab`@0, `aabb`@3, `ab`@9] (`[x = "a" .. x? .. "b"]` is `(?<x>a(?&x)?b)`; today the diagnostic "recursion: under construction")
A binding naming its own group: modes: a compile error (`year & (year.year: < 2000)`, year := `/(?<year>\d{4})/`: the group `year` is set inside the binding `year`, whose own name is in scope in its body: rename the group or the binding)

### sys.eval   [lib/builtin/eval]   under-construction 2026-11-19
`sys.eval(…)`, an rx built at match time from a text, is an idea on record: an opaque filter, effectively a callout, usable only under the switch `sys.options.on("eval")`.
module: pcrec.sys
defined: ?
- The output would stop being self-contained (it links a pcrec runtime): with a budget, never by default.
- Its home is `sys` (his ruling pcrec-first-level): `sys.eval` under `{*} := pcrec`, `pcrec.sys.eval` without the
  line, bare `eval` only under `{*} := pcrec.sys`; it is not a first-level name.
- USING it needs `sys.options.on("eval")`, as the `vm` switch does: "on" is accepted only once its unit lands, until
  then the compile error saying the unit is required, `vm`'s text (the manager's reading).
- The switch's HOME is `sys.options`, a restriction switch beside `vm` (lib/builtin/options/restrictions), by the
  same ruling; its SCOPE is a restriction's, not a program option's: the whole program, the file's last statement
  for it decides, and a library file's own `sys.options.on("eval")` lifts nothing (the manager's reading, as for `vm`).

### sys.warn.off, sys.warn.on, sys.warn.error   [lib/builtin/warn]   ruled 2026-12-01
`sys.warn.off(sel)`, `sys.warn.on(sel)` and `sys.warn.error(sel)` switch off, switch on, and make errors of the warnings whose names the selector `sel`, a pattern, matches whole.
needs: core/operators/statements
see: core/diagnostics/warnings lib/builtin/options
module: pcrec.sys
defined: native (a compile-time effect on the compiler's diagnostics)
- `sys.warn.off(/compare\.width\..*/)` switches off a library's family; `sys.warn.error(/.*/)` makes every warning an error;
  `sys.warn.on(sel)` turns on a warning that is off by default. A warning name is a string; the dots in a selector are
  escaped (`/pcrec\.test\.never/`), since `.` in rx text matches any character.
- One family, three levels: the parked severity table's warning column (parked/ideas/severity-table). The later
  statement wins for the same warning (a reading).
- No wildcard: `"*"` is the literal name `*`, which matches no warning; every warning is `everything`
  (`sys.warn.error(everything)`, the provided filter: lib/builtin/options/names).
- A selector that matches no warning name is a compile error (the selector rule, lib/builtin/options/names); a
  control whose selected warnings never fire draws `pcrec.warn.unused` (core/diagnostics/warnings; the manager's reading).
- Errors cannot be switched off. Its reach (the rest of the file), a per-binding form and a whole-build compiler
  option are readings.
- Ruled (clash-spread-names): a strict mode refuses `{*}` (his spelling `sys.options.on("strict")`, a placeholder); ruled (strict-spelling): `{*}` draws `pcrec.names.spread`, off by default, and strict is `sys.warn.error(…)` on it (one-strictness-control kept); "strict" as a named bundle turning a set of such warnings into errors is his direction, its membership not ruled (core/modules/default-set).
- A compile-time effect: a call standing alone as a statement (core/operators/statements).
modes: n/a (a compile-time effect; no matching involved)

### sys.options.on, sys.options.off   [lib/builtin/options]   ruled 2026-12-01
`sys.options.on(sel)` and `sys.options.off(sel)` turn on or off, for the literals written after them in the file, the options whose names the pattern `sel` selects.
needs: core/operators/statements core/patterns/flags
see: core/diagnostics/warnings lib/builtin/warn parked/ideas/capability-optins parked/ideas/severity-table core/holes/flags core/labels/numbers
module: pcrec.sys
defined: native (compile-time effects: how a file's literals are read; the compiler's diagnostics)
- PROGRAM OPTIONS ("program-options: yes"): `sys.options.on(…)` applies to the literals written after it in the same
  file, from the statement on: `m`, `s`, `n`, `x` and the weak `i`; never across an import (a library file keeps its
  own options); a flag a literal writes for itself wins; an inserted literal carries its own file's defaults into a
  hole (core/holes/flags).
- The weak `i` (hole-flags' "yes to all"): a file with no option is weakly case-sensitive, `sys.options.on("case-insensitive")` makes it weakly
  insensitive; a weak value is set only by a program option, and a program option is never explicit. The options
  and the weak `i` are ONE lexical table (the manager's reading (d)); a file is a program file or a library file,
  each with its own (a reading, run).
- His `n`: "Using predicate language it's going to be more likely to use () in a literal to mean no capturing
  group." Under `n` a plain `( )` is no capture and no numbered label (core/labels/numbers).
- Option names and the selector: lib/builtin/options/names. Not ruled: options beyond the five (`xx`, `J`, `U`).
- `sys.options.on(…)` may stand mid-file and applies from the statement on (a reading following the ruled "applies to
  the literals written after it in the same file"; the line "Mid-file"); a later statement applies from its own
  place on, and an option is turned off by `sys.options.off(…)` (`sys.options.off("dot-all")`).
- A literal the caller writes as an argument takes the caller's file's options: it is written in the program file
  (a reading following the same ruled sentence and core/holes/flags, told to him, not his words; the line "An
  argument literal").
- A file's weak `i` reaches a string constant written after the statement in that file, as it reaches its rx
  literals: his words "options-reach-constants: yes"; `x` never applies to a string (the line "A string constant").
  Readings (the manager's): `m`, `s`, `n` have nothing to act on in a string; the weak value on a string does not
  propagate through a hole or across an import (the line "A string from a library file"); a string used as a name
  not matched against the subject (`capture("name")`, a warning selector's names) is unaffected (a parameter's name
  is a name, never a string); so is every SELECTOR, string or rx (options, warnings, export, import): it is read
  with no program options, its own written flags applying (the manager's reading);
  a key or separator that is matched (`row(->m, "msg")`, `sep := ","`) follows the file's `i`.
- Restrictions are options (lib/builtin/options/restrictions); one table for the controls of one fact is
  parked/ideas/severity-table.
- A compile-time effect: a call standing alone as a statement (core/operators/statements).
A library keeps its own options: WHOLE `a\nb` HOLDS, `axb` HOLDS / SEARCHED `a\nb axb` `a\nb`@0 / FIND-ALL `a\nb axb ayb` [`a\nb`@0, `axb`@4, `ayb`@8] (`/a${dot}b/`, dot := `/./` in a library file opening `sys.options.on("dot-all")`)
Never across an import: WHOLE `a\nb` FAILS, `axb` HOLDS / SEARCHED `a\nb axb` `axb`@4 / FIND-ALL `a\nb axb ayb` [`axb`@4, `ayb`@8] (`/a${dot}b/` in a program file opening `sys.options.on("dot-all")`, dot := `/./` in a library file that sets nothing)
A string constant: WHOLE `ab` HOLDS, `AB` HOLDS / SEARCHED `x AB ab` `AB`@2 / FIND-ALL `ab AB` [`ab`@0, `AB`@3] (`"ab"` in a program file opening `sys.options.on("case-insensitive")`)
A string from a library file: WHOLE `xab` HOLDS, `XAB` FAILS, `Xab` HOLDS / SEARCHED `xAB Xab` `Xab`@4 / FIND-ALL `xab xAB Xab` [`xab`@0, `Xab`@8] (`/x${c}/` in a program file opening `sys.options.on("case-insensitive")`, c := `"ab"` in a library file that sets nothing)
An argument literal: WHOLE `a\nb` HOLDS, `axb` HOLDS / SEARCHED `a\nb axb` `a\nb`@0 / FIND-ALL `a\nb axb` [`a\nb`@0, `axb`@4] (`atomic(/a.b/)` in a program file opening `sys.options.on("dot-all")`, atomic(X) := `/(?>${[{*} = X]})/` in a library file)
Mid-file: WHOLE `x\ny` FAILS, `xay` HOLDS / SEARCHED `x\ny xay` `xay`@4 / FIND-ALL `x\ny xay xby` [`xay`@4, `xby`@8] (`/x${a}y/` in a program file writing a := `/./`, then `sys.options.on("dot-all")`, then the program)

### Option names, the selector and everything   [lib/builtin/options/names]   ruled 2026-12-01
An option is named by a spelled-out string, its PCRE letter an alias (his lean); `sel` is any pattern, selecting the options whose names or aliases it matches whole.
needs: lib/builtin/options
see: lib/builtin/warn lib/builtin/export
module: pcrec.sys
defined: native (a compile-time selection over the options list)
- The PCRE letters are kept as aliases (his LEAN, "I could see "i" aliases for historical
  reasons"); `sel` is ANY pattern (ruled), selecting the options whose names (or aliases) it matches whole in the options
  list (the manager's reading (b)), so several options are an alternation (`sys.options.on("case-insensitive" | "extended-pattern-literals")`) and
  a program may bind the pattern to a name and pass it (his "consistency is its own goal"). The names, the
  manager's from PCRE2's options: `case-insensitive` (`i`), `multi-line` (`m`), `dot-all` (`s`),
  `extended-pattern-literals` (`x`), `no-auto-capture` (`n`); a reading, his two examples included.
- One rule for the four selectors (options, warnings, export, import): a selector is a pattern matched whole over a
  named list, and one that matches no name on its list is a compile error, a typo (the manager's reading). The later
  statement wins for the same option.
- `pcrec.everything` is a provided filter that matches everything (ruled), the same set as `/(?s:.*)/` over names
  (the manager's reading); a first-level name, `everything` under `{*} := pcrec` (the manager's reading, his
  spelling `pcrec.everything`), usable in any selector or wherever a filter is taken: `sys.warn.off(everything)`,
  `sys.export(everything)`. Removing `_` names is export's own rule, not the filter's (lib/builtin/export).
- Making warnings errors is `sys.warn.error(sel)` (lib/builtin/warn); there is no strictness option.
modes: n/a (a selection over the options list, not over a subject)

### Restrictions: what a program may compile into   [lib/builtin/options/restrictions]   ruled 2026-12-01
A restriction is an option limiting what a program may compile into, a target a named bundle of them; a written piece past them is a compile error, checked on the written pattern.
needs: lib/builtin/options
by: core/principles/all-dfa core/principles/conservative-first
see: lib/builtin/import parked/ideas/capability-optins
module: pcrec.sys
defined: native (compile-time options: what the compiler may produce)
- His words (restriction-word-and-home): "agree with lean in full": a SWITCH is an option (`sys.options.off("vm")`), a
  TARGET a named bundle of options turned on the same way (`sys.options.on("simd-dfa")`; names placeholders); the later
  statement wins, as for every option; "restriction" is the one noun ("capability level" folded into it); a
  command-line flag and the source combine by "the stricter wins", the refusal naming the side that forbids.
- His words (vm-scope): "Vm scope: wide. The idea is that you can specify whether to allow compiles into vm or not.
  By default, any option or compile that needed the vm would error instead. Then you could choose to option it in
  and make that available. I could see the option working the other way, being vm permissive by default. The key is
  that it can be specified". The VM engine itself is governed, not only a checker over a span; plain PCRE outside
  the language is unchanged. The default, VM not allowed, is ruled, as is the specifiability. The default is per ENTRY (the manager's reading): a pattern given to
  pcrec proper keeps today's engine choice; a program entered as a predicate program takes the predicate default.
- His words (size-policy): "the important part is the restriction mechanism": the mechanism is in the first set;
  which remedies exist at a size cap (lockstep, lazy DFA, construction fixes, an estimate, a warning, a budget) and
  which targets admit them are not ruled. His motivation: a SIMD DFA engine on the CPU, perhaps a GPU; pure DFA his
  lean for it. Without the VM allowed, an overflow cannot fall back to the VM.
- His words (restriction-targets): "agree with lean. Also bundle switches can be overwritten": a program names a
  target, switches, or both; a switch overrides the bundle either way (on, off, a limit). The refusal names the piece, what it needed, and the target or switch that would allow
  it. The first set builds the mechanism with the default (a pure fixed DFA) and the `vm` switch, whose "on" is a
  compile error saying it requires the VM unit until that unit lands, programs keeping their spelling.
- His words (restrictions are on what is written): "the restrictions were purely on what patterns or predicates is
  written whether the feature cannot be turned into dfa at all or it costs too many states. There is an option, like
  today's engine=dfa, that simply says the pattern or predicate can't be built as written given the restrictions". Needing the VM is that verdict on the written program in its mode, never a feature list: with the switch off `/(\w)\1/` compiles in ASCII by expansion and `/(\w+)\1/` (the copy language) is refused.
- His words (default-target-extras): the DFA graph is a midstep, an output a later engine realizer (the CPU as
  today, CPU SIMD, perhaps a GPU) can take; after it "any option or optimization in situ is open and ok". So for the
  CPU a lookahead's accept distance and a lookbehind's priming tables are admitted; what a realizer does after the
  graph is not a restriction.
- Readings (the manager's, each to test): an override the target's engine cannot carry out is a compile error
  naming the target and the switch; the distance and the priming are expressible on the graph. A restriction governs
  the whole program, not the literals after it: the file's last statement for it decides, and it binds imported
  elements (a library file's own `sys.options.on("vm")` lifts nothing; parked/ideas/restriction-per-definition); the
  `eval` switch is one of them, with the same scope (lib/builtin/eval). A limit
  and `sys.options.off` of a target have no spelling yet (asked); one selection of two conflicting bundles is a compile
  error until ruled. "The stricter wins" is stated for restrictions only; one settings table: parked/ideas/severity-table.
modes: n/a (a compile-time refusal; no matching involved)

## Modifiers   [lib/modifiers]

### text.padded   [lib/modifiers/padded]   ruled 2026-11-22
`text.padded(x)` is the plain macro `/0*${[{*} = x]}/`: any number of zeros before the value.
needs: core/holes/pattern lib/convention/argument-labels
see: lib/sets/range lib/modifiers/limited lib/modifiers/padded-to
module: pcrec.text
defined: language
- The body: `padded(x) := /0*${[{*} = x]}/`, the argument in a hole (one entry: `/0*(?:${[{*} = x]})/` writes
  out the same); the spot carries the list (lib/convention/argument-labels).
- One head per name (core/operators/bindings/call-forms): the width form is its own name, lib/modifiers/padded-to.
- The argument is part of the body's rx: a `^` in it reads the body's stretch, after the zeros, so `text.padded(/^5/)`
  accepts only `5` while `text.padded("5")` accepts `5`, `05`, `005`.
- A value of all zeros needs no clause: `text.padded(range(0, 255))` accepts `000`; `text.padded(range(1, 12))` rejects `00`.
- `text.padded` keeps its argument's order (one sequence).
- The spelling, the parameter names and the pad character are placeholders.
WHOLE `005` HOLDS, `50` FAILS / SEARCHED `x05` `05`@1 / FIND-ALL `5 x005 50` [`5`@0, `005`@3, `5`@7] (`/${text.padded("5")}/` is `0*(?:5)`)

### text.padded_to   [lib/modifiers/padded-to]   ruled 2026-11-23
`padded_to(x, n) := ([{*} = x] & /(?s:.){${n},}/) | (/0*${[{*} = x]}/ & /(?s:.){${n}}/)`: zeros reach width n at least, the longer unpadded value tried first.
needs: lib/modifiers/padded core/holes/count core/filters/and core/patterns/alternation core/operators/bindings/call-forms
module: pcrec.text
defined: language
- The width form of padded under a name of its own, by call-forms' one head per name (his `padded(blah, 4)` had
  the width by position): the width form's rulings stand (padded-width, padded-order, padded-lazy-sparse); the
  name is a placeholder, the manager's, not his.
- n reaches the counts through count holes (a bare `n` inside the literal would be the text `n`); the any-length
  branch first. Each spot carries the list; the two spots give the same names, read in the branch taken.
- The width is a MINIMUM: zeros reach out to n characters; a value already n or longer stands unpadded.
- The width `_` is the unspecified count at both of the body's counts (`{${n},}` and `{${n}}` each any count,
  brace-count-underscore; core/operators/bindings/unspecified): the argument with any run of leading zeros, the
  unpadded branch first (the line "The width unspecified").
- Its order is the body's: on a lazy or shortest-first argument it prefers the longer unpadded string: the body's
  stated behaviour, not an error. An alternation of filtered copies imposes its own order (a reading).
The width unspecified: WHOLE `5` HOLDS, `005` HOLDS, `50` FAILS / SEARCHED `x 007 a` `0`@2 / FIND-ALL `007 5 x9` [`0`@0, `0`@1, `7`@2, `5`@4, `9`@7] (`text.padded_to(rx.digit, _)`, as `/\d|0*\d/`)
WHOLE `0129` HOLDS / SEARCHED `x0129` `0129`@1 / FIND-ALL `0129 0000 12` [`0129`@0, `0000`@5] (`/${text.padded_to(/(?:\d\d)+?/, 3)}/`)
Two digits at least: WHOLE `5` FAILS, `05` HOLDS, `005` FAILS, `55` FAILS / SEARCHED `x5 07` `07`@3 / FIND-ALL `5 07 123` [`07`@2] (`text.padded_to(rx.digit, 2)`)
Three digits at least, two zeros: WHOLE `005` HOLDS, `05` FAILS, `0005` FAILS / SEARCHED `x005` `005`@1 / FIND-ALL `5 005 0005` [`005`@2, `000`@6] (`text.padded_to(rx.digit, 3)`)

### text.quoted   [lib/modifiers/quoted]   reading 2026-11-22
`text.quoted(S)` reads only the text inside double quotes: the body `/"${[{*} = S] & /[^"]*/}"/`, S matched whole on that text.
needs: core/holes/pattern core/filters/and lib/convention/argument-labels
module: pcrec.text
defined: language
- The name is ruled (a filter modifier named for what it reads); the body is a reading.
- S stands in a filter role over the quoted text: a `^` in S reads that text's start, so `text.quoted(/^a\w*/)` holds
  on `"ab"`; the plain splice `/"(?:${S})"/` would never match it (its `^` would read the stretch before the quote).
- A quoted text holding an escaped quote is not covered by this body.
- S is the pattern side of the `&` (placed), so its labels pass on; the filter `/[^"]*/` is the body's own.
WHOLE `"ab"` HOLDS, `"ba"` FAILS / SEARCHED `x "ab"` `"ab"`@2 / FIND-ALL `"a" "b" "ax"` [`"a"`@0, `"ax"`@8] (`text.quoted(/^a\w*/)`)

### any_case   [lib/modifiers/any-case]   ruled 2026-11-28
`any_case(p) := /(?i:${[{*} = p]})/`: rx resolves to one pattern under the body's `i`: PCRE's caseless match on regex text; on a result of `&` or `~`, a text holds iff a re-casing is a member.
needs: core/holes/flags core/holes/resolve core/filters/and lib/convention/argument-labels
module: pcrec
defined: language
- His words: "resolve-then-insert: yes."; its line 5 as asked: "`any_case(rx) := /(?i:${[(=) = rx]})/` is the
  definition, and the native is dropped." His proposal: "My thinking was that any case is defined with the body
  but the semantics mean that the argument is resolved to a single regex through the binding and then that is
  inserted into the hole."
- The argument is resolved first (core/holes/resolve), then the body's `(?i:…)`, an explicit flag, applies to
  that one pattern: regex text by PCRE's rule, the result of `&` or `~` widened by case; a flag the argument
  writes for itself wins.
- The body carries the export list on its spot (lib/convention/argument-labels); the list moves no match.
- Its stated behaviour, the three rows of the table he answered ("Row one agrees with body column Row two agrees
  with native column Row three agrees with native column"), each a line below:

| argument | what holds | why |
|---|---|---|
| writing its own `(?-i)`: `any_case(/(?-i)ho/)` | `ho` only | the flag the pattern writes wins |
| a complement: `any_case(/[abAB]{2}/ & ~/ab/)` | every two-letter text of `a`/`b` in either case, `ab` included | resolved, then widened |
| sides differing only in case: `any_case(/[a-z]x/ & /[A-Z]x/)` | nothing | resolved to nothing, then widened |

WHOLE `hO` HOLDS, `hx` FAILS / SEARCHED `x Ho` `Ho`@2 / FIND-ALL `ho HO hx` [`ho`@0, `HO`@3] (the body on `any_case("ho")`, `(?i:ho)`)
Its own `(?-i)`: WHOLE `ho` HOLDS, `HO` FAILS, `Ho` FAILS / SEARCHED `HO ho` `ho`@3 / FIND-ALL `ho HO Ho ho` [`ho`@0, `ho`@9] (`any_case(/(?-i)ho/)`)
A complement: WHOLE `ab` HOLDS, `aB` HOLDS, `ac` FAILS / SEARCHED `x AB` `AB`@2 / FIND-ALL `ab xy Ba` [`ab`@0, `Ba`@6] (`any_case(/[abAB]{2}/ & ~/ab/)`)
Sides differing only in case: WHOLE `ax` FAILS, `AX` FAILS / SEARCHED `-Ax` FAILS / FIND-ALL `ax 7x AX` [] (`any_case(/[a-z]x/ & /[A-Z]x/)`)

### limited   [lib/modifiers/limited]   under-construction 2026-11-19
`limited(x, n)` is a length limit the owner wants as a macro, composed either way round with `text.padded`; it is not defined.
see: lib/modifiers/padded
module: pcrec
defined: ?
- His uses: `limited(padded(digits), 5)` and `padded(limited(digits, 5))` ("the padding could be infinite").
- Whether the limit is "at most n" or "exactly n" is not settled by his words.

### length   [lib/modifiers/length]   reading 2026-11-22
`length(S)` reads the stretch's length: `length(S) := chars & (count(@chars.ch, /(?s:.)/): S)`, one setting of `ch` per character, their count tested by S.
needs: core/filters/and core/values/reads core/conditions/form/value-left
see: lib/counting/count core/labels/paths/label-reference
module: pcrec
defined: language
- The helper: `chars := ([ch = /(?s:.)/])*`; the count, a canonical numeral, is a value written in place left of
  `:` (core/conditions/form/value-left). `ch` has its target in the binding: the body USES `chars`, which holds it
  (core/labels/export; a count bound alone is a compile error: core/holes/bare-condition/bound-condition); not
  written in the body's own text, it is referenced with its source, `chars.ch` (core/labels/paths/label-reference).
- The name is ruled; the body is a reading. The body uses `chars` alone, so a call exports no `ch`: `length.ch`
  and `length.chars.ch` are compile errors (default-export, core/labels/export; a reading, run); `chars` itself
  exports `ch`, a part label its text writes (`chars.ch`). A part label makes no capture (pure-label). S is a set
  the count is tested against, not placed in the match: its labels do not pass on (lib/convention/argument-labels).
- His `length($y)`, the length of a read's one string (an image), is the different function `length_of`.
WHOLE `abc` HOLDS, `ab` FAILS / SEARCHED `abcd` `abc`@0 / FIND-ALL `abcdefg` [`abc`@0, `def`@3] (`length(3)` as a program: `chars & (count(@chars.ch, /(?s:.)/): 3)`)

### date.month_numbered   [lib/modifiers/month-numbered]   reading 2026-11-22
`date.month_numbered(S)` reads a month name as its number: `month_numbered(S) := months & (months.mname.index: S)`, the 1-based index of the name matched.
needs: core/filters/and core/values/reads core/conditions/form/value-left core/values/metadata
module: pcrec.date
defined: language
- `months := [mname = {/Jan(?:uary)?/, /Feb(?:ruary)?/, /Mar(?:ch)?/, /Apr(?:il)?/, /May/, /June?/, /July?/,
  /Aug(?:ust)?/, /Sep(?:tember)?/, /Oct(?:ober)?/, /Nov(?:ember)?/, /Dec(?:ember)?/}]` (an array is an alternation;
  the twelve names in calendar order); `months.mname.index` is a label path (the part label `mname` reached through
  `months`, core/labels/paths/label-reference), so the test is written in place (core/values/metadata; a value
  bound alone is a compile error: core/holes/bare-condition/bound-condition).
- The name is ruled; the body is a reading. The body uses `months` alone, so a call exports no `mname`:
  `date.month_numbered.mname` is a compile error (default-export, core/labels/export; a reading); `months` itself exports
  `mname`, a part label its text writes. `[mname = …]` makes no capture (pure-label). S is a set the index is
  tested against, not placed in the match: its labels do not pass on (lib/convention/argument-labels).
WHOLE `Jun` HOLDS, `Jul` FAILS / SEARCHED `Dec Feb` `Feb`@4 / FIND-ALL `Mar Oct Apr` [`Mar`@0, `Apr`@8] (`date.month_numbered(range(1, 6))`)

## Control   [lib/control]

The conditional and the name of the atomic part. Each is a body over the core's lookahead, atomic group, pattern hole, sequence and alternation.

### when   [lib/control/when]   ruled 2026-11-27
The conditional is the guarded form, `when(test, then, else := //) := ([{*} = test] .. [{*} = then]) | (!^test .. [{*} = else])`: else is never tried where the test holds.
needs: core/patterns/lookaround/ahead core/patterns/sequence core/conditions/in-sequence core/filters/negation lib/convention/argument-labels
see: lib/control/when-test core/filters/negation/effects core/principles/all-dfa
module: pcrec
defined: language
- His words: "bang-split: yes"; its line 5: "`when(T, B, C) := T seq B | !^T seq C`": the guard is `!^test` for
  every kind of test, one body serving a condition and a pattern alike (lib/control/when-test).
- The goal stated with it (core/principles/all-dfa): "I don't want "when" to force vm"; the guard is a negative
  lookahead, a DFA form in the told category.
- A capture request in the test reaches the guard's `!^test`: a compile error (a reading;
  core/filters/negation/effects).
- `then` has no default, so by call-forms (one head; positional entries, then named) `when(x)` and
  `when(x, else := z)` are compile errors; `when(x, y)`, `when(x, y, z)`, `when(x, y, else := z)` and
  `when(x, then := y, else := z)` are legal, among the calls those rules allow.
- The missing else is `//`, the empty pattern: where the test does not hold, `when` holds and matches nothing.
- The else-only behaviour is not on the test: `when(!(h: <5), z)`, `when(!^x, z)`.
- What the test may be, and what each kind consumes: lib/control/when-test.
- Labels the test sets are visible after the call through it (`when.h`), set on the then branch and unset on the
  else branch, a failed test setting nothing (a reading); each spot carries the list (lib/convention/argument-labels),
  the guard's `!^test` none (a negation's labels are never visible). A read written in then of a label the
  caller writes in the test is legal: the label is the caller's own (core/labels/export/arguments; the line "A read
  in then", on a user macro of the same shape). `when(A, (A.h: …))` reads A's `h` by the caller's shorthand label,
  whatever the body does with the spot (core/labels/paths/argument-default; the line "Through the argument's
  name"); `when([a = A], (a.h: …))` and `when.h` read it too.
  A name test and then both hold is one full path reached twice through the call: `when.h` reads the last, then's
  (same-path-last, core/labels/rule/one-path; run on a user macro of the same shape: lib/convention/argument-labels'
  line "Two arguments"); `A.h` or the caller's own label reads each.
- `//` stands for the owner's `null`, "nothing required"; `when`, `then`, `else` are placeholder spellings.
WHOLE `12` HOLDS, `1` FAILS / SEARCHED `x123` `x`@0 / FIND-ALL `12 x 123 1x 7` [`12`@0, `x`@3, `12`@5, `x`@10] (`when(^/\d/, /\d\d/, else := /\w/)` is `(?=\d)\d\d|(?!\d)\w`)
A read in then: WHOLE `3` HOLDS, `7` FAILS / SEARCHED `7 3` `3`@2 / FIND-ALL `3 7 4` [`3`@0, `4`@4] (`W(/(?<h>\d)/, (h: <5))`, W(a, b) := `[{*} = a] .. [{*} = b]`)
Through the argument's name: WHOLE `3` HOLDS, `7` FAILS / SEARCHED `7 3` `3`@2 / FIND-ALL `3 7 4` [`3`@0, `4`@4] (`W(A, (A.h: <5))`, W(a, b) := `[{*} = a] .. [{*} = b]`, A := `/(?<h>\d)/`)
The caller's own label: WHOLE `3` HOLDS, `7` FAILS / SEARCHED `7 3` `3`@2 / FIND-ALL `3 7 4` [`3`@0, `4`@4] (`W([a = A], (a.h: <5))`, W(a, b) := `[{*} = a] .. [{*} = b]`, A := `/(?<h>\d)/`)

### The test of `when`   [lib/control/when-test]   ruled 2026-11-27
A condition or a lookahead `^A` as the test consumes nothing and then starts where the test stands; a bare pattern as the test is consumed and then continues after it.
needs: lib/control/when
module: pcrec
defined: language
- These are when's body read per kind of test: `[{*} = test] .. [{*} = then]` consumes what the test consumes (the
  list moves no match). The else guard,
  `!^test`, is "the test cannot match here" for every kind.
- A bare pattern A: `when(A, B, else := C)` is `AB|(?!A)C`, a sequence, not an `&` over a stretch.
- The compiler warns that a bare pattern test consumes (core/diagnostics/consuming-test): the body cannot see that
  an argument is bare, so the warning is not the body's.
- A read is an rx like any other: `$y` as the test is a bare pattern and consumes; `(y: 1492)` is a condition.
- A filter-only rx (a complement) as the test: not stated by any ruling.
- `!x` on a bare pattern x is the compile error naming `~x` (bang-split line 4), and `!^x`, the form a test wants
  (the manager's reading of the message; lib/control/when-test/not).
WHOLE `12` FAILS, `123` HOLDS / SEARCHED `x123` `x`@0 / FIND-ALL `12 x 123 1x 7` [`x`@3, `123`@5, `x`@10] (`when(/\d/, /\d\d/, else := /\w/)`, a bare test, is `\d\d\d|(?!\d)\w`)

### `!` on a bare pattern test   [lib/control/when-test/not]   ruled 2026-11-27
In `when(!x, z)` with x a bare pattern, `!x` is `!` on a pattern: a compile error naming `~` (bang-split line 4); its message names `!^x` too (a reading).
needs: lib/control/when-test core/filters/negation
module: pcrec
defined: language
- His words: "bang-split: yes"; its line 4: "`!` on a set or pattern is an error naming `~`": the message names
  `~x`, the complement; that it names `!^x` too, the form a test wants, is the manager's reading of the message.
- The clear forms stand: `when(!^x, z)`, and `when(!c, z)` for a condition c.
- Whether `!A` on a consuming pattern may later mean `(?!A)` is not ruled (core/filters/negation).
The negative lookahead as the test: WHOLE `a` HOLDS, `x` FAILS, `` FAILS / SEARCHED `xa` ``@0 / FIND-ALL `xa b` [``@0, `a`@1, `b`@3] (`when(!^/x/, /\w/)`)
On a bare pattern: modes: a compile error (`when(!/x/, /\w/)`: `!` on a pattern; "cannot match here" is `!^/x/`).

### atomic   [lib/control/atomic]   reading 2026-11-22
`atomic(X) := /(?>${[{*} = X]})/`: PCRE's atomic group around a pattern hole, so X keeps PCRE's atomic meaning and passes its labels on.
needs: core/patterns/atomic core/holes/pattern lib/convention/argument-labels
module: pcrec
defined: language
- The rule an atomic part follows (a condition inside it is tried before it commits; one outside never re-enters
  it) is the core's (core/patterns/atomic); this piece is only the name.
- The export list on its spot is wrapper-export's (ruled, lib/convention/argument-labels): `atomic.l` reads X's `l`;
  a binding passed whole is read by its own name there too, the caller's shorthand label (core/labels/ownership; the line below).
- The name and its spelling are placeholders.
WHOLE `ac` HOLDS, `abc` FAILS / SEARCHED `xabc ac` `ac`@5 / FIND-ALL `ac abc ac` [`ac`@0, `ac`@7] (`atomic(/a|ab/) .. "c"` is `(?>(?:a|ab))c`)
Through the argument's name: WHOLE `3` HOLDS, `7` FAILS / SEARCHED `7 3` `3`@2 / FIND-ALL `3 7 4` [`3`@0, `4`@4] (`atomic(A) & (A.d: <5)`, A := `/(?<d>\d)/`)

## Search   [lib/search]

### occurrences   [lib/search/occurrences]   ruled 2026-11-22
`occurrences(x, min := 0)` is the lazy-gap loop `/(?:(?s:.*?)(?<:hit>${[{*} = x]})){${min},}(?s:.*)/` (its list the manager's call, transform-export): each hit one pass of `hit`.
needs: core/holes/pattern core/holes/count core/patterns/quantifiers
see: core/diagnostics/nullable-hit core/labels/label-only-group core/labels/paths/call-prefix
module: pcrec
defined: language
- A rewrite: x goes into the hole of the loop template, like any hole. Its first path has a plain search's hits, leftmost and non-overlapping, along PCRE's own parse. `min := n` means at least n hits, for any n; there is no `max`.
- A condition inside x after its group reads that hit's own labels; one BEFORE the group reads the previous hit's value (it carries). Writing the condition after the label gives the plain search's hits.
- The hits are re-split whenever a condition rejects: `occurrences(/(?<n>\d+)/ & (n: <100))` on `1234` HOLDS with the hits `12`, `34` (a read inside the argument beside its own group travels with the template: legal, the manager's reading (c) of argument-default, run).
- A nullable argument draws a warning. Its hits (a reading of the ruled premise): the plain search's hits up to and including the first empty hit, which ends the loop; the first `min` hits are always taken and may be empty (`occurrences(/\d*/)` on `1a`: [`1`@0, ``@1]).
- A condition after it reads the LAST hit's own labels, through the macro's name (`occurrences(/\d+/) & (occurrences.hit: <5)`, one call) or a label on the call; his example, `[ hits = occurences(...) ] & (hits.hit: <5)`, sets a label named like the first-level `hits`, so under `{*} := pcrec` it is the one-label-rule compile error (clash-spread-names; the manager's reading): label the call otherwise, `[found = occurrences(…)]` (core/labels/paths/call-prefix). A rejecting condition after it re-chooses the hits (re-splits or drops them), so a test on the hits belongs after the atomic `hits` or inside the argument (the lines below).
- His ruling: "occurences et al should only set labels not captures unless they are so declared." The body's `hit` is the label-only group (core/labels/label-only-group): no caller capture. A group written in the ARGUMENT is the caller's own text (`occurrences(/(?<n>\d+)/)`: n): read through `hit` and the list under it, `occurrences.hit.n` (hits-through-hit, the manager's call; lib/convention/argument-labels), or bare, the caller's own (core/labels/export/arguments); a binding passed whole through `hit` or its name (core/labels/ownership); a caller capture only where the program asks for one (capture-export); its declaring: lib/structural/capture/add-on.
- The per-call hit name is the label on the call (`[a = occurrences(…)]`, read `a.hit`); the call takes no name argument. Called twice in one definition, a plain read through the macro's name reads the last call written before it (binding-prefix, last-placement); to read another, label the call (`a.hit`, `b.hit`), and the ambiguity error's message says "label each call"; a group question through the name reads every call's settings, in order, joined by `..` or by `&` alike; only the index `@h[k]` across `&` is refused for now (core/labels/paths/call-prefix, core/labels/paths/binding-prefix; a reading for `&`).
- A check of the whole text: `J & C & occurrences(M)` matched WHOLE, a parse J of the whole text, a check C on it, M's matches read through the hit list; no `fail` piece is needed. Its SEARCHED shape (each match of M reported as a match of the program) has no ruled spelling.
WHOLE `1a2` HOLDS, `12` HOLDS, `1` FAILS / SEARCHED `x1y2` `x1y2`@0 / FIND-ALL `1 2 x 3` [`1 2 x 3`@0] (`occurrences(/\d+/, min := 2)`)
Plain read, the last hit: WHOLE `a1b3` HOLDS, `a9b3` HOLDS, `a3b9` HOLDS, `a1b22` HOLDS, `ab` FAILS / SEARCHED `x9 3` `x9 3`@0 / FIND-ALL `a9b3 c7` [`a9b3 c7`@0] (`[found = occurrences(/\d+/)] & (found.hit: <5)`)
Every hit, a group question: WHOLE `a1b3` HOLDS, `a9b3` HOLDS, `a3b9` HOLDS, `a1b22` HOLDS, `ab` HOLDS / SEARCHED `x9 3` `x9 3`@0 / FIND-ALL `a9b3 c7` [`a9b3 c7`@0, ``@7] (`[found = occurrences(/\d+/)] & !some(@found.hit, >= 5)`)
The argument's group, through the hit: WHOLE `a1b3` HOLDS, `a3b1` HOLDS, `ab` FAILS / SEARCHED `x1 3` `x1 3`@0 / FIND-ALL `a3 b1 3` [`a3 b1 3`@0] (`occurrences(/(?<n>\d+)/) & (occurrences.hit.n: "3")`)
The argument's group, `hit` skipped: modes: a compile error (`occurrences(/(?<n>\d+)/) & (occurrences.n: "3")`: `occurrences.n`: an `n` sits behind a gate, which is never skipped: `hit`, the group exactly around the hole, is the label on that use (group-over-hole) and the list under it opens one step (list-over-label): write `occurrences.hit.n`, the line "The argument's group, through the hit")

### hits   [lib/search/hits]   ruled 2026-11-22
`hits(r)` is the one-pattern search made atomic and anchored to the text it is applied to: a fixed list of hits, judged after it.
needs: lib/search/occurrences core/patterns/atomic
module: pcrec
defined: language
- The body: `hits(r) := /\A(?>(?:(?s:.*?)(?<:hit>${[{*} = r]}))*[\s\S]*)\z/` (the list under `hit` the manager's call under
  transform-export, hits-through-hit): an atomic group around the WHOLE loop.
- Once it has matched nothing re-enters it: its hits are a plain search's (with no condition before the group),
  and tests on them judge a fixed list.
- Anchored: it covers the text it is applied to from end to end; standing alone in a searched program that text
  is the whole subject.
- "Every hit under 100": `1234` FAILS (hits [`1234`]), `12 34` HOLDS, `12 345` FAILS, `x300 12` FAILS. Written as a
  group question on the array of `hit`, one setting per hit, the call labelled: `[h = hits(/\d+/)] &
  !some(@h.hit, >= 100)` (a reading; core/labels/paths/call-prefix).
- The body's `hit` is the label-only group: a label and no capture (helper-captures: lib/search/occurrences). It is
  the spot the body labels, and the list under it passes the argument's labels on through it (`hits.hit.g`;
  hits-through-hit, the manager's call; lib/convention/argument-labels). A group written in the argument in place is the
  caller's own, read bare too (`g`, the last hit's; core/labels/export/arguments). A binding passed whole is read
  through `hit`, or by its own name, the caller's shorthand label (core/labels/ownership; the line "Through the argument's name").
  Reading the hits out as values is the captures level (the opt-in that reads captured text out; lib/builtin/import
  names the levels). The spelling is a placeholder (his: `all_matches`).
- One call may be read by the macro's name: `hits(/\d+/) & (hits.hit: <5)` gives the answers of the line
  "Plain read" (a reading, run; core/labels/paths/call-prefix).
- His second example, `[h = hits(/\d+/ & ($0: <5))] & (h.hit: 3) & some(@h.hit, 4)` (his gloss: "<5 and last hit
  is 3 and some hit is 4"): a test inside the argument chooses the hits; a test after the atomic `hits` judges
  them (a reading, run: `4 9 3` and `43` HOLD with the test inside, FAIL with every number tested after).
WHOLE `aax` HOLDS (hits [`a`, `ax`]), `axa` FAILS (hits [`ax`, `a`]: the last hit's g unset) / SEARCHED `axa` FAILS / FIND-ALL `aax axa` [] (`hits(/a(?<g>x)?/) & (hits.hit.g: "x")`: the hit list is the whole subject's)
Through the door, `hit` skipped: modes: a compile error (`hits(/a(?<g>x)?/) & (hits.g: "x")`: `hits.g`: a `g` sits behind a gate, which is never skipped: `hit`, the group exactly around the hole, is the label on that use (group-over-hole) and the list under it opens one step (list-over-label): write `hits.hit.g`, the line above)
Through the argument's name: WHOLE `a1b3` HOLDS, `a3b9` FAILS, `ab` FAILS / SEARCHED `x9 3` `x9 3`@0 / FIND-ALL `a9b3 c7` [] (`hits(A) & (A.d: <5)`, A := `/(?<d>\d)/`)
Bare, the caller's own: WHOLE `ax` HOLDS, `a` FAILS, `axa` FAILS / SEARCHED `a ax` `a ax`@0 / FIND-ALL `a ax ax` [`a ax ax`@0] (`hits(/a(?<g>x)?/) & (g: "x")`)
Plain read, the last hit: WHOLE `a1b3` HOLDS (hits [`1`, `3`]), `a9b3` HOLDS (hits [`9`, `3`]), `a3b9` FAILS (hits [`3`, `9`]), `a1b22` FAILS (hits [`1`, `22`]), `ab` FAILS (hits []) / SEARCHED `x9 3` `x9 3`@0 / FIND-ALL `a9b3 c7` [] (`[h = hits(/\d+/)] & (h.hit: <5)`)
Every hit, a group question: WHOLE `a1b3` HOLDS (hits [`1`, `3`]), `a9b3` FAILS (hits [`9`, `3`]), `a3b9` FAILS (hits [`3`, `9`]), `a1b22` FAILS (hits [`1`, `22`]), `ab` HOLDS (hits []) / SEARCHED `x9 3` FAILS / FIND-ALL `a9b3 c7` [] (`[h = hits(/\d+/)] & !some(@h.hit, >= 5)`)
His second example, a test inside the argument: WHOLE `4 3` HOLDS (hits [`4`, `3`]), `3 4` FAILS (hits [`3`, `4`]), `4 9 3` HOLDS (hits [`4`, `3`]), `43` HOLDS (hits [`4`, `3`]), `4 13` HOLDS (hits [`4`, `1`, `3`]), `4 3 9` HOLDS (hits [`4`, `3`]) / SEARCHED `x4 3` `x4 3`@0 / FIND-ALL `4 3 x 4 3` [`4 3 x 4 3`@0] (`[h = hits(/\d+/ & ($0: <5))] & (h.hit: 3) & some(@h.hit, 4)`)
Every number tested after the call: WHOLE `4 3` HOLDS (hits [`4`, `3`]), `3 4` FAILS (hits [`3`, `4`]), `4 9 3` FAILS (hits [`4`, `9`, `3`]), `43` FAILS (hits [`43`]), `4 13` FAILS (hits [`4`, `13`]), `4 3 9` FAILS (hits [`4`, `3`, `9`]) / SEARCHED `x4 3` `x4 3`@0 / FIND-ALL `4 3 x 4 3` [`4 3 x 4 3`@0] (`[h = hits(/\d+/)] & !some(@h.hit, >= 5) & (h.hit: 3) & some(@h.hit, 4)`)

### contains   [lib/search/contains]   ruled 2026-11-22
`contains(s)` is the plain gap body `/(?s:.*)(?:${[{*} = s]})(?s:.*)/`: no anchors of its own; in a filter role it accepts a value holding s.
needs: core/holes/pattern core/filters/and lib/convention/argument-labels
module: pcrec
defined: language
- The gaps cross line breaks. Inside the argument `^` and `$` are the ends of the value filtered:
  `contains(/^err/)` is "starts with `err`" (WHOLE, 0 of 1,365 texts differ from `starts_with("err")`).
- Its complement, a value not holding x, is `~contains(x)`.
- s's labels pass on (lib/convention/argument-labels): `contains.n`, the LAST occurrence (the leading gap is
  greedy, as endsWith's; the line "The last occurrence"); under `~contains(x)` none is visible.
WHOLE `xerrx` HOLDS, `er` FAILS / SEARCHED `a err b` `a err b`@0 / FIND-ALL `err err` [`err err`@0] (`contains("err")` is `(?s:.*)(?:err)(?s:.*)`)
The last occurrence: WHOLE `a1b2` HOLDS (contains.n = `2`), `ab` FAILS / SEARCHED `x a1b2` `x a1b2`@0 / FIND-ALL `a1b2 ab` [`a1b2 ab`@0] (`contains(/(?<n>\d)/)`)

### starts_with   [lib/search/starts-with]   ruled 2026-12-01
`starts_with(s)` is the plain gap body `/(?:${[{*} = s]})(?s:.*)/`, no anchors of its own, passing s's labels on.
needs: core/holes/pattern lib/convention/argument-labels
module: pcrec
defined: language
- In a filter role it accepts a value starting with s (`starts_with("5")` accepts `57`); `/^${s}/` would not
  (in a filter it means exactly s).
- Outside a filter it is unanchored, as any rx.
WHOLE `errx` HOLDS, `xerr` FAILS / SEARCHED `x err!` `err!`@2 / FIND-ALL `err1 err2` [`err1 err2`@0] (`starts_with("err")` is `(?:err)(?s:.*)`)

### ends_with   [lib/search/ends-with]   ruled 2026-12-01
`ends_with(s)` is the plain gap body `/(?s:.*)(?:${[{*} = s]})/`, no anchors of its own, passing s's labels on.
needs: core/holes/pattern lib/convention/argument-labels
module: pcrec
defined: language
- The gap is greedy as the owner wrote it: the argument starts as far RIGHT as it can (`ends_with(/(?<n>\d+)/)`
  on `ab123`: n = `3`, read by the caller as `ends_with.n`, lib/convention/argument-labels).
WHOLE `ab123` HOLDS / SEARCHED `x12 34` `x12 34`@0 / FIND-ALL `a1 b2` [`a1 b2`@0] (`ends_with(/(?<n>\d+)/)` is `(?s:.*)(?:(?<n>\d+))`)

### anchored   [lib/search/anchored]   ruled 2026-11-22
`anchored(s)` is the plain macro `/\A(?:${[{*} = s]})\z/`: s matched whole on its scoped match, with exact ends, its labels passed on.
needs: core/holes/pattern lib/convention/argument-labels
module: pcrec
defined: language
- Exact ends: `anchored(/foo/)` as a final pattern does not match `foo` followed by a newline.
- No special case anywhere: in a hole it never matches (`/x${anchored(/a/)}/` on `xa`, as `/x\Aa\z/`), with no
  error specific to it.
- A top-level alternation stays inside: `anchored(/a|b/)` is "exactly `a` or `b`".
- Directly in a whole-match role (a side of `&`, a `label:` condition) it changes nothing, and the anchor warning
  fires there.
WHOLE `a` HOLDS, `ab` FAILS / SEARCHED `ab` FAILS / FIND-ALL `b` [`b`@0] (`anchored(/a|b/)` is `\A(?:a|b)\z`)

### within   [lib/search/within]   under-construction 2026-11-22
`within(n, of := d)` (a placeholder) is a date within n days of a date d; the worked example names it and nothing defines it.
module: pcrec
defined: ?
- Its use: `isodate & within(15, of := c)` with c a compile-time date, and `within(15, of := ref)` with
  `ref := param(isodate)` (a run-time input).
- A day difference is a function of the fields, out of reach of a set written in the language: a computed value
  written in place (core/values/computed-labels) or a blessed callout.

## Sets   [lib/sets]

### anything   [lib/sets/anything]   ruled 2026-11-19
`anything` is `[\s\S]*`: any text, newlines included, greedy, and no flag changes it.
needs: core/patterns/literals core/patterns/flags
module: pcrec
defined: language
- It holds WHOLE on the empty text, `12` and a multi-line text, alone and under `(?s)`, `(?i)`, `(?m)`, `(?x)`.
- It is nullable: `anything & ~X` SEARCHED or FIND-ALL holds on an empty stretch; it is a whole-value tool.
WHOLE `` HOLDS, `a b` HOLDS / SEARCHED `ab` `ab`@0 / FIND-ALL `ab` [`ab`@0, ``@2] (`anything` is `[\s\S]*`)

### range   [lib/sets/range]   ruled 2026-12-01
`range(lo, hi, step)` is the set of canonical numerals from lo through hi by step (step 1 when left out): inclusive, so padded text needs `text.padded`.
needs: core/filters/and core/values/number-domain
module: pcrec
defined: language
- The step is a compile-time constant ("run" as in rise and run, his words); `range` is over the positive integers,
  0 included (the manager's reading: the number domain's canonical numerals, `range(0, 9)` the digits); a more
  sophisticated number is written as a string. Each argument is ONE string known at compile time (`range(/[57]/, 8)`
  is a compile error, the manager's reading); `range(/5/, "8")` is legal (`5`, `"5"`, `/5/` are one value).
- There is no `between`, no `==` and no `..` range: `..` is the sequence operator (core/patterns/sequence).
- `/\d\d/ & range(1, 12)` is {`10`, `11`, `12`}: the `\d\d` means two digits; months are
  `/\d\d/ & text.padded(range(1, 12))` or `/\d{1,2}/ & range(1, 12)`.
- With step 1, `range(lo, hi)` is `>= lo & <= hi` (a reading); "inclusive" and the two-digit example are ruled.
- Its arguments are values compared, not placed in the match: no labels pass on (lib/convention/argument-labels).
WHOLE `12` HOLDS, `05` FAILS / SEARCHED `x05 11` `11`@4 / FIND-ALL `10 3 12 13` [`10`@0, `12`@5] (`/\d\d/ & range(1, 12)`)
With a step: WHOLE `8` HOLDS, `10` HOLDS, `7` FAILS, `04` FAILS / SEARCHED `x13 6` `6`@4 / FIND-ALL `10 3 04 12` [`10`@0, `4`@6, `2`@9] (`/\d+/ & range(2, 10, 2)`)

### left, right, slice   [lib/sets/left]   reading 2026-12-01
`left(S, n)` accepts a text whose first n characters are a member of S: `/${[{*} = S] & /(?s:.){${n}}/}(?s:.*)/`.
needs: core/holes/pattern core/holes/count core/filters/and lib/convention/argument-labels
module: pcrec
defined: language
- `right(S, n)` and `slice(S, i, n)` alike; positions are characters per the encoding mode (bytes or characters,
  open as for `left_of`); out of range is not stated.
- The names follow the naming rule: the FILTER takes the bare name, the VALUE adds `_of` (`left_of`,
  lib/strings/left; as `length` and `length_of`); arguments: the tested set, then the count. `right` and `slice`
  by the same rule are the manager's.
- A PREIMAGE filter: `left("Columbus", 2)` never holds (no 2-character member), while his `left(rx, n)` (the value,
  now `left_of(x, n)`) is an IMAGE (lib/strings/left).
- S is laid into a hole as quoted's is (the pattern side of the `&`, placed), so its labels pass on by the
  list (lib/convention/argument-labels; a reading): the line "S's labels, through the call".
WHOLE `xyz` HOLDS, `abc` FAILS / SEARCHED `abxyq` `xyq`@2 / FIND-ALL `xy ab` [`xy ab`@0] (`left(/abc|xy/, 2)`)
S's labels, through the call: WHOLE `abcz` HOLDS, `abz` FAILS, `xyzz` FAILS / SEARCHED `-abcz` `abcz`@1 / FIND-ALL `abcz xyzz` [`abcz xyzz`@0] (`left(/(?<a>ab)c|xy/, 3) & (left.a: "ab")`)

## Counting   [lib/counting]

### some   [lib/counting/some]   ruled 2026-12-01
`some(@d, S)` holds when at least one setting in the array of d is in S; on an empty array it is false (a reading).
needs: core/model/table core/conditions/form core/labels/labels-vs-captures/array-vs-passes
see: core/model/table/group-truth lib/counting/every lib/assert/assert
module: pcrec
defined: language (`some(@d, S) := at_least(@d, S, 1)`)
- His words: "array-argument: yes including every". A group question takes the array `@d` and a set, never a
  condition: a condition reads the label the same everywhere (`(d: S)` is the label, `@d` the array); a condition
  as the argument is a compile error naming the array form (the manager's reading (a)).
- One array per call; `@` marks a label path too (`some(@r.a, "7")`); the set is any set, a complement `~S` included.
- The array is every setting of the name, in order, the one outside the loop included
  (core/labels/labels-vs-captures/array-vs-passes), those visible in the definition the question is written in, a
  bound piece's own (array-in-piece); "false on an empty array" is a reading of that ruling.
- `0` has no settings, so `some(@0, …)` is a compile error (core/conditions/match-so-far).
- `some` is the one spelling of "at least one". A question over every SETTING is `every` (lib/counting/every);
  every PASS is written with the condition inside the loop, on the item (core/conditions/in-sequence).
- Two arrays are two calls (core/conditions/form/record-in-some). "Same item" is the on-item label, then
  `some(@ok, anything)`.
- "None" is `!some(@d, S)`, its one spelling (core/model/table/group-truth).
- The counting family, `some`, `every`, `count`, `exactly`, `at_least`, `at_most`, lives in the standard module
  `pcrec` (his ruling: `{*} := pcrec` at the top of a program gives them bare).
- It is not `assert.nonempty`: an assertion asks whether a SET has a string, at compile time (lib/assert/assert).
- Over a label reference, `some(@n, S)` reads the caller's label `n` names as any label (argument-kinds line 8: "In
  a body, `$n` and `@n` read a reference parameter as they read any label."; core/operators/bindings/reference).
- Through a part used alone the array form is a compile error, a gate never skipped, array or not (array-gate):
  `[n = (P .. Q)] & some(@n.d, <5)` (core/labels/rule/one-path).
WHOLE `1,7,` HOLDS, `1,2,` FAILS / SEARCHED `1,2, 7,` `7,`@5 / FIND-ALL `7,1, 2, 3,7,` [`7,1,`@0, `3,7,`@8] (`/(?:(?<d>\d),)+/ & some(@d, "7")`)

### count   [lib/counting/count]   ruled 2026-12-01
`count(@d, S)` is the number of settings of d in S, `count(@d)` of all settings: a canonical numeral for the comparisons; refused only over the budget, naming `exactly`.
needs: lib/counting/some core/values/comparisons
module: pcrec
defined: native (a count over a name's array of settings; no expression of the language counts them)
- It counts SETTINGS (core/labels/labels-vs-captures/array-vs-passes), those visible where it is written, a bound
  piece's own (array-in-piece): zero on an empty array (readings). `count(@d)` counts every setting (his
  ruling, array-argument), `count(@d, anything)` alike (the manager's reading).
- A count is a numeral string, so every filter applies to it (an even count: `/\d*[02468]/` on it); it is a value
  written in place, left of `:` (core/conditions/form/value-left): `(count(@d, "7"): 2)`. Bound alone
  (`n := count(@d, "7")`) it is a compile error at the binding (core/holes/bare-condition/bound-condition).
- No positional rule forbids it; where it would cost more states than the budget allows, the compiler refuses it
  and names the `exactly` / `at_least` / `at_most` form; below the budget those may be recommended as the way to
  reduce states.
- A later optimisation may turn `count` into those forms where the answers provably do not change.
- Through a part used alone, `count(@n.d)` is a compile error, as `some`'s (array-gate; core/labels/rule/one-path).
Every setting counted: WHOLE `1,2,` HOLDS, `1,,2,` HOLDS, `1,` FAILS / SEARCHED `1, 1,2,` `1,2,`@3 / FIND-ALL `1,2, 3, 4,,5,` [`1,2,`@0, `4,,5,`@8] (`/(?:(?<d>\d)?,)+/ & (count(@d): 2)`)
WHOLE `7,1,7,` HOLDS, `7,1,` FAILS / SEARCHED `7,7,7,` `7,7,`@0 / FIND-ALL `7,7,7, 1,7,7,` [`7,7,`@0, `1,7,7,`@7] (`/(?:(?<d>\d),)+/ & (count(@d, "7"): 2)`)

### exactly, at_least, at_most   [lib/counting/exactly]   ruled 2026-12-01
`exactly(@d, S, n)`, `at_least(@d, S, n)` and `at_most(@d, S, n)` hold when the number of settings of d in S is exactly, at least or at most n.
needs: core/labels/labels-vs-captures/array-vs-passes
module: pcrec
defined: native (a count over a name's array of settings, a capped counter; no expression of the language counts them)
- Its states: a capped counter (n + 2 states) multiplied in.
- `@d, S` is the array and a set (`exactly(@d, "7", 2)`, his ruling), judged on each setting visible where
  it is written, a bound piece's own (core/labels/labels-vs-captures/array-vs-passes, array-in-piece); n is a
  constant or a caller parameter. The argument order is the naming rule's: the thing acted on (the array), then the
  tested set, then the count.
- These are FILTERS (counts of matches), not count values; `count(@d, S)`, a canonical numeral, is the other form
  (lib/counting/count). Each member answers as its `count` comparison (`exactly(@d, S, 2)` as
  `(count(@d, S): 2)`, run); it stays native for its states, so it is not refused where `count` is over the budget.
- They live in the standard module `pcrec` with `some`, `every` and `count` (one family); there is no `none`:
  "none" is `!some(@d, S)` (lib/counting/some).
Exactly two: WHOLE `7,1,7,` HOLDS, `7,1,` FAILS, `7,7,7,` FAILS / SEARCHED `7,7,7,` `7,7,`@0 / FIND-ALL `7,7,7, 1,7,7,` [`7,7,`@0, `1,7,7,`@7] (`/(?:(?<d>\d),)+/ & exactly(@d, "7", 2)`)
None: WHOLE `1,2,` HOLDS, `7,1,` FAILS / SEARCHED `7, 1,2,` `1,2,`@3 / FIND-ALL `7,1, 2, 3,` [`1,`@2, `2,`@5, `3,`@8] (`/(?:(?<d>\d),)+/ & !some(@d, "7")`)

### every   [lib/counting/every]   ruled 2026-12-01
`every(@d, S)` holds when every setting of d is in S: `!some(@d, ~S)`, true on an empty array.
needs: lib/counting/some lib/counting/exactly
see: core/model/table/group-truth core/conditions/in-sequence
module: pcrec
defined: language (`every(@d, S) := !some(@d, ~S)`)
- His words: "array-argument: yes including every".
- It reads SETTINGS: a pass that sets nothing is not judged, so where the label is optional it is not the item
  form, the condition written inside the loop (the lines "Every setting" and "The item form"); a loop that can make
  no pass parts nothing, both true there (the two "No pass" lines).
- "Set at least once and every setting in S" is `some(@d, S) & every(@d, S)`.
- Through a part used alone, `every(@n.d, S)` is a compile error, as `some`'s (array-gate; core/labels/rule/one-path).
- With `?:` the item form answers as `every` wherever d's domain meets S (the line "The item form, `?:`"): a
  pass that sets nothing holds it. Where the domain meets S nowhere the item never holds (`pcrec.test.never`), and
  `every` still holds where no pass sets d.
Every setting: WHOLE `7,7,` HOLDS, `7,,` HOLDS, `7,1,` FAILS, `,` HOLDS / SEARCHED `1, 7,,` `,`@1 / FIND-ALL `7,, 7,1, 7,7,` [`7,,`@0, `7,`@4, `,`@7, `7,7,`@9] (`/(?:(?<d>\d)?,)+/ & every(@d, "7")`)
Set at least once: WHOLE `7,7,` HOLDS, `7,,` HOLDS, `7,1,` FAILS / SEARCHED `7,, 7,7,` `7,,`@0 / FIND-ALL `7,, 7,1, 7,7,` [`7,,`@0, `7,`@4, `7,7,`@9] (`/(?:(?<d>\d)?,)+/ & some(@d, "7") & every(@d, "7")`)
No pass, set at least once: WHOLE `x` FAILS, `7,x` HOLDS / SEARCHED `-x` FAILS / FIND-ALL `x 7,x 1,x` [`7,x`@2] (`/(?:(?<d>\d),)*x/ & some(@d, "7") & every(@d, "7")`)
No pass: WHOLE `x` HOLDS, `7,x` HOLDS, `1,x` FAILS / SEARCHED `-x` `x`@1 / FIND-ALL `x 7,x 1,x` [`x`@0, `7,x`@2, `x`@8] (`/(?:(?<d>\d),)*x/ & every(@d, "7")`)
The item form: WHOLE `7,7,` HOLDS, `7,,` FAILS, `7,1,` FAILS / SEARCHED `7,, 7,7,` `7,`@0 / FIND-ALL `7,, 7,1, 7,7,` [`7,`@0, `7,`@4, `7,7,`@9] (`/(?:(?<d>\d)?${(d: "7")},)+/`)
No pass, the item form: WHOLE `x` HOLDS, `7,x` HOLDS / SEARCHED `-x` `x`@1 / FIND-ALL `x 7,x 1,x` [`x`@0, `7,x`@2, `x`@8] (`/(?:(?<d>\d)${(d: "7")},)*x/`)
The item form, `?:`: WHOLE `7,7,` HOLDS, `7,,` HOLDS, `7,1,` FAILS, `,` HOLDS / SEARCHED `1, 7,,` `,`@1 / FIND-ALL `7,, 7,1, 7,7,` [`7,,`@0, `7,`@4, `,`@7, `7,7,`@9] (`/(?:(?<d>\d)?${(d ?: "7")},)+/`)

## Arithmetic   [lib/math]

The arithmetic calls, members of `pcrec.math` (`math` bare under `{*} := pcrec`); their meaning is core/values/arithmetic.

### math.add, math.sub, math.mul, math.mod   [lib/math/arithmetic]   ruled 2026-12-01
`math.add`, `math.sub`, `math.mul` and `math.mod` are addition, subtraction, multiplication and remainder on the decimal numerals, member by member.
needs: core/values/arithmetic
see: core/arrays/lift core/patterns/quantifiers
module: pcrec.math
defined: native (numeral arithmetic over strings, which no pattern operator writes)
- His words: "plus-quantifier-or-addition: confirm": `+ * ?` are only quantifiers; arithmetic is these calls.
- The domain, the lift over many strings, `math.mod(x, 0)` and a negative result (nothing): core/values/arithmetic.
WHOLE `12` HOLDS, `6` FAILS / SEARCHED `x12 8` `12`@1 / FIND-ALL `8 12 6` [`8`@0, `12`@2] (`/${math.mul({"2", "3"}, 4)}/` is `(?:8|12)`)

## Strings   [lib/strings]

### join   [lib/strings/join]   reading 2026-11-22
`join(a, sep := s)` is one value: the members of a finite array in their order, s between them; with no `sep`, nothing between.
needs: lib/builtin/enumerate core/holes/class
module: pcrec
defined: native (a function over an array's members; no expression of the language walks an array)
- "None of these" is written with it: `[^${join(c)}]`, c := {"x", "y"}, is `[^xy]` (several values in `[^${c}]` stay
  the alternation of the class).
- Joined parts stay reachable by their labels (`c.A`): stale beside "[ c = B(A) ] does not allow c.A"
  (core/labels/paths) unless join is ruled an exception; no printed line uses it. Ordered, fixed: `join`; ordered, repeated: `list_of`.
WHOLE `ax` FAILS, `ab` HOLDS / SEARCHED `ax ab` `ab`@3 / FIND-ALL `ax ay ab` [`ab`@6] (`/a[^${join(c)}]/`, c := {"x", "y"}, is `a[^xy]`)

### left_of   [lib/strings/left]   reading 2026-12-01
`left_of(x, n)` is the IMAGE: the first n characters of each string of x, applied to each enumerated string in enumerate's order.
needs: core/values/functions lib/builtin/enumerate
module: pcrec
defined: native (a string function; the language has no slicing)
- Built for an rx `enumerate` accepts (`left_of(/foobar|bazqux/, 2)` is `fo|ba`); on any other rx (`left_of(/\d+/, 2)`)
  it is under construction.
- Its order is enumerate's, a class ascending, nothing sorted by length: `left_of(/\d{1,2}?/, 2)` keeps
  `\d{1,2}?`'s own answers (a reading, run).
- Characters or bytes is not settled (his "(Byte ideally)").
WHOLE `fo` HOLDS, `foo` FAILS / SEARCHED `xba` `ba`@1 / FIND-ALL `fo ba` [`fo`@0, `ba`@3] (`left_of(/foobar|bazqux/, 2)` is `fo|ba`)
WHOLE `12` HOLDS / SEARCHED `x12` `1`@1 / FIND-ALL `12 3` [`1`@0, `2`@1, `3`@3] (`/${left_of(/\d{1,2}?/, 2)}/`: `\d{1,2}?` itself)

### length_of   [lib/strings/length-of]   reading 2026-12-01
`length_of(x)` is the length of each enumerated string of x, a canonical numeral: his `length($y)`, the length of the match.
needs: core/values/functions core/holes/value core/values/number-domain
module: pcrec
defined: native (a string function; the language has no length of a string as a value)
- On a read it is computed at run time.
- The naming rule: the filter takes the bare name (`length(S)`, a preimage), the value adds `_of` (this image), as
  `date.weekday_of` does.
WHOLE `abc-3` HOLDS / SEARCHED `ab-3 abc-3` `abc-3`@5 / FIND-ALL `a-1 ab-3 abcdefghij-10` [`a-1`@0, `abcdefghij-10`@9] (`/(?<y>\w+)-${length_of($y)}/`)

### text.upper_start   [lib/strings/upper-start]   under-construction 2026-12-01
`text.upper_start(x)` is his placeholder for a string function of the `left_of` kind; nothing defines what it returns.
see: lib/strings/left
module: pcrec.text
defined: ?
- It falls under the rule of single-value functions (core/values/functions) once defined.

## Assertions   [lib/assert]

Compile-time checks over sets, written as effect statements; members of `pcrec.assert` (`assert` bare under `{*} := pcrec`).

### assert.nonempty, assert.empty, assert.same   [lib/assert/assert]   ruled 2026-12-01
The `assert` module checks sets at compile time: `assert.nonempty(X)` X has a string, `assert.empty(X)` X is empty, `assert.same(A, B)` A and B are the same set.
needs: core/filters/and core/filters/complement core/operators/statements
module: pcrec.assert
defined: native (a compile-time check of a set's emptiness, not a pattern)
- Membership is `&` (`"2024" & leap` is {`2024`} or empty); inclusion is `A & ~B` empty; `same` is both
  differences empty.
- The argument is a compile-time set position: an edge assertion in it is the edge-assertion error.
- Reached through `pcrec`: `pcrec.assert.same(…)`, or `assert.same(…)` under `{*} := pcrec` (`{assert} := pcrec`
  for it alone); a failed assertion is a compile error naming it.
- It is how an author validates what an ambiguous rx means under PCRE's one reading.
- Not the group question `some(c)` (lib/counting/some): that one asks about a label's settings in a match.
- His remark after the second `hits` example: "nice. critical is the @assert macros to test that it does what was
  intended". Two gaps (a reading): no assertion form states what a search reports (which stretch, at which place),
  nor a label's value on a given subject.
modes: n/a (compile-time checks; no matching involved)

### assert.each   [lib/assert/each]   under-construction 2026-11-19
A per-entry assertion over an array, one assertion for each entry, is named and not defined; its spelling is open (the lean `assert.each(…)`).
needs: lib/assert/assert
module: pcrec.assert
defined: ?
- A bare `each(…)` would reuse the name of the structural macro `each` (lib/structural/each); hence the lean, a
  member of the assert module. Effects are calls; there is no `@` form.

## Records   [lib/records]

### file.records   [lib/records/records]   reading 2026-11-19
`file.records(t, x)` is an rx whose array has one item per compile-time match of the item rx `x` over a compile-time text `t`.
needs: lib/builtin/enumerate
module: pcrec.file
defined: native (a compile-time search over a text)
- The item rx is SEARCHED in the text (its `^`/`$` read the text);
  each item is the item rx narrowed to that one match, its labels reachable by the map interface (`r.word`).
- The names are placeholders.
modes: n/a (a compile-time tool over a file's text; it builds an array, it matches no subject)

### list_of   [lib/records/list-of]   reading 2026-11-27
`list_of(X, sep := S)` is the separated list `/(?:${[{*} = X]}${[{*} = S]})*${[{*} = X]}/`: a label on its argument reads the last item, its array every item.
needs: core/holes/pattern core/labels/one-rule lib/convention/argument-labels
module: pcrec
defined: language
- One item or more; written this way the label and the array are right at every length (one copy of X before
  the loop would leave the label unset on one item).
- Its minimum (zero items) is not stated.
- Every spot carries the list (wrapper-export; lib/convention/argument-labels): a read through the call, `list_of.h`,
  sees the item's label at two spots of one full path, the last item (same-path-last 1); a label the caller writes on the
  argument, `list_of([x = …])`, reads the last item by the label rules (`x.h`), the array every item.
WHOLE `7,3,5` HOLDS / SEARCHED `x7,3` `7,3`@1 / FIND-ALL `1,2 3` [`1,2`@0, `3`@4] (`list_of(/(?<h>\d)/, sep := ",")`)
Through the call: WHOLE `7,3,5` HOLDS, `7,5,3` FAILS / SEARCHED `x7,5 3,5` `7,5`@1 / FIND-ALL `1,5 3 5` [`1,5`@0, `5`@6] (`list_of(/(?<h>\d)/, sep := ",") & (list_of.h: "5")`): the last item

The last item, by a label on the argument: WHOLE `7,3,5` HOLDS, `7,5,3` FAILS / SEARCHED `x7,5 3,5` `7,5`@1 / FIND-ALL `1,5 3 5` [`1,5`@0, `5`@6] (`list_of([x = /(?<h>\d)/], sep := ",") & (x.h: "5")`)

### param   [lib/records/param]   reading 2026-11-19
`param(x)` is a run-time input: an rx whose string the caller fixes per match, read-only, validated against rx.
module: pcrec
defined: native (the caller supplies it at run time)
- The caller supplies it (`limit := param(/\d{1,4}/)`, `ref := param(isodate)`).
- What kind of value it is and how it is passed are not settled.
modes: n/a (a caller's input; no subject example)

### file.file_text   [lib/records/file-text]   reading 2026-11-19
`file.file_text(path, sha256 := …)` is the whole file as one compile-time string, pinned by its hash.
module: pcrec.file
defined: native (it reads a file at compile time)
- Used with `file.records` (`file.records(file.file_text("w.txt", sha256 := …), lines)`).
modes: n/a (a compile-time string; it matches no subject)

### any_order   [lib/records/any-order]   under-construction 2026-11-19
`any_order(a, sep := …)` is candidate sugar for a fixed set of parts written in any order; nothing defines it.
see: lib/records/list-of lib/strings/join
module: pcrec
defined: ?
- The family it would complete: in order and fixed, `join`; in order and repeated, `list_of`; in any order and
  fixed, today the `&` of labelled parts.

### file.file_literals   [lib/records/file-literals]   under-construction 2026-11-19
`file.file_literals(p)` is library sugar over `file.records` with a NAMED item rx, no hidden default; its body is not written.
needs: lib/records/records lib/records/file-text
module: pcrec.file
defined: ?
- Its use in the record: `file_literals("w.txt")[~starts_with("#") & length(<=20)]`, an array filtered by indexing: a third meaning of `[ ]` beside a position or a name (core/modules/map/access), unruled; its spelling settles with the body.

## The rx parts   [lib/rx]

### Character parts: rx.digit, rx.digits, rx.letter, rx.any_of, rx.range, rx.none_of, ...   [lib/rx/classes]   reading 2026-11-19
The `pcrec.rx` module's singular character parts are one-line bodies over literals and holes; its plurals are one-line bodies over `rx.repeat`.
needs: core/patterns/literals core/holes/class core/holes/range-end
see: lib/rx/repeat
module: pcrec.rx
defined: language
- `rx.digit := /\d/`; `rx.word_char`, `rx.space`, `rx.any`, `rx.any_but_newline` are `\w`, `\s`, `(?s:.)`, `.`.
- `rx.letter`: `[[:alpha:]]`, following the program's UCP setting (PCRE's Unicode-property mode for classes) as a literal does.
- `rx.range(a, b) := /[${a}-${b}]/` (range ends are a typed position); `rx.none_of(S)` is `rx.any & ~S`, S under a
  complement passing no labels on (lib/convention/argument-labels).
- `rx.any_of` over an array is the array itself; over a string it needs a split into characters, not in the language.
- The plurals: `rx.digits := rx.repeat(rx.digit, min := 1, max := _)` is `\d+` (0 / 0 / 0 of 63 texts differ).
- The names are placeholders.
WHOLE `123` HOLDS, `12a` FAILS / SEARCHED `ab12` `12`@2 / FIND-ALL `1 23` [`1`@0, `23`@2] (`rx.digits` is `(?:(?:\d)){1,}`)

### rx.repeat   [lib/rx/repeat]   ruled 2026-11-23
One `repeat` construct does all counting, one head: `repeat(x, min := _, max := min) := /(?:${[{*} = x]}){${min},${max}}/`; one count is exact, `_` leaves a bound out.
needs: core/patterns/quantifiers core/patterns/quantifiers/braces core/holes/count core/arrays/lift core/operators/bindings/call-forms core/operators/bindings/unspecified
module: pcrec.rx
defined: language
- His words: "repeat-head: agree with your lean" (head (i), as put to him: `repeat(x, min := _, max := min)`).
- One head (core/operators/bindings/call-forms): one count is EXACT, 0 included (`repeat(x, 3)` is `{3,3}`,
  `repeat(x, 0)` is `{0,0}`); `repeat(x)` is `{0,}`; a written `_` leaves that bound out, by meaning
  (core/holes/count): `repeat(x, 3, _)` is 3 or more, `repeat(x, _, 5)` is 0 up to 5 (his words: "repeat(X, _, 5)
  is 0 up to 5"). Unset takes the default, `_` does not: `max` unset is `min`, `max = _` is no maximum.
- At least one is `rx.repeat(x, min := 1, max := _)`, or `rx.repeat(x, 1, _)`.
- The spot carries the list (lib/convention/argument-labels).
- A head choosing its default by a test (his sketch, a conditional default for `max`) is not taken:
  parked/ideas/compile-time-conditional.
- Several values make the count hole's copies: one copy per combination, first hole slowest (the lift's loop:
  core/arrays/lift), an illegal copy (min above max) removed; one array mentioned twice is independent per mention (`rx.repeat(rx.digit, n, math.add(n, 1))`).
  `max` unset names min's VALUE in each copy (the manager's reading, core/operators/bindings/call-forms): one
  array count is exact per member, `rx.repeat(rx.digit, n)`, n := {2, 4}, is `(?|\d{2,2}|\d{4,4})`.
- An item's label passes on through the looped spot: a condition after the call reads the last item, a group
  question every item, through a label on the call (`[r = rx.repeat(/(?<a>\d)/, min := 1, max := _)]`, `r.a`); a part
  label written on the argument (`rx.repeat([a = rx.digit], min := 1, max := _)`, then `a`) is the caller's own, read bare
  (core/labels/export/arguments; the line below). A condition inside the item is judged for every item.
No count: WHOLE `` HOLDS, `12` HOLDS, `123` HOLDS, `123456` HOLDS / SEARCHED `x1234567` ``@0 / FIND-ALL `1234567 12` [`1234567`@0, ``@7, `12`@8, ``@10] (`rx.repeat(rx.digit)`)
One count, exact: WHOLE `` FAILS, `12` FAILS, `123` HOLDS, `123456` FAILS / SEARCHED `x1234567` `123`@1 / FIND-ALL `1234567 12` [`123`@0, `456`@3] (`rx.repeat(rx.digit, 3)`)
No maximum: WHOLE `` FAILS, `12` FAILS, `123` HOLDS, `123456` HOLDS / SEARCHED `x1234567` `1234567`@1 / FIND-ALL `1234567 12` [`1234567`@0] (`rx.repeat(rx.digit, 3, _)`)
No minimum: WHOLE `` HOLDS, `12` HOLDS, `123` HOLDS, `123456` FAILS / SEARCHED `x1234567` ``@0 / FIND-ALL `1234567 12` [`12345`@0, `67`@5, ``@7, `12`@8, ``@10] (`rx.repeat(rx.digit, _, 5)`)
A range: WHOLE `` FAILS, `12` HOLDS, `123` HOLDS, `123456` FAILS / SEARCHED `x1234567` `12345`@1 / FIND-ALL `1234567 12` [`12345`@0, `67`@5, `12`@8] (`rx.repeat(rx.digit, 2, 5)`)
A written 0, exact: WHOLE `` HOLDS, `12` FAILS, `123` FAILS, `123456` FAILS / SEARCHED `x1234567` ``@0 / FIND-ALL `1234567 12` [``@0, ``@1, ``@2, ``@3, ``@4, ``@5, ``@6, ``@7, ``@8, ``@9, ``@10] (`rx.repeat(rx.digit, 0)`)
The last item, through a label on the call: WHOLE `73` HOLDS, `37` FAILS / SEARCHED `x37 73` `3`@1 / FIND-ALL `73 37 13` [`73`@0, `3`@3, `13`@6] (`[r = rx.repeat(/(?<a>\d)/, min := 1, max := _)] & (r.a: "3")`)
A label written on the argument: WHOLE `3` HOLDS (a = `3`), `73` HOLDS (a = `3`), `37` FAILS / SEARCHED `7 3` `3`@2 / FIND-ALL `37 73 4` [`3`@0, `73`@3, `4`@6] (`rx.repeat([a = rx.digit], min := 1, max := _) & (a: <5)`)
Every item, a group question: WHOLE `73` HOLDS, `33` FAILS / SEARCHED `x33 73` `73`@4 / FIND-ALL `73 33 17` [`73`@0, `17`@6] (`[r = rx.repeat(/(?<a>\d)/, min := 1, max := _)] & some(@r.a, "7")`)
- Plurals are one-line definitions over it: `digits := rx.repeat(rx.digit, min := 1, max := _)` is `\d+`.
- The brace count `x{a,b}` is the same construct written as a postfix operator (core/patterns/quantifiers/braces);
  `rx.repeat` stays its named form (his ruling, brace-counts line 5); the lazy and possessive counts are the braces'.
WHOLE `123` HOLDS, `1` FAILS / SEARCHED `12345` `12`@0 / FIND-ALL `12345 6` [`12`@0, `34`@2] (`rx.repeat(rx.digit, min := n, max := n)`, n := {2, 4}, is `(?|\d{2,2}|\d{2,4}|\d{4,4})`: the copy (4,2) removed)

## Structural   [lib/structural]

The compile-time tools over spelled arrays and the macro that names a capture.

### capture   [lib/structural/capture]   ruled 2026-11-23
`capture("name")` on the set side of an entry asks for the label on its left as the caller's capture `name`; `p & capture("name")` captures the stretch.
needs: core/conditions/form core/conditions/form/optional-entry core/labels/export
see: lib/structural/capture/add-on core/filters/negation/effects core/conditions/match-so-far core/labels/export/capture-export
module: pcrec
defined: ?
- His words: "optional-label: yes." answered the statement that the request's shape is `(h: capture("h"))`, the
  label required, `(h?: capture("h"))` (written `(h ?: …)` here, his later lean), if present, and
  `p & capture("name")`, the stretch; the shape was his
  proposal: "would it be better to isodate & (isodate.year: capture("year"))".
- A capture is made only where the program asks for one (core/labels/export/capture-export); a named group in a
  part makes none.
- Read as a set, `capture("name")` is `anything` with a request: as an entry it requires the label, so it filters
  (the line "Requires the label"); with `?:` it never rejects (the line "If present"),
  except on a label no match can set, which has no value (core/conditions/form/optional-entry).
- The label is named where conditions name labels, by its path (`isodate.year`): no label parameter of the
  reference kind (core/operators/bindings/label-kinds).
- The caller's name is the argument (capture-name: the last step with an optional rename; the rename is now always
  written; whether a request with no name gives the last step is not stated).
- Requested twice: the last placement (core/labels/flow); across `&` a compile error
  (core/labels/export/caller-ambiguous).
- After a loop the caller gets the label (array-capture), as a plain read gives it: the last pass's own value,
  unset where that pass set nothing (the manager's answer); every pass is the array request (lib/structural/capture/add-on).
- On `0` only where `0` is complete, `p & capture("name")` or a hole written last (the manager's reading (a) of
  zero-open); on an open `0` a compile error for now (core/conditions/match-so-far). Under `!` or `~`:
  core/filters/negation/effects.
- A one-literal program (a program that is exactly one literal) returns PCRE's own captures; any request makes the
  requested name follow the label rules, so a request after a loop gives the label (a reading; the line "After a loop").
- Inside a set built with `|` or `&` (right of `:`): a compile error (his ruling, capture-in-set); with a value
  left of `:` or inside a group question: a compile error for now (the manager's conservative readings);
  lib/structural/capture/in-set.
Requires the label: WHOLE `x` FAILS, `3x` HOLDS (h = `3`) / SEARCHED `x 3x` `3x`@2 / FIND-ALL `x 3x x` [`3x`@2] (`/(?<h>\d)?x/ & (h: capture("h"))`)
If present: WHOLE `x` HOLDS (h unset), `3x` HOLDS (h = `3`) / SEARCHED `x 3x` `x`@0 / FIND-ALL `x 3x x` [`x`@0, `3x`@2, `x`@5] (`/(?<h>\d)?x/ & (h ?: capture("h"))`)
The stretch: WHOLE `12` HOLDS, `x` FAILS / SEARCHED `x12` `12`@1 / FIND-ALL `1 22` [`1`@0, `22`@2] (`/\d+/ & capture("n")`)
Requested twice, the last mention: WHOLE `7,5` HOLDS (d = `5`), `7` FAILS / SEARCHED `x7,5 1,2` `7,5`@1 / FIND-ALL `7,5 1,2` [`7,5`@0, `1,2`@4] (`A .. "," .. A`, A := `[d = /\d+/] & (d: capture("d"))`)
Through the label's path: WHOLE `2025-01-02` HOLDS (year = `2025`) / SEARCHED `x 2025-01-02` `2025-01-02`@2 / FIND-ALL `2025-01-02 1999-12-31` [`2025-01-02`@0, `1999-12-31`@11] (`isodate & (isodate.year: capture("year"))`, isodate := `[year = /\d{4}/] .. "-" .. [month = /\d\d/] .. "-" .. [day = /\d\d/]`)
A request on an open `0`: modes: a compile error (`/\d${($0: capture("n"))}x/`: pattern text follows the hole, so `0` is open there; for now).
A request on `0` written last: WHOLE `12` HOLDS, `x` FAILS / SEARCHED `a12` `12`@1 / FIND-ALL `1 22` [`1`@0, `22`@2] (`/\d+${($0: capture("n"))}/`)
After a loop: WHOLE `3;;` HOLDS (h unset), `3;` HOLDS (h = `3`), `3;4;` HOLDS (h = `4`) / SEARCHED `3;; 3;` `3;;`@0 / FIND-ALL `3; ;` [`3;`@0, `;`@3] (`/(?:(?<h>\d)?;)+/ & (h ?: capture("h"))`)

### A capture request inside a set   [lib/structural/capture/in-set]   ruled 2026-11-23
A capture request inside a set built with `|` or `&` (right of `:`) is a compile error; with a value left of `:` and inside a group question it is a compile error too, for now.
needs: lib/structural/capture
see: core/filters/negation/effects core/conditions/form/optional-edges parked/ideas/effect-form
module: pcrec
defined: ?
- His words: "capture-in-set: error."
- The two other cases, a value left of `:` and inside a group question: compile errors for now (the manager's
  conservative readings; core/principles/conservative-first).
- His discussion on the same answer (the conditions' shared operators, an effect written as a set) is a parked
  idea: parked/ideas/effect-form.
Inside a union: modes: a compile error (`/(?<h>\d)?x/ & (h: "3" | capture("h"))`: his ruling).
Inside an intersection: modes: a compile error (`/(?<h>\d)?x/ & (h: <5 & capture("h"))`: his ruling).
The plain request: WHOLE `3x` HOLDS, `5x` HOLDS, `x` FAILS / SEARCHED `5x 3x` `5x`@0 / FIND-ALL `3x 5x x` [`3x`@0, `5x`@3] (`/(?<h>\d)?x/ & (h: capture("h"))`)

### Making a label a capture   [lib/structural/capture/add-on]   under-construction 2026-11-23
A label is made the caller's capture after the fact by the request (lib/structural/capture); the request for every setting of a looped label, the array request, is ruled and unbuilt.
needs: lib/structural/capture core/labels/export
module: pcrec
defined: ?
- His requirement, "an add on component that converted a label into a capture is needed", is met by the request:
  after the fact, `[d = digits] & (d: capture("d"))`; as a wrapper, `digits & capture("d")`: his two methods are one
  form (a reading).
- His reason: "isodate and all the other libraries don't want to presume everyone is interested in every label
  being a capture."
- The array request: "array-capture: yes ... unbuilt as you say" (`capture(@x)` as put to him); under the request's
  shape its spelling is not stated (a placeholder, `(@x.year ?: capture("years"))`, marked: as
  written it is no legal entry, an array read being no single value left of `:` (core/conditions/form/value-left)
  and a group question taking no entry). It is a client of the plan's
  array-capture rows; their "no unbounded" meets the unbounded array of a `+` loop: a point for the build.
- The request names its label by the visibility rules, so a `_` label cannot be captured outside its binding (a
  reading); a `_` label "cannot become exported captures".
- How a provided body declares a capture ("unless they are so declared": helper-captures, lib/search/occurrences)
  is not stated (a reading: by writing the request in its body).

### each, each_group, where, where_group   [lib/structural/each]   reading 2026-11-19
`each(f, A)` applies a macro or filter f to every entry of a spelled array A, keeping labels and order; several arrays zip by position.
needs: lib/builtin/enumerate core/operators/bindings
module: pcrec
defined: native (compile-time tools over spelled arrays; no expression of the language walks an array)
- They work over spelled arrays, never over a loop's passes.
- f is a macro whose parameters the entries fill, or a filter passed as a section (`each((& isodate), dates)`).
- `where(p, X)` selects the entries of a spelled array X by a compile-time structural property p, the selecting
  twin of `each` (not a filter role); `where_group(p, X)` does the same over the map interface.
- `each_group` zips by label; `where`, `where_group` and `each_group` return an rx (an array in group order).
- An ordinal is passed by name (`ordinal := "i"`, starting at `start := 1`, the default).
modes: n/a (compile-time tools that build an rx from arrays)

### sort, unique   [lib/structural/sort]   under-construction 2026-12-01
`sort(X, by := key, order := …)` reorders an array's alternatives by a key (`sort(alts, by := "length", order := "desc")`); `unique` keeps each entry's first occurrence.
needs: core/patterns/alternation core/values/reads
module: pcrec
defined: ?
- Alternation order is PCRE's priority (`ab|abc` against `abc|ab` on `abcd`), so reordering changes which match is
  reported: a sort is a meaning, never a speed-up (priority-preserving tries need none).
- The owner's idea, not defined: "Perhaps then we need a lengthSorted() transform." (a length order for a lift's
  results, which the nested loop does not give: core/arrays/class-order); the same thing under another
  placeholder name (a reading).
- The owner on a lift's order: "Only solution is sorting output when needed." No built-in length order exists;
  the user sorts (core/arrays/class-order).
- The owner's request: "Need a terser sort function for common use."; "a shorthand for sorting by longest so all
  those options don't have to be written out." The placeholder name (the manager's): `longest_first(X)`, to be
  `sort(X, by := "length", order := "desc")` once `sort` is defined.
- One name per operation: `sort` and `unique` each have two forms by the argument: a pattern array at compile time
  (reordering alternatives, a priority change) and a label's array `@x` at match time (every setting of the name);
  `@` at the call shows the array (his "each operation in a compile-time and a run-time form").
- The array is its own type: comparing it with one value is not a silent choice of some or every.
- A pattern given where an array is expected is the array of its TOP-LEVEL alternatives (index-by-kind, his "via its
  top level alterations"): `sort(/a|ab/, by := "length", order := "desc") :: "c"`; `/(?:a|ab)/` and `/x(?:a|ab)/`
  are arrays of one; reordering rx-text alternatives renumbers their numbered groups, so a sort over rx text reads
  its labels by name only (the manager's readings, run).

## JSON   [lib/json]

The `pcrec.json` module's members (`json` bare under `{*} := pcrec`), as the draft's JSONL example uses them.

### json.row, json.string   [lib/json/members]   under-construction 2026-11-23
The `json` module provides `json.row(->l, key, filter)` and `json.string`, the rx of a JSON string literal read as its raw text; neither body is ruled.
see: core/operators/bindings/label-forward core/operators/bindings/label-in-argument core/labels/export/arguments
module: pcrec.json
defined: ?
- The record example's use, written before the label argument: `json.row("msg", json.string & contains("timeout"))`;
  with the one head, `json.row(->_, "msg", json.string & contains("timeout"))`; rows joined by `&` in any key order.
- `json.string` reads the RAW literal (escapes not decoded); the decoding filter was cut (lib/modifiers/quoted).
- A sketch with the label on the data (the manager's, run; module prefixes left out): `string(->l) :=
  /"(?<:${l}>(?:[^"\\]|\\.)*)"/`, `number(->l)` and `literal(->l)` alike, `value(->l) := string(->l) | number(->l) |
  literal(->l)`, the label forwarded (label-forward); `row(->l, k, f := anything) := /\{(?:${member_any},)*${ws}"${k}"
  ${ws}:${ws}${value(->l) & (l: f)}${ws}(?:,${member_any})*\}/`, a member any member, `->_` its labels.
- The label is set to the unquoted text, so the string `"3"` and the number `3` read alike (his string-label words:
  "the row() label arg would be set to the unquoted portion of the string").
- A filter inside the argument and a test on the label agree in every mode (the line "A filter inside the argument";
  a reading, run). The sketch's `row` reads its label (`& (l: f)`) by its own name, so a caller may also decline it,
  `row(->_, "msg", …)`: the body reads `l` declined or not (core/operators/bindings/label-omitted).
- Several rows joined by `&` read at the line: an ordinary entry over their labels; several keys in one row: the last
  fitting member in the object's order (the lines below; readings, run).
A filter inside the argument: WHOLE `{"msg":"db timeout"}` HOLDS, `{"msg":"ok"}` FAILS, `{"msg":"timeout a","msg":"ok"}` HOLDS / SEARCHED `{"msg":"ok"} {"msg":"db timeout"}` `{"msg":"db timeout"}`@13 / FIND-ALL `{"msg":"ok"} {"msg":"db timeout"} {"msg":"timeout"}` [`{"msg":"db timeout"}`@13, `{"msg":"timeout"}`@34] (`row(->m, "msg", contains("timeout"))`, the sketch above; `row(->m, "msg") & (m: contains("timeout"))` the same answers)
The label on the data: WHOLE `{"v":"ok"}` HOLDS, `{"v":3}` HOLDS, `{"v":7}` FAILS, `{"v":"no"}` FAILS, `{"v":true}` FAILS, `{"v":"3"}` HOLDS / SEARCHED `{"v":7} {"v":"ok"} {"v":3}` `{"v":"ok"}`@8 / FIND-ALL `{"v":"ok"} {"v":7} {"v":3} {"v":"no"} {"v":"3"}` [`{"v":"ok"}`@0, `{"v":3}`@19, `{"v":"3"}`@38] (`row(->v, "v") & (v: "ok" | <5)`, the sketch above)
A filter over two rows at the line: WHOLE `{"lo":3,"hi":7}` HOLDS, `{"hi":7,"lo":3}` HOLDS, `{"lo":7,"hi":3}` FAILS, `{"lo":3}` FAILS, `{"lo":"3","hi":"7"}` HOLDS, `{"lo":3,"x":true,"hi":7}` HOLDS / SEARCHED `{"lo":7,"hi":3} {"hi":9,"lo":8}` `{"hi":9,"lo":8}`@16 / FIND-ALL `{"lo":3,"hi":7} {"lo":7,"hi":3} {"lo":3} {"hi":2,"lo":1}` [`{"lo":3,"hi":7}`@0, `{"hi":2,"lo":1}`@41] (`row(->lo, "lo") & row(->hi, "hi") & (lo: <$hi)`, the sketch above)
Several keys: WHOLE `{"a":3}` HOLDS (x = `3`), `{"b":3}` HOLDS (x = `3`), `{"a":7,"b":3}` HOLDS (x = `3`), `{"a":3,"b":7}` HOLDS (x = `3`), `{"a":7,"b":8}` FAILS, `{"c":3}` FAILS / SEARCHED `{"a":7,"b":8} {"a":3,"b":7}` `{"a":3,"b":7}`@14 / FIND-ALL `{"a":3} {"c":1} {"a":7,"b":8} {"b":4,"a":9}` [`{"a":3}`@0, `{"b":4,"a":9}`@30] (`row(->x, "a" | "b") & (x: <5)`, the sketch above)

## Names the worked examples call   [lib/planned]

### date.days, date.weekday_of, date.days_in, text.luhn   [lib/planned/standard]   under-construction 2026-11-22
`date.days`, `date.weekday_of`, `date.days_in` and `text.luhn` are called by the worked examples and defined nowhere: planned content of the standard library.
see: core/modules/standard-library
module: pcrec.date
defined: ?
- The uses: `d := math.sub(days($b), days($a))`, `wd := weekday_of($rest.year, $rest.month, $rest.day)`,
  `dim := days_in($year, $month)` (computed labels), `card := /\d{4}( ?\d{4}){3}/ & luhn & starts_with("4")`.
- The three computed uses are quoted from the frozen draft's worked examples, kept as found: written before
  bound-condition (2026-11-22), which refuses a computed value bound alone; restated when the standard library is
  designed.
- A REGULAR TWIN (an automaton form beside a callout) is the lean for `text.luhn`, `date.weekday_of` and `date.days_in`.
- Homes (his ruling pcrec-first-level): `days`, `weekday_of`, `days_in` in the family `date` (the module line);
  `luhn` in the family `text`.
