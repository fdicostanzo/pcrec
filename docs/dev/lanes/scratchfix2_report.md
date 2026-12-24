# scratchfix2: the fixes of review r323 on scratchprune (D226)

## Summary

F1 to F8 and F11 are fixed as ruled, F9 is fixed in the tool (it was a few lines), F10 has its sentence. Nothing real was deleted,
moved or marked: every acting run was in a sandbox (`bwrap`, the machine read-only, a private `/var/tmp`), proved first with a canary.
The first `--apply` still waits for the owner.

- **One place asks.** `judge()` over the table `RULES` now answers for the list, before the move and before the deletion. The purge had
  a check of its own (use and change, part by part); that is gone.
- **Size.** scratchprune 784 to 855 lines, saferemove.py 453 to 463, wtprune 355 to 390; the test file 1780 to 2140.
- **One thing to know:** a held folder that is kept stays held until its reason goes or `--undo`. `--now` skips the 24 hours and
  the mark of an undo, no protection.

| # | now | case (each with a planted fault) |
|---|---|---|
| F1 | with `--dir` and no worktree NAME, no worktree is looked at | `wt_named` |
| F2 | the age rule never takes `scratch/mgr`; the plain run takes its children one by one | `mgr_by_age` |
| F3 | the deletion asks every protection again, over the whole folder; the page has the table | `kept_while_held`, `split_is_whole` |
| F4 | `./`, `scratch/`, `mgr/` in front and `/` behind are dropped; any other odd line keeps everything and is named | `keep_spelled` |
| F5 | changes (binary too, staged too) and untracked files are copied and read back; no complete copy, more than 1 GB untracked, or a change after the copy: FAILED, nothing goes | `wt_save`, `wt_tree` |
| F6 | `%s`, `%d`, `%02d` are wildcards | `cited` |
| F7 | the .git file stays when anything stands beside it; missing names are noted before the rename and counted by every later undo; no lists are dropped when something is missing; a list without a row for its folder is refused alone | `wt_tree`, `undo_killed`, `undo_full`, `undo_incomplete`, `one_list_lost` |
| F8 | HEAD must be the judged commit; `--dir` asks `.wtprune.keep`; a worktree whose repository is away is refused | `wt_tree`, `wt_named`, `wt_dir` |
| F9 | every `lane/<name>` on the review's "subject" lines and the two after each must be finished | `table_reviews` |
| F11 | what is due is purged before the cap is asked | `limits` |

Beyond the rulings, same classes: `.wtprune.keep` had F4's fault (a word after the name, or `worktrees/` before it, protected nothing); an
odd line there now stops the run. `--force` on unmerged commits stops when their list cannot be written. An undo that met an
unreadable list no longer drops the run.

## Protection by stage

Written first, in `docs/dev/cleanup/scratchprune.md`, "Which protection is asked when". The three stages of scratchprune ask all of: keep
list, use, queue, finished, standing lanes' briefs, quiet, files we cannot handle, worktrees, repositories, documents on main, nothing changed.
The differences, all on the page: at the deletion the times come from the written list (our own rename moves a ctime), and one file that
main names since then keeps the WHOLE folder, where the first list lets the rest go. wtprune does not ask briefs or documents.

## Lists

Dry runs of 2026-12-23, 21:53, in `scratchprune_evidence/`. Make them again just before the owner sees them.

- `list3_scratch.txt`: 224 to remove, 144.0 GB (list2: 223, 154.4 GB). `--count` would be 224 at that moment.
- `list3_age.txt`: 306 to remove, 11.3 GB (list2: 308). About 69,000 KEEP rows `reread.*` are left out of the file; its first line counts them.

| rows | from, to | why |
|---|---|---|
| attemptledger, crit-k195-code, keepbyte3 | REMOVE, KEEP | ruled: on the keep list (F10, F9, F13). crit-k195-code would stay by F9's fix alone |
| looklocdes3 | REMOVE, REMOVE | F6: its seven `pair2_*.pkl` now stay in place |
| anafix, anafix2, bool7e, bool7efix, armbasefix | KEEP, REMOVE | not a fix: landed, or the worktree that kept them went, since list2 |
| mgr/p.c | REMOVE, KEEP | not a fix: a process names `p.c` now (kept children of mgr/ are listed as one row) |
| 13 folders made since (crit-lbtrim, crit-notknown, crit-scratchfix, crit-utfmemchr, crit-widearch, crit-widearch2, lbfix, lbtrim, reread, scratchfix2, stampfix, utfmemchr, wclassdesign) and widearch, widearch2, widearch3 | new, KEEP | not a fix |
| age list: cardsfix, cardsfix2 | REMOVE, KEEP | scratchfix's report in this worktree names them; they go back once it is pruned |

## Checks run

| check | result |
|---|---|
| `make test-remover` in the sandbox, empty home | rc 0: wtprune.test 85 passed, tmpdir.sh.test 26, scratchprune.test 47 cases with 169 of 169 faults caught |
| boxqueue.test, in the sandbox | 199 passed |
| the critics' drivers a1.py, a2.py, full.py, w1.sh (w8's case is its part 8) | each finding turned, but ADVERSARY-12 (F10, a sentence) and COORD-1 (F12, noted) |
| r320's old repros and the 30 rounds of four runs at once | closed as before; whole every time; 0 files overwritten; lock stuck 0 of 40 |
| kill drill | hold 23 and undo 20 kills: nothing lost. Purge 25 kills: only listed entries went |
| `make strict`, test-registry, test-codegen | rc 0 each |
| test-doc-lint, test-plan-lint, test-spec-history, test-claudemd-size, test-ci-shards, test-cloud-population, test-gentimeout | rc 0 each |

The three faults that lost their line are re-aimed. The first fault run also showed three checks that did nothing beside another
one; they were taken out. Not tested: a really full disk (the error is injected), mounts, macOS (without GNU tar `--force` refuses untracked files there).

## STATE AT HANDOFF

- Branch lane/scratchprune, main merged at the start (two conflicts: the owner table, emitted again, and the lane index).
- Rulings file: empty at every reading.
- Owed: the cloud run `test`, name scratchfix2, the last act of this lane. The weight of `test-remover` in the shard table (215 s) is an estimate until then.
- Known gap, as before: a purge killed after everything was deleted but before the run's own directory went; the next undo says "0 back" with exit 0.
- Next, the manager's: read the diff, run the repros, make both lists again, show the owner; after landing `--mark-root` from the main checkout.
