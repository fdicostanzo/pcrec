#!/usr/bin/env bash
# S5095 (lane bool7d, 2026-12-23; docs/design/checkers/span_row.md, unit U7d) -- THE STATE LIMIT IS TAKEN FOR ONE AN OPTION RAISES on every machine.
#
# Detector: tests/bool_ops/run_bool_ops_tests.sh, the limits `states, table` and `table entries` (the choice is forced where it is read; S5106 plants the place that sets it where the entries bind); tests/core/decline_refusal_check.c, row states.
SAB_ID="S5095-raise-advice-where-entries-bind"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core boolops"
SAB_DESC='every machine at its state limit takes the row of the attempt machine'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7d_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5095."
SAB_REACH_POP='tests/bool_ops/limits.tsv|^table entries|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        dfa_decline(cx, d, d->raisable ? DK_STATES_GOTO : DK_STATES,'
SAB_AFTER='        dfa_decline(cx, d, 1 ? DK_STATES_GOTO : DK_STATES,'
