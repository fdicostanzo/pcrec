# landstack10: six reviewed branches in one stack (2026-12-25, sonnet)

## Summary

- Stack on lane/landstack10, main merged in as of 533e0e4ac. Main was not written.
- **Not ready to merge: the corpus pins are not re-made** (job queued), so `test-rxtsource` and test-startset are red on this tip as committed.

| merge | commit | conflicts, and how they went |
|---|---|---|
| rangemem (r369) | a24a70d8b | none |
| backfloor (r371) | 8c161802a | pins, manifest, shard table: main's side, re-made later |
| k261 (r372) | 5b409a781 | known_issues: kept K262 open and K261's FIXED text; history: both; generated as above |
| main | 533e0e4ac | none (brings K263 and the r372/r374 files) |
| capu4d2 (r373) | 64656103f | fixcap_design: U4d-i from main, U4d-ii from the branch; captures summary merged by hand (cap 4096) |
| corpwalk (r374) | 54e2ef2b0 | shard table |
| shownpat (r374) | 6c25996a2 | history: both; generated as above |

- `make strict` rc 0 after each merge (plain `make` first each time). No `src/` conflict.

## Decisions

- **r372 F1:** `proved_start_scan` sees any write (`=`, `+=` and kin, `++`, `--`) in both stretches; fourth broken form in `[dfa-proved]`. W1 and W2 both go red (dfa-route, its floor, dfa-proved); the clean plant run is green there.
- **r374 F2:** unset-group subjects for `(a|ab)(c|bcd)?(d*)` and `(a)b(c|d)?` (the only two with an optional group or group alternation), a true near miss for the nine (the old text kept as an extra subject), a mid-text match for `([^a-z ])`. A script reads every block's near miss as `n`. **F4:** comment added.
- **Identity gate re-pinned** (FILEPIN, ABASEPIN) from 6c4366520 to 64656103f, the stack's last `src/` commit; abi stays 120.
- Changelog: one added Fixed entry (K260); K261 and U-F came with their branches. Five ledger lines.
- Mech shard table re-made (`cloud_reweight.sh mech`). Summaries re-read: captures_tdfa, search_kit, testing. Still drifted, main's: checkers_lookaround, pred_mapping.

## Checks run

| check | result |
|---|---|
| tests/shown through tests/harness/run.sh | 1129 passed, 0 failed |
| `AXES="--engine=dfa"` on tests/shown | 0 undocumented refusals, 0 mismatches (floor lines only, a file subset) |
| plan, doc, spec-history, CLAUDE.md `--all`, sabotage anchors, reach-arm, summary lints | green |
| cloud_population.sh | green after the reweight |

## State at handoff

- Rulings applied: R-1 and the BOX line of 16:01 (nice 19, at most 2 busy, heavy only through the queue).
- **Cloud, pushed at d3f34939f** (`git ls-remote`):
  - `d3f34939fe81392b77dbd4f1245722d349ef3215 refs/heads/cloud/main/mechrows/ls10rows.rows.S-U8_S300_S303_S465_S741_S5450_S5451_S5452_S5453_S5454_S5455_S5456_S5457_S5458_S5459_S5460_S5467_S5468_S5470_S5471`
  - `d3f34939fe81392b77dbd4f1245722d349ef3215 refs/heads/cloud/main/recidentity/ls10-recid`
- **OWED, box queue, in order:** `main-ls10-pins` (regen_pins, rxtsource and startset then d3; `--base 49bf07b9f`), behind the running mech job. Then `main-ls10-full` (`make -j2`, perfrun shape 2,1) and `main-ls10-recid`, both **held until the file `/var/tmp/pcrec-pcrec/scratch/landstack10/pins_committed` exists**, and only 02:45-17:00 (so from 02:45 on 12-26 if not started today).
- **OWED, next agent:** read `scripts/boxqueue state main-ls10-pins` and its job.log; explain every moved number by a branch (a LOSS exits 1 and is not written); apply the d3 `[RE-READ]` rule; commit; create the lift file; `scripts/lanecheck`; then `scripts/cloudrun --owner main --kind test|asan|ubsan` with the new sha, and paste their `ls-remote` lines.
- Shapes 2,1 follow the 16:01 ruling; widen them if the owner lifts it.

