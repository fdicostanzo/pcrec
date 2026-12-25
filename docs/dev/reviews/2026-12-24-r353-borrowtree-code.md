# r353 borrowtree-code (code): one critic, all lenses

SUBJECT lane/borrowtree b3ae1c106, BASE 594af78e5. Worktree clean and unmoved at the end. Rulings read: D230, D226 + add. 1, D216, D48 + add. 1.
Probe scripts and logs are in this folder (`e/`, `*.log`); each `e/xN.sh` makes its own marked root, repository and `precious` tree.
**Verdict: not ready to land. The remover held against every attack run. The holes are around it: the environment, `--keep`, the exit code, and a self-test that goes red in the way our jobs start it.**

## Findings
**F1 HIGH, CONFIRMED, FIX-NOW: an inherited environment lets the build and COMMAND write into a repository or another build.** The build drops only MAKEFLAGS/MFLAGS/MAKELEVEL, COMMAND gets everything.
 - `GIT_DIR=$REPO/.git borrowtree .. -- sh -c 'echo planted > new; git add -A'`: `git -C $REPO status` then shows `AD new`. Expected: untouched. git sets GIT_DIR/GIT_INDEX_FILE in hooks (x1).
 - `BUILD_DIR=$T/elsewhere borrowtree --build ..` on the real source: libpcrec.a, obj, pcrec land in `$T/elsewhere`, the copy has no `build/`, rc 0 (x9; Makefile:33 is `BUILD_DIR ?= build`). A `make X BUILD_DIR=..` above exports it too.
 - A make recipe with `BUILD_DIR=/abs` that runs `borrowtree -- make`: MAKEFLAGS reaches COMMAND, whose make writes to /abs (x1).
 - A `.git` in the lane's folder: git in the copy climbs to it, `git add -A` staged there. The ceiling is set for `git apply` only.
 Fix: ONE cleaned environment for patch, build and COMMAND: no GIT_*, no make variables, no BUILD_DIR, GIT_CEILING_DIRECTORIES = the lane's folder. Also give it to the `git archive` call.
**F2 HIGH, CONFIRMED, FIX-NOW: borrowtree.test is red when SIGINT or SIGHUP is ignored at its start.** Case `signals` sends signals that the tool rightly leaves ignored (`nohup's word stands`).
 - Under nohup: `got 0, want 129`, rc=1, 40 of 43 faults (bt.log). Started with `&` from a script: `got 0, want 130` (x5.log). In the foreground: PASS in 1.5 s.
 - boxqueue starts its jobs with `( .. exec setsid job ) &` (scripts/boxqueue:1265). In that shape the case was still waiting at my 50 s limit (x8). test-remover is in `make test`, so a queued suite should go red; I did not queue one.
 Fix: the test's child resets both to default; add a case with them ignored (that rule has no plant, F10).
**F3 MEDIUM, CONFIRMED, FIX-NOW: with `--keep` a failed or stopped copy is on record as plain `kept`.** Failing patch, failing build, SIGTERM during the unpacking (6,954 of 17,566 files): each ends 125/143 and `--list` says `kept` (x1, x10). A later agent uses half a tree as BASE, and the word is taken. `--help` says the copy goes after a failed patch or build. Fix: take it back unless the preparation finished.
**F4 MEDIUM, CONFIRMED, FIX-NOW: the exit code is lost when nobody reads stderr.** `borrowtree .. -- sh -c 'exit 7' 2>&1 | true` gives 120, expected 7 (x2). Python's flush at exit fails after say() has swallowed the error. Case `nobody_reads` ends by `os._exit`, so it cannot see this. Fix: point fd 2 at /dev/null after a failed write; test the real process.
**F5 MEDIUM, CONFIRMED, FIX-NOW (text) / PLAN (act): "COMMAND and all it started get SIGTERM, 10 s later SIGKILL" is not so when the leader ends first.** `bash -c '(trap "" TERM; sleep 60) & wait'`, then TERM: rc 143 after 3 s, the copy stays (true reason), `sleep` still alive 11 s later (x2). Each further TERM also re-arms the alarm: four, 6 s apart, put the KILL off to 24 s. Kill the group before the leader is reaped (waitid WNOWAIT); arm the alarm once.
**F6 LOW, CONFIRMED, FIX-NOW (small): `--return` trusts an editable file.** Record keep-b edited to name copy a and its inode: `--return lane b` removed kept copy a, and a's record still says `kept` (x3). COPY.match limits this to borrow.* of the same lane, so nothing outside is reachable.
 SUSPECTED, not run: a kept copy removed by hand and a new directory made at that very name could get the same inode number and pass. My script for it held a recursive remove and was blocked; I did not retry it. Fix for both: a random token on the directory itself (user xattr) and in the record.
