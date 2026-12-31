# r441 laneclose-code: can the lane cleanup remove too much? (lane/laneclose 90e323099)
Runs: `python3 -I /var/tmp/pcrec-pcrec/scratch/crit-laneclose-code/att.py CASE` (also att2.py, att3.py). Each case builds a marked
test root and a throwaway repository with the lane's own `lane_box`/`lrun` helpers (floor 16 KB) in my scratch folder.
Output: att.out. Planted faults: `mut.py`, result mut.out.
Verdict: nothing found reaches a tracked file, another lane's folder or a changed file. But six protections see less than they
say (F1-F6): each lets an item that is wanted or in use be moved, and the evening `--apply` after 24 h deletes it unasked.

## 1. Too much moved or deleted
**F1 CONFIRMED (`parent_named`, `parent_purged`; control `old_rule`). A running process that names the lane's FOLDER does not protect its items.**
Process `... --outdir <root>/scratch/NAME` (or `--src worktrees/NAME`), cwd `/`, nothing open at that moment: `--lane --apply`
HELD both `scratch/NAME/plants` and `build`; the plain `--apply` 30 h later deleted both, the process still alive. The old
finished rule keeps the same folder ("a process names it"), so this is weaker than what it stands beside.
Cause: r_lane_use searches only the item's path. Fix: also match the worktree and scratch/NAME themselves (both spellings), own ancestors aside.
FIX-NOW.

**F2 CONFIRMED (`cwd_below`). A process standing BELOW the top, naming the item relatively, does not protect it.**
cwd `worktrees/NAME/tests`, argument `../build/obj/a`; and cwd `scratch/NAME/run`, argument `../plants/a`: both items HELD.
The rule compares `t == top` only. Fix: any process, own ancestors aside, standing at or below the top. FIX-NOW (one line, with F1).

