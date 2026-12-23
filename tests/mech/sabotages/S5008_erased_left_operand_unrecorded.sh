#!/usr/bin/env bash
# S5008 (lane bool7c, 2026-12-22; docs/design/checkers/span_row.md, unit U7c) -- AN ERASE BUILD OF AN `&` DOES NOT RECORD THAT IT ERASED.
#
# The end-marked and landmark builds decline on that record; without it they would answer for the left operand. Detector: span_check
# `pins`, the ERASE case.
# Suite: tests/bool_ops/run_bool_ops_tests.sh, run_span_check.sh's slice.
SAB_ID="S5008-erased-left-operand-unrecorded"
SAB_FILE="src/ir/nfa.c"
SAB_SUITES="boolops"
SAB_DESC='nfa_span lowers the left operand alone and says nothing'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7c_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5008."
SAB_REACH_POP='tests/bool_ops/span_check.c|hook_erase[)]|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        nfa_erase_by_row(b, a);
        return compile_ast(b, a->l);'
SAB_AFTER='        return compile_ast(b, a->l);'
