# Predicate-to-pcrec twin census (lane twincensus, 2026-12-04)

Part 2 of this file, "pcrec to predicate" (lane revcensus), is the reverse census: every pcrec feature and its predicate home. It starts at "# Part 2" below Part 1.

A READ-ONLY census. For every building block of the predicate language, what is its twin in pcrec patterns today, if any. It rules nothing and orders nothing; the NO-TWIN LIST is the owner's to discuss (ruling shared-root, 2026-12-04: "if a piece of predicate cannot be converted into a feature of pcrec patterns that we stop and discuss").

Population: the 74 rows of the block table in `docs/dev/pred/building_blocks.md` (lines 176-261; 33 + 28 + 13), cross-checked against `docs/design/predicates/core.md`, `library.md`, `parked.md` and the pieces column of `docs/dev/lanes/predfix149_evidence/blocks/blocks.tsv`. A row's cite is its line in building_blocks.md, then the core.md section tag. The 110 "no block" pieces of the TSV (24 section headings, 5 principles, 12 under construction, 3 content/naming, 1 ruled absence, 65 parked ideas) are not rows; section 6 says what they are.

Three kinds of row, because "twin" means different things:

- A (47): a pattern piece, something a pattern or a definition writes. These get a twin judgement.
- B (11): an engine mechanism with no spelling. Judged only on whether pcrec has the mechanism.
- C (16): program-level, not a pattern piece. Listed in section 5 with NO twin judgement.

Evidence labels: RUN = I ran it (the command is given); ORACLE = the box's libpcre2 through `tests/lib/p2probe.c` compiled into scratch (`gcc -o p2probe tests/lib/p2probe.c -lpcre2-8`; `p2probe OPTS HEXPATTERN 0:HEXSUBJECT`); DOC = doc reading only. Every pcrec RUN below is `build/pcrec --features all --emit-main -o OUT.c --pattern 'P'` (then gcc and run with the subject), abbreviated `pcrec P`; a different feature list or flag is shown. The main tree's `build/pcrec` (built 2026-12-03) was used.

## NO-TWIN LIST (rows marked NONE, one line each; for the owner to discuss)

1. `&` and `~` over regexes (checker-product): PCRE2 has no intersection or complement; `a&b` is the literal text (ORACLE). Plan: [REGEX-BOOL-OPS], [CHECKERS], [CLASS-SETOPS] (character classes only).
2. The label as a thing (label-only group `(?<:x>...)`, labels that are not captures; label-tags-runtime, label-dag): PCRE2 rejects `(?<:x>` (error 162, ORACLE); pcrec rejects it too (RUN). Plan: [LABEL-GROUP-PROPER].
3. Label reset/last-pass value rule (label-tags-runtime): PCRE keeps the carried capture, the label is the last pass's own value. Plan: none beyond [LABEL-GROUP-PROPER] and [ENG-TDFA].
4. The array of settings `@h`, `@h[k]` (label-array) and the group questions `some`/`count`/`exactly` (group-questions): PCRE keeps one value per group. Plan: none.
5. Testing a label's text against a set, the condition `(h: S, ...)` and its placement (label-test, condition-record, condition-placement, bare-condition-hole): no pattern construct tests a group's text against a set; `(?(<x>)..)` only asks "is it set" and is unbuilt in pcrec. Plan: [CONDITIONALS] (the PCRE2 forms), [POSTFACT] (the nearest idea).
6. Defaults and the optional entry `h = v`, `?:` (defaults-optional) and joint tuples (joint-tuples): none. Plan: none.
7. The match so far `$0` (match-so-far-zero): `\K` resets the START only (RUN). Plan: [GROUP0], [GROUP-NUMBERS], [END-MARK-SURFACE], [POSTFACT].
8. Macro parameters (macro-call, symbol-params, reference-params, argument-labels, and the library bodies that need them: lib-counted, lib-control): `(?&name)` takes no arguments; the rxt call has four forms and none carries one (rxt_format.md 1.2). Plan: none found.
9. Hole positions other than a pattern: count `{${n}}` (hole-count), class member (hole-class), group name (hole-name), option (hole-option): pcrec `${name}` is a MATCH-TIME caller variable matched as literal bytes, never pattern syntax (vars.md section 1); `(?<${n}>a)` is refused (RUN). Plan: none.
10. Compile-time value computation: numeral sets `<n` (numeral-range-set), `math.*` (arithmetic), enumerate (enumerate-finite), arrays that lift (lift-arrays), metadata `X.a.index` (metadata-index), `left_of`/`length_of` (single-value-functions), maps (map-value): none. Plan: none (CLASS-SETOPS and POSTFACT are adjacent, not these).
11. Computed comparison at match time `<$end` (runtime-compare): none as a pattern construct; user code in a callout is the nearest. Plan: [SPAN-HELPERS], [POSTFACT].
12. The no-go-back point `::` (core/patterns/no-go-back) is not a block of its own; its PCRE twin is `(*SKIP)`, which pcrec refuses ("outside pcrec's scope and no module will implement it", RUN). Listed because the owner expects other cases.

## Counts

74 rows. A 47: BUILT 6, PARTIAL 14, NONE 27 (tally of the Status column of table A). B 11: pcrec has the mechanism for 2 (priority-nfa, subset-dfa-min), partly for 1 (syntax-graph), not for 8. C 16 (no judgement). 74 = 47 + 11 + 16.

## 1. Table A: pattern pieces (47)

Columns: block (building_blocks.md line; core.md tag) | set | status | pcrec twin and command | differences (DOC unless marked) | gap and plan rows.

