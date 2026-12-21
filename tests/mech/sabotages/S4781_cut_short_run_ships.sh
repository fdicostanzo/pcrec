#!/usr/bin/env bash
# S4781 (lane earlyrefuse, 2026-12-21) -- a compile that cut an attempt short ships its artifact instead of running again complete.
#
# WHAT IT BREAKS. What ships is decided by figures no attempt measured.
#
# WHERE IT IS SEEN. tests/codegen/run_size_term.sh section 3c, the VM-node witness.
SAB_ID="S4781-cut-short-run-ships"
SAB_FILE="src/core/compile.c"
SAB_SUITES="sizeterm"
SAB_DESC='a compile that cut an attempt short ships its artifact instead of running again complete'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4781."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (stopped_early) {
            job_cleanup(&cx);'
SAB_AFTER='        if (0 && stopped_early) {   /* SABOTAGE S4781 */
            job_cleanup(&cx);'
