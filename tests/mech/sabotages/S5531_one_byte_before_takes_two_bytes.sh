#!/usr/bin/env bash
# S5531 (lane caretua1fix, r383 F3; docs/design/caret_scan_design.md) -- the walk for the one byte before a later start takes a set of several bytes.
# Witness: tests/codegen/run_facts_checks.sh, [facts-scan]: `(?:^|(?<=[ab]))x` reads `one-byte-before`.
SAB_ID="S5531-one-byte-before-takes-two-bytes"
SAB_FILE="src/facts/startanch.c"
SAB_SUITES="facts"
SAB_DESC='the walk for the one byte before a later start takes a set of several bytes'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5531."
SAB_REACH_POP='tests/codegen/run_facts_checks.sh|^echo "REACH: .nsc .facts-scan. pattern|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return n == 1 && !('
SAB_AFTER='    return n >= 1 && !(   /* SABOTAGE S5531 */'
