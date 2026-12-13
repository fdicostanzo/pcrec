# COMMON brief — critic round r231 `fixu1` (CODE mode, before landing)

Read this whole file first, then your own brief (`brief_<lens>.md`).

## Scope mandate (binding)
- Touch ONLY the pcrec repo at /home/pcrec/projects/pcrec, READ-ONLY; pcrec-bench is out of scope (read-only if ever
  needed; it is not). No other directory on this machine except your own scratch below.
- Write ONLY under your own dir `/var/tmp/pcrec-pcrec/scratch/crit-fixu1/<lens>/` and your pre-created findings file
  `/var/tmp/pcrec-pcrec/scratch/crit-fixu1/<lens>.md`. Set `CRIT_SCRATCH=/var/tmp/pcrec-pcrec/scratch/crit-fixu1/<lens>`
  when you call the kit (its temp files go there).
- Critics are read-only: NEVER run `make`, `make test`, a suite runner (`tests/*/run_*.sh`), mech
  (`run_sabotage_matrix.sh`), `emit_sweep.py`, or anything under `scripts/boxlock`/`boxqueue`. The box is shared: keep
  probes SINGLE-PATTERN compiles. You MAY replicate a suite's individual witness command by hand (copy the one compile +
  grep line out of the runner) against a tree or plant binary. No timing runs.
- Never edit either repo, any tree under the round dir (`base/`, `plants/`, the review worktree), or any brief/deliver
  file (they are INPUTS, never written). Never `git checkout`/`commit`/`stash`.
- No `cd X && ...` chains (a hook blocks them): absolute paths, `git -C DIR`, or a `( cd X && ... )` subshell.
- Any compile of a GENERATED or growth family runs under
  `/home/pcrec/projects/pcrec/scripts/watchdog -s 120 -m 4g -S <lens> -- ...` (the kit already does). Never detach.
- COMPILE BUDGET: at most 400 pcrec compiles per critic in total (a `both`/`cmp` call = 2). State any matrix as a
  product inside that cap (e.g. `10 patterns x 4 flag sets x 2 trees = 80`).
- Pass patterns in SINGLE QUOTES or via a file. Before reporting a byte-identity or route claim on an emitted file,
  check its `Pattern:` header (shell quoting has eaten `\b` before).

