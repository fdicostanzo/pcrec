#!/usr/bin/env bash
# S4793 (lane earlyrefuse2, 2026-12-21, review r274) -- the alternation merge takes a new head map from the compile arena for every pass.
#
# WHAT IT BREAKS. K194's shape: gigabytes for 200 alternatives of 20 KB.
#
# WHERE IT IS SEEN. tests/thread/run_compile_stack.sh MEMORY arm (alternatives sharing ever longer prefixes).
SAB_ID="S4793-altnf-head-map-per-pass"
SAB_FILE="src/opt/altnf.c"
SAB_SUITES="compilestack"
SAB_DESC='the alternation merge takes a new head map from the compile arena for every pass'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4793."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    anf_heads_clear(t);
    int folds = 0;'
SAB_AFTER='    anf_heads_init(cx, t, n);   /* SABOTAGE S4793 */
    int folds = 0;'
