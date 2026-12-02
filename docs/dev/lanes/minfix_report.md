# minfix: review r139 FIX-NOW items on lane/minbuild ([DFA-MIN-FAST] B1+B2)

Lane minfix (sonnet), 2026-12-01/02. Branch `lane/minfix` = lane/minbuild tip a94006015 plus comments, one check arm and figures. No behaviour change.

## STATE AT HANDOFF

- Done. Commits: 601ee8a82 (all edits; S3663 temporarily on the harness arm for the re-measure), 4b0cb6bc3 (S3663 back to core, reason recorded); the report commit follows. Rulings file `minfix_rulings.md` was empty: no R-n applied.
- OWED: none (the cloud verdicts arrive as CLOUD-DONE to owner minfix).

## FINDINGS APPLIED

- SOUNDNESS-1: `src/core/internal.h` comment on `pcrec_refine_coarsest` now states the real precondition (init[e] < ninit, label[t] < nlabel, tail/head < n; out-of-range ids are a heap overflow, unchecked, one caller).
- CHECKS-1: re-measured on the real mech row with the unscoped corpus arm (job 200-minfix-s3663, tree 601ee8a82): corpus 6228 fail / 110842 pass and ANOMALY `gen.c:504:45: error: 'window' may be used uninitialized [-Werror=maybe-uninitialized]`. The reason REPRODUCES for me, unlike for the critic's revend/landwalk/base/assertions/captures runs, so it is shape-specific to some other corpus directory (the pattern's gen.c was in the harness's deleted temp dir; not identified). Settled per the brief: the arm stays core, and `S3663_refine_labels_ignored.sh` records the exact command and error. A scoped arm (tests/revend, 146 failing) remains possible and is noted there; I did not restore it, since the brief says to restore only if the reason does not reproduce.
- CHECKS-2: S3665 SAB_REACH_POP anchored on `canon renumbers a block` (min 1) plus drill (ii)'s `run_one(... 1)` line; SAB_DESC singular. mech reach lines show both matched.
- CHECKS-3: S3664 header says a full `make test` catches the plant through core drill (d) whatever the load, SAB_SUITES stays resource; also notes drill (iv) does not catch it and Section 1d is the only complexity net for (d).
- CHECKS-4: one new literal in `tests/core/partition_check.c` (n=4, refine_by {3,0}, canon 0110; first-stored/highest give 1001).
- COMPLEXITY-2 (DOC): Section 1d comment says the 1 s bound catches smaller-half-class quadratics, not cheap housekeeping quadratics (0.9-1.5 s measured); the doubling-ratio witness is named as the general form, built only on a trigger (D77).
- COMPLEXITY-3: K7_CPU and Section 1d comments restated from the review's re-measure (slowest K7 cell 0.60 s; witnesses 0.09-0.11 / 0.07 s at load 8-16; margins 17x / ~9x and ~14x here, ~6x and ~3.5x/~5.5x on ubuntubudu; constructed worst ~0.57 s); load guard caveat added; "for every cell this budget bounds" wording added (COMPLEXITY-1's text fix).
- COMPLEXITY-4: `minimize.c` rebuild comment: first-occurrence renumbering is the identity under clause (e), kept so the rebuild stays BASE-verbatim.

## GATES

- Emit identity: job 201-minfix-emit, `emit_sweep.py --ref lane/minbuild --streams c-default,composition --jobs 2`: GREEN, c-default population 7599 reach 7023 movers 0 asymmetric 0; composition 468 files, 38 producing, movers 0; DONE rc=0. (Only a comment in src/opt/minimize.c changed in src.)
- Job 202-minfix-core (make, make strict, test-core, test-resource, test-alloc): GREEN rc 0 (alloc 13 witnesses).
- Job 203-minfix-mech (S3663 S3664 S3665) at 4b0cb6bc3: GREEN; S3663 core 1fail/11pass DETECTED, S3664 resource 9fail/35pass DETECTED, S3665 core 1fail/11pass DETECTED with both pop lines matched.
- `scripts/m6read_check_sab_anchors.py`: all anchors resolve.

## CLOUD RUNS

Dispatched on dbfa4d07e (the final code tip; the only later commit is this report's OWED line) with `scripts/cloudrun` (kinds test, mech); branches `cloud/minfix/test/minfix-test` and `cloud/minfix/mech/minfix-mech`, both seen by `git ls-remote origin` at dbfa4d07e. Verdicts reach owner minfix as CLOUD-DONE; OWED to the manager.
