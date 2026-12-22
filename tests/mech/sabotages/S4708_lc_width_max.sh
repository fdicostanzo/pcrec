#!/usr/bin/env bash
# S4708 (lane unit4, 2026-12-20; [FLIP-LOSSES] unit 4, flipcand_design.md
# "Sabotage rows") -- lc-width-max.
#
# WHAT IT BREAKS. the context width is the LONGEST alignment's coverage, not the shortest, so a position one alignment leaves free is stated.
#
# WHERE IT IS SEEN. `(?<=ab)d|xd` states `100=1:[98,120]` (the `xd` alignment covers one position): tests/codegen/run_facts_checks.sh [facts-landctx] (tests/lookaround/landctx_fixtures.tsv, values written from the design).
SAB_ID="S4708-lc-width-max"
SAB_FILE="src/facts/landctx.c"
SAB_SUITES="facts"
SAB_DESC='the context width is the LONGEST alignment'\''s coverage, not the shortest, so a position one alignment leaves free is stated'
SAB_DOC_FIGURE="Validated by plant at the lane (docs/dev/lanes/unit4_report.md \"Sabotage rows\"); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4708."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (len < wt) wt = len;'
SAB_AFTER='        if (len > wt || i == 0) wt = len;   /* SABOTAGE S4708 */'
