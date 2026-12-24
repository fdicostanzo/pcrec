# r323 scratchfix (code): the scratch remover after r320's fixes

SUBJECT lane/scratchprune 5f1916d16; the tree reviewed before is 9d8ffb99f. Freeze: main e7f76c7d2, origin/main 9846f44e6 (2026-12-23 20:03).
At hand-back main is 2266ca835; D226 and scripts/ are as at the freeze. Trial merge: one conflict, docs/dev/doc_index/decisions_owners.tsv (generated; emit it again).
Nothing real was deleted, moved, renamed or marked: the real root has no marker file and no `.scratchprune` after the round. The sandbox was proved first: an acting run inside left a file of the same path outside untouched.

## Verdict (accepted by main; rulings at the end)
r320's own cases are closed, all but the corners in F3 and F7. No run removed anything outside the root or outside worktrees/, and no kill during a hold or an undo lost a file.
Not to land yet: five ways remain in which something is lost for good that the owner would expect to stay (F1 to F5). Four of them were there before the fixes, none needs a new design,
and six of the repros were turned by a prototype of about 45 lines with the tool's own cases green. The lists are nearly right: 528 of 531 rows OK, 1 wrong, 2 in doubt, no open work on them.

## Lenses
| lens | model | question | why |
|---|---|---|---|
| adversary | opus | is there a state of the machine in which it loses, or says a false word? the new code first | the one failure that must not be possible |
| judgement | opus | is any REMOVE row open work or evidence still read? row by row | the owner is shown these lists |

