# l2fix2 — the L2 (AHEAD) fix-up, finished: review r140's items, R-1..R-3

Lane l2fix2 (opus, 2026-12-01), branch lane/l2fix2 = lane/l2fix's tip c0a86ab50 plus this lane's commits. This
report covers the WHOLE fix-up: lane l2fix's three WIP commits (it stopped twice on its STOP rules and wrote no
report) and this lane's R-3. Review of record: docs/dev/reviews/2026-12-01-r140-l2build.md, "Manager rulings".

## STATE AT HANDOFF

- Last ruling applied: R-3 (reseed-turnoff-flag), from docs/dev/lanes/l2fix2_rulings.md (R-1, R-2, R-3 all read).
- Code under test: 8f49e0f06 (R-3); aca6e3304 and this report's commit add docs only.
- Commit list (main..TIP), the fix-up part: 301fa25a1, e439cacb2, c0a86ab50 (lane l2fix), 8f49e0f06, aca6e3304,
  then this report (lane l2fix2). Below them: lane/l2build (fa39cf2c7) and the l2d27 merge 009482bbb.
- abi: none (no emitted scaffolding moved; facts and stamp VALUES move only on `-fno-req-handoff`, back to main's).
- Housekeeping: lane l2fix's last process, a `boxlock run --label l2fix-rerun` still waiting for the box (a facts
  and answer sweep of l2fix's own scratch binaries, superseded by this lane's runs), was stopped with
  `scripts/safekill 1019533`. No l2fix queue jobs were pending.

OWED: none

## FINDINGS APPLIED

Each r140 item, with the manager's ruling and its commit:

- **r140 MOVERS-1** (FIX-NOW), 301fa25a1: `rb_top` hands each row's `displaces` cell the RUNNING best (the consumed
  best, or an earlier row's candidate), so an unbounded AHEAD run no longer displaces a bounded BACK run:
  `(?<=foo)\w*(?=bar)` keeps `666f6f` at K -3 on default and `--engine=vm`. Witness cells in
  tests/codegen/run_facts_checks.sh [facts-look]; plant S3713 (the cells reading the consumed best again).
- **l2fix R-1** (back-run-floor), c0a86ab50: the running best is judged only where it clears the run floor
  (`rb_top_judged`: `rn_info >= PCREC_MIN_REQ_RUN_BITS`), else the consumed best, so an unlisted one-position BACK run
  keeps no landmark: `(?<=f)\w*(?=bar)` lists `626172` unbounded. Spec sentence in facts_listing.md §4.1.2¶8 ("a
  lookbehind run already chosen over it, if that run is listed"); witness cells; plant S3715.
- **r140 RESEED-1** (DOC + PLAN + GATE): DOC in 301fa25a1 (re-aim comments of the reseed rows, S495, S605, S609 name
  the `RX_VM_RESEED` flip) and e439cacb2 (tuning.md §2.35¶1a states the landmark-scan flip; the span_arms AS BUILT
  note names it); the GATE is RESEED MEASUREMENT below. PLAN: named for the manager, not filed (last section).
- **l2fix R-2** (reseed-common-loss): the default trade accepted under the owner's gate, on the condition that
  `-fno-req-handoff` restore main's counts. It did NOT (x1.26-1.37 on the common subject; lane l2fix's
  docs/dev/lanes/l2fix_evidence/reseed_noh_common.tsv), so R-3.
- **l2fix R-3** (reseed-turnoff-flag), 8f49e0f06 (this lane): TOP reads the right guard through ONE accessor,
  `rb_top_rg` (src/facts/req.c): the root's `rg` where a handoff row may take the run, else none. The condition is
  one new walk parameter, `ReqWalkParams.handoff` = no `-fno-req-handoff` (src/facts/facts.c, facts_derive.h); both
  rows read it (AHEAD's `when` and join, BACK's `++ rg` clause), so neither row carries a special case. It covers
  BACK's `++ rg` too because that join is also a run past the match end, and the gate "facts under the flag equal
  main's" fails without it (`(?<=foo)bar(?=baz)` would keep `666f6f62617262617a`). `--engine=vm` is NOT a route with
  handoff off (its attempt-loop rows `handoff-attempts*` take the run), so it keeps AHEAD; its facts and default-route
  numbers are unchanged. Spec: facts_listing.md §4.1.2¶8 (the sentence after the AHEAD sentence; the
  `(?<=foo)bar(?=baz)` example re-stated) and tuning.md §2.41¶9 (the flag also moves the run). Witness cells
  (`-fno-req-handoff`): `z(?=abc)` run `none`, req_byte 122; `bar(?=baz)` `626172`; `(?<=foo)bar(?=baz)` re-pinned
  to `666f6f626172`. Plants S3716 (the accessor's condition dropped) and S3717 (BACK reading `root->rg` past the
  accessor). S3673 re-anchored onto the new BACK line (intent unchanged: BACK's `++ rg` dropped, red on the
  `--engine=vm` run cell); S3674's detector text names only its `--engine=vm` req_byte cell now.