**F3 CONFIRMED (`dirty_ok_work`). Uncommitted work in an untracked folder is moved, even when `dirty-ok:` names it.**
`newmod/src.c` (never added) beside `newmod/out.bin` over the floor, `dirty-ok: newmod`: HELD whole, then deleted by the evening
run. Git gives the untracked folder as ONE item; only the size floor protects a source file in it. Without dirty-ok,
lanecheck lists "the tree is not clean" beside the move command, and nothing orders the two. (`tracked_swap`: same for a new test in `docs/bulk`.)
Fix: an item that is untracked but NOT ignored (`ls-files -o --exclude-standard`) is a KEEP ("untracked, not ignored: commit it
or remove it yourself"); that also honours every dirty-ok. FIX-NOW: this is the one that can lose work.

**F4 CONFIRMED (`next_brief`; control `next_brief_live`). The next lane's brief protects nothing until its worktree exists.**
`worktrees/.mgr/zqnext_brief.md` says "Start from worktrees/NAME/build and scratch/NAME/plants": with worktree zqnext made, both
KEEP; before it is made, both HELD. `briefs` files such a brief under the live worktree it mentions, which is NAME itself, and
r_lane_brief skips `n == c.lane`. A lane ending while its successor is being briefed is the normal order.
Fix: skip only the lane's own files (basename starts `NAME_`), not every brief that mentions NAME. FIX-NOW.

**F5 CONFIRMED (`cite_relative`). The lane's own committed report protects a worktree item only in the `worktrees/NAME/...` spelling.**
Report line "Evidence: `build-ev/log`": `build-ev` HELD. A lane naturally writes paths relative to its tree. On main 524 lane reports
have a backquoted relative `build*/...` path, 120 the long spelling (many of the 524 are commands, not evidence).
Fix: in the lane's OWN report only, also look for the item's relative path, except a bare `build/`; or say in the page and
in lanecheck's text that the relative spelling does not protect. FIX-NOW (either form).

**F6 CONFIRMED (three cases). A `keep:` line that means less than its writer thinks.**
- `keep_link`: `keep: build-l -- why`, a link to `scratch/NAME/bld`: the link stays, `bld` is HELD, the link dangles. Fix: also keep `realpath`. FIX-NOW.
- `keep_second_line`: a second path on an indented line, or as `- keep: build-c -- ..`, is swallowed into the first reason;
  build-b and build-c HELD. The page says a line that cannot be read as meant keeps everything. Fix: refuse a reason that
  contains `keep:` or ` -- `. FIX-NOW.
- `keep_other_file`: `lanecheck --deliver OTHER` prints "kept by you: build", then lists build as left behind with the move
  command: scratchprune reads only `NAME_deliver.txt`. Fix: an issue when keep lines stand in another file. DOC or FIX-NOW.

**F7 CONFIRMED (`list_name`). The keep list with the lane's name keeps its scratch items, not its worktree items** (`build` HELD).
r_list reads the path's parts, and a worktree item's path has no lane name. One line: ask `c.lane` too. FIX-NOW.

**F8 CONFIRMED (`remade_undo`). Undo of a `tree+` run after the worktree was removed and REMADE puts the old build into the new tree.**
rc 0, no word. Objects of another commit, with their times, look up to date to make. Nothing is lost. Fix: note the worktree's
git record (or its inode) in the run and refuse on another. NOTED, or a printed warning.

**F9 CONFIRMED (`grown`, `over_cap`). The printed command is not bound to what was shown.** An item that passed the floor after the dry
run is HELD too; and over the cap the dry run itself prints `--apply --count 47`, so for an agent that pastes it the cap
stops nothing. NOTED.

## 2. Blocking or slowing a lane
**S1 CONFIRMED (`broken_tree_blocks`). One broken worktree stops the whole evening clean-up.** A held run of NAME, and
`worktrees/NAME/.git` points nowhere: `World.refs` raises, so EVERY folder of the plain run is "everything is kept", and no
held run is purged. Too much kept, so safe, but it is new for the old finished rule. Fix: leave that one lane's HEAD out
of `refs` for the plan and keep only its own runs. NOTED.

**S2 CONFIRMED (`bad_keep_blocks_purge`).** `keep:` names something removed later: both runs stay held until the worktree goes. Safe. DOC.

No way found to keep a lane from ending: a refusal, a timeout (600 s) or a KEEP is a note, and `keep:` is always open.

## 3. What the tests do not notice (`mut.py`; 35 plants, unchanged control green, 24 not caught by the lane cases)
- **Whole rules can be deleted from LANE_RULES**: r_list, r_lane_brief, r_whole, r_worktree, r_repo. FIX-NOW: a case and a fault each.
- r_tracked: either half (index, HEAD) can go; only both together are caught. FIX-NOW.
- `refs`: branch refs or the worktree HEAD can go (each covers for the other); `held_lanes(..)` can go from the plain run AND from `--purge`: no case has
  a document that came to name a held lane item. The last four also pass ALL old cases (55 run; `roots` not run, it writes outside
  my folder). FIX-NOW.
- r_lane_use: the relative spelling; `Held`: `w.also.add` (a process in the remade tree at purge). FIX-NOW with F1/F2.
- lane_run: the cap; "second look fails = keep" turned into a MOVE; the floor's `not f.problem`. FIX-NOW for the second.
- `same_disk` always True (the case replaces the function), "is not a worktree", the DELIVER/rulings exclusion,
  `--lane` with `--undo`; lanecheck: a tool failure not said, a stopped lane asked. NOTED.
- `scripts/Makefile:79`: scratchprune.testreport does not list `lanecheck`, which now decides the keeps and which the cases copy:
  a change there does not re-run them (borrowtree's line has it). FIX-NOW.

## Probed and held
Worktree whose name is a prefix of another; `scratch/NAME` as a link; a nested worktree and a foreign repository in an item (KEEP);
a hard link (the other name keeps its bytes); a tracked file replaced by a folder of its name (not taken); an unreadable DELIVER file
(keeps all); purge of the old run with the worktree remade (new build untouched), or a plain folder there; undo with the worktree
gone (stays held); a stopped process (KEEP) and a zombie (no hang). Old finished/aged runs: 55 old and new cases green.
Time: 300,000 files 1.7 s dry, 5.2 s apply; 1000 queued jobs with 102 items 3.8 s; the real lane's dry run 0.07 s.
SUSPECTED only: a file that is mapped but no longer open (a loaded library) is not seen by `held()`; old, not new.
CRITIC COMPLETE

## Dispositions (main, 2026-12-31 02:41)

The lane does not land before the FIX-NOW items are in.
- F1, F2: FIX-NOW as proposed: a process, own ancestors aside, that names the worktree or scratch/NAME, or stands at or below either, keeps everything there.
- F3: FIX-NOW: an item that is untracked but not ignored is always a KEEP. In scratch/NAME nothing changes.
- F4: FIX-NOW as proposed.
- F5: FIX-NOW, the code form: the lane's own report also protects by the relative path; a bare `build` or `build/` does not count.
- F6: FIX-NOW, all three; for the third an issue in lanecheck.
- F7: FIX-NOW.
- F8: FIX-NOW as a refusal: the run records the worktree's identity, an undo into another one stays held and says so.
- F9: the item that grew: NOTED (it is over the floor, and undo exists). Over the cap: FIX-NOW: a lane's dry run prints no `--count`; it says to ask main, and passes.
- S1: NOTED (keeps too much, and is printed). S2: DOC.
- Section 3: every FIX-NOW there, and `same_disk`, "is not a worktree" and the DELIVER exclusion too: each protection has a case that goes red without it. The other two NOTED.
