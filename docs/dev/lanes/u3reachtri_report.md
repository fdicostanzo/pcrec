# u3reachtri: triage of the RED box job 100-main-u3flip-reach (lane u3reachtri, sonnet, 2026-12-13)

## Red line
`mech-reach-only: DONE rc=1 rows=1715 reached=988 unreached=1 declared-unreached=16 now-reached=0 no-probe=709
other-family-skipped=1 at e4117230d`; the one red: `S3405-forward-reentry-at-negative-k  reach:MISSING(1/1)`.
Job dir: worktrees/.boxqueue/failed/20261213T152602.339639800-100-main-u3flip-reach (job file sound: make, then REACH_ONLY=1 matrix).

## Rows
Exactly ONE row is unreached: S3405. None of the design's binding rows (S122-S125, S127, S129-S132, S140) is red, so each
kept at least one default REACH witness. The 59 rows whose lever word 822f47be7 dropped from SAB_REACH all reached
(none is in the unreached list); the 16 declared-unreached rows are the standing allowlist, `now-reached=0`.

## Cause per row
S3405: class (a), a witness the flip moved off its site. Its probe `--features all ... (?<=xyz)a+xyz` asserted
`RX_DFA_PREFILTER "memchr"` and `RX_REQ_HANDOFF "-3"`. By default the pattern now compiles to the DFA
(`RX_ENGINE "dfa"`, `RX_DFA_PREFILTER "handoff"`, REQ_HANDOFF still -3), so the VM forward-scan re-entry site the plant removes
(`req_k_reentry_sound`, src/gen/emit_dfa.c:10323) is not reached. With `-fno-long-lookaround-dfa` the artifact is the old
one (vm, memchr, -3). Measured on the planted tree: default compile succeeds silently (the plant is NOT detected by default,
so the detector row in tests/codegen/run_prechecks.sh [5.12a] was also moved off its site, not only the probe);
with the deny the compile refuses ("a prefilter keeps a re-entry site at a negative K"), the detection the row records.
The flip lane's 822f47be7 did not touch S3405 (it re-aimed other witnesses, found by test-codegen; S3405's [5.12a] row
passed by default only because it asserts the -3/-3 pin, which the DFA artifact also carries, so the codegen check hid the loss).

## Defect class
Witness-moved-by-default-flip: a plant whose witness pattern is a lookaround now lands on the DFA. House mechanism:
checkers.md Step 4 binding checks / r126 A10 (each moved row keeps a surviving witness, else the row's command gains the
deny). Not in src/. Sibling count: `grep -l -e 'RX_DFA_PREFILTER "memchr"' tests/mech/sabotages/*.sh` rows with a lookaround
witness were all reached in this run (the REACH_ONLY probe covers every row: unreached=1), so no sibling is red; two
siblings that name the same pattern (S3483, S4481) reached. Class-level fix: a plant whose site is a VM-only route names
the deny in BOTH its REACH probe and its detector row. Allowlist untouched (no declared-unreached row added).

## Fix
- tests/mech/sabotages/S3405_forward_reentry_at_negative_k.sh: SAB_REACH gains `-fno-long-lookaround-dfa`; header note.
- tests/codegen/run_prechecks.sh [5.12a]: the `(?<=xyz)a+xyz` hand row's flags gain `-fno-long-lookaround-dfa` (same style
  as the existing `--engine=vm` rows beside it; expectations -3/-3 unchanged).
No new sabotage id, no src/ edit.

## Re-validation
- REACH probe by hand on the lane build: prints REACH-WL17 (the row's own expectation).
- Plant by hand (line 10323 replaced by the sabotage's AFTER text, rebuilt, restored, rebuilt): deny compile refuses
  (detected); default compile succeeds (the old detector would have missed it). Tree restored; `git status` shows only the two edits.
- The queued REACH_ONLY run of S3405 through scripts/boxlock waited behind the queue (job 100-main-u3flip-test) and was
  cancelled by me; the full matrix REACH_ONLY re-run is OWED to the landing (the manager's queue), expected rc=0.
  Not run: the whole of run_prechecks.sh and `tests/mech/run_sabotage_matrix.sh S3405` (box held by queue jobs).

## STATE AT HANDOFF
Branch lane/u3reachtri = lane/u3flip tip e4117230d + one commit (the two files above). No class (b) found: no repro to report.
Rulings file empty; no R-n applied. Merge note: the u3flip landing takes this commit (or the lane re-applies the same
two-line change).
OWED: none (deliver file says none; the landing re-runs the REACH_ONLY matrix and run_prechecks.sh on its own tree as usual).
