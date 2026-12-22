#!/usr/bin/env bash
# S4929 (lane bool7b, 2026-12-22; docs/design/checkers/span_row.md, unit U7b) -- ROW 2 IS NEVER ASKED.
#
# Detector: tests/bool_ops/run_bool_ops_tests.sh, all 14 row 2 cases.
SAB_ID="S4929-row2-flag-test-gone"
SAB_FILE="src/parse/mod_boolops.c"
SAB_SUITES="boolops"
SAB_DESC='no inline flag is seen around an `&`'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7b_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4929."
SAB_REACH_POP='tests/bool_ops/refusals.tsv|^2	|14'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return m->caseless != d.caseless || m->dotall != d.dotall ||
           m->multiline != d.multiline || m->ungreedy != d.ungreedy ||
           m->nocap != d.nocap || m->dupnames != d.dupnames ||
           m->arestrict != d.arestrict || m->xlevel != d.xlevel;'
SAB_AFTER='    (void)m; (void)d;
    return false;'
