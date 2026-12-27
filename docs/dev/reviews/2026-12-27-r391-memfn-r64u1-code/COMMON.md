# COMMON brief: critic round r391, memfn-r64u1-code (CODE mode)

## Scope mandate (binding)
- You work ONLY inside the pcrec repo (/Users/claude/pcrec) and pcrec-bench, and you are READ-ONLY there: no edits, no commits, no merges, no pushes, no `git checkout`/`stash`/`worktree` commands, no files created in either repo.
- Scratch goes ONLY under your own dir `/var/tmp/pcrec-claude/scratch/crit-memfn-r64u1-code/<lens>/`. Export `PCREC_TMPDIR=/var/tmp/pcrec-claude` and `TMPDIR=/var/tmp/pcrec-claude/scratch/crit-memfn-r64u1-code/tmp` in every shell. Never touch /Users/fdicostanzo, /tmp (except what tools do on their own), home-dir config, or anything else.
- You NEVER run `make`, `make test*`, a suite runner (`memfn/tests/run_*.sh`, `tests/mech/run_sabotage_matrix.sh`, `scripts/emit_sweep.py`), or a build. The coordinator runs those (see "Coordinator jobs" below). You run `build/pcrec` / the kit, `gcc-16 -S`/`-c`/`-fsyntax-only` on single files, greps, `git show`/`git diff`/`git grep`, and small python3 -I scripts of your own in your scratch dir.
- A hook blocks `cd` into worktrees/ chained with other commands: use absolute paths, `git -C DIR`, or a `( cd X && ... )` subshell.
- Any pcrec compile of a GENERATED or growth family runs under `/Users/claude/pcrec/scripts/watchdog -s 120 -m 4g -S <lens> -- ...` (the kit already does this).
- QUIET WINDOW: if `/var/tmp/pcrec-claude/scratch/crit-memfn-r64u1-code/PAUSE` exists, hold every command heavier than a single compile until it is gone.

