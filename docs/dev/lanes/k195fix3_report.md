# k195fix3: K195, the last try at the bound: it misses the criterion

Lane k195fix3, 2026-12-22, branch lane/k195fix2 from feef0c094. The rulings file is empty.

## Summary

**Do not land. The price line is missed in two places, so the stop rule applies.** The trial cures both blocking findings of r286 on every cell they were found on, and loses elsewhere:

1. **K195's own second repro gets dearer on short texts.** `(?>a*?)b` costs x1.488 of BASE at 2 KB and x1.283 at 4 KB; feef0c094 cost x0.990 and x0.962. The 4 KB cell is in the criterion's table since k195fix2.
2. **The cure for r286 F2 tests each repeat alone, and an attempt can hold many.** `(?>j|jk)=[^w]*w|x` + `[^q]{60}x` sixteen times + `z`, in utf8, costs x1.79 to x1.83 of BASE at 16 to 64 KB. No repeat in it is wider than 64, so the bound stays.

Growth, gain, the ordinary mean and the new wide price line hold. No constant was tuned beyond the trial's two, and nothing was added to it. No test, spec, comment or pin was touched.

`src/` is still feef0c094. The trial's five line edits are `k195fix3_evidence/trial.patch` (`git apply` it and build to make the tables again); as a commit it would need the anchors of S370 and S4805 moved, which the pre-commit hook enforces. The worktree's `build/` still holds the trial's binary.

## The criterion, every line

BASE is main 5dda845f5. Instructions of the search call alone. Tables in `k195fix3_evidence/`, each with BASE, feef0c094, new; the first two also with `-fno-prefilter`.

| line | bound | new | worst cell |
|---|---|---|---|
| growth | linear in BASE stays linear | holds | no cell linear in BASE passes x5 for 4 times the text |
| **price** | x1.10 where BASE > 100,000 | **MISSED** | x1.826, the sixteen-count pattern at 64 KB |
| **price, named table alone** | the same | **MISSED**, 1 cell | x1.283, `(?>a*?)b` at 4 KB; next x1.068 |
| price, ordinary | mean x1.02 | mean x1.0014, 148 cells | x1.052 |
| price, wide (r286 F13) | mean x1.03, none over x1.10 | mean x1.0208, 519 cells, 114 patterns | x1.068, `(?:a\|ab)*+c` |
| gain at 16 KB | 10 times | holds, 39.7 to 150.8 times | `(?m)^(?>a\|ab)e[^q]*c`, 39.7 |
| gain, amended | 2 times, linear to 64 KB | 2.16 times; x4.01 from 16 to 64 KB | `(?>a*?)b`; its `-fno-prefilter` ceiling is 8.0 |

- `table_named.tsv`: `k195fix2_evidence/criterion.py` as it stood, with r284's cells. New: 1 miss. feef0c094: none.
- `table_r286.tsv`: `cells286.py`, r286's cost cells and the cells of this lane, 37 at three sizes. New: 11 misses, all of the two kinds above. feef0c094: 75.
- `table_wide.tsv`: `wide.py`, the 115 corpus patterns on four 64 KB texts. No answer moved.

### Miss 1: the short text

BASE soon stops asking on a run of `a` and steps in growing blocks. The trial starts no new block once a pass has run, which is what cures F1, so here it must go on asking.

| bytes | BASE | feef0c094 | trial, hand-over at 16 lengths | trial, at 12 (new) |
|---|---|---|---|---|
| 2,048 | 1 | 0.990 | 1.827 | 1.488 |
| 3,000 | 1 | 0.980 | 1.498 | 1.481 |
| 4,096 | 1 | 0.962 | 1.560 | 1.283 |
| 6,000 | 1 | 0.883 | 1.239 | 1.003 |
| 8,192 | 1 | 0.795 | not run | 0.796 |

The miss is there with 16 lengths too, so it comes from the "no new block" rule and not from the constant. Without that rule F1 is back.

### Miss 2: many small counts

| counts of `[^q]{60}x`, utf8 | new / BASE at 16, 32, 64 KB | feef0c094 at 64 KB |
|---|---|---|
| 5 | 1.058, 1.065, 1.069 | 1.288 |
| 8 | 1.260, 1.273, 1.280 | 1.501 |
| 12 | 1.524, 1.544, 1.554 | 1.779 |
| 16 | 1.785, 1.812, 1.826 | 2.053 |

BASE is linear on all of them, and so is the new version. At 20 and 30 counts the ratio falls below 1. I think the pass then fills its small undo storage and stops, but I did not check that. In byte mode the sixteen-count pattern costs x0.79: there an exact count is a scan that is charged.

## Finding by finding

What an attempt reads forward, and where it is charged (read in `src/gen/emit_vm.c`, against COST.md's table):

| forward read | charged | under the trial |
|---|---|---|
| possessive scan (`vm_cursor_rep`) | work, before the minimum is tested | counted |
| greedy or lazy scan that stops short of its minimum | nothing | exempt if that one repeat is wider than 64 |
| mandatory copies of a count (`vm_counter_phase`) | nothing | the same; **a sequence of them is not summed** |
| greedy scan under a cut | nothing once the cut drops its frame | exempt (`Vm.uncounted`) |

| r286 finding | state |
|---|---|
| F1, answers that became give-ups | cured. Its text answers at all six sizes, x0.97 of BASE. By argument: before the first pass the search does what BASE does; after it, every attempt on the caller's budget is at a start the pre-scan named, and BASE attempts those too. By test: the critic's generator aimed at the `adaptive` row, seeds 9 and 11, 28 patterns, 9,660 comparisons, a pass ran on 379 texts: no answer became a give-up, 14 give-ups became answers |
| F2, dearer and quadratic searches | its cells are back at x1.000, all of them; the class is not closed (miss 2) |
| F3, F4, F5, F7, F8, F9, F11, F12 | not started: the stop rule comes first. F4's cost cells were priced: x1.009 to x1.028 |
| F6 | unchanged: `(?>a\|ab)*[ab]{0,8}c` x0.907, 0.832, 0.715 at 4, 8, 16 KB |
| F10 | the same in every build, x1.000 |

What a later attempt should know:
- The two promises pull against each other on the `adaptive` rows. Leaving the block state alone after a pass can attempt starts BASE skipped, on the caller's budget (F1). Freezing it takes away the stepping that makes BASE cheap on a dense run (miss 1).
- Whether an attempt's reads are counted is a property of the whole attempt, not of one node. A test per node leaves sums out.

## Checks run

- Build: rc=0, no warning.
- The three tables, at most 4 processes, and the two generator runs above (the critic's `fuzz2.py`, pointed at this build; copy in `/var/tmp/pcrec-pcrec/scratch/k195fix3/ANSWER/fuzz/`).
- NOT run, because nothing lands: `make strict`, any suite, the axes, mech rows, the merge with main, the `adaptive-dense` row under the generator, r284's and r286's answer-only repros apart from F1's. The abi question was not looked at beyond the diff, which changes program text only.

## STATE AT HANDOFF

OWED: none

- Nothing queued. No entry applied from the rulings file (empty).
- For main, by the ruling: K195 stays OPEN with `-fno-prefilter` as the way out, and this approach is closed. The K entry on this branch says FIXED and must not be merged.
