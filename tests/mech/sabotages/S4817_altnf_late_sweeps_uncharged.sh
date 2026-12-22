#!/usr/bin/env bash
# S4817 (lane altbound, 2026-12-22, K197 and K198) -- the merge passes of the third sweep and later are not charged.
#
# WHAT IT BREAKS. K198: folds that enable folds ask for a sweep per two folds, outside PCREC_MAX_ALTNF_WORK; 150 s of CPU for a 309 KB pattern.
#
# WHERE IT IS SEEN. tests/resource/run_resource_tests.sh section 1f (the cascade of 1500, which then folds whole).
SAB_ID="S4817-altnf-late-sweeps-uncharged"
SAB_FILE="src/opt/altnf.c"
SAB_SUITES="resource"
SAB_DESC='the merge passes of the third sweep and later are not charged'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4817."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='anf_tick(r, m.late ? live : 0)'
SAB_AFTER='anf_tick(r, 0)   /* SABOTAGE S4817 */'
