LANE tieredred (sonnet): test-tiered-entry is red on main and nothing runs it
Read docs/dev/lanes/BOILERPLATE.md FIRST and follow it.
Scope: only worktrees/tieredred (branch lane/tieredred) and /var/tmp/pcrec-pcrec/scratch/tieredred/. No `rm` on a variable or glob.

TASK (TIER sonnet): `make test-tiered-entry` fails 3 checks on main (seen by lane capu4d4 with the compiler of c1a3982e8, corpus part
included). It is an opt-in target that no schedule runs (docs/dev/gate_census_2026-10-23.md). Find for each failure: which commit turned it red
(git bisect with builds in scratch, or reading the log of the files it reads), and whether the CHECK is out of date or the COMPILER breaks
the contract (docs/spec/match_api.md, the sections on the default entry's two tiers). A stale check: mend it, with a planted mistake shown
red. A compiler defect: do not fix it; give the smallest pattern, the wrong stamp or behaviour, the class and a grep count of sibling sites.
Then its home: how long it runs (serial and parallel), and whether it can join `make test` or a cloud kind (docs/testing.md, tests/ci/). Wire
it in if it fits in 2 minutes with what `make test` already builds; otherwise propose the place, do not build it.
INPUTS: Makefile (`test-tiered-entry`), the scripts it calls, the gate census, docs/dev/learnings.md section 3.
RULINGS ALREADY MADE: D203 (bugs are not plan items). RULINGS FILE: worktrees/tieredred/docs/dev/lanes/tieredred_rulings.md
IDS YOU MAY USE: S5970, S5971. ARCHITECTURE NOTE: none: not a feature.
NO BUILD GO: no edit under src/, cli/, lib/, memfn/src/.
STOP RULE: if the three failures do not reproduce on main, report that and end.
PREMISE TEST: the target on this worktree: 3 failures.
BOX: at most 5 niced processes; a review and its critics share the box. Hold 20:00 to 01:00.
DELIVER: tieredred_report.md, at most 45 lines, `scripts/lanecheck tieredred` passes, committed, then end.
