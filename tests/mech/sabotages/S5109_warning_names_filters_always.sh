#!/usr/bin/env bash
# S5109 (lane bool7dfix, 2026-12-23; docs/design/checkers/span_row.md, unit U7d, review r309) -- THE SIZE WARNING NAMES `&` FILTERS TO A USER WHOSE PATTERN HAS NONE (F5).
#
# Detector: tests/bool_ops/run_bool_ops_tests.sh, the second check `warning`.
SAB_ID="S5109-warning-names-filters-always"
SAB_FILE="src/core/compile.c"
SAB_SUITES="boolops"
SAB_DESC='the DFA text of the size warning does not ask for an `&`'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7dfix_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5109."
SAB_REACH_POP='tests/bool_ops/run_bool_ops_tests.sh|^if warned '\''.a[{]20|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='cx.nbools ? ", alternatives and '\''&'\'' filters"'
SAB_AFTER='1 ? ", alternatives and '\''&'\'' filters"'
