#!/usr/bin/env bash
# S5525 (lane caretua1, unit U-A1; docs/design/caret_scan_design.md) -- the walk for the one byte before a later start knows the newline only.
# Witness: tests/codegen/run_facts_checks.sh, [facts-scan]: `(?:\A|(?<=/))\.\.` reads `ordinary`.
SAB_ID="S5525-one-byte-before-newline-only"
SAB_FILE="src/facts/startanch.c"
SAB_SUITES="facts"
SAB_DESC='the walk for the one byte before a later start knows the newline only'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5525."
SAB_REACH_POP='tests/codegen/run_facts_checks.sh|^echo "REACH: .nsc .facts-scan. pattern|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return n == 1 && !('
SAB_AFTER='    return n == 1 && (p.w[0] >> '\''\n'\'' & 1u) && !(   /* SABOTAGE S5525 */'
