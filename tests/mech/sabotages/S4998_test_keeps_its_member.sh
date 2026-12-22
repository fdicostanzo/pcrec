#!/usr/bin/env bash
# S4998 (lane bool7c, 2026-12-22; docs/design/checkers/span_row.md, unit U7c) -- TEST KEEPS THE MEMBERS IT JUDGED.
#
# Detector: the ACCEPT assertion, by name, on `(?:a+&(?:aa)*)b` and most other programs.
# Suite: tests/bool_ops/run_bool_ops_tests.sh, run_span_check.sh's slice.
SAB_ID="S4998-test-keeps-its-member"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="boolops"
SAB_DESC='pay_test copies every member through'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7c_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4998."
SAB_REACH_POP='tests/bool_ops/span_check.c|"[(][?]:a[+]&[(][?]:aa[)][*][)]b"|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (ci < c || ci >= c + k) {
            pr->tmp[PAY_OBL + 2 * n] = ci;
            pr->tmp[PAY_OBL + 2 * n++ + 1] = q;
            continue;
        }
'
SAB_AFTER='        pr->tmp[PAY_OBL + 2 * n] = ci;
        pr->tmp[PAY_OBL + 2 * n++ + 1] = q;
        if (ci < c || ci >= c + k) continue;
'
