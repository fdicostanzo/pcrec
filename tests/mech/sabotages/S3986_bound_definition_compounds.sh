#!/usr/bin/env bash
# S3986_bound_definition_compounds -- K175 (lane rxtcomp, 2026-12-04): a pattern that binds a definition no longer declines: the compound walk runs on a composed tree
SAB_ID="S3986-bound-definition-compounds"
SAB_FILE="src/core/compile.c"
SAB_SUITES="compound"
SAB_DESC="a pattern that binds a definition no longer declines: the compound walk runs on a composed tree"
SAB_DOC_FIGURE="Exact re-run: bash tests/mech/run_sabotage_matrix.sh S3986. lane rxtcomp 2026-12-04."
SAB_EXPECT=DETECTED
SAB_REACH_POP="tests/compound/run_shell_checks.sh|^k175row '|2"
SAB_COUNT=1
SAB_BEFORE='            cx.ndefwraps == 0) {'
SAB_AFTER='            1) {   /* SABOTAGE S3986 */'
