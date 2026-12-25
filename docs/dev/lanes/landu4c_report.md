# landu4c: landing of [ENG-TDFA] U4c (lane/capu4c f778ad469)

## Summary
lane/capu4c is merged into lane/landu4c (57a6a9386). One conflict, the append-only lanes index: both sides' lines kept.
The ledger line (major), the [ENG-TDFA] `next:`, docs/summary/captures_tdfa.md and the four stale lines of
pred_mapping.md are done. The two queue stages are added after this commit. Nothing on the main tree, nothing pushed.

## Decisions
- The axes stage is the `--engine=dfa` axis only (rulings R-1), not `make test-axes`.
- pred_mapping.md's four stale lines were checked: `A_BOOL` is in src/core/internal.h, no `N_TAG` in src/, D214 add. 1,
  pattern_language.md §7.13, blockstate_report.md §1. Both summaries were trimmed to the 4 KB cap.
- D177: the majors since the 2026-12-22 green run (71e5379cc, U4a, U4c) reach row 4: a full suite is due (main's call).

## Checks run
- `make CC=gcc` and `make strict`: rc 0.
- tests/captures/run_fixed_captures.sh: 7 of 7. tests/bool_ops_d27: 306 patterns, 1636 cases, 0 failed.
- Compile pass over S5436-S5446 (`compile_rows` of m6read_check_sab_anchors.py on those rows): 11 of 11 `ok`.
  The mech rows themselves were not run here (capu4c2 ran them, 11 of 11 DETECTED).
- `make test-doc-lint test-plan-lint`: rc 0. test-claudemd-size, test-spec-history: rc 0.
- `summary_lint.py --drift`: 2 drifts, not this lane's (checkers_lookaround, search_kit).

## State at handoff
- OWED: queue stages `landu4c-test` (make test) and `landu4c-axes`; keys in the handback message.
- Rulings applied: R-1 (the last entry).
