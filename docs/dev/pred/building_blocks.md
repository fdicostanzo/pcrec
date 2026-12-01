# The predicate language as building blocks: a proposed grouping into three categories

Lane predblocks1 (opus), 2026-11-30, branch `lane/predblocks1` cut from `lane/pred-rev28`. A PROPOSAL for the
owner to rule. Nothing here is ruled: the categories of every block, the block boundaries and the phases are the
lane's reading. Two question slugs are the lane's coinage where the findings name a question without one:
case-relation-beyond-ascii and back-to-text-view. The data is `docs/dev/lanes/predblocks1_evidence/blocks.tsv`; the checker and its committed output
are `blocks_check.py` and `blocks_check.out` beside it. Every count below is that output's.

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

## 2. The method, as applied

1. **Blocks, not pieces.** A building block is a unit that can be designed, built and tested on its own: a
   mechanism (the checker product, the label resolver) or a language construct whose meaning stands alone (the
   condition record). The pieces of `docs/design/predicates/core.md`, `library.md` and `parked.md` (334 tags,
   headings included) are mapped onto blocks. A piece may map to several blocks; when those blocks sit in different
   categories the piece is PARTIAL (section 6).
2. **Every piece is accounted for.** 230 pieces are named by a block. The other 104 rows are "no block" rows, each
   with its reason: a section heading (23), a principle of method rather than mechanism (5), a piece under
   construction with nothing defined (13), library content, a collected table or a naming rule (3), or a parked
   idea (60). A parked or undefined piece names the block it would extend when its trigger fires, where there is
   one, so the parked list stays attached to the graph.
3. **Dependencies** are "cannot be designed or built without": `label-test` depends on `path-resolver` because a
   test names its label by a path.
