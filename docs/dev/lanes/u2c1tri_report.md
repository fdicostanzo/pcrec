# u2c1tri report — triage of the U2c-1 make test RED (2026-12-03)

## Summary
Job 125-main-b20261203154803412706.test (perfrun, lane/u2c1fix 7f3430b1d) ended RED from ONE failing
stage, test-registry, ONE case: the limits_check numeric-constant scan flagged `NO_RAISE = -1` in
src/core/limits.c. A test-side allowlist omission; no answer, emitted byte or engine choice moved.
Fixed by one allowlist entry; `make test-registry` is green in this worktree.

## Failing stages
`make[1]: *** [Makefile:654: test-registry] Error 1` (the only error line in job.log.make). Failing case:
`FAIL: [code] .../src/core/limits.c:56:enum member NO_RAISE = -1 -- ... on NEITHER allowlist`
(limits_check.sh; "checks failed: 1").

## Diagnosis
U2c-1 BUILD-SITE-CAP (10dcf5088) added `enum { NO_RAISE = -1 }` to limits.c: the offset-column value meaning
"this limits.def row has no pcrec_options field raising it". limits_check.sh requires every numeric enum
member under src/ to be a limits.def row or on an allowlist (D107); the new sentinel was on neither.

## Class
(a) stale expectation the refactor legitimately moved: a new SENTINEL (a value the offset type cannot
otherwise mean, the same kind as ISL_SET_NONE/PCREC_DFA_DEAD) the allowlist did not know. Not (b), (c), (d).
Defect class: new numeric constant without its disposition. House rule: D107 / tests/registry limits
disposition scan. Sibling count: `grep -n 'enum {' src/core/limits.c` finds this one numeric enum; the
scan itself reports no other undispositioned constant (rerun clean, 44 checks passed, 0 failed).
Class-level fix shape: add to the NON-LIMIT allowlist with its reason (the scan keys on the constant, not
its name, so no row is mis-excused); NO_RAISE is nothing measured against, so a limits.def row is wrong.

## Fix
tests/registry/limits_check.sh: NO_RAISE added to the NON-LIMIT allowlist plus a comment entry in the
sentinel list. Test-side only.

## Gates
limits_check.sh alone: 44 passed / 0 failed. `make test-registry` in this worktree: rc=0. Full make test
re-run is the manager's call (the failing job's other sections were green).

## STATE AT HANDOFF
OWED: none. Last ruling applied: none. No jobs queued.
