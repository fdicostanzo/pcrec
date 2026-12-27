# r62build — kit R-62 built: B-walk-table, the window search's byte walk reads a table (2026-12-27, opus)

Brief: the manager's LANE r62build (R-62, build go D238; main's verdict LAND AT 6). Branch lane/memfn-r62,
cut at 96267facc, origin/main 7b3e11779 merged in (a clean merge: main changed no compiler source after the
base). Rulings applied: docs/dev/lanes/r62build_rulings.md R1-R4.

## Summary

- A new row, **B-walk-table**, in the search renderer table, above B-walk, on E-find's WALK. It takes the
  site where the stop's test takes **six written compares or more** (`kit_set_cmps`, the count
  `kit_set_test` writes) and pcrec offers no table for the stop. It writes a 256-byte stop table at file scope
  and walks with its own cursor:
  `{ size_t H_k = H_c; while (H_k + d < H_n && !H_st[H_s[H_k + d]]) H_k++; H_c = H_k; }`.
  Three to five compares keep B-walk, unchanged.
- The text equals loopmend's timed text (`arms.py`, docs/dev/lanes/loopmend_evidence/) byte for byte: 170/170
  patterns of the bundle and 315/315 of the whole population, with 0 differences
  (`r62build_evidence/textcheck_*.txt`).
- Deny `--memfn=no-byte-table` (memfn/src/options.def, MF_OPT_DENY). It restores BASE's bytes on every arm
  (see "Base vs tip"). PROGRAM-ONLY under D207: abi stays 121.
- The search renderer rows now take a predicate (context `ren_x {site, plan}`). The tables' self-check
  (`wf_ren_check`) refuses a predicated E-find row that has no unconditioned row of the same frame and keys
  below it, so no predicate can leave a site with no row.
- Spec: docs/spec/tuning.md §2.64 (new), docs/spec/registry.md §6¶8a (the deny row; the `memfn` floor 20 -> 21).
  Card: memfn/data/cards/kit-grid.tsv ver 10 `walk_table` (D176; the loopmend bundle as it stands, MEASURED).

## Commits

On lane/memfn-r62, over origin/main 7b3e11779 (the WIP history, with its merge of main, is kept on the local
branch `r62-wip`, 0 tree difference apart from the pin):

- d38508cda run_finder.sh: carry main's BSD-sed fix (rulings R4; main's line, its own commit).
- b619eaff5 **R-62: B-walk-table** — THE landing commit (D207 same-commit rule): the kit's byte move, the deny
  row, the registry floor, the spec hunks, the card, the G2 stream, every pin and S5750-S5759.
- 1fc70426d the identity gate (B) SELF-PINNED to b619eaff5 (FILEPIN, ABASEPIN; abi 121).
- 7c5808f22 the report, its evidence, the history index line.
- 152a93640 merge of origin/main 5128e5c23 (rulings R5; run_finder.sh:70 resolved to main's line; no compiler
  source or corpus file changed on main's side), then this report's final commit.

## Floor 6 census

The rule's census (loopmend_rule.md, its population pop_all.tsv): 31 patterns at 6, 64 at 7 or more.
The kit's row moves exactly those 95 and no other (textcheck over pop_all.tsv: moved 95, 2-5 unchanged 220).

Corpus, emit_sweep's own population (8924 argv rows of the merged tree), BASE vs TIP: every row with a
window byte walk of 6+ written compares and no offered table moves. Each one moves to BASE's text with
arms.py's loop in place and arms.py's table at file scope. Every other row is byte-identical
(`r62build_evidence/corpus_census.py`, `census_*.txt`):

| level | rows | moved (all at 6+, text exact) | walk sites at 2-5 (unmoved) | bad |
|---|---|---|---|---|
| default | 8924 | 293 (99 at 6, 194 at 7+) | 322 | 0 |
| x86-64-v3 | 8924 | 293 | 322 | 0 |
| x86-64 | 8924 | 293 | 322 | 0 |
| armv8-a | 8924 | 293 | 322 | 0 |

## Pins moved

Found by running them, BASE (git archive 7b3e11779) against TIP (git archive 42185f0d1). Both are exports,
built clean with gcc-16 on the Mac.

- test-codegen, test-rxtsource, test-registry, test-memfn-n2sample, test-memfn-rows: no pin moved. Failure
  lists are identical BASE vs TIP (codegen 37 = 37, rxtsource 2 = 2, the Mac's host lines; the others are
  green on both sides). SABCOMPILE: 2498 plant rows (+10, all compile), 3 red on both sides.
- tests/memfn/pins/arms.tsv: no row moves (run_arm_pins.sh 407/0). No fixture site has a 6+ walk.
- Moved by hand, each found by its check:
  - tests/memfn/decider_census.py HITS 79 -> 81 and MEMBER_COUNT 84 -> 85, with
    tests/memfn/decider_census.tsv's `unconditioned_below` (excluded: the self-check's helper);
  - tests/memfn/purity_rows.tsv: RB_WALK_TABLE (new) and RB_WALK are REACH, through the self-check;
  - tests/memfn/renderer_rows.tsv: the B-walk-table row;
  - tests/ci/cloud_axes_shards.tsv: the two new axes cells, `memfn reach cell byte-table default|simd`;
  - tests/ci/cloud_mech_shards.tsv: S5750-S5759 (cloud_reweight, cloud_population green).
