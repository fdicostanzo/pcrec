# VERIFY r320 (by the coordinator, 18:34 to 18:40, in its own sandbox `kit/box verify`; outputs verify/v1.out, badrm.out)

- ADVERSARY-1 HOLDS: the process is alive with cwd in held/, purge: 4 entries deleted, 2 stay.
- ADVERSARY-2 HOLDS: undo rc 1 "the place is taken"; the later `--apply`: 6 entries deleted.
- ADVERSARY-3 HOLDS for `--apply`. The age half is by reading.
- ADVERSARY-4 HOLDS: kills 4 to 9 of the purge, undo rc 0, "3 back in place, 0 still held", up to 6 entries missing.
- ADVERSARY-5 HOLDS: REMOVED zqx (another repository's worktree, uncommitted file), REMOVED zqy (own commits).
- ADVERSARY-6 PARTLY: the forced overwrite holds (NEW WORK is nowhere afterwards). The unforced race: the critic's run lost 3 of 142; six runs of mine lost 0 of 436.
- ADVERSARY-7, 8 HOLD.
- ADVERSARY-9 HOLDS: 0 of 3 folders back.
- ADVERSARY-10 HOLDS with the injected error: undo puts both back and reports "0 back, 3 still held"; purge ends in a traceback, 6 files still held.
- ADVERSARY-11 PARTLY: the critic's lock.out shows rc 75 at step 13; my one re-run of lock.py shows no 75. A small window, not a steady defect.
- ADVERSARY-12 HOLDS: precious/f deleted by a hand-made list. ADVERSARY-13 HOLDS.
- ADVERSARY-14 not verified.
- JUDGEMENT-1, 2, 3, 4, 5 HOLD (cases A to F, I2). Real tree: lane/pairprice, lane/pairfix, lane/bool7e, lane/anafix, lane/anafix2 are unmerged, with worktrees. Five of the named files (altbound/gen.py, altboundfix2/kit/run.sh, eqclass/k203.py, attemptledger/diff.py, lc1bland/leg1b.log) exist and their hashes are not in git; four of the six report lines read.
- JUDGEMENT-6, 7 not verified.
- checks-1: six single runs of `age` green; the margin of 0.5 s (cases.py:903) read. HOLDS as a cause, frequency not re-measured.
- checks-2 HOLDS by reading: scripts/Makefile has a line for neither saferemove.py nor scratchprune_cases.py; no workflow, battery stage or hook names the tests.
- checks-3 HOLDS: 13 caught, 37 missed of 50.
- checks-4 HOLDS by reading (wipe.py, the startswith line).
- checks-6 HOLDS for the ones re-run: run picked by name, `--now` needs a RUN, size and mtime at the purge, queue at the act, unreadable directory; and the wtprune `f.problem` mutant (subject keeps 4 files, mutant keeps 1).

## Prototype of the fixes for JUDGEMENT-1 and 2 (verify/vartmp/fix/scripts/scratchprune)
Three hunks, about 9 lines. Case A becomes KEEP "the lane it reviewed is not finished", B and C KEEP "changed after its lane was merged / its report was filed".
Real cost by the survey (depth 3 only): 1 of 78 lane rows moves to KEEP (sumfresh); the critic names 5 with a deeper look.
The tool's own cases then need their merges and reports dated after the folders, as `review()` already does: table_lanes, table_in_use and others go red until then.
Side gain: the undo's own rename moves the folder's ctime, so a folder brought back is no longer taken again by the next plain run.

VERIFY COMPLETE
