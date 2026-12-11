# land1211c report: scan-restart D27 corpus landed

- Merge: `git merge --no-ff restartd27` on main, clean (no conflicts, no regeneration needed). Merge commit is the parent of the bookkeeping commit below.
- make strict: rc 0. make test-plan-lint: clean.
- Runner on main: `PASS d27_restart under --harness=product: 332 cases (pinned 332), 15 primed-reseed blocks (floor 15)`. `make test-cloud-population`: PASS (all kinds).
- Note: the first runner and cloud-population attempt failed to LINK (multiple definition of pcrec_mf_kit_run_member): build/libpcrec.a held a stale window.o from before the window.c -> window_decide.c rename. Removed the gitignored archive, rebuilt; green. Not a merge defect.
- Plan rows added: [UTF8-RESTART-CELLS] (Backlog), [RESTART-REACH-MATRIX] (Boonies), text from rd27rch_report.md.
- Ledger: minor (test-only corpus + runner, no src/ change); counter now major 1, minor 3.
- Journal entry appended. No prune done.
- Push: see the push line in the handback (CI check on the tip precedes it).
- Push: CI on origin tip 20e8d82c3 completed success; pushed main 20e8d82c3..a88e18905 (merge, bookkeeping commit e41a9b93a, history index a88e18905).
