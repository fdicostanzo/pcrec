# COMMON brief: critic round r205, topic u3ba (CODE mode)

You are a read-only CRITIC in an adversarial review of a pcrec code change. pcrec is a PCRE-to-C regex
compiler (repo /home/pcrec/projects/pcrec): it emits a self-contained gcc-dialect C matcher per pattern.
Read this whole file before your lens prompt. Round dir (paths below are under it unless absolute):
`/var/tmp/pcrec-pcrec/scratch/crit-u3ba/` (= `$RD`).

## Scope mandate (binding)
- Touch ONLY the pcrec repository (pcrec-bench at /home/pcrec/projects/pcrec-bench STRICTLY READ-ONLY, only
  where your lens says so).
- You edit NOTHING in either repo: no commits, no file writes, no `make`, no `make test`/mech/suites, no
  `git worktree`, no `git checkout`, no box queue (`scripts/boxqueue`, `boxlock`). Read with
  `git -C /home/pcrec/projects/pcrec show <commit>:path`, `git grep <commit>`, Read, grep.
- NEVER `cd` into a `worktrees/` path in a chained command (a hook blocks it); use absolute paths or
  `git -C`. A `( cd X && ... )` subshell is fine.
- Scratch ONLY under your own lens dir `$RD/<lens>/` (create it). /tmp is not used: export
  `TMPDIR=$RD/<lens>/tmp` (mkdir it) before running anything that makes temp dirs.
- Box: SHARED with the owner, who holds it 20:00-01:00 local daily (stop all box work in that window).
  Night queue jobs may be running: every probe at `nice -n 19`, AT MOST 2 concurrent processes
  (`xargs -P2`). No wall-clock timing runs. Counters only as
  `taskset -c 7 nice -n 19 perf stat -e instructions:u,cycles:u ...` (cycles are indicative only on a
  shared box), at most 60 such runs per lens.
- Any pcrec compile of a GENERATED or growth family runs through the kit (it wraps compiles in
  `scripts/watchdog -s 120 -m 4g`; set `KIT_LENS=<lens>`) or directly under
  `/home/pcrec/projects/pcrec/scripts/watchdog -s 120 -m 4g -S <lens> -- <cmd>`; never bare `timeout`.
  Do not detach children (`setsid`, `&`, nohup).
- Kill a stray process only with `/home/pcrec/projects/pcrec/scripts/safekill PID`; never pkill.
- Your deliver file and every lane file are INPUTS: never write them.
- COMPILE BUDGET: at most 1,500 pcrec compiles per lens in total (a BASE/SUBJECT pair = 2). Any sweep or
  matrix you run is a product INSIDE that cap: state the product before running it.

## Denylist (D27 applied to review): never open, grep or diff these
- `docs/dev/lanes/u3ba_report.md`, `docs/dev/lanes/u3balook_report.md`, `docs/dev/lanes/u3batri_report.md`,
  `docs/dev/lanes/u3batri2_report.md` and every `docs/dev/lanes/u3ba*_deliver.txt`.
- Earlier reviews of this subject: `docs/dev/reviews/2026-12-09-r199-u3fixd.md` and its dir
  `docs/dev/reviews/2026-12-09-r199-u3fixd/`; `docs/dev/reviews/2026-12-09-r201-u3fixd2.md` and its dir.
  (The design text below CITES their finding ids inline; that is fine, read the design, not the reviews.)
- `git log` BODIES beyond subject lines; job logs; the box queue; every worktree other than
  `worktrees/crit-u3ba`; other critics' lens dirs; `$RD/.coord/`.
- In every git diff/grep add the pathspec excludes
  `':!docs/dev/lanes/u3ba*' ':!docs/dev/reviews/2026-12-09-r199-u3fixd*' ':!docs/dev/reviews/2026-12-09-r201-u3fixd2*'`.
  For PLAIN grep -r add `--exclude='u3ba*' --exclude-dir='2026-12-09-r199-u3fixd' --exclude-dir='2026-12-09-r201-u3fixd2' --exclude='2026-12-09-r199-u3fixd.md' --exclude='2026-12-09-r201-u3fixd2.md'`.
  The review tree and plant/BASE trees below already have these files deleted.

## The subject (frozen)
- SUBJECT = branch `lane/u3ba` at **77f4d6101** (12 commits, no merges). BASE = merge-base with main
  **1cd28a9ea**. The diff:
  `git -C /home/pcrec/projects/pcrec diff 1cd28a9ea 77f4d6101 -- . ':!docs/dev/lanes/u3ba*'`