- The identity gate (B), tests/codegen/run_recursion_identity.sh: FILEPIN and ABASEPIN SELF-PINNED to the
  landing's src commit b619eaff5 (commit 1fc70426d); the manager re-pins to the landing merge.

## Conditions from r387

1. **The stop offset below 0 (ACCEPTED, rulings R1).** No WALK, and so no B-walk-table, can have its stop
   below the candidate today. T-FIND's R7w requires SF_SPAN0 (memfn/src/finder.c, the fd_rows entry "R7w").
   `set_facts` (finder.c) returns before SF_SPAN0 for any set stop at `off < 0`. The test is:
   - G2's walk-table stream (memfn/tests/g2/g2_win_gen.c, "THE WALK-TABLE SITES"). Of its 400 sites, 104 have
     the stop at -1 or -2, and their answers are checked against the scalar reference (0 failed);
   - the census pin `neg_walk` at EXACTLY 0 in memfn/tests/run_g2_win.sh. A future reach turns it red.
   Reach command: `CC=gcc-16 bash memfn/tests/run_g2_win.sh`, line `g2_win_gen: walk-table ...
   neg_walk 0 neg_other 15 neg_frame 89`.
   **Finding for main:** the row's `H_k + d` text for d < 0 is unreachable and gets no timing. It becomes
   reachable when a T-FIND row takes WALK without SF_SPAN0, or when `set_facts` grants span 0 to a stop below
   the candidate. That change must time the K - d text first.
