# finisher: the design of "who finishes a match"

Branch lane/finisher, base af1d06e55. Design: `docs/design/dfa_engine/finisher_design.md`. No file under src/, cli/, lib/, memfn/ or tests/ is changed.

**Answer: one table of ten rows states today's choices without moving a byte.** The stop rule did not fire. The build is three units, each a no-mover.

**Premise: it holds.** At the base there are still six writes in two files (`commands.sh` C-13, run on this tree): select_engine.c:1909, 1916, 1923, 1930; compile.c:4486, 4673. Neither the fixed-place branch nor K278 added or removed one.

## One thing to know first: I tried the table
The brief says design only. To check "no byte moves" I applied the table to a borrowed scratch copy (`scripts/borrowtree`, both copies returned) and swept it against the base. The diff is in `docs/dev/lanes/finisher_evidence/trial.diff` as evidence. It is not a delivery: it has no comments, no re-aimed sabotage rows, and no suite was run on it. `make strict` is clean on it.

## What moved since the note
| note | at the base |
|---|---|
| lines: full move 1848, `split_open` 1718, product copy 1941; driver 4460, 4462, 4648 | 1850, 1720, 1943; 4485, 4487, 4669 |
| the split is off by default | on: 526 of 7,696 patterns take the row |
| the split's language is "known only later (machines being built)" | **wrong already then:** every input exists in selection. The design asks it there, so the driver's test goes instead of moving |
| "refused by request" is `--engine=vm` with `&` or a character-stepped set | too narrow: groups, `\1`, `(?>..)`, `-fprefilter` and `--emit-ir` beside an `&` are refused under `auto` too. Two rows, each asking its own list |
| "admits no match" is a late "no" of the VM's row | a row of its own; it also replaces the group step's own test of the same fact |
| the rows R binds | plus S3035, S5600, S5953; twelve lose their anchor in all, S5987 and S5988 do not |
| `fit_rungs[]`, 18 rows; seams; what else is deleted | unchanged. `EngineFit.engines` is written and read by nobody: also deleted |

## Run
| what | result |
|---|---|
| the trial against the base, 9,633 patterns: every stream by default, then six more arms, then `&` patterns | 0 movers (`runs.txt`, `plants.txt`) |
| three planted mistakes | all seen; one only with `-fprefilter-collapse`, which the note's gate did not have |
| the eight worked patterns, three engines each | `examples.txt`: results from today's compiler, rows from the trial |
| which row answers, and which retry row follows which row | `rows.txt`, `ways_back.txt` |
| static checks on the trial: `first_row_check.py`, `scan_asks_check.py`, the sabotage anchors | pass, pass, 12 stale as listed in the design |

Not run: any suite; units A and B by themselves; a traced comparison against the base.

## A find beside the task: a defect behind a test switch
`--harness=finish-listing` builds the group step twice in one attempt. When the first build is over its state limit, the second reads freed memory (valgrind: `view_same`, dfa.c:3311, freed by the first decline's landing in `pcrec_decline_framed`). At the base, with `--engine=dfa --features all`:

| pattern | without the switch | with it |
|---|---|---|
| `((a)\|ab){0,4000}c` | refused (4,096 states), right | compiles, with a group function that has almost nothing in it |
| `((a)\|ab){0,3000}c`, `(a\|b)*a(?:a\|b){13}` | refused, right | the compiler crashes |

No caller reaches it without the switch: an attempt otherwise builds this machine once. Class: a declined optional build empties the machine's state view but, as it seems, not its lookup table (read, not proven), so a second build into the same `Dfa` meets stale ids. It is the only difference the trial showed in 14,770 listing compiles, and it is there because the base's own answer depends on freed memory. It needs a K number and the three patterns as rows under the switch; I had no ids and may not write tests/.

## Open questions
None for the owner: nothing moves for a caller. For main:
1. **Unit order.** Leaning: A, B, C as three landings by one lane. A and B are small and independent.
2. **The find above.** Leaning: its own small fix, before or beside unit C, since C's gate includes the listing only if somebody runs it.

## STATE AT HANDOFF
- Last ruling applied: none; `finisher_rulings.md` has no R-n entry.
- Committed on lane/finisher, not pushed. Owed runs: none. Queued jobs: none. Borrowed copies: none left.
- For the build lane: 2 sabotage ids; no deny bit, no abi bump, no spec change. Next: a critic round on the design.
