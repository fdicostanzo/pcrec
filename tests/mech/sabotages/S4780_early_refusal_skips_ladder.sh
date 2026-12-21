#!/usr/bin/env bash
# S4780 (lane earlyrefuse, 2026-12-21) -- an attempt refused early does not enter the unroll ladder.
#
# WHAT IT BREAKS. A pattern that compiles at a smaller unroll factor is refused: the regression an early refusal must not cause.
#
# WHERE IT IS SEEN. tests/codegen/run_size_term.sh section 3c, the K=1 witness.
SAB_ID="S4780-early-refusal-skips-ladder"
SAB_FILE="src/core/compile.c"
SAB_SUITES="sizeterm"
SAB_DESC='an attempt refused early does not enter the unroll ladder'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4780."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                if (st_phase == ST_DEFAULT && size_term_applies(&cx, &defo)) {'
SAB_AFTER='                if (0 && st_phase == ST_DEFAULT && size_term_applies(&cx, &defo)) {   /* SABOTAGE S4780 */'
