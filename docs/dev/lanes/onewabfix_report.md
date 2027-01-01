# onewabfix: review r445's fixes to the one writer of DFA code

Lane onewabfix (opus), 2026-12-31, on lane/onewab. Review: `docs/dev/reviews/2026-12-31-r445-onewab-code.md`. Rulings: onewab_rulings.md R-4.

## Summary

- All thirteen findings ruled "fix now" are fixed. No emitted byte moves.
- The compile-time loss is gone. A long line of steps entered at many places now costs less than it did before the shared writer.
- The check of the writer's records takes the good record it refused. It also looks at starts, at ends and at the last newline.
- Every clause of that check has a broken record of its own, and each clause deleted by itself turns the test red.
- Ten new hand-made machines hold what the group step never asks of the writer.
- Six new planted bugs, and four older ones aimed again.
- "Every byte can come" is named as the first line of the walker's unit, and is not built.

## Fixes by finding

src/ is d775bbc34 (with S5941 and S5942, whose anchor line was respelled there: the pre-commit hook asks for both at once). Tests and rows are 693905ef3. Review, plan and guide are 4dc26eb34.

| finding | what was done |
|---|---|
| F1 | The writer keeps, by state, what a line asks of it: one step or not, its end, its way on (`Step`, filled by `ask`). `write_run` reads that. Not the trial's text: there the line filled the memo itself, here every record asked for fills it, so there is one place |
| F2 | `writes` on a state on which every byte stays is taken, and is idle; the header says so. Machine `whole`, `(?s)^a.*` |
| F3 | `check_start`, called by `pcrec_code_start`: jumps, lists, ways, a place without a name. Three more than the review asked, each a program written wrong: a case with no way, a case at 0 that asks the byte before, a case behind the one for every other place. The message says "the record of the start of .." |
| F4 | A `last_nl` where '\n' takes no way is refused; one sentence in the header |
| F5 | (a) an end that goes to a state is refused; (b) the header says `at` is not kept behind a label that is no state; (c) the exception is gone from header, check and design section 2. '\n' may still leave a class that STAYS: machine `lastline` |
| F6 | The four machines of the review, and `marked` (a line stops behind a write), `notlast` (the last newline does not see `writes`), `rangeway` and `rangenl` (a range that ends before the text, with the end's writes). S6077, S6081, S6082 |
| F7 | `STATERECORDS .. states=N checked=M`; moving_check.py is red where a walk has fewer checked than written. Broken record 23 is in state 1; 24 in a state a line passes over, which is never written. S6078, S6080 |
| F8 | 34 broken records; each has to be refused by its reason AND under its name (state 0, state 1, the start) |
| F9 | Not built. Named in [WALKER-RUNS] and in register row 64 |
| F10 | S5906 names `(?:.b\|(a))*(a)`, its REACH asks for the loop with writes |
| F11 | S5912 keeps the last newline's line |
| F12 | The label list reads a label with any statement behind it, a tab, a `}`, `%02d`, a comment, and literals side by side; five spellings are in its self-test; what it still cannot see is written down |
| F13 | The four patterns are in `named`. Group 1 of `(?:(ab))*(?m:^)\w` can never be set, and is entered so |
| F14 | The five places |

## Movers

Base af99e4aae. Nothing moved: artifact, message and exit code.

| run | patterns | with a group step | movers |
|---|---|---|---|
| `emit_sweep.py`, every stream, default (11 streams) | 9,633 a stream | | 0 |
| the same, c-default and stderr, `--engine=dfa`; `--engine=dfa --tune=-2` | 9,633 each | | 0 |
| the same, c-default, c-vm, emit-ir, composition, stderr, `--tune=-2` | 9,633 a stream | | 0 |
| the review's random patterns with groups, `--engine=dfa`; `-e utf8 -i`; `--tune=-2` | 10,000 each | 3,809; 4,629; 3,809 | 0 |
| critic ident's generator (loops, last newlines, `(?\|`) | 10,000 | 4,343 | 0 |
| its texts at the size limit | 57 | 26 | 0 |
| corpus, `--engine=dfa`; `--engine=dfa --tune=-2`; default; `--tune=-2`; `--engine=dfa -e utf8 --ucp` | 7,386 each | 420; 420; 0; 0; 411 | 0 |

In the last four rows every pattern was compiled a third time with `--harness=state-records`: the same artifact, no record refused, never fewer states checked than written. Files: onewabfix_evidence/sweeps.txt, movers.txt, movers.py.

The review's fuzzer (seam_fuzz2.py, seeds 1 to 5, 600 machines each, two position types) against the fixed writer: 686,920 answers, 0 wrong. The check refused 824 of its 6,000 records, all as "a class takes two ways": that generator draws the exception F5(c) removed.

## Compile time

Whole compile, millions of instructions, the review's pattern, k = 30 (cost.py, cost.txt has k = 0 and 120 too):

| N | base | reviewed | fixed |
|---|---|---|---|
| 240 | 160 | 357 | 119 |
| 480 | 405 | 1,181 | 225 |
| 960 | 1,193 | 4,272 | 438 |

Below base in every row of cost.txt (k = 0, N = 120 is equal), and linear in N where the artifact is accepted. Each entry still walks the rest of its line, a few instructions a step. That is the square of the states, and the limit of 4,096 states bounds it; the measured numbers do not show it.

## Planted bugs

- **One clause at a time** (plants.py, plants.txt): 49 plants in state_code.c against state_code_check alone: every clause of the record check, and the writer's conditions of F6. 49 red.
- **New rows:** S6077 (a line passes over states that write), S6078 (the check looks at state 0 alone), S6079 (a start is not checked), S6080 (a state a line passes over is not checked), S6081 (a state ends the walk though it has another way, or a way that writes), S6082 (the end's writes are dropped).
- **Run on the box, whole rows:** S5906, S5912, S5941, S5942, S6079: 5 of 5 DETECTED, reach ok. The other five new rows were seen red as plants only; their rows run in the cloud.
- With the start unchecked the writer crashes on broken record 26. The test now writes line by line, so record 25's own FAIL line is out before that.

## Tests

| run | at | result |
|---|---|---|
| make, `make strict` | the source of d775bbc34 | clean |
| tests/core/run_core_tests.sh | 693905ef3 | 135 passed, 0 failed |
| state_code_check, the test and the written C built by clang (the library by gcc) | 693905ef3 | green |
| moving_check.py `guard declined named` (75 patterns, 513 states checked) | 693905ef3 | green |
| test-plan-lint, test-doc-lint, test-spec-history, test-claudemd-size, label list, sabotage anchors, reach arms, cloud_population.sh | 4dc26eb34 | green |

**Not run on the box:** test-codegen, test-registry, run_finish.sh and run_split.sh whole, test-partlayout, test-rxtsource, test-gentimeout. The box was held until 18:39 and the quiet window began at 18:55. I stopped them after two minutes to let the sweeps finish. By R-5 the cloud test stands for them.

One slip: a sweep ran for about a minute and a half with 7 jobs, over the limit of 6. I stopped it and ran it again with 6.

## For the landing

- No emitted byte, abi number, flag or spec sentence moves. The identity pins are left alone.
- tests/ci/cloud_mech_shards.tsv was weighed again for the six new rows; on a conflict, `make cloud-reweight KIND=mech`.
- docs/summary/dfa_code.md is F15, main's. `summary_lint.py --drift` names it because the [WALKER-RUNS] row changed here.
- Cloud, all at 282d300e9 (its source and tests are 693905ef3's), dispatched 18:52 to 18:55, not waited for:
  - `cloud/onewabfix/test/onewabfix-test`
  - `cloud/onewabfix/recidentity/onewabfix-recidentity`
  - `cloud/onewabfix/ubsan/onewabfix-ubsan`
  - `cloud/onewabfix/asan/onewabfix-asan`
  - `cloud/onewabfix/mechrows/onewabfix-rows.rows.S4610_S5906_..` (19 rows)

## STATE AT HANDOFF

- Branch lane/onewab, main bbc90dc38 merged in. Only this report and a result file come after 282d300e9.
- Rulings: onewab_rulings.md read to R-5 (18:29) and applied.
- Open: the five cloud verdicts, the test run above all. Next: unit C by another brief; its first line is the field "every byte can come".

OWED: none
