# checks

## Findings

Baseline (unplanted S): fallbacktable 312/0, tunedial 138/0 (tune-refusals 24/0). Logs: checks/base/, checks/res/<row>/.

C1 CONFIRMED (maintenance) tests/mech/sabotages/S5963_second_round_one_position.sh:10-11. SAB_REACH gives the same output
planted and unplanted ("size cap retry, hybrid" on CAPITALS): CAPITALS ships at the position asked for, so it never needs
the second-round positions the plant removes. The suite goes red correctly (1 cell, CAPITALS(?!letters(72)): "min-size refuses
it, size refuses it") on a different pattern. Fix: reach on that lookahead pattern at --tune=min-size, expecting
"built at --tune=balanced instead".
C2 CONFIRMED (maintenance, minor) S5960/S5962/S5963 reach string "size cap retry, hybrid" is also what a drop with no DFA
overflow prints (S420's own witness family); S5961's "built at --tune=min-size instead" says nothing of a prefilter or overflow.
The reaches would stay satisfied if the witness stopped overflowing (the suites' traces, sel1-collapse@overflow, do say it).
(5960/5961/5962 reaches do differ planted vs clean.)
C3 SUSPECTED (maintenance) src/core/compile.c:5280 `if (!at) dial = ...`: deleted, fallbacktable 312/0, tunedial 138/0,
overflow_prefilter.rxt rc 0. No input found or sought that makes the two rounds' `dial` differ; settle: show one (second-round
asked position refused for a non-byte reason) or call the line unwitnessed/dead.
C4 SUSPECTED (maintenance, likely equivalent) compile.c:5259 `!(dial || run.row_waits)` -> `!dial`: same three all green.
By reading, drop-prefilter is FIT_L_SIZE only and such refusals end RUN_OVER_BYTES, so row_waits implies dial; not proven.

## PROBED-AND-HELD
- S5960: edit took/compiled; fb 4 red, all seq-ovfpfd ("refused, expected to compile"). Right reason.
- S5961: td 13 red (12 tune-refusals "fits by itself: re-aim", plus the nomem run-count cell, collateral). Right reason.
- S5962: fb 1 red, seq-ovfpfd ends nomem@internal after drop-prefilter. Right reason.
- S5963: td 1 red, right reason (C1 is about the reach only).
- W3 (`run.tune_returned = i != 0`): caught by td (1 cell). rxt rc 0.
- Re-anchored S420, S5320, S5322, S5323: each BEFORE matches exactly once and plants its described fault.
  Run: S5320 td 21 red, S5322 td 1 red (--size-cap=refuse cell), S5323 td 1 red (nomem cell). S420 by reading only
  (its suite `resource` not run).
Counts: 8 rows' match checks, 7 rows run, 3 wrong edits.

CRITIC COMPLETE
