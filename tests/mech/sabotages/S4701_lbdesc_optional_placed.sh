#!/usr/bin/env bash
# S4701 (lane unit4, 2026-12-20; [FLIP-LOSSES] unit 4, flipcand_design.md
# "Sabotage rows") -- lbdesc-optional-placed (named lc-optional-lookbehind-placed
# until review r258 F4).
#
# WHAT IT BREAKS. the placement rule ignores a zero-admitting repeat, so the fact lists a lookbehind a match may skip as placed (lbdesc-placement-dropped, the optional half).#
# A FACT-LISTING ROW (review r258 F4): LC reads a lookbehind only through its
# listed placement and description (an unplaced item carries none), so this
# plant moves the listing and no context; the LC class of the same name is
# STRUCTURAL (flipcand_design.md "Sabotage rows", [4.1]), bound at the answer
# level by tests/lookaround/landctx_answers.rxt's placement blocks.
#
# WHERE IT IS SEEN. `(?:(?<=ab))?cd` lists `L1@=unplaced:under-optional`: tests/codegen/run_facts_checks.sh [facts-landctx] (tests/lookaround/landctx_fixtures.tsv, values written from the design).
SAB_ID="S4701-lbdesc-optional-placed"
SAB_FILE="src/facts/landctx.c"
SAB_SUITES="facts"
SAB_DESC='the placement rule ignores a zero-admitting repeat, so the fact lists a lookbehind a match may skip as placed (a listing row: LC reads such copies as one described piece)'
SAB_DOC_FIGURE="Validated by plant at the lane (docs/dev/lanes/unit4_report.md \"Sabotage rows\"); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4701."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            at.opt += a->u.rep.rmin == 0;'
SAB_AFTER='            at.opt += 0;   /* SABOTAGE S4701 */'
