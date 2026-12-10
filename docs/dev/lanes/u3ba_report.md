# Lane u3ba: U3 step 3d-A, one priming walk per direction (report)

Lane u3ba, opus, 2026-12-09. Branch `lane/u3ba` off main 1cd28a9ea. Design of record: `docs/design/checkers.md` REVISION 12.2 (on `lane/u3fixd3`), step 3d, unit 3d-A, with reviews r199 and r201 as ruled. Build go: Frank 2026-12-09, "Restart theory: yes all three", item (2), unit 3d-A only.

## Summary

Every primed lever artifact now has ONE priming walk per direction, emitted once at file scope as `static inline unsigned <prefix>_prime_<side>(subject, subject_length, at)` and called by every priming site (the search start, the match-here entry, the find-all retry, the reverse start). The walk takes one of three shapes, decided at compile time from two facts of the priming table:

- **fold**: the table has one byte class and its row after k bytes is k for every k up to the window. The walk is the expression `min(k, window)`, with no table read.
- **sync**: some class is synchronizing (its column of the table is one row whatever the row before). The walk scans back for the latest such byte in the window, starts from that class's row and walks forward from there (mirrored in reverse).
- **walk**: neither; today's plain window walk.

The shape is printed as `prime=fold|sync|walk` on the priming line of `PCREC_DFA_BUILD_TRACE`, which is what each plant's REACH asserts.

- Default artifacts: no byte can move, because no default artifact has a primed machine (the priming pool emits nothing on them). The default-arm `scripts/emit_sweep.py` run is queued, not yet read (see Validation).
- Answers: every check run so far agrees with libpcre2 and the VM twin (details under Validation).
- Counters on the design's cells, against u3slow's hand patches: `reach-dense` short x0.89 (u3slow x0.89), large x0.20 (x0.21); `grow-nlb-x300` short x2.63 (x2.60), large x0.52 (x0.87); `grow-lb-a300` short x1.13 (x1.10). The predicted regression `grow-lb-alnum36` short reads x1.16 (predicted x1.14).
- abi: none. The change touches lever text only (D207).

## Build

Commits on `lane/u3ba`: 974039373 (the unit), 3b3837210 (manifest row, anchor, docs), plus this report's commit.

