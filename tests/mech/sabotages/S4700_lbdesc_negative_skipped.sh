#!/usr/bin/env bash
# S4700 (lane unit4, 2026-12-20; [FLIP-LOSSES] unit 4, flipcand_design.md
# "Sabotage rows") -- lbdesc-negative-skipped.
#
# WHAT IT BREAKS. the placement rule ignores a negative lookaround, so a positive lookbehind inside one is PLACED and its bytes stated as a context every match has.
#
# WHERE IT IS SEEN. `(?!(?<=ab))cd` lists `L1@=unplaced:under-negative`: tests/codegen/run_facts_checks.sh [facts-landctx] (tests/lookaround/landctx_fixtures.tsv, values written from the design).
SAB_ID="S4700-lbdesc-negative-skipped"
SAB_FILE="src/facts/landctx.c"
SAB_SUITES="facts"
SAB_DESC='the placement rule ignores a negative lookaround, so a positive lookbehind inside one is PLACED and its bytes stated as a context every match has'
SAB_DOC_FIGURE="Validated by plant at the lane (docs/dev/lanes/unit4_report.md \"Sabotage rows\"); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4700."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            neg += a->u.look.neg;'
SAB_AFTER='            neg += 0;   /* SABOTAGE S4700 */'
