# Lane k285b: what one attempt leaves behind for the next (K285, review r432 F1)

STATE: stopped

## Result
Stopped by the brief's stop rule. The leak is closed at the class level on this branch (2b03461e9, a WIP commit), and
the internal error is gone, but closing it moves the emitted text of patterns that compile today. It must: the
internal error is only one of the leak's two effects. The other one is silent and ships now.

## The silent half
The late ladder goes back to an attempt that had its prefilter, but `dfa_disabled` stays set, so every factor it tries
is written without the prefilter. Where one of them fits, that artifact ships: a VM without its prefilter, stamped
`RX_ENGINE_SEL "selected"` as if nothing had been given up. No wrong match; a slower search and an untrue stamp.

One input, shipped limits, default options plus `--features all`:
`(a){5,}((a)|ab){4}[ab][ab][^a]{4,20}` 66 times, then `c$`.

| compiler | K | `VM_PREFILTER` | `ENGINE_SEL` | bytes |
|---|---|---|---|---|
| base 63e0dc1fe | 1 (size-model) | none | selected | 292,670 |
| this branch | 1 (size-model) | hybrid | selected | 525,780 |
| base with `--unroll=1` | 1 (option) | hybrid | selected | equal to this branch's but for the `UNROLL_K` lines |

Of the 130 movers found (below), base ships none with a prefilter:

| moved to | count | equal to base's own `--unroll=1` artifact |
|---|---|---|
| hybrid | 89 | 77 |
| no prefilter, now stamped `overflowed-prefilter` | 41 | 19 |

## What is asked of the manager
May the text of these patterns move? My recommendation is yes: today's text is the defect, and any fix that restores
`dfa_disabled` moves it (the review's one-field `dd.diff` restores the same cell). The way that moves nothing is to
leave the leak and forget entry 0's figures, which keeps the lost prefilter and the untrue stamp. The artifacts grow
(292,670 to 525,780 bytes above), all within the limits. The speed was not timed.

## The fix on the branch
`RowState` (src/core/compile.c) holds every cell a row writes. `fit_row_write`, outside the driver, is its one writer for
rows; `LateLadder.rows` is a whole copy, restored by one assignment. The struct stands in `CompileRun`, the caller's
object, so its value survives the `longjmp` by the C standard and no cell is `volatile`; only the pointer is, for
`-Wclobbered`. What catches a cell added outside it: `fit_row_write` is handed only the failed attempt and the struct,
so it cannot reach a driver local. A write placed in the driver's own body is not caught by that; the struct's comment
names a check in run_fallback_table.sh (i) that lists the driver's `volatile` cells, and that check is NOT WRITTEN yet.

## Census of the cells that live across attempts (step 1)

| cells | written by | set back by, before | on this branch |
|---|---|---|---|
| `defo.flags`, `xdeny`, `collapse_reason`, `size_drop_rung`, `size_cap_bytes`, `size_cap_limit`, `fit_nseq`, `fit_fired` | the rows' `sets` routine (`flags`, `xdeny` also at the start) | the late ladder, by hand, one by one | in `RowState` |
| `dfa_disabled`, `overflow_why`, `dfa_was_engine`, `budget_fallback`, `nfa_cap_arrival`, `comp_state` | the same (`comp_state` also by the harness lever) | NOBODY: r432's six | in `RowState` |
| `look_why` | the same | nobody; a seventh the review did not list, read only behind its `fit_fired` bit, so harmless | in `RowState` |
| `fit_seq_rows`, `fit_seq_cells` | the same | nobody; bounded by `fit_nseq` | in `RowState` |
| `st_phase`, `st_idx`, `st_past_nodes`, `st_k`, `st_ok`, `st_code`, `st_total`, `st_nodes`, `st_whylen` | the size term | BY HAND IN TWO PLACES: a restarting row clears them, the late ladder sets entry 0 and the start | unchanged |
| `st_final_k`, `st_rescue`, `st_capexcl` | the ladder's end | a restarting row only; read only after the ladder's end has written all three | unchanged |
| `st_fc`, `st_sc` | the size term | the late ladder (entry 0) only; read only where the entry was written | unchanged |
| `st_fired` | the ladder's end (two sites) | nobody needs to | unchanged |
| `defo.unroll_k` | the ladder, the final attempt, the probe | a restarting row (K100) | unchanged |
| `late`, `late_on`, `late_own`, `late_ref`, `late_err`, `raise_any` | the late ladder's arming and entry | nobody: once a run | unchanged |
| `split_denied` | `decline-split` | nobody: stays for the run | unchanged |
| `dmemo`, `find_union`, `meas_union` | every attempt | nobody: they only grow | unchanged |

## Refusals where a smaller factor fits (step 3)
Not this leak, and not a defect of the ladder: the declared-capacity floor, which docs/spec/limits.md §8a¶5 promises.
In 1,176 inputs, 48 refusals compile with an explicit factor, always `--unroll=1`, and each of the 48 messages says
`try --unroll=1`. In all 48 the default factor declares no `subject_ceiling` (0) and `--unroll=1` declares one of 2 to
7 (read with the size limits raised), so the ladder may not choose it. Taking it would change the contract: a long
subject the default would carry gives up instead. Left as it is; whether D203 outranks the floor is not a lane's call.

## Review F2, the four places (step 4)
The struct settles none of them; each reads the size term's figures or a union, not the rows' state.
- `unroll_could_fit` on entry 0, `size_ladder_advice` after a row on the final attempt, and the `K` kept across a row
  that does not restart: figures or a choice measured under another row set. Another matter, no case found.
- `find_union` / `meas_union`: only grow, so a final artifact can carry more stamp bytes than its rung measured.
  Another matter, not reached.

## Validation so far
- The critic's set, `k285b_evidence/sweep.py ship`: 1,176 of 1,320 inputs (my 590 s cap ended the run; the last 144 were
  not run). Base 146 internal errors, this branch 0; 23 of the 146 compile, 123 are size refusals. No accepted input
  is newly refused. 735 compile the same, 130 compile with other text.
- `scripts/emit_sweep.py` against 63e0dc1fe over the corpus, default and `--engine=vm`: 0 movers, 0 asymmetric. The
  `--engine=vm` run ends rc 1 only because I did not pass `--no-differ-floor`. So no corpus pattern shows the move.
- `make -s strict`: rc 0. Ten sabotage rows re-anchored (S253, S649, S651, S905, S1709, S3984, S4567, S4569, S5067,
  S6010); the anchor check passes, none of the ten was run.

## Not done
The 144 inputs above; the lowered-limit inputs; `--engine=dfa` over the corpus; the ASan build; the positive control
(F3); both witnesses in section (i); the growth cells; S6014 to S6016; the shard tables; `make test-plan-lint` and
`make test-doc-lint`.
For F3, a shape that needs one writer: set `st_fired` where an attempt takes its ladder factor, since every final
attempt follows a ladder attempt, then a trace record at the comparison and an assert on an ordinary ladder compile.

## Patterns for the suite
Not added yet: the review's two, and the 66-unit pattern above (right answer: it compiles and keeps its prefilter, or
its stamp says why not).

## OWED RUNS
test/k285b and growth/k285b in the cloud: NOT dispatched, because the tree is not final.

## STATE AT HANDOFF
Branch lane/k285b, not pushed. Rulings file empty, none applied. On a yes: finish "Not done", then dispatch. On a no:
the branch's struct can stay only without `dfa_disabled` restored, which I advise against.
