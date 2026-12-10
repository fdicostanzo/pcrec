# COMMON brief: closure check r172b, topic u2e2b3d (CODE mode, one critic)

Read this whole file first, then your lens prompt. You are a READ-ONLY critic.

## Scope mandate (binding)

- You may touch ONLY: the pcrec repository /home/pcrec/projects/pcrec (READ ONLY) and your own scratch dir
  `/var/tmp/pcrec-pcrec/scratch/crit-u2e2b3d/closure/` (write ONLY there; your findings file lives in the round dir,
  named in your prompt). Never /tmp: `export TMPDIR=/var/tmp/pcrec-pcrec/scratch/crit-u2e2b3d/closure/tmp` and
  `mkdir -p` it first. No other directory, no home-directory or system config, no other repo.
- Never edit, commit, branch, stash or check out anything in the repo or in any worktree. Never run `make` (any
  target) and never run a whole suite (`make test`, mech, a battery). Probe with the prebuilt binaries below. The suite
  runners you may run are the kit's `core.sh`, `prodemit.sh` and `endmark.sh` wrappers (each one test script).
- EVERYTHING you run is under `nice -n 19` (the kit's wrappers already are). Any pcrec compile of a GENERATED or
  growth family runs under `/home/pcrec/projects/pcrec/scripts/watchdog -s 120 -m 4g -S closure -- ...` (the kit's
  `cc.sh`/`mdrv.sh` already do); never detach (`setsid`, `&`, daemons).
- Kill only your own processes, by PID, with `/home/pcrec/projects/pcrec/scripts/safekill PID`. Never `pkill -f`.
- Markers you add to emitted C use `_exit(N)` (after `#include <unistd.h>`), NEVER `__builtin_trap`/`abort`.
- Pass patterns in SINGLE quotes or via a file; before citing an emitted file, check its `Pattern:` header is the
  pattern you meant (shell quoting has eaten `\b` before).
- Never `cd` in a compound command; use absolute paths (a `(cd X && ...)` subshell is fine).
- Budget: about 3,000 pcrec compiles in total (a `mdrv.sh` call = 1 compile however many subjects it checks; a
  `pair.sh` = 2). perf runs: at most 10 `perf stat` calls of at most 10 repeats each.

## Subject (frozen)

- SUBJECT: branch `lane/u2e2b3cfix` = `d89553561d1288d2092eb9d310b39df368a77aa2` (3 commits).
- BASE: `7b3383abeb76063c4207eeb25c761b441ea6ae33` (`lane/u2e2b3c`, the tree review r172 reviewed; the lane's parent).
- Diff to read: `git -C /home/pcrec/projects/pcrec diff 7b3383abe d89553561 -- . ':!docs/dev/lanes/u2e2b3cfix_*'`
  (src/gen/emit_dfa.c, src/ir/dfa.c, tests/lookaround/run_product_emit.sh, sabotage rows S4063/S4080/S4093 headers,
  NEW rows S4120 and S4121, docs/design/checkers.md, a history index line).
- What the subject must do: the "Manager rulings" of review r172, on main:
  `git -C /home/pcrec/projects/pcrec show ee2197665:docs/dev/reviews/2026-12-04-r172-u2e2b3c.md` (read the WHOLE
  review: findings ANSWERS-1/2, CENSUS-1/2, DEADSTART-1/2, CHECKS-1/2/3, IDENTITY-1..4, then "Manager rulings"
  1-7). Its critic texts and verify.md are in `docs/dev/reviews/2026-12-04-r172-u2e2b3c/` (INPUTS, read freely).
  The ruled scope, in short: ruling 1 ANSWERS-1/2 DOC+PLAN (recorded by class in checkers.md (c) "Reverse record";
  the five witnesses joined to (d)'s / (b)'s gate-3a lists); ruling 2 CENSUS-1, CHECKS-1, IDENTITY-1, IDENTITY-2
  FIX-NOW; ruling 3 DEADSTART-1 KEEP + one corrected sentence in checkers.md "(a) PRIME" and gate item 7, CHECKS-2's
  S4063/S4080 headers; ruling 4 CENSUS-2, DEADSTART-2, CHECKS-3 DOC; ruling 5 IDENTITY-3/4 are (b)'s REMODELS FIRST
  and must NOT be in this subject. Quote the review's own words where you judge a ruling; never this paraphrase.
- Lever-only interim wrongness ACCEPTED for this stage (do not report it as new): lever cells whose right answer
  needs (b) RESOLVE (a lookbehind asked from a start inside/above its window) or (d) EDGE (a negative lookbehind's
  floor at position 0); BASE's declared (b)/(d) cells may stay wrong. What may NOT happen: a cell BASE answers right
  that SUBJECT answers wrong.

## Rulings (frozen; read with `git show <commit>:path`, never the live tree)

- main at the freeze: `ee2197665`; decisions.md `111992e5a`; plan.md `08621a211`. Earlier reviews
  `docs/dev/reviews/2026-12-04-*` and their "Manager rulings" are INPUTS (rulings in force), as are the u2e2b3c and
  earlier lane reports.
- The owner's directions, VERBATIM (you check them against the code): "I'd rather not have custom gotos everywhere";
  "If you're putting another setjmp path be sure the memory management is solid."
- House rules: `docs/dev/guide/` (coding.md, style.md, architecture.md), `src/gen/CLAUDE.md`, `src/ir/CLAUDE.md`.

## DENYLIST (do not open, grep, diff or list these)

- `docs/dev/lanes/u2e2b3cfix_*` (the fix lane's own report: derive everything yourself). In git commands exclude it
  with `':!docs/dev/lanes/u2e2b3cfix_*'`; in plain grep use `--exclude='u2e2b3cfix_*'`. It is deleted from the review
  tree, BASE and plant copies; `git show d89553561:...` would still print it: don't.
- Scratch dir `/var/tmp/pcrec-pcrec/scratch/u2e2b3cfix/`; every other `crit-*` scratch dir; this round's `.coord/`.
- `git log` message BODIES beyond subject lines, job logs, the box queue, other worktrees
  (`/home/pcrec/projects/pcrec/worktrees/*` except `crit-u2e2b3d`).
- Your `closure_deliver.txt` is an INPUT: never write it.

## Trees and binaries (prebuilt; never rebuild)

- SUBJECT review tree: `/home/pcrec/projects/pcrec/worktrees/crit-u2e2b3d` (build/pcrec, build/pcrec-harness,
  build/libpcrec.a, build/product_check). BASE: `/var/tmp/pcrec-pcrec/scratch/crit-u2e2b3d/base` (clean git-archive
  build of 7b3383abe; same binaries). BASE is also the REVIEWED tree of r172.
- PLANTS (`/var/tmp/pcrec-pcrec/scratch/crit-u2e2b3d/plants/<ID>/tree`, each git-initialised, `plant.log` lists the
  applied edits; the edit is `git -C <tree> diff`):
  - `S4120`, `S4121`: SUBJECT + that sabotage row's edits (exact SAB_COUNT), compiler + harness + product_check.
  - `VC1`: SUBJECT + a coordinator plant: the scan-edge chain's CONSTANT accept value recorded as `1` instead of `v`
    (`acc_record_const`'s `accv = v;` line; def `plants/defs/VC1.sh`). `VC1B`: the SAME edit on BASE.
    (r172 CENSUS-1 said a plant on the chain value stayed green at BASE.)
  - `SAN0`: SUBJECT unplanted, `build-asan/` built with `-O1 -g -fsanitize=address,leak,undefined
    -fno-sanitize-recover=undefined -DPCREC_ARENA_POISON` (`make asan`'s flags + UBSan). `SAN4121`: the same build
    of SUBJECT + S4121's edit (the new invariant forced to trip on every tagged machine: the FAILURE PATH).
- The levers: the product emitter runs only under `pcrec-harness --harness=product --harness=product-emit`;
  `--engine=dfa` forces the DFA. Without the levers every lookaround compiles as at BASE (VM or default DFA).

## The run kit: `/var/tmp/pcrec-pcrec/scratch/crit-u2e2b3d/kit/` (read each script's header)

- Tree names: `base`, `subject`, `plant:<ID>`; `basepe` / `subjectpe` = that tree's harness WITH both levers. For a
  plant's harness with levers: `kit/pe.sh plant:<ID> ...` (SAN plants use their build-asan harness, leaks reported),
  or `HARN=1 kit/cc.sh plant:<ID> OUT 'PAT' --harness=product --harness=product-emit ...`.
- `cc.sh TREE OUTDIR 'PAT' [flags]` -> OUTDIR/rx.c (same basename `rx` everywhere). `pair.sh OUTDIR 'PAT' [flags]`
  -> base vs subject IDENTICAL/DIFFER. Lookarounds need `--features all`.
- NEW: `mdrv.sh TREE OUTDIR 'PAT' OFLAGS ALPHABET MAXLEN [SUBJFILE] [-- pcrec flags]`: ONE compile, then the
  multi-subject driver `mdrv.c` with an IN-PROCESS libpcre2-8 10.46 oracle checks every subject over ALPHABET (C
  escapes) to MAXLEN (or SUBJFILE lines) on `_search` from every start, `_match` at every start (PCRE2_ANCHORED), and
  find-all from 0. `LIMIT=100000000` prints every mismatch as `DIFF <mode> '<subject>' <start> pcrec=.. pcre2=..`;
  the last line is `SUMMARY cells=.. diff=..`. NOT-WORSE check: run BASE (`basepe`) and SUBJECT (`subjectpe`) with
  LIMIT high and `comm -13` the sorted DIFF lines (a line only in SUBJECT = a newly broken cell). `SAN=1` builds the
  artifact + driver under ASan+UBSan. Example: `kit/mdrv.sh subjectpe $D/x '(?<!ab)c+' - abc 6 -- --features all
  --engine=dfa`.
- `drv.sh` / `oracle2` (single-subject driver / oracle, as in r172), `facts.sh TREE 'PAT'`, `pc.sh TREE`.
- Suites: `prodemit.sh TREE` (TREE's tests/lookaround/run_product_emit.sh on its harness; verdict "checks failed:
  N"), `endmark.sh TREE` (TREE's tests/endmark/run_b3_checks.sh; `ASAN=1 endmark.sh plant:SAN4121` runs it on the
  ASan compiler), `core.sh TREE`. TMPDIR must be your closure dir. 1 run each; a plant run is red when its count of
  failed checks is > 0.
- The anchor-quoting check: `bash -c 'cd /home/pcrec/projects/pcrec/worktrees/crit-u2e2b3d && python3 -I
  scripts/m6read_check_sab_anchors.py'`. A row's REACH can be run by hand with `TREE=<tree root>` in a scratch dir.
- The coordinator runs the DEFAULT emitted-C identity sweep BASE vs SUBJECT over population_look (1,650) + unique
  (6,554) itself: do NOT repeat it (you may spot-check with `pair.sh`).

## Output format (binding)

- Your findings file is PRE-CREATED with `## Findings`, `## PROBED-AND-HELD`, `## End`. APPEND to it (Edit
  inserting under the right heading, or a careful shell append) one item at a time, the moment you have it. NEVER
  overwrite it with a whole-file Write (the harness refuses it and the file stays empty). If a harness rule refuses
  your edit, SendMessage your findings to the coordinator (`crit-u2e2b3d`) at once, marked relayed.
- Under `## Findings`: FIRST a per-ruling table, one line per r172 finding id (ANSWERS-1, ANSWERS-2, CENSUS-1,
  CENSUS-2, DEADSTART-1, DEADSTART-2, CHECKS-1, CHECKS-2, CHECKS-3, IDENTITY-1, IDENTITY-2, IDENTITY-3, IDENTITY-4):
  CLOSED / OPEN / PARTLY, with the evidence (file:line, command, count). Then any NEW finding, ONLY if it blocks
  closure: id `CLOSURE-n`, CONFIRMED (repro: input, exact command, observed vs expected) or SUSPECTED (what would
  confirm it); severity (answer / speed / size / maintenance / doc / design); effort; blast radius; file:line or §.
- PROBED-AND-HELD: what held, WITH case counts; state the MINIMUM/MAXIMUM subject length your pool reached.
- Last, under `## End`, write the line `CRITIC COMPLETE`.
- Then run `/home/pcrec/projects/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-pcrec/scratch/crit-u2e2b3d --deliver
  /var/tmp/pcrec-pcrec/scratch/crit-u2e2b3d/closure_deliver.txt closure` and end only when it prints
  `lanecheck: DONE rc=0` (`DONE rc=1` = a failure: fix and re-run).
- Final reply at most 150 words. A nested agent's final reply often fails to arrive: EXPECTED, no escalation; the
  `CRITIC COMPLETE` line in your file is the delivery.
