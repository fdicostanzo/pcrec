#!/usr/bin/env bash
# S4800 (lane lookrm, 2026-12-22; look_locate.md "RM", register row 19) -- A RESTORE TABLE IS WALKED WITH
# ITS LAST ROW UNTESTED.
#
# req.c's four `{row, arm}` tables have no catch-all row: every row is tested, and a walk no row answers
# takes a separate default. This plant walks the repeat table by the other policy, so a repeat no row takes
# is answered by the last row unasked: under `--harness=restore=rep` an optional `X?` reads as "at least
# one copy", and its body's bytes are claimed necessary (a WRONG ANSWER, under that test-only lever alone).
# Detector: tests/core/first_row_check.py, run by run_core_tests.sh (that table's last row can fail).
SAB_ID="S4800-restore-table-last-row-untested"
SAB_FILE="src/facts/req.c"
SAB_SUITES="core"
SAB_DESC='the repeat restore table is walked by PCREC_FIRST_ROW, which takes the last row without asking it, where no row may hold'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/lookrm_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4800."
SAB_REACH_POP='tests/core/run_core_tests.sh|first_row_check[.]py|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    const struct RbRepRule *x = PCREC_FIRST_ROW_OR_NONE(rb_rep_rows, r,'
SAB_AFTER='    const struct RbRepRule *x = PCREC_FIRST_ROW(rb_rep_rows, r,   /* SABOTAGE S4800 */'