| block | set | status | twin and evidence | differences | gap, plan |
|---|---|---|---|---|---|
| char-edge-case-mark (176; core/patterns/flags) | 1 | PARTIAL | `(?i)`, `(?i:..)`, `(?-i:..)`, `-i`. RUN `pcrec '(?i:a(?-i:b))' AB` nomatch; `(?i)abc` on ABC matches | predicate: a literal's case belongs to the rx and goes with it when composed, mark (fixed/weak/free) kept per edge; PCRE: lexical flag scope, folded at parse (D23, `cls_casefold`) | the kept per-edge mark; no plan row found (SEQ-FOLD is the fold table, not the mark) |
| pcre-literal-parse (180; core/patterns/literals) | 1 | BUILT | the pcrec parser itself: a `/.../` literal IS a pcrec pattern. RUN every probe here | predicate adds the hole mark `${..}` and the label-only group to rx text; pcrec's own `${name}` is a different thing (see hole-pattern) | n/a |
| set-value (183; core/values/one-type) | 1 | PARTIAL | a pattern or a named rxt definition is an rx value; `(?&name)`. RUN section definition rows | "a value is an rx, absence never a member"; value operations (`&`, `~`, set functions) have no pattern spelling | [REGEX-BOOL-OPS], [CLASS-SETOPS] (chars only) |
| pattern-combinators (184; core/patterns/sequence,alternation,quantifiers) | 1 | BUILT | sequence, `\|`, `* + ? {n,m}`. RUN `pcrec 'a{2,3}' aaa --engine=dfa` | predicate `..` sequence operator and postfix quantifier operators are its own spelling; semantics = PCRE's by regex-default | n/a |
| definition-scope (187; core/principles/one-scope) | 1 | BUILT | rxt `name`d blocks + `lib "f"` + `(?&name)`; in-pattern `(?(DEFINE)(?<x>..))(?&x)`. RUN `pcrec '(?(DEFINE)(?<x>\d+))a(?&x)b' a12b` match 0 4; rxt build RUN (defs.rxt/use.rxt in scratch) | "settled where written, a use receives the finished pattern"; the rxt composer places a call at file level; PCRE subroutines share the caller's numbering (DOC, rxt_format 1.2: plain call is capture-transparent) | n/a |
| label-tags-runtime (189; core/labels/one-rule) | 1 | NONE | closest: a capture group's value. ORACLE `(?:(?<h>\d)?;)+` on `3;;` keeps h=`3` (0 1); `(?<x>a)\|b` on `b` leaves x unset | the label is the LAST PASS's own value and resets entering a branching; PCRE's capture is carried | [LABEL-GROUP-PROPER], [ENG-TDFA] |
| hole-pattern (190; core/holes/pattern) | 1 | PARTIAL | `(?&name)` places a definition (RUN above); pcrec `${name}` is a caller variable, module `vars` (RUN `pcrec --features vars 'a${p}b'` compiles) | hole = compile-time `(?:X)`, several values one alternation, zero values never match; pcrec var = match-time bytes matched LITERALLY (vars.md section 1) | no pattern-level hole; none found in plan |
| checker-product (192; core/filters/and,complement) | 1 | NONE | none: ORACLE `a&b` is the literal 3-byte text. Lookahead `(?=A)B` constrains a prefix, not the same stretch (DOC, checkers.md 1.1-1.3) | `A & B` both match the same stretch whole; `~B` | [REGEX-BOOL-OPS], [CHECKERS] (mechanism landing dark), [CLASS-SETOPS] |
| macro-call (194; core/operators/bindings) | 1 | PARTIAL | `(?&name)` call with no arguments. RUN | macros take pattern parameters, defaults, `_`; the four rxt call forms take none (rxt_format.md 1.2) | none found |
| lookahead-obligation (196; core/patterns/lookaround) | 1 | BUILT | `(?=..)` `(?!..)` `(?<=..)` `(?<!..)`. RUN `pcrec 'a(?=bc)b' abc` match 0 2; `a(?=b)` also compiles under `--engine=dfa` | predicate: a condition outside never re-enters it; in a filter operand a lookaround reaching outside the stretch is a compile error (DOC) | n/a |
| label-dag (198; core/labels/rule) | 1 | PARTIAL | delivered group names `site.group`. RUN rxt `(?&site=w)` gives group `"site.word"` in out.c | label levels, gates, part labels over expressions; pcrec has one level: a site over a definition | none found |
| export-visibility (199; core/labels/export) | 1 | PARTIAL | rxt `export name,..` + delivering call `(?&site=name)` / `(?&=name)` / `(?&*=name)`. RUN | default nothing exported (both); predicate adds private/public, list as a door, walls | n/a (built form is rxt-level) |
| path-resolver (200; core/labels/rule/paths) | 1 | PARTIAL | `site.group` as an OUTPUT group name only. RUN `(?&site=w)-\k<site.word>` refused "invalid subpattern name" | a path `a.b.h` is READ in conditions/holes; in pcrec it is delivered, not readable in-pattern | none found |
| argument-labels (201; core/labels/rule/argument-place) | 1 | NONE | no arguments to label | n/a | with macro parameters |
| label-test (202; core/conditions/form) | 1 | NONE | `(?(<x>)..)` asks only "set?" and is unbuilt: RUN `pcrec '(?<x>a)(?(<x>)b\|c)' ab` "not implemented yet"; ORACLE accepts it | tests the label's TEXT against a set | [CONDITIONALS], [POSTFACT] |
| condition-record (203; core/conditions) | 1 | NONE | none | `(h: S, ...)` two-valued record, `!` of a test | as label-test |
| condition-placement (204; core/conditions/in-sequence) | 1 | PARTIAL | a callout `(?C1)` is the one zero-width user-run site. RUN `pcrec '(?C1)a'` compiles, `--emit-main` refuses to define the binding | a condition is a language test, a callout is user C code, VM only (registry row); no quantifier on a condition | [M4-CALLOUTS] (done), [POSTFACT] |
| lookahead-operator (205; core/patterns/lookaround/ahead) | 1 | BUILT | `^A` = `(?=A)`, `!^A` = `(?!A)`. RUN above; ORACLE `(?!(a))b` leaves the group unset, matching "`!^A` passes no labels" | `^A` is atomic as PCRE's; on a condition `^c` is c | n/a |
| match-so-far-zero (207; core/conditions/match-so-far) | 1 | NONE | `\K` resets the reported start only: RUN `pcrec 'a\Kb' ab` match 1 2. `\g<0>` re-runs the whole pattern, it does not read the text | `$0` is the text matched from the definition's start, as a value | [GROUP0], [GROUP-NUMBERS], [END-MARK-SURFACE], [POSTFACT] |
| bare-condition-hole (208; core/holes/bare-condition) | 1 | NONE | none | a condition alone in a hole | as label-test |
| explicit-case-at-place (216; core/holes/flags) | 2 | PARTIAL | `(?i:..)` / `(?-i:..)` at a place. RUN above | predicate widens the free and weak edges only; PCRE's inline flag scopes lexically | with char-edge-case-mark |
| numeral-range-set (221; core/values/number-domain) | 2 | NONE | none; ranges exist only as char classes | `<n`, `>=n` as sets of canonical numerals | none found |
| match-time-read (222; core/values/reads) | 2 | BUILT | backreference `\k<x>`, `\1`, `\g{-1}`. RUN `pcrec '(?<x>\d+)-\k<x>' 12-12` match 0 5, `12-13` nomatch; `(a)\1 --engine=dfa` refused "requires the VM engine" | `$y` reads the LABEL (last pass), `\k` the CAPTURE; `$y` is an rx so `$x & <5` composes; unset: never matches (PCRE: same for an unset group, DOC) | [BREF-SPAN] (cost side) |
| enumerate-finite (223; lib/builtin/enumerate) | 2 | NONE | none | a finite rx's strings in PCRE order | none found |
| lift-arrays (224; core/arrays/lift) | 2 | NONE | none | arrays are alternations, operations lift | none found |
| hole-count (225; core/holes/count) | 2 | NONE | none: `${..}` in a count is not supported. RUN `a{${n}}` with `--features named-groups,recursion,vars` compiles as a variable followed by literal text, not as a count (DOC reading of vars.md section 1 for why) | a count hole, one copy per value | none |
| hole-class (226; core/holes/class) | 2 | NONE | none (`[${n}]` compiles as literal bytes, RUN) | class-member, negated and range-end holes | none |
| hole-value (227; core/holes/value) | 2 | PARTIAL | pcrec `${name}` / `${name:-w}` caller variable (vars.md) | the pcrec value arrives at MATCH time as the caller's bytes; the hole is an expression over reads at compile time | none |
| arithmetic (228; core/values/arithmetic) | 2 | NONE | none | `math.add/sub/mul/mod` | none |
| runtime-compare (229; core/values/computed-labels) | 2 | NONE | none as a pattern construct; user C in a callout with the span helpers (`rx_u64`, `rx_in`) is nearest (DOC, [SPAN-HELPERS]) | a computed value either side of `:` | [SPAN-HELPERS], [POSTFACT] |
| defaults-optional (231; core/conditions/defaults) | 2 | NONE | none | `h = v` and `?:` | none |
| joint-tuples (232; core/values/tuples) | 2 | NONE | none | tuples in dictionary order | none |
| label-array (233; core/labels/labels-vs-captures/array-vs-passes) | 2 | NONE | none: ORACLE one capture slot holds only the last setting | `@h`, `@h[k]`: every setting in order | none |
| group-questions (234; lib/counting) | 2 | NONE | none | `some`, `count`, `exactly` over the array | none |
| symbol-params (236; core/operators/bindings/label-variables) | 2 | NONE | none | symbol parameters `->a` | with macro parameters |
| reference-params (237; core/operators/bindings/reference) | 2 | NONE | none | label reference parameters `<-date` | with macro parameters |
| map-value (238; core/modules/map) | 2 | NONE | none (rxt `lib` gives a flat name lookup, no map value) | `{a = A}`, `.`, `[key]` | none |
| atomic-with-conditions (241; core/patterns/atomic) | 2 | PARTIAL | `(?>..)` and possessives. RUN `pcrec 'a(?>b+)' ab --engine=dfa` match 0 2; `a++b` on `aab` match 0 3 | the atomic part is built; a condition inside it has no twin (conditions are NONE) | with label-test |
| hole-name (249; core/holes/name) | 3 | NONE | RUN `pcrec --features named-groups,recursion,vars '(?<${n}>a)'` refused "subpattern name expected" | the group-name hole | none |
| hole-option (250; core/holes/option) | 3 | NONE | none | the option hole | none |
| group-numbers (251; core/labels/numbers) | 3 | PARTIAL | numbered captures `\1`, `\g1` built. `(?<0>a)`: ORACLE error 144, RUN pcrec "subpattern name expected" | predicate reads a number as a label (`$1`), refused when ambiguous; `(?<N>..)` writing slot N is a plan row | [GROUP-NUMBERS], [BRANCH-RESET] (`(?\|` is unbuilt: RUN "not implemented yet") |
| metadata-index (252; core/values/metadata) | 3 | NONE | none | `X.a.index` | none |
| single-value-functions (253; core/values/functions) | 3 | NONE | none | `left_of`, `length_of` over enumerations | none |
| lib-wrappers (256; lib/modifiers, lib/search) | 3 | PARTIAL | the library mechanism: `lib "defs.rxt"` + `(?&name)` (RUN). No shipped wrapper bodies | `padded`, `quoted`, `contains`... are parameterised macros written in the language | with macro parameters |
| lib-counted (257; lib/modifiers/padded-to) | 3 | NONE | needs parameters and count holes | n/a | with macro parameters, hole-count |
| lib-control (258; lib/control/when) | 3 | NONE | `when` needs conditions and parameters | n/a | with label-test |
| lib-derived (259; lib/modifiers/any-case) | 3 | PARTIAL | `any_case` is `(?i:..)` (RUN above); `range`, `every`, `length`, `month_numbered` have none | the rest need numeral sets, arrays, group questions | with numeral-range-set |

