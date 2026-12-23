#!/usr/bin/env bash
# S5087 (lane bool7d, 2026-12-23; docs/design/checkers/span_row.md, unit U7d) -- A LIMIT'S REFUSAL TELLS AN `&` PROGRAM TO TRY THE VM.
#
# Detector: tests/bool_ops/run_bool_ops_tests.sh, the limits on context sets, context atoms and the states behind a `^`; tests/core/decline_refusal_check.c, its `span` cases.
SAB_ID="S5087-span-route-unread"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core boolops"
SAB_DESC='decline_arrival reads the VM route cell for a program with an `&`'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7d_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5087."
SAB_REACH_POP='tests/core/decline_refusal_check.c|"span", PCREC_ENGINE|5'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='const DfaRoute route = cx->span ? ROUTE_SPAN : island'
SAB_AFTER='const DfaRoute route = island'
