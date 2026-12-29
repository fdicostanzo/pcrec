# caretua5: the fixes of review r405 on the one-pass `^` search

## Summary

- **No emitted byte moves.** 6,893 corpus patterns, six option sets, each with and without `-fno-one-pass-caret`: 82,716 compiles, 0 differ from lane/caretua4 in C, messages or exit code.
- **F1, in form (a).** The rows of a listing now belong to the compile that wrote them, are held with its artifact, and are given out with the one that ships. `--emit-facts` therefore describes the C file also where the first compile's artifact ships after all. Of the 249 cells that move with the switch, 2 had a listing of another search before; none now.
- **F2 and the guide.** The first slow text now has its own pattern, `(?:^|\W).*=\d(?:$|\s)` on `=a=a=a...=7`. The table gives cycles a byte for both searches, the text the ratios.
- **F3.** One sentence in `docs/spec/limits.md` 3.3.3. The compile cost itself is K271.
- **F4.** The collector takes the compiler's own trace for which run ships. It named the thrown-away artifact in 3 of the 250 cells tried. No count of the pins moves by it.
- **F5.** `\Ga|\B` in UTF-8 reaches the attempt loop's character-boundary step again (libpcre2: 0 to 1; from 1 and from 3, 3 to 3). S235 is now caught by the corpus and by the start-boundary check.
- **F6.** The start-filter check reads that offset 0 starts in a state no byte's start has, and plants its own counter-example.
- **F7.** `--list-axes` lists the scan choice as a `list`; the last row's text names both of its reasons.
- **The review's patterns** are in the suite: the table under Checks run.

## Decisions

- **The listing is a value, not a call-back's side effect.** `PcrecListing` holds six buffers, one a section. The second-run code swaps it beside the messages, so there is one rule for what goes with an artifact and no test for "is a listing wanted" in the choice.
- **Two mistakes of mine, found by checks and fixed.** (1) The hook left the caller's symbol prefix in place, so the question "is the match-here a search" was read under the wrong name and the held artifact was still dropped: S5772 plants it. (2) `--list-callouts` lost an allocation failure and leaked, because an empty section was copied too; `make alloc` found it.
- **S5504 is re-aimed.** It planted "a compile with a listing may be held", which is now the behaviour. It plants "the listing is the thrown-away artifact's".
- **The three dear compiles are tested** (`one_pass_caret_check.py`), each against the switch's artifact. They take 2 to 8 s of compile; the suite's bound for one compile is 20 s (60 under a sanitizer). The comment there names K271.
- **`=a=a=a=7` went into `tests/shown/repeats`,** whose row already held the pattern.
- **The ordinary row of the guide's table** is the median over the 648 cells of our listed patterns; the other rows are the worst of the night's cells. `caretua5_evidence/guide_table.py` prints them from the night's data.
- **The mech shards stay 120;** the planner was run by hand again, as in caretua4.
- **Not touched:** `ctx-node` and a few other axes also print `predicate` for tables that are walked. Nobody asked, and no reader is misled today.

## Checks run

| check | result |
|---|---|
| emitted bytes against lane/caretua4 (`movers5.py`), run again after the last source change | 0 of 82,716 differ |
| `run_facts_checks.sh`; listing against C file over the 249 movers | pass; 0 differ (2 before) |
| `run_fallback_table.sh`; `one_pass_caret_check.py` | pass; pass |
| other readers of the listing: part layout, callouts, cli, lookaround, bool-ops, startset, core | pass |
| `make alloc`, resource suite | red once (mistake 2), pass after the fix |
| `make test-registry` | red once (a new constant without its reason), pass after |
| `make test-codegen` (K37) | red once (S5346 and S5381 no longer compiled), pass after |
| `run_startbnd_diff.sh`; `run_dfahat_checks.sh`; `run_d3floor.sh` with `--held-check`; `make test-rxtsource` | pass |
| `make strict`, doc lints, cloud population | pass |
| `run_axes.sh` with `--engine=dfa` on the two changed .rxt files | 0 mismatches, 0 undocumented refusals; its verdict is FAILED only because its floors are for the whole corpus |
| `regen_pins.py` | one new pattern; no census member lost or gained |

Sabotage rows, each run once in its final form:

| row | caught by |
|---|---|
| S5504 (re-aimed) | facts 1, fallbacktable 2 |
| S5772 (new, F1) | facts 1, fallbacktable 3 |
| S5773 (new, F6) | dfahatstruct 7 |
| S235 | startbnd 2, corpus 1 |
| S5500, S5771 | fallbacktable 7; axesreg 2 |
| S300, S5192, S5346, S5381 | each by its suite |

F4 has no sabotage row, since no mech suite runs the census; `--held-check` stands in the census script itself. The old collector, tried by hand on the 249 movers and `(?:^\|\s)\p{L}+\d`, differs in the 3 cells above.
Not run: a whole `make test`, any timing, the cloud.

Where each of the review's patterns is held:

| pattern | where |
|---|---|
| `(?:^\|\s)\p{L}+\d`, `(?:^\|x\|yy)ERR\p{L}+\.\.(?m:$)` | listing against the C file: `run_facts_checks.sh`, `one_pass_caret_check.py`; the collector: `collect.py --held-check` |
| `(?:^\|\W).*=\d(?:$\|\s)` on `=a=a=a=7` | answers, both encodings: `tests/shown/repeats.rxt` |
| `^abc\|(?!)x`, `a{0,4}^` | the row that decides: `one_pass_caret_check.py` |
| `\Ga\|\B` | answers: `tests/utf8/axis11_startpos_boundary.rxt` |
| `(?m)^a\|\B` with the switch | `run_startbnd_diff.sh` |
| `^a\|b` | `dfahat_checks.py` |
| the three dear compiles | `one_pass_caret_check.py` |

## State at handoff

- Rulings file: last entry applied is R-NEXT (main, 2026-12-27, 16:25). All five patterns were checked: by default they leave the VM for the DFA, and under `--engine=vm` only the reason for the engine moves. `caretua4_report.md` is corrected and `docs/spec/tuning.md` 2.64 (paragraphs 3 and 5) says it. The pins FILEPIN and ABASEPIN are main's.
- Everything is committed on `lane/caretua5`. No abi step.
- **At the landing, main's:** `decisions_owners.tsv` (F9); K271 and K272 are not touched; the cloud suite after the merge with R-66. If R-66 speeds up the third slow text of the guide, its row and ratio change.
- Sabotage ids used: S5772, S5773. S5774 to S5779 are free.
