# suitefix — a CPU limit that went red on a slow cloud machine, and stale axes shard times (2026-12-29)

## Part 1: the alternation-factoring limit
- `stair 600` and `mstair 600` (tests/resource section 1g) are now judged by a count: `classeq` (intervals hashed or
  compared as classes enter the call), 1x to 3x the letters of the pattern. Clean: 718,796 and 756,717 (2.0x and 2.1x).
  Under S4813 (rests rebuilt per level) stair reads 85 million and under S4814 mstair reads 85 million.
- No counter was missing for K197. Nothing under src/ changed.
- The CPU limit is a runaway stop, 4 s raised to 8 s. Two faults have NO counter and only that stop sees them:
  S4815 (branch key hashed position by position in each pass: stair 29 s against 1.0) and S4816, which is K198 (a pass
  reads other widths: widths 11.4 s against 0.4). A counter for each would let the stop grow; it needs src/, your ruling.
  S4816 has only 1.4x margin over the stop on this box; a much faster machine could miss it.
- New row S5900: a split only looks its classes up again. No memory grows, so only the count line can see it.

## Part 2: the axes shards
- Table re-weighed from the median of seven runs (52047337933, 52176709456, 52217317713, 52250692507, 52269694505,
  52358871707, 52487347754). 20 shards became 24 and `max_parallel` 20 became 24 (cloud_kinds.tsv), so none queue.
- Before: predicted 60 min a shard, run 52487347754 took 79 to 147 min. After: predicted 72 to 81 min.
- Total unit weight 58,704 shard-s (old table) against 93,237 now.
- The growth is mostly ours and old: the table dated from 2026-11-11. The 83 units both measurements hold went 68,647 to
  112,139 runner-s (+63 %), corpus `^pattern` lines 6,482 to 9,527 (+47 %), and 61 units had no measurement.
  Recent change is small: 2026-12-27 to 12-29, 141 common units +3 %; the baseline on the same EPYC 7763 956 to 1,037 s.
  No per-CPU record of the November run is left, so machine against corpus is not separated for that span.
- Grew most (runner-s, November to now): window-search simd arm 771 to 1,937; no-window-search 758 to 1,917;
  -fno-prefilter-collapse 607 to 1,768; -fno-rev-end 671 to 1,722; no-cls-fold 670 to 1,711.
- `cloud_axes_check.sh`: 144 jobs and 46 passes exactly once. Mech table regenerated to hold S5900.

## Clock limits in tests/ with less than 3x headroom (dev box)
None found among those measured. Closest and unmeasured:

| limit | where | bound | measured | headroom |
|---|---|---|---|---|
| bench compile budget (not in make test) | tests/bench/run_bench.sh | 0.4 s | 0.114 s (its own comment) | 3.5x |
| `subset bits8 5600`, K7_CPU | tests/resource | 10 s CPU | 2.09 s | 4.8x |
| `altnf front60 4288`, K7_CPU | tests/resource | 10 s CPU | 1.86 s | 5.4x |
| measurement set of 48,000 | tests/resource | 2 s CPU | 0.32 s wall | 6x |
| ALTNF_CPU (after this lane) | tests/resource | 8 s CPU | 1.0 s stair | 8x |
| GENCPU / PCRECTIMEOUT / GENTIMEOUT per case | tests/lib/gen_timeout.sh | 10 / 20 / 60 s | not measured | unknown |
| `verify_rxt.py --file-timeout` | tests/rxtsource | 10 s wall | not measured | unknown |

The brief's figure for stair 600 is 2.2 s here; I measured 1.0 s. The cloud machine took over 4 s, so a slow runner can be
4x this box, and the two rows near 5x are the next candidates.

## Validation
- `make test-resource` on bd80ec2cf: 198 passed, 0 failed.
- Plants measured by hand (scripts/borrowtree): S4813, S4814, S4815, S4816, figures above.
- `make test-cloud-population` rc 0 after the table commits; `cloud_kinds.test` 21/0.
- S5900 local mech run at fe821460a: DETECTED (resource 2 fail, 196 pass), clean-tree arm green.
- Cloud, dispatched last and not waited for: mechrows S4813,S4814,S4815,S4816,S5900 and kind test, name suitefix, at the tip.

## STATE AT HANDOFF
- Rulings: none (suitefix_rulings.md empty).
- OWED: none
