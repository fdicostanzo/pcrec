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

Each has a planted fault that turns its case red, but for `mgr`, `..` and the link, which have only the case.

| refusal | case |
|---|---|
| not the caller's lane, `mgr`, `..`, not a worktree, `scratch/NAME` a link | lane_owner |
| a tracked file under the item (index alone, commit alone); untracked and not ignored | lane_tracked, lane_work |
| `keep:` lines, and one that cannot be read as meant (keeps EVERYTHING, and is an issue) | lane_leaves, lane_badkeep, lane_done |
| the lane is in use: a process at, below or naming its worktree or scratch folder; a job naming it | lane_places, lane_in_use |
| keep list, briefs, committed documents | lane_listed, lane_brief, lane_cited |
| a worktree, a repository, a fifo in it; a second look that fails | lane_contents, lane_doubt |
| over the cap; another file system; a second run (75); a killed run | lane_cap, lane_disk, lane_stages |
| the same protections a day later, at the deletion | lane_held |

`LANE_RULES` drops two rules of the old table, "finished" and "quiet for 120 minutes": the lane says it is done, and what
it leaves is minutes old. Moving and deleting are `saferemove.py`'s, unchanged.

## Review r441: finding, rule, case (lane laneclose2)

| finding | rule now | case |
|---|---|---|
| F1, F2 | ONE rule, `r_lane_use` over `places()`: a process, own parents aside, that stands at or below either place of the lane, or names either, keeps ALL the lane has, in both places (more than ruled; jobs already did so) | lane_places, lane_held |
| F3 | untracked and not ignored is a KEEP, whatever `dirty-ok` says | lane_work |
| F4 | every brief and lane file counts but those named `NAME_*`; also one that belongs to no standing worktree | lane_brief |
| F5 | the lane's own report protects by the path in its tree; `build` and `build/` alone do not count | lane_cited |
| F6 | a link keeps what it leads to; one path a line, `keep:` first, no `;`, ` -- ` or `keep:` in the reason (also a keep line swallowed by another field); lanecheck refuses keep lines in another file | lane_keeplink, lane_badkeep, lane_done |
| F7 | the keep list is asked for the lane's name | lane_listed |
| F8 | a `tree+` run records the worktree's `.git` file (inode, time); an undo into another one stays held and says so | lane_remade |
| F9 | over the cap the dry run keeps all, says "ask main", prints no `--count`, and passes | lane_cap |
| section 3 | a case and a fault for every one ruled; `lanecheck` in `scripts/Makefile`'s line | the lane_* cases |
| S1, F9 (grown), S2 | NOTED or DOC: in `docs/dev/cleanup/scratchprune.md` | none |

- F4 costs little: of 67 worktrees today, 6 are named in another lane's brief together with the word `build`.
- F5: a report that names `build/pcrec` keeps a `build/` over 100 MB. The median `build/` is 52 MB and passes anyway.
- No change in `saferemove.py`. For the old finished and aged runs no refusal is weaker: their brief rule skips the new
  entries that belong to no worktree, so it answers as before.

## Validation

- Premise at 90e323099: `scratchprune.test` green (183 faults), and the critic's F3 attack moved `newmod/src.c`.
- `scratchprune.test` now: 67 cases, 224 planted faults, all caught, 44 s (4 processes; it had 3).
- The critic's attacks (att.py, att3.py) run on the new code: F1 to F5, F6 links and second lines, F7 KEEP; F8 stays held; F6's
  other file is an issue; F9 prints no number. att2.py (time only) was not run again.
- The critic's faults (mut.py): of 35, 25 caught, 6 no longer apply (the code changed; planted anew), 4 not caught: one has
  its fault since (own parents named), three are NOTED (`--lane` with `--undo`, a stopped lane asked, a tool failure not said).
- `lanecheck`, `borrowtree`, `tmpdir.sh`, `wtprune` tests; `test-gentimeout`, `test-doc-lint`, `test-plan-lint`,
  `test-spec-history`, `test-claudemd-size`: all rc 0.

## Not covered

- Not tried on the Mac (no `/proc`: everything is kept). `--apply` has run in test roots only.
- A dot-named item (`.scratch/`) is kept as "not a plain name" and stays for good.
- A process outside the lane's places that names an item only relative to its own directory is not seen.
- A lane whose report has another name than `NAME_report.md`: only the long spelling protects.

## STATE AT HANDOFF

OWED: none
