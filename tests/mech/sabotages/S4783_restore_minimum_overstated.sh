#!/usr/bin/env bash
# S4783 (lane earlyrefuse, 2026-12-21) -- the minimum length of a restore line is overstated, so the save-list bound is no longer a lower bound.
#
# WHAT IT BREAKS. A pattern under the limit could be refused early; the emitter checks the minimum where the lines are written.
#
# WHERE IT IS SEEN. Every linked call in tests/recursion refuses with the emitter's own internal error.
SAB_ID="S4783-restore-minimum-overstated"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="harness recursion"
SAB_HARNESS_TARGET="tests/recursion"
SAB_DESC='the minimum length of a restore line is overstated, so the save-list bound is no longer a lower bound'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4783."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='#define VM_RESTORE_MIN_CODE 64'
SAB_AFTER='#define VM_RESTORE_MIN_CODE 640   /* SABOTAGE S4783 */'
