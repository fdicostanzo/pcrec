# NOTES — history, lessons and rationale for this directory

Not auto-injected. CLAUDE.md is the orientation guide; text moved here verbatim from it (2026-10-22, size limit) lives below.

## Run-control family: per-tool entries (boxlock, chainrun, watchrun, verdict, boxqueue)

  - boxlock — the box's ONE heavy-run lock (`flock` on main tree `worktrees/.box.lock`; override `PCREC_BOXLOCK_FILE`). `boxlock run [--label L] [--wait S|--no-wait] -- CMD` (busy = wait, naming holder; exit 75 under --no-wait); `status` (0 free / 1 HELD / 3 HELD-ORPHAN); `held` (nesting is deadlock-free via `PCREC_BOXLOCK_HELD`); `PCREC_BOXLOCK=0` unlocked. Taken by default by perfrun, battery.sh, the mech matrix (not VALIDATE_ONLY), emit_sweep.py corpus/`--variant`/`--data` sweeps, `make test-axes`/`test-ksweep`. Self-test `tests/boxlock.test`.
  - chainrun — `chainrun [--fg] [--lift FILE] [--keep-going] [--logdir D] [--tree D] [--name N] STAGES` / `--check STAGES`; stages file `NAME heavy|light CAP COMMAND...` (CAP seconds/`none`/`ttune`); heavy stages take boxlock; stage verdict by `verdict --no-rc-lines --rc RC`; `== CHAIN DONE` / `== CHAIN FAILED stage=...`; one chain or `--lift` waiter per tree (second REFUSED 75); detached by default. `tests/chainrun.test`.
  - watchrun — `watchrun [--on chain|stage] [--quiet-min N] [--every S] [--max-hours H] LOGDIR|TREE` or `--log FILE [--pid P] [--done ERE]`; exits ONCE with one line: 0 END/DONE, 2 NOT ARMED, 3 QUIET, 4 DIED, 5 LOCK-ORPHAN, 6 CAP. `tests/watchrun.test`.
  - verdict — `verdict [--rc N] [--no-rc-lines] LOG...` -> `VERDICT GREEN|RED|INCOMPLETE` (exit 0/1/2); reads make error lines (Linux `Makefile:N:` form too), `TOOL: DONE rc=N` trailers (perfrun, emit_sweep.py), mech COMPLETE/FATAL, battery/chainrun trailers; never a FAIL grep; no completion line = INCOMPLETE. `tests/verdict.test`.
  - boxqueue — the box's ONE job queue (`<main>/worktrees/.boxqueue/`, `PCREC_BOXQUEUE_DIR`; contract = script header, docs/design/plan_row_bodies/BOXQUEUE.md). Job = executable `PRIO-OWNER-REST` answering `--dry-run` (declares REQUIRED `boxqueue: cap|patience|expect`; failure refuses enqueue, 65), `--ready` (0/75/76/77), and the work (under boxlock; green only if verdict not RED and every `expect` met). Commands: `add`, `batch --owner O --prio P [--lift F] [--tree D] STAGES`, `plan`/`--dry-run`, `status`, `state|after|retry|cancel KEY`, `start`, `run [--once]`. One runner per queue. [WATCH-IDLE] gates at add/retry/batch: bare `expect none` refused (use `expect none reason=WHY`); `expect NAME=N [log=PATH]`; a `last=` expect needs `boxqueue: witness NAME=LINE`, ERE must not end in `$`; IDLE-SUSPECT alarm (never kills; `BOXQUEUE_IDLE_*` unmeasured defaults; `boxqueue: idle-ok [SECONDS]` opts out). [runnerfix] NO SILENT SKIP (every skipped pending job logs a reason) and the runner re-execs itself between jobs when its script changed. [QORDER] START ORDER = the shortest expected run among the READY jobs (`boxqueue: est S`, else cap; `run-total S` = the UNSHARDED total a shard counts as), by the declared `ORDER_ROWS` table (reservation, override PRIO<100, starved 14400 s, length; ties by name; every number unmeasured); a PRIO of 100+ no longer orders the queue. [QUEUE-CAPKILL] the cap kills the job's group + tree + any `boxlock holders` straggler (marker `running/NAME/capfired`, `capkill.log`). A `.window` takes `not_before=`; queuewatch raises WINDOW-MISSED. Detail: BOXQUEUE.md. `tests/boxqueue.test`.

## Files entry: emit_sweep.py