## 2. Table B: mechanisms with no pattern spelling (11)

| block (line) | pcrec has the mechanism? | evidence |
|---|---|---|
| syntax-graph (179) | PARTIAL: pcrec's parse tree and IR exist for PCRE text; the widened leaf and region nodes are [CHECKERS] work | DOC (building_blocks.md section 4, "four category-1 blocks exist today") |
| priority-nfa (181) | YES | DOC (same); RUN `pcrec 'a{2,3}' aaa --engine=dfa` compiles a DFA |
| subset-dfa-min (185) | YES | as priority-nfa |
| tag-edges (186) | NO: captures run on the VM; the DFA takes `--no-captures` only. RUN `pcrec '(a)b' ab --engine=dfa` refused "requires captures; pass --no-captures". | [ENG-TDFA] |
| tagged-dfa-registers (193) | NO | [ENG-TDFA] |
| kind-check (182) | NO (predicate-specific place/kind table) | DOC |
| lockstep-or-lazy (218) | NO | DOC; [CHECKERS] |
| back-to-text (220) | NO: pcrec prints no pattern text; its query surfaces are `--emit-ir`, `--emit-facts`, `--explain` | RUN `pcrec --help` |
| operand-context-check (197) | NO | DOC |
| label-domain (230) | NO; `--emit-facts` prints pattern facts (necessary bytes, anchors), not label value sets | RUN `pcrec --help` lists it; DOC |
| label-test-in-product (195) | NO: the checker product is landing dark ([CHECKERS] U2c..U2e, plan status 2026-12-04) | DOC (plan row) |

## 3. Differences worth keeping in one place (ORACLE or RUN unless marked DOC)

- A subroutine call leaves the caller's capture alone: ORACLE `(?<x>\d+)-(?&x)` on `12-34` gives capture x = `0 2` while the whole match is `0 5`. The predicate's label reference is a different act (it also READS), so "x parallels `(?&x)`" holds for the pattern placed, not for what a read returns.
- A backreference reads the capture's text: ORACLE `(?<x>\d+)\k<x>` on `1212` matches `0 4`. pcrec agrees (RUN) and needs the VM (RUN `--engine=dfa` refusal).
- Duplicate group names are an error in PCRE2 (ORACLE error 143) and in pcrec (RUN, "write (?J) before this declaration"); the predicate allows two groups of one name by rule (core/labels/one-rule, DOC). `(?J)` is built in pcrec (RUN `(?J)(?<h>a)|(?<h>b)` on `b`).
- A group number as a name: both refuse `(?<0>a)` (error 144, ORACLE; pcrec RUN); the wordings differ (D26 tier, not a finding).

## 4. Plan rows seen (scripts/entry -l 1, 2026-12-04)

[LABEL-GROUP-PROPER], [REGEX-BOOL-OPS], [GROUP0] (+ [GROUP0-DFA-VARIABLE]), [GROUP-NUMBERS], [END-MARK-SURFACE], [POSTFACT], [BREF-SPAN], [CHECKERS], [COND-FAMILY], [ENG-TDFA], [CLASS-SETOPS], [CONDITIONALS], [BRANCH-RESET], [SPAN-HELPERS], [M4-CALLOUTS] (done), [VAR] (module `vars`).

