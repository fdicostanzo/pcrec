# ci999 report: CI red on main 999d834f0

## Failure
Run 49562789234, job "test / shard (5/18)" (id 152606970473), step "Run the shard":
`make[1]: *** [Makefile:761: test-codegen] Error 1`. Inside it, run_group script 0
(`tests/codegen/run_codegen_tests.sh`) exited 1 on one check: `FAIL: [TT-9] ... UNLISTED tests/axes/run_arm_floors.sh`.
All other 22 codegen scripts passed. Shard 15 of the same run was green.

## Cause
Stale/missing registration, not a regression: the armfloor merge added `tests/axes/run_arm_floors.sh`, and
TT-9 requires every `tests/**/run_*.sh` to be in `tests/lib/san_scripts.txt` or reasoned in
`tests/lib/san_excluded.txt`. The lane added neither. Deterministic, not a flake or CI environment issue.
Allowlist history check: this is the first exclusion row for this cause (a new script) in this lane's scope; the
file's earlier rows are for different scripts, so no scope defect.

## Fix
One row in `tests/lib/san_excluded.txt`: `tests/axes/run_arm_floors.sh  OWN-TIER` (same shape and reason as its
siblings run_axes.sh / run_ksweep.sh: opt-in test-axes, compiler text only, no compiled C run).

## Checks run
- Job log read via `gh api .../jobs/152606970473/logs`; verdict line located by the make `*** [...test-codegen]` pattern.
- Worktree built (`make -j16`, box lock); `make test-codegen` on the fix: rc=0, no FAIL lines, "run_group: 23/23 scripts passed".
- Before the fix the same check printed 167 failures only because the worktree was unbuilt; TT-9 itself passed after the row.

## STATE AT HANDOFF
Branch lane/ci999 holds one commit (row + this report + history index). Not merged, not pushed. Rulings file: none present/no entries.
Shard 5 is the only red shard reported; other shards not examined. After merge, CI on main should be green for shard 5.
OWED: none
