#!/usr/bin/env bash
# S4955 (lane bool7bfix, 2026-12-22; review r298) -- THE DERIVATION DOES NOT WRITE THE `&` RECORD AGAIN: `Ctx.span` names a node of the old tree (F4).
#
# Detector: tests/bool_ops/run_bool_ops_tests.sh, resolver_check.c: all 5 record cases (the driver, which compiles the derived tree, calls the record stale).
SAB_ID="S4955-derivation-leaves-the-record"
SAB_FILE="src/opt/derive.c"
SAB_SUITES="boolops"
SAB_DESC='the record is not written after the derivation copied and dropped nodes'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7bfix_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4955."
SAB_REACH_POP='tests/bool_ops/resolver_check.c|^static const Rec recs|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    pcrec_span_record(cx, r.a);
'
SAB_AFTER='    /* SABOTAGE S4955 */
'
