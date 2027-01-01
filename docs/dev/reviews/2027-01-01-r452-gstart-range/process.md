launch critics 00:55:29: general (opus), emitted (opus). main 608bfd26b origin/main b7e963b89 at freeze. kit first version leaked its own buffers, fixed before brief.
01:01:41 critics returned 01:01 both COMPLETE in ~5.5 min; verification inline by coordinator
general: opus, ~5.5 min, file complete, 4 findings (1 answer+memory verified), went about 90 compiles over the 900 cap and said so. emitted: opus, ~5 min, complete, 6 findings (answer, doc, tests), F1 found independently.
Neither critic delivered a final reply; both files were complete (BR-25 as expected). No stall, no resend.
Blinding: the coordinator knew nothing of earlier results; the repro tool was shown to the coordinator only and its pattern list has no necessary-text pattern.
Draft ready about 20 min after launch.

## Process observations
- The launch's topic named one table row; the defect was one level up, in the shared front. The general-form brief asked for every emitted function taking a position, and that table found it.
- The coordinator's kit leaked its own buffers at first (LeakSanitizer, caught by the smoke run), and called patterns needing caller code CC.

## Proposed changes
- lenses_code.md, EMIT-5: add "and a caller's position is asked just past the end AND at SIZE_MAX less 0..the longest look-ahead, where `pos + K` wraps". Observation: n+1..n+8 were clean in all artifacts; only wrapping starts failed.
- lenses_code.md, GEN-1: add "a fix that adds a test lists every statement emitted before it that already reads the tested value". Observation: F1.

## Framework notes
- Two opus lenses were enough for a one-branch fix; the overlap on F1 served as its second confirmation. A trial fix on a borrowed tree (one patch, one minute) turned a disposition question into a run.
