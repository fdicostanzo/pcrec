# armctl report

## Summary
The emit_sweep arm control no longer depends on which levels the live target
table admits. It builds its own no-arm64-level table and expects None
against it, True against the live table and against a planted-level table.
The stale docstring of `target_expects_text` is corrected. Test: 38/38 on the Mac.

## Premise
At 12869af12 the unmodified test printed
`FAIL: arm control expectations: got 'False True True True', want 'False True None True'`
(reproduced on the Mac). Cause: the kit's NEON commit 7d6c6240e gave
armv8-a an admitted level, so the hard-coded None was stale; not host-dependent.

## Fix
- scripts/tests/emit_sweep.py.test: `lv0` = live levels minus the arm64 family;
  armv8-a expects None on `lv0`, True on `lv0` + planted level and on live
  `lv`; expected string 'False True None True True'.
- scripts/emit_sweep.py `target_expects_text` docstring: "no level" no longer
  names a specific pending NEON row.
No src/, cli/, lib/, memfn/ edits.

## Validation
- scripts/tests/emit_sweep.py.test: 38 passed, 0 failed (Mac, gcc-16 build).
- Planted wrong expectation (scratch copy of the control with the arm64
  filter removed): prints 'False True True True True', not the expected
  string, so the check goes red.
- `make strict CC=gcc-16`: clean.
- tests/memfn/run_arch_blind.sh: 32 passed, 0 failed (text adds no ISA words
  outside memfn/ beyond the existing family name in a test file).
- The test is run by tests/mech sabotage matrix and the Makefile's arm-floor
  recipe; no other make section was run.

## STATE AT HANDOFF
Committed on lane/armctl. Rulings file docs/dev/lanes/armctl_rulings.md was
empty at read time; no R-n applied. Nothing owed.
OWED: none
