# COMMON brief: critic round r173, topic u2e2b4 (CODE mode, five critics)

Read this whole file first, then your lens prompt. You are a READ-ONLY critic. Your prompt gives you ONE question
(at most two sub-parts); stay inside it.

## Scope mandate (binding)

- You may touch ONLY: the pcrec repository /home/pcrec/projects/pcrec (READ ONLY) and your own scratch dir
  `/var/tmp/pcrec-pcrec/scratch/crit-u2e2b4/<lens>/` (write ONLY there, plus your pre-created findings file
  `/var/tmp/pcrec-pcrec/scratch/crit-u2e2b4/<lens>.md`). Never /tmp: `export TMPDIR=/var/tmp/pcrec-pcrec/scratch/crit-u2e2b4/<lens>/tmp`
  and `mkdir -p` it first. No other directory, no home-directory or system config, no other repo (pcrec-bench included).
- Never edit, commit, branch, stash or check out anything in the repo or in any worktree. Never run `make` (any
  target) and never run a whole suite (`make test`, mech, a battery). Probe with the prebuilt binaries below. The suite
  runners you may run are the kit's `core.sh`, `prodemit.sh` and `endmark.sh` wrappers (each ONE test script).
- EVERYTHING you run is under `nice -n 19` (the kit's wrappers already are). Any pcrec compile of a GENERATED or
  growth family runs under `/home/pcrec/projects/pcrec/scripts/watchdog -s 120 -m 4g -S <lens> -- ...` (the kit's
  `cc.sh`/`mdrv.sh` already do); never detach (`setsid`, `&`, `nohup`, daemons).
- Kill only your own processes, by PID, with `/home/pcrec/projects/pcrec/scripts/safekill PID`. Never `pkill -f`.
- Markers you add to emitted C use `_exit(N)` (after `#include <unistd.h>`), NEVER `__builtin_trap`/`abort`.
- Pass patterns in SINGLE quotes or via a file; before citing an emitted file, check its `Pattern:` header is the
  pattern you meant (shell quoting has eaten `\b` before).
- Never `cd` in a compound command; use absolute paths (a `(cd X && ...)` subshell is fine).
- The box is shared: a queued `make test` may be running. perf: `taskset -c 7 perf stat -e instructions:u -r 5`,
  instructions only (never wall time as evidence).
- Budgets (compiles; a `mdrv.sh`/`cc.sh`/`drv.sh` call = 1, a `pair.sh` = 2, a sweep row = 2). ROUND TOTAL about
  8,000 = answers 1,500 + memory 1,800 + twin 1,500 + structure 1,700 (+ at most 20 `perf stat` calls of 5 repeats)
  + checks 1,500 (+ at most 14 suite-wrapper runs). Stay inside your own line.

## Subject (frozen)

- SUBJECT: branch `lane/u2e2b4` = `2d45d1396e2c8fad15dccad1f3222b90e2da9e21` (7 commits).
- BASE: `d89553561d1288d2092eb9d310b39df368a77aa2` (`lane/u2e2b3cfix`, the lane's parent: main + U2e-2 steps (a) PRIME
  and (c) accept VALUE + review r172's fixes; closed by r172b).
- Diff to read: `git -C /home/pcrec/projects/pcrec diff d89553561 2d45d1396 -- . ':!docs/dev/lanes/u2e2b4_*'`
  (src/gen/emit_dfa.c, src/opt/scanedge.c, src/ir/dfa.c, docs/design/checkers.md, tests/lookaround/product_resolve.rxt
  + .gen.py + run_product_emit.sh + CLAUDE.md, sabotage rows S4063/S4080/S4086/S4090/S4120/S4121/S74 edited, NEW rows
  S4130/S4131/S4132, a history index line). Commit SUBJECT lines: `git log --format='%h %s' d89553561..2d45d1396`.
- What it claims to be, in commit order:
  (1) closure r172b's carried docs, and a check of whether the scan-edge chain's VALUE store is dead (delete if so);
  (2) remodel IDENTITY-3: one walked-set derivation per artifact (`dfa_walks`, `dfa_walk_bit`);
  (3) remodel IDENTITY-4: the value-kind row (`acc_value_kinds[]`) carries record/decode acts and the cell element type;
  (4) docs/design/checkers.md "U2e-2: the emitter (REVISION 7)" item (b) RESOLVE: the twin column and the phase
      switch as a MOVING FLOOR in the reverse loop, plus its `.rxt` file and sabotage rows.
  (1)-(3) claim DEFAULT BYTE IDENTITY; (b) is LEVER-ONLY (`pcrec-harness --harness=product --harness=product-emit`).
- A DESIGN ADDENDUM made during the build (no design round yet): src/opt/scanedge.c `in_degrees` now marks a RESOLVE
  twin a VIEW target (precondition 6) instead of a SEED target (precondition 8), so a chain that a twin heads is
  trimmed or refused. The subject's own account is checkers.md (b)'s new "**AS BUILT**" paragraph (read it there).
- The design of record: `git show 2d45d1396:docs/design/checkers.md`, section "U2e-2: the emitter (REVISION 7 ...)"
  (line ~795 on), items (a) PRIME, (b) RESOLVE, (c) VALUE, (d) EDGE, "The gate a build lane must pass" (items 2, 3, 3a, 7,
  8, 9), "Remodels, in landing order". Scan-edge preconditions (6) and (8): src/opt/scanedge.c (grep `precondition`)
  and its directory's CLAUDE.md.
- Rulings this subject executes, on main (`git -C /home/pcrec/projects/pcrec show 0a9d7c544:<path>`):
  `docs/dev/reviews/2026-12-04-r172-u2e2b3c.md` ("Manager rulings", esp. 5: IDENTITY-3/4 are (b)'s REMODELS FIRST,
  each its own byte-identical commit) and `docs/dev/reviews/2026-12-04-closure_r172b.md` ("Manager rulings" 2-4:
  CLOSURE-1 "the question becomes a SIMPLIFICATION check carried into the (b) lane's first commit: if the chain value
  store is dead on every form, delete it (one record fewer in the census) and say so; else name a witness that reads
  it"; 3 "IDENTITY-1's remaining four derivation sites RIDE IDENTITY-4 at (b) (the value-kind row carries the element
  type with its acts)"; 4 the doc nits). Their critic texts are INPUTS too (the sibling directories).
- STAGED wrongness ACCEPTED for this stage (do not report it as new): lever cells whose right answer needs (d) EDGE.
  Quote of the design, (d): "the EDGE ACCEPT at subject position 0 ... read where the reverse walk TERMINATES at
  position 0"; witnesses `(?<!ab)c+` on `c` from 0 -> `0 1`, `bc` -> `1 2`; `(?<=ab)c*\z` on `ab` from 2 -> `2 2`;
  `(?<!b\n)c*$`; `(?<=a{300})c*\z`. Anything else wrong under the levers, and ANY cell BASE answers right that SUBJECT
  answers wrong, is in scope. Default (no lever) artifacts must not move at all.

## Rulings and owner directions (frozen)

- main at the freeze: `0a9d7c544`; decisions.md `111992e5a`; plan.md `08621a211`. Read rulings with
  `git show <commit>:path`, never the live tree. Earlier reviews r168-r172b (docs/dev/reviews/2026-12-04-*) and the
  u2e2b1..u2e2b3cfix lane reports (docs/dev/lanes/u2e2b1*..u2e2b3cfix*) are INPUTS.
- The owner's directions, VERBATIM (recorded in decisions.md D109's two addenda, 2026-12-03/04; the STRUCTURE lens
  alone checks the quotes against that record, the others cite them): "I'd rather not have custom gotos everywhere";
  "If you're putting another setjmp path be sure the memory management is solid."
- House rules: `docs/dev/guide/` (coding.md, style.md, architecture.md), `src/gen/CLAUDE.md`, `src/opt/CLAUDE.md`,
  `src/ir/CLAUDE.md`, docs/dev/learnings.md section 3 (checks).

## DENYLIST (do not open, grep, diff or list these)

- `docs/dev/lanes/u2e2b4_*` (the lane's own report: derive everything yourself). In git commands exclude it with
  `':!docs/dev/lanes/u2e2b4_*'`; in plain grep use `--exclude='u2e2b4_*'`. It is deleted from the review tree, BASE and
  plant copies; `git show 2d45d1396:docs/dev/lanes/...` would still print it: don't.
- Scratch dir `/var/tmp/pcrec-pcrec/scratch/u2e2b4/` and every other scratch dir except this round's and the r172 copy
  named below; this round's `.coord/`; other critics' lens dirs and findings files.
- `git log` message BODIES beyond subject lines, job logs, the box queue, other worktrees
  (`/home/pcrec/projects/pcrec/worktrees/*` except `crit-u2e2b4`).
- Your `<lens>_deliver.txt` is an INPUT: never write it.

## Trees and binaries (prebuilt; never rebuild)

- SUBJECT review tree: `/home/pcrec/projects/pcrec/worktrees/crit-u2e2b4` (build/pcrec, build/pcrec-harness,
  build/libpcrec.a, build/product_check). BASE: `/var/tmp/pcrec-pcrec/scratch/crit-u2e2b4/base` (clean git-archive
  build of d89553561; same binaries).
- PLANTS (`/var/tmp/pcrec-pcrec/scratch/crit-u2e2b4/plants/<ID>/tree`, each a git-initialised SUBJECT archive + the
  edit; `plant.log` lists it; `git -C <tree> diff` shows it). Each is assigned to ONE lens (others may RUN one as a
  reference tree but never judge it):
  - CHECKS lens: `S4130`, `S4131`, `S4132` (new rows), `S74`, `S4086`, `S4090`, `S4120` (re-anchored rows), each
    exactly that row's SAB edits (exact SAB_COUNT), compiler + harness + product_check.
  - TWIN lens: `TWN` = the twin counted as an in-edge but marked NEITHER view nor seed target (defs: `plants/defs/TWN.sh`).
    (`S4132` = marked a SEED target, i.e. BASE's mark, is the checks lens's row; the twin lens may run it as reference.)
  - STRUCTURE lens: `VC1` = the chain's constant accept value recorded as `1` instead of `v` (`plants/defs/VC1.sh`;
    r172b CLOSURE-1's plant re-made on SUBJECT).
  - MEMORY lens: `SAN0` = SUBJECT unplanted, `build-asan/` built `-O1 -g -fsanitize=address,leak,undefined
    -fno-sanitize-recover=undefined -DPCREC_ARENA_POISON`; `SANF1` = the same build with `dfa_resolve_before` ALWAYS
    refusing (`plants/defs/SANF1.sh`), so every reverse RESOLVE compile takes the new internal-error `pcrec_ctx_fail`
    path (a longjmp) with leaks reported.
- The levers: the product emitter runs only under `pcrec-harness --harness=product --harness=product-emit`;
  `--engine=dfa` forces the DFA (refuses rather than falls back). Without the levers every lookaround compiles as at
  BASE. Lookarounds need `--features all`.

## The run kit: `/var/tmp/pcrec-pcrec/scratch/crit-u2e2b4/kit/` (read each script's header)

- Tree names: `base`, `subject`, `plant:<ID>`; `basepe` / `subjectpe` = that tree's harness WITH both levers. For a
  plant's harness with levers: `kit/pe.sh plant:<ID> ...` (SAN plants use their build-asan harness, leaks reported),
  or `HARN=1 kit/cc.sh plant:<ID> OUT 'PAT' --harness=product --harness=product-emit ...`.
- `cc.sh TREE OUTDIR 'PAT' [flags]` -> OUTDIR/rx.c (same basename `rx` everywhere: compare BASE/SUBJECT in two
  OUTDIRs). `pair.sh OUTDIR 'PAT' [flags]` -> base vs subject IDENTICAL/DIFFER (default CLI, no levers).
- `mdrv.sh TREE OUTDIR 'PAT' OFLAGS ALPHABET MAXLEN [SUBJFILE] [-- pcrec flags]`: ONE compile, then the multi-subject
  driver `mdrv.c` with an IN-PROCESS libpcre2-8 10.46 oracle checks every subject over ALPHABET (C escapes) to MAXLEN
  (or SUBJFILE lines) on `_search` from every start, `_match` at every start (PCRE2_ANCHORED), and find-all from 0.
  `LIMIT=100000000` prints every mismatch as `DIFF <mode> '<subject>' <start> pcrec=.. pcre2=..`; the last line is
  `SUMMARY cells=.. diff=..`. NOT-WORSE check: run `basepe` and `subjectpe` with LIMIT high and `comm -13` the sorted
  DIFF lines (a line only in SUBJECT = a newly broken cell). `SAN=1` builds the artifact + driver under ASan+UBSan
  (`-fno-sanitize-recover=all`). OFLAGS = the oracle's letters (i m u U, '-' none): give the SAME options you give
  pcrec. Example: `kit/mdrv.sh subjectpe $D/x '(?<=ab)c+' - abc 6 -- --features all --engine=dfa`.
  UTF-8: ALPHABET enumerates BYTES, so under `-e utf8` (OFLAGS `u`) a multibyte letter yields invalid subjects that
  libpcre2 answers `error-N` (checked: `(?<=éa)c+` over 'éac' = 14,632 such DIFF lines): use a SUBJFILE of valid
  subjects (e.g. `population/r172/subj/<id>`) for UTF rows.
- `drv.sh` / `oracle2` (single subject), `facts.sh TREE 'PAT'` (--emit-facts prints to stdout, takes no -o),
  `pc.sh TREE` (the tree's product_check), `sweep.sh` (BASE-vs-SUBJECT emitted-C sweep over a population).
- Suites (1 run each, TMPDIR must be your lens dir): `prodemit.sh TREE` (TREE's tests/lookaround/run_product_emit.sh
  on its harness; verdict line "checks failed: N", N > 0 = red), `endmark.sh TREE`, `core.sh TREE`.
- The anchor-quoting check: `bash -c 'cd /home/pcrec/projects/pcrec/worktrees/crit-u2e2b4 && python3 -I
  scripts/m6read_check_sab_anchors.py'`. A row's REACH can be run by hand with `TREE=<tree root>` in a scratch dir.

## Populations (they exist; read-only)

- `kit/population_look.q.tsv` (1,650) and `kit/population_unique.q.tsv` (6,554): quoted-escape patterns
  (`--pattern-esc`), columns pattern / flags / encoding / engine / pcrec flags. The COORDINATOR runs the DEFAULT
  emitted-C identity sweep BASE vs SUBJECT over both plus gate item 2's crafted rev-end pairs itself: do NOT repeat it
  (spot-check with `pair.sh` only).
- `population/r172/` (read-only copy of review r172's answers population): `pop*.tsv` (159 rows; columns: id,
  pattern (raw), alphabet (C-escape quoted), maxlen, oracle flags, pcrec flags, extra subjects) and `subj/<id>`
  (subject lists). The lane's own population claim was made "over the r172 subject set (144 oracled patterns)".
- The subject's own file: `tests/lookaround/product_resolve.rxt` (9 blocks, 101 cases) in the review tree.

## Output format (binding)

- Your findings file `/var/tmp/pcrec-pcrec/scratch/crit-u2e2b4/<lens>.md` is PRE-CREATED with `## Findings`,
  `## PROBED-AND-HELD`, `## End`. APPEND to it (Edit inserting under the right heading, or a careful shell append) one
  item at a time, the moment you have it: one append per finding. NEVER overwrite it with a whole-file Write (the
  harness refuses it and the file stays empty). If a harness rule refuses your edit, SendMessage your findings to the
  coordinator (`crit-u2e2b4`) at once, marked relayed.
- Each finding: id `<LENS>-n`; CONFIRMED (repro: input, exact command, observed vs expected) or SUSPECTED (what would
  confirm it); severity (answer / speed / size / maintenance / doc / design); effort; blast radius; file:line or §. A
  finding against a ruled D-row or manager ruling cites it and argues, or drops. Findings go under `## Findings`,
  ABOVE `## PROBED-AND-HELD`. A finding of the form "a plant would stay green, add a row" needs its plant built: you
  cannot build, so name it SUSPECTED with the exact edit and witness, and the coordinator builds and runs it.
- PROBED-AND-HELD: what held, WITH case counts; state the MINIMUM and MAXIMUM witness/subject length your pool reached.
- Last, under `## End`, write the line `CRITIC COMPLETE`.
- Then run `/home/pcrec/projects/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-pcrec/scratch/crit-u2e2b4 --deliver
  /var/tmp/pcrec-pcrec/scratch/crit-u2e2b4/<lens>_deliver.txt <lens>` and end only when it prints
  `lanecheck: DONE rc=0` (`DONE rc=1` = a failure: fix and re-run).
- Final reply at most 150 words. A nested agent's final reply often fails to arrive: EXPECTED, no escalation; the
  `CRITIC COMPLETE` line in your file is the delivery.
