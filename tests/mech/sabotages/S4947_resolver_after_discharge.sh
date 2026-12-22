#!/usr/bin/env bash
# S4947 (lane bool7b, 2026-12-22; docs/design/checkers/span_row.md, unit U7b) -- THE RESOLVER RUNS AFTER THE ATOMIC DISCHARGE, which would read a filter's `$` as the subject's.
#
# Detector: tests/bool_ops/run_bool_ops_tests.sh, resolver_check.c: no tree is resolved at the derivation hook. The same lines as S4944:
# no case here shows the discharge misreading a `$`, since no program with an `&` gets past row 14.
SAB_ID="S4947-resolver-after-discharge"
SAB_FILE="src/core/compile.c"
SAB_SUITES="boolops"
SAB_DESC='the hook moves behind pcrec_discharge_atomic'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7b_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4947."
SAB_REACH_POP='tests/bool_ops/resolver_check.c|"a&~\^a..Z"|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                cx.compose, pcrec_span_tree, emit_in ? emit_in->derive : NULL,'
SAB_AFTER='                cx.compose, NULL, emit_in ? emit_in->derive : NULL,'
SAB_FILE2="src/core/compile.c"
SAB_COUNT2=1
SAB_BEFORE2='        root = pcrec_discharge_atomic(&cx, root);
'
SAB_AFTER2='        root = pcrec_discharge_atomic(&cx, root);
        root = pcrec_span_tree(&cx, root);
'
