# posmass: the compile cost of a long literal

Lane posmass (opus), 2026-12-22, branch lane/posmass cut from main 263ee2b6f. Plan row [FACTS-POSMASS].

## Summary

At 16,384 bytes a long literal now compiles with 3 to 29 times fewer instructions on nine of the ten census witnesses, and no witness got slower at any size. The three functions the row named were still 75-90% of the compile, but the cost was linear, not superlinear: about 1.15 million instructions for every literal byte. The necessary-run walk compares its candidate runs four times per byte, and each comparison scanned up to 64 position sets, 256 members each, again. Each set is now scanned once per walk.

One quadratic step stood behind it on literals that get a DFA: the cover's liveness pass (`kn_liveness`) read every state again for each live state. It now follows each edge once.

The output comparison over the whole corpus and the bench patterns is queued, not read. A 23-pattern sample moved nothing.

## Census on main

`posmass_evidence/census.py`, `perf stat -e instructions:u`, millions of instructions for the whole compile; all sizes are in `posmass_evidence/census.txt`. The `after` columns are the final binary. (R) is a refusal for size, the same before and after.

| witness | 4,096 before | after | 16,384 before | after | factor at 16,384 |
|---|---|---|---|---|---|
| `a` x n | 6,427 | 1,551 | 23,968 | 4,419 | 5.4 |
| `a` x n, `--engine=vm` | 5,103 | 227 | 20,255 | 706 | 28.7 |
| varied literal | 5,263 | 861 | 59,049 | 5,557 | 10.6 |
| varied literal, `--engine=vm` | 4,697 | 294 | 18,650 | 819 | 22.8 |
| `(?<=a{n})x` | 1,147 | 1,124 | 72 | 49 | 1.5 |
| `(?<=` varied `)x` | 4,646 | 249 | 18,557 | 695 | 26.7 |
| inside an alternation | 5,673 | 1,271 | 78,454 | 24,964 | 3.1 |
| inside a loop body | 5,768 | 1,366 | 19,930 | 2,083 | 9.6 |
| `-e utf8` letters | 6,732 | 1,123 | 71,235 (R) | 3,886 (R) | 18.3 |
| `(?i)` literal | 5,336 | 955 | 96,748 (R) | 7,667 (R) | 12.6 |

- Who paid (n = 4,096, varied): `pcrec_find_pos_mass` 45%, `pcrec_req_cube` 18%, `__popcountdi2` 17%. By callgrind at n = 2,048 under the VM, the run comparison is the caller of nearly all of it (`rn_scan_mass`, `rn_content`, `rn_more_info`).
- The row's `(?<=a{16384})x` witness has moved: the counted form no longer reaches this code at that size. The spelled-out lookbehind does.
- `cc_anchored` (`kn_liveness` inlined) was 8% at n = 2,048, varied, default engine, and 29% once the first fix was in.

What pays now, not touched here:

