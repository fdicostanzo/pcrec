# gitfree2 lane report: identity gates skip loudly without git; S1656 gets a history-free witness

## Summary
R-1 applied. `run_atomic_identity.sh` and `run_backref_identity.sh` now SKIP in a git-less tree exactly as `run_recursion_identity.sh` does, through one shared helper (`tests/lib/skip_without_git.sh`, which the recursion gate now also uses; its message is the same text). The matrix's `atomicidentity` and `brefidentity` arms read the `SKIP:` banner and score `SKIPPED-no-git-history` (as `recidentity` does). S1656 (the only plant naming either gate: grep of tests/mech/sabotages, count 1) now has SAB_SUITES="core" and a history-free witness in `tests/core/run_core_tests.sh`.
FINDING (not asked, reported): the premise "fails with its generic message" was incomplete. Both gates carry a RETIREMENT GUARD (PCREC_ERR_INTERNAL in src/gen/emit_dfa.c, true on every tree since [DD-14] wave A) that fails with `FAIL: RETIRED` on EVERY tree, git or not, and it runs before the pinned-commit check. So `brefidentity`/`atomicidentity` are constant-red on a real checkout too; S1656 was DETECTED by that constant red, never by its plant (K35, worse than the git-less case). Neither gate is run by make/make test; only the mech arms run them. The new skip sits before the retirement guard. Not changed: the retirement of the two gates themselves (manager decision: drop the arms, or leave as is now that no row relies on them).

## Identity skips
- tests/lib/skip_without_git.sh (new): `skip_without_git ROOT "what"`; prints `SKIP: ...` on stderr, `checks passed: 0`, `checks failed: 0`, exit 0.
- run_recursion_identity.sh: inline block replaced by the helper call (same behaviour).
- run_atomic_identity.sh, run_backref_identity.sh: helper call placed before the retirement guard.
- tests/mech/run_sabotage_matrix.sh: the two arms score SKIPPED-no-git-history when the log has `^SKIP:`.

## S1656 witness
Hosted in tests/core/run_core_tests.sh (core arm): it already runs in plant trees (git-less proven by gitfree), needs no oracle and no git, and uses the in-tree compiler binary (`build/pcrec-harness`) the neighbouring lever rows use. Alternatives rejected: brefdiff/dupnamesdiff need libpcre2 (SKIPPED without it, so INCONCLUSIVE in an oracle-less run); a new suite word would be a vocabulary change. The check compiles `(a)(b)c` with `--no-captures --engine=vm` and with the capture build: PASS needs the capture build to contain SLOT_GROUP (control) and the no-captures build to contain none. Row edited: tests/mech/sabotages/S1656_marked_set_unconditional.sh (SAB_SUITES="core", witness comment). SAB_REACH unchanged (it probes the same fact).

## Drills
Scratch /var/tmp/pcrec-pcrec/scratch/gitfree2 (tree = `git archive HEAD` of the committed branch, no .git).
1. Git-less copy: run_atomic_identity.sh, run_backref_identity.sh and run_recursion_identity.sh each print `SKIP: ... not inside a git working tree ...`, `checks passed: 0`, `checks failed: 0`, rc 0.
2. S1656 applied (SAB_BEFORE/AFTER text) to the git-less copy, rebuilt: core run = 24 passed / 1 failed, the one failure `FAIL: no-captures witness: (a)(b)c under --no-captures keeps a group`; run_backref_identity.sh in the same copy still SKIPs.
3. Clean worktree: core 25 passed / 0 failed, `PASS: no-captures witness ...`.
4. Mech driver single row (`PROCS=4 bash tests/mech/run_sabotage_matrix.sh S1656`, under scripts/watchdog): NOT completed. It queued on the box lock behind job 470-gitfree-test (`boxlock: 'mech:S1656' WAITING ... held by queue:470-gitfree-test`); I killed it (scripts/safekill) rather than idle. No verdict line to paste. OWED: a fresh agent can run it once the box is free.

## STATE AT HANDOFF
- Branch lane/gitfree2, committed (91a4a2d35 plus the docs/report commit). Last ruling applied: R-1.
- OWED: queued `make test` as box-queue key 471-gitfree2-test (worktrees/.mgr/471-gitfree2-test.job); OWED: the S1656 single-row mech run (above).
- OPEN for the manager: the two identity gates are retired and constantly red on a real tree; decide whether to drop the `atomicidentity`/`brefidentity` arms.