- emit_sweep.py — [BSWEEP] committed emitter byte-neutrality sweep (REF vs WORKING pcrec; streams: corpus argv, `--engine=vm`, `--emit-ir --engine=vm`, composition, `--emit-facts`, tally streams `emit-ir-auto`/`stderr`); options `--extra`, `--arms start`, `--variant`, `--trace` (via trace_diff.py), `--census-ref-re`, `--census-facts-keys`, `--facts-declared-moves FACT:COL:FROM>TO` (the facts stream's declared delta, judged both ways per pattern; D172 S2 commit 6's span-slice fact used yes>no, a fact [COVER-CAP] stage 1 deleted), `--dumps-declared-rows`/`--dumps-declared-gone FLAG:KEY` (stream 5's declared moved/removed registry rows, judged both ways, real comparison only; span_pick 1f's `--list-axes` lost `fd-r8`/`fd-ndisp`), `--data KIND OLD NEW` ([KNOW-SRC] data-mover census; standing check tests/findings/run_findings_tests.sh §13), `--patterns-file/--no-corpus/--every/--streams`, `--emit-pins`; arms for `-fmemfn-simd`/`-fcomments` ([SWEEPARM]) and the finder deny `--memfn=no-fd-d1` (`fd-r0`/`fd-r5` retired at B4', `fd-r8`/`fd-ndisp` at span_pick 1f); one pool across streams; takes the box lock when sweeping corpus streams. See docs/testing.md "Emitter byte-neutrality sweep".

## Files entry: battery.sh

- battery.sh — [TT-12] `battery_v5` merge/close chain (test, strict, axes, san, alloc, lint, mech, recidentity LAST per D136) as one detached self-logging run under `build/battery_<ts>/` with `trailer.log` ending `== BATTERY DONE rc=`; poll the trailer. The `axes` stage exports `AXES_FULL=1` (full tiered product; the sweep states its tier). `BATTERY_STAGES` names stages. san/lint stages pass the resolved `CC` from `tests/lib/cc_resolve.sh` explicitly. Lanes do not run the whole battery (docs/dev/lanes/tt12b_report.md).

## Moved from CLAUDE.md, 2026-10-22 (4 KB hot-path limit): the full pre-trim text


Shell tooling for the development process itself, not for building or testing
pcrec (the Makefile owns that). Each script's header is its contract; this
file is the index and the standing rules.

## Standing rules

- Maintenance: update this file when scripts are added/removed or change role.
- Self-tests for these scripts live in `tests/` here, run ON CHANGE via
  `make testscripts` / `make -C scripts test`, NEVER in `make test` (D48).
  Every case is bounded by coreutils `timeout`, never by watchdog itself (a
  control must not share a mechanism with what it controls). Run singly:
  `timeout 300 bash scripts/tests/NAME.test`. See tests/CLAUDE.md.
- Killing: `scripts/safekill PID` (kills the PID's group AND ppid-descendant
  tree, prints an audit line first). Never `pkill -f` / `pgrep -f` polling.
  `--pgid G` kills one group. `-f/--pattern PAT` (ERE on /proc cmdline) drops
  safekill's own pid and the caller's ancestors unconditionally, REFUSES
  (exit 2) on more than one candidate unless `--all`; `--list` previews;
  `--under PID` / `--cwd DIR` narrow. Never interactive. TERM then KILL after
  `--grace` (3s); `--term-only`, `-K`. Exit 0 killed / 1 none matched / 2
  refused-ambiguous / 125 usage. Discovery is pure /proc reads (darwin: one
  `ps -axwwo` call; self-protection covers $$'s descendants too).
- Run-time bound: `scripts/watchdog -s WALL -m MEM -c CPU -S label -- cmd`
  (`-m` takes k/m/g, a BARE number is BYTES; `-c` is sampled tree-CPU limit,
  exit 123 `cpukill`; 124 timeout, 122 memkill; `-l -k -i -L` also; env
  `WATCHDOG_TIMEOUT/MEM/SECTION`, CLI wins; no `-s`/`-m` = metrics-only).
  Counts and kills the child's whole SESSION, every process group in it (so a
  `timeout` under a shell is covered; a descendant that calls `setsid` is not).
  Polls /proc tree RSS (not RLIMIT_AS: ASan VA). Child stdio untouched; one
  stderr line on a breach, one greppable log line per run (`peak_rss_kb=0`/
  `cpu=0.00` = fast-run marker). Not inside per-case loops. Keep
  `tests/lib/gen_timeout.sh` `gen_run` (D45) in sync when flags/log format
  change. The `exec` in the setsid wrapper is load-bearing (else kill hits an
  empty group). Darwin: perl `POSIX::setsid()` + `exec`; `ps` collect; no
  bash 4 (`${x,,}`, `mapfile`, `declare -A` via variable flag); mkdir lock
  without `flock`.
- Worktree removal: `scripts/wtprune` (dry run), then `--apply [NAME..]`; never
  raw `git worktree remove`/`rm -rf`. A worktree is removed only if EVERY gate
  passes (direct child of `worktrees/`; not locked; HEAD ancestor of main;
  clean; quiet `--quiet-min` 120; no cwd inside — unreadable evidence = exit
  2; not `.mac-suite.lock` owner; not in `worktrees/.wtprune.keep` nor
  containing another worktree; not named by a pending or running box-queue job,
  2026-12-22: job 230 lost its pruned tree while it waited). It goes by a
  written list through `saferemove.py` (D226), never git's own removal, and
  not at all with a submodule, another repository's worktree or a repository
  no test made in it.
  Dirty/unmerged/nested: `--apply --force NAME..` (named only; relaxes only
  gates 1/3/4, saves the diff and the untracked files to
  `worktrees/.wtprune.force/` first; no complete copy, no removal; a failed
  removal is left on disk, never `rm -rf`). `--delete-branches` = `git branch -d`.
  Non-git entries (cells, scratch) only via `--dir NAME`, which takes that
  directory alone (r323: it took every removable worktree too). Logs to
  `worktrees/.wtprune.log`. Bash 3.2-clean. Self-test `tests/wtprune.test`.
- Heavy run control (see the run-control family below): take the box lock
  (`scripts/boxlock status` / `boxlock run`), queue with `scripts/boxqueue`,
  chain with `scripts/chainrun`, poll with `scripts/watchrun`, read results
  with `scripts/verdict` — artifacts, never process greps. Do not hand-write
  chain.sh/waiters/watchers.
- THE COMPLETION CONVENTION: a tool that ends a run prints ONE `TOOL: DONE
  rc=N` line on every ending (pass, red, refusal, traceback); `verdict` and
  `watchrun` (default `--done`) read it with no per-tool rule. Chosen over a
  per-job declared completion ERE (a control written by the author of what it
  controls). New long-running tools must follow it.
- D27 cells: `mk_d27_cell.sh` allowlist is REQUIRED per invocation (no default);
  the cell gets an empty `git init` boundary and the hygiene check must prove
  `git -C <cell>` reads no history.
- Hooks are opt-in, installed ONLY by `make hooks` (copies to `git rev-parse
  --git-path hooks`); bypass `git push --no-verify` / `git commit --no-verify`.
  No CI auto-install (D2).
- emit_sweep.py: any emitter refactor claiming "moves no emitted byte" is proved
  with it (all four+ streams under `--features all`); floors are pinned in the
  script's `PINS` / `DIFFER_PINS` / `COMPOSITION_EXTRA_PINS` / `VARIANT_PINS`
  and are PER ARM (an arm with no entry prints `COMPOSITION FLOORS: NOT
  APPLIED`); a new deny/force flag needs a DIFFER_PINS cell (byte+utf8,
  c-default+c-vm) and a mech sabotage planting its arm dropped; scratch in
  `build-emitsweep/` (gitignored); self-test `tests/emit_sweep.py.test`; every
  ending prints `emit_sweep: DONE rc=N`.
- cls_identity.py is a script, not a make target (needs a reference revision;
  main-vs-main is vacuous); scratch `build-clsid/`; two positive controls.
- Plan edits: `scripts/plan_lint.sh` must pass (17 rules PL01-PL17, all FAIL,
  no baseline); pre-commit runs it `--staged` only when plan files are staged,
  plus the spec-history checker (`tests/spec_history/spec_history.py ROOT
  --staged`) for citable text / staged specs.
- Spec TOC: `spec_toc.py` rebuilds the generated TOC of a numbered
  docs/spec/*.md (rule: docs/spec/CLAUDE.md "Numbering and citation").
- Generated embeds are committed: `make gen-findings`, `make gen-measures`
  (embed_text.sh, ksgen.c); `tests/findings/` §3 and `tests/knowledge/
  meas_store_check.c` are the drift checks. ksgen is C and outside `src/`
  because every `src/**/*.c` links into the test reference compilers.

## Files

- mk_d27_cell.sh — creates a D27 author's worktree (delivery) plus a non-git, allowlist-filtered CELL; prebuilds build/; self-verifies hygiene; prints diff-back/review/teardown commands.
- measure.sh — builds/runs one `tests/probes/` probe, archives `docs/measurements/<probe>.txt` (D35); `--stale` checks stamps without re-running; reports are evidence, never an oracle.
- watchdog — wall/RSS/CPU supervisor (rule above). tests/watchdog.test (15-16 = nested/direct-TERM no-orphan, 17-21 = a hog or sleeper under `timeout` in the child's session, tmporphan 2026-12-05: the watchdog traps TERM/INT/HUP and stops its child's session first, because the child lives in its own session and an outer group kill only reached the supervisor).
- size_diff — [ART-SIZE.1b] `size_diff OLD.tsv NEW.tsv`: per-pattern movement of `docs/dev/artifact_size_log.tsv`-shaped logs (SIZE exact; gcc CPU with `SIZE_DIFF_CPU_RATIO` 1.25 and `SIZE_DIFF_CPU_ABS` 0.05s). Examination, not a gate.
- tests/ — self-tests (watchdog, safekill, wtprune, boxlock, chainrun, watchrun, verdict, boxqueue, hooks, emit_sweep.py, trace_diff.py ...).
- alt_census.py — [ENG-ISL] alternation-shape corpus census (own conservative scanner; lower bounds; not a gate).
- safekill — rule above. tests/safekill.test.
- wtprune — rule above.
- hooks/pre-push — [TT-1] full `make test` push gate; `make hooks`.
- hooks/pre-push-light — light push gate: tree-wide plan lint + spec scan + `make strict`; `make hooks HOOKS=pre-push-light` installs it AS pre-push; self-check `tests/hooks.test`.
- hooks/no_cd_worktree.sh — PreToolUse(Bash) hook (.claude/settings.json): blocks `cd` into `worktrees/` and chained `cd`; allows `git -C`, absolute paths, quoted cd, `( )` subshells; fails open.
- hooks/no_stale_claudemd.sh (+ test_no_stale_claudemd.sh) — PreToolUse(Read|Write|Edit|NotebookEdit) hook: blocks a file under worktrees/<n>/ when a CLAUDE.md on its path from the worktree root exceeds 32 KB (stale pre-de-bulk copies get auto-injected into context); use Bash for such paths; fails open.
- hooks/post_compact.sh — SessionStart(compact) hook: prints re-entry instruction, docs/dev/owner.md and docs/dev/wake.md up to WORK QUEUE; read-only, exit 0; relies on those files being current.
- check_claudemd_size.sh — CLAUDE.md size gate (`--all`, `--staged`; one limit table: 12 KB, root 20 KB); `make test-claudemd-size`, pre-commit row. Failure: move history/notes to NOTES.md.
- hooks/pre-commit — [PLAN-LINT]/[SPEC-HOOK]/CLAUDE.md-size opt-in commit gate (`make hooks HOOKS=pre-commit`); `PCREC_HOOK_TRACE=FILE` for the self-test (tests/spec_history/run_hook_selftest.sh, `make test-spec-history`).
- plan_lint.sh / plan_lint.py — docs/dev/plan.md linter; modes: none, `--staged`, `--selftest`, `--stale` (informational, run at wake), `--rules`; `make test-plan-lint`.
- battery.sh — [TT-12] `battery_v5` merge/close chain run as one detached self-logging run. Full entry in NOTES.md.
- emit_sweep.py — [BSWEEP] committed emitter byte-neutrality sweep (REF vs WORKING pcrec); rule above. Full entry in NOTES.md.
- trace_diff.py — [START-TABLE] selection-trace diff (ordered per (pattern,arm); `--declared`, `--keys`, `--order SLOT=ordered|set`; exit 0/1/2); tests/trace_diff.py.test.
- cls_identity.py — [CLS-TREE] S3 byte-identity instrument (encoding-axis sibling of emit_sweep.py); docs/testing.md "S3 triple-sweep identity instrument".
- compile_time_census.py — compile-time (rusage CPU) census over cls_identity's population; measurement, not a gate.
- embed_text.sh — [FINDINGS] B1 build script: embeds `src/findings/<name>.rxt` into `src/core/findings_store.inc` (`make gen-findings`); `EMBED_KIND=measures` writes `src/core/measures_store.inc` from `measure_store/<id>/<rev>/set.tsv` ([MEASURE-SET] M0, `make gen-measures`). POSIX sh + pinned `LC_ALL=C od -An -v -tx1`.
- ksgen.c — [KNOW-SRC] K2 embed generator `ksgen KIND OUT FILE...` (arms in `gen_arms[]`; `analysis` arm = former findgen.c writing `src/core/findings_table.inc`; `measures` arm writes `src/core/measures_table.inc`); refuses a block with no provenance source / a non-`authored` default block.
- pcrec_analyze.py — DELETED at [FINDINGS] B6; replaced by `analyze/` -> `build/pcrec-analyze` (analyze/CLAUDE.md).
- perfrun (+ perfrun.shapes, cpusample.sh, sectiontimes) — [TT-JTUNE] wrapper for a heavy chain's `make -k -jN -Otarget test` (`perfrun --label L [--shape J,P] -- LOG [vars]`; `--fold` in main appends to docs/dev/ttune_ledger.tsv); sectiontimes `stamp`/`report [--open]`. Triage: docs/dev/ttune_measurement.md; BOILERPLATE.md.
- spec_toc.py — spec TOC generator/checker (`--init`, `--check`); `make test-spec-history` runs `--check`.
- m6read_check_sab_anchors.py, m6read_rename_emitted.py — present in the directory; not described in the original.
- boxlock / chainrun / watchrun / verdict / boxqueue — the RUN-CONTROL family (apply_here.md proposals 2 and 6; [BOXQUEUE]); plain bash + coreutils + `flock`; any cwd; GNU timeout via tests/lib/timeout_bin.sh:
  - Per-tool entries for boxlock, chainrun, watchrun, verdict, boxqueue: moved verbatim to NOTES.md, section "Run-control family: per-tool entries (boxlock, chainrun, watchrun, verdict, boxqueue)".

## Pointers

docs/testing.md ("Tiered testing", "Emitter byte-neutrality sweep", "S3 triple-sweep identity instrument"), docs/dev/learnings.md §6, docs/dev/devmethods/apply_here.md, docs/dev/ttune_measurement.md, docs/dev/lanes/{watchidle,runnerfix,bsweep,tt12b,macport,santriage}_report.md, BOILERPLATE.md, tests/CLAUDE.md.

History (long narrative, dated notes, measurements, per-lane records; not auto-injected): docs/dev/history/claude_md/scripts.md

See also NOTES.md in this directory (history, lessons, rationale, moved detail).

## qscripts (2026-10-26)
`boxqueue: size NAME=N` (a dry run's measured population; cap scales past its hand constant from the same KEY's green runs' seconds-per-unit, never lowered,
[EXPECT-PREFLIGHT]); `boxqueue cancel KEY` of a RUNNING job = marker + safekill, ends outcome=cancelled, queuewatch says CANCELLED (never RED); queuewatch QUIET on a
bench reservation reads the bench's own log and chain pid (parsed, BD2). Report: docs/dev/lanes/qscripts_report.md.

## qscripts2 (2026-10-26)
A TIME GATE is `boxqueue: not-before YYYY-MM-DDTHH:MM[:SS]` (local, strict, refused at `add` if malformed) in the dry run: the pass answers `not-ready: not before T` without asking `--ready`; `plan`/`status` show it. queuewatch's PENDING-STUCK skips a job ONLY while now < its declared not-before (age then counts from T); every other not-ready (a failed `after KEY`, a broken --ready) ages as before (qscripts' any-not-ready exemption was rejected: it silenced exactly the miss the alarm is for). Hand-written --ready time gates still work (they age like any not-ready); new ones use not-before. Report: docs/dev/lanes/qscripts2_report.md.

## lanecheck / lanewatch ([LANECHECK] v1, 2026-10-26)
Frank's idea: the prompt names the sections the deliverable must have, and the agent runs a script in its own area that says whether it is done or gives prose issues ("the conclusion section of your deliverable is missing"). General agent-lifecycle tool, not part of the box queue/monitor.
- `scripts/lanecheck [--deliver FILE] [--dir D] [NAME]` (python3): reads the DELIVER block (default `docs/dev/lanes/NAME_deliver.txt`; fields `report`, `sections`, `nonempty`, `cites`, `commit`, `files`, `dirty-ok`, `owed`; one per line or `;`-separated, header has the grammar), checks FORM only, prints numbered issues and one `lanecheck: DONE rc=N` (0 pass, 1 issues, 2 stopped, 64 usage, 65 bad DELIVER file). Only a pass writes `NAME.done` (default dir `build/lanecheck`, gitignored; `--dir`, or the DELIVER file's directory outside the lane layout): key=value lines plus report/DELIVER sha256 and a seal over the rest.
- `scripts/lanewatch [--dir D] NAME...` (bash, no model call): per NAME a line for a missing / stale (report or DELIVER changed after the marker) / hand-written (seal mismatch) marker; one `lanewatch: DONE rc=N`; misses appended to `worktrees/.mgr/lanecheck_misses.log` (`UTC name kind`, a repeat of the last kind for that name is skipped). `NAME.stopped` (report said `STATE: stopped`) is shown, not counted.
- `scripts/lanewatch --follow [--quiet-min N=25] [--every S=60] [--max-sec S=14400] NAME` (2026-10-27, lane lwfollow; Frank: lanes stall idle on a completion that never arrives and nothing told the manager): polls the SAME one-shot check (run as a child) until one state: `DONE NAME` (good marker), `STOPPED NAME`, `QUIET NAME <min> last-change=<ISO> last-commit=<ISO>` (no good marker, no file change AND no commit for N min, counted from the latest of watch start/change/commit), `GONE NAME` (worktree removed), `CAP NAME` (relaunch). Then the house `lanewatch: DONE rc=N` (0/13/10/11/12). Activity = newest mtime of any file in the worktree except `.git` and `build/lanecheck`; `build/` COUNTS, because measured finished lanes' build/ trees (cired2, emitbidi, ic0, ic1a, ic1b, expectpre) all hold run logs and scratch (watchdog.log, make/section logs, scr/, jobs/, replay/) that a lane running its own sections writes, while an idle lane writes nothing. Polling never touches the misses log. Self-test `scripts/tests/lanewatch.test` (incl. a blind-activity-scan PLANT); test overrides `--quiet-sec`, `--tree`.
- The seal is tamper-EVIDENCE for a lazy hand-written marker, not security: anyone reading the script can forge one. Self-test: `scripts/tests/lanecheck.test`.
- Report: docs/dev/lanes/lanecheck_report.md.
- Box-lock WAITERS (2026-10-27, lane lockwait; Frank: a critic round's builds and a lane's chain waited ~3 h and ~1 h behind a ~4 h axes job and nothing said so; lanewatch read the waiting lane as QUIET). `boxlock run` now registers a record `<lock dir>/.box.lock.waiters/PID` when it has to wait: `kind=YIELDING|WAITING pid start label since epoch cwd [on=JOB]` (YIELDING = a ready queue job goes first, `on=` names it; WAITING = the flock is held, set when the wait reaches the flock). Removed on acquire and by an EXIT trap (a refusal, SIGTERM); a SIGKILLed waiter leaves a record that is LIVE only while pid + /proc starttime match, so every read (`boxlock status`, `boxlock waiters`) prunes it, the owner line's own crash-safety rule. Chosen over reading /proc because a waiter's flock(1) child is indistinguishable from any other flock and gives neither label nor start time; the registry is a side file, written after the yield check and never consulted by the acquire, so the flock protocol (the lock's correctness) is untouched, and a failed write is ignored. `status` prints the holder line (exit codes unchanged) then one `  KIND label= pid= cwd= since= waited=Mm [on=JOB]` line per waiter; `boxlock waiters` is the machine form (`... holder=LABEL|none`). `queuewatch` raises `WAIT-LONG LABEL pid=N waited=Mm holder=H` ONCE per waiter (episode pid+starttime, never forgotten: a 3 h wait is one alert, not one per threshold multiple; say so if repeats are wanted) past `--wait-long-sec` (1800; UNMEASURED default, Frank's 30 min); the lock is `PCREC_BOXLOCK_FILE` else `<queue dir>/../.box.lock`, so a scratch queue never sees the real waiters. `lanewatch --follow NAME` prints `WAITING NAME label= waited= holder=` (rc 14) in place of QUIET when a live waiter's label is NAME or `NAME-...`, or its cwd is under the lane's worktree. Self-tests: boxlock.test (section 8), queuewatch.test (end), lanewatch.test (end), each with planted controls. Known gap: a waiter on a box with no flock(1) (the Mac) is never registered (those runs are unlocked anyway).

- `boxqueue batch --snapshot` (2026-11-06, qspeed): stages run in a detached worktree of the commit frozen at add time; docs/testing.md [QSPEED-SNAPSHOT].

## Per-session hook roles (hookrole, 2026-11-07)
`session_role main|kit|pred` registers the manager session (`$CLAUDE_CODE_SESSION_ID` == the hook input's `session_id`) in worktrees/.mgr/roles/<id>. `hooks/monitor_unread.sh` reads `monread <role>`; `hooks/post_compact.sh` injects main = owner.md + wake.md, kit = memfn wake (worktrees/memfn copy preferred), pred = docs/dev/pred wake + owner (worktrees/pred copy preferred; monitor_unread prints nothing for pred); no role = a notice, nothing consumed or injected; agent_id = silent. Test: tests/hookrole.test. lanecheck: `owed: none` needs a line starting OWED; a rulings file with entries needs its last id in STATE AT HANDOFF.

## gestalt disk/context/subscription/git lines (gestalt2, 2026-11-07)
- context: roles dir (`worktrees/.mgr/roles/<session_id>` = main|kit) -> `~/.claude/projects/*/<session_id>.jsonl`; `tail -c 1.5M | jq -R 'fromjson?'` last assistant `message.usage`, input + cache_creation + cache_read; only numbers are extracted. Window comes from the statusline snapshot's `context_window.window_size` (whichever session wrote it last).
- sessions: pid -> `~/.claude/sessions/<pid>.json` `.sessionId` -> role file. Env overrides for the test: GESTALT_ROLES_DIR, GESTALT_PROJECTS, GESTALT_CLAUDE_HOME.
- subscription: `~/.claude/statusline/usage-latest.json` (written by the user's statusline.sh); stale when captured_at > 30 min or the 5h window has reset. `du` of scratch/ is capped at 1 s and usually omitted (48G).

## gestalt threshold rows (gquiet, 2026-11-10)
- Frank 2026-11-10: "gestalt should consider output and only output items that pass threshold so that you're not considering noise." Default output = the lines whose row in the `ROWS` table (end of the script: kind | condition | line variable) holds; nothing at all (not even DONE) when none does; rc 0 always. `--all` = the old full output + DONE. Every section builds its `L_<kind>` line silently; the table alone decides what prints. log.tsv is written on every run.
- Rows: load (load1 > nproc), session (registered role in worktrees/.mgr/roles with no live socket session; line gets `; GONE: role`), disk (any fs >= 85%), context (tokens > 70% of autoCompactWindow, else the window), ci (latest main run not completed/success|skipped, or gh unavailable; cancelled-latest prints `completed/cancelled`), queue (box idle, a pending job answered ready). Never printed by default: box, lanes, subscription, git, unread (monread is heartbeat step 1). Candidates not built: a RED ended job not yet triaged; a pending job waiting on a FAILED dependency (boxqueue status already says so in the answer text); a job past its cap. Doc-index soft-cap row: commented placeholder (docs/design/doc_index_format.md, lane/docfmt).
- Test hooks: GESTALT_LOADAVG, GESTALT_BOXQUEUE, GESTALT_SOCKS_DIR (plus the earlier ones; the autoCompactWindow now reads GESTALT_CLAUDE_HOME/settings.json). statusline.sh does not call gestalt (it only writes the snapshots gestalt reads): no change needed there.

## statusline.sh (stline, 2026-11-07)
- Project-local status line (configured by the project .claude/settings.json `statusLine`; header has the snippet). Display: model, effort, ctx `330k/400k (83%)` (tokens / `autoCompactWindow` read-only from ~/.claude/settings.json, else context_window size), 5h with reset countdown, 7d, then `main ↑N ↓N *dirty` and `q:<running job>`.
- Every refresh writes, atomically, `$PCREC_TMPDIR/statusline/session-<session_id>.json` (full stdin JSON + `captured_at`) and `usage-latest.json` (five_hour/seven_day or null, session_id, captured_at); session-*.json older than 7 days pruned. Never writes under ~/.claude.
- Tail (git + `boxqueue status`, ~0.6 s) is cached in `statusline/tail.cache` (TTL 20 s, lock 30 s) and refreshed by a detached job, so the render is ~60-80 ms and the tail lags up to ~20 s (absent on the very first refresh). No gh.
- gestalt: context from a fresh (< 10 min) session snapshot, else the transcript; subscription from the new usage-latest.json, else the old ~/.claude one. Test overrides: GESTALT_STATUSLINE_DIR, PCREC_STATUSLINE_USER_SETTINGS (statusline.sh). Tests: tests/statusline.test, tests/gestalt.test.

## gestalt idle-held (gidle, 2026-11-10)
- Row: a NON-queue box-lock holder (hand `boxlock run`) whose pid is alive while load1 < 1.5 in this run and in the previous log.tsv sample (>= 60 s older). Line: `idle-held: <label> held <dur>, load1 <a> then <b> (< 1.5)`. Test hook GESTALT_BOXLOCK (a status stub).
- Coverage found: boxqueue's IDLE-SUSPECT = a RUNNING QUEUE JOB (box CPU + tree CPU + log growth over BOXQUEUE_IDLE_WINDOW 600 s); HOLDER-IDLE-SUSPECT = a non-queue holder, but ONLY while a queue job waits behind it (holder_idle runs from the runner pass). Uncovered: a hand `boxlock run` holder with nothing queued; that is this row. Queue-labelled holders (`queue:`) are excluded so the fact is not computed twice.
- Dead holder: lock free + stale owner record => `boxlock status` prints "free (stale owner record ...)" (row silent, not HELD); owner dead but a descendant holds the fd => `HELD-ORPHAN`, exit 3 (watchrun reports it; row silent). Not a LOCK-ORPHAN alarm in gestalt.
- Threshold evidence (log.tsv, 134 samples 2026-11-07..10, classified by queue.log job START/END): 104 samples with a queue job running: min 1.92 (kit mech3, u2-mech3, s30a-mech2: the single-thread phases), p10 3.65, median 8.1; 30 samples with no job: min 0.69, p25 0.96, median 2.5 (sessions + Frank's work). 1.5 sits under every running-job sample and above the quiet baseline. Caveat: all 104 are queue jobs, no hand-run samples exist (UNMEASURED for hand runs; log.tsv does not record who held); 30-min cadence. Gap 60 s = load1's averaging window.

## fullsuite_job.sh usage notes (moved from CLAUDE.md, lane dixt1)

`fullsuite_job.sh` = battery.sh as a box-queue job at a frozen commit, retained verdict in build/full_suite/, D177. Its --dry-run is the only safe check: `boxqueue add` ARMS A RUNNER that runs it. `--simulate NAME[:STAGE]` = the same code path with only the stage payloads faked (battery.sh `BATTERY_SIMULATE`, scenarios in its header, no worktree/ledger/box lock). To rehearse a queue watcher use `tests/queuewatch.test`, never a hand-made scratch queue add.

## Detached daemons run the main tree's scripts (bug qmonfix, 2026-12-06)

Class: a long-lived detached process exec'd from a pruneable worktree's copy of `scripts/`. 2026-12-06 11:06 queuemon, started by `boxqueue add` from lane worktree land1206, ran land1206's `scripts/queuemon` and `queuewatch`; `wtprune --apply` removed the worktree (gate 6 saw only /proc cwd, the monitor's cwd was the main tree) and the loop died. Fix: `queuemon` resolves its helpers (`queuewatch`, `boxqueue`, `safekill`, its own re-exec) in the main tree's `scripts/` (`ms`, via `git rev-parse --git-common-dir`; `QUEUEMON_SCRIPTS` overrides, falls back to its own dir if main has none; `QUEUEMON_QW`/`QUEUEMON_BOXQUEUE` still win); `boxqueue start` on the LIVE queue (no `PCREC_BOXQUEUE_DIR`) execs the main tree's `boxqueue run`; `wtprune` gate 6 also keeps a target when any process's argv word is a path under it (Linux `/proc/PID/cmdline`; darwin keeps the lsof cwd check only, a known gap). Siblings left as they are, by intent: `chainrun` and `battery.sh` (a lane's own chain/battery runs IN that lane's tree, the tree under test; wtprune's cwd/cmdline gate covers it while alive), bounded helpers (`gestalt` 60/120 s, `perfrun`, `statusline.sh`, `monitor_rehearsal`), foreground pollers (`watchrun`, `lanewatch --follow`, `monread --wait`: they die with their caller). Plants: `test_queuemon.sh` (S4380 queuemon, S4382 runner), `tests/wtprune.test` (S4381 cmdline gate).

Follow-up (r180, lane qmonfix2): `wtprune` gate 6 also keeps a target when a live process holds an open fd under it (`readlink /proc/PID/fd/*`, matched against the spelled path and its realpath; own-user processes only; covers relative argv, symlinked spellings, a script bash reads from a file, logs, flock fds), and the cmdline check also reads the PATH of `--opt=PATH` words; a path only embedded in a `-c` string with no file open is still not seen. Dry run on the real box 1.75 s -> 3.3 s, same verdicts. `queuemon`: a set-but-wrong `QUEUEMON_SCRIPTS` exits 64 naming the path (no fallback); outside git it uses its own dir (and parent as main), never the caller's cwd, and the UP line says `own dir`. Plants S4383 (`tests/wtprune.test`), S4384 (`test_queuemon.sh`).

Transition window (QMON-5): the fix protects only worktrees that CONTAIN it. A lane branched before it still has the old `boxqueue`/`queuemon`, so a `boxqueue add` from such a lane re-creates the original death until that lane merges main; the `wtprune` cmdline/fd gate is the only cover there, so do not loosen it until old lanes are gone. Consequence (QMON-7): the live runner's `$self` is now MAIN's `boxqueue`, so a lane's newer `boxqueue` is not what runs its jobs until it merges; a lane that wants its own on the live-queue shape must use `PCREC_BOXQUEUE_DIR`.

## Moved from CLAUDE.md (D209, 2026-12-11)

- The Checkers line of CLAUDE.md formerly read "one item at a level, item grep, `--work`, `--over-cap`; the profile table; docs/dev/doc_format.md" for `entry` + `doc_profiles.py`.
- `check_claudemd_size.sh` (D209): besides the size caps (root 20 KB, hot-path guides 4 KB, other guides 12 KB) it checks guide SHAPE. For guides listed in its CONVERTED table a shape violation FAILS: no NOTES.md pointer when a NOTES.md exists in the directory; over the 6144-byte target; a file of the directory not named in the guide. For every other guide the same findings are WARNINGS (unconverted guides do not red the suite). A guide is added to CONVERTED in the commit that converts it. Self-test: tests/claudemd_size/run_claudemd_size.sh.

## gestalt cloud-red (cloudalert, 2026-12-21)
- The owner asked whether failed cloud runs show in gestalt; only main's CI did. `scripts/cloud_red` (its header has the rules) is the row.
- `cloudrun --prune` deletes the branch of every finished run, red ones included, so a prune also clears the row: acknowledge or fix before pruning.
- Only `cloud/<owner>/` for the gestalt `--owner` (main|kit|pred): a branch whose owner segment is a lane name shows to nobody.
- Only the newest 200 runs of cloud-test.yml are read.
- First run listed 57 old failures for main (19 days): none acknowledged or pruned yet.
