# r320 scratchprune (code): the scratch remover of D226

SUBJECT lane/scratchprune 9d8ffb99f, BASE fce803e2d. Freeze: main 3734889241, origin/main 3b0834c8d (2026-12-23 17:55).
At hand-back main is e15386a56 (journal only), D226 unchanged, trial merge without conflict.
Nothing real was deleted, moved or marked: the real root has no marker file and no `.scratchprune` directory after the round.

## Verdict (proposed)
The act of removing is sound: no unforced run removed anything outside the root or off its list, and a kill at any of 41 points of hold and undo lost nothing.
What is not sound yet is WHEN a folder counts as finished, and what the purge and the undo do in unlucky cases.
Not to land, and no first `--apply`, before F1 to F8. None of them needs a new design.

## Lenses
| lens | model | question | why |
|---|---|---|---|
| adversary | opus | can real runs make it lose something, or break the undo? | the owner's one fear |
| judgement | opus | which unfinished or needed folder reads as finished? The real list row by row | the act follows the list, so a wrong list is the likely loss |
| checks | opus | does a test bind each guard; is it too much tool? | 75 planted faults written by the author |

Verification: by the coordinator, review/verify.md. Every critic run was in a sandbox where the real root was not visible.

## Findings, by weight

### F1. A review counts as finished while its fixes are open (JUDGEMENT-1). FIX-NOW
Filing is when the fix lane STARTS, and fix lanes read the critics' plants and drivers (17 lanes' files name one). On the real list: `crit-pairprice`, `crit-bool7e`, `crit-anafix`; `crit-oom2` is next.
Fix: keep `crit-<topic>` while `lane/<topic>` (suffix stripped) is unmerged or `worktrees/<topic>` exists. Prototype run: the case turns to KEEP.
It does not see a fix lane under another name once the reviewed lane has landed.

### F2. A re-used lane name is judged by its first life (JUDGEMENT-2). FIX-NOW
Old branch merged, or old report on main, and a new folder of that name: REMOVE after two quiet hours. Seen for real: `sumfresh` was written six days after the merge that condemns it (finished today, so no harm).
Fix: KEEP when the folder changed after the merge, or after the report's last commit; the review rule already works so. Prototype run: both cases KEEP. Cost on the real list: 1 of 78 lane rows by my count, 5 by the critic's deeper look.
Gain, run: a folder brought back by `--undo` is then not taken again by the next plain run, which the subject does.

### F3. Files a committed report names BESIDE the folder are removed (JUDGEMENT-3). FIX-NOW
D226: "files a committed document cites stay". Reports write `.../scratch/altbound/ (gen.py, d.c, ident.sh)`, the search wants the whole path in one word. SIX rows of the real list are wrong by this: altbound, altboundfix, altboundfix2, eqclass, attemptledger, lc1bland. The named files are in no commit.
Fix: on a line that names `scratch/<folder>`, and the two after it, every word that exists as a path under that folder is cited too. A path split over a variable stays unseen: say so in "Not covered".

### F4. The purge does not ask whether the held folder is in use (ADVERSARY-1). FIX-NOW, final loss
A process that slipped in before the rename lives on in `held/`; a day later its files go under it. The same holds for every user the first look cannot see, for which the page points to the undo.
Fix: before a unit is purged, keep it WHOLE when a process has a path under it, or when anything in it is new or changed.

### F5. The undo is not honest in three cases (ADVERSARY-2, 4, 9; part of 10). FIX-NOW, the first is a final loss
- Refused because the old place exists again, the run is deleted by the next `--apply` a day later. Fix: a refused undo marks the run; purge passes it by unless `--purge RUN --now`.
- After a purge that was cut short it says "3 back in place, 0 still held", exit 0, with files missing, and drops the list. Fix: compare with the list, name what is missing, keep the list, exit 1.
- One unreadable list stops the undo of every other folder in the run. Fix: go on per list. The same loop counts wrong when the log line cannot be written: make that a warning.

### F6. The keep list is the one beside the running copy, not main's (ADVERSARY-3). FIX-NOW
Queue jobs start the age prune from any checkout. After an undo this file is what the owner is told to rely on. Fix: the union of the file beside the tool, the repository's, and main's.

### F7. `wtprune --dir` removes another repository's worktree with uncommitted work, and a repository with its own commits (ADVERSARY-5). FIX-NOW, final loss
No holding area there. Older than this branch, but D226 names this path. `scan()` already reports both facts and `worktrees_dir()` ignores them. Fix: refuse on either; a D27 cell's stub must still pass.

### F8. Guards with no test, and tests that nothing runs (checks-1, 2, 3, 6). FIX-NOW
- 114 further mutants: 40 caught, 74 survive; most are equivalent or small. Ten or so matter, among them `--purge RUN` deleting EVERY run, `--purge --now` without a run, a held file written to since, the queue asked again at the act, an unreadable directory judged as empty, and `f.problem` in `wtprune --dir` (mutant: 3 of 4 files gone, final). The cases are written: checks/vartmp/extra.py, closed.sh.
- scripts/Makefile has no line for saferemove.py, scratchprune_cases.py or wipe.py: change the remover and `make testscripts` says all is up to date. Three lines. No workflow or hook runs these tests either.
- `age` has a margin of half a second and goes red under load; the fault runner counts any red as "caught". Give it minutes, and have `--fault` want the case green without the fault first.
- `no_rm` misses 37 of 50 spellings (`rm -f "$d/$n"`, `xargs rm`, `git worktree remove --force`, `trap 'rm -rf "$R"'`). Widen it, with a written list of exempt lines.