Verification by the coordinator, inline, in a second sandbox: 2026-12-23-r323-scratchfix-code/verify.md. Every finding was run again but ADVERSARY-14 (read in the critic's output), JUDGEMENT-3 (open) and JUDGEMENT-4 (read).

## Findings, by weight

### F1. `wtprune --apply --dir NAME` also removes every other removable worktree (ADVERSARY-3). FIX-NOW, final
One directory was named; the merged, quiet worktree beside it went too, its ignored build output for good. No NAME counts as "all of them", and --dir is not looked at.
The only finding that needs no bad luck: every hand-typed `--dir` without a worktree name does it. Commits are safe. Older than this branch.
Fix: with --dir and no NAME, the worktree loop only looks.

### F2. The age rule takes `scratch/mgr` whole, the kept notes in it included (ADVERSARY-1). FIX-NOW, final and unattended
r320's F10 put ten notes on the keep list because their text is nowhere else. The plain run honours that; the age rule asks only for the name `mgr`. After three quiet days a queue job moves the folder,
and a later one deletes it, without a word. Today only "a process names it" keeps it. Likely moment: a pause of some days, such as the holidays.
Fix: leave `scratch/mgr` out of the age rule; the plain run covers its children. Prototype: one line, all cases green.
(Walking the children in the age rule instead breaks the case that wants mgr/ judged whole.)

### F3. The purge does not ask the keep list, and it judges a folder by its pieces (ADVERSARY-2, ADVERSARY-4). FIX-NOW, final
- A held folder is put on the keep list, and main cites a file in it: a day later it is deleted. Adding the name is what a person does who misses a folder. Fix: a unit whose folder is on the keep list stays held and the line says
  how to undo. The same for a file cited since: compare main's names with the held list, since `cited()` drops a name that no longer stands at its old place.
- A folder that goes in parts is purged part by part: one part is in use and stays, the other is deleted. The page and r320's ruling both say WHOLE. 24 of today's 222 rows are such folders. Fix: ask all parts of a list first, then delete.
- The page says a folder with something MISSING stays whole; the code goes on, and must, to finish a purge that was cut short. Correct the page.

### F4. A keep-list line in any spelling but the plain name protects nothing, silently (ADVERSARY-6). FIX-NOW
`scratch/foo`, `foo/`, `foo:`, `foo*`, a name in backticks: eight of eight are removed. The tool itself prints `scratch/foo`, so that is what gets pasted. Held for a day, then final, because of F3.
Fix: drop a leading `./`, `scratch/`, `mgr/` and a trailing `/`; any other odd line keeps everything and is named.

### F5. `wtprune --force` goes on when the copy of the changes could not be written, and says it was saved (ADVERSARY-5). FIX-NOW, final
"Permission denied" twice, "saved to ...", REMOVED; no such file. A full disk is the real case. A changed binary file is "saved" as "Binary files differ".
Fix: no saved copy, no removal; `git diff --binary`. Untracked files are saved by name only, as the header says: the manager's choice whether that is enough.

### F6. A cited name with `%s` in it protects nothing: one wrong row (JUDGEMENT-1). FIX-NOW
`looklocdes3`: six committed scripts open `pair2_%s.pkl` there; seven files, in no commit, would go, and [LOOK-LOCATE] is open. Fix: `%s` and `%d` count as wildcards, as `$x` does. Prototype: the file stays.

### F7. False words after bad luck (ADVERSARY-7, 8, 9, 13). FIX-NOW, a few lines each; nothing more is lost by them
- A new file at the top of a worktree while it goes: the .git file goes too, yet the text says git still knows the tree, and the command it prints runs in the MAIN checkout. Fix: before the last entry, look whether anything else stands there.
- An undo killed right after its rename: the next one says all is well and drops the lists. Fix: note the missing names before the rename, AND count the noted ones in the next undo (the first alone still exits 0).
- On a full disk an undo points to a file it has just dropped. Fix: no tidy when something is missing.
- A list without a row for its unit ends the undo of all the others with a traceback. Fix: refuse it when it is read.

### F8. Three more gates in wtprune (ADVERSARY-10, 11, 14). FIX-NOW, same place, one or two lines each
- A detached worktree that got a commit after the list was read is removed as merged; the commit is left dangling. Hand the judged HEAD on and refuse when it differs.
- `--dir` ignores `.wtprune.keep`. Ask it.
- `--dir` takes a worktree whose repository cannot be found at that moment. There is no hold here: refuse.

### F9. The reviewed lane is looked up by the review's topic (JUDGEMENT-2). DOC, and one row for the manager
`crit-k195-code` (9.7 GB) reviewed `lane/k195fix`, unmerged and with a standing worktree; the tool asked for `lane/k195`. Harm today is small: that approach is ruled closed.
Say it in "Not covered". Reading `lane/<name>` from the review's SUBJECT line would close it; not proposed as a must.

### F10. A folder that a kept folder links to is taken (ADVERSARY-12). DOC
`crit-attemptledger` (KEEP) has links into `attemptledger` (REMOVE). One line in "Not covered".

### F11. The age prune stops when more than 1000 entries are old (JUDGEMENT-4). PLAN
It refuses before it purges what is due. Safe, but the 9,176 `reread.*` directories that a lane left in the root today reach that state in three days. Purge what is due first; the lane cleans up after itself by its own tool.

### F12. A held run is tied to the disk's device number (COORD-1). NOTED
If the number changes at a reboot, the undo and the purge refuse everything as "changed". Nothing is lost; this box has one NVMe disk, so it is unlikely.

### F13. Before the first `--apply` (JUDGEMENT-3). MANAGER
- keepbyte3: the night census of 2026-12-23 ends floor_fail=6 against 5 for its base. If that sixth floor was judged, the row is right; if not, commit the two n2_results.md or keep the folder. Not verified here.
- Show the owner lists made AFTER the fixes and just before the run: --count wants the number of that moment.

## Probed and held
- r320's repros run again: ADVERSARY 1, 2, 3, 5, 6, 7, 8, 9, 11, 12 and four list damages: each old case closed.
- Killed before every mutating call: hold 23 points, undo 20, all identical after `--undo`; purge 25, only listed entries went. 30 rounds of four runs at once; 40 random kills: no lock left behind.
- Two wtprune runs on one worktree; links and swapped folders; strange names: nothing else touched. git never dropped a record but ours.
- Fault runner: 139 of 139 caught. Lists: 531 rows; no queued job, standing brief or unmerged file of a standing worktree needs one; no repository in them with commits that main lacks.
- NOT tested: a really full disk, mounts, a false `git`, macOS. "OK" in the lists rests on names, readers and compared notes, not on every file opened.

## By id
ADVERSARY 1 F2; 2, 4 F3; 3 F1; 5 F5; 6 F4; 7, 8, 9, 13 F7; 10, 11, 14 F8; 12 F10. JUDGEMENT 1 F6; 2 F9; 3 F13; 4 F11. COORD 1 F12.

## Next round (proposed)
None of full size. After the fixes: the critic's repros as cases of the tool's own test, and the three planted faults that lose their line re-aimed. The manager reads the diff.

## Lessons for the guide
- A protection has two ends: ask of each keep list and each citation whether EVERY stage that acts reads it, the last one above all (F2, F3).
- A list edited by hand refuses what it cannot read; a line that means nothing says so (F4).
- "Saved" is said only after the write was checked (F5, F7).
- A command that takes a name acts on that name only; test it with a bystander present (F1).

## Rulings (main, 2026-12-23)
Verdict accepted: no landing and no list to the owner before the fixes. The owner's words are the measure: "nightmare is accidently deleting too much".
- **F1 to F8: FIX-NOW as proposed,** each with its repro as a case of the tool's own test and a planted fault. Where the fix offers a choice, the tool keeps more.
- **F3:** the purge asks EVERY protection the first list asks (keep list, citations, use, queue), over the whole folder, and one part in use keeps all of it. Not a list of the two found here: a table of protection by stage, filled, in the tool's page.
- **F5:** untracked files are copied too, not only named. A copy that is not complete, or is too large to make, means no removal, with the reason.
- **F9: FIX if it is a few lines** (read `lane/<name>` from the review's SUBJECT line), else the sentence. The one row, `crit-k195-code`: keep.
- **F10:** the sentence; `attemptledger` is kept by name.
- **F11: FIX-NOW, small:** purge what is due first. **F12: NOTED.**
- **F13:** the sixth floor was judged on 2026-12-23: main read KEEP's census against its base's, and the drop is asks saved by the memo, not a lost choice ([N2-FLOOR-DRIFT]). `keepbyte3` is kept anyway; the space is small beside the doubt.
- Until this lands, nobody types `wtprune --dir` without a worktree name: main's copy has F1 too.
- After the fixes main reads the diff and re-runs the critics' repros; no further round. Both lists are made again just before the owner sees them.
- Process: ADV-3, ADV-4 and the canary in SC-48 accepted.
