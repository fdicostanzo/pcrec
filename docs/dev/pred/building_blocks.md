# The predicate language as building blocks: a proposed grouping into three categories

Lane predblocks1 (opus), 2026-11-30, branch `lane/predblocks1` cut from `lane/pred-rev28`; revised by lane
predfix119 (opus), 2026-11-30, for review r119 (docs/dev/reviews/2026-11-30-r119-predblocks1.md) and the owner's
ruling first-build-engine (b). A PROPOSAL for the owner to rule. What is RULED here: the method (first-set-test)
and first-build-engine (b), which put tag registers, label tests in the product and `^A` in the product in set 1,
make the size policy a set-1 question and the VM an opt-in. Everything else (the categories of the other blocks,
the block boundaries, the edges, the builders) is the lane's reading. Two question slugs are the lane's coinage
where the findings name a question without one: case-relation-beyond-ascii and back-to-text-view; three owner
questions are this revision's (section 9). The data is `docs/dev/lanes/predblocks1_evidence/blocks.tsv`; the
checker, its declared C8 allowlist (`needs_waivers.tsv`) and its committed output are `blocks_check.py`,
`needs_waivers.tsv` and `blocks_check.out` beside it.

FOLDED by lane predfold1201 (2026-12-01), the owner's rulings since: explicit-case-category (category 2, the lean),
zero-in-set-one (set 1), effects-capture-category (set 1, the plain request only; the array request split out to
category 2), who-orders-shared (confirmed: main orders the shared blocks and integrates them "with existing as it
goes"), vm-scope (the VM engine itself an opt-in the program specifies, so category 2), size-policy (the
RESTRICTION MECHANISM is the set-1 part) with restriction-targets and his clarification, and the case marks renamed
(`fixed`, `free`, `weak`, the manager's). The data is now `docs/dev/lanes/predfold1201_evidence/blocks/`
(`blocks.tsv` re-derived from predblocks1's by `../blocks_fold1201.py`, the same checker, its output
`blocks_check.out`).

CARRIED by lane predfix141 (2026-12-01, review r141 C23) through the 2026-12-01 respell and r141's fixes: the
spellings and names (`options.on(…)`, `warn.*`, `{*}`, `math.*`, `length_of`, `starts_with`, `range`, the
counting family, `^A` for `peek`, the `weak` mark), the four retagged pieces, the new pieces (the syntax summary,
`return`, `math.*`, the option names) mapped onto blocks, and the pre-ruling text the rulings answered. The data is
now `docs/dev/lanes/predfix141_evidence/blocks/` (`blocks.tsv` and `needs_waivers.tsv` carried from predfold1201's
by `../blocks_fix141.py`, the same checker, its output `blocks_check.out`: 8 checks, 0 failed, plants 8/8). Every
count below is that output's.

FOLDED by lane predfold1202 (2026-12-01): vm-switch-in-set-one (RULED: the `vm` switch is in set 1, turning it on a
compile error requiring the VM unit until it lands; the default "VM not allowed" ruled, confirming the manager's
reading (1) of vm-scope), his OBSERVATION that needing the VM is a compile verdict on the written program, never a
feature list, and default-imports (RULED: nothing bare except `pcrec`). The data is now
`docs/dev/lanes/predfold1202_evidence/blocks/` (carried from predfix141's by `../blocks_fold1202.py`, the same
checker, its output `blocks_check.out`); no block, edge or category moved.

CARRIED by lane predfold1202c (2026-12-02): the new parked piece parked/ideas/absent-set (a noblock row; it extends
defaults-optional on its trigger) and `assert`'s home `pcrec.assert`. The data is now
`docs/dev/lanes/predfold1202c_evidence/blocks/` (carried from predfold1202b's by `../blocks_fold1202c.py`, the same
checker, its output `blocks_check.out`); no block, edge or category moved.

CARRIED by lane predfold1202d (2026-12-02): the new principle piece
core/principles/source-terms-diagnostics joins compile-error-refusal and warning-framework (the messages it governs;
its point 1 is main's graph-form requirement, P-79), and the noblock lib/builtin/eval names `pcrec.eval`. The data is
now `docs/dev/lanes/predfold1202d_evidence/blocks/` (carried from predfold1202c's by `../blocks_fold1202d.py`, the
same checker, its output `blocks_check.out`); no block, edge or category moved.

CARRIED by lane predfix148 (2026-12-02, review r148 GENFORM-5, PLAN): a new category-2 block `label-domain`, a
label's value set over the final pattern (the product projected onto the label, met with a test's set), between the
product and defaults-optional, which now depends on it: the owner's "this is part of the functionality we need to
build" (absent-domain) as an edge; its builder main (the manager's reading). The data is now
`docs/dev/lanes/predfix148_evidence/blocks/` (carried from predfold1202d's by `../blocks_fix148.py`, the same
checker, its output `blocks_check.out`); one block and two edges added, no category moved.

CARRIED by lane predfix149 (2026-12-02, review r149 GENFORM-7 and GENFORM-8, PLAN): `label-domain` now depends on
`emptiness-equivalence` (meeting a domain with a set and asking whether the result is empty is that block's
question; the smaller of the two changes the disposition allowed, the other one "set facts over the product"
block), its pieces are the two that define the domain (core/conditions/form/optional-entry and /optional-general),
it carries the label's PRESENCE beside its domain (the analysis's result is a pair), and its reason names its
siblings: the join's and a `label:` set's `pcrec.match.never`, `pcrec.test.never`/`always`, `pcrec.default.unused`
and `pcrec.label.unset`. The data is now `docs/dev/lanes/predfix149_evidence/blocks/` (carried from predfix148's
by `../blocks_fix149.py`, the same checker, its output `blocks_check.out`); one edge and five C8 read-order
waivers (the pieces cell's derived pairs, each with its reason) added, no block or category moved.

## 1. The owner's words

From the record (`docs/design/plan_row_bodies/COND-FAMILY.md`), word for word.

"2026-11-30 OWNER PROPOSAL — proposal-to-proceed: three categories, complete the first set's design, then
architecture; core pieces serve pcrec itself":

> "proposal to proceed: I feel that we have a good basic understanding on how the predicate language works. there
> are, and will be, outstanding questions however i don't think it is necessary to answer all of them before
> beginning to develop or more accurate begin to begin. i would like to break the design features into three
> categories. 1. core features that must be built together at the beginning. 2. features that are core but can be
> added on later as individual units. 3. the rest which ranges from smaller modification to the core to things
> that can be defined within the predicate language itself. Then, within the first set, i want to focus our efforts
> in completing the design so that it is an understood set that is internally consistent and well defined. we can
> then discuss the architecture changes needed to bring it to fruition. also, the pieces of the core of the
> predicate language need to be integrated into the pcrec compiler such that they can benefit the compiler itself
> not merely exist to server the predicate component. for instance the dfa capture work, the intermediate form
> work, the set manipulation, etc all can benefit the pcrec compiler through better optimizations or added
> features."

"2026-11-30 OWNER RULING — first-set-test: decompose features into building blocks; group the blocks; the
dependency tree gives phases":

> "1. we may not want to entirely place a piece inside or outside the core as it may be there partly. perhaps we
> should first look at the language and break it down to the building blocks for each feature. then group those
> building blocks into the core, etc. those building blocks will then depend on each other. within the core, there
> will be a dependency tree that creates phases. whatever pieces depend on nothing else but are themselves depended
> upon become the first candidates."

The record classes the second as a RULING on the method and notes: "The grouping itself is NOT ruled: a lane
proposes, he rules." This document is that proposal.

"2026-11-30 OWNER RULING — first-build-engine: (b); and a PROPOSAL on who builds what", asked as "(b) tag
registers, label tests in the product and `^A` in the product move into set 1, the size policy becomes a set-1
question, the VM an opt-in":

> "first-build-engine: b. another note, the build i am envision, in particular at the start for generally valuable
> features, is that you specify the needs and then main actually does the integrated build into the pcrec side.
> only things that are particular to predicate work would be built in this lane. in that sense, main might not
> agree with your priority list."

The record classes (b) as a RULING and the rest as a PROPOSAL on build ownership, not a build go. The manager's
reading there: "the core's phases are a DEPENDENCY fact, not a schedule; each block gets a builder (main: shared;
pred: predicate-particular), and for main's blocks the predicate side delivers needs (requirements and tests),
never a priority." This document carries that reading as the BUILDER column (section 3) and the statement below;
both are proposals.

