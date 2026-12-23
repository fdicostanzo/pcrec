# watchfix: the queue watcher re-read its whole log on every poll

## Summary
`scripts/queuewatch` ran several processes per START/END line of `queue.log` (`lifecycle`) and one `grep` per event (`pick`).
It now does the walk in one awk and reads the state once. Event lists are unchanged.

| one poll with nothing new, copy of the live log (173,802 lines) | before | after |
|---|---|---|
| processes | about 110,900 (`strace -f` clone count) | about 25 (clone count difference between 1 and 6 polls, /5) |
| seconds (box load 10 to 14, under `nice`) | 51 | 0.17 to 0.21 (the walk alone) |

## What was built
- `lifecycle`: `start_runs` and both `grep` patterns are unchanged; one awk (`LIFECYCLE_AWK`) reads their output and a
  directory listing made with shell globs, and reads `job.log` / `trailer.log` itself. `job_dirs` and `stage_ends` are
  gone (their comments moved onto the awk); `logdir_of` stays for `conditions`.
- `pick`: one awk loads the state file, instead of `seen` per event.
- No skip-if-unchanged: the poll is already under the brief's bounds, and a running job's `trailer.log` changes without
  `queue.log` or the run directories changing, so that skip would miss stage ENDs.
- `scripts/tests/queuewatch.test`: a bound check (1500 finished jobs, a quiet poll within 6 s; three assertions) and three
  planted-bug controls re-aimed at the awk (old-seeding, old rule, no-CANCELLED-class).
- bash 3.2: nothing to keep. The file already used `local -A`, `flock` and `/proc`.

## Checks run
- Identity, live-size copy: walk output 4,182 lines, 0 differences; state after first launch 0 differences; first launch
  event and 5 later polls (a new START, STAGE-END, failed END, cancelled never-ran job, CAP) 0 differences.
- Identity, hand-made queues: 31 phases, 0 differences in events, state and walk output. They cover:
  never ready (pending, not-ready passes, no START); lock-waiting (START + stays pending, open START without then with
  `started`, END); CHANGED in pending, then a real run; cancelled (by owner with a logdir, never ran, failed never ran,
  END reasons holding ` START `, `wall=`, `outcome=`); two runs of one name (both trailer shapes, reds, odd rc lines), a
  third running, then a stage added to its trailer; a name ending another's (`a-t` / `t`); running with and without
  `started`; missing job directory, `job.log` without logdir, logdir without trailer, last line without newline; first
  launch over each finished history.
- `queuewatch.test` 72 passed; `_ci` 5, `_cloud` 7, `_infra` 10, `queuemon` 53, `monitor_preflight` 7, all 0 failed.
- The new check against the old script: red (48 s against the 6 s bound).
- `make -s test-doc-lint` green (rc=0); `make -s test-claudemd-size` within limits. No script file added.

## STATE AT HANDOFF
Branch lane/watchfix. The live queue was only read (to copy it); the running monitor was not touched and needs a restart
after landing to pick this up. Rulings file: empty at last read. Not done: `make test` and cloud runs (barred by the brief).
Seen, unchanged: run directories are matched by `*-NAME`, so a job whose name ends with `-NAME` of another shifts that
other job's run numbering; identical in the old script.
