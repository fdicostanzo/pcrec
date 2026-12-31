# scratchprune: scratch of finished work goes, and nothing else

D226. Folders under `/var/tmp/pcrec-<user>/scratch/` go when their WORK IS FINISHED. The 3-day age rule stays behind that.
Deleting too much must not be possible; keeping too much is always allowed, so any error, unknown or doubt is a KEEP.

## Use

| command | what it does |
|---|---|
| `scripts/scratchprune` | dry run: one KEEP or REMOVE line per folder with size and reason, totals, the exact next command. Changes nothing. One to two minutes. |
| `scripts/scratchprune --mark-root` | once per machine, from the repository whose facts are to decide: writes the marker file, which names root and repository. Without it nothing below acts, the age prune included. |
| `scripts/scratchprune --apply [--count N]` | moves the REMOVE folders to the holding area; also deletes what earlier runs of the same kind (finished or age) have held for 24 h |
| `scripts/scratchprune --undo RUN` | puts a run's folders back, and marks the run as wanted: no later run deletes what could not go back. Then name the folder in `scratch_keep.txt`, or the next run takes it again. |
| `scripts/scratchprune --runs` | the runs held now |
| `scripts/scratchprune --purge [RUN]` | deletes what has been held 24 h. `--purge RUN --now` does not wait: for a full disk only. |
| `scripts/scratchprune --lane NAME [--apply]` | a lane at its end: its own worktree and scratch items over 100 MB, "A lane at its end" below |
| `scripts/scratchprune --age 3 [--apply]` | the age rule by hand; `scripts/tmpdir.sh`'s prune runs it at every queue job start |

Space comes back at the purge, not at `--apply`. Exit: 0 done, 1 something listed stayed, 2 refused, 75 another run works.

## What is finished

The first rule that matches decides; the table is `RULES` in `scripts/scratchprune`.

1. Not a plain name, or not a folder: KEEP (the age rule handles loose files).
2. On the keep list `docs/dev/cleanup/scratch_keep.txt`: KEEP. Three copies count, a name on any of them stays: the one beside
   the running tool, the main checkout's, and main's. `./`, `scratch/`, `mgr/` in front and `/` behind do not matter. A line that
   does not start with a plain name keeps EVERYTHING and is printed.
3. A process has it as cwd, runs a file in it, holds one open, or names it on its command line: KEEP.
4. A pending or running queue job says its name anywhere: KEEP. Both queues are read, `worktrees/.boxqueue` and
   `PCREC_BOXQUEUE_DIR`'s.
5. Not finished: KEEP. Finished means:
   - `crit-<topic>`: a review `rN-<topic>` of exactly that topic is on main, the index names it, it was first committed after
     the last change in the folder, and the lane it reviewed is finished too: no `worktrees/<topic>`, no unmerged
     `lane/<topic>`, the same for the topic without `-code`, `-design`, `-arch`, `-both`, `-pages`, and for
     every `lane/<name>` in the review's lines with the word "subject" and the two after each. A review `rN-foo-code` does not
     finish the folder `crit-foo`.
   - any other name: `lane/<name>` is merged into main with a commit of its own (a branch just made is "merged" too), or
     `<name>_report.md` is on main and no unmerged branch has the name. Nothing in the folder changed after that merge or
     report (else the name is in use again), and `worktrees/<name>` is gone.
   - a child of `scratch/mgr/`: nothing in it changed for 3 days.
6. The brief or a lane file of a lane whose worktree still stands says its name: KEEP.
7. Something in it changed (ctime) in the last 120 minutes: KEEP.
8. It holds a socket, fifo or device, another owner's file, another file system, or a directory we may not read, write or
   enter: KEEP. Nothing is ever chmod-ed.
9. It holds a registered git worktree, or another repository's: KEEP.
10. It holds a repository of its own, unless every commit object in it is by a test's address (`TESTERS`): KEEP.
11. Files and directories that a file committed on main names by path (`scratch/<folder>/...`) stay in place, at the same path;
    the rest of the folder goes. A name counts with a variable, brace, wildcard or `%s` in it (all it can match stays). A
    document that names only the folder does not keep it, but a file name on that line or the two after it is looked up in
    the folder and stays.

A git command that fails, a process list or a queue that cannot be read keeps EVERYTHING. The age rule is the same table with
"nothing changed for DAYS" as rule 5; it also covers the direct children of the temp root, never `ref`, a dot name or
`scratch/mgr`, whose children only the plain run takes, one by one.

