# Lane k286: a factor chosen for one artifact and kept for another (K286, K288)

STATE: complete but for the cloud runs

## Result
Both bugs are fixed, as a class. A pattern past the size limits no longer loses its prefilter, or is refused, because the unroll factor of an earlier, refused artifact was kept: after every fallback row the factor
is chosen again. A refusal names a factor that only the first run saw fit. No corpus artifact moves; no input is newly refused; no answer differs.

- K286's pattern ships as a hybrid at `K` = 2, by default (was: no prefilter) and under `-fprefilter`, with or without `-fno-prefilter-collapse` (both were refused). Of the 1,320 extreme inputs of r432, 40 get their
  prefilter back.
- K288's pattern is still refused, and the refusal says `try --unroll=1`, which compiles.
- Compiling the 40 takes 0.76 to 0.97 of the instructions it took. The worst ratio seen is 1.21 (a refusal).

## Census of the retry table
"Restart before" is the row's cell; now the driver restarts after EVERY row that retries, whatever the cell says.

| row | changes the artifact | can follow a ladder run | restart before | was that right |
|---|---|---|---|---|
| `nomem`, `refuse`, `size-term-trial` | no | - | no | yes |
| `decline-split` | yes | no: taken before the term records anything, denied from then on | no | yes |
| `decline-product` | yes | no: only an attempt that chose the DFA; the ladder is the VM's | no | yes |
| `sel1-collapse`, `sel1-drop` | yes | no: an overflow comes before any text, so the default attempt of the same rows met it first | no | yes |
| `drop-compound`, `drop-landmark-walk`, `drop-anchored`, `drop-premul`, `decline-dfa-size` | yes | no: DFA artifacts only | no | yes |
| `drop-end-mark` | yes, also a VM hybrid's prefilter | YES | no | NO: K286 |
| `unroll-rescue` | the factor itself | is the ladder | - | yes |
| `prefilter-collapse`, `drop-handoff`, `drop-prefilter`, `drop-islands` | yes | yes | yes | yes |

One row was wrong. The rule no longer hangs on a cell: a new row cannot forget it. The `restart` cell stays for the attempt bound alone, and the trace build aborts if a row without it is taken on a final attempt (0
times in 4,747 inputs). The special case that zeroed a stopped attempt's sizes (K207) is gone; the general restart does it (S5017 re-aimed).

## What changed
- `src/core/compile.c`: the restart after every row; `drop-end-mark`'s cell; that row is not asked past the VM-node limit, where it cannot help and would now cost six attempts.
- Attempts: the formula gives 94, 93 without the harness lever (`limits.md` 8.4¶1d said 79, its only reader). By argument: each row fires at most once before the late ladder and once after it; every restarting row
  (five now) adds one ladder run of six and, after the late ladder, one default attempt; one more is K288's probe. The late part does not count `sel1-*` again: they can fire there only where the five DFA-only rows,
  which are counted, cannot fire at all. Largest seen: 47, over 4,747 inputs.
- `st_fired`, S6010 and S6015 are removed. Proof: it was written on every ladder attempt; a final attempt is entered only from a ladder attempt; only a row changes what it was compared with, and every row now leaves
  for a default attempt. So the two were always equal. S6016 and S6018 still hold the self-check.
- K288 needed two parts. (a) A run's ladder leaves the largest factor it saw fit in `CompileRun`, for advice only. (b) The K entry's own pattern runs NO ladder in its first run: that attempt stops at three times the
  limit and ends the run. There the refused compile makes one more attempt at `K` = 1 with the one-pass search, which is what `--unroll=1` starts with. It costs 3 % and 16 % on the two forms of that pattern.
- GENERAL-2: cheap, done. Under `-fprefilter` the machine over its limit is the VM's own prefilter, so `--engine=vm` never helps; the text now says `drop -fprefilter`. On the five corpus patterns that show it, that
  compiles.
- Spec: `limits.md` 8.4¶1c, ¶1d, ¶4; `tuning.md` 2.11¶3.

## For main to rule: should the second run also CHOOSE the first run's factor?
Not built. Of 14,500 random one-pass patterns at limits of 40,000 / 60,000 bytes, 14 ship without their prefilter where only the one-pass form at a smaller factor would keep it. My advice is no: a narrow window, and
the choice would need a third run. Another 111 ship without it where a smaller factor keeps it in either form; that is K207's ruled order (a pattern another rung can fit keeps the default factor).

