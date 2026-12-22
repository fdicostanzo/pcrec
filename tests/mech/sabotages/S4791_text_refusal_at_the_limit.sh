#!/usr/bin/env bash
# S4791 (lane earlyrefuse2, 2026-12-21, review r274) -- a pattern of exactly the emitted-code limit is refused by its text.
#
# WHAT IT BREAKS. The entry refusal starts one byte early.
#
# WHERE IT IS SEEN. tests/codegen/run_size_term.sh section 10c (text refusal, code limit).
SAB_ID="S4791-text-refusal-at-the-limit"
SAB_FILE="src/core/compile.c"
SAB_SUITES="sizeterm"
SAB_DESC='a pattern of exactly the emitted-code limit is refused by its text'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4791."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (cx->patlen > code)'
SAB_AFTER='    if (cx->patlen >= code)   /* SABOTAGE S4791 */'
