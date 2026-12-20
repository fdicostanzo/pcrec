#!/usr/bin/env bash
# S4701 (lane unit4, 2026-12-20; [FLIP-LOSSES] unit 4, flipcand_design.md
# "Sabotage rows") -- lc-optional-lookbehind-placed.
#
# WHAT IT BREAKS. the placement rule ignores a zero-admitting repeat, so a lookbehind a match may skip is PLACED.
#
# WHERE IT IS SEEN. `(?:(?<=ab))?cd` lists `L1@=unplaced:under-optional`: tests/codegen/run_facts_checks.sh [facts-landctx] (tests/lookaround/landctx_fixtures.tsv, values written from the design).
SAB_ID="S4701-lc-optional-lookbehind-placed"
SAB_FILE="src/facts/landctx.c"
SAB_SUITES="facts"
SAB_DESC='the placement rule ignores a zero-admitting repeat, so a lookbehind a match may skip is PLACED'
SAB_DOC_FIGURE="Validated by plant at the lane (docs/dev/lanes/unit4_report.md \"Sabotage rows\"); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4701."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            opt += a->u.rep.rmin == 0;'
SAB_AFTER='            opt += 0;   /* SABOTAGE S4701 */'
