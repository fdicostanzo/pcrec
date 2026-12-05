# COMMON brief: critic round r174, topic u2e2b5 (CODE mode, five critics)

Read this whole file first, then your lens prompt. You are a READ-ONLY critic. Your prompt gives you ONE question
(at most two sub-parts); stay inside it.

## Scope mandate (binding)

- You may touch ONLY: the pcrec repository /home/pcrec/projects/pcrec (READ ONLY) and your own scratch dir
  `/var/tmp/pcrec-pcrec/scratch/crit-u2e2b5/<lens>/` (write ONLY there, plus your pre-created findings file
  `/var/tmp/pcrec-pcrec/scratch/crit-u2e2b5/<lens>.md`). Never /tmp: `export TMPDIR=/var/tmp/pcrec-pcrec/scratch/crit-u2e2b5/<lens>/tmp`
  and `mkdir -p` it first. No other directory, no home-directory or system config, no other repo (pcrec-bench included).
- Never edit, commit, branch, stash or check out anything in the repo or in any worktree. Never run `make` (any
  target) and never run a whole suite (`make test`, mech, a battery). Probe with the prebuilt binaries below. The suite
  runners you may run are the kit's `core.sh`, `prodemit.sh` and `endmark.sh` wrappers (each ONE test script), and
  `pc.sh` (product_check).
- EVERYTHING you run is under `nice -n 19` (the kit's wrappers already are). Any pcrec compile of a GENERATED or
  growth family runs under `/home/pcrec/projects/pcrec/scripts/watchdog -s 120 -m 4g -S <lens> -- ...` (the kit's
  `cc.sh`/`mdrv.sh`/`mx.sh`/`pp.sh` already do); never detach (`setsid`, `&`, `nohup`, daemons).
- Kill only your own processes, by PID, with `/home/pcrec/projects/pcrec/scripts/safekill PID`. Never `pkill -f`.
- Markers you add to emitted C use `_exit(N)` (after `#include <unistd.h>`), NEVER `__builtin_trap`/`abort`.
- Pass patterns in SINGLE quotes or via a file; before citing an emitted file, check its `Pattern:` header is the
  pattern you meant (shell quoting has eaten `\b` before).
- Never `cd` in a compound command (a hook blocks it); use absolute paths (a `(cd X && ...)` subshell is fine).
- The box is shared: a queued `make test` may be running. perf: `taskset -c 7 perf stat -e instructions:u -r 5`,
  instructions only (never wall time as evidence). A speed claim in a CONFIRMED finding MUST be timed this way.
- Budgets (compiles; a `mdrv.sh`/`mx.sh`/`pp.sh`/`cc.sh`/`drv.sh` call = 1, a `pair.sh` = 2, a `poprun.sh` row = 1).
  ROUND TOTAL about 7,000 = answers 2,000 + floor 1,800 (+ at most 30 `perf stat` calls) + general 600
  + checks 1,000 (+ at most 16 suite-wrapper runs) + structure 800 (+ at most 20 `perf stat` calls). Stay inside
  your own line.

## Subject (frozen)

- SUBJECT: branch `lane/u2e2b5` = `ed307c247288da00ce12f0c54f3a6d78514a8881` (7 commits).
- BASE: `9b85e4d4f361d1a2ab5e65fefea4db224c585a0a` (`lane/u2e2b4fix`, the lane's parent: main + U2e-2 steps (a) PRIME,
  (c) accept VALUE, (b) RESOLVE + review r172/r173 fixes; closed by r173b).
- Diff to read: `git -C /home/pcrec/projects/pcrec diff 9b85e4d4f ed307c247 -- . ':!docs/dev/lanes/u2e2b5_*'`
  (src/gen/emit_dfa.c, src/ir/dfa.c, docs/design/checkers.md, tests/lookaround/product_edge.rxt + .gen.py +
  run_product_emit.sh + CLAUDE.md; sabotage rows S4130/S4170/S74 edited, S4171 DELETED, NEW rows S4190-S4194; a
  history index line). Commit SUBJECT lines: `git log --format='%h %s' 9b85e4d4f..ed307c247` (subject lines only).
- What it claims to be, in commit order:
  (1) closure r173b's carried docs (NETS-1: the floor-0 cost is one byte, S4171 a spelling pin; NETS-2: S74's stale
      `\Bfoo` lines);
  (2) docs/design/checkers.md "U2e-2: the emitter (REVISION 7)" item (d) EDGE-EMIT: the EDGE ACCEPT read at subject
      position 0 through ONE edge record (`emit_edge_record`) at the phase switch's floor-0 arm, and a new per-artifact
      edge table `<p>_reverse_is_accepting_at_edge` (`emit_edge_table`);
  (3) per r173b ruling 3, the RESOLVE floor DELETED as a simplification: the switch moves the floor to 0
      (`reverse_floor = 0;`); `dfa_resolve_before` and its two refusals removed; a value net S4190 replaces the retired
      spelling pin S4171.
  Claims: lever-wrong cells over the r172 population 3,360 -> 0; DEFAULT (no lever) artifacts byte-identical.