- `make_state_plain` (src/ir/dfa.c, lane subsetwide's file): 60% of `a` x 16,384, and 66% of `(?<=a{4096})x`, which still grows by 3.3 from n = 4,096 to 8,192.
- `anf_list` (src/opt/altnf.c, lane altboundfix's file): 32% of the alternation witness at n = 4,096 after the fix. The same witness at 16,384 still costs 25 billion instructions.
- The kit's window search: a constant, not growing with n.

## What was built

1. **The position table** (src/facts/req.c, `RnPosTab`, `rn_pos_row`): a set's information and mass, computed the first time the walk asks and looked up by address after. A run's sets are arena-owned and never written once built, so within one walk an address names one value. The table is arena-owned and doubles when half full.
2. **The content row** (`rn_content`) passes over equal positions before it builds their covering cubes, so a comparison scans at most one pair.
3. **The scan mass** (`rn_scan_mass`) is the least mass in the run, read off the table. The pick it used to ask returns a position of least mass; its tie rule only says which one.
4. **The cover's liveness** (src/gen/known.c, `kn_preds`, `kn_liveness`) walks predecessor lists. This is the second half of [COVER-WALK-DEPTHS], whose row is updated; the depths half is still open.

Walks that ask a per-position question, by grep over src/ (`pcrec_find_pos_mass`, `pcrec_find_pos_pick`, `pcrec_req_cube`, `pcrec_req_info`, `rn_count`):

| site | asked | bound |
|---|---|---|
| `rn_info`, `rn_scan_mass` (req.c) | up to 8 runs of 32 positions per concatenation | FIXED: one scan per distinct set |
| `rn_content` (req.c) | up to 32 pairs per comparison | FIXED: at most one pair |
| `rn_admits`, `rn_put`, `rb_never_pos`, `rr_cat_set_side` (req.c) | when a position is built, joined or narrowed | a fixed number per position |
| `rn_common_head`, `rn_common_tail` (req.c) | per alternation branch | 32 positions per branch |
| `pf_run_stated`, `pf_hex` (facts.c), `pcrec_req_pick` | per stated run | 32 positions |
| three sites in emit_dfa.c (`req_note_run`, the two-candidate pick, the masked test) | per emitted check | 32 positions |

PCREC_MAX_REQ_RUN_SCAN (32) already caps how much of a literal a run keeps; the waste was asking again about those 32.

No spec change and no abi event: nothing a caller sees is meant to move. `PCREC_WALK_TRACE=1` prints two more `WALKWORK` lines, `runpos` and `live`.

## Movers

None found so far: 23 triples sampled across the population (every 1,500th), exit code, stdout and stderr identical, highest instruction ratio 1.0011. The full comparison is the `cmp` job below. It fails on one moved byte, one changed diagnostic or exit code, or one pattern over x1.05 instructions.

## Checks run

Run and green:

- Section 1f of tests/resource, extracted and run alone on the lane's binary: 8 of 8. The new witnesses measure 1 scan per position and 2 steps per state, x2.00 at twice the size. They fail on the base binary, which prints no such record.
- S4889, S4890 and S4891 planted by hand: each turns its section 1f witness red (212,584 scans for 512 positions; 36,412; 251,001 steps for 501 states).
- S4892 and S4893 planted by hand: each changes the output its detector reads (`ze.th` stamps `th`; `\d{4}` reads `entry-const`, not `cover`). Their suites have not been run against them.
- `test-cloud-population` (the five rows are in shards), `check_sab_reach_arms.py --selftest`, `m6read_check_sab_anchors.py`, and field validation of the five new rows.

New: S4889-S4893 (S4894-S4896 unused), three section 1f witnesses, and `[facts-tie-min]` in run_facts_checks.sh, because the existing tie witness `abcd.efgh` reads the same under the wrong rule. S3713 and S3715 were re-anchored for a changed call; their plants are the same.

## STATE AT HANDOFF

STATE: stopped (only queued runs are left)

- Built and committed; all validation beyond the list above is queued. Rulings file `docs/dev/lanes/posmass_rulings.md`: no entry applied.
- `make strict` is green (queue job `posmass-b202612221035263666274.strict`).
- Queue owner posmass; every job is an independent batch on the frozen binaries `$PCREC_TMPDIR/scratch/posmass/{base,new}/pcrec` or on this worktree, so do not edit its sources until they end.
- A fresh agent reads each verdict with `scripts/boxqueue state KEY`; `cmp` ends with a `CMP DONE` line.

OWED: posmass-b202612221035253665814.cmp (output identity and the x1.05 cost bound: corpus and bench, default, VM, utf8)
OWED: posmass-b202612221035263666720.suites (13 make sections: core, codegen, registry, resource, kitproof, rxtsource, startset, findings, and the document and shard checks)
OWED: posmass-b202612221035263667184.sweepdef (emit_sweep.py, default streams)
OWED: posmass-b202612221035263667642.sweeputf8 (emit_sweep.py, `-e utf8`)
OWED: posmass-b202612221035263668090.mechnew (S4889-S4893)
OWED: posmass-b202612221035263668603.mechold (S3713 S3715 S474 S461 S448 S329 S294 S4821)
