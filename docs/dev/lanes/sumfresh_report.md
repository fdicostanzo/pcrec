# sumfresh report

## Summary
Refreshed the four drifting summaries (captures_tdfa, checkers_lookaround, pred_mapping, search_kit) against base be39d948b, re-stamped each `verified: be39d948b5dd... 2026-12-16`, and added three FRESH.md entries. Facts only from the sources read; no plan.md or decisions.md edits.

## Per summary
- captures_tdfa.md: U3 now LANDED 9d3f6fb0b (r240); U4 needs re-sizing (composition listing surface, `no-group-offsets` lever row, fixcap_design.md §12; gate floor 236/210, WHY movers 105/26/783); [CHECKERS] toward U7 has priority (D212 add. 1); bench O-129 answered I-187 (set-grain geometric-mean cells, A/A floor), rule still unfrozen.
- checkers_lookaround.md: next step is U4 toward U7 ahead of optimization; [FLAG-DEMOTE] landed (the lookaround deny stays public, ctx-node now internal key x18); [UTF8-RATE] owner ruled fixed table at 30%; [FLIP-LOSSES] BUILD GO, design rev 2.1, (b) as reject-only filter, arch note accepted with alignment addendum. Trimmed r232 and Open text to stay under the 4 KB cap (4069 B).
- pred_mapping.md: one line, [CHECKERS] next = U4 to U7 ahead of optimization.
- search_kit.md: R-54 amendment 1 / D211 STAY seam (owner confirmed set-only STAY fact), R-55, R-56, [PRIME-SPAN] scheduled, [CLASS-RUN-SKIP] pcrec half not started, kit open defects K187 and S3061.
- FRESH.md: three entries (U3 landed + O-129; FLAG-DEMOTE landed; K187/S3061 open kit defects, bounded).

Not resolved, not contradictory: S3061's backtrace job (queued not before 2026-12-16 08:30) result was not looked for.

## Validation
- `python3 -I scripts/summary_lint.py --drift`: drift 0 summaries, 0 fresh expired, 0 red.
- `make -s test-doc-lint`: checks passed 20, failed 0.

## STATE AT HANDOFF
Rulings file: last R-n applied: none. Committed on lane/sumfresh; ready to merge.
OWED: none
