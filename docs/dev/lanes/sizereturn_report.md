# sizereturn: K244, no `--tune` position decides which patterns compile

## Summary

The fault is confirmed on 6cbedcd2e: `-e utf8 --features=all`, `(?:\p{L}{1,50} ){3}` compiles at `min-size` and is refused at the other four positions.

Fix: a compile refused for its SIZE at any position but `min-size` is run once more, whole, with only the position replaced (`compile_fitted`, src/core/compile.c, around the unchanged attempt loop `compile_driver`; all six library entries go through it). Every cell of the dial moves at once; nothing names a cell or a wide class. If the second run fits, it ships; if not, the first refusal is the answer.

The artifact is `min-size`'s but for two stamps (ruling R-1a): `<PREFIX>_TUNE` keeps the position asked for, `<PREFIX>_ENGINE_SEL` reads `"size-cap-retry"`. One stderr line names both positions. No option, no new stamp, no `rx_info` field, no row in `--list-axes` (the text of the existing `size-cap-retry` row says it), no abi step.

### State from one run to the next

The second run is a second call of the driver, so every field of an attempt (arena, facts, fired rows, drops, deny keys, unroll choice, DFA memo, notes) starts fresh. What crosses:

| field | kept or reset | why |
|---|---|---|
| the caller's options | kept, position replaced | an explicit flag is the caller's in both runs |
| position asked for | kept (`CompileRun.asked`) | the stamp and the stderr line |
| "second run" mark | set | the analysis note is said once; the engine stamp |
| first refusal: text, offset, input | kept aside | it is the answer if both refuse |
| output, IR text, group count | rewritten by the run | a refused run ships nothing |
| findings record | second run's | as `--tune=min-size` writes it |

### Cost

Only a compile about to be refused pays. CPU time, best of 3: about twice the refused compile (seven shapes, 1.93 to 2.03 times), and 2.76 times for `cnt5@4`, where `min-size` runs the unroll ladder and the default does not. The slowest measured, `(\p{L}{1,80}) \p{Lu}` in utf8, goes from 5.3 s to 10.2 s. limits.md §8.4¶5 says so.

## Decisions

1. **Explicit flags hold in both runs** (tuning.md §5.5¶3a, a new sentence: the spec was silent). A pattern only such a flag makes too large is refused at every position.
2. **Not under `--size-cap=refuse`** (§5.5¶3b): limits.md §8.4¶3 says it asks for the refusal instead of a slower artifact. So under that switch alone the positions still differ. The wide-class design's §9 bullet runs the return there; that bullet needs changing, or this does.
3. **Size refusals only.** No dial cell is read before the machines are built, so none can move a DFA or NFA limit today. If a wide-class cell does, `FIT_L_OVERFLOW` joins the test in `case FIT_REFUSE` (the comment on `RunEnd` says so).
4. **R-1, point by point.** (a) The old spec did not say which position the stamp names, so there was nothing to stop on; done as ruled. `size-cap-retry` had to come ahead of `collapsed-prefilter`: 80 of the 81 newly compiling rows would otherwise read that and say nothing of the return. What it hides is still in `_ENGINE_WHY` and `_VM_PREFILTER_LANG`. `"forced"` and `"declined-lookaround-dfa"` still win, as they do over the size ladder. (b) The analysis note is printed once (S5324). (c) A compound's part has no second run: its refusal only declines the compound, and a return there would change artifacts that compile today. (d) A failed allocation in the second run reads "out of memory" (S5323).
5. **A margin of 7 bytes is left.** The two stamps can be 7 bytes longer than `min-size`'s and count toward both emitted-size limits, so a pattern whose `min-size` artifact is within 7 bytes of one can still be refused elsewhere. A quoted size (`size cap retry, exact N > cap`) differs by as much. That follows from (a); §5.5¶2 states it. None of the measured patterns is there.
6. Existing rows S4789 and S907 are re-aimed on the new text (anchors checked, not run). run_fallback_table.sh's five refused sequences now list both runs' rows.

## Checks run

Final code is f9b94bafe; the reference is 6cbedcd2e.

| check | result |
|---|---|
| corpus, 6,463 distinct patterns, both encodings, five positions (`sweep.py`) | 59,184 cells that compiled before: 0 bytes moved; 5,430 refused in both: 0 texts moved; uneven patterns 4 before (the new `.rxt` file's), 0 after |
| 1,499 rows of stepped shapes and growth cells times flag sets, five positions (`pool.py`) | uneven 101 before, 20 after, all 20 under `--size-cap=refuse`; 3,021 cells that compiled before: 0 moved; 81 rows newly compile: 80 are `min-size`'s bytes but for the two stamps, 1 also quotes a size 2 to 7 bytes larger |
| `scripts/emit_sweep.py`, final code | `--tune=-2`, utf8 and byte: 0 artifacts moved in every stream; 4 rows of the new `.rxt` file in the facts stream now compile; 1 dump moved, the `--list-axes` text of `size-cap-retry`, which I extended. Each pass ends rc 1 for those and for `--extra` arms having no pinned floor. The other eight passes are OWED (below) |
| the same on the build before R-1 | -2 and 0 in both encodings and +2 in utf8: no pattern that compiled moved; the new file's 4 patterns compile, and at +2 under `-fprefilter` so do 2 corpus patterns refused before, `(\p{Xwd})x` and `x(\p{Xwd})y` |
| answers of the new artifacts | tests/size/tune_return.rxt, 4 patterns, 39 cases, expectations from libpcre2: 39 passed |
| `run_tune_dial.sh` | 127 passed, 0 failed; new §7: 7 patterns only `min-size` fits, 56 large shapes, 1 corpus pattern in 20 (`TUNE_EVERY=1`: all), 8 failed allocations |
| §7's Python check on the unfixed compiler, before R-1's stamps | 3 passed, 13 failed |
| S5320 to S5325, each run by me on f9b94bafe | 6 of 6 DETECTED |
| `make strict`; test-fallback-table (191), run_size_term.sh (121), test-registry, test-cli | green |
| test-rxtsource (311), test-startset | green, on the build before R-1 |
| `--engine=dfa` axis on the new `.rxt` | 0 undocumented refusals; the axis's own population floors do not apply to one file |
| test-doc-lint, test-plan-lint, test-spec-history, test-claudemd-size, test-cloud-population, sabotage anchors | green |

Not covered: no witness for a compound's part (4c), and none for a second run under a named engine (the `"forced"` value); both are by reading. At the default flags the corpus held no pattern that shows the fault before tune_return.rxt.

## State at handoff

- K244 is marked FIXED in known_issues.md, with the 7-byte margin and the `--size-cap=refuse` exception.
- Owed: eight `emit_sweep.py` passes (-1, 0, +1, +2, both encodings), running as I end; read `/var/tmp/pcrec-pcrec/scratch/sizereturn/es2.log` for ten `rc` lines and no mover but the `--list-axes` text and patterns that were refused and now compile (tune_return.rxt's four; under `-fprefilter` a few more). `sweep.py` has already compared the `.c` output at all ten on the final code. Keep this worktree until it is done.
- Owed: the full suite (main's, in the cloud). `make test-codegen` was run only through the scripts named above.
- test-tune-dial grew from about 3 s to about 50 s at 3 jobs; the cloud test shard table still carries its old weight.
- Pins moved for the new `.rxt` file only (rxtsource, startset, d3).
- Evidence: `sizereturn_evidence/` (`sweep.py`, `pool.py`, `an.py`). Last ruling applied: R-1.
