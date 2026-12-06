# gitfree3 lane report: r181 fixes (git-less plant trees, retired gates, matrix skips)

## Summary
R-1 applied: all four "Manager rulings" of review r181 (MATRIX-1, RETIRED-1, POP-1, the cpset [1R] / lister item). Test-side only (tests/, Makefile comment, docs/testing.md); no src/cli/lib. Branch lane/gitfree3 (from lane/gitfree2 8b91b35a7).

## Fixes
- MATRIX-1: `skip_arm NAME CLASS` in tests/mech/run_sabotage_matrix.sh (next to score_arm) records the arm, its class and the cell token `NAME:SKIPPED-CLASS`. Every skip site uses it (pc3, pc4, laexpand, revtwin, findall, atomicidentity, brefidentity, recidentity). Verdicts print `SKIPPED-<class>:<arm>`; the trailer gains `git-skipped` and `retired-skipped` beside `oracle-skipped` (scripts/verdict reads only `unexpected:`; unaffected). docs/testing.md trailer text updated. revtwin's old token `SKIPPED-no-libpcre2` is now `no-oracle`.
- RETIRED-1: new tests/lib/retired_gate.sh (`retired_gate ROOT WHY`: `RETIRED:` banner on stderr, `checks passed/failed: 0`, exit 3). run_atomic_identity.sh and run_backref_identity.sh call it BEFORE skip_without_git; run_lookaround_identity.sh uses it for its guard (no matrix arm). The matrix greps `^RETIRED:` first and scores class `retired` (never score_arm, never a detection); an all-skipped/retired row is INCONCLUSIVE naming arms+classes. Gates kept. Makefile test-atomic-identity comment no longer says the arm "scores rows".
- POP-1: rxtsource data-arm floor 1 -> 245 (half of 491, 2026-12-06), commented as guarding a short/empty listing.
- Lister (POP-6, cpset [1R]): tests/lib/list_files.sh + list_files.py: `list_files ROOT FLOOR ERE`; git (`ls-files -co --exclude-standard`) only when ROOT is the TOP of a git work tree, else find/os.walk with one prune set (.git, worktrees, build*); mandatory floor. Converted: start_readers_check.py (floor 60), ucd_wall_check.py (500), rxtsource data arm (245), run_stmt_writer.sh count (60). cpset [1R]: new `have_git_history` predicate (skip_without_git.sh); in a git-less tree only [1R] SKIPs loudly, the other checks run.
- Not converted, on purpose: spec_cites.py `tree_files` (already the same rule, tracked-only on purpose; converting would add untracked files to a make-test population), run_wreply.sh `tracked_files` (the tracked set IS the contract of the copy, main tree only), plan_lint/doc_cites/m6read (git as index/history reader, not just a lister).

## Plants
Scratch /var/tmp/pcrec-pcrec/scratch/gitfree3 (before/ = HEAD~1 archive, after/ = branch archive, both git-less). Drills, not mech rows (no S-ids used).
1. MATRIX-1 premise + fix: tests's real skip_arm and verdict block extracted by text and run over synthetic row states (drill_verdict.sh). BEFORE all-skip: `INCONCLUSIVE -- every assigned suite SKIPPED (no libpcre2 oracle: )` (empty list); mixed: `( SKIPPED -- no oracle)`. AFTER: `(SKIPPED-no-git-history:recidentity SKIPPED-retired:atomicidentity)`; mixed `(SKIPPED-retired:atomicidentity)`; a row with a retired arm and a real failing arm stays DETECTED; oracle-only row `SKIPPED-no-oracle:pc3`.
2. RETIRED-1: git-less after-tree: atomic/backref/lookaround gates print `RETIRED:` and exit 3 (before: atomic/backref SKIP exit 0 git-less, `FAIL: RETIRED` exit 1 in a git tree). In the git worktree atomic gate: RETIRED, rc 3 (guard first, so no tree state reaches the constant red as a FAIL).
3. POP-1: git-less tree reduced to 1 .rxt: BEFORE data arm PASS (0 hits over 1 of 491); AFTER `FAIL: ... below the floor 245`. Clean after-tree: rxtsource rc 0, data arm PASS.
4. Lister: empty dir and a too-high floor both return rc 1 with a `list_files:` message. Git-less core run (build in after/): 25 passed / 0 failed (start_readers, ucd_wall via the helper); run_stmt_writer.sh git-less 1/0; in the worktree ucd_wall 3/0, start_readers PASS, stmt_writer 1/0.
5. cpset [1R]: git-less BEFORE `FAIL: [1R] the pin ... does not resolve` (5 failed); AFTER `SKIP: [1R] ...`, 28 passed / 0 failed.
Previous lanes' drills still hold (gates git-less exit loudly, core green git-less, S1656 witness untouched).
NOT RUN: the real matrix and mech self-tests (reach_only_selftest.sh, nocompile_selftest.sh): both take the box lock, held by make test 470; the scoring path was exercised by the extracted-text drill instead. Not run: a mech row end to end.

## STATE AT HANDOFF
- Branch lane/gitfree3, committed. Last ruling applied: R-1 (the only one).
- OWED: `make test` queued as key 472-gitfree3-test (worktrees/.mgr/472-gitfree3-test.job, nice 19); OWED: a mech row run with a retired arm through the real driver (e.g. S1656) once the box is free.
- PLAN (r181, not done): matrix self-check that reports a row naming an arm that always skips in a plant tree (atomicidentity/brefidentity/recidentity).
