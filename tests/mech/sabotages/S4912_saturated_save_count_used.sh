#!/usr/bin/env bash
# S4912 (lane ledgerbuild, 2026-12-22, K196) -- a save-slot count that reached its stop is used as if it were exact.
#
# WHAT IT BREAKS. The slot layout is built on a number that is not the count.
#
# WHERE IT IS SEEN. tests/thread/run_compile_stack.sh, the MEMORY arm, "a save-slot count past its stop".
SAB_ID="S4912-saturated-save-count-used"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="compilestack"
SAB_DESC='a save-slot count that reached its stop is used as if it were exact'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4912."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (nsplice_total >= VM_SLOTS_MOST) {'
SAB_AFTER='    if (0 && nsplice_total >= VM_SLOTS_MOST) {   /* SABOTAGE S4912 */'
