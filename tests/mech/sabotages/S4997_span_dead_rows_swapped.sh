#!/usr/bin/env bash
# S4997 (lane bool7c, 2026-12-22; docs/design/checkers/span_row.md, unit U7c) -- THE TWO DEAD ROWS OF THE SPAN LINE ARE EXCHANGED.
#
# Detector: the pin of `a+&~a`; TEST's assertion on the `&` programs, wrong answers on the `&~` ones.
# Suite: tests/bool_ops/run_bool_ops_tests.sh, run_span_check.sh's slice.
SAB_ID="S4997-span-dead-rows-swapped"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="boolops"
SAB_DESC='a dead `&` member is dropped and a dead `&~` member kills its thread'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7c_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4997."
SAB_REACH_POP='tests/bool_ops/span_check.c|"a[+]&~a"|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        [CHK_HOLDS_IN]  = { RS_KEEP, RS_KEEP,      RS_DIE       },
        [CHK_HOLDS_OUT] = { RS_KEEP, RS_KEEP,      RS_DISCHARGE },'
SAB_AFTER='        [CHK_HOLDS_IN]  = { RS_KEEP, RS_KEEP,      RS_DISCHARGE },
        [CHK_HOLDS_OUT] = { RS_KEEP, RS_KEEP,      RS_DIE       },'
