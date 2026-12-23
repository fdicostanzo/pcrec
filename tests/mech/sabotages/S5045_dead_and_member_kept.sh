#!/usr/bin/env bash
# S5045 (lane bool7cfix, 2026-12-22; review r300) -- AN `&` MEMBER WHOSE CHECKER DIED STAYS (F4).
#
# No answer moves, since TEST rejects it; the machines grow. S4997 swaps both dead cells, so it says nothing of this one.
# Detector: the pin of `a+&a`, 3/3 states for 2/2.
# Suite: tests/bool_ops/run_bool_ops_tests.sh, run_span_check.sh's slice.
SAB_ID="S5045-dead-and-member-kept"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="boolops"
SAB_DESC='the dead cell of the span line'"'"'s `&` row is KEEP'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5045."
SAB_REACH_POP='tests/bool_ops/span_check.c|[{] "a[+]&a", |1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        [CHK_HOLDS_IN]  = { RS_KEEP, RS_KEEP,      RS_DIE       },'
SAB_AFTER='        [CHK_HOLDS_IN]  = { RS_KEEP, RS_KEEP,      RS_KEEP      },'
