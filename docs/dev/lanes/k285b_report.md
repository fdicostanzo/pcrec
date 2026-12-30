# Lanes k285b and k285c: what one attempt leaves behind for the next (K285, review r432)

STATE: complete but for the cloud runs

## Result
The leak across size attempts is closed. Everything a fallback row writes for the attempts after it is one struct,
`RowState` (src/core/compile.c), and the late unroll ladder takes it back whole. The review's internal errors on the
shipped limits are gone: 211 of 1,320 inputs before, 0 now. No accepted input is newly refused, and no corpus
pattern moves.

Patterns past the size limits do move, as ruled (R-1): 169 of the 1,320 compile to another text. Their old
artifact had silently lost its prefilter; now it has it, or its stamp says why not.

## The fix
- `fit_row_write`, outside the driver, is the one writer for the rows. It is handed the failed attempt and the struct,
  so it cannot reach a driver local. A cell written in the driver's own body is not caught by that.
- The struct stands in `CompileRun`, the caller's object, so its value survives the `longjmp` by the C standard and no
  cell is `volatile`.
- From the review of k285b's build (lane k285c), three changes: the late ladder reads the restored options, not the
  driver's older copy (no effect today, no row writes that bit); the rows the ladder measured under are recorded where
  an attempt takes its factor, one place instead of two; the struct's comment no longer names a check that did not exist.
- F3: the trace build records each time the ladder's figures were asked and held (`remeasure`).

## Census of the cells that live across attempts

| cells | written by | set back by, before | now |
|---|---|---|---|
| `defo.flags`, `xdeny`, `collapse_reason`, `size_drop_rung`, `size_cap_bytes`, `size_cap_limit`, `fit_nseq`, `fit_fired` | the rows (`flags`, `xdeny` also at the start) | the late ladder, by hand, one by one | in `RowState` |
| `dfa_disabled`, `overflow_why`, `dfa_was_engine`, `budget_fallback`, `nfa_cap_arrival`, `comp_state` | the rows (`comp_state` also by the harness lever) | NOBODY: r432's six | in `RowState` |
| `look_why`, `fit_seq_rows`, `fit_seq_cells` | the rows | nobody; read only behind `fit_fired` / `fit_nseq`, so harmless | in `RowState` |
| `st_phase`, `st_idx`, `st_past_nodes`, `st_k`, `st_ok`, `st_code`, `st_total`, `st_nodes`, `st_whylen` | the size term | a restarting row clears them, the late ladder sets entry 0 | unchanged |
| `st_final_k`, `st_rescue`, `st_capexcl`, `st_fc`, `st_sc`, `defo.unroll_k` | the size term | read only after the same ladder wrote them | unchanged |
| `st_fired` | the ladder | nobody needs to | one writer, was two |
| `late*`, `raise_any`, `split_denied` | once a run | nobody | unchanged |
| `dmemo`, `find_union`, `meas_union` | every attempt | nobody: they only grow | unchanged |

## What moves, and why

| before | now | count | why |
|---|---|---|---|
| no prefilter, `selected` or `size-cap-retry`, `K` = 1 | `hybrid`, same `ENGINE_SEL`, `K` 1 or 2 | 128 | the prefilter is back; 16 of them are `cap-rescue`, 12 of these at `K` = 2 |
| no prefilter, `selected` (39) or `size-cap-retry` (2) | no prefilter, `overflowed-prefilter`, `K` = 1 | 41 | the ladder finds no factor that fits with the prefilter, so it is dropped again, and the stamp now says so |

`size-cap-retry` in the first row is the stamp of `drop-end-mark`, taken before the attempt the ladder goes back to;
the `K` = 1 before was the one the ladder found for the text without a prefilter. All 128 are, but for the `UNROLL_K`
lines, the text main gives today at that explicit `--unroll`; so are 19 of the 41. The 211 former internal errors: 188 are size refusals, 23 compile.