- A DESIGN ADDENDUM made during the build (no design round yet): `dist_accepts` (src/ir/dfa.c `dr_reads`) now
  counts the EDGE distance (else `(?<![\s\S]{2})c+` takes the plain value kind and the edge table refuses). The
  subject's own account is checkers.md (d)'s new "**AS BUILT**" paragraph and (b)'s "FLOOR SUPERSEDED" line (read
  them there: `git show ed307c247:docs/design/checkers.md`, section "U2e-2: the emitter (REVISION 7 ...)", line ~795 on:
  items (b), (c), (d), "The gate a build lane must pass" items 2, 3, 3a, 7, 8, 9, and items (e)-(j)).
- Rulings this subject executes, on main (`git -C /home/pcrec/projects/pcrec show 3a152f5d9:<path>`):
  `docs/dev/reviews/2026-12-05-closure_r173b.md` "Manager rulings" 2 (NETS-1/2 docs carried) and 3, quoted: "The
  floor's VALUE net: the (d) lane decides between the poisoned-prefix value net (the closure's prototype) and DELETING
  the near-redundant floor as a simplification (a floor of 0 reads at most one byte below the resolve floor because the
  twin's bounded checker dies on its own). Lean: delete, if (d)'s EDGE does not need the floor, with the one-byte read
  shown in bounds under ASan; else the value net." Earlier reviews r168-r173b (docs/dev/reviews/2026-12-0[45]-*) and
  the u2e2b1..u2e2b4fix lane reports (docs/dev/lanes/u2e2b1*..u2e2b4fix*) are INPUTS.
- STAGED WRONGNESS: none is accepted for this stage. The claim is 0 lever-wrong cells; ANY lever cell that differs from
  libpcre2 10.46 is in scope (say whether BASE answers it right too), and ANY default artifact byte move is in scope.

## Rulings and owner directions (frozen)

- main at the freeze: `3a152f5d9`; decisions.md last moved `111992e5a`; plan.md `ef9493a3a`. Read rulings with
  `git show <commit>:path`, never the live tree.
- The owner's directions, VERBATIM (recorded in decisions.md D109's addendum, line ~7594 at `3a152f5d9`; the STRUCTURE
  lens alone checks the quotes against that record, the others cite them): "I'd rather not have custom gotos
  everywhere"; "If you're putting another setjmp path be sure the memory management is solid."
- House rules: `docs/dev/guide/` (coding.md, style.md, architecture.md), `src/gen/CLAUDE.md`, `src/ir/CLAUDE.md`,
  docs/dev/learnings.md section 3 (checks).

## DENYLIST (do not open, grep, diff or list these)

