# Lane k278b: review r421's fixes to K278, and K281 (2026-12-30, opus)

**Answer: both bugs are mended, and no pattern that compiled before moves by a byte.** The review's `big_pattern.txt`
ships without its prefilter and with its 1,029 islands. K281's pattern gets its size refusal instead of an internal error.
One part of K281 is left for main: its stamp, which the spec writes down as intended (below).

## Fixed

- **F1**, by the review's patch. The waiting row is asked for at every arrival: it waits where the table, with nothing
  waiting, takes another row (`fit_row_waits`, `src/core/compile.c`).
  - Judged as asked: yes, a wait noted early can send a refusal that has no waiting row any more into a second round. That is
    the point: at the arrival where it waited, the second round takes the other road. If that road fails too, the first
    refusal is still the answer, so it costs time only.
  - Measured: of 1,126 refused compiles of the population, none takes one retry more than on lane/k278
    (`k278b_evidence/rounds.txt`).
- **Its test.** The shape needs no lowered limit: three public options and 3 s reach it. So the cell in
  `run_fallback_table.sh` (`seq-islwait`) runs at the shipped node limit, not at a lowered one as ruled; that limit has no `-D`.
- **By name in the comparison** (`K278-islands`). As the list was, no cell could reach it: at `--unroll=1` the pattern is small,
  and the default finds that by itself. A row can now carry the flag `8`, which holds every form at `--unroll=8`. S5965 reds it there too.
- **F7, F8:** no witness came free; left.
- **F2, F4, F5:** `limits.md` §8.4¶5a. A refusal costs 2.2 to 4.6 times ¶5's, with the reason; `_ENGINE_WHY` names the overflow
  only where the DFA was to be the engine; the `declined-lookaround-dfa` exception. `esel_of`'s comment says the same (F3, F4).
- **F6:** S5963's reach is the pattern its suite reds on, at `--tune=min-size`.
- **K281:** one condition, `!dfa_disabled`, in `fit_premul_applies`. `fit_anchored_applies` needs none: after an overflow
  selection answers the VM, so no anchored machine is built. The premise in `esel_of` now says why it holds. Cells `seq-never`
  and `seq-neverbig` (25,000 letters, lowered limits).
- **K281's stamp is not changed.** `RX_ENGINE "dfa"` with `"collapsed-prefilter"` is what `match_api.md` §6.3.3¶3 promises in the
  row `"selected"`: the switch to the empty artifact "keeps the value of the rung it was built on". Another value is a change
  of that contract, not a bug's one condition. Shape, if main wants it: the switch in `compile_driver` ([NEVER-MATCH]) writes
  `fit.engine_sel`, with the spec row and the value sets of the two checks.

## The cloud's reds: three checks, no finding in the artifacts

- **[linkage]** and **DD12a(i)** are one cause: `RX_VM_PREFILTER_WHY` quotes the size of the refused text, and that text differs
  (`.flags`; the utf8 entries). I diffed the artifacts of both patterns: that number is all that differs outside what the checks
  already take out. Search and program are the same.
  - [linkage]: only N of that one stamp, only where nothing else differs, printed and counted (2). Three controls run each time:
    a second difference, and another limit, still differ.
  - DD12a(i): a new counted value, `prefilter_why_size`; the limit stays compared.
- **[sel]**: the check is wrong, the stamps are right. `match_api.md` §6.3.3¶3 names this case: `size-cap-retry`, prefilter
  `"none"`, with `RX_VM_PREFILTER_WHY`. No corpus pattern had been one. It is accepted only with that WHY, and counted.
- When I last looked, test/waycmp and test/k278 still had shards open (10 and 4); their reds so far are these.

## Movers

- `k278_evidence/movers.py`, cc77407b5 against this branch before main was merged in: 7,655 patterns, two encodings. 14,177
  compile in both with the same bytes, 1,126 are refused in both with the same text, 7 turn from refused to compiled (K278's
  own, in `tests/size/overflow_prefilter.rxt`), **0 others** (`k278b_evidence/movers.tsv`). K281 moves none.

## Checked

- `run_fallback_table.sh` 323 of 323, `run_tune_dial.sh` 138 of 138, `run_prefilter_collapse.sh` 72 of 72 (before the merge),
  `run_encoding_checks.sh` 13 of 13, `run_recursion_identity.sh` unit linkage green; `make strict`, `test-core`,
  `test-rungselect`, `test-registry`, `test-doc-lint`, `test-spec-history`, `test-plan-lint` green.
- Sabotage, run here: S5962, S5963 (1 cell red), S5965 (4), S5966 (1), all detected. S252 re-anchored (one more conjunct), not run here.
- Main merged (029d24b38); shard table regenerated; FILEPIN and ABASEPIN self-pinned to that merge.
- No `.rxt` row for the two shapes: one needs raised limits, the other 490,000 characters or a lowered limit. They are the cells above.

## STATE AT HANDOFF

- OWED: none by this lane. Cloud runs sent as the last act, not waited for: `test`, `recidentity`, and `mechrows` (S252, S420,
  S5320, S5322, S5323, S5960 to S5966).
- Not run here: the whole `make test`, `make test-codegen` as a whole, units 1 to 4 of the identity gate (the cloud runs have them).
- For main: the K278 and K281 lines in `known_issues.md` are yours. Last ruling applied: the brief's seven; the rulings file is empty.
