#!/usr/bin/env bash
# S5094 (lane bool7d, 2026-12-23; docs/design/checkers/span_row.md, unit U7d) -- EVERY FILTER'S BUILD STAYS IN MEMORY UNTIL THE COMPILE ENDS: 616 MB for 320 filters.
#
# Detector: tests/bool_ops/run_bool_ops_tests.sh, the check `memory`.
SAB_ID="S5094-checker-builds-kept"
SAB_FILE="src/opt/dfamemo.c"
SAB_SUITES="boolops"
SAB_DESC='checker_build does not give its arena back'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7d_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5094."
SAB_REACH_POP='tests/bool_ops/run_bool_ops_tests.sh|ulimit -v 200000|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    pcrec_arena_release_to(&cx->arena, blk, used);
    PcrecChkMachine *m'
SAB_AFTER='    (void)blk; (void)used;
    PcrecChkMachine *m'
