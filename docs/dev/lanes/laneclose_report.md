# laneclose: a lane's own cleanup inside lanecheck (D256)

## What a lane now sees and types

`scripts/lanecheck` also looks at what the lane leaves: the ignored and untracked items of its worktree and the items of
`scratch/<lane>/`. An item over the floor that it would move is an issue. Real output from this worktree (a 150 MB file
made in `scratch/laneclose/demo/` for the purpose, removed afterwards; lanecheck took 10 s):

    5. you leave this behind: scratch/laneclose/demo 0.1 GB
    6. put them away (undo within the day): <worktree>/scripts/scratchprune --lane laneclose --apply ; to leave one,
       add `keep: PATH -- why` to <worktree>/docs/dev/lanes/laneclose_deliver.txt

The same command without `--apply` is the dry run:

    REMOVE  scratch/laneclose/demo          0.1 GB  its own, at its end
    scratchprune: lane laneclose: 1 to put away, 0.1 GB; 0 kept; 13 items under 100.0 MB pass
    dry run, nothing changed. Next: <worktree>/scripts/scratchprune --lane laneclose --apply

`--apply` makes two holding runs (`lane+<lane>-...` for scratch, `tree+<lane>-...` for the worktree), each undone by
`scratchprune --undo RUN`. A lane deletes nothing; the plain `--apply` / `--purge` deletes after 24 h.

What the TOOL keeps is printed as `note: KEEP ...` and is no issue, and neither is a dry run that fails, so a lane can
always end (with its owed job queued, everything is kept and it passes). A stopped lane is not asked.

## The floor: 100 MB per item

Measured 2026-12-31: of 628 worktree items (76 worktrees) 12 are over it with 89% of 35 GB; of 9741 items at the top of the
lanes' scratch folders 256, with 92% of 249 GB. The median `build/` is 52 MB and passes. Not covered by a per-item floor:
the small items, about 19 GB of the scratch.

## Refusals and the case that holds each (`scripts/tests/scratchprune_cases.py`)

| refusal | case |
|---|---|
| not the caller's lane (cwd or tool copy not in `worktrees/NAME`), `mgr`, `..`, not a worktree, `scratch/NAME` a link | lane_owner |
| a tracked file under the item (index or HEAD), asked even if git lists the item | lane_tracked, lane_leaves |
| `keep:` line, its reason printed | lane_leaves, lane_done |
| a `keep:` line with no reason, no such path, or outside the two places: keeps EVERYTHING, and is an issue | lane_badkeep, lane_done |
| open or cwd inside it; a command line naming its path; a process standing at the worktree or folder root | lane_in_use |
| a queued or running job naming the lane | lane_in_use, lane_done |
| named by a committed document, on main or the lane's own unmerged branch | lane_cited |
| another file system (refused, never copied), a second run at once (75), a killed run half way (`--undo`) | lane_stages |
| name with a space or newline | lane_leaves (kept, "not a plain name") |
| symlink inside or as an item: the link moves, never its target | lane_leaves |

The rest is the existing table's: keep list, a git worktree or a repository no test made inside, sockets and other owners.
`LANE_RULES` drops two rules of the old table, "finished" and "quiet for 120 minutes": the lane says it is done, and what
it leaves is minutes old. Moving and deleting are `saferemove.py`'s, unchanged.

## Validation

- `scratchprune.test`: 55 cases and 183 planted faults, all caught, 52 s. Red among them: the ownership check, the
  tracked-file check, keeps, process, queue, citation, other disk, purge of lane runs, empty reason.
- Nine old planted faults were re-aimed, because their text now occurs twice or changed; each is caught again.
- `lanecheck.test`, `borrowtree.test`, `tmpdir.sh.test`, `wtprune.test`, `test-gentimeout`, `test-doc-lint`,
  `test-plan-lint`, `test-spec-history`, `test-claudemd-size`: all rc 0.

## Not covered

- Not tried on the Mac. There is no `/proc` there, so the tool keeps everything and lanecheck passes with notes.
- `--apply` has not been run on the real root or a real worktree (test roots only).
- A dot-named item (`.scratch/`) is kept as "not a plain name" and stays for good.
- A process that names an item only by a relative path, from outside it, is not seen.
- Another lane's brief keeps an item only if it names both this lane and the item's last name.
- Old worktrees run their own lanecheck, without this.

## STATE AT HANDOFF

OWED: none