4. **The categories.** The lane's test for each block (its reading of his three sentences):
   - **1, core built together**: a block whose design fixes an interface other blocks depend on (the form's leaf
     and nodes, the product's state key, the scope frame, the label resolver), or without which no program of the
     language runs (a literal, `&`, a condition).
   - **2, core added later as a unit**: a block that plugs into a category-1 interface without changing it, so the
     first build can refuse its construct with the under-construction error (core/principles/build-later) and add
     it later with no existing answer moving (core/principles/conservative-first).
   - **3, the rest**: a small modification of a core block (one more hole position, one more warning), or
     something defined in the language itself (every `defined: language` library body).
5. **Category 1 must be closed**: no category-1 block depends on a category-2 or -3 block. The checker enforces it
   (check C6).
6. **Phases** are dependency depth inside category 1: phase 1 holds the blocks that depend on nothing; a block's
   phase is one more than its deepest dependency. The **first candidates** are his rule applied literally: the
   category-1 blocks that depend on nothing and are depended upon.

## 3. The blocks, by category

72 blocks: 29 in category 1, 30 in category 2, 13 in category 3. Meaning in one line each; the TSV carries the
pieces, the reason for the category, the pcrec benefit and the design status.

### 3.1 Category 1 (29): core, built together

| block | what it is | depends on |
|---|---|---|
| char-edge-case-mark | a character edge: the set as written, folded or not, and a case mark (own, file, open) | - |
| expression-parser | the predicate text: statements, bindings, precedence, strings | - |
| compile-error-refusal | the compile error and the separate under-construction error | - |
| syntax-graph | the form's nodes over edges: sequence, ordered alternation, repeat, group, assertion, boxes | char-edge-case-mark |
| pcre-literal-parse | a `/.../` literal as full PCRE under its file's options, plus the hole mark | syntax-graph, compile-error-refusal |
| priority-nfa | Thompson priority NFA, PCRE's order and empty-iteration rule | syntax-graph |
| vm-engine | the backtracking matcher | syntax-graph |
| kind-check | can match, can filter, a test; the place table | syntax-graph, compile-error-refusal |
| set-value | one type: a value is an rx; absence is never a member | syntax-graph |
| pattern-combinators | the sequence operator, alternation, quantifiers, brace counts | expression-parser, syntax-graph |
| subset-dfa-min | subset construction and minimization | priority-nfa |
| tag-edges | group tag edges; the product state key carrying B's ordered thread list and the first-path rule | priority-nfa |
| definition-scope | one-scope-rule: a definition is settled where written; a use receives the finished pattern | expression-parser, pcre-literal-parse |
| checker-product | the one product: A with a checker for B over the stretch; `~` by inverted accept | priority-nfa, subset-dfa-min, tag-edges |
| hole-pattern | `${X}` placed as `(?:X)`; several values one alternation; zero values never match | definition-scope, pcre-literal-parse, kind-check |
| label-tags-runtime | a label's value at match time: reset on entering a branching, last pass's own value | tag-edges, vm-engine |
| mode-driver | WHOLE, SEARCHED, FIND-ALL | priority-nfa, subset-dfa-min, vm-engine |
| state-budget-refusal | a state or size cap past which a piece is refused, naming it | subset-dfa-min, compile-error-refusal |
| vm-checker-call | the VM running a checker automaton over a span (cond_family.md C4) | vm-engine, subset-dfa-min |
| macro-call | macros with pattern parameters; one head; defaults; `_` | definition-scope, hole-pattern |
| operand-context-check | per path, refuse an operand whose answer looks outside its stretch | checker-product, compile-error-refusal |
| label-dag | a definition's labels as levels: part labels, groups, gates | definition-scope, hole-pattern, macro-call |
| export-visibility | public and private labels, export lists, a list as a door, walls | label-dag |
| path-resolver | a read `a.b.h` to its settings: gates, one path in view, last placement | label-dag, export-visibility |
| argument-labels | labels across a call: the caller's, the shorthand, a placed parameter | path-resolver, macro-call |
| label-test | the entry `h: S`: a label's text tested against a set | label-tags-runtime, vm-checker-call, set-value, path-resolver |
| condition-record | `(h: S, ...)`, two-valued, `!` of a test | label-test, expression-parser |
| condition-placement | a condition as a sequence operand, reading labels as they stand; no quantifier | condition-record, pattern-combinators |
| bare-condition-hole | a condition alone in a hole; a bound condition naming no label of its own refused | condition-placement, hole-pattern |

### 3.2 Category 2 (30): core, added later as units

| block | what it is | depends on |
|---|---|---|
| explicit-case-at-place | an explicit `i`/`-i` at a place widens the open edges; case closure of product edges | char-edge-case-mark, hole-pattern, checker-product |
| file-options | `@options(..)`, the weak `i`, `@options.strict` | char-edge-case-mark, expression-parser |
| lookahead-obligation | a lookaround evaluated inside the product so it leaves the VM | checker-product, tag-edges |
| lookahead-operator | `^A`, `!^A`, `!` over a lookaround | lookahead-obligation, pattern-combinators, condition-record |
| label-test-in-product | a label test as a checker in the product (cond_family.md C3 row 1) | checker-product, label-tags-runtime, label-test |
| tagged-dfa-registers | the tagged product to a tagged DFA, register allocation | tag-edges, subset-dfa-min, label-tags-runtime |
| lockstep-or-lazy | k operand automata side by side, or a lazy DFA | checker-product, state-budget-refusal |
| emptiness-equivalence | is a set empty; are two sets equal (`assert`) | checker-product, subset-dfa-min |
| back-to-text | the form printed as predicate or PCRE text | syntax-graph, checker-product |
| numeral-range-set | canonical numerals; `<n` as a set | set-value |
| match-time-read | `$y` as a one-string rx known at match time | label-tags-runtime, vm-engine, path-resolver |
| enumerate-finite | a finite rx's strings in PCRE's order, refused when infinite | priority-nfa, state-budget-refusal, set-value |
| lift-arrays | arrays are alternations; operations lift over enumerations | enumerate-finite, set-value |
| hole-count | the count hole | lift-arrays, hole-pattern |
| hole-class | class-member, range-end and negated-class holes | lift-arrays, hole-pattern |
| hole-value | a hole holding an expression over reads | match-time-read, hole-pattern, lift-arrays |
| arithmetic | `+ - * %` on numerals, nothing outside the domain | lift-arrays, numeral-range-set |
| runtime-compare | a computed value either side of `:`; `<$end` | match-time-read, arithmetic, numeral-range-set, condition-record |
| defaults-optional | the default `h = v` and the optional entry `?:` | condition-record |
| joint-tuples | tuples and joint entries in dictionary order | condition-record, numeral-range-set |
| label-array | `@h`, every setting in order; `h[k]` | label-tags-runtime, path-resolver |
| group-questions | `some`, `count`, `occurs`; group truth | label-array, label-test |
| match-so-far-zero | `0`, the match so far from its definition's start | condition-placement, label-tags-runtime |
| effects-capture | what the caller receives as captures; the capture request | label-tags-runtime, path-resolver, condition-record |
| symbol-params | a symbol parameter `a=` | macro-call, argument-labels |
| reference-params | a label reference parameter `=date` | symbol-params, path-resolver |
| map-value | `{a = A}`, `.` and `[key]` | set-value, definition-scope, path-resolver |
| module-import | `import`, binding lists, `(=)`, the default set, exports | map-value, definition-scope |
| warning-framework | named warnings, selectors, `@warn` | compile-error-refusal, expression-parser |
| atomic-with-conditions | a condition inside an atomic part | condition-placement, vm-engine |

### 3.3 Category 3 (13): small modifications, and what the language defines itself

| block | what it is | depends on |
|---|---|---|
| hole-name | the group-name hole | hole-pattern, pcre-literal-parse |
| hole-option | the option hole | hole-pattern, pcre-literal-parse |
| group-numbers | a number names a group only without ambiguity | path-resolver, label-tags-runtime |
| metadata-index | `X.a.index` | map-value, label-tags-runtime |
| single-value-functions | `left`, `strlen` over enumerated strings | enumerate-finite, lift-arrays |
| form-keyed-warnings | `$x & S`, nullable hit, consuming test | warning-framework |
| last-placement-warning | the off-by-default last-placement warning | warning-framework, path-resolver |
| lib-wrappers | padded, quoted, contains, startsWith, endsWith, anchored, anything, atomic, list_of, rx parts | macro-call, hole-pattern, argument-labels, checker-product, pattern-combinators, hole-class |
| lib-counted | padded_to, prefix_in, rx.repeat, occurrences, hits | lib-wrappers, hole-count |
| lib-control | peek, when | lookahead-operator, lib-wrappers, condition-placement |
| lib-derived | any_case, between, every, length, month_numbered | explicit-case-at-place, numeral-range-set, group-questions, metadata-index, lib-wrappers |
| lib-natives-compile-time | join, records, file_text, each, pattern | enumerate-finite, lift-arrays, definition-scope |
| runtime-param | `param(rx)` | match-time-read |

## 4. The core's phases and the first candidates

From `blocks_check.out`, dependency depth inside category 1 (blocks marked * exist in pcrec today):

| phase | blocks |
|---|---|
| 1 | char-edge-case-mark, compile-error-refusal, expression-parser |
| 2 | syntax-graph |
| 3 | kind-check, pattern-combinators, pcre-literal-parse*, priority-nfa*, set-value, vm-engine* |
| 4 | definition-scope, subset-dfa-min*, tag-edges |
| 5 | checker-product, hole-pattern, label-tags-runtime, mode-driver*, state-budget-refusal, vm-checker-call |
| 6 | macro-call, operand-context-check |
| 7 | label-dag |
| 8 | export-visibility |
| 9 | path-resolver |
| 10 | argument-labels, label-test |
| 11 | condition-record |
| 12 | condition-placement |
| 13 | bare-condition-hole |

**FIRST CANDIDATES** (depend on nothing, depended upon): **char-edge-case-mark**, **compile-error-refusal**,
**expression-parser**. No category-1 block depends on nothing while nothing depends on it.

What the phases say (the lane's reading):

- **Two tracks meet late.** The AUTOMATON track (phases 2-5: syntax-graph, priority-nfa, tag-edges,
  checker-product) and the NAME track (definition-scope, hole-pattern, macro-call, then the label hub, phases 4-9)
  are independent until `label-test` (phase 10) needs both a resolved path and a runtime label. Design can run on
  both at once.
- **The label hub is a serial chain** (label-dag, export-visibility, path-resolver, argument-labels): four
  phases one block wide. It is the most ruled part of the language (most of the 2026-11-27/28 rulings) and the
  longest path to a condition.
- **Five category-1 blocks exist in pcrec today** (the PCRE parser, the priority NFA, the subset DFA, the VM,
  the match modes). Their design status is "built"; what the predicate work adds to them is a new leaf
  (char-edge-case-mark) and new nodes (syntax-graph), which is why `syntax-graph` sits at phase 2 in front of
  three built blocks: the existing blocks must accept the widened leaf and the hole and region kinds.
- Of the first candidates, **char-edge-case-mark** is the one with pcrec weight: D23 folds case at parse time
  (`cls_casefold`, src/parse/parse.c), so where the mark lives is main's question
  (`graph_form_findings.md` section 8.2) and the owner's retrofit concern in its smallest form.
  `expression-parser` waits on the spellings review for its surface only; its structure (statements, bindings,
  precedence) is a reading that no ruling has contradicted. `compile-error-refusal` is ruled and small.

## 5. The dependency graph outside the core

Category 2 and 3 blocks hang off category 1 as follows (each arrow "depends on"; only the category-1 block each
attaches to is shown):

| attaches to (category 1) | category 2 blocks | category 3 blocks |
|---|---|---|
| char-edge-case-mark | explicit-case-at-place, file-options | - |
| checker-product | explicit-case-at-place, lookahead-obligation, label-test-in-product, lockstep-or-lazy, emptiness-equivalence, back-to-text | lib-wrappers |
| tag-edges, label-tags-runtime | tagged-dfa-registers, match-time-read, label-array, effects-capture, match-so-far-zero | group-numbers, metadata-index |
| state-budget-refusal, priority-nfa | enumerate-finite, then lift-arrays, hole-count, hole-class, hole-value, arithmetic | single-value-functions, lib-natives-compile-time |
| set-value | numeral-range-set, map-value | - |
| condition-record, condition-placement | defaults-optional, joint-tuples, runtime-compare, lookahead-operator, atomic-with-conditions, match-so-far-zero | lib-control |
| macro-call, argument-labels | symbol-params, then reference-params | lib-wrappers |
| path-resolver, definition-scope | map-value, module-import, label-array | last-placement-warning |
| compile-error-refusal, expression-parser | warning-framework | form-keyed-warnings |

Two category-2 chains are long enough to be phased in their own right when they open: enumerate-finite ->
lift-arrays -> arithmetic -> runtime-compare (the value world), and lookahead-obligation -> lookahead-operator ->
lib-control (the lookahead world).

## 6. Partial pieces

16 document pieces map to blocks in more than one category (blocks_check.out, "partial pieces"). How each splits:

| piece | category 1 part | later part |
|---|---|---|
| core/holes/resolve | resolve to one pattern in its own environment, then place (definition-scope, hole-pattern) | an explicit `i` around the place applies to it (explicit-case-at-place, 2) |
| core/holes/flags | what is inserted resolves from its own file's defaults (char-edge-case-mark) | the explicit `i` at the hole (explicit-case-at-place, 2) |
| core/holes/flags/in-filter | `&` or `~` inside a hole resolved first (checker-product) | the `i` widening that one result (explicit-case-at-place, 2) |
| core/principles/rx-owns-flags | an rx's own flags are on its edges (char-edge-case-mark) | inheriting an explicit `i` (explicit-case-at-place, 2) |
| core/principles/meaning-not-spelling | the form judges the resulting graph (syntax-graph) | the case-flag-by-spelling exception (explicit-case-at-place, 2) |
| core/principles/composed-at-point | a condition sees its own definition's composition (definition-scope) | `0` as the match so far (match-so-far-zero, 2) |
| core/principles/all-dfa | a defined refusal at the cap (state-budget-refusal) | lookaheads and label tests in the product, lockstep or lazy (2) |
| core/patterns/atomic | atomic regex text, PCRE's meaning (pcre-literal-parse) | a condition inside an atomic part (atomic-with-conditions, 2) |
| core/patterns/lookaround | lookarounds in regex text, judged on the VM; their labels visible after (pcre-literal-parse, label-tags-runtime) | lookarounds folded into the product (lookahead-obligation, 2) |
| core/labels/labels-vs-captures | the label's value (label-tags-runtime) | what the caller receives as a capture (effects-capture, 2) |
| core/labels/export/capture-export | a part's named group is a label, exported by the label rules (export-visibility) | the capture request (effects-capture, 2) |
| core/filters/negation | `!` of a condition (condition-record) | `!` of a lookaround, of a group question (lookahead-operator, group-questions, 2) |
| core/filters/family | `!c`, `~` (condition-record, checker-product) | `^A`, `!^A` (lookahead-operator, 2) |
| core/values/functions | `enumerate` under a function (enumerate-finite, 2) | the functions themselves (single-value-functions, 3) |
| lib/convention/argument-labels | the door mechanism (argument-labels, 1) | the provided bodies' use of it (lib-wrappers, 3) |
| lib/modifiers/any-case | the place widening (explicit-case-at-place, 2) | the body `/(?i:${[(=) = rx]})/` (lib-derived, 3) |

The largest split is the case story: the leaf's mark is category 1, every use of an explicit flag at a place is
category 2. That split is the lane's main proposal (section 8).

## 7. What pcrec gains from the core

His words: core pieces should "benefit the compiler itself ... the dfa capture work, the intermediate form work,
the set manipulation". Per category-1 block, from the TSV's pcrec_benefit column (sites from
`graph_form_findings.md` section 4.5, rows and siblings from its section 8.3):

| his phrase | core blocks | pcrec site or plan row |
|---|---|---|
| "the intermediate form work" | syntax-graph, char-edge-case-mark | today's AST kinds (src/core/internal.h) gain hole and evaluated-region kinds and a widened leaf; the D23 fold site; manifesto F2's "a second syntax" |
| "the set manipulation" | checker-product, operand-context-check | [ENG-LOOK] (lookaround by product), [POSTFACT] (one product shared with it), [NEVER-MATCH] (an empty product), [AUTOMATON-KIT] (product, complement), D196 addendum 2 (lookarounds lowered to intersections; XOR equivalence `--compare X Y`) |
| "the dfa capture work" | tag-edges, label-tags-runtime | [ENG-TDFA] (start tags recover a match start with no reverse pass); captures in the DFA |
| (the composer) | definition-scope, hole-pattern, label-dag, export-visibility | the composer src/parse/rxt_compose.c ([DD-13b] W1.3, D89): a definition settled in its own file; label tiers DELIVERED, HIDDEN, ERASED |
| (the VM side) | vm-checker-call | [VLOOKBEHIND] stage 2; A-REV's reverse run hosted in a VM body (cond_family.md M6) |
| (growth) | state-budget-refusal | pcrec's 32,000-state cap; [ENG-COUNT] |
| (existing) | priority-nfa, subset-dfa-min, vm-engine, mode-driver, pcre-literal-parse | built; [DFA-MIN-FAST] improves subset-dfa-min |

Category-2 blocks with a pcrec benefit: lookahead-obligation ([ENG-LOOK], [VLOOKBEHIND], A-REV),
tagged-dfa-registers ([ENG-TDFA]; capspike F4's allocator), emptiness-equivalence ([NEVER-MATCH],
`pcrec_dfa_pair_matches_nothing`, `--compare`), back-to-text (the planned `--emit-composed`), lockstep-or-lazy (M10
pricing), match-so-far-zero ([ENG-TDFA]'s start tags are the same thing). The blocks of the name track past the
composer (path-resolver, argument-labels, macro-call) and the condition blocks have no pcrec client named on the
record: "none" in the TSV.

So the three things he named are all category 1 or attach directly to it: the intermediate form
(syntax-graph and its leaf) is phase 1-2, the set manipulation (checker-product) is phase 5, and the capture work
splits into its seam (tag-edges, phase 4, category 1) and its build (tagged-dfa-registers, category 2).

## 8. What the grouping proposes, and the choices inside it

These are the lane's proposals; each is a place he may rule differently.

1. **The explicit case flag at a place is category 2; the case mark on the leaf is category 1.** The mark is the
   seam (D23 folds at parse today; retrofitting it is his named concern). The widening carries most of today's
   open owner questions (eleven slugs, section 9.2). A first build refuses an explicit flag around a hole or a
   result as under construction. If he rules it into category 1, `explicit-case-at-place` brings those eleven
   questions into the first set's design.
2. **Conditions run on the VM in the first build** (`vm-checker-call`, cond_family.md C4); the label test in the
   product (C3 row 1) is category 2. The alternative puts `label-test-in-product` in category 1, which also pulls
   `tagged-dfa-registers` in (a condition kept in the DFA needs its labels there). His stated goal "all dfa unless
   specified by user" (core/principles/all-dfa, stated, not ruled) argues for the alternative; the size of the
   first set argues for the proposal.
3. **Lookarounds stay on the VM in the first build**; folding them into the product is category 2, with the
   language's `^A` operator. Regex text with lookarounds still works in category 1 (PCRE's meaning, the VM).
4. **Macros with pattern parameters are category 1**; symbol and reference parameters are category 2. Every
   library body is a macro, and resolve-then-insert made a placed parameter and a hole one mechanism, so the gate
   rule cannot be designed without calls.
5. **Comparisons (`<n`) are category 2.** A comparison is one more set generator; no category-1 interface moves
   with it. Category-1 conditions test against any rx.
6. **Modules, imports and `@options` are category 2.** A first build provides the library's names built in, and
   a file without options is the case the mark's `file` value is designed for.
7. **Every `defined: language` library body is category 3**, as his third category says ("things that can be
   defined within the predicate language itself"), and so are the natives that only list or read compile-time text.

## 9. Open questions in the first set

His next step is "completing the design" of category 1. These are the open questions the category-1 blocks still
carry, from each block's status (blocks_check.out, last section), with the piece each sits on.

### 9.1 Owner questions in category 1

| phase | block | slug | piece |
|---|---|---|---|
| 1 | char-edge-case-mark | and-edge-mark (whose mark a letter made by `&` carries; the seam must hold either answer) | core/holes/flags/in-filter (graph_form_findings.md section 8.1) |
| 1 | char-edge-case-mark | case-relation-beyond-ascii (the lane's slug; the findings give it none: the case relation an `i` uses beyond ASCII) | core/holes/flags (section 8.1, "also carried") |
| 1 | expression-parser | the spellings review | core/spellings/placeholders |
| 3, 5 | pcre-literal-parse, label-tags-runtime | label-only-group (its spelling; under construction) | core/labels/label-only-group |
| 4 | definition-scope | bound-argument-in-loop | core/holes/resolve, core/operators/bindings |
| 4 | definition-scope | spelling-by-scope | core/principles/meaning-not-spelling |
| 4 | tag-edges | the captures-in-DFA target (proposed 2026-11-30, not ruled) | core/labels/labels-vs-captures |
| 5 | checker-product | right-labels-pass (B's labels: its first whole path on the stretch) | core/filters/and |
| 5 | hole-pattern, macro-call | underscore-everywhere | core/operators/bindings/unspecified, core/holes/zero-values |
| 5 | state-budget-refusal | size-policy (which of the seven remedies are language) | core/principles/all-dfa |
| 6 | macro-call | bound-argument-in-loop | core/operators/bindings |
| 6 | operand-context-check | look-label-past-stretch (a CONFIRM candidate under conservative-first) | core/filters/operand-context |
| 6 | operand-context-check | boundary-in-filter | core/holes/in-filter |
| 7, 8 | label-dag, export-visibility | list-under-label | core/labels/rule/list-over-label |
| 9 | path-resolver | direct-first | core/labels/flow, core/labels/rule/gate-beside-optional |
| 9, 10 | path-resolver, argument-labels | listed-place-own-name | core/labels/rule/gates |
| 12 | condition-placement | condition-group | core/conditions/quantified/group |
| 12 | condition-placement | quantified-test | core/conditions/quantified |
| 13 | bare-condition-hole | zero-bound-alone | core/holes/bare-condition/zero-binding |

Readings in category 1 that are not yet ruled (each a CONFIRM, not an open choice): the place table
(core/model/places), the label kinds table (core/labels/rule/kinds), forwarded-place, sent-over-body-label,
precedence, the error index, zero values in a pattern hole. one-scope-rule is RULED (2026-11-30) and not yet
folded; definition-scope's design depends on that fold.

### 9.2 Owner questions this proposal moves OUT of the first set

If section 8 item 1 stands, these go with `explicit-case-at-place` to category 2: minus-i-over-result,
and-edge-mark (its answer; the seam stays), widened-labels, flag-over-text-and, flag-over-not-ahead,
case-flag-mixed, no-flag-nonregular-and, case-over-backreference, class-member-case, case-flag-in-condition,
flag-reach-criterion. With items 2-6: ahead-placement and quantified-test's `^A` half (lookahead-operator);
infinite-operand-tier (enumerate-finite); count-member-edge (hole-count); optional-entry-edges,
optional-label-general (defaults-optional); tuple-parts (joint-tuples, module-import); index-as-reference,
grid3-d-where (reference-params); export-choice, default-imports (module-import); number-in-loop (group-numbers,
category 3).

### 9.3 Main's questions in category 1 (architecture)

From `graph_form_findings.md` section 8.2: where the form sits (syntax-graph: today's AST with new kinds, a tree
before it, or between AST and NFA); where the case mark lives against D23 (char-edge-case-mark); how much tagged
identity the first build carries (tag-edges); one merged product or lockstep (checker-product); which constructs
the first build judges in the product (C3) and which on the VM (C4) (vm-checker-call). The lookaround direction
question is category 2's (lookahead-obligation).

## 10. What is NOT decided

- The grouping: every category, every block boundary and every dependency is the lane's proposal for him to
  rule. The record says so: "The grouping itself is NOT ruled: a lane proposes, he rules."
- The method's reading of "depends on": design dependency and build dependency are taken as one here. A block
  can often be DESIGNED before its dependencies are built (the label hub needs no automaton), so the phases are an
  order for building, and a looser order for design (section 4, "two tracks").
- Whether "built" blocks count as candidates: his rule is applied literally; none of the three first candidates
  exists today, so the question does not bite.
- No architecture: where any block lives in `src/` is main's (architecture note first; the findings document is
  its input). No build go: nothing here starts one.
- Parked pieces stay parked: a "no block" row naming a block only says where the idea would attach.