**The phases below are DEPENDENCY ORDER, not a schedule.** A phase says what cannot be built before what. It does
not say when anything is built, nor in what order main takes up the shared blocks: on the manager's reading of "main
might not agree with your priority list", main orders the shared work (who-orders-shared, CONFIRMED 2026-11-30: section 9).

## 2. The method, as applied

1. **Blocks, not pieces.** A building block is a unit that can be designed, built and tested on its own: a
   mechanism (the checker product, the label resolver) or a language construct whose meaning stands alone (the
   condition record). The pieces of `docs/design/predicates/core.md`, `library.md` and `parked.md` (344 tags,
   headings included) are mapped onto blocks. A piece may map to several blocks; when those blocks sit in different
   categories the piece is PARTIAL (section 6).
2. **Every piece is accounted for.** 235 pieces are named by a block. The 110 "no block" rows each carry their
   reason: a section heading (24), a principle of method or a process rule rather than mechanism (5), a piece under
   construction with nothing defined (12), library content, a collected table or a naming rule (3), a ruled
   absence with nothing to build (1: core/diagnostics/looped-compare, "No warning of its own is drawn"), or a
   parked idea (65). A parked or undefined piece names the block it would extend when its trigger fires, where
   there is one, so the parked list stays attached to the graph. Six blocks carry no piece of their own: they are
   mechanisms the lane names, not constructs a piece defines (subset-dfa-min, tag-edges, vm-engine,
   tagged-dfa-registers, vm-checker-call, back-to-text).
3. **Dependencies** are "cannot be designed or built without": `label-test` depends on `path-resolver` because a
   test names its label by a path. Since r119 the edges are also CHECKED AGAINST THE PIECES (C8): every piece's
   `needs:` line, mapped through the piece-to-block table, gives a block pair; a pair the graph lacks is either an
   edge added (sixteen were) or a waiver in `needs_waivers.tsv` with its class and reason. 87 derived pairs are
   waived: READ 39 (a `needs:` line is read order, "what must be read first", and the piece only cites the target),
   SHARED 33 (the needed piece maps to several blocks and the part used is carried by a block already reached),
   LATER 10 (the part that uses the target arrives with it and is refused until then), RULED 5 (r119 COVERAGE-2 and
   COVERAGE-4); OPEN 0 (zero-in-set-one, RULED, made its pair an edge).