- `docs/dev/lanes/u2e2b5_*` (the lane's own report: derive everything yourself). In git commands exclude it with
  `':!docs/dev/lanes/u2e2b5_*'`; in plain grep use `--exclude='u2e2b5_*'`. It is deleted from the review tree, BASE and
  plant copies; `git show ed307c247:docs/dev/lanes/...` would still print it: don't.
- Scratch dir `/var/tmp/pcrec-pcrec/scratch/u2e2b5/` (the lane's; checkers.md cites a `poison/` dir there: do NOT open
  it, re-derive with the kit) and every other scratch dir except this round's; this round's `.coord/`; other critics'
  lens dirs and findings files.
- `git log` message BODIES beyond subject lines, job logs, the box queue, other worktrees
  (`/home/pcrec/projects/pcrec/worktrees/*` except `crit-u2e2b5`).
- Your `<lens>_deliver.txt` is an INPUT: never write it.

## Trees and binaries (prebuilt; never rebuild)

- SUBJECT review tree: `/home/pcrec/projects/pcrec/worktrees/crit-u2e2b5` (build/pcrec, build/pcrec-harness,
  build/libpcrec.a). BASE: `/var/tmp/pcrec-pcrec/scratch/crit-u2e2b5/base` (clean git-archive build of 9b85e4d4f).
- PLANTS (`/var/tmp/pcrec-pcrec/scratch/crit-u2e2b5/plants/<ID>/tree`, each a git-initialised SUBJECT archive + the
  edit; `plants/<ID>/plant.log` lists it; `git -C <tree> diff` shows it; compiler + harness + product_check). Each is
  assigned to ONE lens (others may RUN one as a reference tree but never judge it):
  - CHECKS lens: `S4190`, `S4191`, `S4192`, `S4193`, `S4194` (new rows), `S4130`, `S4170`, `S74` (re-anchored or
    edited rows), each exactly that row's SAB edits (exact SAB_COUNT); `VSRC` (coordinator: the edge record reads the
    walk's STATE variable instead of `f->src`, the view on a viewed form; `plants/defs/VSRC.sh`).
  - STRUCTURE lens: `SAN0` = SUBJECT unplanted, `build-asan/` built `-O1 -g -fsanitize=address,leak,undefined
    -fno-sanitize-recover=undefined -DPCREC_ARENA_POISON`; `SANE` = the same build with S4194's edit (`dr_reads` ignores
    the edge), so every reverse RESOLVE machine whose only nonzero distance is the edge's takes `emit_edge_table`'s
    NEW `pcrec_ctx_fail` path (a longjmp) under the levers, leaks reported (`plants/defs/SANE.sh`).
  Plants may still be building when you start: `plants/<ID>/plant.log` ends `<ID> rc=0` (or the build_plants line
  `<ID> BUILT`) when ready; poll it every 2 minutes, work on something else meanwhile.
- The levers: the product emitter runs only under `pcrec-harness --harness=product --harness=product-emit`;
  `--engine=dfa` forces the DFA (refuses rather than falls back). Without the levers every lookaround compiles as at
  BASE. Lookarounds need `--features all`.

## The run kit: `/var/tmp/pcrec-pcrec/scratch/crit-u2e2b5/kit/` (read each script's header)

- Tree names: `base`, `subject`, `plant:<ID>`; `basepe` / `subjectpe` = that tree's harness WITH both levers. For a
  plant's harness with levers: `kit/pe.sh plant:<ID> ...` (SAN plants use their build-asan harness, leaks reported),
  or `HARN=1 kit/cc.sh plant:<ID> OUT 'PAT' --harness=product --harness=product-emit ...`.
- `cc.sh TREE OUTDIR 'PAT' [flags]` -> OUTDIR/rx.c (same basename `rx` everywhere: compare BASE/SUBJECT in two
  OUTDIRs). `pair.sh OUTDIR 'PAT' [flags]` -> base vs subject IDENTICAL/DIFFER (default CLI, no levers; add
  `--features all` yourself).