Answers: the 169, and the 23 that compile only now, were asked 29 texts each (`k285b_evidence/answers.py`), every
input with both matches and failures among them. 5,568 texts: 4,380 equal to libpcre2 in every span; 1,021 that
libpcre2's matcher gave up on, equal to its DFA matcher in match or no match; 167 where the new artifact gives up, and
there the old one does too wherever it exists. The old artifact gave up on 244 texts the new one answers. After two such texts
the old artifact was not asked again, so 3,000 texts were compared with libpcre2 only. 0 differences.

## Speed of three patterns that get the prefilter back
`k285b_evidence/timing.py`, gcc -O2, core 6, cycles per search: the median of 41 rounds, the middle half of the rounds
in brackets. Texts of 4,000 to 5,600 bytes: prose without a match; the same with a match at its end; that match with
its last byte changed. Other processes ran on other cores.

| pattern | text | before | after |
|---|---|---|---|
| `(a){5,}((a)\|ab){4}[ab][ab][^a]{4,20}` x66 `c$` | no match | 13,200 (13,139..13,268) | 108 (105..111) |
| | match | 68,583 (68,476..68,964) | 39,697 (39,583..40,175) |
| | last byte changed | 114,398 (112,490..116,155) | 115 (108..125) |
| `(a){5,}((a)\|ab){4}[^a]{4,20}` x120 `(x)$` | no match | 13,317 (13,299..13,604) | 463 (444..478) |
| | match | 99,360 (98,691..100,659) | 56,494 (56,173..56,809) |
| | last byte changed | 130,826 (129,975..132,131) | 390 (375..401) |
| the first, x66 `$` (`K` 1 before, 2 after) | no match | 13,512 (13,488..13,525) | 102 (97..103) |
| | match | 99,356 (98,579..100,616) | 54,581 (54,123..54,835) |
| | last byte changed | 116,375 (115,901..117,140) | 122 (106..135) |

No loss in any cell. The price is size: the 66-unit `c$` pattern goes from 292,670 to 525,780 bytes, within the limits.

## Refusals where a smaller factor fits (settled by R-2)
The size term never chooses a factor that declares a capacity where the default has none (docs/spec/limits.md §8a¶5).
Those refusals stand, and each names `--unroll=1`.

## Review F2, the four places
The struct settles none of them: each reads the size term's figures or a union, not the rows' state. One now has a case.

**A `K` kept across a row that does not restart: NEW FIND, not fixed, for the manager to rule.** The other 22 of the 41
could have kept their prefilter: an explicit `--unroll=1` compiles them as a hybrid, after `drop-end-mark`. The ladder
measured every factor with the match-end machines, none fitted, and the final attempt at `K` = 8 took
`drop-end-mark`, which keeps that `K`; no smaller factor is tried without the machines. The next rows then drop
the prefilter. Repro: `(a){5,}((a)|ab){4}[ab][ab][^a]{4,20}` 72 times, then `$`. Main ships it without a prefilter too, the
answers are right and the stamp is true: a slower search, no regression. By reading, a restart of the size term at
`drop-end-mark` once a ladder has run would answer it; not tried.

No case was found for `unroll_could_fit` on entry 0, `size_ladder_advice` after a row on the final attempt, or
`find_union` / `meas_union`.

## Validation
| check | result |
|---|---|
| the critic's 1,320 inputs, shipped limits | internal errors 211 -> 0; newly refused 0; same text 748; moved 169 |
| 6,000 random inputs, limits 40,000 / 90,000 | internal errors 19 -> 0 (17 refusals, 2 compile); 4,822 compile the same, 0 moved, 0 newly refused |
| 8,000 random inputs, limits 25,000 / 75,000 | internal errors 76 -> 0 (all refusals); 2,567 compile the same, 0 moved, 0 newly refused |
| 6,000 random inputs, limits 12,000 / 30,000 | internal errors 69 -> 0; nothing compiles at these limits, so this set says nothing about accepted inputs |
| `scripts/emit_sweep.py` against main c5bb93d6d | 9,633 patterns; default (all eight streams), `--engine=vm`, `--engine=dfa` (C text and stderr): 0 movers, 0 asymmetric, rc 0 |
| ASan + UBSan compiler | the four witnesses and 369 lowered-limit inputs (every one that moved, and 300 more): 0 reports |
| tests/codegen/run_fallback_table.sh | 332 passed, 0 failed |
| growth cells `late_pf` (146, 147, 150) and `end_tail` | 25 runs passed, 0 failed; before the fix 147 and 150 are internal errors |
| `make strict`, `test-plan-lint`, `test-doc-lint`, `test-spec-history`, sabotage anchors, cloud population | rc 0 |

