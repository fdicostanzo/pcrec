#!/usr/bin/env bash
# S4704 (lane unit4, 2026-12-20; [FLIP-LOSSES] unit 4, flipcand_design.md
# "Sabotage rows") -- lc-cut-silent.
#
# WHAT IT BREAKS. the positions past the eighth are dropped without being counted (`cut` 0).
#
# WHERE IT IS SEEN. `(?<=abcdefghij)z` states `+cut2`: tests/codegen/run_facts_checks.sh [facts-landctx] (tests/lookaround/landctx_fixtures.tsv, values written from the design).
SAB_ID="S4704-lc-cut-silent"
SAB_FILE="src/facts/landctx.c"
SAB_SUITES="facts"
SAB_DESC='the positions past the eighth are dropped without being counted (`cut` 0)'
SAB_DOC_FIGURE="Validated by plant at the lane (docs/dev/lanes/unit4_report.md \"Sabotage rows\"); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4704."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    e->cut = (unsigned char)(wt - e->w);'
SAB_AFTER='    e->cut = 0;   /* SABOTAGE S4704 */'
