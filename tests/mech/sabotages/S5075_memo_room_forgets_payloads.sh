#!/usr/bin/env bash
# S5075 (lane bool7cmemo, 2026-12-23; review r305) -- THE MEMOS ARE SIZED BY THE STATE LISTS ALONE (B7F-1).
#
# No answer moves; 160 different lookaheads in a counted loop cost 12.7 G instructions for 2.6 G. Detector: the last
# `edits` pin, whose memo stops at 32,768 edits.
# Suite: tests/bool_ops/run_bool_ops_tests.sh, run_span_check.sh's slice.
SAB_ID="S5075-memo-room-forgets-payloads"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="boolops"
SAB_DESC='machine_held leaves out the payloads and gchk tuples, nearly all that a machine of many lookaheads holds'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5075."
SAB_REACH_POP='tests/bool_ops/span_check.c|"[(][?]!###[)]"|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return d->stored + (pr ? (long long)(pr->pay.pooln + pr->gchk.pooln) : 0);'
SAB_AFTER='    return d->stored + (pr ? 0 : 0);'
