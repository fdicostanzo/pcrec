# tailfile — merge three analysis reports, file the owner's tail-fixes ruling

Lane tailfile (sonnet), 2026-12-09, branch lane/tailfile off main 5b79f759c. Docs only.

## Summary

Merged the u3dial, u3slow and tailcomp report branches into lane/tailfile and filed the owner's ruling (Frank 2026-12-09, "tail-fixes: yes"): bug K181 for the one-attempt class, a not-started [OPT-SIMD] child step for the SIMD reverse run walk, and a journal line. Both fixes are "after U3". The bench ask (competitor re-run) was sent by the manager as pcrec-bench inbox I-182.

## Merged reports

Each `git merge --no-ff` run alone, result read.
- lane/u3dial: clean (u3dial_report.md, u3dial_evidence/).
- lane/u3slow: clean (u3slow_report.md, u3slow_evidence/).
- lane/tailcomp (945f20b8a): one conflict, only in the append-only history index docs/dev/history/claude_md/docs__dev__lanes.md; markers deleted, both lines kept. Merge commit 265ee69a1.

## Filed

- K181 (docs/dev/known_issues.md; highest existing was K180, took +1): PERFORMANCE, start-anchored one-attempt artifact with a leading unbounded repeat reads the whole subject. Witnesses, the K64 relation, the measured trade (x0.028 on the long subject, x160 worse where the attempt dies at byte 0), the two fix shapes (lazy check after K live bytes; end-reject walk) and "fix after U3". Every number is from tailcomp_report.md. K64 is not an entry in known_issues.md (fixed earlier); it is cited via docs/design/compare_stack.md.
- [OPT-SIMD-REVWALK] (docs/dev/plan.md, child of [OPT-SIMD]), STATE:not-started, "after U3 (owner 2026-12-09)": SIMD reverse run walk, 6 instr/B, 1.04 cyc/B, AVX2 twin x12. Class E (frequent-first-byte literal scans) recorded as an addition to [OPT-SIMD]'s refs line, no new step.
- docs/dev/dev_journal.md: one dated line (11:04, 12-09).
- `make -s test-plan-lint`: 485 rows parsed, 0 violations; selftest 45 plants, 0 failures.

## STATE AT HANDOFF

OWED: none. Branch lane/tailfile committed. Rulings file empty; last applied R-n: none.