### F9. Small holes, a few lines each, same lane. FIX-NOW
- `move()` can overwrite a file made after its check (ADVERSARY-6; forced: lost; unforced: the critic's run 3 of 142, mine 0 of 436). A rename that never replaces.
- A list path with `..` leads the purge out of the holding area (ADVERSARY-12; needs a hand-made list). Refuse it when the list is read.
- `wipe.py` takes any folder whose name begins with `sp` (checks-4), at once and for good. Accept only the names mkdtemp makes.
- PCREC_BOXQUEUE_DIR hides the repository's own queue (ADVERSARY-8). Read both.
- A renamed review file counts as newly filed (JUDGEMENT-5): oldest adding commit. The tool's first run changes the verdict on `crit-foo` once `crit-foo-code` has gone (JUDGEMENT-4): drop that fallback.
- A kit lane's folder read as main's by a shared plain name (JUDGEMENT-7, suspected): look for `lane/memfn-<name>` too.
- Workers inherit the lock (ADVERSARY-11; seen once, not in my re-run): close it in them.

### F10. Before the first `--apply` (JUDGEMENT-6). MANAGER
Ten notes in scratch/mgr/ hold text that the critic found nowhere on main (flagdemote_owed.txt, journal_pending.txt, wake_s157/158/159/160 files, owner_before_trim_20261214.md, graphform_rulings_inputs.md, ubsantri_report.md). For mgr/, age is the whole test. Read them, or name them in scratch_keep.txt.
And the list the owner is shown must be a NEW one, made after F1 to F3. The age rule has its own list (308 entries, 11.3 GB today, no live lane among them): it starts by itself at the first queue job after `--mark-root`, so show him that one too.

### F11. A second checkout with a queue of its own acts on the real root by its own facts (ADVERSARY-7). PLAN
Held, so the undo works. Fix when wanted: the marker names the repository.

### F12. `git worktree remove --force` in wtprune (checks-3). A RULING IS NEEDED
D226 forbids recursive removal "for every clean-up tool of ours" and names only `--dir`. This line is final and has no holding area. Proposed: exempt by name, since it is git's own act behind wtprune's gates and named targets.

### F13. DOC (ADVERSARY-13, 14, checks-5, 7)
A clock that jumps while a run is held ends the hold; a process in its own mount namespace shows other paths (suspected); `--apply` purges only runs of its own kind; "about a minute" was 2 min 04 s; "one fault per safety rule" is not so. tmpdir.sh.test has no fence against the real root: one line.

### F14. Size (checks-8). NOTED
987 lines, about 15 to 25 can go without losing a guard: one scan fewer per folder in hold(), a few dead clauses. Keeping a folder with a cited file WHOLE would drop about 25 lines and the hardest undo states, at about 58 GB today. F3 makes such folders more common, so weigh it when F3 is built. Proposed: no cut now.

## Probed and held
- 41 kill points in hold and undo: every state came back identical. 30 rounds of four concurrent runs: whole each time. Links and swapped folders: nothing outside touched.
- Strange names (newline, non-UTF-8, 255 bytes, `-rf`), long paths. BASE's old age prune does not reach the holding area.
- Name prefixes: no wrong verdict. Unmerged branches, pcrec-bench and the memory directory name no file that would be lost, one folder apart.
- The real list, 268 rows: 249 OK, 6 WRONG (F3), 13 DOUBT (3 in F1, 10 in F10). Not every OK folder was opened.
- 75 of 75 planted faults caught, 74 for the named reason.
- NOT tested: mounts, a really full disk, a false `git` in PATH, macOS.

## By id
ADVERSARY 1 F4; 2, 4, 9, 10 F5; 3 F6; 5 F7; 6, 8, 11, 12 F9; 7 F11; 13, 14 F13. JUDGEMENT 1 F1; 2 F2; 3 F3; 4, 5, 7 F9; 6 F10. checks 1, 2, 3, 6 F8; 3 also F12; 4 F9; 5, 7 F13; 8 F14.

## Lessons for the guide
- A clean-up rule needs the question "who still READS this?", not only "is its writer done?" (F1, F3).
- A test's fault runner first shows the case green without the fault (F8).

## Rulings (main, 2026-12-23)
The verdict stands: no landing, no `--mark-root` and no `--apply` before the fixes, and one more adversary critic on the fixed tree.
- **F1 to F9: FIX-NOW as proposed.** F1 gets one more rule, for a fix lane under another name: KEEP a folder that the brief or a lane file of any lane with a worktree still standing names.
- **F10: FIX-NOW.** The ten notes go on the keep list by name. The owner sees two new lists, the scratch list and the age rule's.
- **F11: FIX-NOW, not PLAN.** Clones of pcrec stand in the scratch root itself, and each carries a tmpdir.sh. The marker names the repository; any other one is refused.
- **F12: the exemption is DECLINED.** D226 is the owner's rule for every clean-up tool, and `git worktree remove` removes a tree in one call. wtprune removes a worktree through the shared remover, by list; git then only drops its record of a worktree that is gone.
- **F13: DOC, in the same lane.** The fence line in tmpdir.sh.test too.
- **F14: no cut now.**
- **Checks.** The remover's tests also run in `make test`: D48 keeps scripts out of it because an unchanged script needs no re-test, but this one deletes files and no other run would notice a break.
- **Clones (36 GB).** They stay; no rule for them in this unit.
- Process changes 1 to 4: accepted (SC-48, SC-1, CHECK-33, ADV-2).
