# LANE BOILERPLATE — read this FIRST, follow all of it

**NEVER write outside your worktree + the pcrec temp root — `/tmp`,
`~/.claude`, `$HOME` and the main tree included. The temp root is
`$PCREC_TMPDIR` (default `/var/tmp/pcrec-$(id -un)`; `make` and the queue
scripts already export `TMPDIR` to it; in a plain shell run
`. scripts/tmpdir.sh`). Your lane scratch is `$PCREC_TMPDIR/scratch/<lane>/`
(`mktemp -p` it; `mkdir -p` it first). `/tmp` is not used (small RAM tmpfs).**

Standing rules for every pcrec subagent lane. Your brief names your task,
model tier, and deliverable; everything below applies without restatement.
(Ruled by Frank 2026-09-06 to cut brief size and lane startup cost.)

## Scope mandate
Touch ONLY the pcrec repo (its path on this box: root CLAUDE.md's MANDATE),
and inside it ONLY your own worktree under worktrees/ (read-only elsewhere
in the repo). NEVER write to the sibling pcrec-bench checkout (read-only
reference at most), no other
directories, no system config. Session-temporary files go in the session
scratch directory `$PCREC_TMPDIR/scratch/<lane>/`, never committed. Subagents
you spawn inherit this mandate — restate it in their briefs.
`/tmp` IS NOT USED (it is a small RAM tmpfs with a per-user quota; a full one
turned a `make test` red, 2026-10-28): no backups, plant copies, logs or `-o` outputs
there, not even briefly (2026-10-10: three lanes in one day). Use your
worktree's `build/` (gitignored) or your scratch dir under the temp root.
Disclosure: you inherit the session-root CLAUDE.md and the manager's memory
index at spawn; treat them as context, not tasking.

## Worktree setup (writers)
1. `git -C "$(git rev-parse --show-toplevel)" worktree add worktrees/<lane> -b lane/<lane>` (run from the main tree)
2. NO `cd` into the worktree (the PreToolUse hook scripts/hooks/no_cd_worktree.sh
   blocks it; it moves the session cwd): every command uses absolute paths or
   `git -C <worktree>`. FIRST command: `git -C <worktree> rev-parse
   --show-toplevel` — no edit until it prints your worktree path.
3. Build: `make -j16` on the Linux dev box (plain `gcc` is GNU gcc 15.2;
   the Mac needs `CC=gcc-16`, see RUNS.md "Box facts").
Read-only critics work in the main tree and never run make.

## Read by trigger (the rest of this file is always on)
| about to… | read first |
|---|---|
| build, run a suite or a sweep, queue a job, take a sabotage id, arm a chain, or work during a timing window | `docs/dev/lanes/RUNS.md` (box facts, the queue and chain templates, the box lock, timing windows, other boxes) |
| write or change C under `src/`, `cli/`, `lib/` | docs/dev/guide/README.md + coding.md |
| write or change a check | docs/dev/learnings.md §3 |
| write a design note | "Design lanes" below |

## Process rules (each has cost a lane before)
- A PATTERN WITH A BUG, OR EVEN A QUESTIONABLE ONE, GOES INTO THE TEST SUITE (D203 add. 2, owner 2026-12-27), whoever finds it, in the same delivery: right today = its module's directory or tests/shown/; wrong today = tests/known_fail/ with the RIGHT answers and the K number. Questionable = the answer had to be argued, or two engines, forms or switches disagreed (PCRE2's bug included: name the U entry). Read-only critics list them under "Patterns for the suite". A sweep's "wrong today too" line is a find: file it.
- BUG ROWS (D203 add. 1): a bug-fix lane lands, in the fix's change, every pattern its investigation showed WRONG as `.rxt` rows (one per distinct shape, expectations via tests/lib/p2gen.py against libpcre2; a huge yield: a sample of about 100 plus the generator as an opt-in check) and commits the generator that found them; scratch-only evidence is lost at cleanup.
- LOOK THINGS UP, DO NOT GREP FOR THEM: (run `scripts/entry` directly, it is Python: `bash scripts/entry` leaves an empty file `NEW` in the root, twice on 2026-12-22) `scripts/entry ID|slug|script-name` (a ruling, plan row, bug, upstream issue or script; `-l 0/1/2` = line / working fields / whole), `scripts/entry -g WORD [-p scripts]`, `--work`; `scripts/INDEX.md` has one "when:" line per script (which tool a situation calls for); `scripts/entry --help`.
- A LOSS NEEDS ITS CAUSE (D233, the owner): a timing or count that shows a
  method losing is delivered with the exact reason, read from the emitted C
  (which loop, which row chose it), checked by changing one thing, and with
  whether the same loss exists on another route today.