## Finish (ls10fix)

- **Cloud red fixed.** `[1d]` of run_cpset_structure.sh now admits, besides the `Ast **` array, the one statement `WideMade *m = pcrec_arena_alloc(&lc->cx->arena, sizeof *m);` (K260, r369). Red shown with a planted `Ast *x = pcrec_arena_alloc(...)` in a borrowed copy (`[1d]` FAIL; that copy was unbuilt, so check 4 also failed there). Whole script on the tree: 29 passed, 0 failed.
- **Sibling source readers, all rc 0:** scratch_builder, start_readers, tune_return, first_row, stmt_writer (both writer scans), cand_rows, axes_registry (by hand); run_search_pinned and run_cand_oracle (queue job `main-ls10-struct`, they sweep the corpus). Not run on the box: run_codegen_tests.sh (a whole `make test` section) and compound's check_derive (checks behaviour, not the text of derive.c); both are in the cloud `test`.
- **d3, failed compiles +5/+5/+5/+8: explained, main's reading holds.** Job `main-ls10-failset` compiled every distinct corpus pattern at 49bf07b9f and at the merged tree in the four cells: no pattern went from compiling to failing, none left. New and failing: five `(?<0>..)` patterns of tests/shown/refused.rxt in every cell; in utf8/c-vm also three documented `--engine=vm` refusals, `(*UCP)\bfoo` (tests/shown/words.rxt) and r371's two of tests/litscan/rev_floor.rxt.
- **Other moved pins, by branch.** 145 new patterns: shownpat 84 (tests/shown 82, known_fail 2), backfloor 27 (rev_floor.rxt), K261 23 (endmark/b3_rows.rxt), K260 11 (utf8/wide_share.rxt). d3 compiles are these less the failing ones (+140, utf8/c-vm +137 against the base). rxtsource and startset rows come from the same files (startset: +29, +203, +2, none lost). Census floor and member set grew, none lost.
- Re-pinned by `regen_pins.py --only d3 --accept-loss` (job `main-ls10-d3`); the four `[RE-READ]` hand notes of d3_floor.tsv rewritten and their marks deleted.
- **A second red the cloud showed, fixed here.** cloud/main/test/backfloor-r371 shard 11 (test-resource): the `a{5,25000}` witness pins 768067 bytes, and the reverse floor adds one line, `search_from = handoff_position;` (+36, r371 F5). The artifact at 49bf07b9f and at the merged tree differ in that line alone (and in the header's name). Re-pinned to 768103, the number that shard measured; test-resource itself was not run on the box. The `ls10b` runs at 1c9e83a3c predate the re-pin, so the three kinds were sent again as `ls10c`. The `ls10b` runs are left for main to cancel (the brief's cancel list did not name them).
- **Cloud** (`git ls-remote`), at 27bdc070360f (this report's later commits are docs only):
  - `27bdc070360f3f8146d5297df07787a091fd5bf7 refs/heads/cloud/main/test/ls10c`
  - `27bdc070360f3f8146d5297df07787a091fd5bf7 refs/heads/cloud/main/asan/ls10c`
  - `27bdc070360f3f8146d5297df07787a091fd5bf7 refs/heads/cloud/main/ubsan/ls10c`
  - superseded, still standing at 1c9e83a3c: `cloud/main/{test,asan,ubsan}/ls10b` (GitHub runs 51853093894, 51853196114, 51853295902)
- Cancel requested for 51840000401 (test/rangemem-r369), 51839927664 (test/backfloor-r371), 51846185093 (test/capu4d2-r373); their red shards were read first: rangemem 6/18 = `[1d]`, backfloor 11/18 = the byte pin above, capu4d2 none.
- Box jobs `main-ls10-full` (running at this writing) and `main-ls10-recid` were released by the lift file; their verdicts are OWED to main.
