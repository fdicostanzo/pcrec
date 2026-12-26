#!/usr/bin/env bash
# S5524 (lane caretua1, unit U-A1; docs/design/caret_scan_design.md) -- selection's forecast answers by the row wanted, not the row taken, so a denied row reads as the ordinary scan.
# Witness: tests/codegen/run_facts_checks.sh, [facts-scan]: `(?<=ab)c|^d` under --engine=dfa is not refused by the look-behind's name.
SAB_ID="S5524-forecast-reads-the-wanted-row"
SAB_FILE="src/opt/scan_choice.c"
SAB_SUITES="facts"
SAB_DESC='selection'\''s forecast answers by the row wanted, not the row taken, so a denied row reads as the ordinary scan'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5524."
SAB_REACH_POP='tests/codegen/run_facts_checks.sh|^echo "REACH: .nsc .facts-scan. pattern|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return cx->scan_bound.takes->scan == PCREC_ENG_ATTEMPT;'
SAB_AFTER='    return cx->scan_bound.wants->scan == PCREC_ENG_ATTEMPT;   /* SABOTAGE S5524 */'
