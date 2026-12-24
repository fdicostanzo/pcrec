# scratchfix: the fixes of review r320 on scratchprune (D226)

## Summary

F1 to F13 are in as ruled. Nothing real was deleted, moved or marked: every acting command ran in a sandbox (`bwrap`, the machine
read-only, a private `/var/tmp`). The first `--apply` still waits for the owner and the two lists below.

- **The lists.** `scratchprune_evidence/list2_scratch.txt`: 223 to remove, 154.4 GB (first list: 268, 297.2 GB).
  `scratchprune_evidence/list2_age.txt`: 308 to remove, 11.3 GB; it had no list before. The age rule starts by itself at the first
  queue job after `--mark-root`.
- **To decide: about 55 GB of finished rounds stay.** Twelve folders `crit-<lane>` have a review filed as `rN-<lane>-code`. The old rule
  took such a folder when no `crit-<lane>-code` stood; r320 (F9) called that a guess, and it is gone. They stay until the
  manager removes them by a decision, for example by a line in a list that names them finished. I did not build that.
- **wtprune removes worktrees by list now, without a holding area.** What a refusal half-way leaves is said in its header.
- **`make test` has a new section, `test-remover`** (D48 addendum 1), about 3 minutes, most of it wtprune.test.
- **Size went up, not down.** The tool: scratchprune 663 to 784 lines, saferemove.py 324 to 453, together 987 to 1237. wtprune 344 to
  355. Tests: scratchprune_cases.py 1122 to 1780, wtprune.test 231 to 250, tmpdir.sh.test 86 to 92, wipe.py 33 to 34. Most of what is
  new in saferemove.py is F7 and F12 (what git used to check for us).

## What was fixed

"Red before" is the case run against the unfixed tool (commit 9d8ffb99f); each is green now. The cases are in
`scripts/tests/scratchprune_cases.py`, the planted faults beside them.

| # | now | red before |
|---|---|---|
| F1 | a round's folder stays while the lane it reviewed has a worktree or an unmerged branch; any folder stays that a brief or lane file of a standing worktree names | critic's case A (REMOVE while `foofix` lives); `table_open` |
| F2 | a folder changed after its lane's merge or its report stays | critic's case C; `table_reused` |
| F3 | a file named on the same line as its folder, or the two lines after, stays | `cited_beside`: 1 of 6 cited files was left |
| F4 | a held folder in use, or with anything new or changed, stays whole at the purge | critic's `purge_alive` (4 entries deleted under a live process); `used_in_hold` |
| F5 | an undo that could not finish protects its run from every later purge without `--now`; no rename replaces a file; what is missing is named, exit 1; one bad list stops only its own folder | critic's `undo_taken_then_purged`, `stuck_other_kid`; `undo_taken`, `undo_incomplete`, `one_list_lost`, `no_overwrite` |
| F6 | the keep list is the union of three: beside the tool, main checkout, main | critic's `old_keep_list`; `keep_lists` |
| F7 | `wtprune --dir` refuses another repository's worktree and a repository no test made | critic's `wt_dir` (both removed); `wt_dir` |
| F8 | the unguarded guards have faults; a fault counts only when its case is green without it; the tests run in `make test` | `no_rm`; fault runner |
| F9 | both queues read; a list path with `..` refused; a moved review keeps its first date; a full disk stops no purge or undo; workers do not hold the lock; exact review name | critic's `other_queue`, `tampered_dotdot`, case I2, case D, `enospc_audit`; `table_in_use`, `list_leaves`, `table_reviews`, `log_full`, `workers_no_lock` |
| F10 | the ten notes are on the keep list | the ten rows of the first list |
| F11 | the marker names the repository; an act from another one is refused | critic's `foreign_repo` (a cited folder was taken); `marker_repository` |
| F12 | neither form of git's own removal is left; removal by list, `.git` file last, then git drops the record of that one worktree | `no_rm` (wtprune's line); `wt_tree` |
| F13 | the page, headers and notes say what is so; the fence line in tmpdir.sh.test | documents |

Three `red before` entries are red only because the unfixed code lacks the function the case calls (`no_overwrite`, `list_leaves`,
`wt_tree`): there the critic's own case, or the text of the old code, is the evidence. For `no_overwrite` that is the review's
own natural race; I ran it on the new code only: 400 files, 168 taken by another process first, none overwritten.

