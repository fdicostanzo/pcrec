#!/usr/bin/env bash
# S4786 (lane earlyrefuse, 2026-12-21) -- the program text written so far is not counted, so only the save lists can refuse early.
#
# WHAT IT BREAKS. K151's memory: the refusal comes after the work.
#
# WHERE IT IS SEEN. tests/thread/run_compile_stack.sh, the MEMORY arm's row "160000 starred elements".
SAB_ID="S4786-program-floor-not-counted"
SAB_FILE="src/gen/vm_stmt.c"
SAB_SUITES="compilestack"
SAB_DESC='the program text written so far is not counted, so only the save lists can refuse early'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4786."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    sb->floor += vm_code_floor_of(sb, r, &simd0);
    pcrec_size_floor(sb->cx, sb->floor);'
SAB_AFTER='    sb->floor += vm_code_floor_of(sb, r, &simd0);   /* SABOTAGE S4786 */'
