#!/usr/bin/env bash
# S4782 (lane earlyrefuse, 2026-12-21) -- the counter rung is recorded only from the finished program, so an attempt refused mid-program hides it from the driver.
#
# WHAT IT BREAKS. The driver sees no counter loop, so the unroll ladder is not tried.
#
# WHERE IT IS SEEN. tests/codegen/run_size_term.sh section 3c, the K=1 witness.
SAB_ID="S4782-counter-rung-stamped-late"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="sizeterm"
SAB_DESC='the counter rung is recorded only from the finished program, so an attempt refused mid-program hides it from the driver'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4782."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (nctr_total > 0) job->vm_rungs |= vm_rung_bit[VM_RUNG_COUNTER];'
SAB_AFTER='    /* SABOTAGE S4782 */'
