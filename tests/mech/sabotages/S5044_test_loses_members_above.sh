#!/usr/bin/env bash
# S5044 (lane bool7cfix, 2026-12-22; review r300) -- TEST LOSES THE MEMBERS ABOVE ITS OWN WHEN ONE IS PENDING BELOW (F3).
#
# Detector: the same two `named` cells as S5043.
# Suite: tests/bool_ops/run_bool_ops_tests.sh, run_span_check.sh's slice.
SAB_ID="S5044-test-loses-members-above"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="boolops"
SAB_DESC='pay_test drops a later obligation when an earlier one is pending'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5044."
SAB_REACH_POP='tests/bool_ops/span_check.c|"[(][?]=[[]ab[]][{]1,3[}]c[)]|2'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (ci < c || ci >= c + k) {'
SAB_AFTER='        if (ci >= c + k && i > 0 && o[0] < c) continue;
        if (ci < c || ci >= c + k) {'
