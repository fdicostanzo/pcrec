#!/usr/bin/env bash
# S4705 (lane unit4, 2026-12-20; [FLIP-LOSSES] unit 4, flipcand_design.md
# "Sabotage rows") -- lbdesc-negative-listed.
#
# WHAT IT BREAKS. a NEGATIVE lookbehind is read as a positive one, listed and placed, so its forbidden bytes become a required context.
#
# WHERE IT IS SEEN. `(?<!ab)c` lists `none` (decline:no-lookbehind): tests/codegen/run_facts_checks.sh [facts-landctx] (tests/lookaround/landctx_fixtures.tsv, values written from the design).
SAB_ID="S4705-lbdesc-negative-listed"
SAB_FILE="src/facts/landctx.c"
SAB_SUITES="facts"
SAB_DESC='a NEGATIVE lookbehind is read as a positive one, listed and placed, so its forbidden bytes become a required context'
SAB_DOC_FIGURE="Validated by plant at the lane (docs/dev/lanes/unit4_report.md \"Sabotage rows\"); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4705."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (a->k == A_LOOK) return a->u.look.behind && !a->u.look.neg;'
SAB_AFTER='    if (a->k == A_LOOK) return a->u.look.behind;   /* SABOTAGE S4705 */'
