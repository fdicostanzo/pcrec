# cloudslow report ([CLOUD-SLOW])

## Summary
`scripts/gestalt` now prints `cloud-slow: <run> shard K/N running Xm (measured Ym)` for an in-progress cloud shard running
past 2x its kind's measured shard time, else past the kind's step limit (shown `(limit Lm)`); several slow shards still give ONE
line (worst first, ` +M more`). Silent when nothing is slow. Code commit 8407520cb: `scripts/cloud_slow` (new), the `cloud-slow`
row in gestalt's ROWS table, the drill `scripts/tests/cloud_slow.test`, scripts/INDEX.md, scripts/tests/CLAUDE.md, plan row -> done.
Premise held: `measured_*.tsv` exist and `gh run list` works from the worktree.

## Design
- `scripts/cloud_slow` (python3, read-only): `gh run list --status in_progress --limit 20` (one call), then for at most 6 runs
  `gh run view ID --json jobs`; a job named `shard (K/N)` with status in_progress is slow when (now - startedAt) > threshold.
- Kind of a run = the `KIND` of branch `cloud/OWNER/KIND/NAME`; any other branch (ci.yml's main run) = `test`.
- Threshold source: the kind's `measured` file named in tests/ci/cloud_kinds.tsv, its `@wall` row (median slowest-shard seconds) x 2;
  no `@wall` row (`test`, `recidentity`) or `measured` = `-` (`mechrows`) -> `limit_min` (the per-shard step limit), no multiplier.
  Job startedAt includes ~setup minutes, which the 2x slack absorbs.
- gh failure: the run-list call failing is silent (gestalt's own `ci:` row already says `ci: unavailable`); one run's jobs call failing
  prints `cloud-slow: <run> jobs unavailable`. Every gh call has a 10 s timeout; gestalt wraps the helper in `timeout 25`.
- Added gestalt wall time: idle (no in-progress run) = one gh call, 0.24-0.30 s measured against the real gh; worst case with 6 runs
  in progress = 7 calls (~2 s typical, bounded 25 s). Whole gestalt measured 5.2 s on this box, as before within noise.
- Hooks (tests only): CLOUD_SLOW_NOW, CLOUD_SLOW_ROOT, CLOUD_SLOW_GH_TO, GESTALT_CLOUD_SLOW.

## Drill
`bash scripts/tests/cloud_slow.test` (shim `gh` serving canned JSON; no real run dispatched): 12 PASS, 0 FAIL. Cases: slow mech shard
(2x125m+20) prints the exact line; normal (past measured, under 2x) silent; `test` kind 40 m silent and 60 m prints `(limit 50m)`;
two slow shards -> one line `+1 more`; no run -> silent; list failing -> silent; view failing -> one honest line; gh hanging ->
bounded by the call timeout, silent; gestalt default output carries the line, and is silent for a normal shard. Not wired into make
(scripts/tests/*.test are run by hand, like gestalt.test); scripts/tests/gestalt.test re-run: 98 pass, 0 fail.

## STATE AT HANDOFF
Code and docs committed on lane/cloudslow. Rulings file empty; last R-n applied: none. No process left running, no src/cli/lib edit,
no abi change. Not validated: a real in-progress cloud run (none was dispatched, per brief).
OWED: none
