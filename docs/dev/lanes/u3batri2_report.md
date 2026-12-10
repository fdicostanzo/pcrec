# u3batri2 report

## Summary
The one red section of 3d-A's make test (test-island, "BUDGET WITNESS: island=0 chain=TIMED OUT after 10s") is a CHECK DEFECT plus load; 3d-A is not slower. Check fixed on lane/u3ba.

## Diagnosis
- Direction logic (tests/island/run_island_tests.sh, section 10): any a!=b divergence not exactly (chain=-2 and island>=0) counted as "wrong way". gen_cell prints "TIMED OUT after Ns: ..." (rc 124) on a wall timeout, so a chain timeout fell into the else branch and printed the message "island gave up where the chain answered" while the values said island=0 (answered), chain=timed out. Message contradicted values.
- The 10 s bound is a WALL bound (gen_run_secs / $TIMEOUT_BIN). The chain arm takes 1.18 s unloaded on this subject; load ~60 on 16 cores (the failing run) stretches that past 10 s. K44/load class.
- Reproduction: test-island on lane/u3ba, niced, x3: PASS (45/0) each, ~9.3 s. On a `git archive main` tree: PASS 45/0.
- 3d-A cost: chain matcher on the failing subject, unloaded, 3 runs each: lane 1.18 s, main 1.17-1.18 s, both answer -2. No slowdown, no wrong answer.

## Fix
Class: a wall timeout read as an answer in a direction classifier. Sibling sites: only this classifier compares two arms by direction (grep of gen_cell callers: the others compare equality or against expected values, where TIMED OUT cannot match). In the budget block, an arm that prints TIMED OUT is retried once at 6x the run budget; if it still times out the cell fails as a timeout (naming both values), never as "wrong way". Verified with GENRUNTIMEOUT=1 (forces the 1.2 s chain arm to time out; retry rescues, section passes).

## STATE AT HANDOFF
Fix committed on lane/u3ba. make test and mech OWED: queued as 200-main-u3batri2-test and 300-main-u3batri2-mech.
