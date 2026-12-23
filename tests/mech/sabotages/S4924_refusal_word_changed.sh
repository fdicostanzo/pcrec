#!/usr/bin/env bash
# S4924 (lane bool7a, 2026-12-22; docs/design/checkers/span_row.md, unit U7a) -- ONE WORD OF A REFUSAL TEXT.
#
# No artifact moves, so every identity gate passes. Detector: tests/core/decline_refusal_check.c, every case
# whose advice is the VM.
SAB_ID="S4924-refusal-word-changed"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='the advice cell of the VM route says "use --engine=vm" where the refusals said "try --engine=vm"'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7a_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4924."
SAB_REACH_POP='tests/core/decline_refusal_check.c|try --engine=vm|4'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='#define ADVICE_VM     "try --engine=vm"'
SAB_AFTER='#define ADVICE_VM     "use --engine=vm"   /* SABOTAGE S4924 */'
