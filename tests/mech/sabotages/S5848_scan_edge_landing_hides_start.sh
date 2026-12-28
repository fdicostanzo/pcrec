#!/usr/bin/env bash
# S5848 (lane k277, 2026-12-28; K277) -- scan-edge-landing-hides-start.
#
# WHAT IT BREAKS. a counted run's own accept is left out of the reverse walk
# wherever the landing state accepts at all, as if the later record always won.
# Under the MIN rule the landing's start may lie further right (a pending
# lookbehind's distance), so the start the run had just passed is lost.
#
# WHERE IT IS SEEN. tests/lookaround/lookbehind_run_start.rxt:
# `(?:(?<=aaa)|)a{1,4}$` on `aaaaa` is 1..5 (libpcre2), 2..5 planted.
SAB_ID="S5848-scan-edge-landing-hides-start"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET='tests/lookaround/lookbehind_run_start.rxt'
SAB_DESC='the run accept is dropped wherever the landing accepts, though a reverse walk over a lookbehind keeps the least start'
SAB_DOC_FIGURE="Read the figure from a run: bash tests/mech/run_sabotage_matrix.sh S5848."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return acc_rec_of(f) != ACC_REC_MIN || next <= v + 1;'
SAB_AFTER='    return true;   /* SABOTAGE S5848 */'
