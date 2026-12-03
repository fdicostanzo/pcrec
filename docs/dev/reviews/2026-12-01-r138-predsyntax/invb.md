# CRITIC INVB: predsyntax (r138)

## Findings


### INVB-1  Two statements make selected warnings errors: `@warn.error(sel)` and `@options.strict(sel)`
- kind: two-spellings-one-meaning
- spellings: "`@warn.off(sel)` switches off, and `@warn.error(sel)` makes errors of, the warnings whose names the selector `sel` matches" library.md:165 [lib/builtin/warn] (ruled); "`@options.strict(sel)` makes the warnings `sel` matches into errors" library.md:179 [lib/builtin/options] (ruled); both again in core.md:3373-3375 [core/diagnostics/warnings] (ruled: "`@warn.error(/.*/)` ... A STRICTNESS setting (`@options.strict(...)`) makes the selected warnings errors"). Counts in the population: `@warn.error(` 3, `@options.strict(` 3.
- origin: `@warn.error` from the record "2026-11-14 RULING -- the empty-match hazard" (COND-FAMILY.md:675, "reverse `@warn.error("*")` (a strict build)"), the manager's spelling under his ruling; `@options.strict(/no-fail/)` is his own placeholder from "2026-11-17 OWNER RULING -- polarity-rule" addendum (library_details.md:195). Both placeholders (core/spellings/placeholders rows "OPTIONS and STRICTNESS" and "the suppression form"). The overlap is KNOWN: parked.md:164 [parked/ideas/severity-table] "One table of severity by selector for the three warning controls" (parked_details.md:611 "the draft states the same fact ... in three spellings with three scope stories"); its trigger "has fired" (parked.md:169) and the table is not made.
- principled or accidental: accidental (two rulings three days apart, each adding a control; no text distinguishes what `@options.strict(sel)` does that `@warn.error(sel)` does not -- the statements are word-for-word the same fact).
- simplest general rule: one severity statement family, one spelling per severity (`@warn.off`, `@warn.error`, and the missing "on", INVB-3); `@options.strict` dropped or made the same statement. Moves: library.md:177-216 heading and statement, core.md:3373-3375, the placeholders row at core.md:3447.
- status: CONFIRMED
- severity: design
- owner question? yes, **strict-versus-warn-error**