## Denylist (D27 applied to review) — never read, grep or diff these
- `docs/dev/lanes/fixu1*`, `docs/dev/lanes/fixu1k188*`, `docs/dev/lanes/fixu1swtri*` (the lane's reports/rulings);
  `docs/dev/dev_journal.md` (simplest: do not read the journal; the one ruling you need from it is quoted below);
  commit message BODIES (use only `git log --format='%h %s'`); job logs and `worktrees/.boxqueue/`; every worktree
  under `worktrees/` EXCEPT the review tree `worktrees/crit-fixu1`; `worktrees/fixu1/` entirely (incl. its
  `docs/dev/lanes/`); `/var/tmp/pcrec-pcrec/scratch/fixu1swtri/`, `/var/tmp/pcrec-pcrec/scratch/fixu1k188/`;
  `/var/tmp/pcrec-pcrec/scratch/crit-fixu1/.coord/` and any other critic's dir.
- Git pathspec excludes for EVERY git diff/grep:
  `':!docs/dev/lanes/fixu1*' ':!docs/dev/lanes/fixu1k188*' ':!docs/dev/lanes/fixu1swtri*' ':!docs/dev/dev_journal.md'`
- Plain grep excludes: `--exclude='fixu1*' --exclude=dev_journal.md --exclude-dir=.coord --exclude-dir=worktrees --exclude-dir=.boxqueue`
  (the review tree has the lane report deleted from its working copy; the base/plant exports had it removed too).

## The subject
- Branch `lane/fixu1` frozen at `848d1c11074f7885a3def06780d017af108f9505`. BASE = `c8ddd7fdf73555ad421062be117bbe4fd4a22209`
  (the lane's parent; no merges on the branch). Main at the freeze = `e2b0a8d53` (main has moved past BASE, incl. a
  `src/core/internal.h` hunk elsewhere in the file; the merge would land there).
- Commits (subjects only): c698ebbbb "fixu1 WIP: RF-2 one recorded captures verdict (EngineFit.caps_verdict), K188
  fixed, spec hunk, RF-2 rows"; 848d1c110 "fixu1: report" (DENIED file).
- See the change:
  `git -C /home/pcrec/projects/pcrec diff c8ddd7fdf 848d1c110 -- . ':!docs/dev/lanes/fixu1*' ':!docs/dev/dev_journal.md'`
  Code: src/opt/select_engine.c (`caps_verdict_of`, the analysis loop's new `forces == forces_captures` line,
  `island_refuse`'s new parameter and test, the `--engine=dfa` override's test, `fit.caps_verdict`), src/core/internal.h
  (`EngineFit.caps_verdict`, the `CAPV_*` enum), src/core/compile.c (the `--emit-ir` refusal, now three texts).
  Spec: docs/spec/cli.md §1.13¶1 and §2.10¶1. Tests: tests/core/run_core_tests.sh, the five "RF-2" rows.
  Docs: docs/dev/known_issues.md K188 (marked FIXED); a docs/dev/history line.
- WHAT IT IS: [ENG-TDFA] stage 1, unit U1 of docs/design/dfa_engine/fixcap_design.md (§9 "Build units", row U1; also
  §4.2 site 2 and site 27, §4.7 "K188"): RF-2 (one recorded captures verdict read by its readers) plus the fix of K188
  (docs/dev/known_issues.md: `--emit-ir` on a DFA-routed pattern always explained the route as "every capture slot it
  promises is permanently UNSET", also for a pattern with no captures). RF-2's origin: the accepted architecture note
  docs/design/dfa_engine/tdfa_arch.md (grep `RF-2`; its site-map row 2 states the divergence). The unit is meant to be
  answer-identical and emitted-byte-identical except the K188 diagnostic text (§9 U1's gate: "artifacts byte-identical
  (no-mover); refusal TEXT moves").
- Read design docs and rulings at main e2b0a8d53: `git -C /home/pcrec/projects/pcrec show e2b0a8d53:PATH`, never the live tree.

## Rulings in force (frozen at main e2b0a8d53)
- OWNER direction, D208 addendum 6 (decisions.md, `grep -n 'Addendum 6 (2026-12-12'`), verbatim: "Perhaps the best first
  course is the capture optimization that doesn't require an extra pass of any kind."
- OWNER build go for stage 1 U1-U3, verbatim: "fixcap3: go" (record: plan.md, the `[ENG-TDFA]` row's status line).
- MANAGER ruling, 2026-12-12 (its full text is in a denied lane file; its record in the journal reads, verbatim: "The
  liveness-divergence witness is unreachable from the CLI; no unit harness (D77)."): the design's liveness-divergence
  witness (fixcap_design.md §9 U1's "the liveness-divergence witness (a PLAN item from r226)"; tdfa_arch.md site row 2:
  the old spellings diverge "when every capture is dead and a non-node row (`look-declined`, `dfa_overflow`) excludes
  the DFA"), which the lane found unreachable from the CLI, gets NO unit harness (D77: build under measurement); the
  subject pins both sides with rows instead. A finding against this ruling cites it and argues (e.g. by REACHING the
  divergence from the CLI), or drops.
- Also relevant: D44 (item 6, the `--engine=dfa` captures refusal), D67 note 1 (the node-why precedence), D80 (spec in the
  same change), D124 (an engine-local copy of a shared decision is a defect), D174 (names describe behaviour), D203 (bugs
  at class level), D26 (diagnostic wording tier).
- ONE lens (slots) verifies the owner's quotes word for word against the record; the others cite them without re-checking.

## The guide (rules you review against)
docs/dev/guide/README.md, coding.md, style.md, architecture.md (at SUBJECT); docs/dev/learnings.md §3 for checks;
root CLAUDE.md rows on D80 and D174; memory rule (owner, 2026-10-07): "a default that gets USED is a latent bug (no
presumed values); unused fields are wildcards".

## Trees and the run kit (all prebuilt; you build nothing)
- Review tree (SUBJECT, built): `/home/pcrec/projects/pcrec/worktrees/crit-fixu1` (`build/pcrec`, `build/pcrec-harness`).
- BASE tree (clean `git archive` build of c8ddd7fdf): `/var/tmp/pcrec-pcrec/scratch/crit-fixu1/base` (`build/pcrec`,
  `build/pcrec-harness`).
- Plants: SUBJECT compilers with ONE coordinator edit each, at `/var/tmp/pcrec-pcrec/scratch/crit-fixu1/plants/<ID>/tree`.
  Their list and edits: `kit/PLANTS.txt`. ONLY the checks lens uses them.
- THE KIT `/var/tmp/pcrec-pcrec/scratch/crit-fixu1/kit/run.sh` (read its header):
  - `kit/run.sh err TREE ARGS...` -> `rc=N <first stderr line>` (stdout discarded)
  - `kit/run.sh both ARGS...` -> base line, subject line, SAME/DIFF (the quickest diagnostic-mover probe)
  - `kit/run.sh emit TREE OUTDIR ARGS...` -> OUTDIR/rx.c (the kit adds `-p rx -o`)
  - `kit/run.sh cmp ARGS...` -> base and subject artifacts under the SAME basename in two dirs: IDENTICAL or the diff
  - `kit/run.sh rows TREE` -> the subject's five RF-2 rows against TREE (PASS/FAIL per row)
  - TREE = `base` | `subject` | `plant:<ID>`. Env `BIN=pcrec` (default) or `BIN=harness`.
  - Example: `kit/run.sh both --emit-ir --pattern abc` -> DIFF (the K188 move).
  - `--features all` (or a module list) is needed for module-gated syntax (`(?(DEFINE)...)` needs `recursion`;
    lookbehind needs `lookaround`; `(*UCP)` needs `ucp`). `--emit-ir` takes no `-o`. `--emit-facts` prints to stdout.
- `kit/anchor_map.tsv`: `scripts/anchor_map.py` over `island_refuse`, `pcrec_select_engine`, `forces_captures` and
  `compile_driver` at SUBJECT (sabotage row -> enclosing function).
- The COORDINATOR runs the corpus identity sweeps (emit_sweep) itself; you never run them.

## Output format (binding)
- Your findings file `/var/tmp/pcrec-pcrec/scratch/crit-fixu1/<lens>.md` is PRE-CREATED with its headings. APPEND to it
  (Edit, or a shell `>>` append); NEVER overwrite it with Write (the harness refuses a subagent's whole-file Write and the
  file stays empty). Append each finding the moment you have it, one append per finding.
- Each finding: id `<LENS>-n` (LENS in capitals: GENFORM, SLOTS, CONTRACT, CHECKS); CONFIRMED (with a repro: input,
  exact command, observed vs expected) or SUSPECTED (what would confirm it); severity (answer / speed / size /
  maintenance / doc / design / contract); effort; blast radius; file:line or spec § (cite a spec by SECTION).
  A finding against a ruled D-row or the manager ruling above cites it and argues, or drops.
- Findings go under `## Findings`, ABOVE `## PROBED-AND-HELD`. PROBED-AND-HELD lists what you checked that held, with
  case counts. Then, under `## End`, the line `CRITIC COMPLETE` last.
- State the size of each population you probed and the smallest witness it could reach; a clean result over a population
  that cannot reach the site is not evidence.
- Then run `/home/pcrec/projects/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-pcrec/scratch/crit-fixu1 --deliver
  /var/tmp/pcrec-pcrec/scratch/crit-fixu1/<lens>.deliver <lens>` and end only after it prints `lanecheck: DONE rc=0`
  (`DONE rc=1` is a failure: fix the file and re-run). Final reply at most 150 words. A failed final reply is EXPECTED for
  a nested agent and needs no escalation: the CRITIC COMPLETE line in your file is the delivery. If an append to your
  findings file is REFUSED, do not route around it: return the findings as your final text, marked relayed.
