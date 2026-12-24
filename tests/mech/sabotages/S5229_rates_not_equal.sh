#!/usr/bin/env bash
# S5229 (lane k50harvest, 2026-12-23) -- the rated pair compiles utf8 without the shared rates, so a difference of rates reads as one of encoding.
#
# Detector: the FINDINGS digest and the strict bar
# (tests/codegen/enc_hot_loop.py, DD12a(i) of run_encoding_checks.sh).
SAB_ID="S5229-rates-not-equal"
SAB_FILE="tests/codegen/enc_hot_loop.py"
SAB_SUITES="encoding"
SAB_DESC='the rated pair compiles utf8 without the shared rates, so a difference of rates reads as one of encoding'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5229. First run: docs/dev/lanes/k50harvest_report.md.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    utf8_rated = emit(pat, '\''utf8'\'', where, RATED)'
SAB_AFTER='    utf8_rated = emit(pat, '\''utf8'\'', where)  # SABOTAGE S5229'
