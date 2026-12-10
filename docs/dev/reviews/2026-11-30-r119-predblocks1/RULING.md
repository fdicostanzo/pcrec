# RULING findings, round r119 predblocks1

## Findings

### RULING-1  "precedence is a reading" understates: the record RULES most of the precedence order
- status: CONFIRMED. Subject §4: "`expression-parser` ... its structure (statements, bindings, precedence) is a reading that no ruling has contradicted"; TSV expression-parser status: "precedence is a reading". Record COND-FAMILY.md:2902-2912 (2026-11-17 OWNER RULINGS sequence-precedence: "binds tighter than & and |"; ADDENDUM 3084 "RULED": a postfix quantifier binds tightly, order "postfix quantifier; the sequence operator; `&`; `|`"). core.md:2708 table rows 2, 6, 7, 9 say "ruled" (quantifiers, sequence, `&`, `|`); only rows 1, 3, 4, 5, 8, 10 and the head/statement rows are readings. Also `core/operators/bindings` (named in "bindings") is "ruled 2026-11-22" (core.md:2743), not a reading; only `core/operators/statements` (3103) and `core/spellings/condition-parentheses` (3460) are readings besides precedence.
- severity: doc
- effort: small ; blast radius: §4 sentence, TSV status of expression-parser; a reader would think the order of `SEQ`/`&`/`|` is open
- where: §4 last bullet; blocks.tsv expression-parser status; COND-FAMILY.md:2902,3084; core.md:2708-2740
- proposed disposition: FIX-NOW (say "precedence is partly ruled: the order of quantifier, sequence, `&`, `|`; the rest is a reading"; drop "bindings" from the readings list)

### RULING-2  spelling-by-scope and zero-bound-alone listed as open owner questions; the record says they FOLLOW BY DERIVATION from the ruled one-scope-rule
- status: CONFIRMED. Subject §9.1 rows "4 | definition-scope | spelling-by-scope" and "13 | bare-condition-hole | zero-bound-alone"; TSV definition-scope/bare-condition-hole status list them as "owner:". Record COND-FAMILY.md:13692 (the one-scope-rule RULING entry): "r117 items 9 spelling-by-scope, 14 zero-bound-alone, 24 call-is-body and binding-fixed's open list follow by derivation (each to be tested, not applied unread)". Class there: the manager's reading, NOT ruled, "to be tested" by the next fold lane. The subject says one-scope-rule is ruled and not yet folded, but never says that two of its listed open questions are, on the record, expected to close by that ruling. (bound-argument-in-loop is correctly open: 13688 "stays a question".)
- severity: design
- effort: small ; blast radius: §9.1, TSV status (definition-scope, bare-condition-hole); the owner is asked questions the record expects not to need asking
- where: §9.1 rows phase 4 and 13; TSV; COND-FAMILY.md:13692
- proposed disposition: FIX-NOW (mark both "expected to follow from one-scope-rule by derivation, unfolded, not ruled")