Also changed: `mk_d27_cell.sh` printed `git worktree remove` and `rm -rf` as its last advice; it prints wtprune now.

### Every changed row against the first list

| rows | from, to | why |
|---|---|---|
| crit-anafix, crit-bool7e, crit-k195fix2-code, crit-pairprice | REMOVE, KEEP | F1, the reviewed lane's worktree stands |
| bool7d, bool7dfix, landstack, oldcrash, revend, slowfix, slowwalks, vmreach, vmreachfix | REMOVE, KEEP | F1's second rule, a standing lane's brief or file names them |
| sumfresh, altboundfix2, bool7cmemo, defchainfix, ledgerbuild, qmonfix, subsetwide2 | REMOVE, KEEP | F2, changed after the merge or the report |
| lmspine, looklocdes2 | REMOVE, KEEP | F3, only cited files would be left |
| crit-attemptledger, -bool7a, -bool7b, -classfold, -cpset, -eqclass, -loopctx, -oldcrash, -posmass, -possquadfix, -toolrowsfix, -unrollfit | REMOVE, KEEP | F9, no review of exactly that name (54.8 GB) |
| ten notes in scratch/mgr/ | REMOVE, KEEP | F10 |
| mgr/err, mgr/300-classjump-dirtime | REMOVE, KEEP | not a fix: a process names those words now |
| mgr/p.c | new REMOVE | not a fix: it turned 3 days old |
| crit-stampabi, scratchfix, wclass, vlbd27, notknown, dfawork, lbcount, k50fix, oom2fix, crit-dfawork, crit-scratchprune | new KEEP | not a fix: folders made since |

In the age list 10 of the 308 rows are under scratch/. Seven are also on the scratch list; `cardsfix`, `cardsfix2` (no lane known) and one
loose log go by age alone.

## Checks run

| check | result |
|---|---|
| `scratchprune.test` | 39 cases, 0 failed; 139 planted faults, 139 caught |
| the same 39 cases against the unfixed tool | 25 red |
| `wtprune.test`; `tmpdir.sh.test`; `boxqueue.test` | 85 passed; 26 passed; 199 passed; none failed |
| `make test-remover` with an empty home and a fresh `/var/tmp`, as in CI | rc 0, 3 min 17 s |
| critics' cases, old and new tool | as in the table above |
| kill drill: the tool killed before each write, hold, undo and purge | hold 26 and undo 23 kills: nothing lost after the undo. Purge 25 kills: what was already deleted is named by the next undo, with one gap, below |
| the checks critic's 50 removing lines against `no_rm`'s matcher | 46 caught (13 before). Missed: `rm -f -- $dir/name` (allowed, it ends in a literal name), `mv` to /dev/null, `truncate`, `: >` |
| lock drill: killed at 40 random times | lock stuck 0 of 40 |
| 30 rounds of apply, undo, purge and age at once | whole every time |
| `make strict` | clean |
| `make test-codegen` | 23 of 23 scripts, on the tree right after main was merged in; no C changed since |
| test-doc-lint, test-plan-lint, test-spec-history, test-claudemd-size, test-ci-shards, test-cloud-population, test-gentimeout | all rc 0 |

The gap: a purge killed after everything was deleted, its lists too, but before the run's own empty directory went. The next undo then
says "0 back in place" with exit 0; only audit.log tells that a purge was there. A first drill showed the same answer when the lists
were still there; that is fixed (`undo_incomplete`), and the drill above is the second one, on the final code.

## STATE AT HANDOFF

- Branch lane/scratchprune, main merged in at the start of this lane. Rulings file: empty at every reading, no entry applied.
- Owed: the cloud test run `scratchfix`, dispatched as this lane's last act; its verdict goes to main. The weight of `test-remover`
  in the cloud table (170 s) is an estimate until then.
- Next, the manager's: show the owner both lists; decide the twelve rounds; `--mark-root` from the main checkout after landing (the marker
  names that repository).
- The lists are of 2026-12-23, 20:00. The next `--apply` needs the count of its own dry run.
- Known and written on the page under "Not covered": a process in its own mount namespace, a library mapped from a file nobody holds
  open, a path split over a variable, a clock jump during the 24 hours.
