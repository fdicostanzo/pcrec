#!/usr/bin/env bash
# S4992 (lane bool7bfix, 2026-12-22; review r298) -- ROW 2 NAMES A LATER FLAG THAN THE FIRST: the outer chain keeps its own although the inner one stands before it (F3).
#
# Detector: tests/bool_ops/run_bool_ops_tests.sh, the row 2 case `a&(?s:b&c)&(?i)d&e`: offset 16 for 6.
SAB_ID="S4992-flatten-keeps-the-later-flag"
SAB_FILE="src/parse/mod_boolops.c"
SAB_SUITES="boolops"
SAB_DESC='an inner flag is taken only when the outer chain has none'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7bfix_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4992."
SAB_REACH_POP='tests/bool_ops/refusals.tsv|^2	-	a&\(\?s:b&c|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (t->flag_at < s->flag_at) s->flag_at = t->flag_at;   /* NO_POS is the largest */'
SAB_AFTER='        if (s->flag_at == NO_POS) s->flag_at = t->flag_at;'
