#!/usr/bin/env bash
# S5046 (lane bool7cfix, 2026-12-22; review r300) -- ONE MEMBER IS KEPT TWICE (F8).
#
# No answer moves; equal states no longer meet. Detector: the pin of `(?:(?:[ab]{1,2}&~bb)(?!b{1,2}[bc][ab]))+`, 28 states for 25.
# Suite: tests/bool_ops/run_bool_ops_tests.sh, run_span_check.sh's slice.
SAB_ID="S5046-member-inserted-twice"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="boolops"
SAB_DESC='obl_insert no longer looks whether the pair is there'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5046."
SAB_REACH_POP='tests/bool_ops/span_check.c|~bb[)][(][?]!b[{]1,2[}][[]bc[]]|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (i > 0 && tmp[2 * i - 2] == c && tmp[2 * i - 1] == q) return n;
'
SAB_AFTER=''
