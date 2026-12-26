#!/usr/bin/env bash
# S5528 (lane caretua1, unit U-A1; docs/design/caret_scan_design.md) -- the start-anchor walk reads the anchor of an item that may be left out.
# Witness: tests/codegen/run_facts_checks.sh, [facts-scan]: `(?:^a)?b$` ends in an internal error: the machine built can start past the first attempt.
SAB_ID="S5528-every-way-counts-an-optional-item"
SAB_FILE="src/facts/startanch.c"
SAB_SUITES="facts"
SAB_DESC='the start-anchor walk reads the anchor of an item that may be left out'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5528."
SAB_REACH_POP='tests/codegen/run_facts_checks.sh|^echo "REACH: .nsc .facts-scan. pattern|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            if (a->u.rep.rmin >= 1) { a = a->l; continue; }'
SAB_AFTER='            if (a->u.rep.rmin >= 0) { a = a->l; continue; }   /* SABOTAGE S5528 */'
