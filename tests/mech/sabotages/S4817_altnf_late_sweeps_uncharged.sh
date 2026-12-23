#!/usr/bin/env bash
# S4817 (lane altbound, 2026-12-22, K197 and K198) -- the merge passes are not charged.
#
# WHAT IT BREAKS. K198: folds that enable folds ask for a sweep per two folds, outside PCREC_MAX_ALTNF_WORK, so the reads
# grow with sweeps times text: 5 s a call for 8,000 rectangles beside two branches of 50,000 letters (228 KB), 0.2 s charged.
#
# WHERE IT IS SEEN. tests/resource/run_resource_tests.sh section 1g (drag, which then folds whole).
SAB_ID="S4817-altnf-late-sweeps-uncharged"
SAB_FILE="src/opt/altnf.c"
SAB_SUITES="resource"
SAB_DESC='the merge passes are not charged'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4817."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='anf_tick_reads(r, ANF_PASS_READS + live)'
SAB_AFTER='anf_tick_reads(r, 0)   /* SABOTAGE S4817 */'
