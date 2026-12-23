#!/usr/bin/env bash
# S5050 (lane bool7cfix, 2026-12-22; review r300) -- START AND TEST ASK FOR ONE ENTRY WITH DIFFERENT SIDES (F6).
#
# The side clause of `chk_entry`'s check; S4995 is the body's, S5003 the polarity's. Detector: that assertion, on every program.
# Suite: tests/bool_ops/run_bool_ops_tests.sh, run_span_check.sh's slice.
SAB_ID="S5050-test-asks-another-side"
SAB_FILE="src/ir/nfa.c"
SAB_SUITES="boolops"
SAB_DESC='the TEST end asks for an upcoming checker'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5050."
SAB_REACH_POP='tests/bool_ops/span_check.c|"[(][?]:a[+]&[(][?]:aa[)][*][)]b"|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='sp->f[i].body, CHK_SPAN,'
SAB_AFTER='sp->f[i].body, role == CHK_TEST ? CHK_UPCOMING : CHK_SPAN,'
