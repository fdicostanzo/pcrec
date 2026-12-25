# CRITIC r362: A = lane/cutsuite a1f7432f1 (K259), B = lane/plantcheck 4b7bb0fbd ([SABCOMPILE]). 2026-12-24

VERDICT: A is sound, land it after its cloud mech run is read. B lands with F1 fixed (or filed); F2/F3 are cheap follow-ups.

## Findings
F1 (B, CONFIRMED, medium) A plant inside `#ifdef PCREC_CAND_TRACE` / `MF_TRACE` is not compiled, yet classed ok.
  Repro: `probe2.py <copy of 4b7bb0fbd> <dir>` (this folder): an undeclared call added to the SAB_AFTER of S3125, S623,
  S626, S812, S1093 -> all five `('ok','')`. Arms: candoracle, fallbacktable, g2pres (these DO build with the define).
  Also in such regions: S3126. (cli/main.c PCREC_HARNESS rows are covered by the second flag set.)
  Fix: when a planted file has such a guard, compile it a second time with the trace/probe -D set; one self-test row.
F2 (B, CONFIRMED, low) The 3 no-recipe rows: 2 have cheap recipes. S-U11: pc4_check.c passes -fsyntax-only with
  `-Ilib -Isrc -Itests/fuzz -Itests/registry` (run). S4004: product_sim.h is included by tests/core/product_check.c (by
  reading). S407 (harness/driver.c) needs a generated gen.h. Then make NO_RECIPE red unless named in a list: today a new
  one passes silently, and the 2000 floor lets about 150 rows drift into not-C / no-recipe unnoticed (by reading).
F3 (B, unlock, propose) "the plant's new text loads": `bash -n` for the 23 .sh plants, python compile() for the 36 .py
  ones, of the 78 "not a C source". Run today: 0 bad. Seconds. Twin of the C case; propose adding.
F4 (B2, PROPOSE ADOPT) A's kind: add tests/core/decline_refusal_check.c (the only unit check that includes a src/ .c
  under -Werror) as one more unit, `-Wall -Wextra -Werror`, for plants in src/ir/dfa.c or a header it includes, on rows
  with `core` in SAB_SUITES: the lane's census is 78 rows. It must be `-c -O1`, NOT -fsyntax-only: on the seven pre-fix
  rows syntax-only misses S3786, S3839, S3869 (unused function), `-c` catches 7/7 (probe3.py). 0.5 s a row: about 40 s
  CPU, 10 s on 4 cores. Land A first (B's tree still has the seven unrepaired rows).
F5 (A, note, no change to block) The spechistory arm reads the FIRST total (`grep -m1`); its runner prints two
  (187, then the hook self-test's 11; run). A red only in the second now reads stopped-rc1 (ANOMALY), before it read
  UNDETECTED. Better than before; follow-up: sum or `tail` there. Same shape for any arm with a child that prints totals.
F6 (A, note, by reading) memfnd27frame still turns "non-zero end, 0 failed" into f=1 = DETECTED (its own `rc` rule),
  against the new rule "a stopped runner has no zero"; a stop after a sub-total would read as a catch. Leave, or say why
  in that arm (its runner's `bad` flag is a real red with no count).

## Answers
A1 None found. No ARMT call is in a pipe or `$(..)`; the emitsweep `{ }` group and registry's `case $?` record correctly;
  the record is a file in $work (one per row id; clean runs get their own mktemp dir); env prefixes still export through the
  shell function (run). Runners exiting 0 after an early stop: none found, by reading each runner's ending and the exit-0
  lines of the six with most (not every skip path audited). `set -u` death under an EXIT trap and a syntax error end
  non-zero (run, bash 5.3). Arms that grep `^SKIP:` before the status read skipped, not 0 failed.
A2 Neither excuse hides a stop. pc4_check has no exit(1) before its end (early returns are 2; a crash is 134/139), and the
  arm links no libpcrec. framebuffer's exit 3 is only after its totals; on the plant side the arm already marks it
  unmeasured before score_arm, so the excuse only serves the clean run.
A3 None found by reading; retired/SKIP exits go to skip_arm first. spec_history on a git-free copy exits 0 (run).
  The measurement is cloud mech run 51726207568 (queued at 23:42): read every `stopped-` cell before landing.
B1 Beyond F1/F2: flags match the Makefile's unit list; a header plant reaches every includer (`gcc -MM`); link errors
  are declared out of scope.
B3 Re-run here: 127 s at 1 job, 2244 rows, 2154 ok, 0 red. On 4 cores about 35-40 s wall beside the self-test (estimate).
  Duplicated only: every row is sourced by bash once per pass (anchor pass and compile pass), seconds. Mech's codegen arm
  does not pay it: the block stands aside in a plant tree (read at the MECH_PLANT_TREE guard).

## Held
K259 rule in one place and enforced by check_matrix_arm_bounds; count > 0 still a detection; clean-tree stop = no count.
B: exact-count apply mirrors the matrix's, second site applied on the first's text, clean file re-checked before a red.

## General form
A is the general form already: (count, status) judged in score_arm. B's is "every plant's NEW text is accepted by each
loader that will read it" (F1 flag sets, F3 bash/python, F4 the -Werror unit): one (unit, flags, mode) table in place of
BUILD_UNITS would hold all three and take the next unit check as a row.

Not run: make, any suite but spec_history, any mech row. Probes and two tree copies left in this folder.

## Rulings (main, 2026-12-24)

- **F1, F2, F3, F4: FIX NOW**, in the table form named under "General form" (one row per unit, flags and mode), on top of A.
- **F5, F6: FIX NOW**, small: the arm reads the total that covers the whole run; the frame arm follows the one rule or says why it cannot.
- A and B land together as one branch, after A's full cloud mech run is read cell by cell for `stopped-`.

