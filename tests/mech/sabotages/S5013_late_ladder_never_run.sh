#!/usr/bin/env bash
# S5013 (lane unrollfit, 2026-12-22, K207) -- a size refusal no ladder run preceded is final.
#
# WHAT IT BREAKS. Nested counts of 2 to 7 are refused although a smaller unroll factor fits, as before K207.
#
# WHERE IT IS SEEN. tests/codegen/run_size_term.sh 3d, every "ships at K=1" cell.
SAB_ID="S5013-late-ladder-never-run"
SAB_FILE="src/core/compile.c"
SAB_SUITES="sizeterm"
SAB_DESC='a size refusal no ladder run preceded is final'
SAB_DOC_FIGURE="FIG13 Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5013."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                if (late.armed && !late_on) {'
SAB_AFTER='                if (late.armed && !late_on && late.fc < 0) {   /* SABOTAGE S5013 */'