### RULING-3  Eight §9.1/§9.2 slugs are defined nowhere in the tree; the subject glosses none and its piece attachments are the lane's own inference, undeclared
- status: CONFIRMED. bound-argument-in-loop, direct-first, list-under-label, underscore-everywhere, spelling-by-scope, boundary-in-filter, quantified-test, zero-bound-alone occur in the record ONLY as a one-line list (COND-FAMILY.md:13645-13647, r117's accepted OWNER-QUESTION list) and in the subject/TSV/checker output; `grep -rl 'direct-first\|list-under-label' R/tree/docs` returns COND-FAMILY.md, building_blocks.md, blocks.tsv, blocks_check.out only. The r117 review is not in the tree. §9.1's "piece" column attaches them to pieces that are themselves RULED (core/labels/rule/list-over-label ruled 2026-11-28 core.md:807; gate-beside-optional ruled 2026-11-28; core/labels/flow ruled 2026-11-27; core/holes/in-filter ruled 2026-11-18; core/operators/bindings/unspecified ruled 2026-11-23). The header declares only two coined slugs; the subject does not say that the other attachments are its inference, and a slug with no definition cannot be checked as "still open" by anyone reading the tree.
- severity: doc
- effort: small ; blast radius: §9.1 (8 rows), reader cannot tell what is asked
- where: §9.1; COND-FAMILY.md:13645-13647
- proposed disposition: DOC (one line in §9.1: these are r117's queue names, defined only in review r117's draft; the piece column is the lane's attachment)

### RULING-4  grid3-d-where (§9.2) exists only in a lane report, not in the record, predicate documents or findings
- status: CONFIRMED. `grep -rn grid3-d-where R/tree/docs` finds docs/dev/lanes/predfold1132_report.md:112 and the TSV only. The header's "two coined slugs" disclosure does not cover it, and the sources the subject names (record, predicate documents, graph_form_findings) never use it. Also `ahead-placement` is only in graph_form_findings/r118 notes (findings §8.1, ok) and `case-flag-mixed`, `flag-over-text-and`, `flag-over-not-ahead` likewise findings §8.1 (ok).
- severity: doc
- effort: small ; blast radius: §9.2 reference-params entry
- where: §9.2 "index-as-reference, grid3-d-where (reference-params)"; TSV reference-params status
- proposed disposition: DOC (cite predfold1132_report.md for it or mark it as taken from that report)

### RULING-5  "retrofitting [the mark] is his named concern" misattributes the owner's retrofit worry
- status: CONFIRMED. Subject §8 item 1: "The mark is the seam (D23 folds at parse today; retrofitting it is his named concern)"; §4: "the owner's retrofit concern in its smallest form"; TSV char-edge-case-mark reason: "retrofitting it is the owner's retrofit worry". The record's only retrofit words (COND-FAMILY.md:13741-13752, 2026-11-30 OWNER PROPOSAL): "My concern with not considering that now is it will be harder to retrofit considering the operations may need to be defined with them in mind" -- "that" is captures in the DFA (the paragraph is about "captures in dfa"). He did not name the case mark. The subject's phrase "smallest form" marks an extension in §4, but §8 item 1 states it as his named concern with no such marker; the reason is load-bearing for putting the mark in category 1.
- severity: design
- effort: small ; blast radius: §8 item 1, §4, TSV reason column for char-edge-case-mark
- where: §8 item 1; §4 fourth bullet; blocks.tsv char-edge-case-mark; COND-FAMILY.md:13741-13752
- proposed disposition: FIX-NOW (say: his named concern is captures in the DFA; applying it to the case mark is the lane's extension, a choice for him)

### RULING-6  compile-error-refusal: "is ruled and small" omits that the under-construction error's own class and wording are a reading
- status: CONFIRMED. Subject §4: "`compile-error-refusal` is ruled and small"; TSV status "ruled; the error index is a reading". The block's own description is "the compile error and the separate under-construction error"; core.md:3360 `core/diagnostics/under-construction` is "reading 2026-11-18" ("keeps its own class, worded as under construction (the manager's call)"), and core.md:3320 errors "reading 2026-11-27" incl. "no setting disables one". Only the sign itself (core/principles/build-later, conservative-first) is ruled. §9.1's closing list ("the error index") also omits it.
- severity: doc
- effort: small ; blast radius: §4, §9.1 readings list, TSV status
- where: §4 last line; TSV; core.md:3360
- proposed disposition: DOC (add "the separate class of the under-construction error" to the readings)

### RULING-7  Several "ruled" TSV statuses and §9.1's readings list omit non-ruled pieces the blocks carry
- status: CONFIRMED (checked every piece heading of each block against the TSV status). Blocks stated plain "ruled" or with a partial list while a mapped piece is a reading/open: label-test has NO pieces ("-") yet status "ruled" (traces to no piece; its entry is inside core/conditions/form); hole-name "ruled" but core/holes/zero-values/name is reading (core.md:2441); lib-wrappers lists quoted, list_of, rx.classes but not lib/control/atomic reading (420) or core/principles/stated-behaviour reading (101); expression-parser omits statements (reading 3103) and condition-parentheses (reading 3460) from its status; hole-pattern omits core/holes/no-hole reading (2701); module-import omits core/modules/default-set and /export readings (3221, 3253); condition-placement omits core/model/table reading (170) (shared with built priority-nfa). §9.1's tail list of readings ("the place table, ..., precedence, the error index, zero values in a pattern hole") misses statements, condition-parentheses, no-hole and the under-construction error. Category-1 "ruled" blocks set-value (core/principles/no-absence is "principle", not ruled, core.md:37) likewise.
- severity: doc
- effort: small ; blast radius: TSV status column, §9.1 tail; the CONFIRM list is incomplete (the checker tests structure, not status vs piece headings)
- where: blocks.tsv rows named; §9.1 last paragraph
- proposed disposition: DOC (complete the readings list; give label-test its piece, core/conditions/form)

### RULING-8  §4 "Five category-1 blocks exist ... Their design status is 'built'" overstates pcre-literal-parse
- status: CONFIRMED. TSV status of pcre-literal-parse is "built (PCRE text); partly; owner: label-only-group spelling (under construction)", and the subject itself lists it in §9.1 as carrying an open owner slug. Minor.
- severity: nit-level doc
- effort: small ; blast radius: §4 third bullet
- where: §4; TSV
- proposed disposition: DOC

## PROBED-AND-HELD


- Owner quotes: both block quotes (1213 and 480 normalized chars) and both entry titles in building_blocks.md section 1 match COND-FAMILY.md:13786-13801 word for word (whitespace-normalized substring test); the "NOT ruled" sentence (13812) matches; §7 phrases "benefit the compiler itself", "the dfa capture work", "the intermediate form work", "the set manipulation" and §8 "all dfa unless specified by user" (10728) and "things that can be defined within the predicate language itself" are verbatim. TSV double-quoted strings: "I expect regular intersections", "the same", "requires module 'X'" verbatim; "a second syntax" is a manifesto quote, not the record's.
- Classes: first-set-test is a RULING on method (13809), proposal-to-proceed a PROPOSAL (13786-13799); all-dfa "stated, not ruled" true (core.md:88-90; record 10728 class GOAL); graph-form captures-in-DFA target "proposed, not ruled" true (13741 PROPOSAL; 13755 rules steps 1&2 only); one-scope-rule "ruled, not yet folded" true (13675 RULING "yes"; "NOT FOLDED"; no hit in design/predicates); bound-argument-in-loop correctly still open (13688); look-label-past-stretch "CONFIRM candidate" matches findings:603-606; last-placement-warning "filed, not asked" matches 13631.
- 29 category-1 rows: status checked against piece headings; 6 "ruled" rows and 5 "built" rows examined (findings above); the other 18 name their open slugs, each present in record, core.md or findings (all but the eight in RULING-3, grid3-d-where in RULING-4, and the two declared coinages).
- §9 slugs: no already-answered slug found listed as open (minus-i-over-result asked/unanswered 13600; optional-label-general re-opened 9756; tuple-parts open 5500; case-flag-by-spelling ruling settles flag-inside-and-side only, not a §9.2 slug); no ruled slug listed as open other than the derivation caveat in RULING-2.
- 11-27/28 rulings: 43 OWNER RULING entries, 37 tagged core/labels: "most of the 2026-11-27/28 rulings" holds.

CRITIC COMPLETE