Sabotage rows, each run alone on the committed tree: S253, S649, S651, S905, S1709, S3984, S4567, S4569, S5067, S6010 (the ten
re-anchored) and S6014, S6015, S6016 (new): 13 of 13 DETECTED, no anomaly.

## Tests added
- run_fallback_table.sh section (i): the review's two witnesses (refused for size; the advice to unroll less agrees with
  what `--unroll=1` does), the 66-unit pattern (compiles, stamps `selected`, `hybrid`, `size-model`), and that the
  ladder's figures are asked on an ordinary ladder compile and after rows have fired.
- tests/growth/cells.tsv: `memory/late_pf` at 146 (compiles, matcher runs) and 147, 150 (refused).
- S6014 (one cell left out of the restore), S6015 (the ladder does not record its rows), S6016 (the check never asked).
- docs/spec/limits.md §8.4¶1d says that the late ladder goes back to the attempt the other rungs started from.
- Both cloud shard tables planned again. Programs: `k285b_evidence/sweep.py`, `answers.py`, `timing.py`.

## OWED RUNS
Dispatched at 7864a9069, which holds all code, tests and spec; later commits touch only this report. Verdicts are owed
to main as CLOUD-DONE. `git ls-remote origin 'refs/heads/cloud/*/*/k285c*'`:

    7864a9069ab73e3990f9b9602ab586da58847cae  refs/heads/cloud/main/growth/k285c
    7864a9069ab73e3990f9b9602ab586da58847cae  refs/heads/cloud/main/mechrows/k285c.rows.S253_S649_S651_S905_S1709_S3984_S4567_S4569_S5067_S6010_S6014_S6015_S6016
    7864a9069ab73e3990f9b9602ab586da58847cae  refs/heads/cloud/main/test/k285c

## STATE AT HANDOFF
Branch lane/k285b, main c5bb93d6d merged in, not pushed. Rulings applied: R-1, R-2, R-3 (the last). No box job is owed.
known_issues.md is left to the manager. `summary_lint.py --drift` names docs/summary/testing.md, not from this lane.

## Lane k285d, review r435

Text and tests only: 300 corpus patterns (277 compile) give the same exit code, C and stderr before (a6c8daf17) and after.

| id | done where | shown how |
|---|---|---|
| CHECKS-1 | run_fallback_table.sh (i), the two rows side by side | red (1 fail) on the noendfinal plant |
| CHECKS-2 | limits.md 8.4¶1d | review's example 1 re-run: prefilter dropped again and stamped; example 2 is witness c (hybrid) |
| CHECKS-3 | S6018_remeasure_skewed.sh, mech shard table planned again | S6018 DETECTED |
| CHECKS-4 | witness c at 72 units, margin 44,469 in its comment | passes; S6014 still DETECTED |
| CHECKS-5 | section (i), stamp figure = `--size-cap=refuse` figure | red (1 fail) when `size_cap_bytes` is left out of the restore |
| CHECKS-6 | tests/growth/cells.tsv comments | comment only |
| SETJMP-1 | coding.md 1.4, src/core/NOTES.md (two lines) | read |
| SETJMP-2, GENERAL-4 | src/core/compile.c comments | read |

`run_fallback_table.sh` 333/0; `make test-codegen` 23/23; `strict`, `test-plan-lint`, `test-doc-lint`, `test-spec-history`,
`test-cloud-population`, sabotage anchors, growth shard check, summary drift: rc 0. S6010 DETECTED too.
Cloud test of the tip dispatched as `k285d`; its verdict is owed to main.
