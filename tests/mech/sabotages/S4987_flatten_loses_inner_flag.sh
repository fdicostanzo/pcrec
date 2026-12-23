#!/usr/bin/env bash
# S4987 (lane bool7bfix, 2026-12-22; review r298) -- FLATTENING LOSES THE INNER CHAIN'S FLAG: `a&(?:(?i)b&c)` is accepted with `(?i)` in force at the inner `&`.
#
# Detector: tests/bool_ops/run_bool_ops_tests.sh, the row 2 cases `a&(?:(?i)b&c)` and `a&(?s:b&c)&(?i)d&e`.
SAB_ID="S4987-flatten-loses-inner-flag"
SAB_FILE="src/parse/mod_boolops.c"
SAB_SUITES="boolops"
SAB_DESC='the flag found around an inner chain is dropped with it'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7bfix_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4987."
SAB_REACH_POP='tests/bool_ops/refusals.tsv|^2	-	a&\(\?:\(\?i\)b&c|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (t->flag_at < s->flag_at) s->flag_at = t->flag_at;   /* NO_POS is the largest */'
SAB_AFTER='        /* SABOTAGE S4987 */'
