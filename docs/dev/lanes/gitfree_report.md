# gitfree lane report (bug, D203): checks that need .git fail or go vacuous in sabotage plant trees

## Summary
`tests/core/start_readers_check.py` listed sources with `git ls-files src`; a mech plant tree is `git archive HEAD | tar -x` (tests/mech/run_sabotage_matrix.sh, MECH-2), so it has no .git and the check exited 1 in every plant's core run. Measured premise: in a git-less extract, `python3 -I tests/core/start_readers_check.py TREE` exits 1 ("`git ls-files src` failed ... not a git repository"). Fixed at the lister: it now walks src/. A second site, the rxtsource data arm, was worse than red: it went silently GREEN over an empty population in a plant tree; fixed with a filesystem list and a population floor. One sibling class (pinned-commit identity gates) is load-bearing on history and is reported, not changed (open ruling, below).

## Defect class
A check whose POPULATION comes from git metadata the run tree may not have. The rule it breaks: docs/dev/learnings.md section 3 and [MECH-REACH] (a plant must read "detected" only because the plant moved the check, never because an unrelated check went red) and K35 (a population nobody counts: the rxtsource data arm scanned zero files and said PASS).

## Siblings
Found by `git grep -nE "ls-files|git (diff|log|rev-parse|show|cat-file|archive)" -- tests scripts` (non-comment hits), then classified by whether mech runs them in a plant tree and whether git is load-bearing:

| site | runs in a plant tree? | git is | disposition |
|---|---|---|---|
| tests/core/start_readers_check.py | yes (core arm) | a lister | FIXED: os.walk of src/ (121 files = 121 tracked, identical) |
| tests/rxtsource/run_rxtsource_tests.sh (data arm, `git ls-files '*.rxt' '*.rxtin'`) | yes (rxtsource arm) | a lister; failure was SILENT (vacuous PASS) | FIXED: `find` (491 = 491 tracked, identical) + population floor |
| tests/core/ucd_wall_check.py | yes (core arm) | a lister, already falls back to os.walk when git fails | no change; works git-less (7060 files, 4 passed 0 failed) |
| tests/codegen/run_stmt_writer.sh + stmt_writer_scan.py | yes (stmtwriter arm) | a lister for a cross-check count; shell falls back to `find`, scanner walks | no change needed |
| tests/spec_history/spec_cites.py | no (make test only) | lister + index reader, has a walk fallback for a non-top-level ROOT | no change |
| tests/codegen/run_recursion_identity.sh | yes (recidentity arm) | LOAD-BEARING (git-archives two pinned commits) | already prints a loud `SKIP:` and the arm records SKIPPED-no-git-history; no change |
| tests/codegen/run_atomic_identity.sh, run_backref_identity.sh | yes (atomicidentity, brefidentity arms) | LOAD-BEARING (pinned-commit reference) | OPEN, see below |
| tests/codegen/run_cpset_structure.sh, run_lookaround_identity.sh | no arm runs them in a plant | LOAD-BEARING | no change |
| tests/memfn/run_wreply.sh `tracked_files` | no: it IS a plant driver, copies the live tree's tracked files | LOAD-BEARING ("tracked files only" is the copy's definition) | no change |
| tests/mech/run_sabotage_matrix.sh (rev-parse/diff/archive) | it is the driver | LOAD-BEARING (MECH-2) | no change |
| tests/size/run_size_log.sh, tests/core/memgate, tests/ci/cloud_measure.py, tests/rxtsource/build_c3_store.py | no | tools/stamps, `|| unknown` | no change |
| scripts/* hits (wtprune, boxqueue, hooks, ...) | no (tooling, never run in a plant) | load-bearing | out of scope |

OPEN, needs a ruling (not changed: it would move a row's measured status): `run_atomic_identity.sh` and `run_backref_identity.sh` FAIL loudly with "pinned commit does not resolve" in a plant tree, with the generic message and the same exit as a real failure. Only sabotage row S1656 (SAB_SUITES="brefidentity") names either arm, so that row's DETECTED can be this unrelated FAIL, not the plant (the K35 hazard). The honest fix is the recursion gate's shape (SKIP banner, 0/0, arm scored SKIPPED), which would turn S1656 INCONCLUSIVE until it gets a history-free witness. That is a manager decision on S1656.

## Fix
- tests/core/start_readers_check.py: `src_files()` walks src/ for .c/.h. Not shared (the only python site needing it; ucd_wall and spec_cites already have fallbacks, so no tests/lib helper).
- tests/rxtsource/run_rxtsource_tests.sh: data-arm list from `find` (prunes .git, worktrees, build*), `[ -n "$relf" ]` guard, population floor `DATA_POP >= 1` or FAIL, and no pass line on an empty population.
- tests/mech/sabotages/S4303_accept_uniform_edge_dropped.sh comment: the "collateral FAIL on every core row" note is now history.
- tests/core/CLAUDE.md: one sentence that start_readers_check lists src/ from the filesystem.

## Plants
Scratch: `/var/tmp/pcrec-pcrec/scratch/gitfree/tree` = `git archive HEAD` extract (no .git), built with `make -j16` (rc 0).
1. Lister class, core run (`bash tests/core/run_core_tests.sh`, PCREC=tree/build/pcrec): BEFORE 20 passed / 1 failed (`FAIL: start_readers_check: git ls-files src failed ... not a git repository`, core_before.log); AFTER 24 passed / 0 failed (core_after.log). The brief's "11-13 collateral lines" was this one failure's text; no other core check goes red git-less.
2. Control, start_readers_check git-less: planted `src/core/dfa_zz.c` with a function reading `->s0` not in the census: exit 1, `FAIL: start readers: src/core/dfa_zz.c zz_new_reader reads a start state directly and is not in the census`. Not vacuous.
3. rxtsource data arm, git-less, control file `tests/zz_control.rxt` containing `testee zz` (a withdrawn token): BEFORE: `fatal: not a git repository` then `PASS: withdrawal-absence, data arm: 0 withdrawn-token hits` (the plant is NOT caught; a vacuous green); AFTER: `FAIL: withdrawal-absence, data arm: 1 hit(s)` (rxs_old.log / rxs_new.log, 289+9 vs 288+10; the other 9 failures in both runs are the control file moving the census pins 351 to 352). With the control removed the arm is a real scan (491 files).
Sabotage ids S4385-S4389 were not used: the plants here are tree-copy runs, not matrix rows.

## STATE AT HANDOFF
- Branch lane/gitfree, committed. Last ruling applied: none (gitfree_rulings.md empty, R-0).
- Validation: targeted runs above COMPLETE. OWED: `make test` of this branch, queued as box-queue key 470-gitfree-test (job file worktrees/.mgr/470-gitfree-test.job); a fresh agent reads its verdict.
- OPEN ruling: atomic/backref identity gates in plant trees (S1656), above.
