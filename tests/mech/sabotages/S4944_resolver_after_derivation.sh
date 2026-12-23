#!/usr/bin/env bash
# S4944 (lane bool7b, 2026-12-22; docs/design/checkers/span_row.md, unit U7b) -- THE RESOLVER RUNS AFTER THE DERIVATION, which turns an operand's `^` into never.
#
# Detector: tests/bool_ops/run_bool_ops_tests.sh, resolver_check.c: every tree is read at the derivation hook, before the resolver has run.
# S4947 reddens the same lines: this check sees that the resolver has not run yet, not where it runs instead.
SAB_ID="S4944-resolver-after-derivation"
SAB_FILE="src/core/compile.c"
SAB_SUITES="boolops"
SAB_DESC='the two hooks are swapped'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7b_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4944."
SAB_REACH_POP='tests/bool_ops/resolver_check.c|\^x\|\(\?:\^a&\.\)b\$", +"|2'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                cx.compose, pcrec_span_tree, emit_in ? emit_in->derive : NULL,'
SAB_AFTER='                cx.compose, emit_in ? emit_in->derive : NULL, pcrec_span_tree,'
