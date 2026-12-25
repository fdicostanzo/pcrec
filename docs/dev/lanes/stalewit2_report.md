# stalewit2: two planted bugs in the `&` checks that our tests no longer reached (2026-12-25)

## Summary

S4949 and S4950 re-witnessed. Tests only; no `src/`, `lib/`, `cli/`, `memfn/` change; no new ids (S5450-S5452 unused).

| row | what made it stale (plant run at older commits) | still wrong for a user? | repair, and the line that says the case was reached |
|---|---|---|---|
| S4949 | the possquad merge `e94a7cc0b` (K206/K210): an item holding no gate is summarised by its first set, so `ps_node` is never asked about the `&`. Planted: internal error at `345582f57` (its `&`-side parent), the ordinary refusal at `e94a7cc0b` | yes: `(?>x+)(?:(?:b&b)\bc\|y)` compiles to a DFA clean, and gives an internal error planted | new refusals line `(?>a+)(?:(?:a&a)\b\|x)c` (a gate in the same item as the `&`); reach: the line is in the suite and answers row 9 |
| S4950 | U7d (`daa72785e`): two of the three `--count-groups` lines were row 14 texts and left with that row; only the reach line failed (the plant was still caught by the third) | yes: `(a)\1&b` gives a group count (rc 0, `1`) instead of the refusal | a second line (row 9, `--count-groups`); reach: probe of `(a)\1&b` and at least 2 lines |

## Decisions

- refusals.tsv goes 96 -> 98 (added, none replaced). The older S4949 lines stay: they are row 9 cases in their own right.
- S4949's reach lines cannot see whether `ps_node` is asked (no stamp says it). If the walk stops asking again, the row reads UNDETECTED; that is the signal.

## Checks run

- Reach pass over all 82 rows whose suites name `boolops`, before the repair: S4950 the one unreached. S4949 (reached, undetected) was found by planting.
- One matrix run over the 82 rows at `09ea6a803` (local, `PCREC_BOXLOCK=0`, not the cloud `mechrows` run): 0 undetected, 0 unreached, 0 unexpected, 0 anomalies.
- Clean tree: tests/bool_ops three times side by side, 85 passed, 0 failed each.
- `make strict`, `test-doc-lint`, `test-claudemd-size`, `test-spec-history`, `test-plan-lint`, sabotage anchors, `cloud_population.sh`, `check_sab_reach_arms.py --selftest` green.
- `summary_lint --drift`: 3 summaries drifted (captures_tdfa, checkers_lookaround, search_kit), none by this lane.
- No `.rxt` change, so no pins moved; no row added or deleted, so the mech shard table stands.

## State at handoff

Branch `lane/stalewit2`, committed. Rulings applied: none written. Nothing owed.
