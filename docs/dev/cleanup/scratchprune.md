# scratchprune: scratch of finished work goes, and nothing else

D226. Folders under `/var/tmp/pcrec-<user>/scratch/` go when their WORK IS FINISHED. The 3-day age rule stays behind that.
Deleting too much must not be possible; keeping too much is always allowed, so any error, unknown or doubt is a KEEP.

## Use

| command | what it does |
|---|---|
| `scripts/scratchprune` | dry run: one KEEP or REMOVE line per folder with size and reason, totals, the exact next command. Changes nothing. About a minute. |
| `scripts/scratchprune --mark-root` | once per machine: writes the marker file. Without it nothing below acts, the age prune included. |
| `scripts/scratchprune --apply [--count N]` | moves the REMOVE folders to the holding area; also deletes what earlier runs have held for 24 h |
| `scripts/scratchprune --undo RUN` | puts a run's folders back. Then name the folder in `scratch_keep.txt`, or the next run takes it again. |
| `scripts/scratchprune --runs` | the runs held now |
| `scripts/scratchprune --purge [RUN]` | deletes what has been held 24 h. `--purge RUN --now` does not wait: for a full disk only. |
| `scripts/scratchprune --age 3 [--apply]` | the age rule by hand; `scripts/tmpdir.sh`'s prune runs it at every queue job start |

Space comes back at the purge, not at `--apply`. Exit: 0 done, 1 something listed stayed, 2 refused, 75 another run works.

## What is finished

The first rule that matches decides; the table is `RULES` in `scripts/scratchprune`.

1. Not a plain name, or not a folder: KEEP (the age rule handles loose files).
2. On the keep list `docs/dev/cleanup/scratch_keep.txt`: KEEP.
3. A process has it as cwd, runs a file in it, holds one open, or names it on its command line: KEEP.
4. A pending or running queue job says its name anywhere: KEEP.
5. Not finished: KEEP. Finished means:
   - `crit-<topic>`: a review `rN-<topic>` is on main, the index names it, and it was committed after the last change in the
     folder. `rN-<topic>-code` (`-design`, `-arch`, `-both`, `-pages`) counts when no folder `crit-<topic>-code` exists.
   - any other name: `lane/<name>` is merged into main with a commit of its own (a branch just made is "merged" too), or the
     branch is gone and `<name>_report.md` is on main. A lane whose `worktrees/<name>` still exists is not finished.
   - a child of `scratch/mgr/`: nothing in it changed for 3 days.
6. Something in it changed (ctime) in the last 120 minutes: KEEP.
7. It holds a socket, fifo or device, another owner's file, another file system, or a directory we may not read, write or
   enter: KEEP. Nothing is ever chmod-ed.
8. It holds a registered git worktree, or another repository's: KEEP.
9. It holds a repository of its own, unless every commit object in it is by a test's address (`TESTERS`): KEEP.
10. Files and directories that a file committed on main names by path (`scratch/<folder>/...`) stay in place, at the same path;
    the rest of the folder goes. A document that names only the folder does not keep it.

A git command that fails, a process list or a queue that cannot be read keeps EVERYTHING. The age rule is the same table with
"nothing changed for DAYS" as rule 5; it also covers the direct children of the temp root, never `ref` or a dot name.

## How it removes

- `scripts/saferemove.py` is the only code that removes. No `rm`, no shell, no recursive remove. One file at a time by
  `unlink`, relative to an open directory and through no link; a directory by `rmdir`, which fails unless it is empty.
- By list. The list (path, type, device, inode, size, times, links) is on the disk before anything moves. At `--apply` each
  folder is judged and scanned again; any difference keeps it whole. At the purge each entry is checked again just before it
  goes. What is new or changed stays, and so do the folders above it.
- Holding: a rename on the same disk into `<root>/.scratchprune/runs/RUN/held/`. Killed at any point, a run is finished by
  the next one or taken back by `--undo`. If the old place is taken again, the folder stays held and that is said.
- The root must be `/var/tmp/pcrec-<user>`: physical, ours, no link in it, no mount under it, no repository, with a marker file
  `.pcrec-scratch-root` that names it. A changed `PCREC_TMPDIR` is refused, except a marked test root under `scratch/`.
- Caps per run: 40 folders or 100 GB (the age rule 1000 entries or 100 GB). Above, `--count` must give the dry run's exact
  number. Both are UNMEASURED choices; on 2026-12-23 about 35 folders and 85 GB finished in a day.
- One run at a time (a lock). Every act is a line in `<root>/.scratchprune/audit.log`.

## Not covered

- A process whose `/proc` entry we may not read (another user's, or `systemd --user`) is not seen.
- A job or a command that builds a folder's name from parts is not seen; the 120 minutes and the undo are behind it.
- Between the last check of one file and its `unlink` there is no lock. In the holding area nobody else writes.
- The clock is trusted: a machine clock set days ahead makes everything look old. The files would still be held first.
- macOS has no `/proc`: everything is kept there.

`scripts/wtprune --dir NAME` uses the same remover on one named directory under `worktrees/`, at once and without a holding
area; its list stays in `worktrees/.wtprune.lists/`.