## 5. Not a pattern piece (program-level; NO twin judgement)

One line each; the building block and what it is.

- expression-parser (177): the predicate program's text, statements, bindings, precedence.
- compile-error-refusal (178): the compile error and the under-construction error.
- state-cap-behaviour (188): the restriction mechanism, a program states what it may compile into (`lib/builtin/options/restrictions`).
- mode-driver (191): WHOLE, SEARCHED, FIND-ALL, how the caller asks.
- vm-engine (214), vm-checker-call (215): the VM opt-in a program specifies.
- file-options (217): `options.on(..)`/`options.off(..)` over named options.
- warning-framework (240), form-keyed-warnings (254), last-placement-warning (255): named warnings and their selectors.
- module-import (239): `import`, binding lists, `{*}`, exports.
- emptiness-equivalence (219): `assert`, is a set empty, are two equal.
- effects-capture (206), effects-capture-array (235): what the caller receives as captures.
- runtime-param (261): `param(rx)`, an rx the caller supplies at run time.
- lib-natives-compile-time (260): `join`, `records`, `file_text` (file input), `each`, `pattern`.

## 6. The "no block" pieces (110, not rows)

24 section headings and 5 principles of method name nothing to twin. 12 are "under construction" with nothing defined (core/operators/bindings/macro-types, lib/builtin/eval, lib/modifiers/limited, ...). 65 are parked ideas, not in the language; on their trigger each extends a named block. Two of them have a PCRE spelling worth noting for the owner: parked/ideas/non-atomic-ahead (the PCRE form `(?*..)`, registry row built, RUN `pcrec '(?*a)'` under `--features all` is a registry row marked built) and parked/ideas/lookbehind-operator (rx text `(?<=..)` is built). The ruled no-go-back point `::` (core/patterns/no-go-back), a piece inside the `core/patterns/atomic` mapping, is PCRE's `(*SKIP)`, which pcrec refuses by name (RUN) and `--list-verbs` marks `never`.

# Part 2: pcrec to predicate (lane revcensus)

The REVERSE census (lane revcensus, 2026-12-04), asked by the owner's remark of the same day (docs/dev/pred/from_main.md M-12, verbatim): "another interesting point is that there are features in pcrec that have no home in predicate yet like run time variables". Part 1 took every predicate piece to its pcrec twin; this part takes every pcrec feature to its predicate HOME: the spelling or mechanism that expresses it, "partial: what is missing", or "none". It rules nothing and orders nothing. The goal behind it is ONE root for both (shared-root, M-11), so it also lists every SPELLING CLASH. Same labels as Part 1: RUN (I ran it; `build/pcrec --features all --pattern 'P' -o OUT.c`, abbreviated `pcrec P`, main tree build of 2026-12-03), ORACLE (none needed: no PCRE2 fact is asserted in this part), DOC (reading only; predicate cites are `core.md` / `library.md` / `parked.md` under docs/design/predicates/, and `building_blocks.md` under docs/dev/pred/, by line).

## Premise test and population

`build/pcrec --list-syntax | grep -v '^#' | wc -l` prints 144: the registry has 144 rows (116 built, 11 unbuilt, 17 with `built` = `-`: 11 base-grammar rows and 6 rejected rows). By kind: esc 54, group 63, verb 16, class-bracket 3, quant-suffix 4, bare 4. By module: 21 module values (the 20 feature modules of cli.md 1.17¶3 plus `code-c`), 127 rows carry a module. `build/pcrec --list-families` prints 114 families. `--list-verbs` has 50 rows (31 upper-case, 19 lower-case), a separate table of verb names, not counted in the 144. There is no `--list-modules`; the module column is the list (cli.md 1.17¶3). Rows with a module but built = `unbuilt` (11): `\N{U+0041}`, `\R \X \C \cX \o{101}`, `(?#`, `(?|`, `(?(`, `(?[`, `(*ACCEPT)`.

Not rows of the registry but pattern features: the base grammar (literals, `.`, `[...]` classes, `* + ? {n,m}` and the lazy `?`, `|`, option-free groups; pattern_language.md section 5). They are table P's last row.

## How "home" is read here

The predicate language says an rx literal `/.../` "is full PCRE under its file's program options ... the predicate language adds one form inside it, the hole `${...}`, and nothing else; everything else in a literal is the regex language of pcrec itself" (core.md:299-303). So a pcrec PATTERN construct has, by that clause, a predicate home in a literal, unless the predicate docs narrow it. Status values used in the tables:

- HOME: carried by the literal clause with no stated narrowing.
- PARTIAL: carried, but the predicate docs narrow, refuse or leave unstated something (named in the row), or the feature has a second half (an option, a caller side) with no spelling.
- NONE: no predicate piece expresses it.

A HOME status says the predicate documents carry it, not that anything is built (predicate is design only today).

## NO-HOME LIST (for the owner to discuss; one line each)

Pattern features whose spelling or feature has no predicate home:

