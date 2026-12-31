LANE unrun6 (sonnet): six opt-in test targets that nothing runs: are they green?
Read docs/dev/lanes/BOILERPLATE.md FIRST and follow it.
Scope: only worktrees/unrun6 (branch lane/unrun6) and /var/tmp/pcrec-pcrec/scratch/unrun6/. No `rm` on a variable or glob.

TASK (TIER sonnet): docs/dev/gate_census_2026-10-23.md names opt-in targets without a runner: test-ksweep, test-memfn-g2-full,
test-recursion-lbsweep, test-specimen, test-uprops-utf8, test-spec. The seventh, test-tiered-entry, had been red for two months unseen (docs/dev/lanes/
tieredred_report.md: the model for this work). For each: does it still exist, does something run it by now, how long does it take, is it green?
Run each once (background, under scripts/watchdog, 20 min at most each; the short ones at the same time). For a red one: the commit that turned it red
and whether the check is stale or the compiler wrong. Mend a stale one only where it takes a few lines, with a planted mistake shown red.
A compiler defect: do not fix it; the smallest pattern, the class, a grep count of sibling sites.
Then ONE line each on its home: join `make test` (2 minutes at most), a cloud kind, or retire (its job is done elsewhere: name where). Propose; wire
in only what is green, needs no new machinery and takes under a minute. Update the census rows. Keep it small: this is upkeep (owner: least harness).
RULINGS ALREADY MADE: D203. RULINGS FILE: worktrees/unrun6/docs/dev/lanes/unrun6_rulings.md. IDS YOU MAY USE: S5972, S5973.
ARCHITECTURE NOTE: none: not a feature. NO BUILD GO: no edit under src/, cli/, lib/, memfn/src/.
STOP RULE: a target that needs more than 20 minutes: report its time so far and leave it.
PREMISE TEST: `make -n` of each target exists.
BOX: at most 5 niced processes; a review and another lane share the box; hold 20:00 to 01:00.
DELIVER: unrun6_report.md, at most 40 lines (one table), `scripts/lanecheck unrun6` passes, committed, then end.
