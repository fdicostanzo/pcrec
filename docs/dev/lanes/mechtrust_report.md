# Lane mechtrust: the repairs of review r362

## Summary

`lane/plantcheck` and `lane/cutsuite` (K259) are joined on `lane/mechtrust`; r362's F1 to F6 are repaired on top. No `src/` change, no abi, no id.

- F1 to F4: one table `LOADERS` (unit, flags, mode, when) in `scripts/m6read_check_sab_anchors.py`. A guarded plant is also built with the four trace/probe macros; the two core unit checks are built `-c -O1 -Werror`; `.sh` and `.py` plants are read by `bash -n` and `compile()`; a row with no recipe is red unless `NO_RECIPE_OK` names it (S407 only).
- F5: the `spechistory` arm sums its runner's two totals.
- F6: `memfnd27frame` counts 1 only for a broken floor; any other non-zero end with 0 failed stays 0, which reads as stopped.

## Decisions

- A check's own unit is built only for rows whose `SAB_SUITES` names its arm: a header plant in another arm is not held to it.
- `product_check.c` is built like `decline_refusal_check.c` (both are `unit_build` checks).
- No single total covers `spechistory`, so the arm sums. A missing second total leaves a non-zero status, which `score_arm` reads.

## Checks run

- Compile pass on the whole table, 1 job, 4 shards: 2244 rows, 2215 compile, 0 red, 19 with no loader, 9 meant not to build, 1 with no recipe (S407). About 250 s in all.
- F1: the review's five rows with an undeclared call are red, and all five read `ok` with the trace rows removed.
- F4: the seven pre-repair plants (from 4b7bb0fbd) are red, 7 of 7, and 7 of 7 read `ok` with the `build` rows removed.
- The compile pass's unit rows: 22 of 22 ok. Each new loader has one.
- Anchor check with runner plants: green. `check_matrix_arm_bounds.py`: 0 unbounded, self-test 0 failed.
- Not run here: the whole `--selftest`, `make test-codegen`, any mech row (box rule: one process).

## State at handoff

OWED to main: the cloud `test` run (exercises `[SABCOMPILE]` and the self-test) and the cloud `mechrows` run of S748, S749, S3120 to S3124 (the arms of F5 and F6; a `stopped-` cell there is a finding). Keys are in the handback. A's full cloud mech run is still to be read cell by cell, as r362 rules. Rulings file: no entry at the last read.