- `mdrv.sh TREE OUTDIR 'PAT' OFLAGS ALPHABET MAXLEN [SUBJFILE] [-- pcrec flags]`: ONE compile, then the multi-subject
  driver `mdrv.c` with an IN-PROCESS libpcre2-8 10.46 oracle checks every subject over ALPHABET (C escapes) to MAXLEN
  (or SUBJFILE lines, C escapes) on `_search` from EVERY start, `_match` at every start (PCRE2_ANCHORED), and find-all
  from 0. `LIMIT=100000000` prints every mismatch as `DIFF <mode> '<subject>' <start> pcrec=.. pcre2=..`; the last line
  is `SUMMARY cells=.. diff=..`. NOT-WORSE check: run `basepe` and `subjectpe` with LIMIT high and `comm -13` the sorted
  DIFF lines. `SAN=1` builds artifact + driver under ASan+UBSan, but its subjects sit in a static buffer: for a read
  BELOW the subject use `mx.sh` (same arguments; an EXACT-SIZE malloc'd subject, always ASan+UBSan). OFLAGS = the
  oracle's letters (i m u U, '-' none): give the SAME options you give pcrec. Example:
  `kit/mdrv.sh subjectpe $D/x '(?<!ab)c+' - abc 6 -- --features all --engine=dfa`.
  UTF-8: ALPHABET enumerates BYTES, so under `-e utf8` (OFLAGS `u`) a multibyte letter yields invalid subjects that
  libpcre2 answers `error-N`: use a SUBJFILE of valid subjects for UTF rows.
- `pp.sh TREE OUTDIR 'PAT' ALPHABET MAXLEN B [-- flags]`: the POISONED-PREFIX driver (r173b's): every subject/start,
  bytes below `search_from - B - 1` ASan-poisoned; prints rc, the first ASan line and the last cell. Checked: CLEAN on
  `(?<=ab)c+` at B=2, red at B=0.
- `poprun.sh TREE auto|dfa OUTDIR [ID-REGEX]`: runs the r172 population rows (below) through mdrv on TREE
  (empty-field-safe; hex subject files converted). Summary `OUTDIR/summary.tsv`: id rc cells diff pattern.
- `drv.sh` / `oracle2` (single subject), `facts.sh TREE 'PAT'` (--emit-facts prints to stdout, takes no -o),
  `pc.sh TREE` (the tree's product_check), `sweep.sh` (BASE-vs-SUBJECT emitted-C sweep over a population).
- Suites (1 run each, TMPDIR must be your lens dir): `prodemit.sh TREE` (TREE's tests/lookaround/run_product_emit.sh
  on its harness; verdict line "checks failed: N", N > 0 = red), `endmark.sh TREE`, `core.sh TREE`.
- The anchor-quoting check: `bash -c 'cd /home/pcrec/projects/pcrec/worktrees/crit-u2e2b5 && python3 -I
  scripts/m6read_check_sab_anchors.py'`. A row's REACH can be run by hand with `TREE=<tree root>` in a scratch dir.

## Populations (they exist; read-only)

- `kit/population_look.q.tsv` (1,650) and `kit/population_unique.q.tsv` (6,554): quoted-escape patterns
  (`--pattern-esc`). The COORDINATOR runs the DEFAULT emitted-C identity sweep BASE vs SUBJECT over both plus gate
  item 2's crafted rev-end pairs and the heavy-row compile cost itself: do NOT repeat them (spot-check with `pair.sh`).
- `population/r172/` (read-only): `pop*.tsv` (159 rows; columns: id, pattern (raw), alphabet, maxlen, oracle flags,
  pcrec flags, extra subjects) and `subj/<id>` (HEX subject lists, one per line). The lane's 3,360 -> 0 claim is over
  this set. The COORDINATOR runs it under the levers (auto and --engine=dfa, BASE and SUBJECT): do not repeat the
  whole set; your job is cells BEYOND it.
- The subject's own file: `tests/lookaround/product_edge.rxt` (9 blocks, 128 cases) in the review tree.

## Output format (binding)

- Your findings file `/var/tmp/pcrec-pcrec/scratch/crit-u2e2b5/<lens>.md` is PRE-CREATED with `## Findings`,
  `## PROBED-AND-HELD`, `## End`. APPEND to it (Edit inserting under the right heading, or a careful shell append) one
  item at a time, the moment you have it: one append per finding. NEVER overwrite it with a whole-file Write (the
  harness refuses it and the file stays empty). If a harness rule refuses your edit, SendMessage your findings to the
  coordinator (`crit-u2e2b5`) at once, marked relayed.
- Each finding: id `<LENS>-n`; CONFIRMED (repro: input, exact command, observed vs expected) or SUSPECTED (what would
  confirm it); severity (answer / speed / size / maintenance / doc / design); effort; blast radius; file:line or §. A
  finding against a ruled D-row or manager ruling cites it and argues, or drops. Findings go under `## Findings`,
  ABOVE `## PROBED-AND-HELD`. A finding of the form "a plant would stay green, add a row" needs its plant built: you
  cannot build, so name it SUSPECTED with the exact edit and witness, and the coordinator builds and runs it.
- PROBED-AND-HELD: what held, WITH case counts; state the MINIMUM and MAXIMUM witness/subject length your pool reached.
- Last, under `## End`, write the line `CRITIC COMPLETE`.
- Then run `/home/pcrec/projects/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-pcrec/scratch/crit-u2e2b5 --deliver
  /var/tmp/pcrec-pcrec/scratch/crit-u2e2b5/<lens>_deliver.txt <lens>` and end only when it prints
  `lanecheck: DONE rc=0` (`DONE rc=1` = a failure: fix and re-run).
- Final reply at most 150 words. A nested agent's final reply often fails to arrive: EXPECTED, no escalation; the
  `CRITIC COMPLETE` line in your file is the delivery.