## Which protection is asked when

One function, `judge()` over the table `RULES`, answers at every stage of `scratchprune`: for the list (dry run or `--apply`),
again just before each folder moves, and again just before it is deleted a day later. So a name put on the keep list, a document
that names a file, a brief, a job, a process or a worktree that came while the folder was held keeps ALL of it held; the line says
why and how to undo. `--now` skips the 24 hours and the mark of an undo, no protection. The age rule (`--age`) is the same three stages.

| protection | list | before the move | before the deletion | `wtprune NAME` | `wtprune --dir NAME` |
|---|---|---|---|---|---|
| on the keep list | yes | yes | yes | yes, `.wtprune.keep` | yes, `.wtprune.keep` |
| in use, or named by a process | yes | yes, read again | yes, read again, at the old and the held place | yes | yes |
| named by a queued job | yes | yes, read again | yes, read again | yes | yes |
| work finished (or old enough) | yes | yes | yes, by the times on the written list | merged and clean, git asked again just before | no, the name is typed |
| named by a standing lane's brief or files | yes | yes | yes | no | no |
| quiet (120 minutes) | yes | yes | yes, by the times on the list | yes | yes |
| a file we cannot handle, another's file | yes | yes | yes | yes | yes |
| a git worktree in it | yes | yes | yes | yes; also one whose repository is not to be found | the same |
| a repository that no test made | yes | yes | yes | yes | yes |
| named by a document on main | yes: what is named stays, the rest goes | yes, the same | yes: one named file keeps ALL of the folder | no | no |
| nothing new or changed since the last look | - | yes, whole folder | yes, whole folder | each file; HEAD | each file |
| an undo was asked for | - | - | yes (not with `--now`) | no undo | no undo |

An undo deletes nothing, so it asks only that the old place is free. A folder that goes in parts (rule 11) is judged as one: one
part kept keeps all parts.

## A lane at its end (`--lane NAME`, D256)

`scripts/lanecheck` runs the dry run and makes each item that would move an ISSUE, so the lane is not done until it has run the
printed `--apply` or written `keep: PATH -- why` (may repeat) in its deliver file. What the TOOL keeps is shown and is no
issue, so a lane can always end; so is a dry run that fails.

- Items: in `worktrees/NAME`, what `git ls-files -o --directory` lists (ignored and untracked; never the deliver or rulings
  file); in `scratch/NAME`, its direct children. Only items of 100 MB or more; smaller ones pass unnamed (a small `build/`
  stays for the manager). Measured 2026-12-31: 12 of 628 worktree items and 256 of 9741 scratch items are that large, with
  89% and 92% of the bytes.
