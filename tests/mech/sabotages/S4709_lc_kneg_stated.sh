#!/usr/bin/env bash
# S4709 (lane unit4, 2026-12-20; [FLIP-LOSSES] unit 4, flipcand_design.md
# "Sabotage rows") -- lc-kneg-stated.
#
# WHAT IT BREAKS. a run beginning before the match (K < 0) is not refused its context (LC IS NOT STATED (i)).
#
# WHERE IT IS SEEN. `--engine=vm (?<=foo)bar`'s run states `not:k-neg`: tests/codegen/run_facts_checks.sh [facts-landctx] (tests/lookaround/landctx_fixtures.tsv, values written from the design).
SAB_ID="S4709-lc-kneg-stated"
SAB_FILE="src/facts/landctx.c"
SAB_SUITES="facts"
SAB_DESC='a run beginning before the match (K < 0) is not refused its context (LC IS NOT STATED (i))'
SAB_DOC_FIGURE="Validated by plant at the lane (docs/dev/lanes/unit4_report.md \"Sabotage rows\"); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4709."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (run->whole_maxoff < 0) {          /* LC IS NOT STATED (i): K < 0 */'
SAB_AFTER='        if (0) {          /* SABOTAGE S4709 */'
