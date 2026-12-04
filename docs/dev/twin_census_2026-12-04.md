# Predicate-to-pcrec twin census (lane twincensus, 2026-12-04)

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
