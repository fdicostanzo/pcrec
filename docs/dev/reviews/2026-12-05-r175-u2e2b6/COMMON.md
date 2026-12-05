# COMMON brief: critic round r175, topic u2e2b6 (CODE mode, four critics)

Read this whole file first, then your lens prompt. You are a READ-ONLY critic. Your prompt gives you ONE question
(at most two sub-parts); stay inside it.

## Scope mandate (binding)

- You may touch ONLY: the pcrec repository /home/pcrec/projects/pcrec (READ ONLY) and your own scratch dir
  `/var/tmp/pcrec-pcrec/scratch/crit-u2e2b6/<lens>/` (write ONLY there, plus your pre-created findings file
  `/var/tmp/pcrec-pcrec/scratch/crit-u2e2b6/<lens>.md`). Never /tmp: `export TMPDIR=/var/tmp/pcrec-pcrec/scratch/crit-u2e2b6/<lens>/tmp`
  and `mkdir -p` it first. No other directory, no home-directory or system config, no other repo (pcrec-bench included).
- Never edit, commit, branch, stash or check out anything in the repo or in any worktree. Never run `make` (any
  target) and never run a whole suite (`make test`, mech, a battery, `run_lookaround_diff.sh`). Probe with the prebuilt
  binaries below. The suite runners you may run are the kit's `core.sh`, `prodemit.sh` and `endmark.sh` wrappers (each
  ONE test script) and `pc.sh` (product_check).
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
- Budgets (compiles; a `mdrv.sh`/`mx.sh`/`pp.sh`/`cc.sh`/`drv.sh`/`pe.sh` call = 1, a `pair.sh` = 2, a `poprun.sh`
  row = 1). ROUND TOTAL about 5,300 = answers 2,500 + checks 1,200 (+ at most 26 suite-wrapper runs) + structure 900
  (+ at most 30 `perf stat` calls) + general 700 (+ at most 6 suite-wrapper runs). Stay inside your own line; a sweep
  you plan states its product (patterns x flag sets x trees) against your line before you start it.

## Subject (frozen)

- SUBJECT: branch `lane/u2e2b6` = `56f0cfb825c2db0d2fcfa9b0ec9d78634b772758` (10 commits).
- BASE: `a98c2cb8c6dd817f0e2bad9f6e6dccf7f5206c2c` (`lane/u2e2b5pin`, the lane's parent: main + U2e-2 (a) PRIME,
  (c) accept VALUE, (b) RESOLVE, (d) EDGE + their fixes + corpus re-pins; reviewed through r174b).
