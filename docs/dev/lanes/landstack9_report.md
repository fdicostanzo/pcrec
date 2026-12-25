# landstack9: one cause for a failed compile (K235) and the slow compiles (K158, K164), merged over main (2026-12-25, opus)

## Summary

- `lane/onecause` 74e14d9f1 is merged as 7c42a70c3 and `lane/slowuni` 8b60551de as e053021b4, over main 72bee4bf1. Main was not written.
- **No emitted byte, exit code or message moved**, in either merge: 0 movers in every stream of the sweep, byte and utf8.
- **Few corpus patterns make a compound, so I also made each one a branch of one** (`^#|(?:P)$`, alone and inside a group): 51,936 compiles against main, 0 moved. Again with five limits lowered, where more parts decline: 51,936, 0 moved. A planted fault (S5359's) shows up in that comparison.
- **Slow compiles: the gains hold on the merged tree** (table below).

## What main had added in the old form

| place | what it was | now |
|---|---|---|
| `ctx_raise` (src/core/compile.c) | main fits long messages and puts the prefix only into an internal error (K240), asked of `failed_internal` | same rule, asked of the cause |
| the end of a run | main's `RUN_OVER_BYTES` (K244) replaced the branch's `RUN_OVER_SIZE` | main's; the cause is written beside it, before the late ladder |
| S5315, S5345 (main's plants) | anchored in the old text | re-aimed |

- Raises added on main since the branch's base: only internal errors, which a part already passed on. No new limit is raised with `pcrec_ctx_fail`.
- **Captures step 3 lets a pattern with groups reach the compound walk on the DFA.** A part refused there for its groups would now refuse the pattern. I looked for one in the comparisons above (`--engine=dfa`, with a group around the whole): 2,675 byte and 2,673 utf8 compounds with a group, none refused.

## Compile cost, instructions, main and the merge

| witness | sizes | main | merged |
|---|---|---|---|
| `[\p{L}\p{N}]` x n, ASan | 8,000 / 16,000 | 38.7 / 110.3 G | 17.3 / 24.5 G (then 38.7 and 67.3 G at 32,000 and 64,000) |
| n different classes, VM | 1,000 / 2,000 / 4,000 | 272 / 667 / 1,882 M | 194 / 373 / 733 M |
| a cycle of n groups, last one settles first | 1,000 / 2,000 / 4,000 | 2,297 / 7,840 / 28,687 M | 678 / 1,351 / 2,701 M |
| `waves` (what K164 leaves open) | 1,000 / 2,000 / 4,000 | 2.9 / 7.5 / 21.5 G | 2.6 / 6.3 / 16.6 G |

The last two rows are about three times the branch report's figures, on both sides. They are refused for size, and I read the factor as K244's: such a compile is now run at three `--tune` positions. I did not measure that apart.

## Decisions

- **abi stays 120 and FILEPIN stays 8dd599d6e:** no byte moves, so the pin has nothing to take in.
- Mech shard table: main's side, then `make cloud-reweight KIND=mech`, after each merge.
- Documents: changelog (a "Fixed" section, two entries), two ledger lines, K228's pointer to the renamed type. K158, K162, K164, K166, K235, the plan row and match_api.md §3.7 came with the branches.

## Checks run

| check | result |
|---|---|
| `make CC=gcc`, `make strict` | rc 0 |
| `emit_sweep.py`, main against each merge, all streams; the five over argv patterns again with `-e utf8` | rc 0 four times, 0 movers, 0 asymmetric |
| `wrapcmp.py` (`landstack9_evidence/`) | above; numbers in `results.txt` |
| `cyc.py`, 3,000 compiles of random recursive and class patterns | 0 moved |
| sabotage anchors, cloud population, plan, doc, spec-history and CLAUDE.md lints, `doc_census.py --check` | green |
| make sections, one at a time: resource, compound, core, alloc, cli, recursion, findings, tune-dial, registry, rxtsource, codegen (it compiles every plant) | rc 0 each |

Summary drift: captures_tdfa and checkers_lookaround, both main's.

## State at handoff

- Rulings file: no entry. No sabotage id was added.
- **OWED, box queue:** `landstack9-test`, `make test` on the tip.
- **OWED, cloud,** at the tip, names in the message to main: asan, ubsan, growth; the identity gate (recidentity: about 30 minutes, so I sent it out); and two `mechrows` runs. `ls9a` has 30 rows: K235's, main's two re-aimed ones, and the plants in the functions that merge changed. `ls9b` has 13: slowuni's seven, and six in functions it or K235 changed.
- No sabotage row has a verdict on this tree yet. That every plant applies and compiles is checked.
- Not run: `make test-axes`.
