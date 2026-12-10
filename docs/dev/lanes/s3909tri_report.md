# s3909tri report

## Summary
Class (b)-shaped, no src/ change: S3909 plants, REACHes its site and its
witness case still runs, but the plant no longer moves the witness's
measured value. Cause: U3 step 1 R1 (u3s1, 2026-12-08; b85df78bc /
bf16468ba) made the K=512 copies of `(?:ab(?<=ab)){512}` share ONE checker
slot (node-keyed `nfa_chk`), so the projection drops nothing there: clean
1,323,030 vs plant 1,323,032 against a +-7% window. Last green mech was
12-06 (01d5cdaa1), before R1. Reproduced locally (run twice, UNDETECTED
both); not a cloud flake. Fix: a new count row in tests/core/product_check.c
on 8 DISTINCT lookbehind nodes (one slot each), narrow window; S3909's
SAB_REACH_POP re-aimed at it.

## Diagnosis
- Plant applies (1 site, dfa.c step_prod) and the old REACH passes (the row
  is in the file): REACH only proves the case EXISTS, not that the plant
  moves its value.
- Probed 20+ shapes with a scratch build of product_check (clean vs plant,
  `counts` mode): the plant's charge effect is now <= ~1.5% on every shape
  (+2 on the K=512 row; +42 of 5,333 on the 8-node row). Only distinct
  nodes give the projection tuples to drop.
- CLASS (D203): a REACH/count-window witness whose tolerance (+-7%) is
  wider than the plant's effect, after a landing that shrank the effect.
  The REACH line passes because the case is present; the measurement it
  depends on is not re-proved at landing, and rows are only run in mech
  (cloud/nightly), so a re-pin of the window or an effect-shrinking
  landing is not checked against the plant. Siblings: 78 mech rows reach
  through product_check.c populations; 8 of them name a count-row pattern
  (S3842, S3866, S3870, S3904, S3905, S3908, S3909, S3911). Of these,
  S3842/S3904 share S3909's K=512 pattern, so R1 may have dulled them too
  -- but this cloud run reported only S3909 undetected, so they still
  detect (not re-measured here).

## Fix
Commit on lane/s3909tri: product_check.c count row
`(?:abc(?<=abc)|...|hij(?<=hij))*z` window [5290,5360] (clean 5,333; plant
5,375), PRODUCT_CHECK_PASS 844 -> 845, S3909 REACH_POP re-aimed.
Verified: `run_sabotage_matrix.sh S3909` DETECTED (core 1 fail / 26 pass);
clean worktree `tests/core/run_core_tests.sh` rc=0, product_check 845
green. The window is deliberately narrow (+-0.65%): any change to this
build's charging re-pins it.

## STATE AT HANDOFF
Rulings file read: empty/none. Cloud run owed: mechrows S3909 on the tip.
Not run: full `make test` (core suite only).