1. Runtime variables `${name}` and its operators (module `vars`, 1 registry row): the spelling is TAKEN by the compile-time hole (core.md:313), so a literal containing it means something else; the nearest piece is `param(rx)` (library.md:911, a reading, "how it is passed is not settled"), which lacks the operators, the UNSET refusal and literal-bytes matching. A home would be a caller-supplied value fixed per match; with the 'matched as bytes, never as syntax' rule either kept or replaced by `param`'s validate-against-an-rx.
2. Substitution templates (`--subst`, `$n ${n} $name $& $` $' $_ $$ ${!var}`, module `subst`, `subst-extended`, `subst-pcrec`; subst_api.md section 2): the predicate language has no render or replace element; a home would be an output-side piece over a match's labels or captures.
3. Match-time budgets and give-ups (`--step-budget`, `--work-budget`, `PCREC_ERR_STEPS`, `PCREC_ERR_WORK`, `PCREC_ERR_UNSET_VAR`, limits.md section 2): predicate modes answer HOLDS / FAILS / matches (core.md:221) with no third "gave up" answer; a home would be a stated give-up outcome of a mode.
4. The start offset and anchored match-here entries (`<prefix>_match`, `_match_caps`, `startpos`, the `_in` working-storage entries; match_api.md sections 3, 9, 10): predicate has no per-call position or caller-supplied buffer; a home would be a position argument to a mode.
5. Not a no-home item but its mirror: eleven registry rows are UNBUILT in pcrec (branch reset, conditionals, comments, extended classes, `\R \X \C \cX \o{}`, `\N{U+..}`, `(*ACCEPT)`). The predicate would carry them through the literal clause once built, and two predicate designs already LEAN on forms pcrec lacks or refuses: `(?|` (unbuilt) and `(*SKIP)` (refused); see "Predicate pieces that lean on pcrec features".
6. The `.rxt` test machinery (`expect`, `mc`, `under`, `provenance`, `oracle`, `variant`, `ext`, `tag`, `vocabulary`, the `analysis` bundle; rxt_format.md sections 1.5-1.12, 3): predicate has example lines in its docs but no test-block format; `assert` (library.md:854) is a compile-time check of sets, not a harness. A home would be a test-expectation statement over a program.
7. Introspection and listings (`--emit-ir`, `--emit-facts`, `--explain`, `--list-*`, `--probe-ask`, `--count-groups`, `rx_info`, stamps, match_api.md section 6): predicate's `back-to-text` (building_blocks.md:220) prints the form as text; nothing exposes engine decisions or facts to a program or caller.
8. Optimization and size axes (`-f...`/`-fno-...` flags, `--tune`, `--memfn`, `--part-*`, `--unroll`, `--size-cap`, `--max-*-states`, `--warn-emit-bytes`; tuning.md, limits.md section 8): predicate has the restriction MECHANISM (library.md:311-350, "a limit ... has no spelling yet (asked)") but none of the axes; per the owner's flag ruling these answer identically, so a home would be named restrictions or targets only.
9. The module gate `--features LIST` (`std1`, `all`, `none`; cli.md 1.17): predicate literals are "full PCRE", with no statement of which pcrec modules a literal may use; a home would be a program statement choosing the modules its literals draw on.
10. Emission controls (`-p` prefix, `--emit-main`, `-o`, `--emit-support`, the `.rxt` `target` line): the predicate program states a final pattern (`return`, library.md:163) but not an artifact's name or shape.
11. The measurement/analysis data surfaces (`analysis` bundles, `pcrec-analyze`, `measure_store/`, `oracle_store/`): none; they feed optimization and tests, not patterns.
12. Encoding as a program choice (`-e byte|utf8`, `-futf-check`, the start-offset boundary rule, match_api.md section 9; K05): the predicate says the encoding question is "not settled" (core.md:348) and positions are "bytes or characters, open" (library.md:695); a home would be a program option beside the five.
13. User-written embedded code in rx text (`(?C`c: ...`)`, `--allow-code`, `--code-header`; K12): refused in a literal inside a larger program (core.md:322); the library's blessed callouts (core.md:3659) are not a caller's; a home would be a trusted-code statement, which pcrec keeps invoker-only.

Features with a home that is PARTIAL (each is table P or K below): `\G`, `\K`, `(*UCP)/(*UTF)`, subroutine calls and recursion, callouts and embedded code, inline modifiers (as program options), `(*ACCEPT)`; caller-side: captures, engine choice, encoding/UCP, budgets at compile time, `.rxt` definitions and `export`, `lib`, library entry.

## SPELLING CLASHES (same text, different meaning, or same meaning at a different time)

1. `${...}`. pcrec: a MATCH-TIME caller variable, bytes matched literally, never syntax (vars.md section 1; RUN `pcrec --features vars 'a${p}b'` compiles, without the module it is refused "${...} requires module 'vars'"). Predicate: a COMPILE-TIME hole placed as `(?:X)` (core.md:313; building_blocks.md hole-pattern 190). The same text `a${p}b` is legal on both sides and means different things (caller bytes at match time versus the pattern or label `p` at compile time); nothing refuses it. Also pcrec's operators `${p:-w}`, `${p:+w}`, `${p:?w}`, `${!p}` have no predicate reading. The predicate exempts `\Q..\E` and a `(?x)` comment (core.md:313); RUN `pcrec '\Qa${b}\Ea${b}'` compiles under `--features all`, and `(?x) a # c ${p}` also compiles (the comment case), so both sides appear to agree on those two exemptions (the predicate side DOC).
2. `${n}` `${name}` `$n` `$name` `$0` `$&` in a substitution TEMPLATE (subst_api.md section 2): a group's text, rendered AFTER the match. Predicate: `$x` is the match-time read of a LABEL (core.md:1081-1090, building_blocks.md match-time-read 222), `$0` the match SO FAR (core.md:1749, match-so-far-zero 207), `${...}` a hole. Same names, read at different times and from a different thing (a label's last pass versus a captured group). `${!name}` is the template's spelling of a caller variable (subst_api.md section 2¶3).
3. `(?&name)`. pcrec: PCRE's call into the (first) group of that name, or a call to a named `.rxt` definition (rxt_format.md 1.2; RUN `pcrec '(?<name>a)(?&name)'` and `(?(DEFINE)(?<x>a))(?&x)` compile). Predicate: PCRE's call inside a literal, but a BARE label in pattern position is `pattern(x)` (library.md:176-194), which "shares three things with `(?&x)`" and differs in two: an explicit flag where it is used reaches it, and two groups of one name give the UNION of their patterns where PCRE's call takes the first. A name has one kind in a scope (library.md:191, one-kind-per-name). So `(?&x)` and a bare `x` place "the same" group differently.
4. `(?<_x>...)`. pcrec: an ordinary named group (RUN `(?<_x>a)` compiles). Predicate: a name starting with `_` is PRIVATE and removed from exports (core.md:304-308; library.md:138-146). Same text, a naming convention that changes what is delivered.
5. `\k<x>` against `$x`. pcrec `\k<x>` reads the CAPTURE (carried, PCRE's); predicate `$x` reads the LABEL (last pass's own value) (core.md:1081-1096). Different spellings, overlapping act, different answers on a loop (Part 1 section 3, RUN `3;;`). Listed because the owner's shared-root example was exactly "$x as a backreference" (M-10).
6. `site.group` as a delivered group NAME (pcrec `(?&site=name)` gives groups named `site.word`, rxt_format.md 1.2, match_api.md section 5.5; RUN `(?<a.b>x)` is refused "missing closing >") against a predicate PATH `a.b.h` that is READ (core.md:635, 1484). Same dotted shape; one is an output name that cannot be written in a pattern, the other an expression.
7. `^`. pcrec: always the anchor (the pattern is always rx text). Predicate: `^A` is the lookahead operator OUTSIDE rx text and the anchor inside (core.md:541-557). Resolved by the crossing rule, so no clash inside one pattern; listed because a shared parser must know which side it is on.
8. `$` then `{`. In a pcrec pattern with module `vars` on, `${` is a variable; in a predicate literal it opens a hole and the literal `$` then `{` must be written `$\{` (core.md:313). A pcrec pattern that today means "end of line then `{`" under the default features changes meaning when the module is on (pcrec side: vars.md section 2, "a lone `$` is unchanged ... `${` becomes a variable only with the module enabled").

## Counts

