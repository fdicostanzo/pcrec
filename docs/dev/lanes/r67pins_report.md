# r67pins report (R-17, lane r67pins, 2026-12-30)

## Summary
Tests and docs only; `git diff --stat 40810e1a3 HEAD -- src cli lib memfn/src` is empty. Cloud run 52852987891 (shard 16/18) was red on test-rxtsource and test-claudemd-size.

## Pins (test-rxtsource)
From the cloud log (Linux, python 3.14), not the Mac: C3_PASS 48856 -> 48896, C3_SKIP 88491 -> 88522, C3_SKIP_PCRE2ONLY (version-invariant) 43995 -> 44026, C3_VERIFIABLE (version-invariant) 53571 -> 53611. The branch adds .rxt cases. The census, startset and D3-FLOOR pins were not named by the cloud log and are untouched; the log reconciles (48896 + 88522 - 3 + 89 + 7 = 137511).

## CLAUDE.md size
tests/memfn/CLAUDE.md was 6379 bytes against a shape target of 6144; now 6063. The exact-pinned directory-walk paragraph moved to tests/memfn/NOTES.md, CLAUDE.md keeps a one-line pointer.

## Stale phrases
wrap_shape_check.py's docstring and S5998's header now say "members or non-members within 64".

## R-16
tests/memfn/timing/r67time_job.sh: `--not-before YYYY-MM-DDTHH:MM` or R67T_NOT_BEFORE, required by --dry-run, no clock computation; `--nb-ready`, `--nb-line` modes. New r67time_nb_selftest.sh (7 checks, all pass). Proven red against the old job copied to scratch: 6 of 7 FAIL (the old script has no such modes).

## Checks run
test-claudemd-size green (521 files within limits); test-plan-lint green; test-spec-history: one FAIL, `[cites] findings: dangling citation docs/dev/lanes/r67loop1_report.md:269 §16`, in a file this lane did not touch (r67loop1's report), present before this lane.

## OWED
test-rxtsource whole, `make CC=gcc-16`, `make strict CC=gcc-16`: the Mac suite lock was held by lane r68a for the whole session, so not run. The pins are the cloud's own figures; the cloud re-run is the proof.

## STATE AT HANDOFF
Last ruling applied: R-17 (R-16 included).