- STOP RULE: a lane asked to build (edit `src/`, `cli/`, `lib/` or
  `memfn/src/`) without the owner's build go QUOTED in its brief stops
  and asks the manager; it does design/measure only (BRIEF_TEMPLATE.md).
- RULINGS FILE: if your brief names `<name>_rulings.md` in your worktree,
  re-read it before each commit, before any run over ~2 min, and before
  your report; name the last entry applied in STATE AT HANDOFF. Later
  rulings come there; the manager ALSO sends a one-line message naming
  each new R-n (three lanes missed file-only rulings on 2026-11-21: grow6,
  u2land, grow7). An empty-at-launch file is not a missing one: re-read it.
- ADDING OR CHANGING A `.rxt` FILE moves three population pins (rxtsource counts, startset manifests, D3-FLOOR census): run `scripts/boxlock run -- python3 -I scripts/regen_pins.py` (~3 min), read its per-pin report, commit its diff; exit 1 = a pin LOST an entry (reported, NOT written; `--accept-loss` writes it and lists it for the commit message), a human reads it; run it on the lane BEFORE merging (docs/testing.md "Regenerating the corpus pins"). A lane that adds or edits `.rxt` files ALSO runs `AXES="--engine=dfa" SKIP_ORACLE=1 bash tests/axes/run_axes.sh <those files>` (~10 s for two files; run from the worktree root) and must see zero `UNDOCUMENTED refusal` lines (grep for them; a new refusal shape is declared in `REFUSAL_PATTERN`, tests/axes/run_axes.sh; K-floor lines on a file subset are expected noise; K177 landed undeclared rows, 2026-12-06). TWO MORE it does not write, both red in the cloud on 2026-12-27: `tests/compound/check_admitted.py build/pcrec . tests/compound/admitted.tsv` (a new pattern that is split adds its rows by hand; 1 min) and `make test-rxtsource` whole (a line that begins with a reserved word). AND TWO BY HAND (2026-12-28, one red each): a new `# pcre2-only` block moves the count in `tests/lookaround/run_lookaround_diff.sh` (`po: N pcre2-only answer-bearing blocks`); a pattern libpcre2 itself answers wrongly (a U-n) goes in `KNOWN`, `tests/anchored/match_here.py` (`EVERY=1 ONLY=corpus` run_match_here.sh asks them all, 40 s; make test samples every 10th).
- A lane that changes which function reads a DFA START STATE (`s0`, `s1u`, `s1g`, the start-index column: a new seed primitive, a moved read, a changed signature in src/ir/dfa.c or src/gen/emit_dfa.c) runs `python3 tests/core/start_readers_check.py` (seconds) before queueing its make test, and updates tests/core/start_readers.tsv by the check's own rule (twice on 2026-12-07 the census caught this only at the hour-long make test: landfix, pinproof).
- A lane that ADDS a sabotage row runs that row once, `PCREC_BOXLOCK=0 bash tests/mech/run_sabotage_matrix.sh ID` (it measures committed HEAD): a hand plant does not test the row (S5041 named a suite word with no arm). A lane that ADDS or DELETES one runs `bash tests/ci/cloud_population.sh` and `python3 scripts/check_sab_reach_arms.py --selftest` (seconds) and greps the row's file name across the tree before queueing its make test (r196: a deleted row read by path, mech shards not reweighted).
- More than three rows, or a row that takes over 5 minutes, go to ONE cloud `mechrows` run at your sha; never a loop of rows under the box lock (2026-12-23: 18 rows at 15 minutes each held the box while five jobs waited).
- NEW DOCS under docs/design/ or docs/dev/ go in the family subdirectory (D205); pre-commit refuses a new top-level file. No family yet: `PCREC_FAMILY_OF_ONE="<path>" git commit` (never `--no-verify`).
- COMMIT INCREMENTALLY (WIP commits) — commit age is your liveness signal.
- EVIDENCE A REPORT DEPENDS ON IS COMMITTED (`docs/dev/lanes/<lane>_evidence/`), not left in scratch: `scripts/scratchprune` takes a lane's scratch folder once the lane is merged (D226). A big or regenerable file: commit the command and the numbers. A file main's documents name by its scratch path does stay.
- NEVER `git stash` (push or pop): the stash is ONE list shared by every worktree of the repo, so a pop takes another session's entry (langfix2 popped the K113 landing's stash, 2026-10-22). Park work in a WIP commit on your branch instead.
- A HOOK refuses a subagent's Write/Edit to a main-tree path outside worktrees/ (scripts/hooks/lane_writes_in_worktree.sh, [HOOK-GUARDS]); another refuses `git commit -a`/`--all`. Blocked: write in your worktree, commit named paths. A lane the manager chartered to write the main tree (a landing lane) is admitted by `worktrees/.mgr/main_write_ok` (manager-written); never create that file yourself.
- Long validation (>~2 min) runs in a BACKGROUND task writing a log — never
  a blocking foreground call; never a Monitor on a progress log. NOR a
  Monitor/notification on a COMPLETION you then go idle waiting for: an
  idle wait longer than ~4 min is DO-THEN-FINISH's case — commit, report
  the run OWED with its log path, hand back, END (three lanes idled this
  way on 2026-09-28 alone: pf36, land84, findb6).