Registry rows 144 = table P's 25 feature groups (G01..G25), summing 144 rows; by predicate status (rows): HOME 88, PARTIAL 56, NONE 0 (a pattern construct has a literal home by core.md:299-303; what has no home on the pattern side is the SPELLING of `${name}`, clash 1, and the tail of the NO-HOME LIST). Table K (caller-facing features, 22): HOME 1, PARTIAL 12, NONE 9. The built-in-pcrec status is the registry's `built` column (116 built, 11 unbuilt, 17 not applicable). The two tables' tallies are stated under each.

## Table P: pattern features (144 registry rows in 25 groups)

Columns: group (registry row syntaxes) | rows: built / unbuilt / n.a. | predicate home | clash | differences and notes (DOC unless RUN is marked).

| group | rows b/u/- | home (status) | clash | notes |
|---|---|---|---|---|
| G01 simple escapes: `\a \e \f \n \r \t \x41 \0` (8; `\0` is module backrefs) | 1/0/7 | the literal (core.md:299) HOME; also in strings only the string escapes of core.md:333-357 | none | n/a |
| G02 anchors `^` `$` (2, base) | 0/0/2 | the literal HOME | `^` is also the operator `^A` outside rx text (clash 7); `$` before `{` (clash 8) | n/a |
| G03 groups `(?:...)`, capturing `(a)` (2, base) | 0/0/2 | the literal HOME; `(?:X)` is also what a hole places (core.md hole-pattern) | none | a group in rx text is a LABEL, and a CAPTURE only in a one-literal program, in a composed program only where `capture(...)` asks (core.md:1087-1090, library.md:998); pcrec delivers every group by default (K02). Under `n`, plain `( )` is no capture (library.md:262) |
| G04 character classes: `\d \D \s \S \w \W \h \H \v \V \N` and `[[:alpha:]]` (12) | 12/0/0 | the literal HOME; library parts `rx.digit`, `rx.letter` (follows the program UCP setting, library.md:949-950) | none | predicate adds class-member holes (Part 1 hole-class); `\N{name}` is a rejected row (G25) |
| G05 assertion escapes `\b \B \A \Z \z \G` (6) | 6/0/0 | `\b \B \A \Z \z` the literal HOME; `\G` PARTIAL: refused inside a larger program (core.md:321) | none | `anchored` is the macro `/\A(?:..)\z/` (library.md:641): predicate itself relies on `\A`/`\z` |
| G06 `\K` (1) | 1/0/0 | PARTIAL: refused in a literal inside a larger program "until their predicate meaning is defined" (core.md:321); fine in a one-literal program | none | pcrec resets only the reported start (RUN `a\Kb` on `ab` gives 1 2, Part 1); predicate has `$0`, a read, no reset |
| G07 quoting `\Q \E` (2) | 2/0/0 | the literal HOME | `${` exemption inside `\Q..\E` stated on both sides (clash 1) | n/a |
| G08 Unicode properties `\p{L}` `\P{L}`, `\N{U+0041}` (3) | 2/1/0 | the literal HOME | none | positions "per the encoding mode (bytes or characters, open)" (library.md:695); encoding choice is K05 |
| G09 `(*UCP)` `(*UTF)` `(*UTF8)` (3, module ucp) | 3/0/0 | PARTIAL: a start-of-pattern verb in the literal; predicate docs mention "the program's UCP setting" (library.md:950) but the option list has five names with no UCP or UTF (library.md:299); nothing says what a start-of-pattern verb does in a literal placed inside a larger program | none | DOC grep of core/library/parked for `(*UCP)` and `(*UTF` finds no hit |
| G10 backreferences: `\k<name>` `\g{-1}` `(?P=n)` `\1`..`\9` (12) | 12/0/0 | the literal HOME; plus the predicate read `$y` (match-time-read 222) | clash 5 (capture versus label) | a name in `\k<${n}>` may be a hole (core.md:313); numbers are local to each literal (core.md:1749); pcrec needs the VM (RUN `(a)\1 --engine=dfa` refused, Part 1), predicate "the build decides" (building_blocks.md match-time-read) |
| G11 subroutine calls and recursion: `\g<1> \g'1' \g<0> \g<01> \g'0' \g'01'`, `(?P>n)`, `(?&name)`, `(?R)`, `(?0)`, `(?00)`, `(?1)`..`(?10)`, `(?01)`, `(?+1)`..`(?+2)`, `(?-1)`..`(?-10)` (35) | 35/0/0 | PARTIAL: inside a literal by the literal clause; the label-level form "recursion: under construction" (library.md:197, parked.md:646-652); the root `(?R)`/`(?0)`/`\g<0>` is not stated for a literal placed inside a larger program (DOC grep: no hit in core/library/parked) | clash 3 (`(?&name)` against a bare label) | pcrec calls are VM-only; a call leaves the caller's capture alone (Part 1 section 3); predicate `pattern(x)` refuses a group "that refers outside itself (a backreference, a call)" (library.md:186) |
| G12 `(?(DEFINE)(?<w>a))` (1) | 1/0/0 | the literal HOME; the binding `name := /.../` is the language-level twin (core.md:3036) | none | pcrec: the body never runs where written (RUN `(?(DEFINE)(?<x>a))(?&x)` compiles) |
| G13 named groups `(?<name>)`, `(?'name')`, `(?P<name>)` (3) | 3/0/0 | the literal HOME: "a group name in rx text is a label" (core.md:304) | clash 4 (`_` names) | the group-name hole (hole-name 249) is predicate-only; duplicate names need `(?J)` on both sides (Part 1 section 3) |
| G14 lookaround: `(?=` `(?!` `(?<=` `(?<!` `(?<*` `(?*` and the 12 alpha spellings `(*pla:` .. `(*non_atomic_positive_lookbehind:` (18) | 18/0/0 | the literal HOME; operators `^A`, `!^A` for lookahead (core.md:541); lookbehind "has no operator for now", rx text writes it (core.md:273, 545) | none | `(?<=a+)b` is refused by pcrec (RUN: "every alternative of a lookbehind must have a bounded length"); predicate zero-count lookbehind rules are M-5/M-6 |
| G15 atomic and possessive: `(?>`, `a*+ a++ a?+ a{1,2}+` (5) | 5/0/0 | the literal HOME; `atomic(X)` is the library macro `/(?>${X})/` (library.md:538, core.md:471) | none | n/a |
| G16 callouts `(?C1)` and embedded code `(?C`c: ...`)` (2) | 2/0/0 | PARTIAL: refused in a literal inside a larger program (core.md:322); allowed only in a one-literal program (core.md:1095); library "blessed callouts" are library-internal C (core.md:3659); `sys.eval` is an idea on record (library.md:215) | none | the caller's side (binding `rx_callout_<n>`, `--callout`, `--allow-code`) is K11 and K12 |
| G17 inline modifiers `(?) (?-i) (?^) (?J) (?U) (?a) (?i) (?m) (?n) (?r) (?s) (?x)` (12) | 12/0/0 | the literal HOME for all twelve ("a literal's flags are the ones it writes", core.md:361); PARTIAL as PROGRAM options: only `i m s x n` named (library.md:299); "options beyond the five (`xx`, `J`, `U`) not ruled" (library.md:264) | none | `(?^)`: predicate marks it `fixed`, "only because pcre does" (core.md:2777); `(?a)`, `(?r)`: no predicate statement |
| G18 `(?#...)` comment (1) | 0/1/0 | the literal HOME | none | UNBUILT in pcrec (RUN `(?#c)a` "enabled but not implemented yet"); `#` rules at both levels, core.md:319 |
| G19 branch reset `(?|...)` (1) | 0/1/0 | the literal HOME; numbering rule core.md:1749 | none | UNBUILT in pcrec (RUN refused); the predicate's `rx.repeat` is WRITTEN with it (core.md:2595; library.md:975): see "Predicate pieces that lean on pcrec features" |
| G20 conditional groups `(?(1)a\|b)` (1) | 0/1/0 | the literal HOME ("a conditional group" reads PCRE's capture, core.md:1094) | none | UNBUILT in pcrec (RUN refused); predicate's own conditions are Part 1's label-test |
| G21 extended classes `(?[[a]&&[b]])` (1) | 0/1/0 | the literal HOME when built | none | UNBUILT (RUN refused); `&` is "PCRE's literal `&`" in rx text (core.md:316), and the language-level `A & B` is different (Part 1 checker-product) |
| G22 `(*ACCEPT)` (1, module verbs) | 0/1/0 | PARTIAL: refused in a literal inside a larger program (core.md:321) | none | UNBUILT (RUN "requires module 'verbs'"); `--list-verbs` marks COMMIT PRUNE SKIP THEN MARK `never`, FAIL `planned` |
| G23 misc escapes `\R \X \C \cX \o{101}` (5) | 0/5/0 | the literal HOME when built | none | all five UNBUILT (RUN `\R`, `\X` refused "enabled but not implemented yet") |
| G24 `${name}` caller variable (1, module vars) | 1/0/0 | PARTIAL: `param(rx)` (library.md:911; building_blocks.md runtime-param 261) | clash 1 (the SPELLING has no home; the feature has a partial one) | see NO-HOME LIST 1 and K13 |
| G25 rejected spellings `\N{name}` `(?PX)` `(?Cx)` `(?q)` `[[.a.]]` `[[=a=]]` (6) | 0/0/6 | HOME: the literal reaches pcrec's own refusal; `compile-error-refusal` (building_blocks.md:178) | none | RUN each refuses; D26 tier, wording not compared |
| base grammar, not registry rows: literal characters, `.`, `[...]`, `* + ? {n,m}` and lazy `?`, `\|`, groups (pattern_language.md section 5) | n/a | the literal HOME; predicate `..`, `\|` and postfix operators are its own spellings (Part 1 pattern-combinators) | none | count holes `{${n}}` are predicate-only (Part 1 hole-count) |

Tally of table P (registry rows): HOME 88 = G01 8, G02 2, G03 2, G04 12, G05 5, G07 2, G08 3, G10 12, G12 1, G13 3, G14 18, G15 5, G18 1, G19 1, G20 1, G21 1, G23 5, G25 6; PARTIAL 56 = G05 `\G` 1, G06 1, G09 3, G11 35, G16 2, G17 12, G22 1, G24 1; total 144.

## Table K: caller-facing features that are not pattern syntax (22)

Predicate homes among the PROGRAM pieces are cited by their lib/ or core/ name; "program options" are `sys.options.on/off` (library.md:248-310), "restrictions" library.md:311-350.

| id | feature (pcrec spelling) | built in pcrec | predicate home | clash | differences and gaps |
|---|---|---|---|---|---|
| K01 | match entry points and modes: `<prefix>_search`, `_match`, find-all iterator `_next` (match_api.md section 3; `mc` count) | yes | HOME for the three modes: WHOLE, SEARCHED, FIND-ALL (core.md:221, building_blocks.md mode-driver 191) | none | WHOLE = anchored whole-subject; pcrec's `_match` is "match here" at an offset with no end requirement (match_api.md 3.2): different. Start offset and working storage: NONE (NO-HOME 4) |
| K02 | captures delivered to the caller (`caps`, `rx_info` groups, named-group index `groups[]`, `--no-captures`, `--count-groups`; match_api.md section 5) | yes (VM; DFA only with `--no-captures`) | PARTIAL: `capture("name")` on a set (library.md:998-1010), effects-capture (building_blocks.md:206) | none | predicate makes a capture only where asked (core.md:1087); pcrec delivers every group by default and `--no-captures` is the opt-out: the default is inverted. Array form of captures is category 2 (effects-capture-array 235) |
| K03 | composition and delivery: `(?&site=name)`, `(?&=name)`, `(?&*=name)`, rxt `export` (rxt_format.md 1.2; match_api.md 5.5) | yes | PARTIAL: label export lists, `sys.export` (library.md:138-150), label paths (core.md:1233-1331), export-visibility 199, label-dag 198 | clash 6 | predicate adds private/public and gates; pcrec has one level, a site over a definition (Part 1 label-dag) |
| K04 | `.rxt` definitions and file structure: named blocks, `lib "f"` with sha256 pin, `include`, `target`, `config` (rxt_format.md 1.1, 1.3) | yes | PARTIAL: bindings `name := ...` (core.md:3036), `sys.import` with pinned sha256 (library.md:110-128), `return` (library.md:163) | none | no `include` of blocks, `target` with several configs, or `config` bodies in predicate; imports are by name selector, "never an arbitrary path" |
| K05 | encoding: `-e byte\|utf8`, `(*UTF)`, `-futf-check`, startpos boundary (cli.md 1.7; match_api.md section 9) | yes | NONE as a program option: "follows the encoding question, not settled" (core.md:348), "bytes or characters, open" (library.md:695) | none | a home would be a program option next to the five (library.md:299) |
| K06 | case folding `-i` and `--ucp` (cli.md 1.8, 1.9) | yes | PARTIAL: `case-insensitive` option is the WEAK `i` (library.md:248-262); UCP "setting" cited (library.md:950) with no option name | none | predicate's `i` is "weak": applies only to literals, never to a literal's explicit flags; `-i` folds the whole pattern (CLI `-i` is closer to an explicit `i`; DOC) |
| K07 | engine choice `--engine=dfa\|vm\|auto`; a refused request (cli.md 1.13; tuning.md 2.11) | yes | PARTIAL: the `vm` restriction switch, "a program may specify whether VM is allowed", default no (library.md:322-338; building_blocks.md vm-engine 214, vm-checker-call 215) | none | pcrec default is `auto`, predicate default per entry: a predicate program takes "VM not allowed" (library.md:329); names are placeholders |
| K08 | compile-time size and work caps: `--max-nfa-states`, `--max-dfa-states-goto`, `--max-subset-elems`, `--max-emit-bytes`, `--size-cap`, `--warn-emit-bytes` (limits.md sections 3, 8) | yes | PARTIAL: the restriction mechanism and `state-cap-behaviour` (building_blocks.md:188); "a limit ... have no spelling yet" (library.md:347) | none | n/a |
| K09 | match-time budgets: `--step-budget`, `--work-budget`, give-up codes (limits.md sections 2, 3.1) | yes | NONE (NO-HOME 3) | none | a give-up has no mode outcome in the predicate |
| K10 | optimization axes `-f...`, `--tune`, `--memfn`, `--part-*`, `--unroll`, `-fmemfn-simd`, `--target` CPU (tuning.md; cli.md 1.14-1.16, 1.24) | yes | PARTIAL: restriction TARGETS are "a named bundle of options" with placeholder names such as `simd-dfa` (library.md:311-318); no axis | none | answers are identical across axes (tuning.md section 1); a home would be targets only |
| K11 | callout caller side: `rx_callout_<n>`, `--callout N:ATTRS`, `--list-callouts`, firing classes, span helpers (match_api.md section 11) | yes | PARTIAL: callouts refused in larger programs (core.md:322); blessed callouts (core.md:3659); `sys.eval` idea (library.md:215) | none | the predicate's user-C site is a library author's, never a caller binding |
| K12 | embedded code `(?C`c:...`)`, `--allow-code`, `--code-header`, `code-header` line (match_api.md 11.9; cli.md 1.22) | yes (invoker-only) | NONE for user-written code in rx text (refused in a larger program, core.md:322); blessed callouts are the library's | none | a home would be a trusted-code statement; pcrec makes it invoker-only, never file-enabled (rxt_format.md 1.1¶2) |
| K13 | runtime variables: `${name}` and operators `- :- + :+ :?`, `${!name}`, `rx_var`, `rx_iter_vars`, UNSET refusal `PCREC_ERR_UNSET_VAR`, `rx_info.vars` (vars.md) | yes (VM only) | PARTIAL: `param(rx)` (library.md:911), runtime-param (building_blocks.md:261, depends on match-time-read) | clash 1, 2 | param is "an rx whose string the caller fixes per match, read-only, validated against rx"; pcrec's value is bytes matched literally, never an rx; no defaults or UNSET operators; `param`'s passing is "not settled" |
| K14 | substitution templates `--subst`, `--emit-support`, `rx_iter_vars` for templates (subst_api.md) | yes (module subst, subst-extended, subst-pcrec) | NONE (NO-HOME 2) | clash 2 | a render element; "A rewrite" in library.md:559 is a loop template, not a substitution |
| K15 | the library entry: `pcrec_compile`, `pcrec_options`, `pcrec_output`, `pcrec_error` (match_api.md section 8) | yes | PARTIAL: "the compile entry compiles [`return`'s pattern] when present, else an exported name an option chooses" (library.md:171-172) | none | predicate defines what a program compiles to, not the entry's options or errors |
| K16 | introspection: `--emit-ir`, `--emit-facts`, `--explain`, `rx_info`, stamps (cli.md 2.10-2.12; match_api.md section 6) | yes | PARTIAL: `back-to-text` prints the form (building_blocks.md:220, category 2 block); nothing for facts or engine decisions | none | NO-HOME 7 |
| K17 | listing and probe surfaces: `--list-syntax/-families/-verbs/-limits/-axes/-schema/-source/-callouts/-cpu-targets`, `--probe-ask`, `--count-groups` (cli.md section 2) | yes | NONE | none | the registry is what a shared root would give both sides (NO-HOME 7) |
| K18 | module gate `--features`, `std1`, `requires module 'X'` (cli.md 1.17, 3.4) | yes | NONE (NO-HOME 9); the refusal itself reaches the predicate by `compile-error-refusal` (building_blocks.md:178) | none | a literal's unbuilt construct is refused with pcrec's message |
| K19 | diagnostics: exit codes, class tags, compatibility tiers, warnings (cli.md section 3; D26) | yes | PARTIAL: `warn.off/on/error` with selectors, named warnings (library.md:227-247; building_blocks.md warning-framework 240) | none | pcrec has no named-warning selectors; its diagnostics carry class tags (cli.md 3.2) |
| K20 | emission controls: `-p`, `--emit-main`, `-o`, the `.rxt` `target` prefix (cli.md 1.2, 1.6, 1.10) | yes | NONE (NO-HOME 10) | none | n/a |
| K21 | test machinery: `.rxt` expectations, `mc`, `under`, `provenance`, `oracle`, `variant`, `ext`, `tag`, `vocabulary` (rxt_format.md 1.5-1.12, 3) | yes | NONE (NO-HOME 6); the predicate docs' own WHOLE/SEARCHED/FIND-ALL example lines are documentation, run by hand | none | `assert.*` (library.md:858) is a compile-time set check |
| K22 | analysis data: `analysis` bundles, `pcrec-analyze`, `measure_store/`, `oracle_store/`, `--analysis`, `--measures` (rxt_format.md 1.10; findings.md; measures.md) | yes | NONE (NO-HOME 11) | none | optimization inputs, not patterns |

Tally of table K (counted from the rows): HOME 1 (K01); PARTIAL 12 (K02, K03, K04, K06, K07, K08, K10, K11, K13, K15, K16, K19); NONE 9 (K05, K09, K12, K14, K17, K18, K20, K21, K22); total 22.

## Predicate pieces that lean on pcrec features (reverse dependency, DOC unless RUN)

- `rx.repeat` with an array count is written as PCRE's branch reset `(?|...)` (core.md:2595; library.md:975). `(?|` is UNBUILT in pcrec (RUN `(?|(a)|(b))` "module 'branch-reset' is enabled but (?|...) is not implemented yet"; plan row [BRANCH-RESET]).
- The no-go-back point `::` and the skip-fail idiom use `(*SKIP)` and `(*FAIL)` (core.md:489-501, 321-326; parked.md:608-629). pcrec REFUSES `(*SKIP)` "outside pcrec's scope and no module will implement it" (RUN, Part 1 NO-TWIN 12); `--list-verbs` marks SKIP `never`, FAIL `planned`; `(?!)` works.
- `anchored`, `starts_with` and friends are macros over `\A`, `\z` (library.md:621-651): built in pcrec.
- `any_case` is `(?i:..)` (Part 1 lib-derived): built.
- Predicate `sys.options.on("no-auto-capture")` is `(?n)`: built in pcrec (G17).
- Predicate lookaround conditions need pcrec's DFA-with-captures ([ENG-TDFA]) per Part 1 table B; pcrec's DFA refuses captures today (RUN, Part 1 table B).

## What this census does not say

It does not judge whether a PARTIAL narrowing is right; core.md:321's subset is the predicate's own ruling (rx-skip-scope). Nothing here was run against libpcre2. Predicate claims are DOC reading; pcrec claims are the registry or a RUN line above. The 4 counts of PARTIAL/HOME in table P are the author's reading of the cited lines, for the owner to check.
