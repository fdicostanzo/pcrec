# armfix report (2026-12-04, sonnet)

## Premise test
`grep -n SAB_SUITES tests/mech/sabotages/S3953_lever_listed_unmarked.sh` read `SAB_SUITES="registry"`, as expected. The `registry` arm (matrix ~line 2871) builds registry_check.c and runs compliance_section.py; it never runs tests/registry/axes_registry_check.sh.

## The axesreg arm
New arm `axesreg` in tests/mech/run_sabotage_matrix.sh (beside `axesmemfn`): runs axes_registry_check.sh with `PCREC`/`PCREC_HARNESS` from the plant tree (`make all` builds build/pcrec-harness), scored by `score_arm` from the `checks passed:`/`checks failed:` trailer. Vocabulary entry added to the header; docs/testing.md and tests/mech/CLAUDE.md name it. S3953 now declares `SAB_SUITES="axesreg"`. No other row's SAB_SUITES was touched.

## The reach-arm lint
scripts/check_sab_reach_arms.py. The arm -> script mapping IS readable mechanically: the matrix's `case "$suite" in` dispatch is parsed (119 arms); a script is run by an arm if its basename appears in the arm body or, transitively (depth 3), in a script the body runs. No hand table.
Scope: only `.sh`/`.py` REACH_POP targets are judged. src/ files, `.c` checkers and `.rxt`/`.tsv`/`.txt` data are read by a runner an arm names only indirectly (the harness arm walks every .rxt), so they are counted, not judged.
Population: 244 rows with REACH_POP, 275 targets, 70 script targets judged, 205 counted only.
Flags: with S3953 on `registry` it flags S3953 (control 1, red); after the arm, none (green). A row whose REACH_POP names a script no arm runs: red (control 2). `--selftest` runs both controls in scratch tree copies. Wired into make test as `[REACHARM]` in tests/codegen/run_codegen_tests.sh (after SABANCHOR; population floor 150). scripts/INDEX.md has its line.

## Gates
- lint green; `--selftest`: both controls red, clean green.
- `python3 -I scripts/m6read_check_sab_anchors.py` rc 0.
- `bash -n` on run_sabotage_matrix.sh and run_codegen_tests.sh ok; VALIDATE_ONLY on S3953 S3797 S3798 S71: 4 valid.
- NOT DONE: the by-hand single-row mech run of S3953 (DETECTED reading). The box lock was held by queue job 230-fencefix-test, so I stopped the waiting run rather than duplicate the queue job. The reading is OWED to armfix-mech (S3953 is in it). Triage had measured the script at 1 FAIL / 248 pass on the plant.
- Rulings file: empty, last R-n applied: none.

## STATE AT HANDOFF
Branch lane/armfix, committed. Queue keys: 240-armfix-test (make test via perfrun), 241-armfix-mech (rows S3953 S3797 S3798 S71; expect S3953 DETECTED via axesreg). Gate for the manager: S3953 DETECTED, and no change to S3797/S3798/S71.
