# CRITIC adversary: scratchprune r320

## Read
D226, COMMON, saferemove.py, scratchprune, tmpdir.sh (both), wtprune, scratchprune.md, the Box class of the tests, whole. No denied text seen.
Suspicions taken from reading, each run below: purge does not look for life; undo after a cut purge says all is back; keep list read from the
tool's own checkout; os.rename overwrites; a full disk; tampered list paths; a repository of a copied tool.

## Findings
All ran in the box. Scripts: `R/adversary/vartmp/adv/{common,cases,more,crash,lock}.py`; run one with `R/adversary/go OUT SCRIPT ARGS`, output lands in
`R/adversary/OUT`. (Do not type a test folder's name such as `zqa` in the calling command line: the tool then keeps it, rightly.)
Nothing outside a root was lost by any untampered run. The losses below are of files INSIDE the scratch root.

### ADVERSARY-1 CONFIRMED, LOSS (final): the purge does not ask whether the held folder is in use
Repro: `go alive.out cases.py purge_alive`. A process enters the folder between the last /proc look and the rename (placed there by a hook), appends to `log`
and lives on, cwd in `held/0000.0`. A day later `--purge`: "4 entries deleted, 2 stay held", process still alive. Expected: the run stays whole.
Same for any user the look cannot see at hold time (a job that builds the name from parts, the doc's own "Not covered"): the doc says
"the undo is behind it", but at the purge the evidence is plain (cwd or open file under `held/`, a changed or new file) and is not read.
Likely: rare (the window is one list write per folder, longer for big trees), but it is exactly "running work", and final.
scratchprune:527 purge(). Smallest fix: before a unit is purged, keep it whole if `held()` shows a path under it, or if a dry pass over it finds
anything new or changed; say so.

### ADVERSARY-2 CONFIRMED, LOSS (final): an undo that was refused does not stop the clock
Repro: `go cases.out cases.py undo_taken_then_purged`. The old place exists again (a lane ran `mkdir -p`): undo rc 1, "STAYS HELD ... the place is taken".
The next plain `--apply` after 24 h: "purged ...: 6 entries deleted". The owner asked for it back and it is deleted.
Likely: plausible, a re-used lane name is what makes someone want the undo. scratchprune:546 undo(), :654.
Smallest fix: a failed undo leaves a `wanted` mark in the run; purge skips such a run unless `--purge RUN --now`.

### ADVERSARY-3 CONFIRMED, WRONG-REMOVE (held, undo works): the keep list is the one beside the tool, not main's
Repro: `cases.py old_keep_list`. main's committed list names zqa, the running copy's list is older: HELD. Shown for `--apply`; the age rule uses the same
`r_list`/`KEEPLIST` (read, not run). Queue jobs start the age prune from whatever checkout started them, so an older worktree or an uncommitted
line in main's checkout is not honoured. After an undo the doc tells the owner to rely on exactly this file.
Likely: yes once worktrees made before a keep line exist. scratchprune:27, :108.
Smallest fix: the union of the file beside the tool, `<repo>/docs/dev/cleanup/scratch_keep.txt`, and `git show refs/heads/main:` of it.

### ADVERSARY-4 CONFIRMED, UNDO: after a purge that was cut short, undo reports a gutted folder as back
Repro: `go gut.out crash.py purge` (SIGKILL before every mutating call). Kills 4 to 9: zqa comes back without 1 to all of its files, "back in place, 0 still
held", exit 0; then tidy() deletes the list, the only record of what is missing. Expected: rc 1 and the missing names, list kept.
Likely: rare (a purge killed, then an undo). The held 24 h were over, so the loss is allowed; the false "all back" is the defect.
scratchprune:546. Smallest fix: in undo compare the unit with its entries, print what is missing, keep the list, return 1.

### ADVERSARY-5 CONFIRMED, LOSS (final): `wtprune --dir` removes another repository's live worktree and a repository with unpushed commits
Repro: `go wt_dir.out more.py wt_dir`. zqx = a worktree of another repository with an uncommitted file, zqy = holds a repository whose only commit is by a
real address; both quiet for 10 h: "REMOVED zqx", "REMOVED zqy", no word about either. BASE has no such check either (read), and a person types the name.
scratchprune's rules 8 and 9 refuse both, and scan() already returns `pointers` and `repos`. saferemove.py:292 ignores them.
Likely: rare; pcrec-bench worktrees are the candidate. Smallest fix: refuse when `f.pointers` is not empty or `f.repos` has a repository no test made
(a D27 cell's stub `.git` must still pass); or hold it for a day, as D226's "for every clean-up tool" suggests.

### ADVERSARY-6 CONFIRMED, LOSS (final): a move can overwrite a file made after the check
Repro without a hook in the tool: `go nat10.out more.py natural_overwrite 10`: 400 file units undone while another process creates files with O_EXCL: 142
made, 3 overwritten and lost, not reported. Forced: `cases.py undo_overwrites`. Units are plain files when a cited path splits a folder, and in the age rule.
saferemove.py:224-228: `there()` then `os.rename`, which replaces a file; the way back at :228 has no check at all.
Likely: very rare. The doc's "no lock" entry speaks of the unlink only. Smallest fix: `renameat2(RENAME_NOREPLACE)` through ctypes, or for a file `os.link` then `unlink`.

### ADVERSARY-7 CONFIRMED, WRONG-REMOVE (held): a copy of scripts/ in another repository acts on the real root
Repro: `go foreign_repo.out more.py foreign_repo` (fake real root, PCREC_TMPDIR unset). The own repository keeps a cited file ("only what committed documents
name is left"); the copy in a foreign repository that has a `worktrees/.boxqueue/pending` of its own moves it ("nothing changed for 3 days").
Its citations, queue, worktrees and keep list are all that repository's. `-C` is refused for the real root, this is the same thing by location.
Likely: rare, a second clone with a queue (without one everything is kept). scratchprune:620. Smallest fix: `--mark-root` writes the repository's path into
the marker, and the real root refuses any other.

### ADVERSARY-8 CONFIRMED, WRONG-REMOVE (held): PCREC_BOXQUEUE_DIR blinds the queue rule
Repro: `cases.py other_queue`: own queue "a queued or running job names it"; with the variable at another, empty queue: HELD.
Likely: low; boxqueue itself skips the prune when the variable is set, so only a hand run in such a shell. scratchprune:142; wtprune:168 has the same line.
Smallest fix: read the variable's queue AND the repository's.

### ADVERSARY-9 CONFIRMED, UNDO: one unreadable list stops the undo of every later folder
Repro: `go stuck_other_kid.out more.py stuck_other_kid`: three folders, the first list cut to 60 bytes: "0 back in place, 1 still held", none of three back,
and the count is wrong. The two sound ones stay until the list is mended by hand; the purge stops at the same place, so nothing is lost.
Likely: rare. scratchprune:504-507 each_unit(). Smallest fix: catch per list, go on, count the bad one.

### ADVERSARY-10 CONFIRMED with an INJECTED error, UNDO/MAINTENANCE: a full disk
Repro: `go enospc.out more.py enospc_audit` (only the audit line raises ENOSPC; no small file system could be mounted in the box). Hold: traceback, folders
in place. Undo: both folders ARE back, but it says "STAYS HELD" for each and "0 back, 3 still held". Purge `--now`, the documented way out of a full disk:
traceback before the first unlink, nothing freed. Real only when the log line needs a new block. scratchprune:430, :530, :556.
Smallest fix: in purge and undo a failed audit line is a warning, not an end.

### ADVERSARY-11 CONFIRMED, MAINTENANCE: killed at the end of its scan, the tool leaves workers that hold the lock for good
Repro: `go lock.out lock.py`: SIGKILL inside `_terminate_pool` (step 13 of 8 to 23): 3 s later the next run answers 75; an earlier such orphan set was still
waiting after 220 s. Undo is then refused as "another run is working". 40 kills at random times (`more.py kill_times`): 0 stuck, so a small window.
Cause: the workers inherit the locked descriptor. scratchprune:412, :599. Smallest fix: close the lock in the pool's initializer.

### ADVERSARY-12 CONFIRMED, LOSS (final) but only by a TAMPERED list: `..` in a list path leaves the holding area
Repro: `cases.py tampered_dotdot`: entries `zqa/../..` with true inodes: the purge deleted `precious/f`, outside the test root.
remove() opens components without descend()'s check (saferemove.py:245, :263). Likely: no, it needs a hand-made list. Cheap to close:
ListFile.read refuses a path with an empty, `.` or `..` component, and an entry not under a unit (by reading, each_unit():511 would loop for ever on that).

### ADVERSARY-13 CONFIRMED, DOC: "the files would still be held first" is not true of a clock that jumps while a run is held
Repro: `cases.py clock_jump`: applied, then seconds later with the clock 25 h ahead `--apply` purges the run. No undo is left. Likely: very rare.
Smallest fix: say it in "Not covered".

### ADVERSARY-14 SUSPECTED, WRONG-REMOVE: a process in its own mount namespace shows its own paths
Seen: a `kit/box` process whose directory is really `R/adversary/vartmp/adv` reads from outside as cwd `/var/tmp/adv` (`R/adversary/nscwd.out`), so rule 3 misses it;
only bwrap's command line keeps the folder, and not if it was started with a relative `--bind .`. Not run against the tool: the box allows no nested namespace.
Confirm: such a process in a test root, then `--apply`. Likely: low. Fix: one line in "Not covered", or keep all when a process of ours has another mnt namespace.

## PROBED-AND-HELD
- SIGKILL before every mutating call of hold (26 points) and undo (15) (`go crash2.out crash.py hold undo`), two folders, one split by a citation: every state came back identical by `--undo`,
  the unmerged neighbour and `precious` untouched. Purge (25 points): only listed entries went.
- 30 rounds of two `--apply`, a `--purge` and an `--age` started together: 87 answers 75, 33 done, the tree whole after each round.
- Folder swapped for a link or for the precious tree, scratch/ swapped for a link, held file and held directory swapped for links into precious: nothing
  outside was moved or removed (4 of 4).
- Lists swapped, cut, missing: no wrong delete, no wrong undo place (3 of 3); see 9 for what stops.
- Names: newline, non-UTF-8, 255 bytes, `-rf`, `*`, backslash, a path near 4000 bytes: apply, undo identical, purge to zero.
- BASE's tmpdir.sh prune, with its judge forced to "expired" for all: does not reach `.scratchprune`; the undo after it is identical.
- By reading only: PCREC_TMPDIR empty, relative, linked or elsewhere is refused; GIT_* is stripped; HOME is not used; a hold's 24 h starts at the last
  change of the run's directory, a list or held/, so nothing old counts as held long.
- NOT TESTED: mounts and bind mounts (no nested namespace in the box), a really full disk, a fake `git` first in PATH, macOS.

## End
CRITIC COMPLETE
