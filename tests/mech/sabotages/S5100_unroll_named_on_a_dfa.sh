#!/usr/bin/env bash
# S5100 (lane bool7d, 2026-12-23; docs/design/checkers/span_row.md, unit U7d) -- THE SIZE WARNING OF A DFA ARTIFACT NAMES THE UNROLL FACTOR, which does nothing there.
#
# Detector: tests/bool_ops/run_bool_ops_tests.sh, the check `warning`.
SAB_ID="S5100-unroll-named-on-a-dfa"
SAB_FILE="src/core/compile.c"
SAB_SUITES="boolops"
SAB_DESC='the size warning does not ask for the engine'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7d_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5100."
SAB_REACH_POP='tests/bool_ops/run_bool_ops_tests.sh|warn-emit-bytes=1000|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            if (cx.job->fit.chosen == ENGM_DFA)
                /* true of a table'
SAB_AFTER='            if (0)
                /* true of a table'
