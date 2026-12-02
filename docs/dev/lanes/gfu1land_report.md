# gfu1land report

## STATE AT HANDOFF

Branch lane/gfu1land (from lane/gfu1fix 768355583), rider commit 7a92eb0d2. The rulings file was empty; no R-n applied.
OWED: none
Comments, docs and one check's REACH only; no emitted byte moved.

## FINDINGS APPLIED

- G1: architecture.md register row 19 rewritten with the F12 status text from gfu1fix's report (done for the three named sites plus the two new tables; remaining walkers listed; unlocks row 46).
- G2: graph_form.md §2.4 gains an "As built (U1, r143/r145)" paragraph (loud failure is the accessor's at its first reader; S1640 retired; product raise moved to U2); the row-writer plant text now says the accessor's loud failure and a `RX_ENGINE "vm"` REACH; the units-table U1 cell drops the `pcrec_lb_raise` product raise and S1640.
- G3: select_engine.c (THE MECHANISM block) and internal.h (`pcrec_ast_stamp`'s comment) carry the A_LOOK exception (loud internal error, plant S3719).
- G4: S3686's REACH now also greps `#define RX_ENGINE "vm"`, as S3718 does.

## GATES

Run as one boxqueue job (200-gfu1land-gates, GREEN, rc 0, 261 s): make -j16, make strict, make test-codegen, sab anchors script, make -s test-plan-lint, make -s test-doc-lint, mech S3686 (DETECTED, reach:ok(1/1), corpus 39 fail / 34 pass). Every GATE-RC line was 0. Log: worktrees/.boxqueue/done/20261202T055204.542198178-200-gfu1land-gates/job.log
