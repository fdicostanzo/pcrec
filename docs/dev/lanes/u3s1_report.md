# u3s1 — [CHECKERS] U3 build step 1: the remodels whose trigger is the flip

Lane u3s1 (opus), 2026-12-08, branch `lane/u3s1` from main dac817945.
Charter: docs/design/checkers.md "U3: the default flip" (REVISION 11.1),
Step 1, rulings r190-r194 plus this lane's R-1 and R-2
(`u3s1_rulings.md`).

## Summary

All four FIRED step-1 remodels are built, one commit each. Default bytes
are identical at every commit: 0 movers over 7,964 argv patterns and 479
composition files in every stream. Lever bytes (`--harness=product`) are
identical too, at every commit.

1. **SEED-FACT-ACCESSORS.** The seed facts are now `pcrec_dfa_*`
   accessors, each defined once in src/ir/dfa.c. `cc_entry` (known.c)
   reads them instead of its own `s1u`/`s1g` loop.
2. **PRODUCT-NODE-RECORD.** One per-attempt record
   `cx->product = { first, first_lb }` is written where the lowering
   records the `product` row. It is read by `ix_product`, the
   `attempt-look` row and the WHY walk's or-product arm. The two
   whole-AST walks (`product_seen`, `product_lb_seen`) are deleted.
   Per R-1, `earliest_dfa_excluding` is now a `pcrec_ast_visit` callback.
3. **NESTED-LOOP-GROWTH R1.** `nfa_chk` now looks up an existing checker
   entry by node, so each hosted lookaround gets one checker build.
   Repeat copies no longer get one each. It has a new binding leg
   (CHKBUILDS) and a sabotage row, S4414.
4. **FOLD-FAMILY (2) ONE-DECLINE-TABLE.** `decline_rows[]` gains a
   `witness` column: verbatim cells, or the declared kind `cost`.
   run_product_emit.sh reads the column and no longer keeps lists of its
   own. One plant per witnessed row is generated from the column through
   tests/lib/plants.py: S4415-S4422.

**Design corrections** (STOP RULE: reported, not redesigned):

- **The "one outside-lookaround walker" sentence did not match dac817945
  (R-1).** The design says `bot_outside_looks` and
  `earliest_dfa_excluding` share one walker. In the code they have
  different edge policies:
  - `earliest_dfa_excluding` descends A_LOOK bodies and visits the whole
    tree, which is `pcrec_ast_visit`'s edge set.
  - `bot_outside_looks` stops at A_LOOK and exits early.

  R-1 ruled option (a): only `earliest_dfa_excluding` became a visit
  callback, and `bot_outside_looks` stays its own walk (coding.md 2.4).
- **R1 moves no lever bytes, against the design's expectation.** The
  design declares R11-4's corpus rows as expected lever movers. Measured
  at commit 3, the lever arm has 0 movers (`--movers-out` is empty). R1
  changes how many checker builds there are, and the CHKBUILDS leg shows
  it: 11 of 11 rows red on the base binary, green after. It does not
  change the minimized product the artifact is emitted from. The
  "declared lever movers" list is therefore empty rather than five rows.

**A defect in commit 1, found by commit 4's generated plants and fixed in
4f05cdaf7.** Commit 1 changed `cc_entry`'s unseeded test from
`s1u[PLAIN] != s0` to `pcrec_dfa_start_beyond_seed`. The design's
"known.c's copies collapse" reads that way, but that accessor also asks
the PRIMED term:

- On the default it stays byte-identical, because the `cover-entry` row
  declines every primed machine first.
