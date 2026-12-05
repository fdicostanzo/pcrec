# crashmarkfix report (r177 CM-1 / CM-2)

## Premise test
Before any edit, /var/crash filename-stem counts: g2any = 720, g2mfind = 1440.

## Fix
- CM-1: memfn/tests/g2/g2_any_driver.c gets the same linux-only PR_SET_DUMPABLE=0 constructor (g2a_nodump) that g2_mfind_driver.c carries; signal and wait status unchanged. memfn/tests has no g2-level CLAUDE.md and memfn/tests/CLAUDE.md does not list the guard, so no note added there.
- CM-2: tests/lib/CLAUDE.md now lists nodump.h (it was absent) with the rule: a test driver or test-built binary that crashes on purpose includes it (or -include).
- Stop rule: the g2 check's signal/rc did not change (all plant runs green); no other producer found.

## Measurement
One `make test-memfn-g2` (--quick): rc 0, checks failed 0. After: g2any = 720 (delta 0), g2mfind = 1440 (delta 0). `make test-codegen` rc 0, zero `*** [test-` lines.

## STATE AT HANDOFF
Committed on lane/crashmarkfix. Rulings file empty (no R-n applied). Owed runs: none.
OWED: none
