#!/usr/bin/env bash
# S4988 (lane bool7bfix, 2026-12-22; review r298) -- A CHAIN OF MORE THAN FOUR OPERANDS LOSES THE FIRST FOUR: the grown array is not filled from the old one.
#
# Detector: tests/bool_ops/run_bool_ops_tests.sh, resolver_check.c, the two chains longer than four operands (trees; row 14 says the same for both).
SAB_ID="S4988-long-chain-loses-operands"
SAB_FILE="src/parse/mod_boolops.c"
SAB_SUITES="boolops"
SAB_DESC='pcrec_bool_add grows without copying'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7bfix_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4988."
SAB_REACH_POP='tests/bool_ops/resolver_check.c|"a&b&c&d&e&f"|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (c->n) memcpy(v, c->op, (size_t)c->n * sizeof *v);'
SAB_AFTER='        /* SABOTAGE S4988 */'
