# CRITIC adversary: scratchfix r323

## Read
Read whole: saferemove.py, scratchprune, tmpdir.sh, wtprune, mk_d27_cell.sh, scratchprune.md, r320 with its Rulings, the test's Box class. No denied text seen.
To try (from reading, not yet run): the age rule on scratch/mgr whole against kept notes in it; the purge against a keep-list name added while held; the purge unit by unit of one folder;
a new top-level file during a worktree removal; a kill between an undo's move and its `missing` note; a full disk at that note; `wtprune --apply --dir X` and the other worktrees; `.wtprune.keep` against --dir.

## Findings

(raw notes first, ranked entries below; driver a1.py, output seen 20:1x)
- mgr taken whole by the age rule with a kept note in it: CONFIRMED. keep-list name added while held, purged a day later: CONFIRMED. `scratch/foo`, `foo/` on the keep list protect nothing: CONFIRMED.
- purge unit by unit of one folder in use: CONFIRMED. undo killed after its rename, second undo says all well: CONFIRMED.

- (raw, w1.sh, output R/adversary/w1.out) `wtprune --apply --dir junk` also removed the unnamed worktree `bystander`, build/ included: CONFIRMED. `--dir pinned` ignores .wtprune.keep: CONFIRMED.
  A new top-level file: the .git file goes though the text says git still knows the tree: CONFIRMED. --force goes on when the evidence cannot be written, and says "saved": CONFIRMED. Full disk (injected): undo drops the list: CONFIRMED.

Ranked entries. Drivers in R/adversary/vartmp: `R/kit/box adversary python3 -I a1.py CASE`, `... bash w1.sh`, `... python3 -I full.py`. Every CONFIRMED was run on SUBJECT.
Nothing outside root or worktrees/ was ever removed. "Before" = already in 9d8ffb99f or older; "new" = the fixes brought it.