### INVB-2  The last-placement warning (ruled) has no name, is absent from the warning table, and its message names `all(@A.h, <5)`, a name the library spells `every`
- kind: naming
- spellings: core.md:1336 [core/labels/paths/binding-prefix] (ruled) "a plain read after two or more placements of one name ... can raise a warning; it is OFF by default ... NOT ruled: how it is turned on (a spelling, under construction); ... and that its message names the array form `all(@A.h, <5)`"; core.md:1366 [core/labels/paths/warning-count] (ruled) "The last-placement warning"; the table core.md:3378-3394 [core/diagnostics/warnings] (ruled: "Every warning ... has one stable name") lists 17 names (16 rows) and not this one. `all(` occurs once in core+library+parked (core.md:1336); `every(@d, S)` is the library's name for the same question, library.md:643-644 [lib/counting/every] (ruled), 1+ examples.
- origin: the warning: record "last-placement-warning: warning off by default but available to turn on." (RULING, quoted at core.md:1336); `all(...)` is the manager's reading in the same bullet; `every` ruled 2026-11-25.
- principled or accidental: accidental (the table's own statement says every warning has one stable name; `all` predates or ignores the `every` piece).
- simplest general rule: every ruled warning gets a row in core/diagnostics/warnings (a placeholder name, e.g. in the `pcrec.label.*` family); a message names only library names (`every(@A.h, <5)`). Moves: core.md:1336, the table.
- status: CONFIRMED
- severity: doc
- owner question? no

### INVB-3  A warning "off by default but available to turn on" has no spelling to turn it on: the controls are `@warn.off` and `@warn.error` only
- kind: position-legality
- spellings: `@warn.off(sel)` / `@warn.error(sel)` library.md:163-165 [lib/builtin/warn] (ruled) -- the whole family (2 members + `@options.strict`); core.md:1336 [core/labels/paths/binding-prefix] "NOT ruled: how it is turned on (a spelling, under construction)"; core.md:1374 [core/labels/paths/warning-count] "How the warning is turned on is not ruled".
- origin: the off-by-default warning: the owner's RULING "last-placement-warning"; the control family: 2026-11-14 RULING (record COND-FAMILY.md:672-680). No record entry names an "on" control.
- principled or accidental: accidental (the control family was made when every warning was on by default; the first off-by-default warning arrived without a member to select it). Not a semantics question: only which statement spells "warning severity" for a selector.
- simplest general rule: one severity statement per level, `@warn.<level>(sel)` with level in {off, on, error} (or INVB-1's one table); it settles both INVB-1 and this. Moves: lib/builtin/warn, core/diagnostics/warnings, the two label pieces' "not ruled" lines.
- status: CONFIRMED
- severity: design
- owner question? yes, **warning-turn-on**

### INVB-4  Provided call-form names mix three case conventions; no stated rule covers case or separators
- kind: naming
- spellings (counts are call-form occurrences `name(` in core.md 419-1616 + 2706-3421, library.md, parked.md; scratch invb/cnt names script):
  - one lowercase word: 70 distinct names, 510 uses (the majority: `some`, `capture`, `when`, `hits`, `padded`, `peek`, `atomic`, `contains`, `between`, `every`, `count`, `join`, `left`, `strlen`, ...), including example bindings;
  - snake_case: 19 names, 50 uses: provided `padded_to` library.md:236 [lib/modifiers/padded-to], `any_case` :268, `month_numbered` :320, `prefix_in`/`suffix_in`/`slice_in` :567, `occurs.at_least`/`.at_most` :627, `list_of` :743, `file_text` :767, `any_order` :774, `file_literals` :782, `rx.any_of`/`rx.none_of` :791, `each_group`/`where_group` :918, `weekday_of`/`days_in` :983, `longest_first` :944; the library warning `compare.width.variable_width` core.md:3370;
  - camelCase: 4 names, 11 uses: `startsWith` library.md:503 [lib/search/starts-with] (ruled), `endsWith` library.md:513 [lib/search/ends-with] (ruled), `upperStart` library.md:696 [lib/strings/upper-start] (under-construction), his `lengthSorted()` core.md:3434 / library.md:938;
  - fused, no separator: `strlen` library.md:687 (C's name), and example bindings `anysmall`, `anyone`, `before2100` beside example `day_named`, `date_in`.
- origin: `startsWith`/`endsWith`/`contains` are the owner's own words (record COND-FAMILY.md:247, "`A[startsWith("S")]`"; the manager's line "Standard library adds the readable names: `startsWith(s)`..."), not a spelling ruling; `upperStart` and `lengthSorted` his placeholders; the snake names the manager's (e.g. "`padded_to` (the name, the manager's)" core.md:3445). The only naming RULES: core.md:3273-3279 [core/modules/naming] (ruled: named for what it does to the filter) and the record's "NAMING RULE: a modifier's name describes the SUBJECTS IT ACCEPTS (adjective/phrase ...)" (COND-FAMILY.md:727). Neither speaks to case or separators. All are placeholders (core.md:3437-3441 rows).
- principled or accidental: accidental (camelCase enters only where the owner's own example words were kept verbatim; every manager-coined multiword name is snake_case).
- simplest general rule: "a multiword provided name is lowercase words joined by `_`" (the 19-name majority); moves `startsWith`->`starts_with`, `endsWith`->`ends_with`, `upperStart`, `lengthSorted` (already superseded by `longest_first`); decide whether `strlen` stays as C's word or becomes e.g. `text_length` (see INVB-6). Tags already use the hyphen form (`lib/search/starts-with`).
- status: CONFIRMED
- severity: design (placeholder; for the spellings review)
- owner question? yes, **name-case-convention**

### INVB-5  Two name pairs for one operation split by argument kind: `sort`/`sorted` and `unique`/`distinct`
- kind: two-spellings-one-meaning
- spellings: "`sort(X, by = key, order = ..)` ... reorders an array's alternatives ...; `unique` keeps each entry's first occurrence" library.md:931-932 [lib/structural/sort] (under-construction); "`sorted` and `distinct` would take the ARRAY form of a read (every setting of the name, his `@x`)" library.md:947-948 [lib/structural/sorted] (under-construction); plus the shorthand `longest_first(X)` library.md:944 and his `lengthSorted()` library.md:938 for the sort by length.
- origin: `sorted`/`distinct` and `sort`/`unique` are placeholders (core.md:3434 row "the SORT and its shorthand"); the split by argument kind is the manager's / the frozen draft's, no RULING found in the base text.
- principled or accidental: the stated difference is the argument's kind (an array of alternatives vs the array form `@x`); the language elsewhere marks the array at the CALL (`some(@d, S)`, `count(@d)`, `capture(@x)`: core.md:2734-2735 "`@d` marks an array where a group question or the capture request takes one") instead of by a second name. So a second name for the `@` kind is an exception to the `@`-marks-it rule.
- simplest general rule: one name per operation, the argument's kind shown by `@` at the call (`sort(@x)`, `unique(@x)`); drops `sorted`, `distinct` (lib/structural/sorted merges into lib/structural/sort). `longest_first` stays a shorthand.
- status: CONFIRMED (the texts); SUSPECTED that no reason beyond kind exists (lib/structural/sorted's details entry would confirm)
- severity: design (under-construction names)
- owner question? yes, **sort-sorted-pair**

### INVB-6  Image/preimage name pairs follow no pattern: `strlen`/`length`, `left`/`prefix_in`
- kind: naming
- spellings: `length(S)` the filter (preimage) library.md:303-304 [lib/modifiers/length] ("The name is ruled; the body is a reading", :312); `strlen(rx)` the image library.md:687-688 [lib/strings/strlen] (reading), "The spelling `strlen` keeps the filter `length(S)` (a preimage) apart from this image." (:692); `left(rx, n)` the image library.md:674-675 [lib/strings/left]; `prefix_in(n, S)` its preimage library.md:567-568 [lib/sets/prefix-in] (with `suffix_in`, `slice_in`). His `length($y)` (library.md:315, :688) named the IMAGE `length`, so `length` carries his image meaning in the record and the preimage meaning in the library.
- origin: the record line COND-FAMILY.md:247 (the manager's then-reading: "A target-less transform plus a comparison denotes the PRE-IMAGE set ... `A[length() < 6]`": ONE name for both); later split (the manager's, strlen piece reading). Placeholders (core.md:3440 row "the STRING FUNCTIONS (`left`, `strlen`, `upperStart`) and `prefix_in`").
- principled or accidental: the split itself is stated (image vs preimage, core/values/functions); the NAMING of the split is accidental: pair 1 keeps the plain noun for the preimage and gives the image C's abbreviation; pair 2 keeps the plain word for the image and suffixes `_in` on the preimage. A reader cannot predict one name from the other.
- simplest general rule: one derivation for every pair, e.g. image `f`, preimage `f_in` (`length`/`length_in`? `left`/`left_in`) or the reverse; moves either `strlen`/`length` or `left`/`prefix_in`.
- status: CONFIRMED
- severity: design (placeholders)
- owner question? yes, **image-preimage-names**

### INVB-7  A leading `=name` is the shorthand `name = name` in five positions and a label-reference declaration in a head; `R(=date)` reads two ways
- kind: one-spelling-two-meanings
- spellings:
  - shorthand `name = name`: binding list "`=left` is `left = left`" core.md:3178 [core/modules/binding-list] (ruled); call "`f(=x)` is `f(x = x)`, the same degenerate form as in a binding list" core.md:3193 [core/modules/call-shorthand] (ruled; 1 occurrence, its own statement); export-list entries `[(=year) = A]` core.md:1174ff [core/labels/export/export-list] (ruled; `[(=name) = ` 25, `[(=) = ` 108 occurrences); the entries inside a reference list `=(=year)` core.md:2932 [core/operators/bindings/reference] ("The list has the export list's forms"; 25 `=(=` occurrences); his `[=year]` "read as `[year = year]`" core.md:3443 (3 occurrences);
  - a declaration: "A label reference is declared in the head, `=date`" core.md:2926 [core/operators/bindings/reference] (ruled); 19 head occurrences `R(=date)`, `small(=n)`, `big(=n)`, `anysmall(=n)`, `fwd(=n)`, `P(=date)`, `anyone(=n)` (core.md:2948-2984, parked.md:504).
  - the head's default form is `name = default` (core.md:2755 [core/operators/bindings]), so the shorthand read in a head would make `R(=date)` "a parameter `date` with default `date`"; the same text written at a CALL, `R(=date)`, IS the ruled shorthand `R(date = date)`.
- origin: the shorthand: RULINGs 2026-11-19 (binding-list, call-shorthand); `=date`: the owner's "argument-kinds: agree all 8", line 5 "Declared `=date` in the head" (RULING; the spellings "placeholders", core.md:2930).
- principled or accidental: accidental: no text compares the head's `=date` with the shorthand; the binding-list piece calls the shorthand "the same degenerate form" wherever it stands, and the reference list `=(=year)` uses BOTH meanings at once (outer `=` the declaration, inner `=year` the shorthand). (The per-mark rule for `=` is the MARK lens's.)
- simplest general rule: one meaning for prefix `=name` (the shorthand); the reference declared by another mark or by the list alone (`R((=date))`, the pre-respelling form "respelled from `((=year))`" core.md:2931). Moves: every reference head (19 lines), core.md:2723 precedence row, core.md:3452 placeholder row.
- status: CONFIRMED
- severity: design
- owner question? yes, **equals-before-name**

### INVB-8  A symbol parameter is marked on its name without a default (`l=`) and on its default with one (`l = _=`)
- kind: two-spellings-one-meaning
- spellings: head without default `A(l=)` / `S(a=)` (symbol head/call `x=` forms: 141 occurrences, e.g. core.md:2774 [core/operators/bindings/label-variables] ruled); head with a default `A2(l = _=)` core.md:2897, :2902-2904 [core/operators/bindings/label-default] (ruled; the default a placeholder); a default naming a label `A2(l = ts=)` (:2904, an error for now); at the call by name `l = x=` (:2892, 5 occurrences) and the precedence row "`l = x=` is `l = (x=)`" core.md:2723.
- origin: "his spelling lean, respelled" core.md:2892: his "`l = ts:)`", "respelled `l = ts=` by argument-kinds line 2 ('replacing `a:`'; a mechanical respelling, for the spellings review)" core.md:2900-2901 (the manager's respelling of a LEAN).
- principled or accidental: partly principled (a head `name = default` mirrors a call `name = value`, so the mark rides the value); accidental in effect: whether a head parameter is a symbol is read from the name (`l=`) or from the default's form (`_=`), two places for one fact; a plain parameter defaulted to `_` (`min = _`, lib/rx/repeat library.md:807) differs from a symbol defaulted to `_=` only by the trailing mark on the default.
- simplest general rule: the kind is read from ONE place. Either the mark rides the value everywhere (as now at the call), stated as the rule, so a head symbol with no default is `l=` only by that rule's degenerate case; or the kind mark sits on the parameter's name with a default separator that is not `=` (the spellings review chooses). Moves: label-default's head lines (core.md:2897-2904).
- status: CONFIRMED
- severity: design (placeholders)
- owner question? yes, **symbol-default-mark**

### INVB-9  "Not written" has three spellings by parameter kind: `_`, `_=`, and the parked empty position
- kind: two-spellings-one-meaning
- spellings: `_` "An argument given as `_` says the part is not written" core.md:3072 [core/operators/bindings/unspecified] (ruled; 18 occurrences of `(_`/`, _`/`_)`); `_=` "At a call `_=` declines a symbol" core.md:2841 [core/operators/bindings/label-omitted] (ruled; 27 occurrences); the `_` piece's own label line writes `_=`: "A label: ... (`A(_=) SEQ "!"`" core.md:3092; a symbol sent plain `_` is the "mark in the head only" error (core.md:2798, "a symbol is sent marked, `x=` (or `_=` to decline)"); his empty position `row(,"level", ..)` parked.md:210-211 [parked/ideas/empty-argument] (parked). Related `_` constructs (inventory only; the `_` rule is the MARK lens's): `[_ = A]` the blank label (25), `[_x = A]` the private prefix (33), `_ = left` the unusable name in a binding list core.md:3209 [core/modules/leave-out], defaults `max = _` and `l = _=`.
- origin: `_=` "the manager's spelling of his `B(_)`" core.md:2845-2846 (his own spelling was plain `_`: "i agree that _ should be the unspecified label"); `_` his "unspecified-rule: yes and elegant" (RULING).
- principled or accidental: principled by the mark-at-both-ends rule (a symbol is sent marked); but the owner's ruled sentence names ONE token, `_`, and the respelling made two.
- simplest general rule: `_` alone is "not written" at every parameter kind (the kind is the head's, already declared), dropping `_=`; or keep `_=` and state that `_` + kind mark is the general form. Moves: 27 `_=` occurrences or one rule sentence.
- status: CONFIRMED
- severity: design (placeholder)
- owner question? yes, **underscore-with-mark**

### INVB-10  Option values: strings in a call (`gaps = "allow"`, `order = "desc"`), bare letters in `@options(i)` / `@options(-s)`
- kind: two-spellings-one-meaning
- spellings: "Option values in a call are strings, not bare words (`gaps = "allow"`)" core.md:3124 [core/operators/statements] (reading); `sort(alts, by = "length", order = "desc")` library.md:932 [lib/structural/sort]; against: `@options(i)` (3), `@options(s)` (4), `@options(-s)` (1) library.md:184-199 [lib/builtin/options] (ruled 2026-11-22; spelling a placeholder, "his `@options()`"), and "No alphabetic operators or statement keywords: a word is always a NAME ..., without exception" core.md:2759 [core/operators/bindings] (ruled). The record once wrote `@options("n")` (COND-FAMILY.md:8184).
- origin: `@options(..)` letters: the manager's / the fold's (his spelling `@options()` with no contents); strings-for-options: the manager's reading.
- principled or accidental: accidental: the `@options` letters are the PCRE flag letters, so a "keep PCRE's own spelling" defence exists, but they are written OUTSIDE `/.../`, where the language's word rule applies (`s`, `i` are names there). Nothing states the exception.
- simplest general rule: option values are strings everywhere (`@options("s")`, `@options("-s")`) or the option argument is an rx-flag literal of its own (e.g. `@options(/(?s)/)`-like), stated once.
- status: CONFIRMED
- severity: design (placeholder)
- owner question? yes, **option-value-spelling**

### INVB-11  A set of names is written two ways (`"a" | "b"` and `["a", /x/]`); an alternation two ways (`a | b | c` and `[a, b, c]`); a map two ways (`{a = A}` and `[a = A | b = B]`)
- kind: two-spellings-one-meaning
- spellings: names as an alternation: `import("pcrec"|"numbers")` library.md:111 [lib/builtin/import], `m := import("a"|"b")` core.md:3218; names as a bracketed comma array: `@export(["leap", /[^_].*/])` library.md:135 [lib/builtin/export] (open); alternation by comma: "`[a, b, c]` is `a | b | c`" core.md:2731-2732 [core/operators/precedence] (a reading; 1 occurrence) and array literals `n := [2, 4]` (5, core.md:3056/3068-3069), `c := [x, y]` (2, library.md:668/672 [lib/strings/join]); a map: "`{a = A, b = B}`" core.md:3133 [core/modules/map] (ruled; 9 occurrences) and "the labelled array `[a = A | b = B]` stays legal, unenforced (readings)" core.md:3139.
- origin: `[a, b, c]` his "a macro that takes a,b,c and turns it into an array" (a reading of a remark); `{}` map literal the map-creator ruling ("Yes to all seven"), its spelling a placeholder; `@export([...])` the manager's reading in an open piece.
- principled or accidental: accidental; plus a word-rule conflict: `c := [x, y]` giving `[^xy]` reads bare words `x`, `y` as text, against "a word is always a NAME" (core.md:2759) unless x and y are bindings (not shown).
- simplest general rule: one array spelling (either `|` everywhere, or `[ , ]` as THE array literal with `|` only for alternation of patterns, and state that they are one value), and one map spelling (drop the "stays legal" twin or say it IS the map literal). Moves: core.md:2731, :3139, library.md:135, :668.
- status: CONFIRMED
- severity: design (placeholders)
- owner question? yes, **array-literal-spelling**

### INVB-12  `between`'s parameter names: `lo, hi` in its piece, `low = 1, high = 12` in core
- kind: naming
- spellings: "`between(lo, hi)` is the comparison set `>= lo & <= hi`" library.md:556 [lib/sets/between] (reading); "any parameter may be named (`between(low = 1, high = 12)`)" core.md:2749 [core/operators/bindings] (ruled). Since parameters may be named at the call (call-forms line 2), the head's names are caller-visible spellings.
- origin: not found as a ruling for either; the core example is the manager's.
- principled or accidental: accidental (doc-text inconsistency; one of them is a compile error by "a name the head lacks", core.md:3049).
- simplest general rule: the core example uses the piece's names (or the piece takes `low`, `high`); a provided name's parameter names are part of its spelling and listed in its piece.
- status: CONFIRMED
- severity: doc
- owner question? no

### INVB-13  A count parameter stands last in some heads and first in others
- kind: naming
- spellings: n LAST: `left(rx, n)` library.md:675 [lib/strings/left], `padded_to(rx, n)` library.md:237 [lib/modifiers/padded-to] (ruled), `limited(rx, n)` library.md:296, `rx.repeat(x, min = _, max = min)` library.md:807 (ruled); n FIRST: `prefix_in(n, S)` library.md:568 [lib/sets/prefix-in], `occurs.exactly(n, @d, S)` / `at_least(n, @d, S)` / `at_most(n, @d, S)` library.md:628 [lib/counting/occurs] (ruled; "the members' parameter order is a placeholder (a reading)" :633), `within(n, of = d)` library.md:536. Also the operand-first convention: the pattern/array operand is first in `left`, `padded_to`, `some(@d, S)`, `count(@d, S)`, but second in `prefix_in(n, S)` and `occurs.*`.
- origin: the manager's heads; `occurs.exactly(2, @d, "7")` is "his ruling" for the `@d, S` part (library.md:632), the n position a placeholder.
- principled or accidental: accidental; no convention stated. Positional calls make the order a spelling (call-forms line 2).
- simplest general rule: "the thing acted on first, the count after it" (`prefix_in(S, n)`, `occurs.exactly(@d, S, n)`), or the reverse everywhere; stated once in lib/convention.
- status: CONFIRMED
- severity: design (placeholders)
- owner question? yes, **count-argument-position**

### INVB-14  Two heads printed for one name: `json.row`, `weekday_of`
- kind: other (one head per name, core/operators/bindings/call-forms line 1)
- spellings: `json.row(key, filter)` library.md:959 [lib/json/members] (under-construction) and its use `json.row("msg", json.string & contains("timeout"))` :963 (no symbol) against the sketch `row(l=, k, f = anything)` :967 and the run lines `row(m=, "msg", ...)` :976-979 (symbol first, `key`->`k`, `filter`->`f`); a symbol with no default may not be left out (core.md:2784), so the statement's use is an error under the sketch. `weekday_of(=(=year, =month, =day))` (one reference parameter, core.md:2931, :2971 `day_named(=(=wd), =(=year, =month, =day))`) against `weekday_of($rest.year, $rest.month, $rest.day)` library.md:988 and `weekday_of($year, $month, $day)` core.md:2971 (three values), acknowledged at core.md:2963 ("his placeholder example of a declared reference; the native is planned over three values").
- origin: `json.row(key, filter)`: the frozen draft's example; the sketch: the manager's (run). `weekday_of` heads: his param-reference line 1 example vs the draft's worked examples.
- principled or accidental: accidental (doc); both pieces are under-construction, but the run lines are run against one head while the statement prints another.
- simplest general rule: each provided name's piece prints ONE head and every use matches it; the json statement takes the sketch's head (`json.row(l=, key, filter = anything)`), the reference example gets another name.
- status: CONFIRMED
- severity: doc
- owner question? no

### INVB-15  `rx` is both the rx module's name and the commonest parameter name, so `rx.x` is a module member in one body and a label path in the next
- kind: one-spelling-two-meanings
- spellings: the module: `rx.repeat` (40), `rx.digit` (38), `rx.digits`, `rx.letter`, `rx.any_of`, `rx.range`, `rx.none_of`, ... library.md:791-807 [lib/rx/classes, lib/rx/repeat] ("module: rx"); the parameter: heads `B(rx) :=` (94), `N(rx)` (10), `twice(rx)` (4), `any_case(rx)` library.md:269, `padded(rx)`, `padded_to(rx, n)`, `enumerate(rx)`, ...: 146 `(rx,`/`(rx)` occurrences; label paths through the parameter `rx.g` (10), `rx.h` (3), `rx.d` (2), e.g. core.md:714 [core/labels/rule/argument-place] "its name is the parameter's (`rx.g`), which exists only inside the body", core.md:894 [core/labels/rule/kinds]. Inside `any_case(rx) := ...` or `padded_to(rx, n) := ...` the parameter hides the module, so a provided body named that way cannot call `rx.repeat` (rx.repeat's own head names its parameter `x`, library.md:807).
- origin: the parameter name `rx` is the frozen draft's / manager's habit; the module name is the owner's (record item 21, "the rx module", parked.md:150); placeholders (core.md:3433 "the RX parts (`rx.repeat`, ...)").
- principled or accidental: accidental. `.` itself is one meaning ("a field of the map interface of the thing on its left", core.md:3142), so this is a NAME collision, not a mark problem; but a reader of `rx.g` vs `rx.digit` must know which `rx` is in scope.
- simplest general rule: provided module names are reserved as parameter names (or the docs' parameters are renamed `x`, `p`, as rx.repeat already does). Moves: the docs' ~146 head occurrences, or one reservation sentence in core/modules/names.
- status: CONFIRMED
- severity: design (placeholder module name) / doc (example parameter names)
- owner question? yes, **rx-name-collision**

### INVB-16  The `@` statement's head is a reserved built-in (`@warn`, `@options`, `@export`) or a member of a user-bound module (`@assert.some`); `.` after `@warn` / `@options` selects a variant of a built-in
- kind: position-legality
- spellings: core.md:3111-3114 [core/operators/statements] (reading): "the effects `@warn`, `@export`, `@options` ... and the assertions of the `assert` module (lib/assert/assert) after `@` only"; `@assert.some(X)`, `@assert.none(X)`, `@assert.same(A, B)` library.md:708 [lib/assert/assert] (ruled), "Reached by `assert := import("assert")`" :714, i.e. `assert` is a binding name the user chose; `@warn.off`, `@warn.error` library.md:164 (ruled), `@options.strict` :178 (ruled), `@options(..)` (the bare head called), `@export(names)` :130 (open); under construction `@each(...)` vs the lean `@assert.each(...)` library.md:724. Counts in the population: `@options` 15, `@export` 7, `@warn.*` 6, `@assert.*` 4, `@each` 2.
- origin: `@warn.off`/`@warn.error`: 2026-11-14 RULING (the effect form, "Control via `@` effects (no new grammar)", COND-FAMILY.md:673-674); `@assert.*`: ruled 2026-11-14 ("critical is the @assert macros"); the module binding `assert := import("assert")`: the manager's reading.
- principled or accidental: partly principled (all are compile-time effects). The anomaly: (a) the head of `@` is reserved for three names but not for `assert`, which must be bound by an import -- so `a := import("assert")` would give `@a.some(X)` (not stated legal or illegal), and the built-in list says "Macros cannot take `@`" while `assert.some` is a module member; (b) `@warn` itself is never called, only its members, while `@options` is both called (`@options(s)`) and has a member (`@options.strict`).
- simplest general rule: "`@` precedes a call to a compile-time effect; the effects are the members of one built-in effects module" (e.g. `@warn.off`, `@warn.error`, `@options.set`, `@assert.some`), with no import needed for assertions; or every effect is a module member reached by import alike.
- status: CONFIRMED (texts); SUSPECTED that `@a.some` is unstated (lib/assert/assert details would confirm)
- severity: design (placeholders)
- owner question? yes, **at-statement-heads**

### INVB-17  The counting names split between bare names and an `occurs` module, with `some`/`none` reused by `assert` for another question
- kind: one-spelling-two-meanings
- spellings: bare: `some(@d, S)` library.md:583 [lib/counting/some] (54 calls), `every(@d, S)` :642 (8), `count(@d, S)` :609 (20) (all "module: ?"); module: `occurs.exactly`, `.at_least`, `.at_most`, `.none` library.md:627-628 [lib/counting/occurs] ("module: occurs", "reached by `occurs := import("occurs")`"); `!some(@d, S)` and `occurs.none(@d, S)` "are one question" library.md:600 (two spellings, one meaning, stated); `assert.some(X)` / `assert.none(X)` library.md:708 [lib/assert/assert]: a SET has a string / is empty at compile time ("It is not `assert.some`" library.md:601 -- one member name, two meanings, by module).
- origin: `occurs.*`: the 2026-11-14 RULING "put it in a library, e.g. `label.exactly(1, ...)`" (COND-FAMILY.md:682), the module name the manager's; `some`/`every`: "array-argument: yes including every" (RULING); `assert.*`: 2026-11-14 RULING.
- principled or accidental: the stated split is filter-vs-count ("These are FILTERS (counts of matches), not count values" library.md:634); but `some`, `every` are filters too and are bare, `none` is a filter and is in `occurs`. The family's membership rule is not stated.
- simplest general rule: the group questions are one family in one place (all bare, or all `occurs.*`: `occurs.some`, `occurs.every`, `occurs.none`, `occurs.exactly`, ...), `!some` and `none` kept as one spelling; `assert`'s members renamed for sets (`assert.nonempty`, `assert.empty`, `assert.equal`) so a name has one meaning across modules.
- status: CONFIRMED
- severity: design (placeholders)
- owner question? yes, **counting-family-home**

### INVB-18  A new caller-visible name is a bare word for a label (`x=`, `[x = A]`) and a string for a capture (`capture("x")`); the array capture request has two spellings
- kind: two-spellings-one-meaning
- spellings: capture names as strings: `capture("h")` 8, `capture("name")` 6, `capture("n")`/`("d")` 3 each, `("year")` 2, `("years")` 1 (library.md:846-917 [lib/structural/capture] ruled, [.../add-on] under-construction); the label the caller receives from a body: bare `x=` (141 symbol forms, core.md:2774) and bare part labels `[x = A]` (664); the array request: `capture(@x)` core.md:2735 [core/operators/precedence] and library.md:910 ("as put to him") vs the placeholder `(@x.year ?: capture("years"))` library.md:910-911 ("under the request's shape its spelling is not stated").
- origin: `capture("year")` his proposal ("would it be better to isodate & (isodate.year: capture("year"))", library.md:854-855); the strings-are-names reading: library.md:204 [lib/builtin/options] ("a string used as a name not matched against the subject (`capture("name")`, a warning selector's names, a parameter name)") -- note that sentence lists "a parameter name" as a string, yet parameter names are bare (`sep = ","`, core.md:2749).
- principled or accidental: partly principled (a capture's name is DATA handed to the caller's API, like a set of names for `import`/`@export`/selectors); accidental against the symbol, which also hands the caller a new name and spells it bare. The array request's two spellings are an unsettled placeholder.
- simplest general rule: one rule for "a name the caller receives": bare (`capture(year)`, like `x=`) or string (`x=` written `"x"=`); and the array request is `capture(@...)` or the entry form, not both.
- status: CONFIRMED
- severity: design (placeholders)
- owner question? yes, **capture-name-spelling**

### INVB-19  Inside rx text a label is set three ways: a named group `(?<x>...)`, the label-only group `(?<:x>...)`, and a label set in a hole `${[x = v]}`; the label-only group is the one language spelling inside `/.../` besides `${...}`
- kind: two-spellings-one-meaning
- spellings: `(?<x>...)` named group (495 occurrences; a label, a capture only in a one-literal program or where asked, core.md:932ff [core/labels/labels-vs-captures]); `(?<:x>...)` (37, of which 30 with a name hole `(?<:${l}>...)`) core.md:1006-1007 [core/labels/label-only-group] (UNDER-CONSTRUCTION, "his proposed placeholder"), yet it is the working form in RULED pieces' run lines (core.md:2787-2799 [label-variables], :2817 [label-needs-mark], :2864-2868 [label-omitted], :3012-3013 [label-forward], library.md:436 [lib/search/occurrences]); `${[l = v]}` (e.g. `W(l=, v) := /<${[l = v]}>/` core.md:2834ff, `R(l=, v) := /${[l = v]}xx/` :2818); and `(?<${n}>...)` a whole group name from a hole (2, core.md:2811, :2819). For a symbol `l`, `(?<:${l}>\d)` and `${[l = /\d/]}` are the same label set (both run). The precedence piece: "Inside `/.../` none of this applies: rx text has PCRE's meaning, a hole `${...}` excepted." core.md:2739 [core/operators/precedence] -- it does not list `(?<:`.
- origin: `(?<:x>...)` the owner's PROPOSAL ("help-captures: 1. i propose the form (?<:x>...)", core.md:1010), "libpcre2 rejects `(?<:x>foo)` (error 162), so the form changes no valid PCRE pattern" (core.md:1017-1018); `${[l = v]}` the manager's run form.
- principled or accidental: the extension is principled (it is invalid PCRE, so it collides with nothing) but it is the one language construct inside rx text other than the hole, and the boundary sentence (core.md:2739) and D193 add. 4 ("PCRE2's own constructs ... keep PCRE2's syntax") do not mention it. Two spellings of one label set inside a literal (group vs hole) are accidental.
- simplest general rule: state the rx-text boundary as "PCRE text, plus exactly two language forms: `${...}` and `(?<:name>...)`" in core/operators/precedence and core/spellings; and pick one of `(?<:${l}>v)` / `${[l = v]}` as the documents' form for a symbol set in a literal (both stay legal by their own rules).
- status: CONFIRMED
- severity: doc (boundary statement) / design (placeholder status of a form used by ruled pieces)
- owner question? no (the boundary sentence is the documents'; the form's spelling is already on the spellings list)

### INVB-20  Warning names: two segment orders under `pcrec.`, an abbreviation, a hyphenated example, and prose nicknames that map to no table name
- kind: naming
- spellings: the table core.md:3377-3393 [core/diagnostics/warnings] (ruled; "Every name below is a placeholder; the names and wordings are the manager's call, not yet made" :3371): 17 names, all `pcrec.<a>.<b>` lowercase, no `_`. Segment order: SUBJECT.STATE 13 (`pcrec.test.never`, `.test.always`, `.test.consumes`, `.label.unset`, `.label.ambiguous`, `.label.numbered`, `.label.hidden`, `.default.unused`, `.anchor.whole`, `.warn.unused`, `.match.never`, `.hit.nullable`, `.arith.nothing`) vs STATE.SUBJECT 2 (`pcrec.empty.search` :3378, `pcrec.dead.branch` :3379) vs FORM.FIX/NOUN.NOUN 2 (`pcrec.dollar.filter`, `pcrec.class.join` -- named for the suggested fix `join`); `arith` the one abbreviation. Library warnings: `compare.width.variable_width` core.md:3370 (snake_case in a segment); his example `no-fail` library.md:206 [lib/builtin/options] (hyphen, no family). Prose nicknames with no table name: "the never-pass warning" (3: core.md:1054, :1319, :3009 [core/operators/bindings/label-forward]), "the can-never-match warning" core.md:3168 [core/modules/map/access], "the hide-label warning" (4; = `pcrec.label.hidden`), and the unnamed last-placement warning (INVB-2).
- origin: the dotted families are the record's ("every warning has a STABLE NAME in dotted families", 2026-11-14, COND-FAMILY.md:671-672: `empty.search`, `dead.branch`, `label.unset`, `transform.noop`, `compare.width`, ...); the `pcrec.` prefix and the rest the manager's; `no-fail` his.
- principled or accidental: accidental (the two STATE.SUBJECT names are the oldest, from before the families grew; no rule on segment order or separators is stated; the nicknames predate or bypass the table).
- simplest general rule: `pcrec.<subject>.<state>` lowercase, words in a segment joined by `_` (`pcrec.search.empty`, `pcrec.branch.dead`, `pcrec.arithmetic.nothing`), and prose always cites the table name. Moves: 2-4 table names, the nickname sentences.
- status: CONFIRMED
- severity: doc (placeholders the manager may settle) 
- owner question? no

### INVB-21  Module, effect and option names: verbs beside nouns, one plural, and dotted warning names that are strings, not paths
- kind: naming
- spellings: modules (`module:` lines in library.md): `rx` :795/:809, `json` :962, `occurs` :631, `assert` :711/:727, `eval` :159 -- nouns 3 (`rx`, `json`, `eval`), verbs 2 (`occurs`, `assert`); 51 of the 58 library pieces say `module: ?`. Effects: `@warn` (verb/noun), `@export` (verb), `@options` (the one PLURAL name in the language; members `.strict`), `@assert.*`. Members: adverbs/adjectives under verbs (`occurs.exactly`, `.at_least`, `.none`; `assert.some`, `.none`, `.same`), nouns under nouns (`rx.digit`, `json.row`, `json.string`), states under `@warn` (`off`, `error`) and `@options` (`strict`). Dotted names that are NOT `.`-paths: warning names `pcrec.test.never`, `compare.width.variable_width` are strings matched by an rx selector (`@warn.off(/compare\.width\..*/)` library.md:168), while `.` elsewhere "has one meaning: a field of the map interface of the thing on its left" (core.md:3142 [core/modules/map]).
- origin: module names the manager's (except `rx`, the owner's item 21; `assert` from the 2026-11-14 ruling); `@options` "his `@options()`" (placeholder).
- principled or accidental: the verbs `occurs.exactly(...)` / `assert.some(...)` read as sentences (a defensible convention, unstated); `options` plural is accidental; the dotted warning names are principled as strings (they are data matched by an rx) but look like `.` paths and are written unquoted in prose and tables (`pcrec.test.never`), where a bare dotted word would be a path by core.md:3142.
- simplest general rule: module and effect names are singular; state in core/modules/names that a warning name is a string (written quoted, `"pcrec.test.never"`), so `.` keeps its one meaning outside strings.
- status: CONFIRMED
- severity: doc (placeholders)
- owner question? no

## PROBED-AND-HELD

Population covered: core.md lines 419-1616 (Labels) and 2706-3421 (Operators, Modules, Diagnostics) -- read in full for 2706-3421 and the Labels pieces export/export-list/paths/binding-prefix/warning-count/label-only-group/stacked-chain, the rest of Labels by grep counts only; the whole of library.md (read in full for builtin, counting, strings, json, capture, sort; headings+statements for the rest); parked.md headings + statements and the pieces named above. Counts are over that population (scratch: invb/pop.txt, invb/cnt.py, invb/pats.tsv; python3 -I). NOT covered: core.md outside the two ranges (conditions, holes, values), the details files beyond spelling origins, record_after_fold.md (the RUL lens's), per-mark rules (the MARK lens's), exception sentences (the EXC lens's).

Checked and CONSISTENT (one spelling, one meaning, or the difference is stated and principled):
- `:=` 790 occurrences: always "bind the name(s) on the left"; a macro head `f(a, b) :=` vs a binding list `(l = left) :=` differ by the name before `(`, and in both `x = y` reads "x defined, its value from y" (head default / member) -- one direction.
- Part label `[name = A]` 664 occurrences, one meaning (a label on the use); stacked `[n = [m = P]]` 66, read by the path rules (core.md:566ff), no second spelling (the chain `[a = b = A]`, 4, is parked: parked.md:488).
- Export-list forms `[(=) = x]` 108, `[(=name) = A]` 25, `[(y = year) = A]` 1, `[(=, _ = month) = A]` 2: one table of forms (core.md:1186-1193), the binding list's own forms; the cross case `(=year) := isodate` (2) is a stated compile error.
- The binding list `(l = left, =right) :=`, `(=) :=` (6), `(=, l = left) :=` (1), `_ = left` leave-out: one form; `[_ = A]` (25) is stated to be the same unusable `_` (core.md:1083-1084). The positional `(a, b) := X` is open (core.md:3238), not an anomaly yet.
- Map `{a = A}` (9), `m.a` member vs `m[key]` search (12): the difference (must exist vs search) is ruled and stated (core.md:3154).
- Symbol forms: head `a=`, call `x=`, by name `l = x=` (5): one postfix mark, one kind (core.md:2906-2907 ruled); the stale `l:` / `a:` survive only inside quoted questions (core.md:2806, :2857), marked as the old spelling.
- Reference lists `=(=year)` (25) and renamed `=(y1 = year)` (3): the export list's forms, stated (core.md:2932); see INVB-7 for the leading `=`.
- `import(...)` 14 occurrences, always an expression (a value), never `@`: principled (a value, not an effect; core.md:3108 "Only `@` forms (compile-time EFFECTS) stand alone").
- `rx.digit` singular vs `rx.digits` plural: a stated rule (library.md:792, plurals over `rx.repeat`).
- Label prefix through a call (`identity.d`, `hits.hit.d`, `peek.d`, `atomic.l`, `occurrences.hit`): the binding-prefix rule applied to a macro's name (core.md:1402 [core/labels/paths/call-prefix]), one spelling.
- `length`/`strlen` separation is stated (library.md:692); only the naming pattern is flagged (INVB-6).
- The under-construction error: no name exists anywhere (core.md:3360-3363, "worded as under construction"); compile errors carry no names generally, so the placeholders row's "the under-construction error's name" (core.md:3449) is the one error slated for a name -- noted, not a finding (no second spelling exists).

CRITIC COMPLETE invb
