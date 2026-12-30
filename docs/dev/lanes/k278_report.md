# Lane k278: a legal pattern refused as too large (K278, 2026-12-29, opus)

**Answer: fixed.** `\p{Lu}\p{L}{1,80}, \p{Lu}\p{L}{1,80}` (`-e utf8 --features all`) compiles to 57,043 bytes; it was refused at 1,275,810. No pattern that compiled before moves by a byte.

## Cause

- After a DFA has too many states, `sel1-collapse` keeps a smaller prefilter. When that one's text was over a limit, `drop-prefilter` was not asked: `fit_prefilter_applies` required that no DFA had overflowed ("a drop rung and a DFA overflow never share a compile").
- **Class:** K177's, a way back whose condition rests on a premise nobody proved.
- **Rule broken:** `limits.md` §8.4¶1 (a rung applies where its contributor exists; no exclusion was written there), and `coding.md` §5 item 3 in spirit: the guard was never reached by a witness.
- **Releases:** refused in v0.1.0-beta and v0.2.0-beta too, for another reason: the NFA state limit, before any size is known. There `-fno-prefilter` does not help; `--engine=vm` does in v0.2.0-beta (55,330 bytes) and not in v0.1.0-beta. So it is no regression.

## Fixed

- **"Dial position" is the `--tune` position**, not the unroll factor as the brief has it: tieback's four moving patterns compile only through the second run at `--tune=min-size`. The unroll sizes come earlier, inside each run; the drop is after both.
- **The shape: one row, one list, no new mechanism.** `drop-prefilter` stays a row of `fit_rungs[]`. After an overflow its `applies` waits for `dial_spent`. At a final refusal the table is asked whether a row would have answered with that set (`fit_row_waits`, `CompileRun.row_waits`); if so, `compile_fitted`'s existing loop goes through the positions a second time, the one asked for first.
- All positions are in the second round because one pattern needs it: the witness followed by `(?!` 72 letter classes `)` fits without its prefilter only at `balanced` and `speed`. With one position the `--tune` value would decide what compiles (`tuning.md` §5.5¶2).
- Unchanged: `--size-cap=refuse` still refuses; a compound's part has no second round; the diagnostic of a pattern refused throughout is still the first run's.
- **The premise, corrected in all three places:** `compile.c`, `internal.h` at `SDR_NO_PREFILTER`, and `esel_of`, whose internal error now guards only the two drops of a DFA artifact's parts, with the reason that pair cannot meet.
- Spec: `limits.md` §8.4 table row 5, ¶1d (at most seven further runs) and the new ¶5a; one sentence in `tuning.md` §5.5¶2. No abi step.
- **Cost:** a pattern refused after this too takes up to twice as long to be refused. Not timed.

## Movers

- `k278_evidence/movers.py`, base build against new, 7,647 patterns of the corpus and pcrec-bench, both encodings, own flags: 14,168 compile in both with the same bytes, 1,126 are refused in both with the same text, **0 differ**. So no pattern there was refused for this either; the witnesses are tieback's.
- Five of tieback's patterns turn from refused to compiled: the three utf8 ones and the two of five long branches.

## Siblings

- By `grep 's->dfa_disabled' src/core/compile.c`: four retry conditions. `fit_prefilter_applies` was wrong. The other three (`decline-dfa-size`, `sel1-collapse`, `sel1-drop`) use it for "the DFA was not given up yet", which is the fact they need.
- By `grep 'cx->dfa_disabled' src/opt/select_engine.c`: five readers; only `esel_of` held the premise.
- **Lowered-limit sweep** (tieback's `ways.sh` run on this tree; `k278_evidence/ways_summary.txt`): patterns refused after `sel1-collapse` although a smaller form fits: tieback counted 71 before (its run, not repeated here), **0** now, with both compilers. Its other groups are unchanged; they are the design's question, not this bug's.

## Checked

- New: `tests/size/overflow_prefilter.rxt`, 77 cases on 8 patterns (the five, and three neighbours that always fitted), answers from libpcre2 10.46: 0 failures.
- New: rows in `run_fallback_table.sh` (the row sequence, the refusal under the switch, and `(\p{L}{1,160}) \p{Lu}` still shipping with its prefilter) and in `tune_refusals.py`.
- `make strict`, `make test-core`, `make test-rungselect`, `run_fallback_table.sh`, `run_tune_dial.sh` (138 passed), `test-spec-history`, `test-doc-lint`: green. `make test-codegen`: 23 of 23 scripts. `make test-rxtsource` green; corpus pins regenerated, nothing lost.
- Rows S5960 (never dropped), S5961 (dropped before the positions), S5962 (the premise back), S5963 (second round at one position). All four run here and detected (4, 13, 1 and 1 cells red). Four rows re-anchored: S420, S5320, S5322, S5323.
- Not put in the suite: `(?:(?:(?:(?:(?:(?:(?:ab|b)*){7}){7}){7}){7}){7}){7}z`. It is refused before and after, with and without a prefilter: only `--unroll=1` fits it, and that declares less capacity, so the refusal names the option (`limits.md` §8.4¶1d).

## STATE AT HANDOFF

- OWED: none. Last ruling applied: R-BOX (nothing of this lane runs after 00:55).
- Cloud runs sent, not waited for: `test`, `recidentity`, `axes` and `mechrows` (S5960-S5963, S420, S5320, S5322, S5323), all on this branch's tip.
- Not run: `REACH_ONLY=1` over the whole sabotage matrix. No corpus pattern changes its rows, so no witness is expected to move; the cloud rows cover the re-anchored ones.
- For main: the K278 entry is not on this branch, so its FIXED line is yours to write.
