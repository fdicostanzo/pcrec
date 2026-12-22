#!/usr/bin/env bash
# S4789 (lane earlyrefuse2, 2026-12-21, review r274) -- the analysis note is printed on the first attempt of each run of the compile.
#
# WHAT IT BREAKS. A compile that runs twice prints the note twice.
#
# WHERE IT IS SEEN. tests/codegen/run_size_term.sh section 3c (note count).
SAB_ID="S4789-analysis-note-per-run"
SAB_FILE="src/core/compile.c"
SAB_SUITES="sizeterm"
SAB_DESC='the analysis note is printed on the first attempt of each run of the compile'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4789."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        pcrec_find_resolve(&cx, early && attempt == 0);'
SAB_AFTER='        pcrec_find_resolve(&cx, attempt == 0);   /* SABOTAGE S4789 */'