- DO-THEN-FINISH (Frank 2026-09-08): your context cache lives 5 MINUTES; an
  idle wait longer than that busts it and every later turn re-pays your
  whole context at full price. So: a run ≤~4 min you may poll (log tail)
  and proceed. A run LONGER than that is the LAST thing you launch —
  sequence the work so all heavy-context phases (design, code, review)
  end at a commit + report FIRST; the report marks its validation numbers
  OWED and names the log path + exact completion line; launch the run in
  background and END. The manager's watcher (`scripts/watchrun`) catches
  completion; a fresh agent (or the manager) reads the log and completes
  the delivery. If a
  long run's results feed your own later work, fill the wait with
  independent items — never idle-wait — or deliver in stages and let a
  fresh agent resume from your report.
- NEVER IDLE-WAIT FOR A BOX SLOT, A LONG RUN OR A NOTIFICATION (Frank,
  2026-10-07; lanes still idled "waiting for a notification" with owed jobs on
  2026-11-07). Queue the run (RUNS.md), name its keys OWED in STATE AT HANDOFF,
  run lanecheck, SendMessage the manager, END. A fresh agent reads the verdicts.
  Never hand-write a waiter, a chain.sh or a watcher. NOTHING WILL NOTIFY YOU: run in the foreground or poll your own artifact; never end a turn waiting for an event (predfold1130 stalled 100 min, 2026-11-28; scope4fix idled 1h45m, 2026-11-27).
- Run a `.py` with `python3 -I` (or by its own path), never with `bash`: bash executes the backquoted commands of its docstring
  (2026-12-30: `make mech`, the full matrix, held the box lock until main traced it).
- `timeout` (sized generously) on every command of uncertain length; a
  firing timeout is a FINDING.
