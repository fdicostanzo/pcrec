LANE capu4d5 (opus): review r423's FIX-NOW items on the fixed-place switch
Read docs/dev/lanes/BOILERPLATE.md FIRST and follow it.
Scope: only worktrees/capu4d4 (branch lane/capu4d4, tip e7b8caac0, yours now) and /var/tmp/pcrec-pcrec/scratch/capu4d5/. No `rm` on a variable or glob.

TASK (TIER opus): first merge main (`git merge main`, alone; keep both lines in docs/dev/history/claude_md/docs__dev__lanes.md). Then every finding
marked FIX-NOW in docs/dev/reviews/2026-12-30-r423-u4d4-switch-code.md: F1 (a to f), F2, F3 and F4 (the sentences), F5, F6, F7, F8a, F9, F10,
F15. Critic texts, plants and the tried scripts: docs/dev/reviews/r423_u4d4-switch/ (denied_answers.py for F9).
- Documents: current facts only, no history in docs/spec; CHANGELOG, README and cli.md say exactly which patterns get the new search and may
  drop give-up handling (contract.md has the class: a pattern that can match the empty text keeps the VM's search). Name the stamp a caller reads.
- Each mended check: the critic's plant is red with it, the clean tree green. Say the numbers.
- F9's new pass goes where the split patterns are compiled already; it adds at most about 40 s; keep it parallel.
- main holds a new `make test` section, test-tiered-entry, and a mended specimen check: both green on the merge.
RULINGS ALREADY MADE: the review's ruled table; the patch of F11 is NOT in this landing; no source line changes but the --help string (F1 f).
RULINGS FILE: worktrees/capu4d4/docs/dev/lanes/capu4d5_rulings.md. IDS YOU MAY USE: S5957, S5958, S5959, S5974.
ARCHITECTURE NOTE: none: fixes of a reviewed unit. BUILD GO: the owner's go for U4d-iv; review r423's dispositions.
STOP RULE: a wrong answer, or a fix that needs source: stop and report. The branch still waits for the owner (byte-loop-gcc): you do not land it.
PREMISE TEST: the three-group plant of F6 leaves run_split.sh green before your change.
BOX: free until 20:00, at most 8 niced processes; run independent suites at the same time.
CHECKS HERE: strict, test-codegen, test-registry, test-doc-lint, test-spec-history, run_split.sh, every script you touch, test-tiered-entry.
LAST ACT: scripts/cloudrun --owner main, explicit sha, kinds test and recidentity and mechrows (every row you touched), name capu4d5; cancel the runs
named capu4d4c that they replace (test, recidentity, the mechrows whose rows you touched); keep its axes, ubsan and asan. Prove by ls-remote.
DELIVER: capu4d5_report.md, at most 50 lines, `scripts/lanecheck capu4d5` passes, committed, then end.
