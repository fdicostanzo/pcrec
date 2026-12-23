# toolfix1: watchdog, wtprune, count-window census

## Summary

Three faults in our own scripts are fixed. Nothing under src, cli, lib or memfn changed.

## What was built

- `scripts/watchdog`: memory and CPU are summed over the child's SESSION, and a kill signals every process group found
  in it (TERM, wait while any member lives, KILL). Exit codes and the log line are unchanged; Linux starts no new
  process per poll. A descendant that calls `setsid` stays outside (header). One correction to the brief: the direct
  form `watchdog -- timeout 60 prog` was already counted (timeout is the session leader, so it cannot move to another
  group; measured: memkill, 122). The miss needs `timeout` below a shell. The macOS arm has no session id in `ps`; it
  takes the child's group, its descendants by ppid and their groups.
- `scripts/wtprune`: new gate 9, a worktree that a pending or running queue job names is kept (also `--dir`); the
  reason names the job. `--force` does not override it (like the other liveness gates); the KEEP line names the job.
  This is my reading of "`--force NAME` keeps its meaning but prints the job's name". A job that builds the path from
  parts is not seen (header).
- `scripts/count_window_census.py`: no row lost its witness. The ruled re-aims 9b47aaa12 (S3909) and 8b4d5cd87
  (S3911) put two mech rows on one window row; the floor of 5 was measured on the mechrot branch (6d7bc1049), which
  predated them, so it was red from the merge b9c13d50b. FLOOR_REACHING is 4, with the commits named, and a new
  FLOOR_MECH=5 (distinct mech rows on a window) still turns red when any one of the five loses its witness.
  Also fixed, same file: the S3904 row's bound `READ_RATIO_PROBE_MAX` was read as -1, so `--margin S3904` could not
  report the plant inside the window. Bounds are now read from the `#define`; an unknown one exits 2.

Class (D203). Watchdog: a tree measured by one process group. Siblings grepped (`pgrp|pgid` in scripts and tests/lib):
`safekill` (kills group and ppid tree, not affected by this shape), `queuewatch` and `battery.sh` (not supervisors of
this kind); not audited further. wtprune: a tree in use that no live process shows. `branchprune` reads only the quiet
window from wtprune. Census: a `#define` read by substring (one site).

## Checks run

- `watchdog.test`: 27/27. Against HEAD's script: 22/27, cases 17, 18, 19 plain, 19 ignterm, 21 red; control 20 green.
- `wtprune.test`: 76/0. Against HEAD's script: 66/10.
- Census: `--selftest` 0 failed, run rc 0 (was rc 1). Planted loss of S3911's witness: rc 1.
- `branchprune.test` 59/0, `safekill.test` 13/13, `gestalt.test` rc 0.
- Dry run of wtprune on the real repo and queue: `reachmain` kept for job 231-main-reachmain.
- `make`, `make strict`, `test-doc-lint`, `test-claudemd-size`: rc 0 (scripts/tests/CLAUDE.md trimmed under its limit).

## STATE AT HANDOFF

Owed: the macOS arm on a Mac (driven here on Linux only, by case 21); the cloud `make test` (dispatched as the last
act). Rulings file: empty, no entry applied.
