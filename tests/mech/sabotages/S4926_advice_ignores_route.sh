#!/usr/bin/env bash
# S4926 (lane bool7a, 2026-12-22; docs/design/checkers/span_row.md, unit U7a) -- THE ADVICE COLUMN READ WITHOUT THE ROUTE.
#
# A character-stepped machine over a limit then tells the user to try the VM, which refuses the pattern.
# Detector: tests/core/decline_refusal_check.c, the seven `island` cases.
SAB_ID="S4926-advice-ignores-route"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='decline_arrival always reads the VM route cell of the advice column'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7a_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4926."
SAB_REACH_POP='tests/core/decline_refusal_check.c|"island", PCREC_ENGINE|6'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    const DfaRoute route = cx->span ? ROUTE_SPAN : island ? ROUTE_ISLAND : ROUTE_VM;'
SAB_AFTER='    const DfaRoute route = cx->span ? ROUTE_SPAN : 0 && island ? ROUTE_ISLAND : ROUTE_VM;   /* SABOTAGE S4926 */'