## Subject
- R-64 unit U1, "the ONE (form, level) table, 0 bytes move", in the memfn kit (memfn/ = pcrec-memory-functions, the in-tree search-code kit).
- SUBJECT = df45cb0e7 (lane/r64u1). BASE = a36a61e9c. The coordinator checked that `git diff a36a61e9c df45cb0e7` is exactly U1's change: the added/removed lines equal the lane's own commits' diff against the lane's parent, and the merge 53913badd brought in no change beyond them. The diff also holds the lane's report and evidence files (see the denylist) and two lanes-index lines.
- Read the change with: `git -C /Users/claude/pcrec diff a36a61e9c df45cb0e7 -- . ':!docs/dev/lanes/r64u1_report.md' ':!memfn/docs/journal.md' ':!memfn/docs/responses.md' ':!memfn/docs/wake.md'` (append a path to narrow it). The per-step commits are `git -C /Users/claude/pcrec log --format='%h %s' a36a61e9c..df45cb0e7`. Read the subject lines ONLY, never `git log` bodies.
- THE CLAIM UNDER REVIEW: 0 bytes of pcrec's output move at any target, so there are no pins, no abi step and no stamp change (D207: an abi number marks the INTERFACE).
- Design of record: `docs/design/memfn/walk_vector.md` rev 3.1 (at the subject), §3.2 (H1-H6, the member x column table) and §9.1 (U1's eight steps, files, sabotage anchors, Check); §3.7's register rows (row 19, PROPOSED row (4)); §6 checks. Reviewed earlier by r390, r395, r396 (`docs/dev/reviews/2026-12-2*-r39[056]-*`; you may read these).

## Trees (all built with GNU gcc-16, arm64 Mac; plain `gcc` here is clang, use `gcc-16`)
- SUBJECT review tree (built): `/Users/claude/pcrec/worktrees/crit-memfn-r64u1-code` (detached at df45cb0e7).
- BASE tree (built CLEAN, a `git archive` of a36a61e9c): `/var/tmp/pcrec-claude/scratch/crit-memfn-r64u1-code/base`.
- PLANT trees (built): `/var/tmp/pcrec-claude/scratch/crit-memfn-r64u1-code/plants/<ROW>/tree`, one per re-anchored sabotage row (the 18 rows S2995 S3001 S3002 S3004 S3526 S3535 S4502 S4506 S718 S721 S724 S753 S796 S799 S815 S816 S817 S819) with EVERY edit the row declares applied; `plants/INDEX` gives each row's edit and build result; also coordinator per-reader plants S9901-S9905 (defs in the CHECKS lens brief) and `plants/REACH` (the render diff's reach plant, `memfn/tests/g2_render_plant.py` applied). Plant trees cannot "build the unplanted binary": build/pcrec was deleted before each make.
- RUN KIT: `/var/tmp/pcrec-claude/scratch/crit-memfn-r64u1-code/kit/kit.sh` (run it without args for help). Tree selector `base | subject | plant:<ROW>`. `kit.sh cmp OUTDIR -- PCREC-ARGS` writes BASE and SUBJECT C under the SAME basename in two dirs and prints SAME/DIFF; `cmp3 TREE_A TREE_B OUTDIR -- ARGS` for any pair (e.g. `subject plant:S3004`); `run TREE SUBJ -- ARGS` builds with --emit-main and runs; `oracle PAT SUBJ` is pcre2test. Checked before briefing: `--features all -fmemfn-simd=armv8-a -p rx --pattern '[0-9a-f]{17}'` SAME, and the run/oracle pair agree.
- Useful pcrec flags: `-fmemfn-simd=x86-64-v3|x86-64|armv8-a` (rendering is text only: x86 levels render on this arm box), `--features all`, `--memfn=no-<row>` (denies, e.g. `--memfn=no-span-vector-q16`), `-o -` for stdout. Pass patterns in SINGLE quotes or via a file, and check the `Pattern:` header line of every emitted file you cite.
- BUDGET: at most ~800 pcrec compiles for the whole emit lens (a BASE/SUBJECT `cmp` counts 2), ~300 for each other lens. State the product of any matrix before running it.

## Coordinator jobs (you do NOT rerun these; read their results)
Status lines append to `/var/tmp/pcrec-claude/scratch/crit-memfn-r64u1-code/STATUS` as each lands; logs under `.../jobs/`:
- render diff BASE vs SUBJECT (`memfn/tests/run_g2_render.sh`): DONE, 0 files differ (96 files rendered). Its reach plant (`--reach SUBJECT plants/REACH/tree`): DONE rc=0, 18 files differ (any 2, simd 4, mfind 4, v 8). Rendered outputs: `jobs/render/run.*/{ref,tree}`, `jobs/render_reach/run.*/`.
- emit_sweep identity sweep BASE vs SUBJECT at default, x86-64-v3, armv8-a, x86-64 (streams c-default, c-vm, composition): `jobs/sweep_<arm>.log`, `jobs/sweep/<arm>/`. RUNNING at briefing; poll STATUS (every 10 min) if your question needs it.
- `make test-memfn-g2` at BASE and at SUBJECT (failure-list diff): `jobs/g2_base.log`, `jobs/g2_subject.log`. Queued.
- whole-ledger plant COMPILE census (`scripts/m6read_check_sab_anchors.py --compile`) at BASE and SUBJECT: `jobs/compile_{base,subject}.log`.
- the sabotage matrix over the 18 rows + S9901-S9905 (`run_sabotage_matrix.sh` with `MECH_SAB_DIR=.coord-owned dir`): `jobs/mech.log`. Queued after the above (may land late; the CHECKS lens may hand back with it pending, naming what it waits for).
- Mac caveat: some suites are red at BASE on host lines on this Mac; compare BASE vs SUBJECT, never read a red alone.

