#!/usr/bin/env bash
# S3985_unused_definition_declines -- K175 (lane rxtcomp, 2026-12-04): a file that declares a definition the pattern never names declines the compound (gate on the definition SET, not the bound tree)
SAB_ID="S3985-unused-definition-declines"
SAB_FILE="src/core/compile.c"
SAB_SUITES="compound"
SAB_DESC="a file that declares a definition the pattern never names declines the compound (gate on the definition SET, not the bound tree)"
SAB_DOC_FIGURE="Exact re-run: bash tests/mech/run_sabotage_matrix.sh S3985. lane rxtcomp 2026-12-04."
SAB_EXPECT=DETECTED
SAB_REACH_POP="tests/compound/run_shell_checks.sh|^k175row '|2"
SAB_COUNT=1
SAB_BEFORE='            cx.ndefwraps == 0) {'
SAB_AFTER='            !(defs && defs->n)) {   /* SABOTAGE S3985 */'