- Ownership: it acts only for a caller whose current directory is in `worktrees/NAME`, or who runs that worktree's copy.
- Rules 5 and 7 (finished, quiet) are not asked: the lane says it is done. The rest of the table above holds (`LANE_RULES`),
  the keep list for the lane's name too. A KEEP besides:
  - the LANE is in use: a process (the tool's own parents and whoever reads its output through a pipe aside) stands at or below its worktree or `scratch/NAME`, or names
    either on its command line, or a queued or running job says the lane's name. That keeps ALL of the lane's items.
  - it may be work: a tracked file under the item (index or HEAD), or a file that is untracked and NOT ignored, whatever
    `dirty-ok:` says. Commit it, ignore it or remove it.
  - a `keep:` line, for a link also what it leads to. One path a line, `keep:` first, no `;` in the reason. A line that cannot be read as
    meant keeps everything. So does, while the worktree stands, a line whose path went away later: its held runs are not deleted either.
  - a brief (its lane may have no worktree yet) or another lane's file that says the lane's name and the item's. The files
    that begin `NAME_` do not count.
  - a committed document (main or the lane's own branch) names it as `worktrees/NAME/..` or `scratch/NAME/..`; the lane's own
    report also as the path in its tree, except `build` or `build/` alone.
- Over the cap (below) the dry run keeps everything, says to ask main, and the lane passes; `--count` is main's to give.
- Two holding runs, `lane+NAME-...` (scratch) and `tree+NAME-...` (worktree), each with `--undo RUN`. A lane deletes
  nothing: the plain `--apply` or `--purge` deletes them after 24 h. An undo into a worktree that is gone, or was made again since, stays held.
- The holding area is under the temp root: a worktree on another file system is refused, nothing is ever copied.

## How it removes

- `scripts/saferemove.py` is the only code that removes. No `rm`, no shell, no recursive remove. One file at a time by
  `unlink`, relative to an open directory and through no link; a directory by `rmdir`, which fails unless it is empty.
- By list. The list (path, type, device, inode, size, times, links) is on the disk before anything moves. At `--apply` each
  folder is judged and scanned again; any difference keeps it whole. At the purge each entry is checked again just before it
  goes. A held folder with anything new or changed in it stays whole. Something missing in it does not keep the rest: a purge that was
  cut short is finished by the next one.
- Holding: a rename on the same disk into `<root>/.scratchprune/runs/RUN/held/`. Killed at any point, a run is finished by
  the next one or taken back by `--undo`. No rename replaces anything: if the old place is taken again, the folder stays held
  and that is said. An undo names each entry that is on the list and no longer there, and then exits 1; so does every later undo of that run,
  which keeps its lists. Of a folder that
  goes in parts (rule 11), the parts not yet moved at a kill are simply still in place.
- The root must be `/var/tmp/pcrec-<user>`: physical, ours, no link in it, no mount under it, no repository, with a marker file
  `.pcrec-scratch-root` that names it and the repository. From any other repository an act is refused. A changed `PCREC_TMPDIR` is refused, except a marked test root under `scratch/`.
- Caps per run: 40 folders or 100 GB (the age rule 1000 entries or 100 GB). Above, `--count` must give the dry run's exact
  number; what is due is purged first all the same. Both are UNMEASURED choices; on 2026-12-23 about 35 folders and 85 GB finished in a day.
- One run at a time (a lock). Every act is a line in `<root>/.scratchprune/audit.log`. A move needs its line first; on
  a full disk a purge and an undo go on without one.

## Not covered

- A process whose `/proc` entry we may not read (another user's, or `systemd --user`) is not seen.
- A process in a mount namespace of its own (a sandbox) shows other paths: only a name on its command line is seen.
- A library mapped from a folder by a process that no longer holds the file open is not seen.
- A job or a command that builds a folder's name from parts is not seen; the 120 minutes and the undo are behind it. The
  same for a document that splits a path over a variable set elsewhere, or names a file more than two lines from its folder.
- A round's fixes in a lane of another name than the lane it reviewed do not keep `crit-<topic>`, unless that lane's brief
  or files name the folder (rule 6).
- A folder to which a kept folder or a worktree holds links is not kept by them (`crit-attemptledger` links into
  `attemptledger`, which is on the keep list for that).
- Between the last check of one file and its `unlink` there is no lock. In the holding area nobody else writes.
- The clock is trusted: a machine clock set days ahead makes everything look old. The files would still be held first; a jump while
  they are held ends the 24 hours early.
- `--lane`: a process outside the lane's two places that names an item only relative to its own directory is not seen. An item
  that grew over the floor after the dry run is moved too. While the worktree of a held lane run is broken (git cannot read
  it), the plain run keeps everything.
- macOS has no `/proc`: everything is kept there.

## The same remover in wtprune

`scripts/wtprune` removes worktrees, and with `--dir NAME` one named directory under `worktrees/`, through the same code: at
once, WITHOUT a holding area and without an undo. Its own gates decide; the list stays in `worktrees/.wtprune.lists/`. What
it refuses and what a half-way refusal leaves behind: the script's header. `--dir` acts on the named directory only. `--force`
removes nothing before a complete copy of the changes, untracked files included, is written and read back.

## The same remover in borrowtree

`scripts/borrowtree` (D230) lends a copy of the source for one command and removes it when the command ends: at once, WITHOUT a
holding area and without an undo, because it removes only the directory that this run made and has held open since. One
exception: `--return LANE WORD` removes a copy that an EARLIER run made and was told to keep (D230 (3)). It is known by its record,
and the directory must have the record's device, inode and random mark (an extended attribute, `user.borrowtree`); else nothing goes.
Every process it starts gets one new environment (`child_env()`): a short list of names passes, everything else stays out,
so that no build and no git in a copy writes into a repository or another build. `--help` says what keeps a copy. It asks this tool's process list and root check. Its records are in
`scratch/LANE/.borrowtree/`; a copy that stayed, and one of a killed run, goes with the lane's folder by the rules above.
