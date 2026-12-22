#!/usr/bin/env bash
# S4714 (lane unit4, 2026-12-20; [FLIP-LOSSES] unit 4) -- lc-empty-pos-stated.
#
# WHAT IT BREAKS. a stated context position no byte can fill (an empty class, `[^\x00-\xff]` in byte mode)
# is stated as an empty context term instead of NEVER; the kit refuses the span and the compile fails with an
# internal error (found by regen_pins.py's d3 census at the lane: byte/c-vm failed compiles 578 -> 580).
#
# WHERE IT IS SEEN. `x[^\x00-\xff]y` and `(?<=[^\x00-\xff])x` list `never`: tests/codegen/run_facts_checks.sh
# [facts-landctx] (tests/lookaround/landctx_fixtures.tsv).
SAB_ID="S4714-lc-empty-pos-stated"
SAB_FILE="src/facts/landctx.c"
SAB_SUITES="facts"
SAB_DESC='a stated context position no byte can fill is stated as an empty term instead of NEVER'
SAB_DOC_FIGURE="Validated by plant at the lane (docs/dev/lanes/unit4_report.md \"Sabotage rows\"); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4714."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (!any) {'
SAB_AFTER='        if (0) {   /* SABOTAGE S4714 */'
