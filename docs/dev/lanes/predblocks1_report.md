# predblocks1 — the predicate language as building blocks (report)

Lane predblocks1 (opus), 2026-11-30, branch `lane/predblocks1` cut from `lane/pred-rev28`. Brief: apply the owner's
ruled method (record, "2026-11-30 OWNER RULING — first-set-test") to the three predicate documents and propose a
grouping into his three categories (record, "2026-11-30 OWNER PROPOSAL — proposal-to-proceed"). A PROPOSAL: nothing
is ruled; no ids taken; nothing under docs/design/, src/, cli/, lib/, tests/ or scripts/ edited; no build go.

## STATE AT HANDOFF

STATE: done. Committed on `lane/predblocks1`. Rulings file `docs/dev/lanes/predblocks1_rulings.md`: empty at
launch and at handoff; last R-n applied: none. Nothing owed; no box jobs queued.

Deliverables: `docs/dev/pred/building_blocks.md` (368 lines); `docs/dev/lanes/predblocks1_evidence/` (`blocks.tsv`,
`blocks_check.py`, `blocks_check.out`, `CLAUDE.md`). Indexes: `docs/dev/pred/CLAUDE.md` (one line),
`docs/dev/history/claude_md/docs__dev__lanes.md` (one entry).

## WHAT THE DECOMPOSITION SAYS

- 72 building blocks: 29 in category 1, 30 in category 2, 13 in category 3 (blocks_check.out, first line). All 334
  piece tags of core.md, library.md and parked.md are covered: 230 by a block, 104 by a "no block" row with its
  reason (23 section headings, 5 principles of method, 13 under construction with nothing defined, 3 content or
  collected tables, 60 parked ideas, each naming the block it would extend where there is one).
- The category test (the lane's reading of his three sentences): 1 = the block fixes an interface others depend
  on, or no program runs without it; 2 = it plugs into a category-1 interface without changing it, so the first
  build refuses its construct as under construction and adds it later with no answer moving; 3 = a small
  modification, or defined in the language itself.
- The main proposals (building_blocks.md section 8): the case MARK on the leaf is category 1 and the explicit
  case flag at a place is category 2 (which moves eleven open owner slugs out of the first set); conditions and
  lookarounds are judged on the VM in the first build (cond_family.md C4), their product forms are category 2;
  macros with pattern parameters are category 1, symbol and reference parameters category 2; comparisons,
  modules and `@options` are category 2; every language-defined library body is category 3.
- pcrec benefit (building_blocks.md section 7): his three named examples are all category 1 or its seam: the
  intermediate form (syntax-graph, char-edge-case-mark; today's AST kinds and the D23 fold site), the set
  manipulation (checker-product: [ENG-LOOK], [POSTFACT], [NEVER-MATCH], [AUTOMATON-KIT], D196 addendum 2), the
  capture work (tag-edges in category 1 as the seam, tagged-dfa-registers in category 2; [ENG-TDFA]).

## PHASES

Category 1 by dependency depth (blocks_check.out, "phases"): 13 phases. Phase 1: char-edge-case-mark,
compile-error-refusal, expression-parser. Phase 2: syntax-graph. Phase 3: kind-check, pattern-combinators,
pcre-literal-parse, priority-nfa, set-value, vm-engine. Phase 4: definition-scope, subset-dfa-min, tag-edges.
Phase 5: checker-product, hole-pattern, label-tags-runtime, mode-driver, state-budget-refusal, vm-checker-call.
Phases 6-13: macro-call and operand-context-check; then the label hub one block per phase (label-dag,
export-visibility, path-resolver); argument-labels and label-test; condition-record; condition-placement;
bare-condition-hole.

FIRST CANDIDATES (depend on nothing, depended upon): char-edge-case-mark, compile-error-refusal,
expression-parser. Five category-1 blocks exist in pcrec today (pcre-literal-parse, priority-nfa, subset-dfa-min,
vm-engine, mode-driver). The lane's reading: an automaton track and a name track run independently until
label-test (phase 10); the label hub is the longest serial chain.

## PARTIAL PIECES

16 pieces map to blocks in more than one category (blocks_check.out, "partial pieces"; each split described in
building_blocks.md section 6). The largest is the case story: core/holes/resolve, core/holes/flags,
core/holes/flags/in-filter, core/principles/rx-owns-flags and core/principles/meaning-not-spelling each have a
category-1 part (resolve and place; the leaf's mark) and a category-2 part (the explicit flag at a place). Others:
core/patterns/lookaround and core/patterns/atomic (regex text in 1, product folding or conditions inside in 2),
core/filters/negation and core/filters/family (`!c` and `~` in 1, `!^A` and `!some` in 2),
core/labels/labels-vs-captures and capture-export (the label in 1, the capture request in 2),
core/principles/all-dfa (the refusal at the cap in 1, the DFA forms in 2), core/principles/composed-at-point
(scope in 1, `0` in 2), core/values/functions (2 and 3), lib/convention/argument-labels (1 and 3),
lib/modifiers/any-case (2 and 3).

## OPEN

For category 1 (building_blocks.md section 9.1, with piece tags): owner slugs and-edge-mark,
case-relation-beyond-ascii (the lane's slug), the spellings review, label-only-group, bound-argument-in-loop,
spelling-by-scope, the captures-in-DFA target (proposed, not ruled), right-labels-pass, underscore-everywhere,
size-policy, look-label-past-stretch, boundary-in-filter, list-under-label, direct-first, listed-place-own-name,
condition-group, quantified-test, zero-bound-alone. Main's (section 9.3): the form's placement, the case mark
against D23, the tagged identity of the first build, one product or lockstep, C3 versus C4 per construct.
one-scope-rule is ruled and not yet folded; definition-scope's design waits on that fold.

Not decided (section 10): the grouping itself (his to rule); "depends on" read as one relation for design and
build (design can run ahead of build, so the phases are a build order); no architecture, no build go.

No piece needed a ruling to decompose (the brief's stop rule did not fire). Questions for the owner implied by
the proposal: whether the explicit case flag at a place is category 1 or 2; whether conditions must stay in the
DFA in the first build (all-dfa, stated, not ruled), which would pull label-test-in-product and
tagged-dfa-registers into category 1.

## EVIDENCE AND COMMANDS

- `python3 -I docs/dev/lanes/predblocks1_evidence/blocks_check.py` (from the worktree root): last line
  "blocks_check: 7 checks, 0 failed; plants 7/7 caught; OK", exit 0; output committed as `blocks_check.out`.
  Each plant is caught only when its check reports a finding naming the planted row (not any finding).
- `python3 -I scripts/pred_doc_lint.py` (premise test): "pred_doc_lint: checks passed 11512, failed 0".
- `make -s test-plan-lint` and `make -s test-doc-lint`: green before delivery.
- `scripts/lanecheck --deliver docs/dev/lanes/predblocks1_deliver.txt predblocks1`: DONE rc=0.
- Sources read: the record's 2026-11-28 and 2026-11-30 entries; core.md, library.md, parked.md by heading and
  statement; `scripts/entry -g . -p predicates --state open` (7 open pieces); graph_form_findings.md sections 1,
  4, 8; docs/dev/pred/wake.md; review r117's draft (scratch crit-predconsist/review.md) for the queued slugs.
