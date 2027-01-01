#!/usr/bin/env bash
# S4855 (lane altboundfix, 2026-12-22, review r283) -- the bucket of a key is its low bits.
#
# WHAT IT BREAKS. F3: keys that differ only in the high half share one chain, and each pass walks it from every branch.
#
# WHERE IT IS SEEN. tests/resource/run_resource_tests.sh section 1g (lowkey).
#
# IT IS RED BECAUSE ANOTHER CHARGE WORKS: the steps along a bucket's chain spend the bound (`anf_tick_reads(r, steps)`). UNDETECTED here means that charge is
# lost (or the witness is too small for the price of a read); mend that, do not re-aim the row.
SAB_ID="S4855-altnf-bucket-is-the-low-bits"
SAB_FILE="src/opt/altnf.c"
SAB_SUITES="resource"
SAB_GROUPS="resource:altnf"
SAB_DESC='the bucket of a key is its low bits'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4855."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='(anf_spread(k) >> 32)'
SAB_AFTER='(k /* SABOTAGE S4855 */)'