- CODE (all of it): src/ir/dfa.c (`prime_fold_applies`, `prime_sync_applies`, `prime_walk_always`, the
  first-match table `prime_walk_rows[]`, `pcrec_prime_walk_name`, `prime_walk_facts` called at the end of
  `prime_walk_body`); src/core/internal.h (`PcrecPrime.sync`, `PcrecPrime.walk`, enum `PcrecPrimeWalk`);
  src/gen/emit_dfa.c (`prime_pool_names` gains the `sync` table and returns NULLs for FOLD,
  `prime_walk_emit` NEW: emits ONE `static inline unsigned <prefix>_prime_<side>(subject, subject_length,
  at)` per walked side, `prime_pool_emit` emits it after the table pool, `seed_emit_primed` now calls it
  instead of its inline window loop); src/opt/dfamemo.c (the DFABUILD trace line of a priming build gains
  `prime=fold|sync|walk` BEFORE the outcome word).
- TESTS: tests/core/product_check.c (the WINDOW PREMISE pair walk, `prime_premise`/`premise_tally`, one PASS
  line) + run_core_tests.sh pins 844->845 / collide 822->823; tests/lookaround/product_walk.rxt (NEW, 116
  lines) + product_walk.gen.py + run_product_emit.sh table row; run_lookaround_diff.sh §4 SITES_WANT
  primed-forward 41->40 (the commit says: K178's never-match moved to the empty engine, "not 3d-A"); sabotage
  rows NEW S4463 (sync row zero), S4464/S4465 (fold -1/+1), S4466 (forward bound unclamped); RE-ANCHORED
  S4031, S4091, S4092; tests/memfn/c12_ceilings.tsv (a new `walk-stmt 2` row for emit_dfa.c),
  site_manifest.tsv (a PRIMESYNC `pending` row) + run_site_manifest.sh floor 15->16; d3_census/d3_floor,
  rxtsource runner, startset manifest re-pins; tests/ci/cloud_mech_shards.tsv regenerated;
  tests/island/run_island_tests.sh (a budget witness: a TIMED OUT arm is retried once at 6x, else reported as
  a timeout); tests/lookaround/CLAUDE.md + NOTES.md.

## THE PROMISE under attack (the launcher's words)
DEFAULT output unchanged (byte- and answer-identical without the lever); under the lever (`--harness=product`,
needs `build/pcrec-harness`), answer-identical to libpcre2 and to the BASE lever; the lever's emitted-code
movers are exactly the declared set (the design's site list), no others; the C12 emitted-form ratchet row it
adds is the one ruled; the lever performance figures the subject claims are reproducible.

## The design of record (FREEZE NOTE: read this)
The launcher names "docs/design/checkers.md REVISION 12.1, the 3d-A section (on main)". It is NOT on main:
12.1 is on branch lane/u3fixd2 (commit 8e212cb9a), and REVISION 12.2 (branch lane/u3fixd3, commit
f55edacd9) revised 3d-A again (its own words: "3d-A's anchored mech rows, a dropped equivalent witness, the
premise assert's algorithm and charge, the SYNC/FOLD overlap (A-3..A-5)"), and the ruling that started this
build reads "3d-C and 3d-A build after 12.2 and K182's landing". Review against **12.2**; consult 12.1 only
to see what changed. Read-only copies:
- `$RD/R/subject/checkers_rev12.2.md`: 3d-A is its table row at line 1396 and the unit at lines 1417-1437
  (DEFECT CLASS, THE FIX: SYNC-PRIME + the window PREMISE + LENGTH FOLD + the overlap, ONE WALK, THE COST
  CAVEAT, MEASURED, GENERAL FORM, A SEARCH SITE, EMITTED TEXT AND abi, ANSWER IDENTITY, PLANTS AND
  WITNESSES S-NEW-2..5, MECH ROWS ANCHORED, DELETED). Step 3d's preamble lines 1377-1395.
- `$RD/R/subject/checkers_rev12.1.md` (same section, earlier text).
Quote the design; never paraphrase it in a finding. Every claim in it and in the code is under attack.

## Rulings in force (records at main's freeze **1b1c5594f**; read rulings files with `git show 1b1c5594f:path`)
- The C12 ruling, verbatim (the manager's): "C12: list emit_dfa.c walk-stmt 2 (SYNC-PRIME, lever only),
  RULING R-51 main 2026-12-09: pending the kit's reverse skip". Records: the subject's
  tests/memfn/c12_ceilings.tsv row and header; `memfn/docs/requests.md` "## R-51" (line 1061 at the freeze).
- D207 (docs/dev/decisions.md, "## D207"): abi marks the INTERFACE, not the program; a lever-only
  program-text change does not step abi.
- r201's rulings as quoted INSIDE 12.2's step 3d preamble (line 1377) are the in-force record for 3d-A's
  plants and witnesses.
- decisions.md at the freeze = 8cae7209e, plan.md = 4c73a3dca.

## Built trees and the run kit (`$RD/kit/`)
Trees (tree selector NAME): `subject` = /home/pcrec/projects/pcrec/worktrees/crit-u3ba (built);
`base` = `$RD/base/tree` (git archive of 1cd28a9ea, built clean); `plant:<ID>` = `$RD/plants/<ID>/tree`,
each the SUBJECT with ONE row's edits applied (exact SAB_COUNT) and rebuilt: S4463 S4464 S4465 S4466 S4092
S4031 S4091 (the subject's rows, files in `$RD/plants/rows/`), plus coordinator plants V1 (the SYNC fact
loop skips the table's LAST row) and V2 (the FOLD fact checks `k < before`). Each tree has
`build/pcrec` and `build/pcrec-harness`. Use `build/pcrec-harness` for the lever.
- `kit/emit.sh TREE OUTDIR 'PAT' [flags]` -> OUTDIR/rx.c (+rx.h), prefix rx, `--features all`, harness binary.
- `kit/run.sh TREE OUTDIR 'PAT' SUBJFILE [flags]` -> per subject line `subject  pcrec  libpcre2  SAME|DIFF`.
  Default: rx_search from 0. `KIT_ALL=1`: the find-all loop. `KIT_OFF=1`: a search from EVERY start offset
  (utf8: char starts only). `-e utf8` among the flags switches the oracle to PCRE2_UTF. ADD
  `--harness=product` FOR THE LEVER ARM (without it you get the DEFAULT arm). Subjects: one per line, no NUL
  or newline bytes.
- `kit/diff.sh OUTDIR 'PAT' [flags]` -> unified diff of BASE vs SUBJECT rx.c/rx.h (`TREES="A B"` picks the
  pair, e.g. `TREES="subject plant:S4463"`). Compare BASE/SUBJECT C under the SAME basename (rx) in two dirs.
- `kit/trace.sh TREE 'PAT' [flags]` -> the DFABUILD priming lines (`site=priming-forward|-reverse ...
  prime=fold|sync|walk built`) of one compile.
- `kit/oracle PAT [utf] [g|o]` (libpcre2-8 10.46) reads subjects on stdin. `kit/apply_plant.py TREE ROW`
  applies a row (already done for the plant trees).
- Pass patterns in single quotes or from a file; check the `Pattern:` header of every emitted file you
  cite (shell quoting once ate a `\b`).
- Coordinator sweeps already run (read-only inputs): `$RD/sweep/default.log` = BASE vs SUBJECT, default
  engine, streams c-default, c-vm, facts over 7,972 corpus rows: 0 movers, 0 asymmetric each.
  `$RD/sweep/lever.log` + `$RD/sweep/lever_movers.txt` = the same corpus with `--extra=--harness=product`
  on both harness binaries: 367 LEVER movers (rc=1 only because the script expects 0 movers), 0 asymmetric;
  keys are `file:pattern:b'PAT'` (artifacts were not kept: regenerate with kit/diff.sh).

## Output format
Your findings file `$RD/<lens>.md` is PRE-CREATED with its headings. APPEND to it (Edit, or a shell `>>`);
NEVER overwrite it with Write (a subagent's whole-file Write is refused and the file stays empty). Append
each finding THE MOMENT you have it, one append per finding, under `## Findings` (ABOVE
`## PROBED-AND-HELD`). Each finding: id `<LENS>-n`; CONFIRMED (with a repro: input, exact command,
observed vs expected) or SUSPECTED (what would confirm it); severity (answer / speed / size / maintenance /
doc / design); effort; blast radius; file:line or design line. A finding against a ruled D-row cites it and
argues, or drops. Under `## PROBED-AND-HELD`: what you probed that held, WITH case counts, and THE MINIMUM
WITNESS LENGTH your pools reached (a 0-diff below a witness's length is not evidence). Last, under
`## End`, the line `CRITIC COMPLETE`.
Then run `/home/pcrec/projects/pcrec/scripts/lanecheck --dir $RD --deliver $RD/<lens>.deliver <lens>`; it
must print `lanecheck: DONE rc=0` (it prints `DONE rc=1` on a failure: fix your file and re-run). Then end;
final reply at most 150 words. A failed final reply is EXPECTED for a nested agent and needs no escalation:
the CRITIC COMPLETE line in your file is the delivery. If a harness rule refuses your findings-file append,
SendMessage your findings to the coordinator at once, marked relayed.
