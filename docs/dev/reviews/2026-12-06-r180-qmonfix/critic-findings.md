## Findings

Subject 57a822adc vs 31fb0ea54. Drills: critic/drill.sh, drill2.sh, ng/ (scratch only).

### QMON-1  CONFIRMED  (answer/noise, effort S, blast: every wtprune run)
wtprune.cmds loop leaks "wtprune: line 139: /proc/N/cmdline: No such file or directory". In
`tr '\0' '\n' < "$p/cmdline" 2>/dev/null` the `<` redirect fails BEFORE `2>/dev/null` applies, so the
shell prints the error for every process that exits mid-scan.
Repro: dry run against the real repo saved to critic/dry.out: 12 such lines in 102 (stderr merged). Scratch drill: 2-9 per run.
Expected: silent. Fix shape: `{ tr ... < "$p/cmdline"; } 2>/dev/null`, or `cat`/read inside a group. scripts/wtprune:139.
gestalt discards stderr; humans and any caller capturing 2>&1 see the noise.

### QMON-2  CONFIRMED  (answer: false REMOVE, effort S-M, blast: wtprune --apply deleting a live tree)
Gate 6 argv test matches only words that START with the absolute target path (`grep '^/'`, then prefix). Drilled
(scratch repo, wtprune copy, --quiet-min 0, processes with cwd outside the tree), all printed REMOVE:
 - relative argv: `cd elsewhere && bash ../repo/worktrees/rel/loop.sh`  -> REMOVE
 - `--opt=/abs/path` form: `sh -c 'sleep 300' _ --x=/abs/worktrees/opt/f` -> REMOVE
 - path embedded in a -c string (`sh -c "FOO=1 sleep 300 # /abs/worktrees/sym/f"`) -> REMOVE
 - symlinked repo path in argv (`bash /symrepo/worktrees/sym/loop.sh`, repo via pwd -P) -> REMOVE
 - script fed on stdin (`bash < /abs/worktrees/stdin/loop.sh`) -> REMOVE (no argv, no cwd)
Of these, "relative" is the one the defect class can actually produce today: chainrun does `setsid bash "$0"`
with whatever $0 the caller typed. The rest need unusual launches. Cheaper, more general evidence: open fds.
`ls -l /proc/[0-9]*/fd/ | grep` over this box took 13 ms (own-user procs; add `-r` perms caveat) and catches stdin
scripts, `>> $tree/build/log`, flock fds (chainrun holds fd 8 on $tree/build/.chainrun.lock), battery logs. A
fd/cmdline union with `=`-split words and substring (not prefix) match closes 4 of the 5 drilled holes.
scripts/wtprune:136-138, 152-155.

### QMON-3  CONFIRMED  (answer: false KEEP, effort S, blast: prune stalls on harmless processes)
Any live process whose argv names a path under the target keeps it: drilled `tail -f /abs/worktrees/tailf/loop.sh`
-> KEEP "a process names ... in its command line". Equally an editor/less/grep/`git -C <tree> log` pager on a
file there. Also wtprune run FROM the target's own copy (`bash $R/worktrees/selfc/wtp ... selfc`) keeps the
target forever (its own cmdline, and the `$( )` subshell forks, are counted: only "$$" is skipped); main's copy
removes it. Not a bug for the usual (main copy) invocation, but the self-skip is incomplete (subshell BASHPID is
not $$). Severity: low; reason string names the hit, so a human can tell. Today's real box: 0 stale matches
(74 kept, none by cmdline; live argv hits were all genuine job processes), so no evidence of a stall yet.

### QMON-4  CONFIRMED  (answer: wrong main, effort S, blast: queuemon from a non-git copy)
`main=$(dirname "$(git ... rev-parse --git-common-dir 2>/dev/null)")`: when git fails, dirname "" = "." so
`ms=./scripts` depends on the CALLER'S cwd. Drill (critic/ng): queuemon copied to a non-git dir, cwd = a dir with
a stub scripts/queuemon: `queuemon start` exec'd the cwd stub ("STUB-FROM-CWD" in marker). D and ROOT share the
flaw (pre-existing); the fix extends it to executable selection. Also QUEUEMON_SCRIPTS=/nonexistent silently
falls back to the script's own dir (bash -x: ms=...crit-qmonfix/scripts) - an explicit override that is wrong
should fail, not fall back (memory: no silent defaults). scripts/queuemon:27-28. Only the non-git/ explicit-bad
paths; normal runs fine.

