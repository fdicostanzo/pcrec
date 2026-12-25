# lane ceiling3: K236, repairs from review r358 (2026-12-24)

## Summary
F1 to F10 and F12 are repaired as ruled on `lane/ceiling` (main merged first), a commit each; F11 is a line in K236. No corpus stamp moved and no other byte.

- **F1, F3** (one rule). An iteration that no length test stands in front of is on the stack beside the bytes that pay for the others. `RepOwn.tested` says it
  where the rung that emits the test is priced (`vm_counter_tests_each` is the counted rung's), never from the lever; `vm_hold_rep` has one `untested`.
- **F2.** `Cost` goes through a pointer. Worst depth family 331,264 bytes at depth 250 (`litcompound`; 908,816 before), budget as it was. limits.md 3.10 re-measured,
  but for its sentence on `bool-ops` at 210 levels.
- **F4.** `--harness=no-length-prune` moves a stamp only where a loop is priced by a test. **F5.** A wide class has its own arm in `vm_zero_calls`.
- **F6.** The search runs whenever a lookaround's body has a price per byte, broader than the patch: `{0,45}` stamps 30 or more at 100 frames, `{0,3000}` 1021 by default (1 before).
- **F7, F8.** The check runs `_match_caps`, `_match` and `_next`, starts 0 and 1, stamp-0 artifacts to 200 bytes, `-i` and utf8, and a fixed cell can bring its own text.
  Floors for the new populations. So no plan rows.
- **F9.** Ten fixed cells for the cycle price and the calls, rows S5422 to S5430; the cut loop's `peak` is held by the cells of F1 and F3 (S5420).
- **F12.** `cost_charge` puts a node's own entries into both tallies at seven places. An alternation's frame stays two statements: the static tally counts one a branch, the held one one in all.
- **Rows.** S5419 to S5430 new; S87, S95, S154, S1972, S5370, S5371, S5401 to S5409 re-anchored.

**Terms still green when dropped (F9, a list as ruled):** `cursor_frame`, `scan_frames`, `scan_peak`, `give_back`, `k128_once`, `k128_each`, `call_deliver`, `tail_cut_mark`, and
the fixed-byte credit (its loss only lowers a stamp). And one of the cycle price: `shut`, what an open activation has not written yet. Too large by 2 or by 5
it never gave up in over 100 cells tried; where the calls consume little, the price of a finished activation covers it. I did not prove that no witness exists.

## Decisions
1. For main: one free sabotage id would give the cell of the finished activation's rounding (`TREE` in ceiling_check.py) its row; it is red by hand.
2. For main: S5257 now goes red in the `ceiling` arm too, through give-ups; its row runs `vm` only, as before.
3. The critic lens on struct growth is in critics.md.

**ARCHITECTURE NOTE.** No new seam. The price stays in `vm_cost`, now written through a pointer, one `Hold` an array. The one new fact, whether a
length test stands in front of each iteration, travels in `RepOwn` from the rung that emits the test to the table of the ways out of a loop. `cost_charge` is the only
way a construct's own entries reach the tallies, so a new construct is charged in both or in neither.

## Checks run
All at one process, on this box, before 01:00. Evidence scripts: docs/dev/lanes/ceiling3_evidence/ (each says how to run it).
- **Generated patterns: 10,100, 0 give-ups at or below a stamp, 0 answers that differ from libpcre2's** (`acceptance.log`; sha ec1b12c00, seeds 101 to 103,
  201 to 203, 301, 302). 3,600 have a linked call in a counted loop, 3,552 of them stamped over 1 (words of 1 letter and 10 lengths past the stamp).
  The same generator on the unrepaired tree (300 patterns, seed 1): red. Of the 2,000 with cyclic calls only 217 stamp over 1.
- `run_subject_ceiling.sh` on the final code: green, 148 s; 356 stamped over 1, 6.5 M answers equal to libpcre2's. The unrepaired tree fails all five cells of F1 and F3.
- Corpus, default and VM, 12,948 compiles against the unrepaired tree: 0 stamps moved, 0 other bytes, the last time after F12.
- Shard 17's identity (`noprune.py`, 6,474 patterns): 0 differ (39 before). Shard 6: `run_wclass_census.sh` 25 passed, 0 failed (after F6).
- Stack, every depth family at 250 on the final code: none over budget, none under the 1.2 margin (worst 1.33).
- Rows S5419 to S5430, S5370, S5371 and S5400 to S5411: each applied by hand to a copy, red in the fixed cells.
  NOT through the matrix: figures of S5419 to S5430 are PREDICTED. S87, S95, S154 and S1972 were re-anchored and not run.
- `make strict`: NO verdict. It ran once at c6d57da92 with only its times kept; the push gate then refused it as STALE (`build/` older than its sources).
- Green: sabotage anchors 0 stale; `cloud_population.sh`, reach-arm lint, doc lints green.

## State at handoff
All committed on `lane/ceiling`; no job of this lane runs or is queued. The five cloud runs are NOT dispatched: the push gate wants a fresh build, and the quiet
window began at 00:58. OPEN, from the worktree root, once 290, 295 and 297 are gone:
- `make CC=gcc && make strict`
- `for k in test asan ubsan recidentity mech; do scripts/cloudrun --owner ceiling3 --kind $k --name ceiling3 --ref $(git rev-parse HEAD); done`, then `git ls-remote origin 'refs/heads/cloud/ceiling3/*'`
No `make test-*` section was run here, by the box line. For main: the runs' verdicts, the abi number, the changelog line, a code round.
