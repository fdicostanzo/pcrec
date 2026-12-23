#!/usr/bin/env bash
# S5086 (lane bool7d, 2026-12-23; docs/design/checkers/span_row.md, unit U7d) -- AN `&` PROGRAM OVER A DFA LIMIT IS TRIED AGAIN ON THE VM, which carries no filter.
#
# Detector: tests/bool_ops/run_bool_ops_tests.sh, the limits: engine selection finds no engine left and answers with an internal error (`no engine can compile this pattern`), before the driver's own invariant could.
SAB_ID="S5086-overflow-offered-the-vm"
SAB_FILE="src/core/compile.c"
SAB_SUITES="boolops"
SAB_DESC='the ladder rows that fall back to the VM do not ask for an `&`'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7d_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5086."
SAB_REACH_POP='tests/bool_ops/limits.tsv|^states, table|3'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='           !s->cx->island_route && !s->cx->span;'
SAB_AFTER='           !s->cx->island_route;'
