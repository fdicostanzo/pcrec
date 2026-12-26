#!/usr/bin/env bash
# S5520 (lane caretua1, unit U-A1; docs/design/caret_scan_design.md) -- selection's scan forecast does not enter a called group.
# Witness: tests/codegen/run_facts_checks.sh, [facts-scan]: `(?=(\Ga|b)c)(?1)x` ends in the internal error "selection foresaw scan row 'no-anchor', but the machine takes 'gstart'".
SAB_ID="S5520-forecast-does-not-follow-a-call"
SAB_FILE="src/opt/scan_choice.c"
SAB_SUITES="facts"
SAB_DESC='selection'\''s scan forecast does not enter a called group'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5520."
SAB_REACH_POP='tests/codegen/run_facts_checks.sh|^echo "REACH: .nsc .facts-scan. pattern|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            if (!h->entered[i]) {'
SAB_AFTER='            if (0 && !h->entered[i]) {   /* SABOTAGE S5520 */'
