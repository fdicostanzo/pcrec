#!/usr/bin/env bash
# S5523 (lane caretua1, unit U-A1; docs/design/caret_scan_design.md) -- the scan-choice row `gstart` applies to no pattern.
# Witness: tests/codegen/run_facts_checks.sh, [facts-scan]: `(?:^|\G)a+` reads `ordinary`.
SAB_ID="S5523-gstart-row-never-applies"
SAB_FILE="src/opt/scan_choice.c"
SAB_SUITES="facts"
SAB_DESC='the scan-choice row `gstart` applies to no pattern'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5523."
SAB_REACH_POP='tests/codegen/run_facts_checks.sh|^echo "REACH: .nsc .facts-scan. pattern|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return q->gstart;'
SAB_AFTER='    (void)q; return false;   /* SABOTAGE S5523 */'