4. **Resolve-then-insert needs the product's node, not the product built** (r119 COVERAGE-4, ruled as drafted).
   A binding, an argument and a hole each carry one finished pattern, whatever produced it ("A is a single regex
   when it gets to Bs scope", record of 2026-11-28); evaluating an `&` or `~` is the product's. So
   `definition-scope`, `hole-pattern` and `macro-call` do not depend on `checker-product`, and the name track does
   not wait for the product. A piece that is the meeting of the two (core/holes/and-in-hole: an `&` judged on the
   stretch a hole consumes) maps to one block, `checker-product`, which judges over whatever stretch bounds it; its
   flag rule (core/holes/flags/in-filter) maps to `explicit-case-at-place` alone.
5. **The categories.** The lane's test for each block (its reading of his three sentences):
   - **1, core built together**: a block whose design fixes an interface other blocks depend on (the form's leaf
     and nodes, the product's state key, the scope frame, the label resolver), or without which no program of the
     language runs (a literal, `&`, a condition); and, by first-build-engine (b), the four blocks he ruled in.
   - **2, core added later as a unit**: a block that plugs into a category-1 interface without changing it, so the
     first build can refuse its construct with the under-construction error (core/principles/build-later) and add
     it later with no existing answer moving (core/principles/conservative-first).
   - **3, the rest**: a small modification of a core block (one more hole position, one more warning), or
     something defined in the language itself (every `defined: language` library body), and the natives named in
     section 8 item 7.
6. **Category 1 must be closed**: no category-1 block depends on a category-2 or -3 block. The checker enforces it
   on the declared edges (C6) and, through C8, on the edges the pieces imply.
7. **Phases** are dependency depth inside category 1: phase 1 holds the blocks that depend on nothing; a block's
   phase is one more than its deepest dependency. The **first candidates** are his rule applied literally: the
   category-1 blocks that depend on nothing and are depended upon.
8. **Builder** (his PROPOSAL on who builds what, with who-orders-shared CONFIRMED): `main` for a shared block, built by main into pcrec (one that exists in
   pcrec, or that the TSV names a pcrec client or plan row for); `pred` for a predicate-particular block, built in
   the predicate lane. For a `main` block the predicate side delivers needs (requirements and tests), never a
   priority. Each block's one-line reason is in the TSV's `builder` column.

## 3. The blocks, by category

74 blocks: 33 in category 1, 28 in category 2, 13 in category 3. Meaning in one line each; the TSV carries the
pieces, the reason for the category, the pcrec benefit, the design status and the builder's reason.

### 3.1 Category 1 (33): core, built together

| block | what it is | depends on | builder |
|---|---|---|---|
| char-edge-case-mark | a character edge: the set as written, folded or not, and a case mark (fixed, weak, free) | - | main |
| expression-parser | the predicate text: statements, bindings, precedence, strings | - | pred |
| compile-error-refusal | the compile error and the separate under-construction error | - | pred |
| syntax-graph | the form's nodes over edges: sequence, ordered alternation, repeat, group, assertion, boxes | char-edge-case-mark | main |
| pcre-literal-parse | a `/.../` literal as full PCRE under its file's options, plus the hole mark | syntax-graph, compile-error-refusal | main |
| priority-nfa | Thompson priority NFA, PCRE's order and empty-iteration rule | syntax-graph | main |
| kind-check | can match, can filter, a test; the place table | syntax-graph, compile-error-refusal | pred |
| set-value | one type: a value is an rx; absence is never a member | syntax-graph | pred |
| pattern-combinators | the sequence operator, alternation, quantifiers, brace counts | expression-parser, syntax-graph | pred |
| subset-dfa-min | subset construction and minimization | priority-nfa | main |
| tag-edges | group tag edges; the product state key carrying B's ordered thread list and the first-path rule | priority-nfa | main |
| definition-scope | one-scope-rule: a definition is settled where written; a use receives the finished pattern | expression-parser, pcre-literal-parse, set-value | main |
| state-cap-behaviour | the restriction mechanism: a program states what it may compile into; a written piece past it (no DFA, or too many states) is a compile error (section 8 item 10) | subset-dfa-min, compile-error-refusal | main |
| label-tags-runtime | a label's value at match time: reset on entering a branching, last pass's own value | tag-edges | main |
| hole-pattern | `${X}` placed as `(?:X)`; several values one alternation; zero values never match | definition-scope, pcre-literal-parse, kind-check | main |
| mode-driver | WHOLE, SEARCHED, FIND-ALL | priority-nfa, subset-dfa-min | main |
| checker-product | the one product: A with a checker for B over the stretch; `~` by inverted accept; a product region's edges keep their case mark | priority-nfa, subset-dfa-min, tag-edges, state-cap-behaviour | main |
| tagged-dfa-registers | the tagged product to a tagged DFA, register allocation (first-build-engine (b)) | tag-edges, subset-dfa-min, label-tags-runtime | main |
| macro-call | macros with pattern parameters; one head; defaults; `_` | definition-scope, hole-pattern | pred |
| label-test-in-product | a label test as a checker in the product (cond_family.md C3 row 1; first-build-engine (b)) | checker-product, label-tags-runtime, tagged-dfa-registers, set-value | pred |
| lookahead-obligation | a lookaround evaluated inside the product, regex text and `^A` alike (first-build-engine (b)) | checker-product, tag-edges | main |
| operand-context-check | per path, refuse an operand whose answer looks outside its stretch | checker-product, compile-error-refusal, hole-pattern | pred |
| label-dag | a definition's labels as levels: part labels, groups, gates | definition-scope, hole-pattern, macro-call | pred |
| export-visibility | public and private labels, export lists, a list as a door, walls | label-dag | pred |
| path-resolver | a read `a.b.h` to its settings: gates, one path in view, last placement | label-dag, export-visibility | pred |
| argument-labels | labels across a call: the caller's, the shorthand, a placed parameter | path-resolver, macro-call | pred |
| label-test | the entry `h: S`: a label's text tested against a set (core/conditions/form) | label-tags-runtime, label-test-in-product, set-value, path-resolver | pred |
| condition-record | `(h: S, ...)`, two-valued, `!` of a test | label-test, expression-parser | pred |
| condition-placement | a condition as a sequence operand, reading labels as they stand; no quantifier | condition-record, pattern-combinators | pred |
| lookahead-operator | `^A`, `!^A`, `!` over a lookaround (first-build-engine (b)) | pattern-combinators, condition-record | pred |
| effects-capture | what the caller receives as captures; the PLAIN capture request (section 8 item 8) | label-tags-runtime, path-resolver, condition-record | main |
| match-so-far-zero | `0`, the match so far from its definition's start (zero-in-set-one, RULED set 1) | condition-placement, label-tags-runtime | pred |
| bare-condition-hole | a condition alone in a hole; a bound condition naming no label of its own refused | condition-placement, hole-pattern, match-so-far-zero | pred |

### 3.2 Category 2 (28): core, added later as units

| block | what it is | depends on | builder |
|---|---|---|---|
| vm-engine | pcrec's backtracking matcher (exists); in a predicate program the VM is an opt-in the program specifies (vm-scope, section 8 item 2) | syntax-graph | main |
| vm-checker-call | THE VM OPT-IN: the VM running a checker automaton over a span (cond_family.md C4), for a program whose capability level admits the VM | vm-engine, subset-dfa-min | main |
| explicit-case-at-place | an explicit `i`/`-i` at a place widens the free and weak edges (explicit-case-category, RULED category 2); case closure of product edges | char-edge-case-mark, hole-pattern, checker-product | pred |
| file-options | `options.on(…)`/`options.off(…)` over named options, the weak `i`; strictness is `warn.error(…)` | char-edge-case-mark, expression-parser | pred |
| lockstep-or-lazy | k operand automata side by side, or a lazy DFA | checker-product, state-cap-behaviour | main |
| emptiness-equivalence | is a set empty; are two sets equal (`assert`) | checker-product, subset-dfa-min, expression-parser | main |
| back-to-text | the form printed as predicate or PCRE text | syntax-graph, checker-product | main |
| numeral-range-set | canonical numerals; `<n` as a set | set-value | pred |
| match-time-read | `$y` as a one-string rx known at match time (may need the VM: the build decides) | label-tags-runtime, vm-engine, path-resolver, condition-placement | main |
| enumerate-finite | a finite rx's strings in PCRE's order, refused when infinite | priority-nfa, state-cap-behaviour, set-value | pred |
| lift-arrays | arrays are alternations; operations lift over enumerations | enumerate-finite, set-value | pred |
| hole-count | the count hole; array counts and `_` in braces | lift-arrays, hole-pattern, pattern-combinators | pred |
| hole-class | class-member, range-end and negated-class holes | lift-arrays, hole-pattern | pred |
| hole-value | a hole holding an expression over reads | match-time-read, hole-pattern, lift-arrays, numeral-range-set | pred |
| arithmetic | `math.add`, `math.sub`, `math.mul`, `math.mod` on numerals, nothing outside the domain | lift-arrays, numeral-range-set | pred |
| runtime-compare | a computed value either side of `:`; `<$end` | match-time-read, arithmetic, numeral-range-set, condition-record | pred |
| label-domain | a label's value set over the domain pattern (`&` operands, `~`, lookarounds applied; conditions removed) and whether it can be absent where read, met with a set | checker-product, lookahead-obligation, label-tags-runtime, enumerate-finite, numeral-range-set, emptiness-equivalence | main |
| defaults-optional | the default `h = v` and the optional entry `?:` | condition-record, label-domain | pred |
| joint-tuples | tuples and joint entries in dictionary order | condition-record, numeral-range-set | pred |
| label-array | `@h`, every setting in order; `@h[k]` | label-tags-runtime, path-resolver | pred |
| group-questions | `some`, `count`, `exactly`/`at_least`/`at_most`; group truth | label-array, label-test, condition-record, numeral-range-set | pred |
| effects-capture-array | the ARRAY capture request, refused as under construction by a first build (effects-capture-category) | effects-capture, label-array | main |
| symbol-params | a symbol parameter `->a` | macro-call, argument-labels, bare-condition-hole | pred |
| reference-params | a label reference parameter `<-date` | symbol-params, path-resolver | pred |
| map-value | `{a = A}`, `.` and `[key]` | set-value, definition-scope, path-resolver, lift-arrays | pred |
| module-import | `import`, binding lists, `{*}`, the default set, exports | map-value, definition-scope | pred |
| warning-framework | named warnings, selectors, `warn.off`/`warn.on`/`warn.error` | compile-error-refusal, expression-parser | pred |
| atomic-with-conditions | a condition inside an atomic part (may need the VM: the build decides) | condition-placement, vm-engine | pred |

### 3.3 Category 3 (13): small modifications, and what the language defines itself

All thirteen are `pred`.

| block | what it is | depends on |
|---|---|---|
| hole-name | the group-name hole | hole-pattern, pcre-literal-parse |
| hole-option | the option hole | hole-pattern, pcre-literal-parse |
| group-numbers | a number names a group only without ambiguity | path-resolver, label-tags-runtime |
| metadata-index | `X.a.index` | map-value, label-tags-runtime, runtime-compare |
| single-value-functions | `left_of`, `length_of` over enumerated strings | enumerate-finite, lift-arrays, numeral-range-set |
| form-keyed-warnings | `$x & S`, nullable hit, consuming test | warning-framework |
| last-placement-warning | the off-by-default last-placement warning | warning-framework, path-resolver |
| lib-wrappers | padded, quoted, contains, starts_with, ends_with, anchored, anything, atomic, list_of, rx parts | macro-call, hole-pattern, argument-labels, checker-product, pattern-combinators, hole-class |
| lib-counted | padded_to, prefix_in, rx.repeat, occurrences, hits | lib-wrappers, hole-count |
| lib-control | when (the lookahead is the operator `^A`: lookahead-operator) | lookahead-operator, lib-wrappers, condition-placement, label-test-in-product |
| lib-derived | any_case, range, every, length, month_numbered | explicit-case-at-place, numeral-range-set, group-questions, metadata-index, lib-wrappers, runtime-compare |
| lib-natives-compile-time | join, records, file_text, each, pattern | enumerate-finite, lift-arrays, definition-scope, macro-call, hole-class |
| runtime-param | `param(rx)` | match-time-read |

## 4. The core's phases and the first candidates

From `blocks_check.out`, dependency depth inside category 1 (blocks marked * exist in pcrec today; dependency
order, not a schedule):

| phase | blocks |
|---|---|
| 1 | char-edge-case-mark, compile-error-refusal, expression-parser |
| 2 | syntax-graph |
| 3 | kind-check, pattern-combinators, pcre-literal-parse* (partly), priority-nfa*, set-value |
| 4 | definition-scope, subset-dfa-min*, tag-edges |
| 5 | hole-pattern, label-tags-runtime, mode-driver*, state-cap-behaviour |
| 6 | checker-product, macro-call, tagged-dfa-registers |
| 7 | label-dag, label-test-in-product, lookahead-obligation, operand-context-check |
| 8 | export-visibility |
| 9 | path-resolver |
| 10 | argument-labels, label-test |
| 11 | condition-record |
| 12 | condition-placement, effects-capture, lookahead-operator |
| 13 | match-so-far-zero |
| 14 | bare-condition-hole |

**FIRST CANDIDATES** (depend on nothing, depended upon): **char-edge-case-mark**, **compile-error-refusal**,
**expression-parser**. No category-1 block depends on nothing while nothing depends on it.

What moved with r119 and (b): checker-product went from phase 5 to 6 (it now depends on the defined behaviour at
the cap); label-tags-runtime no longer depends on the VM (its value is defined over the tag edges and computed by
tagged-dfa-registers, or by the VM as an opt-in); vm-checker-call left category 1 and label-test now reaches the
product through label-test-in-product (FREEZE-1); the four blocks (b) moved in sit at phases 6, 7, 7 and 12.

What the phases say (the lane's reading):

- **Two tracks meet late.** The AUTOMATON track (syntax-graph, priority-nfa, tag-edges, checker-product,
  tagged-dfa-registers, label-test-in-product: phases 2-7) and the NAME track (definition-scope, hole-pattern,
  macro-call, then the label hub: phases 4-9) are independent until `label-test` (phase 10) needs both a resolved
  path and the label test in the product. Design can run on both at once. This holds because resolve-then-insert
  needs the product's node only (section 2 item 4); if the owner or main reads it as needing the product built,
  the name track shifts two phases later and the tracks are not independent (r119 COVERAGE-4's variant).
- **The label hub is a serial chain** (label-dag, export-visibility, path-resolver, argument-labels): four
  phases one block wide. It is the most ruled part of the language (most of the 2026-11-27/28 rulings) and the
  longest path to a condition. C8 finds its pieces citing each other both ways (five pairs, waived as read order):
  the hub may be one block rather than four (section 11).
- **Four category-1 blocks exist in pcrec today** (the PCRE parser, the priority NFA, the subset DFA, the match
  modes; the VM left set 1 with vm-scope). Three are "built"; the PCRE parser is built for PCRE text only (the hole mark and the
  label-only group are new, and label-only-group carries an open owner slug). What the predicate work adds to them
  is a new leaf (char-edge-case-mark) and new nodes (syntax-graph), which is why `syntax-graph` sits at phase 2 in
  front of three built blocks: the existing blocks must accept the widened leaf and the hole and region kinds.
- Of the first candidates, **char-edge-case-mark** is the one with pcrec weight: D23 folds case at parse time
  (`cls_casefold`, src/parse/parse.c), so where the mark lives is main's question (`graph_form_findings.md`
  section 8.2). His named retrofit concern is captures in the DFA ("My concern with not considering that now is it
  will be harder to retrofit"); applying it to the case mark is the lane's extension, a choice for him.
  `expression-parser` waits on the spellings review for its surface; of its structure, the order postfix
  quantifier, sequence, `&`, `|` is RULED (2026-11-17) and bindings are ruled (2026-11-22), while the rest of the
  precedence table, statements and condition parentheses are readings. `compile-error-refusal`'s sign is ruled
  (build-later, conservative-first); the error index and the under-construction error's own class and wording are
  readings.

## 5. The dependency graph outside the core

Category 2 and 3 blocks hang off category 1 as follows (each arrow "depends on"; only the category-1 block each
attaches to is shown):

| attaches to (category 1) | category 2 blocks | category 3 blocks |
|---|---|---|
| char-edge-case-mark | explicit-case-at-place, file-options | - |
| checker-product | explicit-case-at-place, lockstep-or-lazy, emptiness-equivalence, back-to-text | lib-wrappers |
| syntax-graph, subset-dfa-min | vm-engine (the VM opt-in, vm-scope), then vm-checker-call, match-time-read, atomic-with-conditions | - |
| label-tags-runtime | match-time-read, label-array | group-numbers, metadata-index |
| effects-capture | effects-capture-array (with label-array) | - |
| state-cap-behaviour, priority-nfa | enumerate-finite, then lift-arrays, hole-count, hole-class, hole-value, arithmetic | single-value-functions, lib-natives-compile-time |
| set-value | numeral-range-set, map-value | - |
| condition-record, condition-placement | defaults-optional, joint-tuples, runtime-compare, atomic-with-conditions, group-questions | lib-control |
| label-test-in-product, lookahead-operator | - | lib-control (so `when` with a condition test does not force the VM) |
| macro-call, argument-labels, bare-condition-hole | symbol-params, then reference-params | lib-wrappers |
| path-resolver, definition-scope | map-value, module-import, label-array | last-placement-warning |
| compile-error-refusal, expression-parser | warning-framework, emptiness-equivalence | form-keyed-warnings |

One category-2 chain is long enough to be phased in its own right when it opens: enumerate-finite -> lift-arrays
-> arithmetic -> runtime-compare (the value world). The lookahead chain of the first version is gone: (b) put the
obligation and the operator in category 1, and r119 COVERAGE-2 cut the operator's edge to the obligation (the
operator is a spelling over the lookaround node; judging it in the product is the obligation's).

## 6. Partial pieces

11 document pieces map to blocks in more than one category (blocks_check.out, "partial pieces"). How each splits:

| piece | category 1 part | later part |
|---|---|---|
| core/holes/resolve | resolve to one pattern in its own environment, then place (definition-scope, hole-pattern) | an explicit `i` around the place applies to it (explicit-case-at-place, 2) |
| core/holes/flags | what is inserted resolves from its own file's defaults (char-edge-case-mark) | the explicit `i` at the hole (explicit-case-at-place, 2) |
| core/principles/rx-owns-flags | an rx's own flags are on its edges (char-edge-case-mark) | inheriting an explicit `i` (explicit-case-at-place, 2) |
| core/principles/meaning-not-spelling | the form judges the resulting graph (syntax-graph) | the case-flag-by-spelling exception (explicit-case-at-place, 2) |
| core/principles/all-dfa | the defined behaviour at the cap, lookaheads and label tests in the product (state-cap-behaviour, lookahead-obligation, label-test-in-product) | lockstep or lazy (lockstep-or-lazy, 2) |
| core/patterns/quantifiers/braces | constant counts `x{a,b}`, PCRE's braces (pattern-combinators) | an array count or `_` in braces, as the count hole rules (hole-count, 2) |
| core/patterns/atomic | atomic regex text, PCRE's meaning (pcre-literal-parse) | a condition inside an atomic part (atomic-with-conditions, 2) |
| core/filters/negation | `!` of a condition, of a lookaround (condition-record, lookahead-operator) | `!` of a group question (group-questions, 2) |
| core/values/functions | `enumerate` under a function (enumerate-finite, 2) | the functions themselves (single-value-functions, 3) |
| lib/convention/argument-labels | the door mechanism (argument-labels, 1) | the provided bodies' use of it (lib-wrappers, 3) |
| lib/modifiers/any-case | the place widening (explicit-case-at-place, 2) | the body `/(?i:${[{*} = rx]})/` (lib-derived, 3) |

The brace piece is partial by its text and was not in the first version's list (r119 COVERAGE-3). Its definition is
circular as written: braces are "the repeat head's call of the same shape", and lib/rx/repeat's body is braces with
a count hole. The category-1 reading takes constant braces as PCRE's own, so no edge from pattern-combinators to
hole-count is needed. No longer partial since the first version: core/filters/family and core/patterns/lookaround
(all their blocks are category 1 after (b)), and core/holes/flags/in-filter (one block, section 2 item 4).

The largest split is still the case story: the leaf's mark is category 1, every use of an explicit flag at a place
is category 2 (section 8 item 1, with the other side stated).

## 7. What pcrec gains from the core

His words: core pieces should "benefit the compiler itself ... the dfa capture work, the intermediate form work,
the set manipulation". Each pcrec row is credited to the block that DELIVERS it (r119 OWNERFIT-5; sites from
`graph_form_findings.md` section 4.5, rows and siblings from its section 8.3):

| his phrase | delivering blocks (category) | pcrec site or plan row |
|---|---|---|
| "the intermediate form work" | syntax-graph, char-edge-case-mark (1) | today's AST kinds (src/core/internal.h) gain hole and evaluated-region kinds and a widened leaf; the D23 fold site; manifesto F2's "a second syntax" |
| "the set manipulation" | checker-product (1) | [POSTFACT] (string-level `&`/`~`, one product for both), [AUTOMATON-KIT] (product, complement) |
| "the set manipulation" | lookahead-obligation (1, by (b)) | [ENG-LOOK] (lookaround by product), [VLOOKBEHIND], A-REV, D196 addendum 2 (lookarounds lowered to intersections) |
| "the set manipulation" | emptiness-equivalence (2) | [NEVER-MATCH] (an empty product), `pcrec_dfa_pair_matches_nothing`, D196 addendum 2's `--compare X Y` |
| "the dfa capture work" | tag-edges, label-tags-runtime, tagged-dfa-registers (1, the last by (b)) | [ENG-TDFA] (start tags recover a match start with no reverse pass); capspike F4's allocator; captures in the DFA |
| "the dfa capture work" | effects-capture (1, by effects-capture-category) | the match API's capture output |
| (the composer) | definition-scope, hole-pattern (1) | the composer src/parse/rxt_compose.c ([DD-13b] W1.3, D89): a definition settled in its own file, its placement |
| (growth) | state-cap-behaviour (1) | pcrec's 32,000-state cap, which DECLINES to the VM under `--engine=auto` and refuses under `--engine=dfa` (graph_form_findings.md section 6.5, cond_family.md M10); [ENG-COUNT] |
| (the VM side) | vm-checker-call (2, the opt-in) | [VLOOKBEHIND] stage 2; A-REV's reverse run hosted in a VM body (cond_family.md M6) |
| (existing) | priority-nfa, subset-dfa-min, mode-driver, pcre-literal-parse (1); vm-engine (2, the opt-in) | built; [DFA-MIN-FAST] improves subset-dfa-min |

Other category-2 blocks with a pcrec benefit: back-to-text (the planned `--emit-composed`), lockstep-or-lazy (M10
pricing), match-time-read (`A_VAR`). match-so-far-zero's link is the lane's reading only: `0` is a start tag at the
DEFINITION's start, the mechanism of [ENG-TDFA]'s start tags, which recover the MATCH's start; related, not the
same thing (r119 OWNERFIT-6).

So, after (b), the three things he named are delivered by category 1 in part: the intermediate form (syntax-graph
and its leaf, phases 1-2); the set manipulation's product and lookaround rows (checker-product phase 6,
lookahead-obligation phase 7), with its emptiness and `--compare` rows later (category 2); the capture work's seam
and registers (tag-edges phase 4, tagged-dfa-registers phase 6), with the caller's capture result later
(category 2). 15 of the 33 category-1 blocks are `main` (shared); the 18 `pred` blocks are the language's name and
condition track, where the TSV names no pcrec client on the record (operand-context-check's link is a reading; section 8 item 11).

## 8. What the grouping proposes, and the choices inside it

Items 2, 3 and part of 10 are RULED by first-build-engine (b), items 1, 8 and 9 by the 2026-11-30 rulings, and item
2's VM half and item 10's mechanism by vm-scope and size-policy (2026-12-01), item 2's set-1 `vm` switch by
vm-switch-in-set-one (2026-12-01); the rest are the lane's proposals, each a place he may
rule differently.

1. **The explicit case flag at a place is category 2; the case mark on the leaf is category 1** (RULED,
   explicit-case-category, 2026-11-30: "i agree with your lean"; the arguments as they were put follow). FOR the proposal: the widening carries most of today's open
   owner questions (eleven slugs, section 10.2), and a first build can refuse an explicit flag around a hole or a
   result as under construction. AGAINST it: three fresh rulings are about the very construct deferred.
   one-scope-rule (RULED 2026-11-30) was put to him as "The one thing that reaches in from the use is an explicit
   case flag", so the definition-scope boundary (category 1) is defined by its one exception; his own check before
   that ruling ends "This was the case that started this"; case-flag-by-spelling (RULED 2026-11-30: "an explicit
   `i` widens only the open edges") and resolve-then-insert (RULED 2026-11-28: "an explicit `i` applies to that
   pattern") define it. In set 1 the rulings' own example, `/(?i)${A}/`, would be refused. And it may not plug in
   without changing category 1 (SUSPECTED, r119 OWNERFIT-7): widening reaches product edges, so a product region
   must keep marked, visitable edges; the checker-product row now says so (the lane's reading), and if main's
   design cannot keep them, that cost belongs to this item. If he rules it into category 1,
   `explicit-case-at-place` brings the eleven questions into the first set's design.
2. **Conditions run in the product in set 1; the VM is an opt-in** (RULED, first-build-engine (b)).
   `label-test-in-product` and `tagged-dfa-registers` are category 1; `vm-checker-call` is category 2 as the VM
   opt-in and no category-1 block depends on it (label-test reaches the product through label-test-in-product:
   r119 FREEZE-1). This settles the capability conflict the first version left unnamed (r119 OWNERFIT-1): by
   lib/builtin/import (ruled 2026-11-19), "A library element that needs more than the level the user asked for ...
   is a compile error naming the element, never a silent lift", and a condition no longer needs more than the
   default level. It also honours his goal "I don't want "when" to force vm" (record 2026-11-25): lib-control now
   depends on label-test-in-product, so `when((y: 1492), B)` runs in the product. By vm-scope (RULED 2026-12-01,
   "Vm scope: wide") the VM ENGINE itself is the opt-in the program specifies: `vm-engine` is category 2 and
   mode-driver runs the modes over the DFA in set 1 (the manager's reading (1) of vm-scope, CONFIRMED by
   vm-switch-in-set-one, RULED 2026-12-01: the `vm` switch is in set 1 and turning it on is a compile error
   requiring the VM unit until that unit lands; the default, VM not allowed, is ruled). Which written programs need
   the VM is the compiler's verdict on each program in its mode, never a feature list (his OBSERVATION, 2026-12-01:
   `/(\w)\1/` is `aa|bb|…` in ASCII; the copy language `(\w+)\1` can never be a DFA): an edge to `vm-engine`
   (match-time-read, atomic-with-conditions, vm-checker-call) says the build may need the VM there, and decides.
3. **Lookarounds and `^A` are judged in the product in set 1** (RULED, first-build-engine (b)): lookahead-obligation
   and lookahead-operator are category 1. This now agrees with D193 item 1 ("Speed leads. ... The shared
   checker-product piece comes first, for capture-free lookarounds ([ENG-LOOK])"): [ENG-LOOK]'s row sits in set 1
   through lookahead-obligation. D77 and D153 still gate any build of it (D193 "Related").
4. **Macros with pattern parameters are category 1**; symbol and reference parameters are category 2. Every
   library body is a macro, and resolve-then-insert made a placed parameter and a hole one mechanism, so the gate
   rule cannot be designed without calls.
5. **Comparisons (`<n`) are category 2.** A comparison is one more set generator; no category-1 interface moves
   with it. Category-1 conditions test against any rx.
6. **Modules, imports and `options.on(…)` are category 2.** A first build provides the library's names built in, and
   a file without options is the case the mark's `weak` value is designed for.
7. **Every `defined: language` library body is category 3**, as his third category says ("things that can be
   defined within the predicate language itself"), **and so are three natives that are not compile-time text**,
   which is a separate choice (r119 COVERAGE-5): `param` (lib/records/param, "the caller supplies it at run time",
   a run-time interface) and `left_of`/`length_of` (native string functions, new primitives). The other natives (join,
   records, file_text, each, pattern) only list or read compile-time text. He may rule `param`, `left_of` and `length_of`
   category 2.
8. **Captures in the DFA: the seam and the registers are category 1, the caller's capture result is category 2**
   (r119 OWNERFIT-3). His proposal of 2026-11-30 ("Design it with captures in dfa as a target. Then build/prove
   captures in dfa is in fact buildable"; PROPOSED, not ruled) is honoured in its design half by tag-edges and, by
   (b), in its build half by tagged-dfa-registers. RULED (effects-capture-category, 2026-11-30, "set 1 as per your lean
   statement"): `effects-capture` (what the caller receives, the plain request) is category 1; the array request
   is `effects-capture-array`, category 2, refused as under construction by a first build.
9. **`0` (the match so far) is category 1** (RULED, zero-in-set-one, 2026-11-30: "set 1.", its in-loop reading
   included; r119 COVERAGE-1). Category-1 pieces use it: core/holes/bare-condition's canonical example `/\d${($0: rx.digit)}/`,
   zero-binding, nested-scope ("its `0` is its own match so far") and core/filters/and's "`A & B` holds exactly when
   `A & ($0: B)` holds". The waived pair bare-condition-hole -> match-so-far-zero is now an edge (phase 14).
10. **The size policy is a set-1 question** (RULED as a question by (b); answered 2026-12-01 in its set-1 part:
    "the important part is the restriction mechanism"). `state-cap-behaviour` is the restriction mechanism: a
    written piece past the program's restrictions (no DFA, or too many states) is a compile error naming the piece
    (the TSV row; pcrec proper's own cap declines to the VM under `--engine=auto`, a different entry). Which remedies
    exist at a cap and which targets admit them are NOT ruled (size-policy, section 10.1). `checker-product` now depends on it (r119 COVERAGE-7): the product is the growth
    site, and k-fold `&` is the language's main form ("this is the main form. I expect regular intersections",
    record 2026-11-30). If the policy chooses lockstep or a lazy DFA as part of the language, `lockstep-or-lazy`
    moves to category 1 with it.
11. **Builders and the pcrec benefit** (his build-ownership PROPOSAL, with who-orders-shared CONFIRMED; r119
    OWNERFIT-8). His integration sentence is read as "the core's automaton, form and set pieces benefit pcrec", not
    "every category-1 block": 18 category-1 blocks have no pcrec client, and they are exactly the `pred` blocks (the name and condition track).
    The builder column makes that visible block by block rather than leaving the benefit out of the category test.
    He may instead want the benefit to weigh in the grouping (for instance a name-track block moved later).

## 9. Owner questions this revision asked (ANSWERED: all three RULED, the rulings in each item)

- **explicit-case-category** (section 8 item 1; RULED 2026-11-30: category 2, "i agree with your lean"): is `explicit-case-at-place` category 1 or 2? Category 2 keeps
  eleven owner questions out of the first set's design and refuses `/(?i)${A}/` in the first build; category 1
  builds what one-scope-rule, case-flag-by-spelling and resolve-then-insert define, and spares the product a
  retrofit if marked product edges turn out to be needed.
- **zero-in-set-one** (section 8 item 9; RULED 2026-11-30: "set 1."): is `0` in set 1? If yes, match-so-far-zero moves to category 1 (phase 13) and
  bare-condition-hole depends on it (phase 14), and nothing else moves; if no, bare-condition-hole's `0` examples, zero-binding's case and core/filters/and's `A & ($0: B)`
  statement leave the first set (stated as later, the first build refusing `0` as under construction), and the
  zero-bound-alone question goes with them.
- **who-orders-shared** (CONFIRMED 2026-11-30: "i want main to integrate with existing as it goes"): who orders the shared (`main`) blocks? The manager's reading of "main might not agree with
  your priority list" is that main orders them and the predicate side delivers needs only; CONFIRMED. On
  the other side, D193 item 6 rules "[COND-FAMILY] owns the order of the shared pieces (node, name table,
  product)"; if main orders them, D193 item 6 is superseded for those pieces and should say so.

## 10. Open questions in the first set

His next step is "completing the design" of category 1. These are the open questions the category-1 blocks still
carry, from each block's status (blocks_check.out, its open-questions section), with the piece each sits on.

### 10.1 Owner questions in category 1

Eight slugs below (bound-argument-in-loop, direct-first, list-under-label, underscore-everywhere,
spelling-by-scope, boundary-in-filter, quantified-test, zero-bound-alone) are review r117's queue names: the record
holds them only as a one-line list, and review r117's draft defines them. The piece column is the lane's
attachment of each, not a fact of the record (r119 RULING-3).

| phase | block | slug | piece |
|---|---|---|---|
| 1 | char-edge-case-mark | case-relation-beyond-ascii (the lane's slug; the findings give it none: the case relation an `i` uses beyond ASCII) | core/holes/flags (section 8.1, "also carried") |
| 1 | expression-parser | the spellings review | core/spellings/placeholders |
| 3, 5 | pcre-literal-parse, label-tags-runtime | label-only-group (its spelling; under construction) | core/labels/label-only-group |
| 4 | definition-scope | bound-argument-in-loop | core/holes/resolve, core/operators/bindings |
| 4 | definition-scope | spelling-by-scope: the derivation from one-scope-rule TESTED and supported by run (lane predfold1201, the line "By its path"); still his question | core/principles/meaning-not-spelling |
| 4, 6 | tag-edges, tagged-dfa-registers | the captures-in-DFA target (proposed 2026-11-30, not ruled) | core/labels/labels-vs-captures |
| 5 | hole-pattern, macro-call | underscore-everywhere | core/operators/bindings/unspecified, core/holes/zero-values |
| 5 | state-cap-behaviour | size-policy: the restriction mechanism RULED set 1; which remedies exist at a cap and which targets admit them, not ruled | lib/builtin/options/restrictions |
| 6 | checker-product | right-labels-pass (B's labels: its first whole path on the stretch) | core/filters/and |
| 6 | macro-call | bound-argument-in-loop | core/operators/bindings |
| 7 | lookahead-obligation, operand-context-check | look-label-past-stretch (a CONFIRM candidate under conservative-first) | core/filters/operand-context |
| 7 | operand-context-check | boundary-in-filter | core/holes/in-filter |
| 7, 8 | label-dag, export-visibility | list-under-label | core/labels/rule/list-over-label |
| 9 | path-resolver | direct-first | core/labels/flow, core/labels/rule/gate-beside-optional |
| 9, 10 | path-resolver, argument-labels | listed-place-own-name | core/labels/rule/gates |
| 12 | condition-placement, lookahead-operator | quantified-test (its `^A` half came into set 1 with (b)) | core/conditions/quantified |
| 12 | lookahead-operator | ahead-placement, flag-over-not-ahead | core/patterns/lookaround/ahead |
| 14 | bare-condition-hole | zero-bound-alone: the derivation from one-scope-rule gives "never holds", but the for-now error is his own ruling (core/principles/one-scope's details) | core/holes/bare-condition/zero-binding |

Readings in category 1 that are not yet ruled (each a CONFIRM, not an open choice): the place table
(core/model/places) and the table (core/model/table), the label kinds table (core/labels/rule/kinds),
forwarded-place, sent-over-body-label, the precedence rows beyond the ruled order, statements
(core/operators/statements), condition parentheses (core/spellings/condition-parentheses), the error index, the
under-construction error's own class and wording (core/diagnostics/under-construction), zero values in a pattern
hole, and no-hole (core/holes/no-hole); no-absence (core/principles/no-absence) is a principle. one-scope-rule is
RULED (2026-11-30) and folded (core/principles/one-scope); definition-scope rests on it.

### 10.2 Owner questions this proposal moves OUT of the first set

Section 8 item 1 is RULED (category 2), so these go with `explicit-case-at-place`: minus-i-over-result,
widened-labels, flag-over-text-and, flag-over-not-ahead (also carried by lookahead-operator, in set 1),
case-flag-mixed, no-flag-nonregular-and, case-over-backreference, class-member-case, case-flag-in-condition,
flag-reach-criterion. With items 5-7 and the other category-2 blocks: infinite-operand-tier (enumerate-finite);
count-member-edge (hole-count); tuple-parts
(joint-tuples, module-import); index-as-reference and grid3-d-where (reference-params; grid3-d-where is named in
docs/dev/lanes/predfold1132_report.md, not in the record). RULED 2026-12-01 and so no longer open: condition-group
(condition-placement, set 1), optional-entry-edges and optional-label-general (defaults-optional), export-choice
(module-import, with default-imports and nested-binding-list), number-in-loop (group-numbers, category 3). With (b), ahead-placement and quantified-test's `^A` half are now IN
the first set (section 10.1).

### 10.3 Main's questions in category 1 (architecture)

From `graph_form_findings.md` section 8.2: where the form sits (syntax-graph: today's AST with new kinds, a tree
before it, or between AST and NFA); where the case mark lives against D23 (char-edge-case-mark); how much tagged
identity the first build carries (tag-edges) and the register allocation (tagged-dfa-registers); one merged product
or lockstep (checker-product); the lookaround direction and mechanism (lookahead-obligation, in set 1 since (b));
whether product-region edges can keep their case mark (checker-product, section 8 item 1). Which constructs the
first build judges on the VM is no longer a set-1 question: none, unless the program opts in (vm-checker-call);
whether a written program needs the VM at all is the compile verdict on it.

## 11. What is NOT decided

- The grouping: every category not ruled by first-build-engine (b), every block boundary, every dependency and every
  builder is the lane's proposal for him to rule. The record says so: "The grouping itself is NOT ruled: a lane
  proposes, he rules."
- The order of work. The phases are dependency order, not a schedule (section 1). Three orders bear on the same
  machinery and none of them is a schedule for the predicate set: cond_family.md section 5 ("Dependency graph and
  the first piece") is an order-free unlock graph over the conditions family's members, whose "Piece that unlocks
  the most" is C3, the checker product (here `checker-product`, with its lookaround row `lookahead-obligation`);
  D193 item 1 rules that piece first for pcrec ("Speed leads"); and D193 item 6 gives [COND-FAMILY] the order of the
  shared pieces. This document's edges are the finer graph over the same members and contradict neither: where
  section 5 and this document both name a piece, the dependency facts agree. Main orders the shared work and integrates it with
  existing code as it goes (who-orders-shared, confirmed; D193 item 6 is main's to amend). D77 (a measured trigger: [ENG-LOOK]'s re-count) and D153 (remodel first: the
  product touches `src/ir/` DFA construction) still gate any build the phases imply (D193 "Related"). A single
  declared unit table read by both this grouping and cond_family.md section 5 is a PLAN item (r119 OWNERFIT-10),
  not done here.
- The method's reading of "depends on": design dependency and build dependency are taken as one here. A block
  can often be DESIGNED before its dependencies are built (the label hub needs no automaton), so the phases are an
  order for building, and a looser order for design (section 4, "two tracks").
- Whether "built" blocks count as candidates: his rule is applied literally; none of the three first candidates
  exists today, so the question does not bite.
- Which remedies exist at a size cap and which targets admit them (size-policy, not ruled beyond the
  mechanism); the spellings of targets and switches (parked/ideas/capability-optins).
- The label hub as four blocks: C8 finds its pieces citing each other both ways (export-visibility with
  argument-labels and path-resolver; label-dag with export-visibility and path-resolver); the lane waived them as
  read order and kept four blocks; one block is the alternative.
- No architecture: where any block lives in `src/` is main's (architecture note first; the findings document is
  its input). No build go: nothing here starts one.
- Parked pieces stay parked: a "no block" row naming a block only says where the idea would attach.
