# lane ceiling4: K236, the small repairs of review r363 (2026-12-25)

## Summary
No `src/` change. `shut` and the fixed-byte credit are live: each only lowers a stamp when dropped, so each is held by a cell for a stamp that may not fall.

- `shut`: `(?(DEFINE)(?<A>a(?&A)?b))(?&A)(?:a|ab|b)*c`, `--backtrack-frames=200 -fno-splice-calls`: at least 37; 20 with the term removed.
- Fixed-byte credit: `(?:(?>a|b))*cccccccccccccccccccc`, `--backtrack-frames=64`: at least 64; 63 with the term removed. The margin is one byte; no wider witness was found in a small sweep.
- Rows S5434 (`shut`) and S5435 (a finished activation's rounding, `TREE`); both plants compile under `-Wall -Wextra -Wshadow -Werror`.
- K236 and ceiling3's report say `shut` is live. limits.md 3.10: plain groups under `bool-ops` fit 207 levels on 128 KB (the text said 210); 128 bytes more a level holds (544 against 416).
- Plan row [VM-RUNG-TABLE] (r363 C2). Mech shard table regenerated.

## Decisions
None for main.

## Checks run
- The fixed cells against the built tree: green; against a copy without `shut`, and one without the credit: the named cell red (`STAMP TOO LOW`).
- Matrix, one row at a time (logs `/var/tmp/pcrec-pcrec/scratch/ceiling4/S*.log`):
  S5434, S5435 `ceiling` 1fail; S87 `codegen` 0fail, `corpus` 29fail, `kresetdiff` 3fail; S95 `corpus` 8fail, `atomicdiff` 2fail; S154 `corpus` 725fail, `recdiff` 93fail; S1972 `corpus` 1fail. All six DETECTED, 0 anomalies.
- Sabotage anchors, `cloud_population.sh` (after the reweight), reach-arm lint, spec history, plan lint, CLAUDE.md sizes, doc lint: green.
- `summary_lint --drift`: four summaries drifted (captures_tdfa, checkers_lookaround, pred_mapping, search_kit), all on anchors this lane did not move.

## State at handoff
The cloud `mechrows` run (S5419 to S5430, S5434, S5435) is dispatched after this commit; its ref is in the message to main.
No job of this lane runs or is queued here. Still open from ceiling3, for main: the other cloud runs' verdicts, the abi number, the changelog line.