### ADVERSARY-1 CONFIRMED, WRONG-REMOVE and then LOSS (final, unattended): the age rule takes `scratch/mgr` WHOLE, the kept notes in it included
`a1.py mgr_kept_by_age`: `mgr/zqkeep` is on the keep list. The plain run keeps it. `--age 3 --apply` after 80 quiet hours: "HELD scratch/mgr", mgr/ gone; the next age run a day later (what a queue
job starts, quiet) deletes it: no output, nothing held. Expected: a name on the keep list stays "by either rule" (scratch_keep.txt's header). r_list asks only the name `mgr`.
This undoes F10: the ten notes that are nowhere on main are protected by the plain run only.
Likely: needs mgr/ quiet for 3 days (a pause over the holidays) and no process, job or live lane's brief with the word `mgr`. Today 2 briefs have it, and the real age run of now keeps mgr only as "a process names it".
scratchprune:416-418. Before (the keep list for mgr's children is new, so is the promise). Smallest fix: in the age rule walk mgr's children one by one too (as :419 does), or never yield `scratch/mgr`; same for any folder with a kept name inside.

### ADVERSARY-2 CONFIRMED, LOSS (final): the purge does not look at the keep list, nor at what main cites since
`a1.py keep_added_while_held`: zqa is held; then zqa is put on the keep list (tool's copy and main) and a committed document names `scratch/zqa/g`. Next `--apply` after 24 h: "5 entries deleted, 0 stay held".
Expected: a name on the keep list stays. The owner who misses a folder does the natural thing, adds the name, and does not know that an undo must come first; a report landing the day after cites a file the same way.
Likely: plausible, it is what the page tells him to edit. scratchprune:590 purge(). Before.
Smallest fix: in purge(), a unit whose folder name (or mgr child) is on `World.keep` stays held, and so does one with a path in `cited`; say "on the keep list: undo it". `--now` may override.

### ADVERSARY-3 CONFIRMED, LOSS (ignored files only, final) : `wtprune --apply --dir NAME` also removes every other removable worktree
`w1.sh` part 1: one worktree `bystander` (merged, clean, quiet, with an ignored build/result) and a directory `junk`. `wtprune --apply --dir junk` prints REMOVED bystander, then REMOVED junk.
Expected: only what was named. The usage says "--dir NAME: remove the non-git dir worktrees/NAME". No NAME given = the bulk run, and --dir does not count as one.
Each bystander passed all gates, so commits are safe, but its ignored output goes at once and without an undo, unasked: exactly "accidentally deleting too much". The dry run does show it.
Likely: yes, with every hand-typed --dir without a worktree name. wtprune:268. Before (the tool's own test types this form at wtprune.test:106 and does not look at the others).
Smallest fix: when dirs are given and names are not, skip the worktree loop's removals.

### ADVERSARY-4 CONFIRMED, LOSS (final): one held folder is purged piece by piece while a process works in it
`a1.py unitwise_purge`: a cited file splits zqa into the units `data` and `run`. A live process has its cwd in the held `run`: "STAYS zqa/run: in use by a process", and `zqa/data` is deleted.
The page: "A held folder with anything new, changed or missing in it, or in use by a process, stays whole" (scratchprune.md:59). F4's ruling was WHOLE too. Same for a changed file in one unit.
`missing` does not keep anything either: compare()'s first list is dropped in purge() (needed to finish a cut purge, so the word on the page is wrong).
Likely: rare per folder, but split folders are common: 24 of the 222 REMOVE rows of dry_now.txt. scratchprune:590-620. New (F4's fix is per unit).
Smallest fix: run compare() and held() for all units of a list first, purge the list's units only when all pass. Page: drop "or missing".

### ADVERSARY-5 CONFIRMED, LOSS (final): `wtprune --force` removes modified files although their copy could not be written, and says it was saved
`w1.sh` part 5: `.wtprune.force/` not writable. "Permission denied" twice, then "saved to worktrees/.wtprune.force/fnosave-...diff", then REMOVED; no such file exists. The same for any error of that write or of `git diff`.
Part 4: a modified BINARY file is "saved" as "Binary files a/bin and b/bin differ", its content is gone. (Untracked files: names only, as the header says.)
Likely: low (a full disk is the real case, not run: no small file system fits in the box). wtprune:310-317. Before, but this is now the last step before our own remover.
Smallest fix: check the status of the block and of `mkdir`; on failure FAILED and no --dirty call; `git diff --binary HEAD`.

### ADVERSARY-6 CONFIRMED, WRONG-REMOVE: a keep-list line in any spelling but the plain name protects nothing, silently
`a1.py keep_spellings`: `scratch/zqs0`, `zqs1/`, `zqs2/g`, `zqs3:`, `zqs*`, `./zqs5`, a name in backticks, `zqs7,`: all eight REMOVE, no word. The tool itself prints the path as `scratch/zqa` in its HELD line, so that is what gets pasted.
Likely: yes, this file is edited by hand and in haste. scratchprune:127 keep. Before.
Smallest fix: a line whose first word is not a plain name (after dropping a leading `scratch/`, `mgr/` or `./` and a trailing `/`) raises: everything is kept and the line is named. That is already the tool's rule for doubt.

### ADVERSARY-7 CONFIRMED, FALSE-WORD: a new file at the TOP of a worktree while it goes: the .git file goes too, and the text says it did not
`w1.sh` part 3: another process writes `top/late.log` during the removal. Output: "stays: 'top': not empty ... git still knows it as a worktree: `git -C worktrees/top checkout -- .` brings its tracked files back".
In truth only late.log is left, `.git` is gone, and the printed command runs in the MAIN checkout (`rev-parse --show-toplevel` = the repository); there it found no path and did nothing. late.log itself stays.
The same promise is in wtprune's header. The test (wt_tree, zqhalf) puts its new file in build/, where it works.
Likely: rare (a log written at the top of a tree quiet for 2 h). No commit is lost. saferemove.py:292, :441. New.
Smallest fix: before unlinking `last`, list the top: anything there but `.git` = Refused('stays with the rest').

### ADVERSARY-8 CONFIRMED, FALSE-WORD: an undo cut short forgets what a purge had taken
`a1.py undo_kill_before_missing`: a purge killed after two files, then `--undo` killed right after its rename. The second `--undo`: "0 back in place, 0 still held", exit 0, and the lists are deleted; zqa has 1 of its 3 files. Expected as in F5: names, exit 1, lists kept.
Cause: when the folder is already in place only its inode is compared (scratchprune:667), or `back` is noted before `missing` (:661, then :676).
Likely: two kills in a row, very rare; the loss itself was allowed. New. Smallest fix: note the `missing` lines before the rename.

### ADVERSARY-9 CONFIRMED with an INJECTED error, FALSE-WORD: on a full disk an undo drops the list of what is missing and points to it
`full.py`: `wanted` can be made but not written (ENOSPC). After a cut purge: "2 entries are missing; their names: .../wanted", and the run with that file and its lists is gone.
tidy() asks the FILE for `missing`, not the undo. A full disk is the case `--purge RUN --now` is for, so purge, kill and undo there is thinkable but rare. scratchprune:580. New.
Smallest fix: undo() calls tidy() only when it found nothing missing.

### ADVERSARY-10 CONFIRMED, LOSS (a commit left dangling): wtprune judges HEAD from a list read at the start
`w8.sh`: two detached worktrees; while the first big one goes, the second gets a commit of older edits (no file in the tree is touched, so gates 4 and 5 pass). It is removed as merged; `git fsck`: "dangling commit", its reflog went with the record.
Likely: low: only a detached HEAD, and lanes work on branches, whose commits stay. The window is the whole bulk run. wtprune:283 (wt_head read once). Before. record_of() is the place that "asks again".
Smallest fix: pass the judged head; record_of() refuses when `rev-parse HEAD` differs.

### ADVERSARY-11 CONFIRMED, LOSS (final): `wtprune --dir` ignores worktrees/.wtprune.keep
`w1.sh` part 2: `pinned` is in .wtprune.keep; `--apply --dir pinned`: REMOVED. The header lists the gates for --dir as 5, 6, 7, 9, so it is written down, but the file is our keep list and there is no holding area here.
Likely: low, the name is typed by hand. wtprune:342. Before. Smallest fix: the same `pinned` test in the --dir loop.

### ADVERSARY-12 CONFIRMED (dry), WRONG-REMOVE (held): a folder that another, kept folder links to is taken
`a1.py symlink_user`: a live worktree has a link to scratch/zqa: REMOVE. On the real list: `crit-attemptledger` (KEEP) has 4 links into `attemptledger` (REMOVE).
Likely: seen in the real list; the kept folder is then left with dead links, and nothing says why. Undo helps for a day. Before; not in "Not covered".
Smallest fix: one line in "Not covered"; or scan() reports link targets under the root and a kept folder's targets are kept.

### ADVERSARY-13 CONFIRMED, MAINTENANCE: a hand-edited list stops the undo of the other folders with a traceback
`a1.py bad_list_stops_undo`: a list with a unit and no row for it: IndexError at scratchprune:657/667 (`entries[0]`), nothing of the run comes back. Nothing is lost. F5's third point ("go on per list") does not cover it.
Smallest fix: ListFile.read refuses a list without a row for each unit.

### ADVERSARY-14 DOC: `wtprune --dir` removes a worktree whose repository cannot be reached at that moment
`w1.sh` part 7: another repository's worktree with an uncommitted file; its repository was renamed: REMOVED. The page says so ("unless its target is gone") for the held rule 9; wtprune has no hold. A repository in a moved place or made inside a sandbox reads as gone.
Likely: low. saferemove.py:363 pointer(). Smallest fix: for wtprune's two acts a pointer with a missing target is a refusal too.

## PROBED-AND-HELD

- (b) The r320 repros of ADVERSARY 1, 2, 3, 5, 6, 7, 8, 9, 11, 12 and the four list damages, run again on SUBJECT (R/adversary/old.out): each old case is closed. F4: a process that slipped in keeps the unit. F5: a refused undo survives the next `--apply`.
  F6: main's copy counts, for both rules. F7: both refused. F9: 0 of 22 files overwritten in two natural runs; `..` refused. Of F4 and F5 there remain ADVERSARY-4, 8, 9, 13.
- SIGKILL before every mutating call (R/adversary/crash.out): hold 23 points, undo 20: every state identical after `--undo`. Purge 25: only listed entries went; the undo then exits 1 with names at 19 points (exit 0 at 1, when all was deleted and only `forget` was cut).
- 30 rounds of two `--apply`, a `--purge` and an `--age` at once: whole each time. 40 random kills: the lock is never left behind.
- Two `wtprune --apply NAME` on the same worktree at once: nothing else touched, both say REMOVED.
- Folder, scratch/ or held file swapped for a link or another tree: refused, `precious` identical in every case. Strange and long names: hold, undo, purge whole.
- git's record: with other worktrees missing on disk no record but ours is ever dropped (w1.sh parts 4 to 6), and it is said.
- The tool's own cases for the changed parts, 18 of 18 pass.
- NOT run: a really full disk (no nested mount in the box; ENOSPC injected), mounts under the root, a false `git`, macOS.

## End

CRITIC COMPLETE