- But it made that decline row NON-LOAD-BEARING on unseeded machines. The
  generated plant S4421 (the row's fact set emptied) went GREEN, and hand
  row S4301 is the same edit's effect.

The defect class: a second guard behind a decline reader makes the row's
deletion plant blind. This is the same shape as the window-reseed and
pinned compile-failure guards, but silent.

The fix adds the boundary `s0` term as its own accessor,
`pcrec_dfa_boundary_start`. `start_beyond_seed` is now `boundary_start ||
primed`, and `cc_entry` asks `boundary_start` alone, which is exactly its
dac817945 test. Grep count of sibling sites: the other readers of
`start_beyond_seed` are `start_pinned_assert_routing` (whose S4413 pair
plant covers both guards by design) and `start_from_context`. Their
predicates are unchanged from dac817945. After the fix, S4421 is RED on
its own cell.

**A second design correction: the design's "no existing pin sees R1" was
wrong (rulings R-3 to R-5).** The first final make test was RED in
test-core: two `CK_COUNT` rows in tests/core/product_check.c are counted
repeats of ONE lookbehind node, which R1 now builds once.

- `(?:ab(?<=ab)){512}` went 1,590,794 -> 1,323,030. It is re-pinned with
  the same ~±7% window.
- r161 COMPLEXITY-3's walk-WORK row `xy(?:(?<=xy)){1000}z` went from
  1,015,059 at base to 2,073. Its K² was the copies' own checkers. Base
  charges 43,059 / 166,059 / 1,015,059 at K = 200/400/1000, while the
  written-out `xy(?<=xy)^K z` is linear even at base (22,523 / 48,123 at
  K = 200/400).

This row was S3912's only witness. In one bounded try, two K-distinct
forms charged near their cells. The third, K OPTIONAL distinct lookbehinds
`xy(?:(?<=xy|q0))?...z`, keeps work far above cells.

The first re-witness used K = 100 (bf16468ba). The second make test then
showed that K above 64 is not all-checker: `point_looks`' SAVE_MAX = 64,
r161 CHECKS-7. The curve was re-measured ALL-CHECKER:

| K | work | cells (S3912's plant) |
|---|---|---|
| 16 | 2,152 | 1,214 |
| 32 | 6,900 | 3,202 |
| 48 | 13,918 | 5,668 |
| 64 | 23,274 | 8,680 |

Work grows about ×3.2–3.4 per doubling. The witness is K = 64
(d79136ec4): 23,274, window [21,650, 24,900], and S3912's plant reds it
at 8,680. Per R-5, R1's
own EFFECT pin `xy(?:(?<=xy)){1000}z` at 2,073 is a third count row,
witnessed by S4414 (now `prodemit core`; mech verdict under Runs).

R1's measured compile-work gain, a corollary benefit:

- on `xy(?:(?<=xy)){1000}z`: 1,015,059 -> 2,073 (x490 less);
- on `(?:ab(?<=ab)){512}`: 1,590,794 -> 1,323,030 (-17%).

**The witness column is test data held in C, and no C code reads it**
(R-2 asks for this note). Its only reader is
tests/lookaround/decline_witnesses.py, used by run_product_emit.sh. It
lives in the table so a new decline site cannot land without its witness:
the runner's tie reds an empty column.

## Commits

| commit | remodel |
|---|---|
| 64b516d26 | (1/4) SEED-FACT-ACCESSORS |
| 4f05cdaf7 | (1/4 fix) cc_entry asks the boundary term alone (`pcrec_dfa_boundary_start`) |
| a47280992 | (2/4) PRODUCT-NODE-RECORD (R-1 applied) |
| e1c6cffb8 | (3/4) NESTED-LOOP-GROWTH R1 + S4414 |
| e59573d56 | (4/4) FOLD-FAMILY (2) ONE-DECLINE-TABLE + S4415-S4422 (R-2 applied) |
| c9ea5055f | report + history index entry |
| 666b2ec83 | make-test fixes: the plant selftest's copy set + pin 81 -> 89; mech shards hold S4414 |
| bf16468ba | R-3: product_check row 1 re-pinned; the walk-work row re-witnessed (K = 100 distinct optional lookbehinds) |
| b85df78bc | R-5: R1's effect count row (2,073); S4414 gains `core`; product_check PASS pin 843 -> 844 |
| 7efd54e38 | report update |
| d79136ec4 | the walk-work witness at K = 64 (K = 100 tripped SAVE_MAX = 64, not all-checker) |
| (this) | report update |

**S-ids used:** S4414, then S4415-S4422 (generated plants, runner-embedded
in run_product_emit.sh). On main and in all worktrees the highest id at
launch was S4413.

## Bindings

- **(1) SEED-FACT-ACCESSORS.** tests/core/start_readers_check.py gains
  arm (2c), keyed on the five accessor names (`pcrec_dfa_needs_seed`,
  `_needs_gseed`, `_start_beyond_seed`, `_start_from_context`,
  `_interior_seeded`):
  - each accessor must be defined only in src/ir/dfa.c;
  - no hand copy of the `s1u[x] != s1u[UPC_PLAIN]` or `s1g[x] != s1u[x]`
    comparisons may appear outside dfa.c.

  It was shown red on a scratch copy holding known.c's old loop, and it is
  green on the branch. start_readers.tsv rows were re-homed. After the fix
  there are six accessors (`pcrec_dfa_boundary_start` joined), and
  `start_beyond_seed`'s census row is deleted: the check named it stale
  because it no longer reads a start state itself.
  - **Readers found by grep:** emit_dfa.c (the former statics' call
    sites), known.c `cc_entry`, and `start_pinned_assert_routing`.
  - **Sabotage rows re-aimed:** S83, S186, S219, S476, S487, S490, S1140
    (again at the fix), S4412, S4413.
  - **Left alone:** emit_dfa.c's `d->s0 == d->s1u[UPC_PLAIN]` form-branch
    reads. r189 F4 calls the form branch the form's own reader. The arm's
    regex does not cover it, and the design does not name it.
- **(2) PRODUCT-NODE-RECORD.** The record must agree with a whole-AST walk
  on every compile. In a `-DPCREC_CAND_TRACE` build,
  `product_record_selfcheck` recomputes the old walks and fails the
  compile on a disagreement. Measured over the corpus:
  - default arm: 6,142 pattern compiles and 479 composition compiles,
    0 disagreements, 0 product-bearing;
  - lever arm: 6,142 pattern compiles, 0 disagreements, 573
    product-bearing; 479 composition compiles, 0 disagreements;
  - 0 timeouts.

  **Readers found by grep (all switched to the record):**
  - `ix_product` (the `island_excls[]` row; its S3896/S4006 anchors are
    unchanged);
  - `forces_attempt_look`;
  - the WHY walk in `pcrec_select_engine`.

  `product_seen` and `product_lb_seen` have no readers left and are
  deleted. The design names no sabotage row for the record writer, and
  S4006/S3896/S4022 still cover the answers.
- **(3) R1.** A new CHKBUILDS leg in run_product_emit.sh. Under
  `--harness=product` with `PCREC_DFA_BUILD_TRACE`, the checker builds per
  NFA must equal the hosted nodes on R11-4's 11 rows, and the row count is
  pinned at 11.
  - Red on the base binary: exactly 11 failures (2 per corpus row,
    26/65/130, 5001, 200, 3).
  - Green after: 23 passed, 0 failed.
  - Sabotage S4414 skips the lookup. It reaches its site
    (`(?:(?<=foo)bar)+` builds one forward checker) and passes
    VALIDATE_ONLY.
  - **Readers of `nfa->chks[]` found by grep:** dfa.c (product slots,
    resolve, the build gate's lower bound) and frame.c (arena). Each one
    indexes by `st[i].chk`, so a shared entry is read the same way.
  - **The lower bound:** it reads `nfa->chks[]`, so it now counts one
    entry per node with no formula change. That is the design's
    by-construction effect.
- **(4) ONE-DECLINE-TABLE.** run_product_emit.sh's CHECKS-3 tie stays, and
  it now reads the column:
  - every `decline_rows[]` row needs cells or `cost` (an empty column reds
    it);
  - the row count is pinned at 9;
  - the generated plants' sites must equal the witnessed rows.

  `decline_witnesses.py` exits nonzero if the table is not found, so a
  renamed table cannot read as an empty population. An emptied `reseed`
  column parses to `reseed|-` (probed on a scratch copy), which the tie
  reds as a site with no cell.
  - **Generated plants:** `--plant-check` is registered in
    scripts/m6read_check_sab_anchors.py (PLANT_PINS 8). The check reads
    "runner plants checked: 89 (97 edits, 5 runners, each at its pin)" and
    "all anchors resolve". `--plants` builds each planted tree and needs
    that row's own `decline SITE` cell red (verdict under Runs).
  - **Hand rows re-anchored** on the row's first line: S3884-S3888,
    S3890, S3891, S3997, S3998, S3999.
  - **Readers of `decline_rows[]` found by grep:**
    - dfa.c: `pcrec_dfa_site_declines` (`.facts`) and the site-name
      accessor (`.name`);
    - run_product_emit.sh: the tie's sed over the row names;
    - decline_witnesses.py: the `witness` column;
    - the ten anchored sabotage rows above.

    tests/core/product_check.c, internal.h and emit_dfa.c only cite it in
    comments or go through `pcrec_dfa_site_declines`.
  - **Readers of the old DECLINE/DECLINE_COST lists:**
    run_product_emit.sh only. The other hits are docs and reviews.
- **Spec:** none, at every commit. No default byte moves and no caller
  surface changes.

## Runs

Scratch is under `$PCREC_TMPDIR/scratch/u3s1/`. Logs per commit are in
`c1/`..`c4/`, and the base binary is a `git archive` of dac817945.

- **emit_sweep, default arm** (base vs each commit): 0 movers and
  0 asymmetric in all streams at c1, c2, c3 and c4. The rc is 1 at every
  commit for one reason only: a TAG FLOOR `refused-default 670 < 671`.
  Base and branch both print it (sides a and b), so it is pre-existing at
  dac817945 and not this lane's.
- **emit_sweep, lever arm** (`--harness=product`, streams c-default, c-vm,
  emit-ir, composition): rc 0 and 0 movers at c1, c2 and c3 (vs base); c4
  is checked vs c3 (see c4 below). 440 of the 479 composition files refuse
  on both sides; that is pre-existing.
- **Commit 2 record agreement:** see Bindings (2).
- **c3, run_lookaround_diff.sh under the lever**
  (`LOOK_FLAGS=--harness=product`):
  - §1-§8 answers are all green: §4 is 156 patterns / 166,764 cells equal
    to libpcre2.
  - One check is red: §4's lever SITE FLOOR `primed-forward=40`, pinned
    41. This is pre-existing pin drift. The base binary at dac817945 also
    gives 40, with the same invocation and features over the same 156
    patterns, and the two hit lists are identical. No make target or mech
    arm runs this section under the lever (`LOOK_FLAGS` is set by no
    suite), so nothing has caught the drift since the pin was set
    (88e813a64, 2026-12-05). The pin is left as it is: re-deriving it is
    not this lane's charter.
- **c3, run_product_emit.sh:** 23 passed, 0 failed (with CHKBUILDS).
- **c4 (commit 4):**
  - run_product_emit.sh: 23 passed, 0 failed. It includes "decline: 10
    decline-site witnesses answer libpcre2's" (now read from the column)
    and the tie: "the 9 decline_rows[] sites are each one cell or cost
    row, each witnessed row one generated plant".
  - emit_sweep default: 0 movers.
  - emit_sweep lever vs c3: rc 0, 0 movers.
  - `--plants`: 7 of 8 red. S4421 (cover-entry) was GREEN, which led to
    the fix above. Each red plant's own cell:
    - S4415 reseed `(?<=ab)c\b` got `-` (libpcre2 4,5);
    - S4416 window-reseed: compile refused by the window-family internal
      error (the second guard);
    - S4417 pinned: compile refused by the P0 routing assert;
    - S4418 landing: compile refused by the landing assert;
    - S4419 scan-head `(?<=ab)x{8}` (m) got `-` (libpcre2 10);
    - S4420 rev-end `x(?=a\n)a$` got `-` (libpcre2 1,3);
    - S4422 cover-accept `a(?=bc)b?` got 1,4 (libpcre2 1,3).
- **c5 (the fix):**
  - `--plant S4421`: RED, `(?<!xy)a` from 0 got 2,3 (libpcre2 `-`).
  - run_product_emit.sh: 0 failed.
  - emit_sweep default vs base: 0 movers (the same pre-existing tag floor).
  - emit_sweep lever vs c4: rc 0, 0 movers.
  - start_readers_check: 0 FAIL. The anchors check: all anchors and
    runner plants apply. S1140 passes VALIDATE_ONLY.

  All 8 generated plants are therefore red on the final tree. The fix
  touches only cc_entry, the cover-entry reader, so the other seven
  plants' verdicts from c4 stand.
- **Before each commit:** `python3 tests/core/start_readers_check.py`
  passed and `python3 scripts/m6read_check_sab_anchors.py` printed "all
  anchors resolve".
- **First final make test** (job `main-u3s1-test` at c9ea5055f, 3955 s):
  RED, perfrun class RED-REAL, with three sections red:
  - `test-codegen`: the [SABANCHOR] selftest copy set lacked the new
    runner;
  - `test-cloud-population`: S4414 was in no mech shard;
  - `test-core`: the two R1 count rows above.

  All three are fixed: 666b2ec83, bf16468ba and b85df78bc.
  `m6read_check_sab_anchors.py --selftest`: 74 cases, 0 failed.
  `make cloud-reweight KIND=mech` was regenerated.
- **mech S3912:**
  - at bf16468ba (K = 100): DETECTED, `core:1fail/25pass`.
  - at d79136ec4 (K = 64): DETECTED, `pop:...xy.q63\)\)\?"/=1, core:1fail/25pass`.
- **Second final make test** (`main-u3s1-test2` at 7efd54e38, 2279 s):
  RED, test-core only. The cause was K = 100 >
  SAVE_MAX. It is fixed in d79136ec4; `make test-core` is then green
  (product_check 844 PASS / 82 NOTE, collide 822 PASS).
- **mech S4414** (b85df78bc): DETECTED, `reach:ok(1/1),
  prodemit:11fail/22pass, core:1fail/25pass`. Reproduced by hand on a
  planted lib (`product_check counts`):
  - `FAIL: (?:ab(?<=ab)){512}: count row: compiled; charged 1590794,
    window [1230000, 1420000]`
  - `FAIL: xy(?:(?<=xy)){1000}z: count row: compiled; charged 1015059,
    window [1930, 2220]`

  The K-distinct re-witness stays green under it (40,290).
- **Final make test (re-queued):** see STATE AT HANDOFF.

## Not fired

These stay unbuilt, as the design and the brief say:

- **The DENY'S HOME bullet.** Under the recommended PUBLIC tier it is a
  ruling filled at step 2, and the owner's deny-tier ruling is pending.
- **Sites A/B/C, which read the product-bearing bit.** They come at step
  3. The bit exists now as the record's field (`pcrec_look_product_first`
  non-NULL).
- **Every NOT FIRED row of the design's carried table.** That includes
  FOLD-FAMILY's other members and ONE-LEVER.

## STATE AT HANDOFF

- **Branch:** `lane/u3s1`. Step 1 is complete: four remodel commits, one
  fix commit, and this report. Nothing is uncommitted.
- **Last ruling applied:** R-5 (S3912 stays DETECTED on the K-distinct
  witness; the R1 effect row; S4414 gains `core`). The rulings file held
  R-1 to R-5 at the last read.
- **Final make test:** boxqueue job `main-u3s1-test3` (prio 200, owner
  main) at 1d42d5cd2: **GREEN**. It ran 89 of 89 sections, perfrun
  class green, wall 2334 s, `scripts/verdict`: "VERDICT GREEN: 11
  completion signal(s), no red line". Log:
  worktrees/.boxqueue/done/20261208T051733.044762171-200-main-u3s1-test3/job.log.make.
- **mech S4414:** DETECTED (quoted under Runs). **mech S3912:** DETECTED.
- **Owed to the manager / later steps:**
  - (a) The `primed-forward` site-floor pin in run_lookaround_diff.sh §4
    is 41 against a measured 40. The drift is pre-existing at dac817945,
    and no suite runs that section under the lever. A one-line re-pin
    for whoever owns that gate.
  - (b) The emit_sweep tag floor `refused-default 670 < 671` is
    pre-existing at dac817945.
  - (c) Generated plants S4415-S4422 are runner-embedded
    (`run_product_emit.sh --plants`, ~9 min under the box lock). No mech
    arm runs them; like the other runner-embedded plants, they are
    checked for applying by m6read_check_sab_anchors.py's plant pass.
  - (d) The design's "declared lever movers" for R1 (R11-4's corpus rows)
    measured as none. Step 3's re-score should expect an identical
    artifact on those rows, with fewer checker builds.

## r195 fixes (lane u3s1fix, rulings 2 and 3)

Last ruling applied: none in u3s1fix_rulings.md (file absent/empty at each commit). Every commit is byte-identical to its parent: `scripts/emit_sweep.py --ref HEAD --every 3 (6 for the first)`, default arm plus `--harness=product --engine=dfa`: 0 movers, 0 differ, rc 0 (logs in the lane scratch, `sweep1.log`/`sweep2.log`); the test-only commits touch no `src/`.

| item | commit | evidence |
|---|---|---|
| EQUIV-2 | 3e8a38baf | emit_dfa.c's boundary term reads `pcrec_dfa_boundary_start`; `gtbl` reads the new `pcrec_dfa_gseed_varies` (src/ir/dfa.c, internal.h; census row added). `start_readers_check.py` HAND_COPY gains the s0/s1u[PLAIN] and s1g[u]/s1g[PLAIN] pairs, either order and polarity. Plant each copy back: `seed facts` FAIL naming `emit_attempt`; removed: PASS (checker run, 5 PASS). |
| NEWCHECKS-1/2 | 2d5ef37e7 | decline_witnesses.py: string-literal-aware comment blanker (a `c/*x` cell plus a `//` comment reads; the old reader lost rows), exit 1 on a cell not `s\|m, subject, digits, answer, non-empty pattern` (the pattern may hold `\|`). run_product_emit.sh pins 10 cells run and builds the tie's witnessed sites from cells that ran: dropping one landing cell gives `9 witness cells ran, pinned 10`; unplanted run green (pe1.log). |
| EQUIV-3/4 | c8528c7cc | comment-only, select_engine.c `ix_product`, internal.h `pcrec_ast_visit`. |
| R1-1 | 2b2eac41f | `Nfa.chkmap/chkmapcap` (arena, pointer-keyed open addressing, reset with `nchk`); entry order unchanged. `x(?<=x)*K y`, `--harness=product --engine=dfa -fno-ctx-node`, taskset -c 3, nice 19, K=128000: instructions:u 479.5G (parent) -> 373.9G, cpu 60.6 s -> 52.9 s (the review's +7.5 s term gone); K=32000: 29.8G -> 23.4G, 2.39 -> 1.95 s. Both refuse at the subset budget as before (R1-2, not mine). run_product_emit.sh green incl. CHKBUILDS 11 rows. |
| EQUIV-1 | 238b78715 | new `tests/lookaround/run_product_record.sh`, in `make test-lookaround`: traced compiler, all 316 patterns of tests/lookaround/*.rxt under `--harness=product`, 128 PRODREC lines pinned (zero red; no-lever control 0). Plant (`pcrec_look_product_first` returning `->l`): 27 FAIL lines `PRODUCT-NODE-RECORD disagrees`; restored: green. The assert still compares `reg_at` only (the WHY merge `n` vs `pn` is not covered; named, not done). |

Not mine: R1-2, NEWCHECKS-3, RESPELLED-1/2 (rulings 4-5).

STATE AT HANDOFF: all five items committed. OWED: make test, queue key `200-main-u3s1fix-test` (job `.../worktrees/.boxqueue/*u3s1fix-test/`), completion line `sections ran: 89/89`, verdict from make's `*** [...test-` lines. The run_product_record.sh section is new to `make test` (not yet run inside it).

## Triage (lane u3s1tri)

Last ruling applied: none (u3s1tri_rulings.md empty at each commit).

**Task 1: make test RED in test-codegen only** (job `20261208T072706.398717311-200-main-u3s1fix-test`, `job.log.make`; verdict `make[1]: *** [Makefile:746: test-codegen] Error 1`). Two stale pins, no regression; each moved with a fix commit and neither was re-pinned:

| check | cause | fix commit |
|---|---|---|
| `[TT-9]` UNLISTED `tests/lookaround/run_product_record.sh` | 238b78715 (EQUIV-1) added a `run_*.sh` runner without a row in tests/lib/san_scripts.txt or san_excluded.txt. It builds a PCREC_CAND_TRACE compiler with plain `$CC` and compiles patterns only (no generated C is run), so the honest row is DEFER-PLAIN, same as its siblings | 6a73d8a1e |
| `[SABANCHOR]` S4414 `src/ir/nfa.c` ANCHOR NOT FOUND | 2b2eac41f (R1-1) replaced nfa_chk's linear `for (k...) if (chks[k].look == a)` scan with `chk_find`, so S4414's SAB_BEFORE text no longer exists. Re-anchored on `int hit = chk_find(nfa, a);` -> `int hit = 0 ? chk_find(nfa, a) : -1;` (same effect: no reuse, one build per copy) | 135d8a4fe |

Validated standalone: `python3 scripts/m6read_check_sab_anchors.py` rc 0, no STALE; `REACH_ONLY=1 bash tests/mech/run_sabotage_matrix.sh S4414` REACHED (reach 1/1). The full S4414 DETECTION run (prodemit + core) was not run here; the make test below covers the sections, the mech matrix is the manager's. Stop rule: one TT-9 row for this cause (san_excluded.txt's only commit in 14 days is an unrelated one).

**Task 2: TAG FLOOR `refused-default 670 < 671` is PRE-EXISTING on main.** `scripts/emit_sweep.py --ref-bin <main build> --bin <same main build> --no-self-check` (main's src is byte-identical to the base build; corpus 7,964 rows, `git diff main..lane/u3s1 -- '*.rxt'` empty, emit_sweep.py identical) reads the same `stderr` stream: `refused-default=670/670`, `TAG FLOOR side a/b: refused-default 670 < 671`, rc 1 (log `$PCREC_TMPDIR/scratch/u3s1tri/sweep_main.log`). Location: scripts/emit_sweep.py VARIANT_PINS, the `'stderr': {'refused-default': 671, ...}` rows (plain/lowdfa/lowthr utf8 cells; the default arm reads one of them). Last commit to move the count: 103c9abe7 (2026-12-03, vlbland re-pin, listed by `git log -S"'refused-default': 671"`). Which main commit since then dropped the real count 671 -> 670 was NOT bisected. NOT changed in this branch.

STATE AT HANDOFF: both Task-1 fixes committed. OWED: make test, queue key `200-main-u3s1tri-test` (job under `worktrees/.boxqueue/*u3s1tri-test/`), completion line `sections ran: 89/89`; verdict from `grep -E '\*\*\* \[(Makefile:[0-9]+: )?test-'` on its job.log.make (expect none).
