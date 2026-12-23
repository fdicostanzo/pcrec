#!/usr/bin/env bash
# S5090 (lane bool7d, 2026-12-23; docs/design/checkers/span_row.md, unit U7d) -- A MACHINE WITH FILTERS IS REMEMBERED ACROSS ATTEMPTS: its tables lie in the memory of an attempt that is gone ([G9]).
#
# Detector: tests/bool_ops/run_bool_ops_tests.sh, the check `memo`.
SAB_ID="S5090-memo-holds-span-machines"
SAB_FILE="src/opt/dfamemo.c"
SAB_SUITES="boolops"
SAB_DESC='the memo bypass leaves out the machines of a program with an `&`'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7d_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5090."
SAB_REACH_POP='tests/bool_ops/run_bool_ops_tests.sh|memo=hit|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='nfa->lower.island || nfa->nchk ? NULL : cx->dfa_memo;'
SAB_AFTER='nfa->lower.island || (nfa->nchk && !cx->span) ? NULL : cx->dfa_memo;'
