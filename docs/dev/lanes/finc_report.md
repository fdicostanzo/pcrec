# finc: the finisher table, r439's fixes and unit C

Branch lane/finc on 788926f01. Design: `docs/design/dfa_engine/finisher_design.md` (go D253). Review answered: r439.

**Answer: both parts are built and nothing moves.** All 13 sweeps of the design's section 8 against 788926f01 have 0 movers,
and all 17 sabotage rows the unit adds or touches are red under their plants.

| part | commit | what changed |
|---|---|---|
| r439's fixes | e6c28f7da | below; F4 came with unit C, which rewrites that comment |
| unit C | 3840465a5, f16aa473d (one word in a test) | `finisher_rows[]`, ten rows, asked for match-here and for the search in selection, and once more when the machines are built |

## r439

| finding | what |
|---|---|
| F1, F2 | two rows in `run_reject_tests.sh`, the texts of checks.md. Red under plants 3, 10, 11 (F1) and 7 (F2), each in a copy, on part 1's text and again on unit C's: exactly the one row each time |
| F3 | the six comments say who decides the prefilter's language now: `pcrec_prefilter_language`, asked by selection |
| F4 | the header of `island_refusals[]`: `vm-asked` is the row that holds where the DFA could finish; the message starts with the `island` row's text |
| F5 | one sentence at `pcrec_prefilter_language`: selection calls up into the driver's file because a rung's reason is a cell of `fit_rungs[]` |
| F6 | a named row in `run_prefilter_collapse.sh`: `a{0,3}b` with `-fprefilter-collapse` on `aaaaaab`, 3 to 7 (python `re`). Under plant 16 it is red: "gives 'match 0 7'" |

## Unit C, as the design has it
- **One writer.** `finisher_set` writes `fit.chosen` and `fit.search`; a new check in `run_core_tests.sh` holds it.
- **Gone:** `split_open()` and its field, the full-move test, the captures row's vote, `mask`, `others`, the `switch` on the engine asked for, the split's
  test and the never-match test in the driver, `split_denied`, `EngineFit.engines` and `.dfa_but_captures`, the second writer of `Ctx.product.dfa`.
- **The way back.** `decline-split` and the size term strike the search's row (`Ctx.finisher_struck`) and selection asks again.
- **The attach** asks "does a standing row fill by the walk?" and keeps its "no match" test (r433 F3).
- **Register row 62** of architecture.md is closed; `src/opt/CLAUDE.md` and `NOTES.md` follow.
- No abi, spec, flag or listing change.

## Where the build differs from the trial or the text
- From the trial, as r433 ruled: row 4 asks only for the VM's prefilter, the attach keeps its test, and `live` groups are served by no row of the DFA.
- A chosen row that neither refuses nor finishes has its own internal error; the trial had one text for that and for a wrong fill.
- S5933 needed no edit: the attach keeps the line it is anchored on, so its old plant still fits. Run again, with the others.
- The design's S3035 was done in unit B.
- Comments outside the design's list named what is gone and were changed: internal.h (the port of `named-groups`), `mod_named_groups.c`, compile.c (two that named
  `span_refuse`, now `refuse_and` over `span_refusals[]`).
- `finisher_design.md` is not edited: its status line still says "build go". So does the [STATE-CODE] row's `next`. Both are main's at the landing.

## Checks
The source is that of 3840465a5 for every line; f16aa473d changes one line of a test script.

| check | result |
|---|---|
| 13 sweeps, base 788926f01 | each `DONE rc=0`; 35 lines, all movers=0 asymmetric=0; the full corpus is 9,633 patterns |
| `and_reach.py count` on the trace build | and-refused 52, 52, 248, 59, 249 of 359, the design's figures |
| core, reject | 70 and 726 passed, 0 failed |
| fixedcaps, vmfree, vmidentity | 7, 7 and 11 passed, 0 failed |
| prefilter, prefilter_collapse | 52 and 73 passed, 0 failed |
| fallbacktable, cand_oracle | 334 and 176 passed, 0 failed |
| test-codegen (dfastamps is in it) | first run red on one check, see Slips; after the fix I ran only the script that failed again: 0 failed |
| test-gentimeout, test-startset | 27 and 39 passed, 0 failed |
| `make strict`; anchors, plain and `--compile` | clean; green |
| 17 sabotage rows at f16aa473d (S40, S3035, S5445, S5600 to S5602, S5604 to S5607, S5918, S5933, S5953, S5988, S6011 to S6013) | 17 DETECTED, 0 undetected, 0 unreached |
| the new offset row in the reject suite, with the reason's place not set to 0 | red, that row alone |

One extra test, not in the design: step T3's row (a split for groups that move) was put into the table in a copy, as one row and its predicate. It built,
`(a+)b(c+)d` took the DFA's search, and the 13 artifacts I tried compile with `-Wall -Wextra -Werror`. I did not check their answers.

## Cloud runs
Both dispatched, neither waited for, on e8a6784a1; only this section of this file changed after it. From `git ls-remote origin 'refs/heads/cloud/*/*/finc*'`:

    e8a6784a19edd0c6afd4d779b2f2705dd271dd6a refs/heads/cloud/main/test/finc
    e8a6784a19edd0c6afd4d779b2f2705dd271dd6a refs/heads/cloud/main/mechrows/finc-rows.rows.S40_S3035_S5445_S5600_S5601_S5602_S5604_S5605_S5606_S5607_S5918_S5933_S5953_S5988_S6011_S6012_S6013

## For the merge
- `tests/ci/cloud_mech_shards.tsv` was planned again from this branch (three new rows, still 120 shards, slowest 2,902 s predicted). Plan it again from the merged tree:
  `python3 -I tests/ci/cloud_units_plan.py mech --measured tests/ci/measured_mech.tsv --setup 70 --slots 30 --waves 4 --write`.
- A `--trace` comparison across this landing declares the new `finisher` records.

## Slips
- The new one-writer check called `sort` without `LC_ALL=C`; test-codegen's locale check was red on it. Fixed in f16aa473d.
- I started the sweeps twice on a commit that I then amended (words in comments and one function's name), and stopped them by `safekill`. The figures
  above are of the commit named there.

## STATE AT HANDOFF
- Last ruling applied: none; `finc_rulings.md` has no entry.
- OWED: none. The two cloud runs are in their own section.
- Nothing half done; no job in the queue.
