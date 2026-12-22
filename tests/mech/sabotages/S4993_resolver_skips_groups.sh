#!/usr/bin/env bash
# S4993 (lane bool7bfix, 2026-12-22; review r298) -- THE RESOLVER DOES NOT ENTER A GROUP: the `^` of `(?>^a)&.` stays, and the derivation would turn it into never.
#
# Detector: tests/bool_ops/run_bool_ops_tests.sh, resolver_check.c, `(^a)&.` and `(?>^a)&.`.
SAB_ID="S4993-resolver-skips-groups"
SAB_FILE="src/opt/span.c"
SAB_SUITES="boolops"
SAB_DESC='resolve returns at a capture, an atomic group and a lookaround'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7bfix_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4993."
SAB_REACH_POP='tests/bool_ops/resolver_check.c|"\((\?>)?\^a\)&\."|2'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    case A_CAP: case A_ATOMIC: case A_LOOK:
        resolve(a->l, v, some);
        return;'
SAB_AFTER='    case A_CAP: case A_ATOMIC: case A_LOOK:
        return;'
