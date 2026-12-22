#!/usr/bin/env bash
# S5011 (lane bool7c, 2026-12-22; docs/design/checkers/span_row.md, unit U7c) -- THE CLOSURE TREATS A TEST NODE AS A START.
#
# Detector: the ACCEPT assertion, on every program.
# Suite: tests/bool_ops/run_bool_ops_tests.sh, run_span_check.sh's slice.
SAB_ID="S5011-closure-reads-test-as-start"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="boolops"
SAB_DESC='the span arm adds members at both ends and judges none'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7c_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5011."
SAB_REACH_POP='tests/bool_ops/span_check.c|"[(][?]:a[+]&[(][?]:aa[)][*][)]b"|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                    const PayEdit at = (ChkRole)st->role != CHK_START ? PE_TEST'
SAB_AFTER='                    const PayEdit at = (ChkRole)st->role == CHK_CROSS ? PE_TEST'