- **r140 MOVERS-2** (DOC), e439cacb2: the span_arms AS BUILT note says the 10 `dead` movers' runs reach
  `RX_REQ_RUN`, `RX_REQ_WHY`, `RX_REQ_HANDOFF`, the prefilter form and `run_pin`, sound only vacuously; 10 vs 11
  reconciled (the 11th is `x(?=[^\x00-\xff])y` under `-e utf8` only). Under `-fno-req-handoff` they are main's again.
- **r140 CHECK-2** (FIX-NOW), 301fa25a1: `\d*xyz(?=abcd)` cells (clause (2) of `rb_top_landmark_free`; S3483 red).
- **r140 CHECK-3** (FIX-NOW), 301fa25a1: AHEAD is ONE form, `tail ++ rg`, extent `[0, tail.n)`; the dead `hi` clip
  and the unobservable `all` branch deleted (facts identity sweep, lane l2fix).
- **r140 CHECK-4** (FIX-NOW), 301fa25a1: `ab\d?c(?=de)` cells (non-empty head before a trailing lookahead); plant
  S3714 (the head joined where non-empty).
- **r140 REMODEL-1/2** (FIX-NOW), 301fa25a1: stale comments in req.c/kset.c restated and reflowed.
- **r140 REMODEL-3** (DOC), e439cacb2: FORM-11's count restated in the AS BUILT note (three forms).
- **r140 REMODEL-4/5** (NOTED), **ANSWERS-NOTE** (PLAN), **KIT-1** (process): no lane action (the manager's).
- **D27 L2 cells** (r140 rulings), e439cacb2: the three FAIL rows (L2-056/057/058, `x*bar(?=baz)`) re-judged on the
  rewritten ¶8 sentence (the second disjunct), each with a `# RE-JUDGED` line; the cells moved to
  tests/lookaround/d27_l2/ and run in `make test-lookaround`. SPEC-SILENT: spec text added where cheap (where the
  lookahead's part stops: `ba.`, `baz*`, `ba{2}z`; where the extension is declined); the 73 SILENT cells remain
  observed-only rows of tests/lookaround/d27_l2/l2_promise.tsv (the list).

Plan notes for the manager to file (named, NOT filed):
- [OPT-HYB-RESEED-LANDMARK]: RETRY's row 4 prices a landmark scan (`handoff-reentry`, PF_SCAN_LANDMARK) at
  1,000,000 ppm because `dfa_cand_scan` fills no candidate set for it, so every `handoff` hybrid starts
  `adaptive-dense`; price it from the landmark's own byte-rate mass (the prior the handoff admission already reads).
  Trigger: the perf cell below. Evidence: RESEED MEASUREMENT.
- [L3-BOUNDED-RUN-REFINE] perf-cell note: a one-variable cell on `z(?=abc)` with the retry forced `adaptive` vs
  `adaptive-dense` (a test-only lever or a hand-edited artifact), sparse and dense subjects; plus MOVERS-1's three
  numbers (r140) as the unbounded-for-bounded trade record.

## GATES

PENDING

## RESEED MEASUREMENT

Method: lane l2fix's exactly (docs/dev/lanes/l2fix_evidence/: `mksubj.py` subjects, 1 MB each, absent / rare (the
sample every 64 KB) / common (every 64 bytes) / decoy (the old scan byte every 16 bytes); `fa.c` find-all driver; gcc
-O2; `perf stat -e instructions:u -r 5`, `taskset -c 7`), extended to three configs by `measure_r3.sh`: each of main
(the l2fix scratch build of main), base (lane/l2fix's tip c0a86ab50) and tip (8f49e0f06) is compiled under the SAME
flag. The full table, 16 movers x 4 subjects x 3 configs = 192 cells with the stamps, every instruction count and the
find-all answers, is committed as docs/dev/lanes/l2fix_evidence/reseed_r3_movers.tsv.

Results:
- R-3's gate, `-fno-req-handoff`: tip/main = 1.0000 in all 64 cells (16 movers x 4 subjects; the 10 live movers on
  the common subject included), main compiled under the same flag, stamps `"adaptive" "memchr"` on both sides. Facts
  under the flag equal main's for every pattern of the family, the lookahead population and the whole unique corpus
  (GATES).
