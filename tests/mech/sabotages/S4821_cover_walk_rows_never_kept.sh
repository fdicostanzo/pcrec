#!/usr/bin/env bash
# S4821 ([COVER-WALK-QUAD], lane quadwalk) -- the cover walk never notices that its rows stay, so every depth expands every row again (the quadratic walk restored).
# Same answers, so no answer-level check can see it. Detector: tests/resource Section 1f, which counts the rows expanded (WALKWORK cover) and needs no clock: `.*a` x 1024 expands 524,800 rows against 1,025 states.
SAB_ID='S4821-cover_walk_rows_never_kept'
SAB_FILE='src/gen/known.c'
SAB_SUITES='resource'
SAB_DESC='kn_walk never enters the kept mode, so a loop at the entry makes each depth re-expand every row it holds: correct answers, quadratic work; tests/resource Section 1f counts it'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4821.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^walkwork_case cover '"'"'|3'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            w->kept = kn_rows_kept(w);'
SAB_AFTER='            w->kept = false;   /* SABOTAGE S4821 */'
