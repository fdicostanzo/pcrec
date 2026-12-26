#!/usr/bin/env bash
# S5527 (lane caretua1, unit U-A1; docs/design/caret_scan_design.md) -- the walk for the one byte before a later start takes a character of several bytes for one.
# Witness: tests/codegen/run_facts_checks.sh, [facts-scan]: `(?:^|(?<![\x00-\x7f]))[a-c]+\d` in utf8 reads `one-byte-before`.
SAB_ID="S5527-one-byte-before-takes-a-long-character"
SAB_FILE="src/facts/startanch.c"
SAB_SUITES="facts"
SAB_DESC='the walk for the one byte before a later start takes a character of several bytes for one'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5527."
SAB_REACH_POP='tests/codegen/run_facts_checks.sh|^echo "REACH: .nsc .facts-scan. pattern|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return n == 1 && !(p.w[SA_MULTI / 64] >> (SA_MULTI % 64) & 1u);'
SAB_AFTER='    return n == 1;   /* SABOTAGE S5527 */'
