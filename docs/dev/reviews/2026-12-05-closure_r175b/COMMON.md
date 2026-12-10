# COMMON brief: critic round r175b, topic u2e2b6c (CODE mode, CLOSURE CHECK, two critics)

Read this whole file first, then your lens prompt. You are a READ-ONLY critic. Your prompt gives you ONE question (at
most two sub-parts); stay inside it. This is a CLOSURE check on the fixes to review r175: report each item you are
asked about as CLOSED or OPEN with evidence; NEW findings only if they block.

## Scope mandate (binding)

- You may touch ONLY: the pcrec repository /home/pcrec/projects/pcrec (READ ONLY) and your own scratch dir
  `/var/tmp/pcrec-pcrec/scratch/crit-u2e2b6c/<lens>/` (write ONLY there, plus your pre-created findings file
  `/var/tmp/pcrec-pcrec/scratch/crit-u2e2b6c/<lens>.md`). Never /tmp: `export TMPDIR=/var/tmp/pcrec-pcrec/scratch/crit-u2e2b6c/<lens>/tmp`
  and `mkdir -p` it first. No other directory, no home-directory or system config, no other repo (pcrec-bench
  included). NEVER write a file into the repo root or any tree (r175: a critic wrote two files into the repo root).
- Never edit, commit, branch, stash or check out anything in the repo or in any worktree or plant tree. Never run
  `make` (any target) and never run a whole suite (`make test`, mech, a battery, `run_lookaround_diff.sh`). Probe with
  the prebuilt binaries below. The suite runners you may run are the kit's `core.sh`, `prodemit.sh` wrappers (each ONE
  test script) and `pc.sh` (product_check).
