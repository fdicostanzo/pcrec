# slowfix report (lane/slowfix, cut from lane/cloudslow a8c4e36ae)

## Summary
r178 SLOW-1..4 applied to scripts/cloud_slow, its drill, and the docs naming the threshold. Drill 22 PASS; premise reproduced; all four mutants killed.

## Fixes by finding id
- SLOW-1: threshold = min(2 x measured, midpoint of measured and limit_min); no measured value: limit/2 (r178 ruling 2). scripts/gestalt header+comment, scripts/INDEX.md, plan_completed.md [CLOUD-SLOW] row amended.
- SLOW-2: runs filtered to declared kinds BEFORE the MAXRUNS slice; total gh time bounded by CLOUD_SLOW_BUDGET (default 18 s; gestalt's row timeout is `$TO 25`, scripts/gestalt:296), per call min(GH_TO, time left).
- SLOW-3: ts() uses fromisoformat (Z and +HH:MM offsets); an unparseable timestamp gives `cloud-slow: RUN jobs unavailable`, never a traceback.
- SLOW-4: drill rewritten with fixture-owned kinds + measured files (CLOUD_SLOW_ROOT), limit-vs-2x case, >MAXRUNS case, queued / null-start / unknown-kind / offset / garbage timestamp, default-timeout and budget bounds.

## Drill
Premise: the OLD script on the new drill prints nothing for mech 170m (limit 180m): 10 FAILs. Mutants (CLOUD_SLOW_SCRIPT hook), all killed: MAXRUNS 6->1 (>MAXRUNS case), plain 2x (limit-vs-2x cases), filter-after-slice (>MAXRUNS case), GH_TO default 10->30 (default-timeout hang case, 18 s outside 8..13).

## Validation
cloud_slow.test 22 passed 0 failed; scripts/gestalt --owner main rc 0 no stderr; make -s test-plan-lint rc 0; make strict rc 0. No make test (landing queues it). Sabotage ids used: none.

## STATE AT HANDOFF
Last R-n applied: none (rulings file empty). Nothing owed.
OWED: none