## Rulings (records; read them with `git -C /Users/claude/pcrec show df45cb0e7:PATH`, never the live tree)
- docs/dev/decisions.md: D207 (line ~10452, abi marks the interface), D239 (~10892, vector-loop), D240 (~10899, vector-loop-placement).
- memfn/docs/requests.md: the R-64 sections, including "R-64: the five items of the r395 notice (main, 2026-12-27)" (~line 1334).
- The kit manager's rulings on r396 (as handed to this round): AGG-1, V's level choice under `kit_walk` (taken, at 0 bytes); AGG-3, no `fn` column (that is U2's); R6, H6's shared writers (`kit_level_block`, `kit_note_form`).
- House rules: `docs/dev/guide/README.md`, `coding.md`, `style.md`, `architecture.md` (tiers, "One table per slot", "One question, one primitive", the Judgement test, the ride-along register), `memfn/CLAUDE.md`, `memfn/src/CLAUDE.md`, `docs/dev/learnings.md` §3 (checks).

## DENYLIST (never open, grep into, or diff these; exclude them from EVERY git diff and grep)
- docs/dev/lanes/r64u1_report.md, every docs/dev/lanes/*_rulings.md and *_deliver.txt (your own deliver file in the round dir is the exception: it is an INPUT, never edit it), memfn/docs/journal.md, memfn/docs/responses.md, memfn/docs/wake.md, worktrees/.mgr/, the round's `.coord/` dir, other worktrees, the box queue, job logs other than this round's `jobs/`, and `git log` bodies.
- git pathspec excludes: `':!docs/dev/lanes/r64u1_report.md' ':!docs/dev/lanes/*_rulings.md' ':!docs/dev/lanes/*_deliver.txt' ':!memfn/docs/journal.md' ':!memfn/docs/responses.md' ':!memfn/docs/wake.md'`.
- plain grep excludes: `--exclude=r64u1_report.md --exclude='*_rulings.md' --exclude='*_deliver.txt' --exclude=journal.md --exclude=responses.md --exclude=wake.md --exclude-dir=.coord --exclude-dir=.mgr`.
- NOT denied: the lane's evidence dir docs/dev/lanes/r64u1_evidence/ (its sweep outputs), the earlier review files, the design doc.

## Output format
- Your findings file EXISTS already (pre-created with its headings): `/var/tmp/pcrec-claude/scratch/crit-memfn-r64u1-code/<lens>/findings.md`. APPEND to it (Edit tool, or a shell `cat >> ... <<'EOF'`); NEVER overwrite it with Write (the harness refuses a subagent's whole-file Write and the file stays empty). Append each finding THE MOMENT you have it, one append per finding, under `## Findings` (above `## PROBED-AND-HELD`; insert with Edit, or keep a draft and re-insert, but never lose the headings).
- Each finding: id `<LENS>-n`; CONFIRMED (with a repro: input, exact command, observed vs expected) or SUSPECTED (what would confirm it); severity (answer / speed / size / maintenance / doc / design); effort; blast radius; file:line at the SUBJECT or §. A finding against a ruled D-row or a manager ruling cites it and argues, or drops.
- `## PROBED-AND-HELD`: what you checked that held, with case counts. State the minimum witness size your probes reached where it matters.
- Write `CRITIC COMPLETE` as the last line under `## End` when done.
- Then run `/Users/claude/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-claude/scratch/crit-memfn-r64u1-code --deliver /var/tmp/pcrec-claude/scratch/crit-memfn-r64u1-code/<lens>/deliver.txt <lens>`; it PASSES only on "lanecheck: DONE rc=0" (it prints "DONE rc=1" on a failure); fix the form and re-run until it passes.
- Final reply at most 150 words. A failed final reply is EXPECTED for a nested agent and needs no escalation: the CRITIC COMPLETE line in your file is the delivery. If your file write is refused, SendMessage your findings to the coordinator ("main" is NOT the coordinator; reply as your final text instead) and mark them relayed.
- PLANTS belong to the CHECKS lens only. Other lenses do not build or plant; they cite.