- EVERYTHING you run is under `nice -n 19` (the kit's wrappers already are). Any pcrec compile of a GENERATED or growth
  family runs under `/home/pcrec/projects/pcrec/scripts/watchdog -s 120 -m 4g -S <lens> -- ...` (the kit's
  `cc.sh`/`mdrv.sh`/`mx.sh`/`pp.sh` already do); never detach (`setsid`, `&`, `nohup`, daemons).
- Kill only your own processes, by PID, with `/home/pcrec/projects/pcrec/scripts/safekill PID`. Never `pkill -f`.
- Markers you add to emitted C use `_exit(N)` (after `#include <unistd.h>`), NEVER `__builtin_trap`/`abort`.
- Pass patterns in SINGLE quotes or via a file; check the `Pattern:` header of any emitted file you cite.
- Never `cd` in a compound command (a hook blocks it); use absolute paths (a `(cd X && ...)` subshell is fine).
- The box is shared (a queued `make test` and the coordinator's sweeps are running). perf: `taskset -c 7 perf stat -e
  instructions:u -r 5`, instructions only. Note `tail -5` is refused on this box: use `tail -n 5`.
- Budgets (compiles; a `mdrv.sh`/`mx.sh`/`pp.sh`/`cc.sh`/`pe.sh` call = 1, a `pair.sh` = 2, a `poprun.sh` row = 1).
  ROUND TOTAL about 3,000 = answers 2,000 + checks 1,000 (+ at most 40 suite-wrapper runs for checks, 4 for answers).
  A sweep you plan states its product (patterns x flag sets x trees) against your line before you start it.

## Subject (frozen)

- SUBJECT: branch `lane/u2e2b6fix` = `03f749aaf38ac062180e60098e950d57a192b5e6` (9 commits).
- BASE: `lane/u2e2b6` = `56f0cfb825c2db0d2fcfa9b0ec9d78634b772758` (U2e-2 step 6, REVIEWED by r175).
- PRE: `lane/u2e2b5pin` = `a98c2cb8c6dd817f0e2bad9f6e6dccf7f5206c2c` (the PRE-STEP tree: before step 6; the
  reference for every "is this a regression" question).
- Diff to read: `git -C /home/pcrec/projects/pcrec diff 56f0cfb82 03f749aaf -- . ':!docs/dev/lanes/u2e2b6fix_*'`
  (src/core/internal.h `PcrecDfaFacts.edge_read`; src/ir/dfa.c `dist_accept_walk` / `pcrec_dfa_edge_views`;
  src/opt/dfamemo.c fills `edge_read` after minimize; src/opt/scanedge.c renumbers it; src/gen/emit_dfa.c `edge_guard`
  hoisted into `dfa_form_derive` ahead of `fold_edge`, `state_cell_edge` reads `edge_read`, `emit_state_table` takes the
  form; tests/core/product_check.c (the edge arm); tests/lookaround/run_lookaround_diff.sh (§4, §7);
  run_product_emit.sh; product_edge.rxt (+gen.py); sabotage rows S4300-S4303 NEW, S3999/S4172/S4192/S4194/S4231/
  S4251/S4252/S4253/S4257/S4258/S4259 edited; checkers.md). Commit subjects only:
  `git -C /home/pcrec/projects/pcrec log --format='%h %s' 56f0cfb82..03f749aaf`.
- WHAT THE SUBJECT MUST DO: review r175 (`docs/dev/reviews/2026-12-05-r175-u2e2b6.md`, on main; critic texts in the
  sibling dir `docs/dev/reviews/2026-12-05-r175-u2e2b6/`), section "Manager rulings" items 2 and 3, quoted:
  "2. FIX-NOW, all as proposed, in lane u2e2b6fix (opus): ANSWERS-2/-1/STRUCTURE-2 as ONE fix (the guard and the fold
  read dist_accepts' run-reachable population; the guard hoisted ahead of the fold; the two witnesses as
  product_edge.rxt cells; ANSWERS-1's "which side is wrong" decided from the reverse machine's state listing, never by
  relaxing the guard); COORD-1 (§7 takes the engine's class, §4 gains the listed populations, the run green under the
  lever ALONE); GENERAL-1 (cover-entry WITNESSED: a decline cell, a deletion-plant row, the docs corrected); GENERAL-2's
  doc + REACH witnesses; CHECKS-1..4; STRUCTURE-1."
  "3. PLAN: GENERAL-2's delete-or-prove for `landing`, GENERAL-3 (a cost decline's kind) and GENERAL-5 (fold family,
  one decline table with witnesses, one lever) are filed as NOTED rows in checkers.md's carried table with their
  triggers; GENERAL-4 (the default-flip walk, items 1-7) is carried into the plan's U3 row as its prerequisite list,
  not built now."
  Each r175 finding's text (repro, fix shape) is in that review file: read it.
- The design: SUBJECT's `docs/design/checkers.md`, section "U2e-2: the emitter (REVISION 7 ...)" (~line 795 on): the
  r174 record ~986 ("(1)": the guard's population "wider than the fact's ... can only over-refuse ... Align at (f)"),
  AS BUILT (i)/(j) and the r175 corrections, the gate list "The gate a build lane must pass" (~1070-1082), the carried
  table rows LANDING-DELETE-OR-PROVE / DECLINE-KIND / FOLD-FAMILY.
- STAGED WRONGNESS: none accepted. Any lever (`--harness=product`) cell that differs from libpcre2 10.46 is in scope
  (say whether BASE and PRE answer it right); any DEFAULT (no lever) artifact byte move is in scope.

## Rulings and owner directions (frozen)

- main at the freeze: `3932fa5d1`; decisions.md and plan.md last moved at `87d8eeb66`. Read rulings with
  `git -C /home/pcrec/projects/pcrec show 3932fa5d1:<path>`, never the live tree.
- The owner's directions, VERBATIM (decisions.md D109 addenda, lines ~7592/7594; the ANSWERS lens checks the quotes
  against that record, the other cites them): "I'd rather not have custom gotos everywhere"; "If you're putting
  another setjmp path be sure the memory management is solid."
- House rules: `docs/dev/guide/` (coding.md, style.md), `src/gen/CLAUDE.md`, `src/ir/CLAUDE.md`, `src/opt/CLAUDE.md`,
  docs/dev/learnings.md section 3 (checks).

## DENYLIST (do not open, grep, diff or list these)

- `docs/dev/lanes/u2e2b6fix_*` (the fix lane's report: derive everything yourself). In git commands exclude it with
  `':!docs/dev/lanes/u2e2b6fix_*'`; in plain grep use `--exclude='u2e2b6fix_*'`. It is deleted from the review tree
  and the plant copies; `git show 03f749aaf:docs/dev/lanes/...` would still print it: don't. (The earlier lanes'
  reports, `u2e2b6_report.md` and before, ARE inputs.)
- Scratch dir `/var/tmp/pcrec-pcrec/scratch/u2e2b6fix/` (the lane's) and every scratch dir except this round's and
  the r175 round's (`/var/tmp/pcrec-pcrec/scratch/crit-u2e2b6/`, READ-ONLY input: never write there); this round's
  `.coord/`; the other critic's lens dir and findings file.
- `git log` message BODIES beyond subject lines; box queue job logs (jobs 430-434 above all); the box queue; other
  worktrees (`/home/pcrec/projects/pcrec/worktrees/*` except `crit-u2e2b6c`).
- Your `<lens>_deliver.txt` is an INPUT: never write it.

## Trees and binaries (prebuilt; never rebuild)

- SUBJECT review tree: `/home/pcrec/projects/pcrec/worktrees/crit-u2e2b6c` (build/pcrec, build/pcrec-harness,
  build/libpcrec.a, build/product_check). BASE: `/var/tmp/pcrec-pcrec/scratch/crit-u2e2b6c/base`; PRE:
  `/var/tmp/pcrec-pcrec/scratch/crit-u2e2b6c/pre` (clean git-archive builds, same four binaries, git-initialised).
- LEVERS BY TREE: SUBJECT and BASE have ONE lever, `--harness=product`. PRE needs BOTH, `--harness=product
  --harness=product-emit`, to reach the emitter. `--engine=dfa` forces the DFA (refuses rather than falls back).
  Lookarounds need `--features all` (the kit does NOT add it: pass it yourself).
- PLANTS: `/var/tmp/pcrec-pcrec/scratch/crit-u2e2b6c/plants/<ID>/tree` (a git-initialised SUBJECT archive + exactly the
  row's SAB edits with exact SAB_COUNT; `plants/<ID>/plant.log`; `git -C <tree> diff` shows the edit; compiler,
  harness, libpcrec.a, product_check). The 15 SABOTAGE-ROW plants (S3999 S4172 S4192 S4194 S4231 S4251 S4252 S4253
  S4257 S4258 S4259 S4300 S4301 S4302 S4303) belong to the CHECKS lens. The ASan plants (`build-asan/`, `-O1 -g
  -fsanitize=address,leak,undefined -fno-sanitize-recover=undefined -DPCREC_ARENA_POISON`) belong to the ANSWERS lens:
  `SAN0` (SUBJECT unplanted), `SANE` (`dr_reads` ignores the edge, so `dist_accepts` misses edge-only machines and
  `edge_guard`'s DISTANCE refusal fires), `SANN` (`edge_read` never filled, so `edge_guard`'s "without its edge-read
  population" refusal fires on every resolves form); defs in `plants/defs/`. Plants may still be building: the
  sabotage plants are ready when `/var/tmp/pcrec-pcrec/scratch/crit-u2e2b6c/plants/<ID>/plant.log` holds no build
  error and `plants/<ID>/tree/build/pcrec-harness` exists; the ASan ones when `plants/<ID>/plant.log` ends
  `<ID> rc=0`. Poll every 2 minutes, work on something else meanwhile.

## The run kit: `/var/tmp/pcrec-pcrec/scratch/crit-u2e2b6c/kit/` (read each script's header)

- Tree names (`bin.sh`): `subject`, `base`, `pre`, `plant:<ID>`; `subjectpe` / `basepe` = that tree's harness +
  `--harness=product`; `prepe` = PRE's harness + its two levers. `pe.sh TREE ...` = that tree's harness with ITS
  lever(s) (plants: `--harness=product`; SAN plants use build-asan, leaks reported), or `HARN=1 kit/cc.sh plant:<ID>
  OUT 'PAT' --harness=product --features all ...`.
- `cc.sh TREE OUTDIR 'PAT' [flags]` -> OUTDIR/rx.c (same basename `rx` everywhere: compare trees in two OUTDIRs).
  `pair.sh OUTDIR 'PAT' [flags]` -> base vs subject IDENTICAL/DIFFER (default CLI, no levers).
- `mdrv.sh TREE OUTDIR 'PAT' OFLAGS ALPHABET MAXLEN [SUBJFILE] [-- pcrec flags]`: ONE compile, then the multi-subject
  driver with an IN-PROCESS libpcre2-8 10.46 oracle over every subject over ALPHABET (C escapes) to MAXLEN (or
  SUBJFILE lines): `_search` from EVERY start, `_match` at every start, find-all from 0. `LIMIT=100000000` prints every
  mismatch as `DIFF ...`; last line `SUMMARY cells=.. diff=..`. OFLAGS = the oracle's letters (i m u U, '-' none).
  Example (checked by the coordinator: 356,807 cells, diff=0): `kit/mdrv.sh subjectpe $D/x 'c$|\Z\w(?<=\nb)$' - 'abc\n'
  7 -- --features all`. UTF-8: a start inside a multibyte character answers `pcrec=error-7 pcre2=error-36`: a KIT
  ARTIFACT, never a finding. `mx.sh` (same arguments): an EXACT-SIZE malloc'd subject, always ASan+UBSan (reads
  below/above the subject are reported). `pp.sh`: the poisoned-prefix driver (header).
- `poprun.sh TREE auto|dfa OUTDIR [ID-REGEX]`: r172 population rows through mdrv. `facts.sh TREE 'PAT'` (--emit-facts
  to stdout). `pc.sh TREE [PATTERN ALPHABET]` (the tree's product_check; one-pattern mode, or the whole case list).
  `PCREC_DFA_BUILD_TRACE=1` prints one DFABUILD line per build (stderr). `sweep.sh` (tree-vs-tree emitted-C sweep).
- Suites (1 run each; `export TMPDIR=<your lens dir>/tmp` first): `prodemit.sh TREE` (TREE's
  tests/lookaround/run_product_emit.sh on its harness; verdict "checks failed: N"), `core.sh TREE`
  (tests/core/run_core_tests.sh; product_check runs inside it).
- Anchor-quoting check: `(cd /home/pcrec/projects/pcrec/worktrees/crit-u2e2b6c && python3 -I
  scripts/m6read_check_sab_anchors.py)`. A row's REACH can be run by hand with `TREE=<tree root>` in your scratch dir.

## Populations (read-only)

- `kit/population_look.q.tsv` (1,650), `kit/population_unique.q.tsv` (6,554): quoted-escape patterns (`--pattern-esc`).
- `population/r172/` (`pop*.tsv` 159 rows: id, pattern, alphabet, maxlen, oracle flags, pcrec flags, extra subjects;
  `subj/<id>` HEX subject lists).
- The r175 "72-shape grid": `c$|A B L E`, A in {`\Z`,`\z`,`$`}, B in {`\w`,`.`,`\w+`,`[ab]?`}, L in {`(?<=ab)`,`(?<!ab)`,
  `(?<=a.)`}, E in {`$`,`\z`} (r175 answers lens; on BASE 36 refused as a regression vs PRE, 18 refused on both).
- The COORDINATOR runs, do NOT repeat (spot-check with one `pair.sh`/`mdrv.sh` at most): the DEFAULT emitted-C identity
  sweeps SUBJECT vs BASE and SUBJECT vs PRE (look + unique + 48 crafted); a lever emitted-C sweep basepe vs subjectpe
  (look + crafted); the r172 population under the lever (basepe and subjectpe, auto and dfa); compile cost; the gate
  item 3 run (`run_lookaround_diff.sh` with and without LOOK_FLAGS) on SUBJECT. Your job is cells BEYOND these.

## Output format (binding)

- Your findings file `/var/tmp/pcrec-pcrec/scratch/crit-u2e2b6c/<lens>.md` is PRE-CREATED with `## Items`,
  `## Findings`, `## PROBED-AND-HELD`, `## End`. APPEND to it (Edit inserting under the right heading, or a careful
  shell append) one item at a time, the moment you have it. NEVER overwrite it with a whole-file Write (the harness
  refuses it). If a harness rule refuses your edit, SendMessage your findings to the coordinator at once, marked
  relayed.
- `## Items`: one line per r175 item you were asked about: `<ID>: CLOSED | OPEN | PARTLY` + evidence (command and
  observed result, or file:line).
- `## Findings` (only what BLOCKS, or a new answer/regression): id `<LENS>-n`; CONFIRMED (repro: input, exact command,
  observed vs expected) or SUSPECTED (what would confirm it); severity (answer / speed / size / maintenance / doc /
  design); effort; blast radius; file:line. A "a plant would stay green" claim needs its plant: name the exact edit and
  witness as SUSPECTED (or EMULATE it on emitted C and say so); the coordinator builds it.
- `## PROBED-AND-HELD`: what held, WITH case counts; state the MINIMUM and MAXIMUM subject length your pool reached.
- Last, under `## End`, the line `CRITIC COMPLETE`.
- Then run `/home/pcrec/projects/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-pcrec/scratch/crit-u2e2b6c --deliver
  /var/tmp/pcrec-pcrec/scratch/crit-u2e2b6c/<lens>_deliver.txt <lens>` and end only when it prints
  `lanecheck: DONE rc=0` (`DONE rc=1` = a failure: fix and re-run).
- Final reply at most 150 words. A nested agent's final reply often fails to arrive: EXPECTED, no escalation; the
  `CRITIC COMPLETE` line in your file is the delivery.