**F7 LOW, CONFIRMED, FIX-NOW: a record line over 64 KB cannot be read back.** 900 `--paths` of ~95 characters with `--keep big`: kept, then `its record cannot be read`, and `--return` refuses for ever (x1; Record.read's `pread 1 << 16`). Refuse before the copy is made, or read the whole line.
**F8 LOW, CONFIRMED, FIX-NOW: a link to the copy's own top is called "a link points out of it".** `ln -s . here` or `ln -s .. src/up` keeps the copy with a false reason (x1). The test case `ln -s . a; ln -s a/../.. l` passes because of `a`, not `l` (x11). Compare `realpath + '/'`; make that case name `l`.
**F9 LOW, CONFIRMED, PLAN: a kept copy that is gone leaves its word for ever.** `--list` says `kept`, `--return` says `nothing done, its record stays`, `--keep` says the word is taken, lanecheck warns each time (x5). `--list` should say `gone`, `--return` drop the record.
**F10 MEDIUM, CONFIRMED, FIX-NOW for the first three: safeguards without a plant.** I planted 20 further faults against all 26 cases (plants.log). NOT caught: GIT_* kept for the patch; make variables kept in the build; no ceiling for patches; nohup's ignore overridden; lane folder owner/device check off; signal before a child exists (both guards); alarm left on in the removal; record opened through a link; stdin not closed; git archive's exit code ignored; `--return` word check off; a kept copy's failed return renamed `left over`.
 The lane's 43: all caught in the foreground shape (34-36 fail only by F2). I read each fault's first message; none is caught for a foreign reason, except the weak link witness in F8.
**F11 LOW, CONFIRMED, FIX-NOW: `--list ''` and `--left ''` fall into lend() and end in a Traceback** (x1). Test `is not None`.
**F12 LOW, FIX-NOW (text):** scratchprune.md says borrowtree "removes only the directory that this run made and has held open since"; `--return` removes another run's, known by its record. D230 (2) has the same words; (3) allows kept copies, so I read it as covered, but the page must say it.
**F13 NOTED:** (a) a file replaced between its own re-check and its unlink goes: 1 hit in 225 planted moments, documented in saferemove.py. (b) SIGINT in the first ~0.1 s prints a Traceback; nothing was made yet. (c) `timeout -k 10` meets our own 10 s grace and can leave a copy.

## The open point: may a repository without anybody's commits go?
Yes, with conditions. The copy's plain files go without a question, so a staged file is no more precious than they are. What could be lost:
 - a staged version that differs from the file (`git add`, then edit), objects written by hash-object, hooks and config made there;
 - what ANOTHER repository borrows: with `objects/info/alternates` pointing here, a commit by a real person in the other one rests on objects here, and `made_by_a_test` still answers True (x10);
 - the staged state of an outside worktree (`git worktree add --orphan`): it also answered True (x10).
 So: use R.repository(), no second rule; ask that the git directory is wholly inside the copy and has no `worktrees/` entries; accept only NO commit and NO tag object (not "testers' commits", which is scratchprune's wider rule, with a 24 h undo behind it). The alternates case cannot be seen from here; it is rare, say it in --help. Any git error keeps.

## Probed and held
 - The remover: at each of the first 25 unlink/rmdir calls, 9 swaps (directory by a link to `precious`, by a new directory, copy by a link or a directory, lane folder by a link, one file replaced): 225 runs, `precious` never changed, others' files stayed but for F13a (x6 output; not logged). A first swap run "changed" it: my own COMMAND wrote through the planted link.
 - 150 runs with TERM/INT/HUP at random moments: no copy left, none unnamed (x4.log).
 - Hard links both ways keep the outside content; a setsid writer keeps the copy with a true reason; a process in a bwrap sandbox is seen.
 - Bad --lane, --keep, --ref, --paths (empty, `..`, absolute, newline, leading dash, 300 characters): refused, no copy left (`--list` F11 apart). Bad roots, two runs for one lane, killed runs: the lane's own cases, green.
 - NOT probed: a real mount (needs root), a real full disk, macOS.
 - scratchprune and saferemove.py: nothing loosened. `held(but=None)` never excludes a process; saferemove.py changes one comment. scratchprune.test: 47 cases, 169 faults, all green.
 - Growth is linear: `--return` of 20,000 / 40,000 / 80,000 files in one directory 0.5 / 0.92 / 1.8 s; 10,000 / 20,000 / 40,000 in deep ones 0.57 / 1.05 / 2.06 s.
 - Texts: the 60 % is 64 % of the archive's bytes; the BOILERPLATE command with --build runs in 16 s on the real source. BOILERPLATE, SKILL and SC-1/SC-2 are short and enough, once F1, F3 and F5 make them true.

Left behind by my stopped test runs, not removed by hand: scratch/sptest.{_1clis5l,bfddo0vd,ca5tqwcd,u98kxu0_,vyinr_pa}.

## Rulings (main, 2026-12-24)

- F1 to F12 FIX-NOW, F5's kill and F9 included (bugs, D203), by lane borrowtree2. F13: (a) and (c) NOTED, (b) fixed with F11.
- F10: every one of the 13 uncaught faults gets a plant that is caught, not only the first three.
- The open point: a copy that holds any repository STAYS. The narrower rule above loosens what may be deleted, so it is the owner's (`empty-repo-copies`); the lane builds nothing for it.
