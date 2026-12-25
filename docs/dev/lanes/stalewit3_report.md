# stalewit3: planted bug S696 that our tests no longer reached (2026-12-25)

## Summary

S696 re-witnessed. Tests only; no `src/`, `lib/`, `cli/`, `memfn/` change; no new ids (S5450-S5452 unused).

- Stale since: K207's late ladder (merge `12a86bf88`). Planted, `(?:aa|a){8,12}+ab` under lowsize is refused at `12a86bf88^1` and compiles at `12a86bf88` (K=4, `cap-rescue`), the artifact the clean tree ships: the late ladder re-runs from the caller's K and rescues the leaked restart.
- Still wrong for a user: yes, in the stamp. `(?>a){8,30}?c` under lowsize ships `_UNROLL_K_WHY "option"` with no `--unroll` (clean: `size-model-declined`); `option` means an explicit `--unroll` (docs/spec/tuning.md §2.16). Only at lowered limits; no refusal or K difference found.
- Repair: run_size_term.sh §10 uses that pattern. Reach: with raised limits the compiler ships the hybrid with a ladder value (a ladder ran before the restart), and at lowsize `VM_PREFILTER_WHY` says a row restarted. Verdict: the shipped `_UNROLL_K_WHY` is a ladder value. Python `re` agrees on 14 subjects.

## Decisions

- The old witness is replaced, not kept: it passes with the fault planted.
- The verdict reads the stamp's promise, not the plant's text or a name in `compile.c` (lane/landstack9 is changing that file).
- Sweep of 7,026 patterns (corpus plus constructed), default and `--tune=min-size`, lowsize, clean against planted: one differed, the witness.
- One sentence added to K100 (docs/dev/known_issues.md).

## Checks run

- One matrix run over the 32 `sizeterm` rows (S696 among them) at `833c3c94c` (local, `PCREC_BOXLOCK=0`, `PROCS=3`, not the cloud `mechrows` run): 0 undetected, 0 unreached, 0 unexpected, 0 anomalies.
- Clean tree: run_size_term.sh three times side by side, 122 passed, 0 failed each.
- `make strict`, `test-doc-lint`, `test-claudemd-size`, `test-plan-lint`, `test-spec-history`, sabotage anchors, `cloud_population.sh`, `check_sab_reach_arms.py --selftest` green.
- `summary_lint --drift`: 2 summaries drifted (captures_tdfa, checkers_lookaround), none by this lane.
- No `.rxt` change, so no pins moved; no row added or deleted.

## State at handoff

Branch `lane/stalewit3`, committed. Rulings applied: none written. Nothing owed.
