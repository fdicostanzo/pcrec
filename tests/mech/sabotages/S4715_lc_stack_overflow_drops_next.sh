#!/usr/bin/env bash
# S4715 (lane unit4fix, 2026-12-20; review r258 F1) -- lc-stack-overflow-drops-next.
#
# WHAT IT BREAKS. the line walker's pending-item stack (LC_STACK) full at a push
# DROPS the item being pushed (the nearest material, popped next) and marks the
# bottom STOP, as the unit-4 build did: farther material is then placed at the
# cursor's distance and stated as context, an over-check that loses matches from
# 49 nested levels on.
#
# WHERE IT IS SEEN. landctx_fixtures.tsv's 49-level `(?n)[ab]([ab](...))Q` states
# `81=empty` (the plant: level 47's bytes, `+cut39`): tests/codegen/run_facts_checks.sh
# [facts-landctx]; and landctx_answers.rxt's 49- and 55-level class nests and the
# 50-level run nest (both engines for the latter), libpcre2's answers: the .rxt corpus.
SAB_ID="S4715-lc-stack-overflow-drops-next"
SAB_FILE="src/facts/landctx.c"
SAB_SUITES="facts harness"
SAB_HARNESS_TARGET="tests/lookaround/landctx_answers.rxt"
SAB_DESC='the line walker'\''s full stack drops the item being pushed (the nearest material) and keeps reading the rest, so farther bytes are stated at the cursor (an over-check)'
SAB_DOC_FIGURE="Validated by plant at the lane (docs/dev/lanes/unit4fix_report.md, F1): the fixture reds and landctx_answers.rxt's 49-level and 50-level-run blocks DIFF against libpcre2; read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4715."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        l->full = true;'
SAB_AFTER='        l->st[0] = (LcItem){ LI_STOP, NULL, 0, 0 };   /* SABOTAGE S4715 */'
