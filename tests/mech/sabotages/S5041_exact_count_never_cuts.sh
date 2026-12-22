#!/usr/bin/env bash
# S5041 (lane unrollfit, 2026-12-22, K214) -- an atomic or possessive exact count on the counter rung never cuts.
#
# WHAT IT BREAKS. `(?>(a|ab){9})c` matches "ab" x 9 + "c", where nothing may be tried again inside the group: a wrong answer.
#
# WHERE IT IS SEEN. tests/counterk/run_counterk_tests.sh, the "cut:" rows with a count at or past K.
SAB_ID="S5041-exact-count-never-cuts"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="counterk"
SAB_DESC='an atomic or possessive exact count on the counter rung records its cut mark and never cuts'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5041."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE="         * discard the mandatory bodies' frames, so it cuts for itself. */
        if (cuts)"
SAB_AFTER="         * discard the mandatory bodies' frames, so it cuts for itself. */
        if (false)   /* SABOTAGE S5041 */"
