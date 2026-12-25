# sizereturn2: every `--tune` position asks the others (K244, second half; review r341)

## Summary

The first half asked `min-size` alone, by its name. Measured, three positions can be the only one that fits, so the list is `min-size`, `balanced`, `max-speed` (`TUNE_RETURN`, src/core/compile.c), tried in that order, the asked one left out. The note names the position that fitted.

| only this position fits | witness (`-e utf8`) | sizes in bytes of C source |
|---|---|---|
| `min-size` | `(?:\p{L}{1,50} ){3}` | the first half's |
| `balanced` (and `speed`) | 72 classes `[\p{L}\x{2190}]`.. (r341 F1) | 847,587 against 1,003,923 |
| `max-speed` | 47 classes of every third character from U+0100 | 988,799 against 995,486 |

`size` and `speed` need no run of their own: `size` never writes less than `min-size`, `speed` never less than `balanced`. tests/core/tune_return_check.py argues it cell by cell from `TUNE_TABLE` and the class-form rows and goes red for any new cell, value, row or reader of the position. Measured: 5,016 corpus rows, `size` under `min-size` 0; `speed` under `balanced` 8, at most 6 bytes, all the `TUNE` stamp of a compound's part.

**R-1.** (1) Only the two limits on emitted bytes count something a cell can move. VM nodes, replication product and slots do not: 3,953 programs, 4,065 unroll cells, five positions, 0 counts moved. The fact is stated once, on `RunEnd`; such a refusal is not asked again. (2) Cost below. (3) The retries no longer run in the two `altnf_cost` tests, so they are unchanged. CPU seconds:

| | main | first half | now |
|---|---|---|---|
| `stair 600` | 1.84 | 3.79 | 1.84 |
| `mstair 600` | 1.32 | 2.89 | 1.46 |

**F7, cost.** 168 refused patterns at `speed` (four runs): at most 5.3 times main; the slowest, `(?:C1|..|C900){1,3}x` over wide classes with `-fno-altcls-merge`, 33.8 s to 137.6 s of CPU. At a listed position it is three runs. Where the time goes (callgrind, one run at the default, 500 classes): the required-byte walk (src/facts/req.c) 50%, the class partition (`pcrec_clskit_partition`) 31%, UTF-8 lowering 10%. The walk is a fact of the pattern, so sharing it between runs would save about half, but facts live in the attempt's arena: not a small change. A finding, not done.

## Decisions

1. The hunk in compile.c goes a little past the brief's three sites, for R-1: `RunEnd` (`RUN_OVER_BYTES`), `size_run_end`, and its two calls in the landing and in `FIT_REFUSE`. Lane onecause meets these.
2. `raise_any` decides: some attempt would have shipped but for a byte limit. A pattern the node limit refuses at every unroll factor is not in it.
3. F5: the prefilter sweep's arm read RED on a later-run artifact (72 classes at `min-size`: `size-cap-retry`, prefilter `none`); it now accepts one whose compile printed the note. Census docstring and match_api.md §3.2 say the stamp alone does not identify a dropped machine.
4. The margin is 11 bytes, not 7 (the two stamps, any pair of positions).
5. False sentences corrected: tuning.md §2.17, §5.3, §5.5; limits.md §8.4; cli.md; findings.md; the guide; lib/pcrec.h; `compile_fitted`; the `size-cap-retry` axis row (F4). K244's entry carries the root as OPEN: class-form rows price object bytes, limits count source bytes.
6. No `.rxt` row for the two new witnesses: the `max-speed` one is over 100 KB, the `balanced` one compiles directly at the default. §7 holds both artifacts byte for byte to the position that fitted.

## Checks run

| check | result |
|---|---|
| the critic's sweep, finished: all 837 cells of seed 1 (179 not valid under their flags; 658 thresholds, 6,329 sizes around them, five positions) | **0 uneven patterns**; 572 sizes fit only because a later run was made (positions served: `min-size` 1,385, `balanced` 132, `max-speed` 0) |
| corpus, every 6th pattern, both encodings, five positions, against main's build | 9,921 cells that compiled: 0 bytes moved; 855 refusals: 0 texts moved; uneven 1 before, 0 after |
| the first half's stepped families, 1 row in 7 (214) | 437 compiled cells: 0 moved; uneven 12 before, 2 after, both under `--size-cap=refuse` (ruled) |
| compile-time census, 27,912 triples | CPU seconds main / now: 25,021 rows that compile 153.9 / 151.9; 2,883 refused 10.8 / 26.2; 8 newly compile 2.0 / 4.4; slowest a refused word list, 1.96 / 5.45 |
| run_tune_dial.sh | 135 passed (every failed allocation of the second run, `malloc` and `calloc`, F3) |
| run_prefilter_collapse.sh; test-fallback-table | 72 passed; 191 passed |
| strict, test-core, test-cli, test-resource, test-registry, test-size | green |
| test-cloud-population (shard table regenerated), doc, plan, spec-history, claudemd, summary lints, sabotage anchors | green |
| S5345 to S5349, S5320 to S5325, each run by me | 11 of 11 DETECTED |
| by hand, a list without `max-speed`; one without `balanced` | red in both checks, each |

r341's plants: CALLOC is S5345, DRIVER1 is S5346, PROBE is S5347.

Not covered: the corpus and family comparisons are samples, not the whole population (the first half ran the whole; emitters are untouched here).

## State at handoff

- Last ruling applied: R-1.
- Main's: the full suite, in the cloud. test-codegen as a whole was not run here, only its three scripts above.
- Land before onecause. Evidence scripts: docs/dev/lanes/sizereturn2_evidence/.
