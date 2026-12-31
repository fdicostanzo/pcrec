#!/usr/bin/env bash
# S6053 (lane featmix, 2026-12-31) -- [FEATURE-MIX] the axis run answers as the default does because it IS the default. Detector: the rows the axis must refuse are not refused.
SAB_ID="S6053-axis-option-never-arrives"
SAB_FILE="tests/harness/run.sh"
SAB_SUITES="mixed"
SAB_DESC='the harness drops RXTFLAGS, so every axis run compiles with the default options'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/featmix_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6053."
SAB_REACH_POP='tests/mixed/groups.rxt|^pattern [(]\\w[)]\\1$|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    [ -n "$RXTFLAGS" ] && pflags+=($RXTFLAGS)'
SAB_AFTER='    [ -n "$RXTFLAGS" ] && pflags+=()'
