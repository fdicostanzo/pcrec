#!/usr/bin/env bash
# S4991 (lane bool7bfix, 2026-12-22; review r298) -- `(?i)(?:)` IS TAKEN FOR AN OPTION SETTING ALONE, so `a&(?i)(?:)` is refused as empty and told to write what it wrote (F2).
#
# Detector: tests/bool_ops/run_bool_ops_tests.sh, the programs of runs.tsv with `(?i)(?:)`, `(?i)(?i:)` and `(*UCP)(?:)`, and row 2 `(?i)(?:)&a`.
SAB_ID="S4991-written-empty-text-lost-beside-flag"
SAB_FILE="src/parse/parse.c"
SAB_SUITES="boolops"
SAB_DESC='a branch of empties keeps the first one as it was'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/bool7bfix_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4991."
SAB_REACH_POP='tests/bool_ops/runs.tsv|^-	a&\(\?i\)\(\?:\)|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            if (empty_carries_nothing(a)) a->not_repeatable &= b->not_repeatable;'
SAB_AFTER='            /* SABOTAGE S4991 */'