2. **The slower cells' causes** (rulings R1). Arms, made by `r62build_evidence/mkvar.py` from the bundle's
   programs: K (B-walk), R (B-walk-table), RC (B-walk's compares with R's own cursor), RT (R's table with K's
   cursor). Changing ONE thing: K -> RC is the cursor alone; K -> RT the test alone.
   - **gcc (the Mac, gcc-16): RUN BY THE KIT, READ HERE; VOID AS A CAUSE CHECK.** The kit ran the exact command at
     09:42 on a quiet Mac (load 2.51 before, 2.55 after; `r62build_evidence/cause_run_kit/run.log`, 280 lines in
     `result.tsv`, rc 0). Its 6 s is right: drv calibrates each batch to at least 1 ms (MIN_NS 1e6, REPS 5, the
     bundle's own shape; the k column, 32-256, is that calibration), so my "~3 min" estimate was wrong, not the run.
     Medians over 35 rounds:

     | cell | K | R | RC | RT | R/K | RC/K | RT/K | R/K per round, q10-q90 |
     |---|---|---|---|---|---|---|---|---|
     | `[aeiou]\b` near (ns/byte) | 1.699 | 1.627 | 2.747 | 1.936 | 0.96 | 1.62 | 1.14 | 0.91-1.44 |
     | `(?m)[A-Za-z0-9]$` short (ns/call) | 30.88 | 19.73 | 36.22 | 37.63 | 0.64 | 1.17 | 1.22 | 0.56-1.06 |

     The loss to be explained (R/K 1.19 and 1.11 in the loopmend Mac run) does not appear; the spread between
     rounds is wider than any effect, and the four arms carry no K2 null. They also contradict a single cause:
     the own cursor speeds the table (R/RT 0.84, 0.52) and slows the compares (RC/K 1.62, 1.17). That is the
     signature of code placement, not of the test or of the cursor. No cause is assigned to the gcc cells; a
     check that could assign one needs a K2 null arm and the bundle's layout control, and is not owed by R-62
     (r387: "None of them blocks the build").
   - **clang (x86-64), static (clang -target x86_64-apple-macos13 -O2 -S, `r62build_evidence/cause/n115.x86.*.s`),
     `[[:xdigit:]](?!\w)` (n115, x1.25 on Zen 4):** K and RC are byte-identical, and so are R and RT. The cursor
     changes no instruction under clang, so the loss is not the cursor. K -> R changes two things in the machine
     code:
     - the stop test: clang folds K's six compares into two range tests with a branch each (`c-58 > -11`,
       `(c & ~32) - 71 > -7`); R is one table load and one branch (fewer instructions: 21.29 a byte against 25.40
       on Zen 4);
     - the table's address takes a register (a `pushq %rbx` in the prologue). (CORRECTED by lane r62fix, from
       main's r62cause_report.md: this line said the next-byte `\w` test after a stop "is compiled differently";
       that is WRONG. K has the same instructions for that test, with other registers. The clang loss sits on that
       test's upper-case jump, `c - 58 > 36`, which both forms have, and comes from an 8 KB random text read over
       and over, which the predictor learns by heart, K's extra digit jump helping it; on 4 MB that does not repeat
       the table form misses 0.148 a byte against K's 0.306. The gcc cell `[A-Za-z0-9]\b` on `near` (1.143) is code
       placement. r387 condition 2 is MET, main, 2026-12-27.)
     Zen 4's counters put the loss in mispredicted jumps (0.02-0.03 a byte against 0). Under clang RT is R and RC
     is K, so no one-change arm separates the two; where the misses sit has to be read from a profile:
   - **OWED, owner main (a job for the Linux box; not run here; DONE as main's r62cause, see the correction above):** on the dev box, with the bundle
     (docs/dev/lanes/loopmend_evidence/bundle) and `r62build_evidence/{cause.sh,mkvar.py,cause/n115.c}`:
     (1) `ROUNDS=35 bash cause.sh BUNDLE CAUSEDIR OUT "n115:near:clang"`. Expected: RC/K = 1.00 within the null,
     and RT/K = R/K (about 1.25), since the machine code is the same. (2) `perf record -e branch-misses` on drv over
     the R and K objects, then `perf annotate`. If the misses sit on the table load's branch, the cause is the
     test itself: a stop every few bytes makes the one branch unpredictable, where K's two range branches split it
     predictably. If they sit in the next-byte `\w` test, the cause is that test's new form, and a fix belongs to
     that test's text, not to the table.

## Sabotage

S5750-S5759 (tests/mech/sabotages/). The detector is g2win, except S5756's (memfnfinder: the purity reach).

| id | plant | Mac reading |
|---|---|---|
| S5750 | the table inverted | cloud |
| S5751 | the cursor not handed back | cloud |
| S5752 | the bound `<=` | cloud |
| S5753 | the floor one higher (7) | ANOMALY on the Mac: 5 fail against the clean tree's 2 (see below) |
| S5754 | the floor one lower (5) | cloud |
| S5755 | the offered table not read | cloud |
| S5756 | the self-check's rule removed | **DETECTED** (memfnfinder:2fail/29015pass, run at 42185f0d1) |
| S5757 | `byte-table` not read | cloud |
| S5758 | the define not written | ANOMALY on the Mac: 46 fail (the generator's table check); DETECTED, not COMPILE-CATCH |
| S5759 | every range counted as one compare | cloud |

Every g2win arm reads ANOMALY on the Mac: run_g2_win.sh is red on the CLEAN tree there, at BASE as at TIP
(`floor default loops report: 5 < 7`, `floor head 64 loops report: 5 < 7`, the same counts on both sides;
`r62build_evidence/g2win_h64_*.txt`). That is a Mac host line, not R-62. The g2win rows read on Linux:
the one cloud mechrows run below.

S5756: the Mac first read it as ANOMALY. run_finder.sh relabelled its sections' counts with a basic-sed `\|`,
which BSD sed does not know (main's diagnosis). The fix is carried in this branch as main's line
(rulings R4); with it the row reads DETECTED.

Checks run: `bash tests/ci/cloud_population.sh` (all kinds hold), `python3 scripts/check_sab_reach_arms.py
--selftest`, `python3 -I scripts/m6read_check_sab_anchors.py` (all runner plants apply), `scripts/anchor_map.py` on the
moved functions. REACH_ONLY: the cloud suite's mech run measures every row's reach on Linux (the Mac's g2win arm
is red on the clean tree, so a local REACH_ONLY run would only read the host line).

## Base vs tip

| check | BASE | TIP | verdict |
|---|---|---|---|
| make strict | - | clean | green |
| emit_sweep default | - | 293 c-default movers + the `--list-axes` row; every other stream 0 | the row's sites only |
| emit_sweep x86-64-v3 | - | 293 + the row | the row's sites only |
| emit_sweep x86-64 | - | 293 + the row | the row's sites only |
| emit_sweep armv8-a | - | 293 + the row | the row's sites only |
| deny arms (`--memfn=no-byte-table` on TIP, 4 levels; c-default, c-vm, composition, stderr) | - | 0 movers at every level | deny restores BASE bytes |
| run_finder.sh (test-memfn-finder) | - | 29017 / 0 | green |
| run_g2_win.sh, head 64 | 18160 / 2 | 19769 / 2 | the same 2 (Mac host line) |
| test-memfn-g2, full | 70,249,053 / 10 | 70,249,054 / 10 | identical failure lists (the Mac's standing reds) |
| test-codegen / rxtsource / registry / n2sample / rows | 37 / 2 / 0 / 0 / 0 fails | the same | identical lists |

After merging main 5128e5c23 (rulings R5; BASE3 = git archive 5128e5c23, TIP3 = git archive 152a93640): make
strict clean; emit_sweep default and x86-64-v3 move the same 293 artifacts as above (the mover lists equal),
plus the `--list-axes` row; the census is exact (293 moved-ok, 0 bad); test-codegen 38 = 38 and test-memfn-g2
10 = 10 (70,249,053 / 70,249,054 passed), identical failure lists.

## Cloud runs

Dispatched on 152a93640 (the code-complete merge; the commit after it changes only this report), owner kit,
not waited on. Proof: `git ls-remote origin 'refs/heads/cloud/kit/*'` lists all eight branches at 152a93640.

| kind | branch | run id |
|---|---|---|
| test | cloud/kit/test/r62-152a936 | 52125244713 |
| axes | cloud/kit/axes/r62-152a936 | 52125249972 |
| ubsan | cloud/kit/ubsan/r62-152a936 | 52125252890 |
| asan | cloud/kit/asan/r62-152a936 | 52125257053 |
| mech (full, reach included) | cloud/kit/mech/r62-152a936 | 52125260932 |
| recidentity (the gate (B) at the self-pin) | cloud/kit/recidentity/r62-152a936 | 52125264662 |
| growth | cloud/kit/growth/r62-152a936 | 52125268241 |
| mechrows S5750-S5759 | cloud/kit/mechrows/r62rows.rows.S5750_..._S5759 | 52125273168 |

Expected: S5750-S5759 DETECTED (S5756 already DETECTED on the Mac). On Linux the g2win clean tree is green, so the
g2win rows measure there. The mech verdict counts S5756 like any row (rulings R4).

## Charter vs committed

| the brief asked | committed |
|---|---|
| B-walk-table as walk_table.md designs it, floor 6 | yes; walk_table.md's compare sum built as stated (U1's kit_pos_ranges is not on base) |
| program-only, abi 121, re-pins | yes; abi untouched |
| same-commit rule: byte move, pins, deny row, registry floor, spec hunks | one commit, b619eaff5 |
| r387 condition 1 | G2 case + census pin (above) |
| r387 condition 2 | MET (main, 2026-12-27; r62cause_report.md: clang's misses on the next-byte `\w` test's upper-case jump that both forms have, the gcc cell placement); the Linux job below was main's r62cause; gcc-16 Mac: run by the kit, void as a cause check (no loss reproduced; placement) |
| G2 against the scalar loop and a generated predicate space | yes: G2's own compare count (`wt_cmps`), its own stop sets, the driver's scalar reference |
| emit_sweep 4 levels + deny | all eight arms; movers exactly the 6+ sites, deny 0 |
| sabotage S5750-S5759 | 10 rows |
| cloud run, last act | the suite (7 kinds) + mechrows, ids above |

Not brought in: loopmend's tests/shown/search_loops.rxt (22 patterns). None of them reaches the row on BASE.

## STATE AT HANDOFF

- OWED: none (no box-queue job is left behind; the open items below each name their owner).
- Branch lane/memfn-r62 pushed. Its tip is the report commit over 152a93640 (cloud runs dispatched on that).
  Local backup branch `r62-wip`: the WIP history.
- Rulings file: the last entry applied is **R5** (merge main before delivery). R1-R4 are applied as well.
- Done: the row, its pins, the spec, the deny, the card, G2, S5750-S5759, eight sweep arms, the suites BASE vs
  TIP twice (before and after main's merge).
- Open:
  - the clang x86 profile job, OWED to main;
  - the cloud verdicts (they reach the kit as CLOUD-DONE);
  - code review r397 (the manager launches it).
- The manager re-pins (B) from the self-pin b619eaff5 to the landing merge.
- docs/summary/search_kit.md reads drift against tuning.md (§2.62 before this lane, §2.64 now): it is the
  manager's to refresh at landing.
