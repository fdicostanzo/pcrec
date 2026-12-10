# r214 process log
- 18:05 coordinator start; fetch; skill origin/main read (§3-8 + r212 proposals 1,2 applied by hand).
- 18:10 freeze, worktree, build (rc 0), drills re-run (both reproduce).
18:27 critics returned
- critics n0 (opus, 774 s, 75 tools), n4 (opus, 610 s, 58 tools), enum (opus, 741 s, 103 tools): all three files complete
  (CRITIC COMPLETE), lanecheck .done files present; all three final replies undeliverable (expected, nested).
  n0: 7 findings (N0-1..7), VERDICT not ready. n4: 12 findings, VERDICT ready with text fixes; Q-9 reachable (measured).
  enum: 7 findings, VERDICT not ready; 28 enumerating sites, 2 missing.
  enum reports the Mac lock-file write was REFUSED by the harness (no run >2 min attempted). Brief defect: the lock path is
  under worktrees/, outside the critic's write scope.
- overlap: N0-5 = enum cross-lens note (moved_out needs unchanged lines). Class: Mac host tools by bare name (N0-3 gcc,
  ENUM-3 gcc/nm/objdump, N0-5/N0-6 diff) = r212 N0E-6's class at more sites.
- verifier (sonnet, 343 s, 75 tools): V1-V14 all HOLDS; VERIFY COMPLETE; lanecheck .done present.
- 18:34 freeze drift check: none (subject, build tree, origin/main a520a93b8 unchanged). D147 add. 8.1 still unrecorded.
- 18:40 draft review.md; critic texts + verify in review/.

## Process observations
- All four agents returned in the launch turn (the background flag did not detach them); total wall ~13 min critics + ~6 min verify.
- Reusing r212's prototypes saved the whole build phase (src unchanged at the same build tree): setup ~10 min including drills.
- The Mac lock path (worktrees/.mac-suite.lock) is outside a critic's write scope: enum's lock write was REFUSED by the
  harness. Critics stayed under 2 min per run, so no harm, but COMMON told them to take a lock they cannot take.
- The N0 critic's prototype-from-text found the round's main answer-class finding (N0-1); the N4 critic's direct measurement
  closed the launcher's open Q-9 in ~10 min (directional).
- Lens split held: one overlap only (N0-5 / enum's cross-lens note, which enum correctly did not count).

## Proposed changes
1. COMMON template (skill §5): "The Mac suite lock lives under worktrees/, outside a critic's write scope; the COORDINATOR
   takes it for a critic's long run, or the critic's brief caps runs at 2 min" (r214: enum's lock write refused).
2. Skill §3 (design-mode evidence re-run): "A drill of a CHECK's plant is re-run on the text the check itself compiles,
   through the check's own extraction; a drill on a probe file is evidence for the probe only" (r214 N0-1).
3. Skill §4 readiness row: "When a check runs on a second box (the Mac), list every external tool it invokes by bare name
   (cc, nm, objdump, diff, git) and run each once on that box" (r214 N0-3/ENUM-3, r212 N0E-6).
4. The launcher's brief cited a ruling (D147 add. 8.1) as on origin/main when it is not: the manager files add. 8.1.

## Framework notes
- For a LIGHT re-check, three per-unit lenses plus reused prototypes was right-sized: 25 findings, 0 refuted, no
  duplicated effort. A measuring lens given the launcher's open question answered it with data rather than argument.
