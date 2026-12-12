# mechfam report

## Summary
The mech matrix now judges SAB_FAMILY before the reach probe, in the normal path and in REACH_ONLY=1. An other-family row reads SKIPPED-other-family and is counted, and it can no longer read UNREACHED or MISSED. This fixes the k1 red, where S4505 read UNREACHED on amd64 because its witness line is own-family-only. No emitted byte moves, and no abi bump is needed.

## Fix
Premise confirmed at e471b38cf: the reach probe was at L1769-1800 and the SAB_FAMILY skip at L1854-1862 of tests/mech/run_sabotage_matrix.sh.
- The skip block moved ahead of the reach block (and ahead of the REACH_ONLY no-probe exit). Its unknown-family FATAL moved with it. Its reach column now reads `family-skip`, since reach never ran.
- The REACH_ONLY trailer gained `other-family-skipped=N`.
- The header doc for SAB_FAMILY now says reach does not run either. The other family's own REACH_ONLY run holds text-only reach of that family's rows.

## Drill
The drill row is tests/mech/reach_only_selftest.sh row Sx4, tagged with the non-host family (read from `pcrec --list-cpu-targets`) and a witness absent on this host.
- Before (the old runner, the new self-test):
  - REACH_ONLY: rc=1, Sx4 `UNREACHED ... reach:MISSING(1/1)`.
  - Normal run: `NOT-RUN (unreached) ... UNEXPECTED`.
- After:
  - REACH_ONLY: rc=0, Sx4 reads SKIPPED-other-family, the trailer reads `other-family-skipped=1`.
  - Normal run: SKIPPED-other-family, `unreached: 0 ... other-family-skipped: 1`.
  - All 11 self-test checks are green.

## Validation
All on the Mac (arm64, CC=gcc-16) at the fixed runner.
- S4500-S4506 read DETECTED, apart from S4504 which reads DETECTED-BUILD. S3104 reads SKIPPED-other-family (row amd64, host arm64).
- The first 8-row run hit my 1500 s timeout during S4506, and an edit I made mid-run later broke the S4506 re-run (rc=2). A final run of S4505, S4506 and S3104 on the final script read `unexpected: 0, unreached: 0, other-family-skipped: 1`, with S4505 and S4506 DETECTED. S4500-S4504 ran on the pre-doc-reword script; the reword touched only comment text.
- reach_only_selftest.sh passes (11/11 checks).
- The first run_arch_blind.sh flagged 2 new arch-nouns in my wording, which I reworded. The final run is 32 passed, 0 failed.
- scripts/m6read_check_sab_anchors.py: all anchors resolve (1715 sabotages checked).
- nocompile_selftest.sh was not run to completion.

## Linux legs
Not run here. Main re-queues k1 and k4 (REACH_ONLY) at the merged sha. Expected on k1: `unexpected: 0, unreached: 0, other-family-skipped: 6`, with S4506 and S3104 DETECTED. k4's trailer gains the `other-family-skipped=` field.

## STATE AT HANDOFF
Branch lane/mechfam is committed. The Mac suite lock is released. The rulings file mechfam_rulings.md is empty, so it has no last entry.
OWED: none
