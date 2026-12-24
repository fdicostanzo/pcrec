#!/usr/bin/env bash
# S5228 (lane k50harvest, 2026-12-23) -- the classifier calls every pattern a wider alphabet, so nothing is compared.
#
# Detector: the STRICT floor
# (tests/codegen/enc_hot_loop.py, DD12a(i) of run_encoding_checks.sh).
SAB_ID="S5228-everything-widens"
SAB_FILE="tests/codegen/enc_hot_loop.py"
SAB_SUITES="encoding"
SAB_DESC='the classifier calls every pattern a wider alphabet, so nothing is compared'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5228. First run: docs/dev/lanes/k50harvest_report.md.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    ucp = '\''(*UCP)'\'' in pat
'
SAB_AFTER='    return True  # SABOTAGE S5228
    ucp = '\''(*UCP)'\'' in pat
'
