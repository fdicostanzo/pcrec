# dirmove3tri report: red `make test-corpus` on lane/dirmove1 (job 200-dirmove3-test)

## Failing cases
Only `tests/size/size_decline_dfa.rxt` lines 37-48 (11 cases, the deeply nested
`(?:(?:...a*)*...)*z|[ab]*a[ab]{13}c?d?e?f?` family). The first line reads
`HARNESS FAILURE: pcrec crashed or timed out (exit 124)`; the rest of the
file's failures follow from it. The job log's make summary shows
`cases failed: 11`, all in this one file, 120413 passed
(job.log.make, `== Summary ==` after the `test-corpus` run).

## Cause and class
A run-budget timeout (exit 124) under box load, not a moved path or a pinned
C string. The job ran while the box load average was about 10 (the 5-minute
average read 10.00 on triage; 1.4 now). Nothing in the failing file names a
docs/design path. The branch's `src/`, `cli/`, `lib/` diff against the
merge-base is only the R-1 comment/C-string edits, and the file passed
unchanged afterwards.
Class: load-sensitive timing flake (a compile-cost witness near a wall budget),
not a regression from the dir moves. The file was last touched by k177fix and
k177fix2 (`git log --since=14.days -- tests/size/size_decline_dfa.rxt`), well
before this branch.

## Re-run results
- `scripts/boxlock run -- bash tests/harness/run.sh tests/size/size_decline_dfa.rxt`
  on the branch tip 97de657c7: cases passed 20, failed 0, 4.9 s wall.
- `make test-codegen` on the branch: rc 0, `run_group: 23/23 scripts passed`,
  no `*** [test-` lines (log in the lane scratch, not committed).
- Not done: the same file at the merge-base on main. The branch passes at
  4.9 s, so the pre-existing question does not change the verdict.

## Fix
None. No allowlist row, no re-pin, no source edit. The one open risk is that
the file is near its budget when the box is loaded; that is a K-entry
question for the owner, not a dir-move fix.

## Queued
Job `200-dirmove3b-test` (copy of 200-dirmove3-test, label dirmove3b) for tip
97de657c7 plus this report commit; queued with `scripts/boxqueue add`.
Verdict OWED: read the job's `job.log.make` for
`sections ran: 89/89` and the `*** [Makefile:N: test-` grep.