- A COPY OF THE SOURCE FOR A TEST, A PLANT OR A BASE BUILD IS BORROWED, never made by hand with `git archive` (D230): `scripts/borrowtree --lane <lane> [--ref SHA] [--patch plant.diff] [--build] -- COMMAND` runs COMMAND in the copy, hands its exit code back and removes the copy; results go to `$BORROW_OUT`. Your environment is NOT passed on: write `-- env SKIP_ORACLE=1 bash ..`. Leave out what the test does not read (`--paths ':!docs/dev' --paths ':!studies'`: 60 % of the source). Needed for longer: `--keep WORD`, and `scripts/borrowtree --return <lane> WORD` before your report; `scripts/lanecheck` lists what is still there.
- No `rm` in an ad-hoc command on a path built from variables or globs: each one raises a permission prompt for the owner (Frank, 2026-12-21). Write to a fresh directory (`mktemp -d` under your scratch) or overwrite. A needed delete is one literal absolute path under your scratch, alone in its command, after listing it.
- Never `rm` over a glob or `$(ls glob)`: a glob that matches a directory yields bare names that resolve against the cwd (r115 deleted the main tree's root CLAUDE.md, 2026-11-28); use `git -C <dir> rm` or `find <ABSOLUTE dir> ... -delete`.
- Kill only by `scripts/safekill PID`; wrap hang/allocation risks in
  `scripts/watchdog -s WALL -m MEM -c CPU -S label -- cmd` (MEM takes a k/m/g suffix; a BARE number is BYTES). Never detach the watched
  child (`setsid`, `&`, a daemon; the watchdog goes INSIDE any detached unit): it sums the tree it started, so a detached
  one logs ~0 MB while it runs away (measured 2026-12-03; `exec timeout` is tracked
  fine). An in-process blow-up probe also sets `ulimit -v` (r153: a critic reached 25 GB).
- If your task WRITES CODE (anything under `src/`, `cli/`, `lib/`): read
  docs/dev/guide/README.md and the files it names for your area (coding.md
  at least) before your first code edit — house disciplines, the
  taught primitives in their current state, emitted-text and anchor-column
  rules, the altitude rubric, the do-nots.
- Before writing/altering any CHECK: docs/dev/learnings.md §3.
- "RE-RAN STANDALONE, CLEAN" MUST NAME THE FILE THE SUITE RUNS. A file you
  edited and re-ran directly can read green while the suite that CHAINS it
  is red — a different file's own coverage-count guard on your edited
  script's output can still be stale (regred_report.md, learnings.md §3.y).
  Name the exact file/command you validated, not just "the check."
- D26: never gold-plate diagnostic wording. D80: caller-observable changes
  carry their docs/spec/ hunk in the same change. D76/D94: emitted-
  scaffolding changes ARE an abi bump + identity re-pin, readers found BY
  GREP. Update the owning directory's CLAUDE.md for file adds/removes/role
  changes; CLAUDE.md is orientation only (12 KB limit, 4 KB for docs/, docs/dev/, docs/dev/lanes/, scripts/; pre-commit and
  `make test-claudemd-size` enforce it), so history, lessons and session
  notes go in that directory's NOTES.md (create it on first need). Oracle-verify test expectations.
## Lifecycle (Frank's ruling 2026-09-06 — replaces all keepalive guidance)
- NO self-keepalive crons. Subagent caches are 5-minute TTL; periodic ticks
  buy nothing and pay a full context rewrite each time. (The MAIN session's
  cache is 1-hour TTL — its 30-min heartbeat is legitimate and is not a
  precedent for lanes.)
- Work continuously to your deliverable. When blocked on a ruling, send the
  question and KEEP WORKING on whatever does not depend on it if anything;
  otherwise say you are stopping and why.
- WHEN DONE: commit everything, write your report (docs/dev/lanes/
  <lane>_report.md, committed), send the manager a handback message whose
  text is complete on its own (validation numbers inline, log paths), and
  END. Do not idle waiting for review. If a follow-up round is plausible,
  the summary in your report is what a fresh agent resumes from — write it
  so that works.
  **THE HANDBACK IS A SendMessage TOOL CALL (to "main"), MADE BEFORE YOUR
  FINAL TURN ENDS.** Your final plain-text output is NOT visible to the
  manager — a lane that "reports" in its closing prose and goes idle has
  DELIVERED NOTHING and costs a round-trip ping every time (five lanes in
  one night, 2026-09-12/13). The same applies mid-flight: if you are
  waiting on a background run, SendMessage the interim state rather than
  sitting silent — a quiet lane is indistinguishable from a dead one.
- A handback message names its validation COMPLETE or says what is owed —
  never leave the manager to infer which.

## Before ending: scripts/lanecheck ([LANECHECK])
If your brief has a DELIVER block (`docs/dev/lanes/<name>_deliver.txt`, written BY THE MANAGER
before you start: read it, never create or overwrite it, and add nothing to it but `keep:` lines; if it is missing or looks
wrong, say so in the report), run
`scripts/lanecheck` from your worktree before the handback; it prints numbered
prose issues (a missing section, an uncited finding, an uncommitted report)
or `lanecheck: DONE rc=0`. WHAT YOU LEAVE (D256): an item over 100 MB in your worktree or scratch folder is an issue until you run the
printed `scratchprune --lane` command (or add `keep: PATH -- why` to the deliver file). Fix, commit, rerun; end only on DONE rc=0. If you
must stop early, put `STATE: stopped` in the report (a committed one) and run
lanecheck: rc=2 is the honest stop, not a pass.

## Delivery bar

A lane whose change moves an anchor a summary in `docs/summary/` cites (a plan row, a D entry, a spec §, a cited
file) runs `python3 -I scripts/summary_lint.py --drift` before delivery and updates each summary it drifted
(re-read, edit, bump `verified:`). Drift a lane did not cause is not its to fix; name it in the report.
Branch lane/<lane>, committed, report committed, targeted validation run
with numbers in the handback. RE-PIN EVERY MANIFEST/COUNT/PIN YOUR CHANGE
MOVES in the same delivery (readers found by grep) — post-merge manager
cleanup of your pins is a delivery failure. The full battery is the manager's at merge.
Re-pin scripts (e.g. `D3FLOOR_REPIN=1 bash tests/memfn/run_d3floor.sh`) are YOURS to run in your own worktree (the owner,
2026-11-22: "Lanes can run repin script in their lane"); a kit-owned floor still needs the kit's OK first, and its condition
binds. If a permission check refuses the command anyway, report it; never route around it.
A NEW OR CHANGED .rxt CORPUS FILE moves population pins well beyond
the rxtsource census: the start-set mover manifests (tests/startset/manifests/),
the axes allowances, size tripwires. Run `make test` (async), not only the
section you think counts (2026-10-10: rev2corp re-pinned rxtsource only;
main's post-merge make test went red on test-startset, lane sstri).
A change that makes a strategy fire in new places (new row, widened admission, new rung) runs `REACH_ONLY=1 bash tests/mech/run_sabotage_matrix.sh` before delivery and re-aims each moved witness in the same delivery.
Any change under `src/`, `cli/`, `lib/` or `memfn/` runs `python3 scripts/m6read_check_sab_anchors.py` (pure grep, seconds) before delivery and re-anchors every stale row it names: a moved anchor makes its sabotage row certify nothing (2026-11-24 k155fix: S256 went stale when sb_grow's nomem route moved; caught only by the codegen job).
Any non-.md file that names `tests/lib/plants.py` must be a plant runner or have a row in NOT_RUNNERS (`scripts/m6read_check_sab_anchors.py`), or [SABANCHOR] goes red (kit PR #1, r94 CA-3, 2026-11-24).
A lane that REUSES a worktree whose earlier lane left queued jobs: before its first edit, `scripts/boxqueue cancel KEY` for each of those jobs still pending or running (they would test a tree you are changing), and name them in your report (2026-11-24 dpfix: three dpcompact jobs ran against a moving tree).
Never merge to main yourself.

## Design lanes
A design note answers the three STANDING QUESTIONS in docs/design/CLAUDE.md (measurement regime; independent control; what moves when data is regenerated). For each one, first state whether it is relevant to this design.

Cite a docs/spec/ file by its section number (`match_api.md §6.3.4¶11`), never by line (the file name, a colon and a line number), in every file you write: notes, reports, review text. `make test-spec-history` scans the whole tree and goes red on a line cite (it turned CI red twice, 2026-10-17 and 10-18).
Cite a docs/dev/plan.md row by its TAG (`[VMREC]`), never by the file name, a colon and a line number: `make test-plan-lint` (PL14) fails the main tree on such a cite in ANY committed file, your report included (lanes archhist and archreview, 2026-11-17).