- `src/core/internal.h`: `PcrecPrime` gains two facts, `sync` (per class: the row every row steps to, or -1) and `walk` (the shape). The new enum `PcrecPrimeWalk` and `pcrec_prime_walk_name`.
- `src/ir/dfa.c`: `prime_walk_facts` writes both facts at the end of `prime_walk_body`. The shape is a first-match table, `prime_walk_rows[]`, with rows fold, then sync, then walk. Where the two overlap (window = 1), the fold wins because it comes first in the table, as the design orders. Compile cost is one pass over the table's cells for sync, plus at most `before` steps for the fold. Both are bounded by the table the priming row already charges to PCREC_MAX_TABLE_ENTRIES, so no new charge is added.
- `src/opt/dfamemo.c`: the priming trace line gains a `prime=<shape>` field before the outcome word. The existing readers (`.*built$`, `cut -f1-3`, the checker-build count) are unaffected.
- `src/gen/emit_dfa.c`:
  - `prime_walk_emit` is new and is the one emitter of the walk.
  - `prime_pool_names` pools only the tables the shape reads: none for fold; class map and next-row table for walk; those plus a byte-indexed sync table `<prefix>_prime_<side>_sync[256]` (the row + 1, 0 = not synchronizing) for sync. The sync table has the same shape as u3slow's measured `rx_u3_syncrow`.
  - `prime_pool_emit` emits the pooled tables, then one walk per side that is actually walked. The walk loop keeps its own walked test, so S4093 (a plant that pools an unwalked machine's tables) still leaves those tables unread and is still red under `-Werror`.
  - `seed_emit_primed` is now one call line plus the unchanged column read. The column-read line `"%s * %d + ", row, f->d->ncls` keeps its text, so S4064's anchor holds.
- DELETED: the per-site inline walk text, and the never-built `after[]` table. There was no compile-time premise assert to delete: it had never been built.

**Where the design and the tree differ (no stop, stated):**

- The design says the priming machine is MINIMIZED. In the tree it is not: `prime_build`'s comment reads "(it is not minimized)", and the priming trace line prints `interned` = `minimized`. The window premise still holds, for a nearby reason: each component checker IS minimized (`checker_build`), and each one's state after a history depends only on the last `w_c <= before` bytes. So the row, which is a tuple of those states, is a function of the window.
- This does not affect the exactness of either short-circuit. Both are exact against the plain walk from row 0 with no premise at all:
  - A synchronizing byte gives the same row whatever came before it.
  - The fold is the plain walk's own result once its identity fact holds.
- The premise check (below) confirms the premise on every table the check builds.

## Witnesses and plants

**New corpus file:** `tests/lookaround/product_walk.rxt`, generated from `product_walk.gen.py` through `tests/lib/p2gen.py` against libpcre2 10.46. It has 8 blocks and 59 cases: sync and walk in both directions, fold forward and reverse, a truncated window, and two synchronizing classes. It is registered in `run_product_emit.sh`'s FILES with the REACH text `_prime_(fwd|rev)(subject, subject_length,`.

**New rows (ids S4463-S4466 used; S4467-S4472 unused).** Each was planted in a scratch copy, rebuilt, its REACH read on the unplanted build, and the witness files run under the levers:

| row | mutant (design id) | REACH | red cases (product_walk / prime / value) |
|---|---|---|---|
| S4463 | sync restarts at row 0 (S-NEW-2) | `prime=sync` + call | 18 / 36 / 0 |
| S4464 | fold reads `min(k, before) - 1` (S-NEW-3) | `prime=fold` + call | 10 / 0 / 0 |
| S4465 | fold reads `min(k, before) + 1` (S-NEW-3b) | `prime=fold` + call | 7 / 0 / 0 |
| S4466 | low bound `at - before` unclamped (S-NEW-4) | `prime=sync` + bound text | 4 / 9 / 0 |

**Re-anchored rows** (r201 A-3). Their SAB_BEFORE is now on the one walk's emitter, and their REACH is re-pointed at the walk call plus the `prime=` field:

| row | change | red cases (product_walk / prime / value) |
|---|---|---|
| S4031 | forward window one byte short | 20 / 40 / 3 |
| S4091 | reverse window one byte short | 8 / 0 / 10 |
| S4092 | reverse walk left to right (S-NEW-5 IS this row) | 8 / 0 / 0 |
| S4064 | unchanged (its line did not move) | 26 / 14 / 8 |
| S4093 | anchor kept unique; still red through `-Werror` | 0 / 0 / 22 |

- **S4031:** the design's worry (A-4) did not bite. The shortened window drops the synchronizing `a`, so `(?<=ab)c` on `abc` stays red.
- **S4092:** the first witness `(?=ab)|a` is now GREEN, as A-4 predicted: it walks one byte before the synchronizing `b`, and one byte reads the same in both directions. The second witness `a+(?=baz)` on `aabaz` carries the row, and its header says so.

**Other checks:**

- **Window premise** (r201 A-5): `tests/core/product_check.c` gains `prime_premise`, the stated pair walk, run over every bounded priming table the check builds (forward and reverse). A table over 1,024 rows is printed as unchecked, never passed.
  - Result: `PASS: window premise: 65 bounded priming tables ... (0 unchecked)`. `PRODUCT_CHECK_PASS` goes 844 -> 845.
  - The check can go red: a hand mutant that walks `before - 1` steps fails 62 of 65 tables.
  - The one-pattern mode (`product_check PAT SUBJ`) prints a FAIL line per failing table, which is the opt-in corpus route.
- **Search site** (design "A SEARCH SITE, declared"): row `PRIMESYNC` is added to `tests/memfn/site_manifest.tsv` as `pending`, unscheduled, with no request filed. C17's floor goes 15 -> 16. `run_site_manifest.sh` is green: rule 4 sees 2 forms in `prime_walk_emit`.
- **Anchors and population:**
  - `python3 -I scripts/m6read_check_sab_anchors.py`: clean. My second walked test first duplicated S4093's anchor line; I fixed that by folding it into one condition.
  - `tests/ci/cloud_mech_shards.tsv` regenerated (`make cloud-reweight KIND=mech`); `bash tests/ci/cloud_population.sh` is green.
  - `python3 scripts/check_sab_reach_arms.py --selftest` is green, and so is `python3 tests/core/start_readers_check.py`.

## Validation

RUN, green:
- `make strict`: clean.
- `bash tests/lookaround/run_product_emit.sh` (6 files, 54 blocks): 23 checks passed, 0 failed. Run before and after adding product_walk.rxt; the failing intermediate run was a features gap (`modifiers`), fixed in the gen file.
- `tests/harness/run.sh tests/lookaround/product_walk.rxt`, default (VM) and under `--harness=product --engine=dfa`: 59/59 both ways.
- `product_check` (standalone build, the same binary `run_core_tests.sh` builds): rc 0, 845 PASS, 82 NOTE.
- `AXES="--engine=dfa" SKIP_ORACLE=1 bash tests/axes/run_axes.sh tests/lookaround/product_walk.rxt`: 0 `UNDOCUMENTED refusal`. Only the expected file-subset floor lines failed.
- Token fuzz, lever vs VM twin, find-all spans per record, on u3slow's subject files: 0 differing records on every cell.

  | cell | subject file | records with matches | differing records |
  |---|---|---|---|
  | `reach-dense` | `fz_lit` | 7,777 | 0 |
  | `grow-nlb-x300` | `fz_lit` | 10,049 | 0 |
  | `grow-nlb-x300` | `fz_grow` | 18,580 | 0 |
  | `grow-lb-a300` | `fz_grow` | 6,758 | 0 |
  | `grow-lb-alnum36` | `fz_grow` | 2,014 | 0 |
  | `grow-lb-ab64` | `fz_ab64` | 4,808 | 0 |
  | `layered-k4` | `fz_lit` | 11,679 | 0 |

- The perf runs below also compared every lever answer with the twin's: no ANSWER DIFF.

**Perf** (counter reading, not the timing of record). Set-up: `perf stat -e instructions:u,cycles:u`, `taskset -c 5`, nice 19, under `scripts/watchdog`, built with u3slow's `drv.c`, on the bench's lookflip subjects (read-only). "Base" is the lever at main 1cd28a9ea; "3d-A" is this lane. Each figure is lever cycles over twin cycles:

| cell | base | 3d-A | u3slow hand patch |
|---|---|---|---|
| `reach-dense` short | x1.71 | **x0.89** | x0.89 |
| `reach-dense` large | x1.79 | **x0.20** | x0.21 |
| `grow-nlb-x300` short | x5.44 | **x2.63** | x2.60 (the named residue) |
| `grow-nlb-x300` large | x12.05 | **x0.52** | x0.87 |
| `grow-lb-a300` short | x1.89 | **x1.13** | x1.10 |
| `grow-lb-a300` large | x0.51 | x0.49 | |
| `grow-lb-alnum36` short | x1.015 | **x1.16** | the predicted regression, x1.14 |
| `grow-lb-alnum36` large | x3.17 | x2.72 | (3d-B's cell) |
| `grow-lb-ab64` short / large | x0.86 / x1.54 | x0.83 / x1.54 | |
| `layered-k4` short / large | x0.094 / x0.60 | x0.095 / x0.62 | |

- `layered-k4` large is +2.6% cycles and +7.5% instructions against base (a 3-byte window where the backward scan is pure overhead). It is NOT in the design's predicted list, and it stays at x0.62 against the twin (FASTER).
- Under THE ACCEPTANCE's rule it is not a SLOWER cell. I report it so the re-bench reads it knowingly.
- The design's gate on these cells is THE ACCEPTANCE (the re-bench at the 3d tip), not this lane. Raw data: `$PCREC_TMPDIR/scratch/u3ba/perf/perf.tsv`.

OWED (queued or running, not read):
- `scripts/emit_sweep.py`, both arms, under `boxlock run` (`$PCREC_TMPDIR/scratch/u3ba/sweeps.sh`). The binaries are frozen copies: base = main 1cd28a9ea, new = 3b3837210's src.
  - Default arm, all streams, `pcrec` vs `pcrec`. It must read 0 movers. Log `$PCREC_TMPDIR/scratch/u3ba/sweep_default.log`, completion line `rc=`.
  - Lever arm, `--extra=--harness=product`, streams `c-default,stderr`. Expected movers: every primed lever artifact, roughly 520 by u3dial's population. Movers list `$PCREC_TMPDIR/scratch/u3ba/lever_movers.txt`, log `sweep_lever.log`, completion line `SWEEPS_DONE`.
- `python3 -I scripts/regen_pins.py` for the new `.rxt` file, under `boxlock run`. Log `$PCREC_TMPDIR/scratch/u3ba/regen.log`. Its diff is committed on this branch if it finished before handoff; STATE AT HANDOFF says which.
- The three-way oracle's lever leg (`LOOK_FLAGS=--harness=product PCREC=build/pcrec-harness bash tests/lookaround/run_lookaround_diff.sh`, libpcre2 10.46 vs forced VM vs lever): queued as `310-main-u3ba-lookdiff`.
- `make test` (`200-main-u3ba-test`) and the mech rows S4031 S4064 S4091 S4092 S4093 S4463 S4464 S4465 S4466 (`300-main-u3ba-mech`, ready after the test).

## STATE AT HANDOFF

STATE: built and committed; validation owed. Last ruling applied: none (`u3ba_rulings.md` was empty at every check). abi: none. Sabotage ids used: S4463-S4466; S4467-S4472 are unused and returned.

Queued with `scripts/boxqueue` (job files in `$PCREC_TMPDIR/scratch/u3ba/jobs/`), none read yet:
- `200-main-u3ba-pins`: `regen_pins.py` for the new `.rxt`. It COMMITS its own diff on lane/u3ba (named paths). If it exits 1 (a pin lost an entry), it commits nothing and the job log holds the report for a human to read.
- `200-main-u3ba-test`: make test, ready after the pins job.
- `210-main-u3ba-sweep`: the emit_sweep arms. The default arm's rc is the job's rc and must read 0 movers. The lever arm's movers go to `$PCREC_TMPDIR/scratch/u3ba/lever_movers.txt`, with logs `sweep_default.log` and `sweep_lever.log` in the same directory.
- `300-main-u3ba-mech`: rows S4031 S4064 S4091 S4092 S4093 S4463 S4464 S4465 S4466. Ready after the test, and not before 2026-12-10T01:00 (the owner's evening hold).
- `310-main-u3ba-lookdiff`: the three-way oracle's lever leg. Ready after the pins job, and not before 2026-12-10T01:00.

A fresh agent reads the verdicts with `scripts/monread` or `scripts/verdict`.

OWED (the deliver file's keys): 200-main-u3ba-test; 300-main-u3ba-mech. Both are pending in the queue. `scripts/lanecheck` still reads them as "not in the box queue": it asks `boxqueue state` with the full key, and `state` answers only for the name without its priority prefix (`boxqueue state main-u3ba-test` prints `pending`; `boxqueue state 200-main-u3ba-test` prints `none`, and so does a running job's full key). This is a tool mismatch for the manager to look at; I did not edit the deliver file or the tool.

**CORRECTION (review r205 R-10, 2026-12-10):** the table row above claiming `grow-nlb-x300` large **x0.52** does not reproduce. Measured by r205's measure lens and re-run by its coordinator: x0.86-0.88 in cycles (instructions x0.68), at 1 and at 10 iterations; that is also the design's own prediction (checkers.md 12.2, x20.07 -> x0.87) and u3slow's hand patch. Read x0.88 wherever x0.52 was quoted (owner.md and the journal carry the corrected figure).
