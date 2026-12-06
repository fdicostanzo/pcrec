# qmonfix report

## Summary
queuemon died 2026-12-06 11:06 because it was exec'd from lane worktree land1206's scripts/ copy and wtprune removed that worktree. Fixed at class level: queuemon and the live queue's boxqueue runner exec the main tree's scripts; wtprune gate 6 now also keeps a target named in any process's /proc cmdline. Commit 0877eca6d on lane/qmonfix.

## Defect class
A long-lived detached process exec'd from a pruneable worktree's copy of scripts/ (resolved by its own dir, `here`/`self`). wtprune gate 6 saw only /proc/PID/cwd, and the daemon's cwd was the main tree. Breaks the owning rule that a pruned worktree must not be under a live process.

## Siblings
Grep: `grep -nE 'nohup|setsid|disown| & *$' scripts/*` (non-test): 9 detaching sites in 8 scripts.
- Fixed (long-lived, helpers by own dir): `queuemon` start (here -> main), `boxqueue start` (runner `exec setsid bash $self run` -> main's boxqueue on the LIVE queue; scratch queues keep $self). 2 of 9.
- Left, worktree-local by intent: `chainrun` (lines ~153, 202) and `battery.sh` (251): a lane's own chain/battery runs in that lane's tree, the tree under test; the new cmdline gate protects it while alive.
- Left, bounded/short: `gestalt` (60 s and 120 s helpers), `perfrun` (sampler for the run), `statusline.sh`, `monitor_rehearsal` (test feeder).
- Foreground pollers (not detached; die with their caller): watchrun, lanewatch --follow, monread --wait.
boxqueue's per-job `exec setsid "$rd/job"` runs the job file, not scripts/.

## Fix
- scripts/queuemon: `ms` = `${QUEUEMON_SCRIPTS:-<main>/scripts}` (main via `git rev-parse --git-common-dir`; fallback to its own dir if main lacks queuemon). QW, BQ defaults, q_running, the `start` re-exec and `stop` use `$ms`. QUEUEMON_QW/BOXQUEUE/DIR/ROOT still win, so self-tests use stubs.
- scripts/boxqueue cmd_start: `rself` = main's scripts/boxqueue when PCREC_BOXQUEUE_DIR is unset.
- scripts/wtprune: gate 6 also collects every process's absolute-path argv words (/proc/PID/cmdline) and keeps a target a path under it ("a process names X in its command line"). darwin: no /proc, lsof cwd check only (known gap).
- scripts/CLAUDE.md (4095 B, at the 4 KB limit), NOTES.md section, INDEX.md wtprune "when:" line.

## Plants
- S4380 `scripts/test_queuemon.sh`: scratch repo + worktree whose queuewatch stub differs; `queuemon start` from the worktree must run MAIN's. Red against pre-fix queuemon (FAIL), green after.
- S4382 same file: `boxqueue start` from a scratch worktree (no PCREC_BOXQUEUE_DIR); runner's cmdline must name the main copy. Red with the line reverted (runner cmdline named wt/scripts/boxqueue), green after.
- S4381 `scripts/tests/wtprune.test`: process with cwd elsewhere running a script under the target; KEEP with reason "command line", then REMOVE once killed (paired). Red against HEAD wtprune, green after (wtprune.test 55/0; test_queuemon.sh 51/0).
Plants are runnable drills, not mech-matrix rows. S4383/S4384 unused.

## STATE AT HANDOFF
Last ruling applied: none (rulings file was empty; R-n none). No src/cli/lib edit; make strict not needed (scripts only). The live queuemon and queue were never touched. boxqueue.test run was started in the background at the end; its result is reported in the handback message.
