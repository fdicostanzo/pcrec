# COMMON brief: closure check r174b, topic u2e2b5c (CODE mode, ONE critic)

Read this whole file first, then your lens prompt. You are a READ-ONLY critic. This is a CLOSURE CHECK: per item below,
is the r174 ruling met with a REAL net? Report CLOSED / OPEN per item with evidence. New findings only if they BLOCK.

## Scope mandate (binding)

- You may touch ONLY: the pcrec repository /home/pcrec/projects/pcrec (READ ONLY) and your own scratch dir
  `/var/tmp/pcrec-pcrec/scratch/crit-u2e2b5c/<lens>/` (write ONLY there, plus your pre-created findings file
  `/var/tmp/pcrec-pcrec/scratch/crit-u2e2b5c/<lens>.md`). Never /tmp: `export TMPDIR=/var/tmp/pcrec-pcrec/scratch/crit-u2e2b5c/<lens>/tmp`
  and `mkdir -p` it first. No other directory, no home-directory or system config, no other repo (pcrec-bench included).
- Never edit, commit, branch, stash or check out anything in the repo or in any worktree. Never run `make` (any
  target) and never run a whole suite (`make test`, mech, a battery). Probe with the prebuilt binaries below. The suite
  runners you may run are the kit's `core.sh`, `prodemit.sh` and `endmark.sh` wrappers (each ONE test script) and
  `pc.sh` (product_check).
- EVERYTHING you run is under `nice -n 19` (the kit's wrappers already are). Any pcrec compile of a GENERATED or
  growth family runs under `/home/pcrec/projects/pcrec/scripts/watchdog -s 120 -m 4g -S <lens> -- ...` (the kit's
  `cc.sh`/`mdrv.sh`/`mx.sh`/`pp.sh` already do); never detach (`setsid`, `&`, `nohup`, daemons).
- Kill only your own processes, by PID, with `/home/pcrec/projects/pcrec/scripts/safekill PID`. Never `pkill -f`.
- Markers you add to emitted C use `_exit(N)` (after `#include <unistd.h>`), NEVER `__builtin_trap`/`abort`.
- Pass patterns in SINGLE quotes or via a file; before citing an emitted file, check its `Pattern:` header.
- Never `cd` in a compound command (a hook blocks it); use absolute paths (a `(cd X && ...)` subshell is fine).
- The box is shared: a queued mech run may be going. A speed claim needs `taskset -c 7 perf stat -e instructions:u -r 5`.
- Budget: about 1,500 compiles (`mdrv.sh`/`mx.sh`/`pp.sh`/`cc.sh` call = 1, `pair.sh` = 2) + at most 14 suite-wrapper
  runs (`prodemit.sh`/`core.sh`/`endmark.sh`) + at most 10 `pc.sh` runs.

## Subject (frozen)

- SUBJECT: branch `lane/u2e2b5fix` = `8b89930ea0a5348cded88bac424216f89abd29da` (6 commits).
- BASE: `ed307c247288da00ce12f0c54f3a6d78514a8881` (`lane/u2e2b5`, the tree review r174 reviewed).
- Diff: `git -C /home/pcrec/projects/pcrec diff ed307c247 8b89930ea -- . ':!docs/dev/lanes/u2e2b5fix_*'`
  Subject lines: `git -C /home/pcrec/projects/pcrec log --format='%h %s' ed307c247..8b89930ea` (subject lines only).
- The rulings it executes: `git -C /home/pcrec/projects/pcrec show 19a63bb18:docs/dev/reviews/2026-12-05-r174-u2e2b5.md`
  (its Findings section and "Manager rulings" 2 and 3). Ruling 2, verbatim: "FIX-NOW as proposed (lane u2e2b5fix):
  CHECKS-2 (from plant VNB, an exact-size heap copy net), CHECKS-3 (from VIDX), GENERAL-1, GENERAL-2, CHECKS-1, CHECKS-4,
  CHECKS-5, GENERAL-3, STRUCTURE-3, GENERAL-6. Each new net drilled red on its plant, green unplanted." Ruling 3:
  "STRUCTURE-1: FIX-NOW as its own byte-identical remodel commit (three hand copies of one per-state table loop is the
  unification trigger: the forest-for-trees rule). STRUCTURE-2 (fold the edge table where it equals the accept table)
  is PLAN, its trigger before (f), and it builds on STRUCTURE-1's one loop." r174's critic texts:
  `docs/dev/reviews/2026-12-05-r174-u2e2b5/` on main (INPUTS).
