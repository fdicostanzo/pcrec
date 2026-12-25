# Lane landmt: the planted-bug judging fixes merged with main and tested

## Summary

`lane/mechtrust` a0a30824f is merged into `lane/landmt` (from main 09e812d71) as cf7995d9c. One conflict, the lanes history index: both sides' lines kept. K259's entry now says where the fix lands; one suite-ledger line. Main has not moved and was not written.

## Decisions

- No row needed repair: every compiled plant in the merged tree compiles.
- Ledger line marked `none` (tests, scripts and docs; no `src/` change).
- Summary drift (checkers_lookaround, pred_mapping, search_kit) is not from this landing: it touches neither the plan nor decisions. Not edited.

## Checks run

- `make -j4 CC=gcc` and `make strict`: rc 0.
- Compile pass, whole table, 4 jobs: 2251 rows, 2222 compile, 0 red, 19 with no loader, 9 meant not to build, 1 with no recipe (S407).
- Anchor check with runner plants: green. `check_matrix_arm_bounds.py`: 0 unbounded.
- `test-plan-lint`, `test-doc-lint`, `test-claudemd-size`, `test-spec-history`: rc 0.
- `make test-codegen` under the box lock at 34f13fc97: finished, no `***` line, every printed total 0 failed.
- Not run here: any mech row.

## State at handoff

OWED to main: the `make test` job on this branch's tip (queue batch of owner main, stage `landmt-test`; key in the handback), and main's reading of cloud mech run 51726207568 before main moves to this merge. No entry in the rulings file.
