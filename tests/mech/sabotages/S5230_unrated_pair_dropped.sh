#!/usr/bin/env bash
# S5230 (lane k50harvest, 2026-12-23) -- the shipped utf8 text is no longer compared where it differs from the rated one.
#
# Detector: the UNRATED floor
# (tests/codegen/enc_hot_loop.py, DD12a(i) of run_encoding_checks.sh).
SAB_ID="S5230-unrated-pair-dropped"
SAB_FILE="tests/codegen/enc_hot_loop.py"
SAB_SUITES="encoding"
SAB_DESC='the shipped utf8 text is no longer compared where it differs from the rated one'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5230. First run: docs/dev/lanes/k50harvest_report.md.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        pairs.append(('\''unrated'\'', emit(pat, '\''byte'\'', where, FLAT), utf8))'
SAB_AFTER='        pass  # SABOTAGE S5230'
