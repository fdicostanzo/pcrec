# Lane k278c: r422's four small fixes (2026-12-30, sonnet)

**Done.** F1, F3 and F4 fixed; no compiled artifact of the corpus or bench moves, and no refusal text of them moves either.
K282 (F2) untouched. Cloud runs sent after this report; their verdicts are OWED.

## Fixed

- **F1** (`compile_fitted`, `src/core/compile.c`): r422's patch. A refusal is now that of the last run at the position
  asked for (the second round's where it ran there, else the first run's); the comment above the function, `limits.md`
  8.4 para 5 and `tuning.md` 5.5 para 2 say so. Premise seen first: pattern H refused naming no option, `--unroll=1` compiled it.
- **H as a cell** (`run_fallback_table.sh`): the refusal names a factor and that factor compiles (it names `--unroll=3`).
- **F3**: `shape` row `pwhy-sizecap-ovf` on K278's pattern. With `pa.diff` planted: 324 pass, 1 fail
  ("hybrid 7 > 1000000").
- **F4**: floor of 1 on `[sel]`'s dropped count (`run_prefilter_collapse.sh`). With `pb.diff` planted it fails
  ("no artifact of the sweep says .. dropped a hybrid for size"; a K39 cell reds too, as r422 said).
- **S5967** (the first run's text put back): DETECTED, 1 fail / 324 pass; shard-table row added by hand.

## Movers

`k278_evidence/movers.py`, build before the change against build after, 7,655 patterns in two encodings:
14,184 compile to the same bytes, 1,126 refuse with the same text, **0 differ**. So there is no moved text to list.
The one text seen to move is pattern H's (not in the population): it now ends "lower a count, try --unroll=3, or raise
--max-emit-code-bytes"; `--unroll=3` compiles it. Under `-fno-prefilter` the text is the same as before the change.

## Checks

`make strict`, `test-core`, `test-rungselect`, `test-registry`, `test-doc-lint`, `test-spec-history`: exit 0.
`run_vm_identity.sh`: 11 pass, 0 fail (no re-pin asked). `run_fallback_table.sh`: 325/0. `run_prefilter_collapse.sh`:
exit 0. `tune_refusals.py`: 24 pass, 0 fail. `cloud_population.sh`, `check_sab_reach_arms.py --selftest`,
`m6read_check_sab_anchors.py`, `summary_lint.py --drift`: green, 0 drift.

## STATE AT HANDOFF

Owed: the cloud runs' verdicts (test, recidentity, axes, mechrows S252 S420 S5320 S5322 S5323 S5960-S5967; name k278c,
owner main). Rulings file: empty at every read. Land after those runs (r422's disposition).
