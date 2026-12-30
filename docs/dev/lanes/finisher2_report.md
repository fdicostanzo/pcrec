# finisher2: the finisher's table, corrected after r427

Branch lane/finisher. Design: `docs/design/dfa_engine/finisher_design.md`, status "revised after r427, no build go". No file under src/, cli/, lib/, memfn/ or tests/ of the worktree is changed; the trial ran in borrowed copies.

**Answer: the corrected table moves nothing, and T3's row now works with no other edit.** The stop rule did not fire. F1 needed one thing the review's text did not name: the split's writer also has to write the walk's function (one line in emit_vm.c, in the critic's `strike2.diff`). It is now part of unit C; no pattern reaches it before T3.

## Where each finding went
| id | where |
|---|---|
| F1 | section 2, column `fills`; the attach and row 4 read it for either entry; section 5, T3's row; section 6, readers. Added: a DFA row whose `fills` contradicts the groups is an internal error when chosen |
| F2 | section 2, column `strikable`, one function asked by `decline-split` and by the size term; `split_drop` with nothing to strike is an internal error |
| F3 | section 4 (the reason's place becomes 0); section 8, a reject row |
| F4 | section 8, "Planted errors": S5988 listed, `--compile` named, S40 a condition in row 5, the new rows with pattern and suite |
| F5 | section 8, "One writer": the search text, the two lines, the excuse, a planted second writer |
| F6 | section 8, "The gate": whole commands; the `&` file (359 patterns) and its counter with floors; `&` with `-e utf8 --ucp` |
| F7 | section 8, unit B's row |
| F8 | section 3, "Order inside selection" |
| F9 | section 2: only `strikable` is left of the column; the rest is the corrected table below it |
| F10 | section 5, "The ways-back table" |
| F11 | section 5, "What T3 finds" |
| F12 | nothing in the design: on the plan, trigger [CHAR-DFA] |
| F13 | section 5, "Not this table's" |
| F14 | section 6 (deleted and added by unit; compile.c:1837); section 8 (files); section 5, K278 (both facts are set in selection, no longer "by one writer") |
| F15 | section 2, "Why this order": kept as intent, said so |
| F16 | noted, no change |

One more anchor than the first design listed: S5607, because the size term's test now asks the row (F2).

## Run (all in `docs/dev/lanes/finisher2_evidence/`)
| what | last line or result |
|---|---|
| the gate, cut out of section 8 and run as written, base against the corrected trial (`runs.txt`): every stream by default (`--engine=vm` among them), `--engine=dfa` and four more arms, lowered limits twice, `&` five times | 13 times `emit_sweep: DONE rc=0`, every line `movers=0 asymmetric=0`; the `&` counter: `borrowtree: DONE rc=0`, 52, 52, 248, 59, 249 patterns at row 1 |
| T3's row alone (`t3row.diff`, the row and its `when`): `t3_answers.py`, 14 patterns, 83,540 calls each, all groups, against `--engine=vm` | `ALL AGREE`; `(a+)b(c+)d` is searched by the DFA |
| `(\w+)=((?:ab?\|c+d){2,60});` with that row | compiles, byte for byte the trial's artifact without the row |
| the same row over the corpus by default | 9,633 patterns, 370 move, 0 refused on one side only |
| sabotage anchors on the trial with `rows.diff` | plain: no stale row; `--compile`: `every compiled plant compiles` |
| 17 planted rows, each in its named suite (`plants.txt`) | all red; the seven suites are green without a plant |
| rows 1 and 2 swapped; the offset line removed | 8 messages in the `-e utf8 --ucp` arm; the new reject row fails |

The trial compiles with `-Werror`. Not run: `make test`; units A and B by themselves with the full gate (their landing does that).

## Size and time
| unit | lines added | deleted |
|---|---|---|
| A | 19 | 62 |
| B | 41 | 25 |
| C | 232 | 199 |
| all, as one diff | 248 | 242 |

A and B are the review's own patches of each unit alone, C is the trial less those two. No comments are counted that the build must still write, nor `rows.diff` (tests, 3 new sabotage rows). The gate took 21 minutes at 8 jobs beside other work.

## Finds beside the task
- **A stale pin in `scripts/emit_sweep.py`, at the base:** `--variant lowboth --bases byte` with the `stderr` stream ends `VARIANTS: FAILED` with 0 movers, because `((ab)+c)+` no longer carries `stderr-vm`, on both sides. Not checked on today's main. The design's command goes round it with `--extra=--engine=auto`; the re-pin is main's.
- **The first design's `&` run read the wrong column:** `andcmp.py` took the row name of `refusals.tsv` for the pattern. `and_patterns.txt` takes the right one. The old result (0 differ) stands for the patterns it did run.
- `tests/captures/run_split.sh` needs `studies/`: a borrowed copy made with `--paths ':!studies'` ends in a Python error, not in a verdict.

## Open questions
None for the owner. For main: a build go for A, B, C in that order, by one lane; 3 sabotage ids are needed (the first design said 2; the third is the planted second writer of F5).

## STATE AT HANDOFF
- Last ruling applied: none; `finisher2_rulings.md` is empty at every reading.
- Committed on lane/finisher, not pushed. Owed runs: none. Queued jobs: none. Borrowed copies: all five returned.
- `trial2.diff` is evidence, not a delivery: few comments, no `docs/` or `tests/` edits. `rows.diff` has the sabotage rows and the two checks as tried.