- STAGED WRONGNESS: none accepted. Any lever cell differing from libpcre2 10.46, any default artifact byte move, is in scope.
- Rulings record frozen at main `19a63bb18` (decisions.md `111992e5a`, plan.md `ef9493a3a`): read with `git show`.
- The owner's directions, VERBATIM (decisions.md:7592/7594 at `19a63bb18`, already verified word for word by r174's
  structure lens; cite, do not re-verify): "I'd rather not have custom gotos everywhere"; "If you're putting another
  setjmp path be sure the memory management is solid."
- House rules: `docs/dev/guide/` (coding.md, style.md), `src/gen/CLAUDE.md`, docs/dev/learnings.md section 3 (checks).

## DENYLIST (do not open, grep, diff or list these)

- `docs/dev/lanes/u2e2b5fix_*` and `docs/dev/lanes/u2e2b5_*` (the lanes' reports: derive everything yourself). In git
  commands exclude with `':!docs/dev/lanes/u2e2b5*'`; plain grep `--exclude='u2e2b5*_*'`. Deleted from every tree copy.
- Scratch dirs `/var/tmp/pcrec-pcrec/scratch/u2e2b5fix/` and `/var/tmp/pcrec-pcrec/scratch/u2e2b5/`, every scratch dir
  except this round's (r174's dir `crit-u2e2b5/` included: its kit and plants are copied here); this round's `.coord/`.
- `git log` message BODIES beyond subject lines, job logs, the box queue, other worktrees
  (`/home/pcrec/projects/pcrec/worktrees/*` except `crit-u2e2b5c`).
- Your `<lens>_deliver.txt` is an INPUT: never write it.

## Trees and binaries (prebuilt; never rebuild)

