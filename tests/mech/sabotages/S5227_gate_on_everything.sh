#!/usr/bin/env bash
# S5227 (lane k50harvest, 2026-12-23) -- every pattern gets the start gate, also one that cannot match empty (slower, no answer changes).
#
# Detector: the start gate's oracle: libpcre2 says the pattern cannot match empty
# (tests/codegen/enc_hot_loop.py, DD12a(i) of run_encoding_checks.sh).
SAB_ID="S5227-gate-on-everything"
SAB_FILE="src/core/internal.h"
SAB_SUITES="encoding"
SAB_DESC='every pattern gets the start gate, also one that cannot match empty (slower, no answer changes)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5227. First run: docs/dev/lanes/k50harvest_report.md.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return pcrec_fact_nullable(cx);
}'
SAB_AFTER='    (void)cx;
    return true;   /* SABOTAGE S5227 */
}'
