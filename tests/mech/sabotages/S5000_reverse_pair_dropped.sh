#!/usr/bin/env bash
# S5000 (lane bool7c, 2026-12-22; docs/design/checkers/span_row.md, unit U7c) -- THE REVERSE BUILD LOWERS THE LEFT OPERAND ALONE.
#
# The search finds the right end and the reverse walk a start the filters reject. Detector: the reverse pin of `(?:a+&(?:aa)*)b`, wrong
# starts, and match-here disagreeing with the search.
# Suite: tests/bool_ops/run_bool_ops_tests.sh, run_span_check.sh's slice.
SAB_ID="S5000-reverse-pair-dropped"
SAB_FILE="src/ir/nfa.c"
SAB_SUITES="boolops"
SAB_DESC='nfa_span leaves the START/TEST pair out of a reverse build'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7c_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5000."
SAB_REACH_POP='tests/bool_ops/span_check.c|"[(][?]:a[+]&[(][?]:aa[)][*][)]b"|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    Frag f = nfa_span_end(b, a, CHK_START);'
SAB_AFTER='    if (b->rev) return compile_ast(b, a->l);
    Frag f = nfa_span_end(b, a, CHK_START);'
