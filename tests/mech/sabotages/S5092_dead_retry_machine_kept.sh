#!/usr/bin/env bash
# S5092 (lane bool7d, 2026-12-23; docs/design/checkers/span_row.md, unit U7d) -- `.*&..` CARRIES A FIND-ALL RETRY MACHINE THAT CAN FIND NOTHING.
#
# Detector: tests/bool_ops/run_bool_ops_tests.sh, the check `retry`.
SAB_ID="S5092-dead-retry-machine-kept"
SAB_FILE="src/facts/widths.c"
SAB_SUITES="boolops"
SAB_DESC='the reported width of an `&` is its left operand'\''s alone'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7d_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5092."
SAB_REACH_POP='tests/bool_ops/run_bool_ops_tests.sh|^[.][*]&[.][.]	0|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            if (rejects_empty(a)) x.nok = rw_add(x.nok, RW_POS);'
SAB_AFTER='            (void)rejects_empty;'
