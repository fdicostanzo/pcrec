# rd27pin report (2026-12-11)

**Count's meaning.** C3_CRASHED_HEADBEARING (tests/rxtsource/run_rxtsource_tests.sh:1843) counts files that verify_rxt.py (the C3 oracle) refuses BY NAME because they are head-bearing (it reads the body only). Head-bearing = the first non-blank, non-# token is not `pattern`/`pattern-esc` (HEAD_CENSUS_AWK). Before: 24 = 16 findings fixtures + 8 golden analyzer outputs. It is a health count, so a move is a finding and is never re-pinned.

**Cause for all 6 files** (combined, empty, long, lookahead, lookbehind, mid under tests/lookaround/d27_restart/): each began with a file-level `description restart-scan blind tests, group X` line, which is a head declaration. That made each file head-bearing, so 24 -> 30. This is a corpus FORMAT defect in the generator (tools/sweep.py:178), not a census defect and not a pcrec crash class. The cause was the same in all six.

**Edits (format only, no case or expectation touched).**
- Line 3 of each of the six .rxt files: `description restart-scan ...` became `# restart-scan ... (was a file-level description head line ...)`.
- tests/lookaround/d27_restart/tools/sweep.py:178: the generator now emits the `# ` comment, so regeneration does not bring the head back.
- No crash class, so no reproducer or sibling-site count.

**Commit:** 133b636f7 on restartd27 (the six files plus sweep.py).

**Pins:** I reverted the stale uncommitted pin diff from the failed job. My own regen_pins run was blocked behind the box lock, so I cancelled it. The queued job's first step runs regen_pins, and C3_CRASHED_HEADBEARING should now stay 24 (health, not rewritten). Its diff is left UNCOMMITTED in the worktree, as in the first job. The manager commits it after reading job.log.pins and checking the health count is 24.

**Queued:** 200-main-restartd27-test2 via scripts/boxqueue, a copy of the failed job with its header comment updated. The hours guard is unchanged (01:00-18:40).
