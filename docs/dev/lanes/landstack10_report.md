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