- Diff to read: `git -C /home/pcrec/projects/pcrec diff a98c2cb8c 56f0cfb82 -- . ':!docs/dev/lanes/u2e2b6_*'`
  (src: compile.c comment, harness_levers.def, internal.h, emit_dfa.c (edge fold + table comments), dfa.c (rev-end row),
  select_engine.c (`product-unemitted` deleted), ctxnode.c comment; docs/design/checkers.md, docs/spec/tuning.md;
  tests/core/*, tests/lookaround/* incl. the NEW product_state_count.tsv and run_product_emit.sh's new sections;
  NEW sabotage rows S4250-S4259; re-aimed/re-anchored S3896, S3992, S3994 (renamed), S3997, S3999; S3889 RETIRED; ~30
  rows' REACH lines lose `--harness=product-emit`). Commit SUBJECT lines only:
  `git -C /home/pcrec/projects/pcrec log --format='%h %s' a98c2cb8c..56f0cfb82`.
- What it claims to be: the LAST unit of U2e-2 (docs/design/checkers.md section "U2e-2: the emitter (REVISION 7 ...)",
  line ~795 on; read the subject's own AS BUILT paragraphs there: lines ~984-990 (d)+STRUCTURE-2, ~1016 (f), ~1026
  (g)/GENERAL-4, ~1052 (i), ~1058 (j); the gate list "The gate a build lane must pass" ~1067):
  (1) closure r174b's carried docs (CLOSURE-1/2/3: edge header count, S4230's actual red cells, twin/edge table block
      comments, lever-only text under -fcomments);
  (2) r174 GENERAL-4: rev-end's decline set (src/ir/dfa.c, the `PCREC_DSITE_REV_END` row) is `primed` ALONE (the
      `resolves` member deleted as redundant after (d)); S3889 retired; with rev-end now taken by lookbehind products,
      removing `revend_build_one`'s erasure conjunct ALONE (src/core/compile.c `if (nfa->erased & ~accepted) return
      false;`) makes a lever compile hit an EXISTING internal error (`prime_pool_emit`'s role check, a `pcrec_ctx_fail`
      longjmp): new row S4250;
  (3) r174 STRUCTURE-2: `fold_edge` / `DfaForm.edge_is_acc`: the EDGE table is not emitted (and the floor-0 edge record
      emits nothing) where every state's edge cell equals its scalar accept cell; lever-only; S4251/S4252;
  (4) item (f): the `analyses[]` row `product-unemitted` DELETED, the second lever `product-emit` REMOVED (lever table
      row + `PcrecHarnessOptions` field), the `product` row's mask (src/parse/ctxnode.c) is the engine slot's one home,
      every reader re-spelled (41 files), docs/spec/tuning.md §2.32 rewritten;
  (5) item (i): one deletion plant per `PcrecDeclineSite` (S4253-S4258) + run_product_emit.sh's DECLINE cells; the
      subject claims `landing` and `cover-entry` have NO witness (deleting either moved no artifact over 18 product
      patterns x {auto, --engine=dfa}), and `landmark` is a COST decline (S4000 its structural net);
  (6) item (j): the first ACCEPT-UNIFORM witness `abcd\b|ab(?=cd)` in tests/core/product_check.c, the NOTE now a `> 0`
      pin; its revert plant S4259 is red ONLY on product_check's per-state compare (no answer-level red).
  Gate 4 (the 51-row state count, product_state_count.tsv + a run_product_emit.sh section) and gate 5 (the r161 family's
  reps 1/2/5 are DFA artifacts, rep 10 refused to the VM) are claimed met.
- STAGED WRONGNESS: none is accepted. ANY lever (`--harness=product`) cell that differs from libpcre2 10.46 is in scope
  (say whether BASE, under BASE's two levers, answers it right too), and ANY default (no lever) artifact byte move is in
  scope.

## Rulings and owner directions (frozen)

- main at the freeze: `87d8eeb66`; decisions.md last moved `111992e5a`; plan.md `87d8eeb66`. Read rulings with
  `git -C /home/pcrec/projects/pcrec show 87d8eeb66:<path>`, never the live tree.
- Rulings this subject executes: `docs/dev/reviews/2026-12-05-r174-u2e2b5.md` section "Manager rulings" (GENERAL-4,
  STRUCTURE-2 and the items carried to (e)/(f)/(i)/(j)) and `docs/dev/reviews/2026-12-05-closure_r174b.md` (CLOSURE-1/2/3).
  Reviews r168-r174b and the u2e2b1..u2e2b5pin lane reports (docs/dev/lanes/u2e2b1*..u2e2b5pin*) are INPUTS.
- The owner's directions, VERBATIM (recorded in decisions.md D109's addenda, lines 7592/7594 at `87d8eeb66`; the
  STRUCTURE lens alone checks the quotes against that record, the others cite them): "I'd rather not have custom gotos
  everywhere"; "If you're putting another setjmp path be sure the memory management is solid."
- House rules: `docs/dev/guide/` (coding.md, style.md, architecture.md), `src/gen/CLAUDE.md`, `src/ir/CLAUDE.md`,
  `src/opt/CLAUDE.md`, docs/dev/learnings.md section 3 (checks).

## DENYLIST (do not open, grep, diff or list these)

- `docs/dev/lanes/u2e2b6_*` (the lane's own report: derive everything yourself). In git commands exclude it with
  `':!docs/dev/lanes/u2e2b6_*'`; in plain grep use `--exclude='u2e2b6_*'`. It is deleted from the review tree, BASE and
  plant copies; `git show 56f0cfb82:docs/dev/lanes/...` would still print it: don't.
- Scratch dir `/var/tmp/pcrec-pcrec/scratch/u2e2b6/` (the lane's) and every other scratch dir except this round's;
  this round's `.coord/`; other critics' lens dirs and findings files.
- `git log` message BODIES beyond subject lines, job logs (the box queue's jobs 420-427 above all), the box queue,
  other worktrees (`/home/pcrec/projects/pcrec/worktrees/*` except `crit-u2e2b6`).
- Your `<lens>_deliver.txt` is an INPUT: never write it.

## Trees and binaries (prebuilt; never rebuild)

- SUBJECT review tree: `/home/pcrec/projects/pcrec/worktrees/crit-u2e2b6` (build/pcrec, build/pcrec-harness,
  build/libpcrec.a, build/product_check). BASE: `/var/tmp/pcrec-pcrec/scratch/crit-u2e2b6/base` (clean git-archive build
  of a98c2cb8c, same four binaries).
- THE LEVERS DIFFER BY TREE: SUBJECT has ONE lever, `--harness=product` (`--harness=product-emit` is now an unknown
  lever there). BASE needs BOTH, `--harness=product --harness=product-emit`, to reach the same emitter; BASE with
  `--harness=product` ALONE still declines the DFA (`product-unemitted`) and answers on the VM. `--engine=dfa` forces
  the DFA (refuses rather than falls back). Without a lever every lookaround compiles as at BASE. Lookarounds need
  `--features all`.
- PLANTS (`/var/tmp/pcrec-pcrec/scratch/crit-u2e2b6/plants/<ID>/tree`, each a git-initialised SUBJECT archive + the
  edit; `plants/<ID>/plant.log` lists it; `git -C <tree> diff` shows it; compiler + harness + libpcrec.a +
  product_check). Each is assigned to ONE lens (others may RUN one as a reference tree but never judge it):
  - CHECKS lens: `S4250`..`S4259` (new rows), `S3994`, `S3896`, `S3997`, `S3999`, `S3992` (re-aimed/re-anchored), each
    exactly that row's SAB edits (exact SAB_COUNT).
  - GENERAL lens: `VLAND` (coordinator: `landing`'s decline role emptied, `CDR_NONE`, src/gen/emit_dfa.c) and `VCOVENT`
    (coordinator: `cc_entry`'s `cover-entry` reader removed, src/gen/known.c); `plants/defs/V*.sh`.
  - STRUCTURE lens: `SAN0` = SUBJECT unplanted, `build-asan/` built `-O1 -g -fsanitize=address,leak,undefined
    -fno-sanitize-recover=undefined -DPCREC_ARENA_POISON`; `SANP` = the same build with S4250's edit (the erasure
    conjunct removed alone), so `(?<=ab)c\s*$` under the lever reaches `prime_pool_emit`'s internal error (a longjmp);
    `SANE` = the same build with `dr_reads` ignoring the edge, so edge-only machines reach `emit_edge_table`'s internal
    error (`plants/defs/SAN*.sh`).
  Plants may still be building when you start: `plants/<ID>/plant.log` ends `<ID> rc=0` (or the build_plants line
  `<ID> BUILT`) when ready; poll it every 2 minutes, work on something else meanwhile.

## The run kit: `/var/tmp/pcrec-pcrec/scratch/crit-u2e2b6/kit/` (read each script's header)

- Tree names: `base`, `subject`, `plant:<ID>`; `subjectpe` = SUBJECT harness + `--harness=product`; `basepe` = BASE
  harness + `--harness=product --harness=product-emit`; `basep` = BASE harness + `--harness=product` alone (VM).
  `kit/pe.sh TREE ...` = that tree's harness with ITS lever(s) (plants: `--harness=product`; SAN plants use their
  build-asan harness, leaks reported), or `HARN=1 kit/cc.sh plant:<ID> OUT 'PAT' --harness=product ...`.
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
  UTF-8: ALPHABET enumerates BYTES, so under `-e utf8` (OFLAGS `u`) use a SUBJFILE of VALID subjects (escapes `\xHH`).
  A start inside a multibyte character answers `pcrec=error-7 pcre2=error-36` (both refuse the offset, different
  codes): a KIT ARTIFACT, never a finding; filter those lines (or compare basepe vs subjectpe DIFF lines).
- `pp.sh TREE OUTDIR 'PAT' ALPHABET MAXLEN B [-- flags]`: the POISONED-PREFIX driver: every subject/start, bytes below
  `search_from - B - 1` ASan-poisoned; prints rc, the first ASan line and the last cell. Checked: CLEAN on `(?<=ab)c+`
  at B=2, red at B=0.
- `poprun.sh TREE auto|dfa OUTDIR [ID-REGEX]`: runs the r172 population rows (below) through mdrv on TREE.
- `drv.sh` / `oracle2` (single subject), `facts.sh TREE 'PAT'` (--emit-facts prints to stdout, takes no -o),
  `pc.sh TREE` (the tree's product_check), `sweep.sh` (TREE-vs-TREE emitted-C sweep over a population).
- Suites (1 run each, TMPDIR must be your lens dir): `prodemit.sh TREE` (TREE's tests/lookaround/run_product_emit.sh
  on its harness; verdict line "checks failed: N", N > 0 = red), `endmark.sh TREE`, `core.sh TREE` (TREE's
  tests/core/run_core_tests.sh). Their LEVER spelling is the TREE's own script's.
- The anchor-quoting check: `bash -c 'cd /home/pcrec/projects/pcrec/worktrees/crit-u2e2b6 && python3 -I
  scripts/m6read_check_sab_anchors.py'`. A row's REACH can be run by hand with `TREE=<tree root>` in a scratch dir.

## Populations (they exist; read-only)

- `kit/population_look.q.tsv` (1,650) and `kit/population_unique.q.tsv` (6,554): quoted-escape patterns
  (`--pattern-esc`).
- `population/r172/` (read-only): `pop*.tsv` (159 rows; columns: id, pattern (raw), alphabet, maxlen, oracle flags,
  pcrec flags, extra subjects) and `subj/<id>` (HEX subject lists).
- The COORDINATOR runs, do NOT repeat (spot-check with `pair.sh` / one `mdrv.sh` at most): the DEFAULT emitted-C
  identity sweep BASE vs SUBJECT over look + unique + 48 crafted rows (incl. gate item 2's rev-end pairs); the heavy-row
  compile cost; the r172 population under the lever(s) (basepe vs subjectpe, auto and --engine=dfa); a basepe-vs-
  subjectpe emitted-C sweep over the look population; and the design's answer gate
  `PCREC=build/pcrec-harness LOOK_FLAGS=--harness=product bash tests/lookaround/run_lookaround_diff.sh` on SUBJECT
  (and BASE under its two levers). Your job is cells BEYOND these.
- The subject's own files: tests/lookaround/product_{prime,value,resolve,edge}.rxt, product_state_count.tsv,
  run_product_emit.sh (sections RESOLVE, EDGE_FOLDS, DECLINE, the state count), tests/core/product_check.c.

## Output format (binding)

- Your findings file `/var/tmp/pcrec-pcrec/scratch/crit-u2e2b6/<lens>.md` is PRE-CREATED with `## Findings`,
  `## PROBED-AND-HELD`, `## End`. APPEND to it (Edit inserting under the right heading, or a careful shell append) one
  item at a time, the moment you have it: one append per finding. NEVER overwrite it with a whole-file Write (the
  harness refuses it and the file stays empty). If a harness rule refuses your edit, SendMessage your findings to the
  coordinator (`crit-u2e2b6`) at once, marked relayed.
- Each finding: id `<LENS>-n`; CONFIRMED (repro: input, exact command, observed vs expected) or SUSPECTED (what would
  confirm it); severity (answer / speed / size / maintenance / doc / design); effort; blast radius; file:line or §. A
  finding against a ruled D-row or manager ruling cites it and argues, or drops. Findings go under `## Findings`,
  ABOVE `## PROBED-AND-HELD`. A finding of the form "a plant would stay green, add a row" needs its plant built: you
  cannot build, so name it SUSPECTED with the exact edit and witness (or EMULATE the edit on the emitted C and say so),
  and the coordinator builds and runs it.
- PROBED-AND-HELD: what held, WITH case counts; state the MINIMUM and MAXIMUM witness/subject length your pool reached.
- Last, under `## End`, write the line `CRITIC COMPLETE`.
- Then run `/home/pcrec/projects/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-pcrec/scratch/crit-u2e2b6 --deliver
  /var/tmp/pcrec-pcrec/scratch/crit-u2e2b6/<lens>_deliver.txt <lens>` and end only when it prints
  `lanecheck: DONE rc=0` (`DONE rc=1` = a failure: fix and re-run).
- Final reply at most 150 words. A nested agent's final reply often fails to arrive: EXPECTED, no escalation; the
  `CRITIC COMPLETE` line in your file is the delivery.
