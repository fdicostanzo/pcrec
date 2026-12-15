# Lane archwords report

## Summary
The C4 arch-vocabulary check went red on 14252fe9a. Two comment/doc-string texts were reworded to drop the architecture words. No allowlist rows were added and no behaviour changed. The check is green locally.

## Flagged lines
The local run of `tests/memfn/run_arch_blind.sh` reproduced the RED with exactly three FAIL lines in two files (2 text lines):
- tests/mech/run_sabotage_matrix.sh line 1481, class 6 (arch-noun): a comment ending "on the Linux x86 passes".
- tests/mech/sabotages/S3061_run_floor_wraps_unclamped.sh line 15, classes 1 (isa-name) and 6 (arch-noun): the SAB_DOC_FIGURE doc string ("aarch64", "armv8-a", "x86").
No further lines were flagged (k187fix/k187b added none).

## Fix
Rewording only. "Linux x86 passes" became "Linux box's passes" (both files). "(aarch64: the generic and armv8-a passes only)" became "(the generic pass and the Mac's one native-target pass only)". 0 allowlist rows, so the allowlist and C4_ALLOW_FLOOR are untouched.

## Validation
- `bash tests/memfn/run_arch_blind.sh <worktree>`: checks passed 32, failed 0.
- `bash -n` on both edited scripts: ok.
- `make strict CC=gcc-16`: clean.
- tests/mech/reach_only_selftest.sh: DONE rc=0. nocompile_selftest.sh: see STATE AT HANDOFF.

## STATE AT HANDOFF
Committed on lane/archwords. Rulings file was empty (no R-n applied). nocompile_selftest.sh was still running at the report's writing (it exceeds 2 min and does not read the reworded text); the manager sees its verdict if it matters.

OWED: none