- SUBJECT review tree: `/home/pcrec/projects/pcrec/worktrees/crit-u2e2b5c`. BASE (= r174's reviewed tree):
  `/var/tmp/pcrec-pcrec/scratch/crit-u2e2b5c/base` (clean git-archive build of ed307c247).
- PLANTS `/var/tmp/pcrec-pcrec/scratch/crit-u2e2b5c/plants/<ID>/tree` (git-initialised SUBJECT archive + exactly the
  row's SAB edits at exact SAB_COUNT; `git -C <tree> diff` shows the edit; `plants/<ID>/plant.log` ends `<ID> rc=0`
  when ready; compiler, harness, libpcrec.a, product_check): `S4230`, `S4231`, `S4232` (new rows), `S4172` (re-anchored),
  `S4194` (gains the `core` arm), `S4191`, `S4192` (header-only edits), and coordinator `VOLDDRV` = S4230's edit PLUS the
  RESOLVE driver in run_product_emit.sh reverted to pass argv storage (r174's driver), the proof-by-contrast plant for
  the exact-size heap copy (`plants/defs/VOLDDRV.sh`). r174's own plant defs (VNB, VIDX, VSRC, VREV, SANE) are in
  `plants/defs/` for comparison (written against BASE).
- The levers: the product emitter runs only under `pcrec-harness --harness=product --harness=product-emit`;
  `--engine=dfa` forces the DFA. Lookarounds need `--features all`.

## The run kit: `/var/tmp/pcrec-pcrec/scratch/crit-u2e2b5c/kit/` (r174's kit, repointed; read each header)

- Tree names: `base`, `subject`, `plant:<ID>`; `basepe` / `subjectpe` = that tree's harness WITH both levers. A plant's
  harness with levers: `kit/pe.sh plant:<ID> ...` or `HARN=1 kit/cc.sh plant:<ID> OUT 'PAT' --harness=product --harness=product-emit ...`.
- `cc.sh TREE OUTDIR 'PAT' [flags]` -> OUTDIR/rx.c (same basename everywhere). `pair.sh OUTDIR 'PAT' [flags]` base vs
  subject IDENTICAL/DIFFER (default CLI; add `--features all`).
- `mdrv.sh TREE OUTDIR 'PAT' OFLAGS ALPHABET MAXLEN [SUBJFILE] [-- pcrec flags]`: one compile + the multi-subject driver
  with an IN-PROCESS libpcre2-8 10.46 oracle (`_search` from every start, `_match` at every start, find-all from 0).
  `LIMIT=100000000` prints every mismatch; last line `SUMMARY cells=.. diff=..`. `mx.sh` = the same with an EXACT-SIZE
  malloc'd subject, always ASan+UBSan (use it for reads below/above the subject). OFLAGS = oracle letters (i m u U, '-').
  Example: `kit/mdrv.sh subjectpe $D/x '(?<!ab)c+' - abc 6 -- --features all --engine=dfa`.
- `pp.sh` poisoned-prefix driver; `facts.sh TREE 'PAT'`; `pc.sh TREE [PAT ALPHA]` (the tree's product_check; no args =
  whole case list); `sweep.sh` (emitted-C sweep A vs B).
- Suites (1 run each, TMPDIR = your lens dir): `prodemit.sh TREE` (verdict line "checks failed: N"), `core.sh TREE`
  (product_check's pins live in tests/core/run_core_tests.sh), `endmark.sh TREE`.
- Anchor check: `bash -c 'cd /home/pcrec/projects/pcrec/worktrees/crit-u2e2b5c && python3 -I scripts/m6read_check_sab_anchors.py'`.
  A row's SAB_REACH runs by hand with `TREE=<tree root>` in a scratch dir.

## What the COORDINATOR runs (do NOT repeat; spot-check at most)

- DEFAULT emitted-C identity BASE vs SUBJECT over `kit/population_look.q.tsv` (1,650) + `kit/population_unique.q.tsv`
  (6,554); LEVER emitted-C identity (basepe vs subjectpe) over the look population: auto, `--engine=dfa`, and
  `--engine=dfa -fno-premul-table`.
- The r172 population (`population/r172/`) under the levers (auto, dfa) vs libpcre2 on SUBJECT.
- ASan+UBSan (`mx.sh`) over lever compiles of the witnesses (product_edge.rxt / product_resolve.rxt patterns + the new
  RESOLVE cells).
  You may cite these as "coordinator's job" without a result; the coordinator merges them.

## Output format (binding)

- Your findings file `/var/tmp/pcrec-pcrec/scratch/crit-u2e2b5c/<lens>.md` is PRE-CREATED with `## Items`,
  `## Findings`, `## PROBED-AND-HELD`, `## End`. APPEND (Edit inserting under the right heading, or a careful shell
  append) one item at a time, the moment you have it. NEVER overwrite it with a whole-file Write. If a harness rule
  refuses your edit, SendMessage your findings to the coordinator (`crit-u2e2b5c`) at once, marked relayed.
- `## Items`: one line per closure item, `<ITEM>: CLOSED | OPEN` + the evidence (command, observed).
- `## Findings` (blocking only): id `CLOSURE-n`; CONFIRMED (repro: input, exact command, observed vs expected) or
  SUSPECTED (what would confirm it; a "a plant would stay green" claim names the exact edit and witness, and the
  coordinator builds it); severity; effort; file:line. A finding against a ruling cites it and argues, or drops.
- PROBED-AND-HELD: what held, with case counts; minimum and maximum subject length your pool reached.
- Last, under `## End`, the line `CRITIC COMPLETE`. Then run `/home/pcrec/projects/pcrec/scripts/lanecheck --dir
  /var/tmp/pcrec-pcrec/scratch/crit-u2e2b5c --deliver /var/tmp/pcrec-pcrec/scratch/crit-u2e2b5c/<lens>_deliver.txt <lens>`
  and end only on `lanecheck: DONE rc=0` (`DONE rc=1` = a failure: fix and re-run).
- Final reply at most 150 words. A nested agent's final reply often fails to arrive: EXPECTED; the `CRITIC COMPLETE`
  line in your file is the delivery.