- READ THIS ONE (a comparison-baseline note, not a stop): lane l2fix's R-2 numbers (x1.26-1.37) compared the flagged
  tip with main's DEFAULT compile. Against main's default, 8 of the 10 live movers are at 1.0000 under the flag, but
  167 `(?<=foo)(?=bar)b` and 171 `(?<=ab)(?=ba)b` are at x1.2468 and x1.3685, and MAIN ITSELF is at exactly those
  ratios under the flag (main-nrh/main-default 1.2468, 1.3685): for these two lookbehind patterns the flag denies a
  handoff main already uses (its BACK run at K -3), so main's own turn-off costs that much. No L2 change can recover it.
  With the flag held the same on both sides (one variable), all ten equal main's. Before R-3 (base, under the flag)
  the 8 `z`-headed live movers were at x1.26-1.29 of main under the flag, and 167/171 at 1.0137/1.0000.
- The default route is unchanged from c0a86ab50: tip/base = 1.0000 in all 64 default cells (the trade R-2 accepted
  stands: common x1.04-1.08 instructions on the 10 live movers, decoy x4-15 fewer, the 6 `dead` movers x0.44 on common).
- `-fno-req-run`, the full turn-off: tip/main = 1.0000 in all 64 cells.
- Answers: the find-all count agrees across main, base and tip in all 192 cells.
- What R-3 gives up: under `-fno-req-handoff` only, the 6 `dead` movers (`(?=abc)z` and kin, no match exists) lose
  base's x0.44 on common (tip = main's count), as the ruling's "the run is what main states" requires.
- The cause (R-2's account, unchanged): the prefilter form moves `memchr` -> `handoff` (the landmark verify); the
  reseed flip `adaptive` -> `adaptive-dense` rides it (instructions under adaptive vs adaptive-dense equal, lane l2fix).
  Under `-fno-req-handoff` before R-3 the stamps were main's but the longer run's prefilter needle cost the x1.26-1.37.

| id | pattern | default, common: tip/main | default, decoy: tip/main | default: tip/base, 4 subjects | `-fno-req-handoff`: tip/main, 4 subjects | `-fno-req-run`: tip/main, 4 subjects |
|---|---|---|---|---|---|---|
| 167 | `(?<=foo)(?=bar)b` | 1.0510 | 0.0641 | 1.0000-1.0000 | 1.0000-1.0000 | 1.0000-1.0000 |
| 171 | `(?<=ab)(?=ba)b` | 1.0365 | 0.0641 | 1.0000-1.0000 | 1.0000-1.0000 | 1.0000-1.0000 |
| 194 | `(?=abc)z` | 0.4431 | 0.1978 | 1.0000-1.0000 | 1.0000-1.0000 | 1.0000-1.0000 |
| 195 | `z(?=abc)` | 1.0696 | 0.2473 | 1.0000-1.0000 | 1.0000-1.0000 | 1.0000-1.0000 |
| 199 | `((?=abc)z)` | 0.4459 | 0.1841 | 1.0000-1.0000 | 1.0000-1.0000 | 1.0000-1.0000 |
| 200 | `(?>(?=abc)z)` | 0.4431 | 0.1978 | 1.0000-1.0000 | 1.0000-1.0000 | 1.0000-1.0000 |
| 202 | `z(?=ab\|cd)` | 1.0721 | 0.2820 | 1.0000-1.0000 | 1.0000-1.0000 | 1.0000-1.0000 |
| 216 | `z(?=(a))` | 1.0845 | 0.2488 | 1.0000-1.0000 | 1.0000-1.0000 | 1.0000-1.0000 |
| 223 | `z(?=a(?!b))` | 1.0780 | 0.2488 | 1.0000-1.0000 | 1.0000-1.0000 | 1.0000-1.0000 |
| 257 | `(?*abc)z` | 0.4431 | 0.1978 | 1.0000-1.0000 | 1.0000-1.0000 | 1.0000-1.0000 |
| 258 | `z(?*abc)` | 1.0497 | 0.2473 | 1.0000-1.0000 | 1.0000-1.0000 | 1.0000-1.0000 |
| 262 | `((?*abc)z)` | 0.4459 | 0.1841 | 1.0000-1.0000 | 1.0000-1.0000 | 1.0000-1.0000 |
| 263 | `(?>(?*abc)z)` | 0.4431 | 0.1978 | 1.0000-1.0000 | 1.0000-1.0000 | 1.0000-1.0000 |
| 265 | `z(?*ab\|cd)` | 1.0721 | 0.2819 | 1.0000-1.0000 | 1.0000-1.0000 | 1.0000-1.0000 |
| 279 | `z(?*(a))` | 1.0845 | 0.2488 | 1.0000-1.0000 | 1.0000-1.0000 | 1.0000-1.0000 |
| 286 | `z(?*a(?!b))` | 1.0585 | 0.2488 | 1.0000-1.0000 | 1.0000-1.0000 | 1.0000-1.0000 |


## CLOUD RUNS

PENDING
