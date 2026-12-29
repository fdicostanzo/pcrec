# Lane land1229: the landing of lane/stack5 and lane/runrows

2026-12-29, sonnet, branch lane/land1229 (cut from main). Merges 4427e842a (stack5, 3b9166b12) and a7f6a317b (runrows, eaddd361d).

## Conflicts
One: `docs/dev/doc_index/decisions_owners.tsv`, regenerated with `doc_census.py --emit` (279 rows). runrows merged clean.
Nothing under src, cli, lib, memfn or tests conflicted.

## Records
- known_issues K277 OPEN -> FIXED (8caddd1df, merged fa4b90774; corpus file, sweep, S5848).
- full_suite_ledger: one line per landed branch and one for the stack's runs.
- plan: [RULE-HUNT] moved to plan_completed; [ENG-ABS-CARET] and [WALK-TABLE] status and next updated, both stay started.
- architecture.md register row 17 (`^` absorbed): ridden by [ENG-ABS-CARET] U-A4; the attempt scan stays.
- D246 has no "pending" wording: not edited.
- Summaries search_kit and testing refreshed (verified e639a3a17). captures_tdfa, checkers_lookaround and pred_mapping
  are named owed in FRESH.md (checkers also drifts on tuning §2.32, reworded by this landing; its statement holds).
- Pins: `git diff --stat fa4b90774 HEAD -- src cli lib memfn/src` is empty: FILEPIN and ABASEPIN stay.

## D177
Since the last full run (2026-12-27 132a851ef): row 3 (memfn-r64, a shared-mechanism refactor; caretland a default flip),
row 4 (2 majors), row 5 (13 minors). R-62, which that run line waited for, lands here: the full suite is due.
memfn-r62 is classed minor by this lane (a new row in an existing table); the manager may reclassify.

## Rows naming a closed or landed row as their trigger or gate (not acted on)
- [WALK-VECTOR]: "[WALK-TABLE]'s row lands before the function": met.
- [COMPOUND] LATER (r368 F9): trigger "that design's second run is built" ([ENG-ABS-CARET]'s second compile): read it.
- [COMPILE-HINTS] and [MATCH-SPLIT] cite [ENG-ABS-CARET] U-A4 as a ref, not as a trigger.

## Validation
`make -j8` rc 0; `make strict` rc 0; test-plan-lint, test-doc-lint, test-spec-history: see STATE AT HANDOFF.
No local `make test`: it runs in the cloud.

## STATE AT HANDOFF
Rulings applied: none (the rulings file is empty). make, strict, plan-lint, doc-lint, spec-history: rc 0.
OWED: the cloud runs `test` and `recidentity`, name land1229, at the branch tip; the manager reads the verdicts.
