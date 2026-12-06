# qmonfix2 report (r180 rulings on lane/qmonfix)

## Summary
QMON-1, 2, 4, 5+7 applied; QMON-3/6 NO as ruled. Both self-tests green (wtprune.test 59/0, test_queuemon.sh 53/0). Real-box dry run: same verdict as main's wtprune (1 removable, 74 kept), 1.75 s (main's copy) -> 3.3 s (this branch; the branch tip before was ~2.6 s). STOP RULE not triggered: the fd scan keeps no extra worktree.

## Fixes
- QMON-1: cmdline scan `{ tr ... < cmdline; } 2>/dev/null`; drill output has no "line N: /proc/N/cmdline" lines.
- QMON-2: gate 6 also reads `readlink /proc/PID/fd/*` (own-user), matched against spelled path and realpath; cmdline check kept and now also takes the PATH of `--opt=PATH` words. Drill: relative argv, stdin script, symlinked-repo script now KEEP (were REMOVE). Residual: a path merely embedded in a `-c` string with no file open (drill2 `sym`) is still REMOVE; the ruling's "-c strings that open files" is covered, a pure mention is not (an fd cannot see it). `tailf` KEEP is QMON-3 (NO). drill2's `opt` case was a drill artefact (`sh -c 'sleep 300'` execs sleep and drops the argv); re-tested with a real `bash -c ... _ --x=PATH` -> KEEP.
- QMON-4: set-but-wrong QUEUEMON_SCRIPTS -> exit 64 naming the path; outside git ms = own dir and main = its parent (never the cwd), and the UP line says `own dir: no main tree resolved`.
- QMON-5+7: two paragraphs in scripts/NOTES.md (CLAUDE.md untouched, 4095 B).

## Plants
- S4383 `tests/wtprune.test`: process with cwd elsewhere holding a file under the target by relative path, then by a symlinked spelling -> KEEP ("holds ... open"); paired REMOVE after exit. Sabotage (fd block disabled, scratch copy): 3 FAIL as expected.
- S4384 `test_queuemon.sh`: wrong QUEUEMON_SCRIPTS exits 64 naming path; non-git copy runs its own dir's helpers not the cwd stub, UP line says so.

## STATE AT HANDOFF
Last ruling applied: R-1. Committed on lane/qmonfix. Nothing owed. Drills: scratch/qmonfix2/drill*.sh (+ .out).
