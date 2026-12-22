#!/usr/bin/env bash
# S4792 (lane earlyrefuse2, 2026-12-21, review r274) -- a pattern longer than the total limit alone is compiled before it is refused.
#
# WHAT IT BREAKS. The entry refusal asks one limit of two.
#
# WHERE IT IS SEEN. tests/codegen/run_size_term.sh section 10c (text refusal, total limit).
SAB_ID="S4792-text-refusal-total-arm-off"
SAB_FILE="src/core/compile.c"
SAB_SUITES="sizeterm"
SAB_DESC='a pattern longer than the total limit alone is compiled before it is refused'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4792."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (cx->patlen > tot)'
SAB_AFTER='    if (0 && cx->patlen > tot)   /* SABOTAGE S4792 */'
