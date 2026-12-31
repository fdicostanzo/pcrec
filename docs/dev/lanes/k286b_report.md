# Lane k286b: the second probe is out; K286 stays fixed, K288 in part (review r437)

STATE: complete but for the cloud runs

## Result
The one-pass probe of a refusal is gone. The 51-unit pattern of r437 compiles again, and the 52-unit one is refused with its figures. K286's fix stands: the same 40 inputs get their prefilter back, nothing is
newly refused, no message is empty, no corpus artifact moves. Against main the driver now differs by the restart after every row (one function) and by `CompileRun.unroll_seen`.

## What changed, by finding
- **GENERAL-1**: `probe_owed`, `probe_one_pass`, `first_rows`, `PROBE_ATTEMPTS`, `CompileRun.after_one_pass` are out, with their census line and spec sentences. `lost ? 0 : 1` went too: main has `1`, and only that probe ran a one-pass attempt as a probe.
- **GENERAL-5**: `size_term_restart()` starts the size term over, called by the row path and by the compound lever's retry. No input was built that shows the lever's fault.
- **Attempt bound**: the constant is 93; `limits.md` 8.4¶1d says 92 and why (the harness lever's attempt). **CHECKS-4**: the test that could not fire is removed, and the comment says that only the two formulas are compared.
- **ADVICE-1, -4, -5**: 8.4¶4 says where the first run's factor is named (a size refusal, after a first run whose ladder ran) and where not (no ladder there, or a DFA limit); 3.3.3¶2a points to it. **ADVICE-2**: one clause in
  `tuning.md` 2.11¶3. **ADVICE-6**: the "restarts nothing" comments, and the count of further runs. The out-of-date comment above the "attempts exhausted" message is corrected as well.
- **GENERAL-4**: in the K286 text below.
- **CHECKS-1**: the wider witness, 1,318 bytes from either edge. **CHECKS-2**: the `large` rows are gone; their pattern stays in K288's entry. **CHECKS-5**: `seq-nodesmark`. **CHECKS-6**: S6019 plants K286 itself.
  S696 and S5017 are re-anchored in the new function; S5017 now drops the clearing for every row.
- **New tests**, run_fallback_table.sh (i): 51 units compile; 52 units are refused with figures; no refusal in the script's saved stderr files is without text (12 read, floor 10).

## Validation
Base = main's source, borrowed and built with the same flags.

| check | result |
|---|---|
| r432's 1,320 inputs, shipped limits | 1,280 same (380 refused in both), 40 moved, all `none` -> `hybrid`; 0 newly refused, 0 empty, 0 internal errors |
| r437's 336 aimed inputs (`aim.py`) | 0 newly refused, 0 empty, 0 artifacts moved, 0 internal errors |
| 4,000 random inputs at 40,000 / 90,000 bytes; 12,000 behind `(?:^\|x)`, `(?:^\|x\bx)`, `(?:^\|(?!)x)`, half there and half at the script's `lowsize` limits | 0 newly refused, 0 empty, 0 artifacts moved, 0 internal errors; 36 texts moved, all to `drop -fprefilter` |
| `k286_evidence/pre.py`, 2,500 one-pass inputs at `lowsize` | 17 refusals name a factor, 17 true; 2 name none though one fits |
| scripts/emit_sweep.py, 9,633 patterns | 0 artifact movers in every stream; 5 refusal texts (`drop -fprefilter`, as before), hence its rc 1 |
| ADVICE-3's worst refusal | 1,420 million instructions on both (was 2,977 with the probe) |
| run_fallback_table.sh; run_size_term.sh; limits_check.sh | 342/0; 119 passed, 0 failed, then stopped by my 400 s limit before its last lines (the cloud test runs it whole); rc 0 |
| `make strict`; anchors; cloud population; spec history, plan, doc and CLAUDE.md lints; `summary_lint.py --drift` | rc 0 each |
| S6019, S6014, S6016, S6018, S5017, S696, S5018, S5347, S4926, S5096 | each DETECTED, cloud run 52871318240 at 154dc78dd (no source, test or spec change since) |

The critic's own 1,161 small-limit inputs were not re-run (its generator is not in the review's directory); the 16,000 above stand for them.

## Proposed texts for known_issues.md
**K286: FIXED** (lanes k286, k286b, 2026-12-30; review r437). Every row that retries starts the size term over, in the driver (`size_term_restart`) and not by a cell of the row; `drop-end-mark` was the one row that kept the factor.
Its pattern ships as a hybrid at `K` = 2, also under `-fprefilter`, which had refused it. This holds for a program whose unroll ladder ran: where none ran before the prefilter's row, the prefilter still goes first
(`limits.md` 8.4¶1d). r435's GENERAL-2 went with it: under `-fprefilter` a machine over its limit is answered `drop -fprefilter`. Held by run_fallback_table.sh (i) and S6019; `st_fired`, S6010 and S6015 are gone.

**K288: OPEN in part** (lanes k286, k286b, 2026-12-30; review r437). NAMED now: a factor that the ladder of the first, one-pass run saw fit (`CompileRun.unroll_seen`), in a size refusal of the second run; named, never
chosen. Held by run_fallback_table.sh (i). NOT named: where the first run ends before any ladder, as this entry's own pattern does (`--unroll=1` compiles, the refusal is silent); where the second run is refused by a DFA limit
(r437 ADVICE-1); under `-fno-size-term` or `--unroll=N`, a factor that fits only after a fallback row (r435 GENERAL-5). A second probe that closed the first of these was built and taken out: it refused a pattern that
compiles, with an empty message (r437 GENERAL-1). Next: [PROBE-RUN].

## Proposed plan row

    - [PROBE-RUN] STATE:not-started — a probe is a run of its own that `compile_fitted` asks for
      filed: 2026-12-30 main, from review r437 GENERAL-2
      status (2026-12-30): not started; the one-pass probe that borrowed the run's exits is out
      trigger: the next change that adds a probe, or an exit of an attempt, to the compile driver
      refs: K288; docs/dev/reviews/2026-12-30-r437-k286-code.md GENERAL-2; r435 GENERAL-5
      In: a factor, and whether the one-pass search is allowed. Out: fits or not. Its own end, rows and message, so no exit has to know that it is a probe. It removes `ST_PROBE` and the saved `late_*` refusal, and allows a probe with the fallback rows and at factors other than 1; with it K288 can close.

## OWED RUNS
Verdicts are owed to main as CLOUD-DONE. Later commits touch only this report.

    0b0218ffbab6a3326af78ef420c8d42c8b1ce248  refs/heads/cloud/main/growth/k286b
    0b0218ffbab6a3326af78ef420c8d42c8b1ce248  refs/heads/cloud/main/mechrows/k286b.rows.S6019_S6014_S6016_S6018_S5017_S696_S5018_S5347_S4926_S5096
    0b0218ffbab6a3326af78ef420c8d42c8b1ce248  refs/heads/cloud/main/test/k286b

## STATE AT HANDOFF
Branch lane/k286, not pushed. The rulings file is empty. No box job owed. known_issues.md and plan.md are left to main.