## Not fixed
GENERAL-5, as noted by r435: under `-fno-size-term` the probe at `K` = 1 runs without the fallback rows, so 15 of the 14,500 refusals name no factor though one compiles. All 15 have that option.

## Validation
| check | result |
|---|---|
| r432's 1,320 inputs, shipped limits | 1,280 same (380 refused in both), 40 moved, 0 newly refused, 0 internal errors |
| the 40: 34 at `K` = 1 `size-model`, 6 at `K` = 2 `cap-rescue` | all `none` -> `hybrid`, stamp `size-cap-retry` (`drop-end-mark` fired); was `overflowed-prefilter` 22, `size-cap-retry` 18 |
| stamps of the 40: each against its own explicit `--unroll=K` artifact | the same text but for the line `UNROLL_K_WHY`: 0 wrong stamps |
| answers of the 40, 29 texts each, libpcre2 | 0 differ; on 58 texts the old artifact gave up and the new one answers |
| 12,000 random inputs at two lowered limit pairs | 0 artifacts moved, 0 newly refused, 0 internal errors; 44 refusal texts moved |
| 14,500 random one-pass inputs | 0 artifacts moved; 202 refusals name a factor, 202 true |
| hard.py's 57 patterns (it is r436's, not r432's), four option sets | 228 compiles, 0 differ |
| scripts/emit_sweep.py against 931ead45a, 9,633 patterns | 0 artifact movers in every stream; 5 refusal texts under `-fprefilter` (GENERAL-2), hence its rc 1 |
| 300 random large inputs, shipped limits | 1 artifact moved (its exact prefilter instead of the count-collapsed one; 29 texts, 0 differ), 0 newly refused |
| compile instructions: the 40, 72 refusals, K285's 501 and 550 units | 0.76 to 1.21 of before; none doubles. The highest, 550 units: 43.5G -> 52.3G |
| ASan + UBSan compiler | 151 inputs, among them the 40, K285's and K288's patterns: 0 reports |
| run_fallback_table.sh; `make test-codegen`; size-term, core, prefilter and VM suites | 340/0; 23/23 scripts; rc 0 each |
| S6014, S6016, S6018, S6019 (new), S5017, each alone; reach pass over all rows | DETECTED; 1,602 reached, 0 unreached |
| `make strict`, the four doc lints, anchors, cloud population; growth edges `end_tail` 499/501, `late_pf` 146/147 | rc 0; unchanged |

Tests: run_fallback_table.sh section (i): K286's pattern under three option sets and its trace; K288's pattern in two forms and a small one whose first run has a ladder. decline_refusal_check.c: six cells for the
forced prefilter. Programs: `k286_evidence/count.py`, `pre.py`, beside `k285b_evidence/`. `summary_lint.py --drift` names search_kit.md, not from this lane.

## Proposed texts for known_issues.md
**K286: FIXED** (lane k286, 2026-12-30). Every row that retries starts the size term over, in the driver and not by a cell of the row; `drop-end-mark` was the one row that kept the factor. Its pattern ships as a
hybrid at `K` = 2, also under `-fprefilter`, which had refused it. r435's GENERAL-2 went with it: under `-fprefilter` a machine over its limit is answered `drop -fprefilter`. Held by run_fallback_table.sh (i) and
S6019; `st_fired`, S6010 and S6015 are gone.

**K288: FIXED** (lane k286, 2026-12-30). The refusal names a factor that fits: the largest a ladder of any run at the caller's `--tune` position saw fit (`CompileRun.unroll_seen`), or 1 where one more attempt at `K`
= 1 with the one-pass search fits, since the entry's own pattern runs no ladder in its first run. The factor is named, never chosen. Held by run_fallback_table.sh (i). Left: under `-fno-size-term` a refusal can
still name none (r435 GENERAL-5).

## OWED RUNS
Verdicts are owed to main as CLOUD-DONE; later commits touch only this report. `mechrows` holds the other re-aimed rows and those that plant a `restart` or `retries` cell.

    db1a58430dae71db4e965b530b4b8d4ac3641ad7  refs/heads/cloud/main/test/k286
    db1a58430dae71db4e965b530b4b8d4ac3641ad7  refs/heads/cloud/main/growth/k286
    db1a58430dae71db4e965b530b4b8d4ac3641ad7  refs/heads/cloud/main/mechrows/k286.rows.S5018_S5347_S696_S4926_S5096_S5097_S1710_S630_S4434_S638_S5497_S5498_S5499_S4924

## STATE AT HANDOFF
Branch lane/k286, not pushed. No rulings file, no box job owed. known_issues.md is left to main.