### QMON-5  CONFIRMED (design/doc: fix reach, effort S, blast: transition period)
The fix only protects worktrees that CONTAIN it. A lane branched before the fix still has the old boxqueue and
queuemon: its `boxqueue add` -> ensure_monitor runs `$here/queuemon start` (lane's old copy) and `boxqueue start`
runs `$self` (old) -> the original death recurs for every pre-fix lane until it merges main. In that window the
only protection is wtprune's new cmdline gate (works: both launches use absolute $self/$here). NOTES.md section
states neither the window nor that the gate is the sole cover for it. Suggest: one sentence in NOTES, and do not
loosen the cmdline gate (QMON-2) until old lanes are gone.

### QMON-6  SUSPECTED (design/class: "left by intent" is not fully right for chainrun, effort M)
Class count (scripts/, excluding tests/): detached/long-lived launch sites = 12: boxqueue runner (fixed), boxqueue
per-job setsid 1260 + monitor subshell 1280 (children of the runner, now main-resolved), queuemon start (fixed),
chainrun detached child (153) + stage subshell (202), battery.sh setsid (251), fullsuite_job (battery in a frozen
worktree), gestalt x2 (bounded 60/120 s), statusline.sh (2 s bounded), monitor_rehearsal feeder (setsid nohup,
rehearsal only), watchdog child (wall-bounded), plus 6 foreground poll loops (watchrun, lanewatch, monread,
queuewatch, boxlock waiter, boxqueue_window). 15 files compute main via git-common-dir; helper-by-own-dir users
($here) are in nearly every one.
 - battery.sh / fullsuite_job: `cd "$ROOT_DIR"` at start, so cwd == its tree for the whole run: "left by intent"
   is RIGHT (cwd gate), verified at battery.sh:80-81.
 - chainrun: NOT cd'd. Only the per-stage subshell has cwd=$tree. The detached chain process itself keeps the
   caller's cwd. During `--lift` wait (hours, loop at 189-192) and between stages, nothing has cwd or (absolute
   $0) argv under --tree, yet the chain holds fd 8 on $tree/build/.chainrun.lock and writes chain.log there. If
   the tree is merged/clean and quiet >120 min (waiting writes nothing), wtprune can remove it and the next stage's
   `cd "$tree"` fails. Needs: chain on a tree other than the invoker's cwd, tree already merged. Not drilled
   end-to-end; the cwd/argv facts are from reading. An fd check (QMON-2) covers it; so would a `cd "$tree"` for the
   detached child.
 - gestalt/statusline/rehearsal/watchdog: bounded, cannot outlive a prune window in practice: right.
 - foreground pollers started by a manager via run_in_background from a lane copy are long-lived but absolute argv
   keeps the tree: right.
 - Queue-pending jobs: a job in pending/ whose command names a worktree has no process yet; wtprune cannot see it
   (pre-existing, same family).
General form: a single `run_from_main SCRIPT` resolver (the main-tree path for a script name) would replace the two
new inline copies (queuemon `ms`, boxqueue `rself`) and the other 13 git-common-dir computations. Trigger to build: a
third daemon that is not tree-bound needs it (none today); two copies of ~3 lines is under the threshold. The wtprune
side is the more general cure (fd evidence, QMON-2): it protects every future daemon without per-daemon edits.

### QMON-7  CONFIRMED-by-reading  (maintenance/design, effort S)
boxqueue rself: the live-queue test is `-z PCREC_BOXQUEUE_DIR`, the same predicate as ensure_monitor; consistent with
how Q is chosen. From main: rself == self (no change). From a lane: `$(dirname common-dir)/scripts/boxqueue`. From a
non-git copy: git fails, `&&` chain skips, rself=self (safe fallback, unlike queuemon's cwd-relative dirname, QMON-4).
Consequence worth stating: the live runner's `$self` is now main's file, so reexec_if_changed re-execs the runner
whenever main's boxqueue changes (merge, checkout, hand edit; a non-parsing file is refused once). That is the
intended RE-EXEC design and better than the old stale lane copy, but it means a lane's NEWER boxqueue (new job
grammar/verb) is NOT what runs its jobs until merged: the lane's `add` writes jobs the older main runner may reject.
Previously a lane-started runner would have been that lane's version. Lane self-tests are not affected: every
boxqueue/queuemon test uses PCREC_BOXQUEUE_DIR/QUEUEMON_QW stubs or copies the lane's script into a scratch "main"
(S4380/S4382 do: `cp "$here/queuemon"`, `cp -r "$here" "$R/scripts"`), so a lane's change cannot pass while testing
main's copy. A live-queue lane that wants its own boxqueue must use PCREC_BOXQUEUE_DIR; NOTES should say so.
S4382 does assert the runner cmdline contains `$R/scripts/boxqueue run`; the live paths `queuemon stop` ($ms/safekill)
and QUEUEMON_SCRIPTS override are untested.

## PROBED-AND-HELD
- queuemon `start` from a lane copy (scratch, S4380 shape): main's queuewatch ran, `stop`/status use $ms; precedence
  QUEUEMON_QW / QUEUEMON_BOXQUEUE override per helper over QUEUEMON_SCRIPTS (read, 4 uses of $ms all consistent).
- queuemon row-8 `bash $BQ start` now runs main's boxqueue start (rself==self there): no loop.
- boxqueue live-queue Q is main's `.boxqueue` regardless of copy, so rself keeps one runner per queue.
- Fallback when main has no scripts/queuemon: ms=here (works, loop runs the copy; only for pre-queuemon mains).
- wtprune cost: real repo, 454 procs, dry run 2.6 s vs 1.8 s for main's old copy (+0.8 s: one `tr` fork per proc);
  acceptable. cmds empty => gate skipped; `grep '^/'` exit status harmless (no set -e, set -u only).
- No false KEEP in the real tree today: 0 targets kept by "command line"; 3 bash procs naming worktrees/.mgr paths are
  not worktree targets.
- battery.sh / fullsuite_job cwd = tree (cd at line 81): left by intent verified. gestalt (60/120 s timeout),
  statusline (timeout 1-2 s) bounded: verified by reading.
- Not run: any --apply, any make/suite, the live queue/queuemon.

## End
CRITIC COMPLETE
