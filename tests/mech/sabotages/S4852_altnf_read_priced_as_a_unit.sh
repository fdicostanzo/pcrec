#!/usr/bin/env bash
# S4852 (lane altboundfix, 2026-12-22, review r283) -- a branch read by a merge pass costs a whole unit of the work bound.
#
# WHAT IT BREAKS. F1 and F7: a cascade of 2,000 rectangles is given up, and refused, where it compiles in 0.03 s; so is an ordinary stair of 40 KB.
#
# WHERE IT IS SEEN. tests/resource/run_resource_tests.sh section 1g (every cascade, and the stamp of stair 200).
SAB_ID="S4852-altnf-read-priced-as-a-unit"
SAB_FILE="src/opt/altnf.c"
SAB_SUITES="resource"
SAB_DESC='a branch read by a merge pass costs a whole unit of the work bound'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4852."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='#define ANF_READS_PER_UNIT 512'
SAB_AFTER='#define ANF_READS_PER_UNIT 1   /* SABOTAGE S4852 */'
