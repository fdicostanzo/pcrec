#!/usr/bin/env bash
# S4982 (lane eqclassfix, 2026-12-22, review r297) -- a class compared in vain with a record of the same hash is not charged.
#
# WHAT IT BREAKS. F5: classes built to share one 64-bit hash are compared outside PCREC_MAX_ALTNF_WORK. No answer moves.
#
# WHERE IT IS SEEN. tests/resource/run_resource_tests.sh section 1g (clash): the units two sizes of the witness spend must differ.
SAB_ID="S4982-altnf-class-clash-uncharged"
SAB_FILE="src/opt/altnf.c"
SAB_SUITES="resource"
SAB_DESC='a class compared in vain with a record of the same hash is not charged'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4982."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        anf_tick_reads(r, 1 + d);
    }'
SAB_AFTER='        (void)d;   /* SABOTAGE S4982 */
    }'
