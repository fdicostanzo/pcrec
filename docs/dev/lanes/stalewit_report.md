# stalewit: planted bugs our tests no longer reached (2026-12-25)

## Summary

Five rows: four re-witnessed and DETECTED through the matrix, one retired. Tests only; no `src/`, `lib/`, `cli/`, `memfn/src/` change; no new ids.

| row | what made it stale (plant run at older commits) | still wrong for a user? | repair, and the line that says the case was reached |
|---|---|---|---|
| S776 | K244: the min-size re-run ships the same stamps; the plant was red at `f9b94bafe~1`, green at `f9b94bafe` (ENGINE_SEL `size-cap-retry`) | yes: a min-size artifact instead of the premul-dropped one | run_rev_end §3 compares the capped artifact with the premul-dropped build byte for byte (less ENGINE_SEL and cap lines), requires the premul note, refuses `built at --tune=` |
| S781 | the same cell, the same commit pair | yes, the same | the same cell |
| S647 | K196 (`c53face81`): the VM-node stop became a size refusal; red at `c53face81~1`, green at `c53face81` | yes, narrowly: a size refusal is reported as a later trial's refusal (at default limits) | run_fallback_table `seq-trialother` (tower + mixed `${...}` default): the exact row sequence, which holds `size-term-trial@other`, and the size text |
| S4883 | K211 (merge `7f1adfb44`): one growing set per position. 1,000/2,000 letters: before, the plant took 501k/2.0M `ops` against 2,998/5,998 clean; after, identical to clean | no: every remaining copy into an empty set happens once, so the plant costs a constant | retired (row file and its shard weight) |
| S1827 | not a change: a 2 s bound that a faster machine passes | yes: quadratic search | run_landmark_walk §3 judges growth, 2,000 -> 8,000 landmarks (x4 linear, x16 quadratic, line x8); a control cuts the guard from the artifact's text and must read over x8 |

## Decisions

- S4883's run: `\p{L}` x 2000, user CPU clean 23.4/21.4/21.8 s, planted 21.9/22.0 s (ops x3, time unmoved). The six `cpset_case` cells stay (S4881, S4882).
- The row's old comment that the label `other` has no cheap witness was wrong: the mixed default is checked after the program, so a smaller K meets it.
- Siblings (fixed time bounds with a planted fault behind them): S3664 (1 s CPU, plant 14-17 s), S789 (10 s, plant about 13 min) and the K22 5 s cells (depth 40 never finishes) all keep their verdict on a machine twice as fast. None repaired. Searched by grep of time-bound shapes, not a full audit.
- Rows citing the changed sections: S776, S781, S1827, S647 only. The other three edits add conditions or replace the one bound.

## Checks run

- Matrix (committed HEAD, local, `PCREC_BOXLOCK=0`, 4 rows, not the cloud `mechrows` run): 4 DETECTED, 0 undetected, 0 anomalies (revend 1fail/34pass twice, fallbacktable 2fail/191pass, landwalk 2fail/77pass).
- Clean tree, three rounds of the four sections side by side on a box another lane was loading: revend 35/0, landwalk 79/0, fbt 193/0, resource 183/0 (0 inconclusive), each three times; load 5 to 11.
- `make strict` clean; `test-doc-lint`, `test-claudemd-size`, sabotage anchors, `cloud_population.sh`, `check_sab_reach_arms.py --selftest` green.
- `summary_lint --drift`: 3 summaries drifted (checkers_lookaround, pred_mapping, search_kit), none by this lane.
- No `.rxt` change, so no pins moved.

## State at handoff

Branch `lane/stalewit`, committed. Rulings applied: R-1 (no new id used). Nothing owed. Main reads the test change before it lands.
