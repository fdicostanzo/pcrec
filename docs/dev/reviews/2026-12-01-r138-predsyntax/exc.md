# CRITIC EXC: predsyntax (r138)

## Findings

### EXC-1  "No alphabetic operators ... without exception" is stated, and the sequence operator is the word `SEQ`
- kind: except-rule
- spellings: core.md:2759 [core/operators/bindings] (ruled 2026-11-22): "No alphabetic operators or statement keywords: a word is always a NAME (a function, a label, a binding), without exception (the negation is `!`, core/filters/negation)." Against core.md:308 [core/patterns/sequence] (ruled 2026-11-17): "`A SEQ B` is regex concatenation"; core.md:3429 [core/spellings/placeholders] "the SEQUENCE operator (`SEQ`; his `€`, `¥`, `.`)". Also `else = C` in `when(A, B, else = C)` (lib/control/when, library.md:358) reads as a keyword argument.
- origin: the no-alphabetic-operators rule comes from the owner's 2026-11-14 rulings on a lane report (core_details.md:4199, listed as a rejected candidate: "alphabetic operators and statement keywords (`with`, `check`, `in`, `as`) -- by owner ruling"). `SEQ` is the manager's placeholder for the owner's `€`/`¥`/`.` (placeholder table, ruled 2026-11-22, D193 add. 4).
- principled or accidental: accidental. The placeholder breaks the rule today; the doc says "without exception" and has one. No stated reason for SEQ being a word.
- simplest general rule: the sequence mark is a symbol (the owner's own candidates are all symbols), or the rule sentence says "except the placeholder SEQ until spelled". Moves: `SEQ` (about every program printed in core.md), nothing else.
- status: CONFIRMED
- severity: doc
- owner question? yes **sequence-mark** (already a placeholder row; this finding adds that it contradicts the ruled no-keywords sentence)

### EXC-2  `=` next to a name: five meanings by position (prefix `=x` in a call, in a head, in a binding list, in an export list, in a part label; postfix `x=` in head and at call)
- kind: one-spelling-two-meanings (the per-mark rule is the MARK lens's; filed here because the documents say "decided by where it stands")
- spellings: core.md:3193 [core/modules/call-shorthand] (ruled): "In a macro call `f(=x)` is `f(x = x)`"; core.md:2756-2757 [core/operators/bindings]: "`a=` in a head marks a symbol ..., `=date` and `=(=year)` a label reference" (so `=date` in a HEAD is a reference, not the shorthand); core.md:3180 [core/modules/binding-list] (ruled): "`(l = left, =right) := X` ... `=left` is `left = left`"; core.md:3185: "One form, two targets, decided by where it stands (a reading): left of `:=` it defines BINDING names ...; left of `=` inside a part label it defines LABEL names"; core.md:3451 [core/spellings/placeholders] lists `[=year]` read as `[year = year]`, `(=)`, `(=h)` export list; core.md:2723 [core/operators/precedence] `x=` postfix on ONE name, `=date` prefix.
- origin: shorthand `f(=x)` and binding list: owner rulings 2026-11-19 (record titles per the pieces: call-shorthand, binding-list); the head reference `=date`: "param-reference: yes all four" (core.md:2656); symbol `x=`: owner's `A(a=)`; export list `(=year)`: his `[(=year) = isodate]`. The "decided by where it stands" sentence is "a reading".
- principled or accidental: partly. Each is ruled, but no sentence states one rule for a leading `=`; the one stated reason is that the call/head/list forms share "the same degenerate form" (core.md:3193). The head/call split (`=date` reference in the head, `f(=x)` shorthand at the call) is not given a reason.
- simplest general rule: one meaning for prefix `=n` = "the name n, taken from where it is" (`n = n`), with a head's `=date` read as the reference because a head declares; or two distinct marks.
- status: CONFIRMED
- severity: design
- owner question? yes **leading-equals**

### EXC-3  The label set `x = E` has two legal places, `[ ]` and "directly in `${ }`", and every printed program uses the bracket
- kind: position-legality / two-spellings-one-meaning
- spellings: core.md:2720 [core/operators/precedence] (status reading): "the label set `x = E` | inside `[ ]` or directly in `${ }` only | the manager's syntax reading"; core.md:1632 [core/conditions/form]: "`P & x: S` and `[x: S]` are errors". 150 `${[` occurrences in core.md, 0 of `${x = E}` in core.md or library.md.
- origin: manager's syntax reading (precedence piece status reading); no record entry found for the unbracketed `${x = E}` form.
- principled or accidental: accidental or unused; no reason stated for a second spelling.
- simplest general rule: the label set is always `[x = E]`; drop "or directly in `${ }`".
- status: SUSPECTED (confirm: grep core_details.md/COND-FAMILY.md for an owner line that wanted `${x = E}`; none found in the documents)
- severity: design
- owner question? no (manager's own reading; fix by dropping)

### EXC-4  `{` has three roles split by adjacency: count after an operand, map literal when beginning an operand, and the `${` hole opener
- kind: one-spelling-two-meanings (delimiter)
- spellings: core.md:2736 [core/operators/precedence]: "A `{` directly after an operand is a brace count; a `{` that begins an operand is a map literal"; core.md:360 [core/patterns/quantifiers/braces]: "a `{` standing directly after an operand is a count, white space inside the braces is layout (readings)"; core.md:3436 [core/spellings/placeholders]: the MAP literal `{a = A}`.
- origin: braces: owner ruling 2026-11-25 ("this is pcre so I should try to stay familiar"); map literal `{a = A}`: placeholder (core/modules/map); the disambiguation is "readings".
- principled or accidental: the count is PCRE-familiar (principled); the map literal choosing `{` collides with it and is resolved by a position reading, not a stated reason. "directly after" is not defined for white space between operand and `{`.
- simplest general rule: give the map literal a different opener, or state that `{` after any white space is a map.
- status: CONFIRMED (the sentence); SUSPECTED for `x {2}` (not stated which it is)
- severity: design
- owner question? yes **map-brace**

### EXC-5  A bare name means a label left of `:` and a binding right of it
- kind: one-spelling-two-meanings (by position)
- spellings: core.md:1626 [core/conditions/form] (ruled): "Left of `:` a bare name, a number or a label path is a label; on the value side a bare name is a binding and a label is read `$x`."; also "Inside a value left of `:`, a bare name (`((n + 1): <5)`) ... are compile errors for now" (core.md:1631).
- origin: "a reading, the manager's wording on his caveat, class AGREEMENT" (core.md:1629-1630) for the left-side bare name; `$x` is the owner's read mark.
- principled or accidental: principled in part: "`$x` and `x:` never disagree" (core.md:1657) is the stated reason both sides stay coherent; but the same bare word `h` is a label in `(h: S)` and a binding in `(x: h)`, and a bare name inside a left-hand value is refused "for now".
- simplest general rule: none needed if kept; if the owner wants one rule: a bare name is always a binding, and a label is always `$x` or `x:` only as the left entry head (already so). Document as intended.
- status: CONFIRMED
- severity: design (listed, probably kept)
- owner question? no

### EXC-6  `!`, `~`, `^` take different operands; the same wrong operator is a compile error naming the other
- kind: mark-behaves-differently / position-legality
- spellings: core.md:1990-2003 [core/filters/family] table: `!` on a consuming pattern: "a compile error naming `~`"; on a set: "a compile error naming `~`"; `~` on a condition or group question: "a compile error naming `!`"; `~^A`: "a compile error naming `!`"; `^c` is "c, zero width already (a MARKED reading)"; `^` on a set: "not stated"; `!/(?=x)/` "is `/(?!x)/` (a MARKED reading)".
- origin: owner ruling "bang-split: yes. This is clean and what I was looking for." (core.md:399); the table is "the bang-split ruling laid out"; the marked cells are readings.
- principled or accidental: principled (stated: a test is negated by `!`, a set or pattern complemented by `~`; every wrong use names the right one). Two cells are not ruled (`^c`, `^S`).
- simplest general rule: keep; rule the two unruled cells (`^c` an error naming nothing, or identity; `^S` an error).
- status: CONFIRMED
- severity: doc
- owner question? no

### EXC-7  A condition or computed value is legal "in place" and refused "bound alone"; a macro in a hole is refused "except a condition"
- kind: position-legality
- spellings: core.md:2634 [core/holes/bare-condition/bound-condition] (ruled 2026-11-22): "A condition or computed value bound alone that names a label no pattern in its binding holds is a compile error at the binding; written in place it is legal."; core.md:2668 [core/holes/bare-condition/zero-binding]: `c := (0: 5)` "a compile error ... for now; written in place, or passed as an argument, it is legal"; core.md:2767 [core/operators/bindings]: "A macro in a hole is the unapplied-macro error, except a condition: a bare condition in a hole is legal"; core.md:3329 error table "a macro in a hole (a condition excepted)"; core.md:3461 [core/spellings/condition-parentheses]: "A condition is written with its parentheses everywhere, in a hole too".
- origin: owner ruling: "the form A := (x: blah) has to be illegal. x has no references in the binding. further A := /x/ & (y: blah) is also illegal as y has no target."; "illegal meaning a compiler error" (core.md:2639-2640).
- principled or accidental: principled. Stated reason: "has no target" (every label a binding's body names has its target in that binding). The zero-binding case is "for now" (not principled).
- simplest general rule: the stated one ("a label read needs its target in its own binding"); the `0` case follows from the same rule once `0` is a target, so the "for now" could be dropped.
- status: CONFIRMED
- severity: doc
- owner question? no

### EXC-8  `?:` is the optional entry: "a special form or the general case" is open; it is refused on a joint, on a value left of `:` and in a group question "for now"
- kind: except-rule
- spellings: core.md:1686 [core/conditions/form/optional-entry]: "`?:` on a joint entry's left part and on a value left of `:` are compile errors for now"; core.md:1726 [core/conditions/form/optional-general] (open optional-label-general): "Is the optional entry a special form, or the general case of an expression left of `:`?"; core.md:1689: "`h+`, `h*` and `(a?, b)` are compile errors for now"; core.md:338: "`?` is the optional, so a conditional is spelled otherwise".
- origin: owner's lean: "then perhaps it's an alternative operator to the colon like :  ?: rather than a separate operator" (core.md:1732); "flag an item to see if this is a special form or general." (core.md:1730).
- principled or accidental: he flagged it himself; the exceptions are "for now" readings, not principled.
- simplest general rule: his own question: make `?:` the general operator at `:`'s level (precedence row 10 already says so), then the edge refusals go or are ruled.
- status: CONFIRMED
- severity: design
- owner question? yes **optional-label-general** (already open)

### EXC-9  Naming: camelCase (`startsWith`, `endsWith`, `upperStart`), snake_case (`padded_to`, `any_case`, `month_numbered`, `prefix_in`, `list_of`), dotted (`rx.digit`, `assert.some`, `occurs.exactly`, `json.row`), lower one-word (`sort`, `left`)
- kind: naming
- spellings: library.md:503 [lib/search/starts-with] `startsWith`; library.md:513 `endsWith`; library.md:696 [lib/strings/upper-start] `upperStart`; library.md:236 [lib/modifiers/padded-to] `padded_to`; library.md:268 `any_case`; library.md:567 `prefix_in`; library.md:743 `list_of`; library.md:707 `assert.some`; library.md:627 `occurs.exactly`. core.md:3274 [core/modules/naming] (ruled 2026-11-15) states a naming rule on MEANING only ("named for what it does to the FILTER ... never `unpad`, `trim` or `search`") and none on case or separator.
- origin: `startsWith`, `upperStart`, `lengthSorted` are the owner's own spellings in his examples (library_details.md:704; the sort row of the placeholder table, core.md:3434); the snake names are the manager's. No record entry rules a case convention.
- principled or accidental: accidental (no stated reason or rule). The placeholder table (core.md:3440) lists the string functions as placeholders.
- simplest general rule: one case-and-separator convention for provided names (the NAMING lens owns the inventory); this finding is that the only naming rule written (core/modules/naming) is silent on it.
- status: CONFIRMED
- severity: design
- owner question? yes **name-case**

### EXC-10  A count's bounds in braces refuse `_`, while the same construct's call form takes it
- kind: two-spellings-one-meaning
- spellings: core.md:359-360 [core/patterns/quantifiers/braces] (ruled 2026-11-25): "`x{}` and `x{,}` are compile errors ...; `_` inside the braces is a compile error for now (a reading)"; the same piece line 3: the four forms are "`repeat(x, a)`, `repeat(x, a, b)`, `repeat(x, a, _)`, `repeat(x, _, b)`" with `_` as the "not written" argument (core.md:3072 [core/operators/bindings/unspecified]); `rx.repeat` library.md:806.
- origin: braces ruled ("this is pcre"); `_` in the repeat head ruled with the call forms; the braces refusal is "a reading".
- principled or accidental: the braces keep PCRE's own text (`x{,b}`: principled boundary); the `_` refusal is "for now", no reason stated.
- simplest general rule: in braces an omitted bound IS the PCRE spelling (`{a,}`, `{,b}`); keep `_` out as is, and drop "for now": there is nothing for `_` to do there.
- status: CONFIRMED
- severity: doc
- owner question? no

## PROBED-AND-HELD

Population: the three base files, RULE sentences (not the printed `WHOLE ... HOLDS` program lines or the `modes: a compile error (...)` demonstration lines). Search strings run: except, unless, but not, only when, only if, other than, however, instead, "inside ... it means", in a hole, in an operand, in a filter, in a head, at the call, left of, never, not in, rather than, "the one ... that", the only, special, degenerate, shorthand, for now. Hits: core.md 392, library.md 55, parked.md 78. About 70 percent of core.md's and most of parked.md's hits are noise (the parked.md "modes: n/a (parked: not in the language)" line matches "not in"; core.md's ~60 `modes: a compile error (...never skipped...)` lines match "never"). Hits examined by reading (not skimming) after removing those two noise classes: core 285 of 392, library 55 of 55, parked 30 of 78 (the rest is the one noise line). Per file, SYNTAX exceptions filed: core 9 (EXC-1..8, EXC-10), library 1 (EXC-9; the case convention is in the library names), parked 0. SEMANTIC hits skipped (one line each): core ~270 (never-skipped gates, label export, scoping, flags at a hole `i` explicit vs `m s x n U` not carried (core.md:2479), `0` and number-names-a-group-only-when-unambiguous (core.md:1590), zero values in holes, OPEN case-split-by-spelling (core.md:2292, a known exception to meaning-not-spelling: one set two answers by spelling; semantic, already open), defaults unused, warnings), library ~50, parked ~48.

Held as consistent or principled (syntax):
- Text inside `/.../` keeps PCRE: lines core.md:2739 "Inside `/.../` none of this applies: rx text has PCRE's meaning, a hole `${...}` excepted" and core.md:1576 (`\k<y>` ... "unless the literal says `(?J)`"): PCRE boundary, principled (D193 add. 4). The `${` hole is the one stated exception inside rx text and is consistent (one opener).
- Strings: "any other backslash sequence is a compile error", `\x{..}` the only code form (`\x41` refused) (core.md:259, 266): differs from rx text on purpose ("a string has no pattern operators", his words); principled, not an exception.
- `^`: prefix operator `^A` (lookahead, core.md:396) vs `^` inside rx text (PCRE anchor) vs `^` in an operand meaning the stretch's ends (core.md:1876): position decides, but the rx-text one is the PCRE boundary and the operand one is the filter's own model ("Q matched against the stretch as if it were the whole text"); held (`^A` itself is the one spelling that crosses: the MARK lens owns the per-mark rule).
- Juxtaposition: "There is one sequence operator ... juxtaposition is not used" (core.md:310); `"ab" "cd"` a compile error (core.md:277); consistent with no exception found.
- Precedence-length rules "read longest first" (`x++`, `x+?`, core.md:341): PCRE tokens, principled.
- `~` on a test names `!`, and `!` on a set names `~` (EXC-6): principled, stated.
- `_` : "an argument given as `_` says the part is not written ... where there is no such form, a compile error" (core.md:3072): one rule, consistent in the pieces read; the other uses of `_` (private prefix, blank label, `_=` decline) are the MARK lens's.
- Labels: "A label is public unless its name begins with `_`" (core.md:1080) one rule; no exception sentence found in the labels hub besides "The exception (ruled): what a separately defined piece reads INSIDE itself is its own settings only" (core.md:1067): semantic scoping.

Not covered: the details files and the record (read only for origins); the second half of core.md's printed program lines; rule sentences that avoid all search strings; the post-fold record entries (RUL lens). Sentences that look like exceptions but are SEMANTIC and out of this lens: gates/never-skipped (core.md:463-875), "unless its piece says otherwise" (library.md:18), "unless pcre priority order disagrees" (library.md:70), capture-request refusals (library.md:874-892).

CRITIC COMPLETE exc
